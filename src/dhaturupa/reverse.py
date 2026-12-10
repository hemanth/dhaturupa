"""Reverse lookup & semantic root tracing — trace any verbal form to its dhātu.

Provides:
- ``get_root(form)``: exact form → root lookup over all dhātus × lakāras × padas.
- ``trace(form, context=None, *, top_k=5)``: reverse *tiṅanta* tracer supporting
  Devanagari or IAST, upasarga (preverb) peeling, Pāṇinian morphological fallback,
  and semantic context disambiguation with calibrated probabilities.

    >>> from dhaturupa import trace
    >>> trace('अनुभवति', context='he experiences joy')[0]['dhatu']
    'bhū'
"""

from __future__ import annotations

import functools
import math
import re
from typing import Any

from dhaturupa.conjugation import conjugate, SPECIAL_LIT_TABLES, SPECIAL_STEMS, TIN_PRATYAYA
from dhaturupa.data.dhatu_data import DHATU_DATA, GANA_NAMES
from dhaturupa.transliteration import devanagari_to_iast, iast_to_devanagari


# Classical Sanskrit upasargas (ordered longest-first for greedy peeling)
UPASARGAS: tuple[tuple[str, str, str], ...] = (
    ('prati', 'प्रति', 'back, toward, against, in return'),
    ('abhi', 'अभि', 'toward, facing, intensely'),
    ('adhi', 'अधि', 'over, above, upon, governing'),
    ('pari', 'परि', 'around, completely, fully'),
    ('parā', 'परा', 'away, back, defeat'),
    ('anu', 'अनु', 'after, along, following, experiencing'),
    ('apa', 'अप', 'away, off, down'),
    ('ava', 'अव', 'down, off, away'),
    ('ati', 'अति', 'beyond, exceedingly, past'),
    ('api', 'अपि', 'upon, near, also'),
    ('upa', 'उप', 'near, toward, approaching, under'),
    ('sam', 'सम्', 'together, completely, well'),
    ('nis', 'निस्', 'out, away, without'),
    ('nir', 'निर्', 'out, away, without'),
    ('dus', 'दुस्', 'badly, difficult'),
    ('dur', 'दुर्', 'badly, difficult'),
    ('pra', 'प्र', 'forth, forward, onward, very'),
    ('ud', 'उद्', 'up, upward, out'),
    ('ut', 'उत्', 'up, upward, out'),
    ('vi', 'वि', 'apart, distinctly, away, without'),
    ('ni', 'नि', 'down, into, within'),
    ('su', 'सु', 'well, good, easily'),
    ('ā', 'आ', 'toward, hither, back, near'),
)

# Common upasarga + dhātu idiomatic semantic shifts
UPASARGA_MEANING_SHIFTS: dict[tuple[str, str], str] = {
    ('anu', 'bhū'): 'to experience, feel, perceive, undergo',
    ('sam', 'bhū'): 'to arise, occur, be possible, happen',
    ('pra', 'bhū'): 'to prevail, arise, be capable, rule',
    ('ā', 'gam'): 'to come, arrive, return',
    ('upa', 'gam'): 'to approach, go near, attain',
    ('prati', 'gam'): 'to return, go back',
    ('ni', 'gam'): 'to enter, arrive at, conclude',
    ('vi', 'jñā'): 'to discern, distinguish, understand clearly',
    ('pra', 'jñā'): 'to know well, recognize, perceive',
    ('anu', 'jñā'): 'to permit, consent, allow',
    ('ā', 'dā'): 'to take, receive, accept, seize',
    ('pra', 'dā'): 'to bestow, grant, give away',
    ('upa', 'diś'): 'to teach, instruct, advise',
    ('pra', 'viś'): 'to enter, go into',
    ('ud', 'sthā'): 'to rise, stand up, arise',
    ('upa', 'sthā'): 'to stand near, attend, worship',
    ('pra', 'sthā'): 'to set out, depart',
    ('vi', 'smṛ'): 'to forget',
    ('ā', 'nī'): 'to bring, fetch',
    ('apa', 'nī'): 'to lead away, remove',
    ('sam', 'kṛ'): 'to refine, consecrate, prepare',
    ('upa', 'kṛ'): 'to help, benefit, assist',
    ('apa', 'kṛ'): 'to harm, injure, wrong',
    ('prati', 'kṛ'): 'to counteract, retaliate, requite',
    ('pra', 'paś'): 'to behold, see clearly',
    ('ā', 'ruh'): 'to ascend, climb, mount',
    ('ava', 'ruh'): 'to descend, climb down',
}

# Tense / mood semantic cues for context-based lakāra disambiguation
LAKARA_CONTEXT_CUES: dict[str, set[str]] = {
    'laṭ': {'now', 'today', 'present', 'currently', 'always', 'every', 'daily', 'is', 'are', 'am', 'does', 'adhunā', 'adya', 'sadā'},
    'laṅ': {'yesterday', 'past', 'ago', 'was', 'were', 'did', 'once', 'before', 'earlier', 'hyaḥ', 'purā', 'abhavat', 'āsīt'},
    'liṭ': {'perfect', 'once', 'long', 'ago', 'remote', 'past', 'became', 'happened', 'did', 'made', 'spoke', 'said', 'went', 'purā', 'babhūva', 'cakāra', 'āsa'},
    'lṛṭ': {'tomorrow', 'will', 'shall', 'future', 'soon', 'later', 'next', 'śvaḥ', 'bhaviṣyati'},
    'loṭ': {'please', 'command', 'order', 'imperative', 'let', 'must', 'go', 'come', 'do', 'bhavatu', 'kuru', 'gaccha'},
    'vidhiliṅ': {'should', 'would', 'may', 'might', 'could', 'ought', 'wish', 'if', 'optative', 'potential', 'yadi', 'cet', 'syāt'},
}

# Reverse tiṅ suffix table for morphological fallback when form is outside exact index
_FALLBACK_SUFFIXES: tuple[tuple[str, str, str, str, str], ...] = (
    # (suffix, lakara, pada, purusha, vacana)
    ('anti', 'laṭ', 'parasmaipada', 'prathama', 'bahuvacana'),
    ('ante', 'laṭ', 'ātmanepada', 'prathama', 'bahuvacana'),
    ('syati', 'lṛṭ', 'parasmaipada', 'prathama', 'ekavacana'),
    ('ṣyati', 'lṛṭ', 'parasmaipada', 'prathama', 'ekavacana'),
    ('syanti', 'lṛṭ', 'parasmaipada', 'prathama', 'bahuvacana'),
    ('ṣyanti', 'lṛṭ', 'parasmaipada', 'prathama', 'bahuvacana'),
    ('syāmi', 'lṛṭ', 'parasmaipada', 'uttama', 'ekavacana'),
    ('ṣyāmi', 'lṛṭ', 'parasmaipada', 'uttama', 'ekavacana'),
    ('antu', 'loṭ', 'parasmaipada', 'prathama', 'bahuvacana'),
    ('eyuḥ', 'vidhiliṅ', 'parasmaipada', 'prathama', 'bahuvacana'),
    ('etām', 'vidhiliṅ', 'parasmaipada', 'prathama', 'dvivacana'),
    ('eyam', 'vidhiliṅ', 'parasmaipada', 'uttama', 'ekavacana'),
    ('atām', 'laṅ', 'parasmaipada', 'prathama', 'dvivacana'),
    ('āmi', 'laṭ', 'parasmaipada', 'uttama', 'ekavacana'),
    ('āvaḥ', 'laṭ', 'parasmaipada', 'uttama', 'dvivacana'),
    ('āmaḥ', 'laṭ', 'parasmaipada', 'uttama', 'bahuvacana'),
    ('āni', 'loṭ', 'parasmaipada', 'uttama', 'ekavacana'),
    ('ati', 'laṭ', 'parasmaipada', 'prathama', 'ekavacana'),
    ('ataḥ', 'laṭ', 'parasmaipada', 'prathama', 'dvivacana'),
    ('asi', 'laṭ', 'parasmaipada', 'madhyama', 'ekavacana'),
    ('athaḥ', 'laṭ', 'parasmaipada', 'madhyama', 'dvivacana'),
    ('atha', 'laṭ', 'parasmaipada', 'madhyama', 'bahuvacana'),
    ('ate', 'laṭ', 'ātmanepada', 'prathama', 'ekavacana'),
    ('ase', 'laṭ', 'ātmanepada', 'madhyama', 'ekavacana'),
    ('atu', 'loṭ', 'parasmaipada', 'prathama', 'ekavacana'),
    ('et', 'vidhiliṅ', 'parasmaipada', 'prathama', 'ekavacana'),
    ('ti', 'laṭ', 'parasmaipada', 'prathama', 'ekavacana'),
    ('te', 'laṭ', 'ātmanepada', 'prathama', 'ekavacana'),
    ('si', 'laṭ', 'parasmaipada', 'madhyama', 'ekavacana'),
    ('mi', 'laṭ', 'parasmaipada', 'uttama', 'ekavacana'),
    ('tu', 'loṭ', 'parasmaipada', 'prathama', 'ekavacana'),
    ('at', 'laṅ', 'parasmaipada', 'prathama', 'ekavacana'),
    ('an', 'laṅ', 'parasmaipada', 'prathama', 'bahuvacana'),
    ('am', 'laṅ', 'parasmaipada', 'uttama', 'ekavacana'),
)

_DEVANAGARI_RE = re.compile(r'[\u0900-\u097F]')
_WORD_RE = re.compile(r'[a-zA-Zāīūṛṝḷḹēōṃḥṅñṭḍṇśṣ]+')
_STOPWORDS = frozenset({
    'to', 'a', 'an', 'the', 'of', 'in', 'on', 'at', 'for', 'by', 'with',
    'from', 'and', 'or', 'be', 'is', 'are', 'am', 'he', 'she', 'it', 'they',
    'we', 'you', 'i', 'one', 'oneself', 'someone', 'something',
})


def _normalize_to_iast(text: str) -> str:
    """Normalize a Sanskrit form (Devanagari or IAST) into clean lowercase IAST."""
    s = (text or '').strip()
    if not s:
        return ''
    if _DEVANAGARI_RE.search(s):
        s = devanagari_to_iast(s)
    # Strip dandas and punctuation
    s = re.sub(r'[।॥,\.\?\!\;\:\'\"()\[\]]+', '', s).strip().lower()
    # Normalize anusvāra variant
    s = s.replace('ṁ', 'ṃ')
    return s


def _tokenize_semantics(text: str) -> set[str]:
    """Extract normalized lowercase content tokens (with light stemming) for semantic matching."""
    if not text:
        return set()
    raw = text
    if _DEVANAGARI_RE.search(raw):
        raw = f"{raw} {devanagari_to_iast(raw)}"
    tokens = set()
    for w in _WORD_RE.findall(raw.lower()):
        if len(w) <= 1 or w in _STOPWORDS:
            continue
        tokens.add(w)
        # Lightweight English inflection stripping for gloss matching (e.g. experiences -> experience)
        for suf in ('ing', 'ies', 'es', 'ed', 's'):
            if len(w) > len(suf) + 2 and w.endswith(suf):
                stem = w[:-len(suf)] + ('y' if suf == 'ies' else '')
                tokens.add(stem)
                if suf in ('ing', 'ed') and not stem.endswith('e'):
                    tokens.add(stem + 'e')
                break
    return tokens


def _levenshtein(a: str, b: str) -> int:
    if a == b:
        return 0
    if not a:
        return len(b)
    if not b:
        return len(a)
    prev = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        curr = [i]
        for j, cb in enumerate(b, 1):
            cost = 0 if ca == cb else 1
            curr.append(min(curr[j - 1] + 1, prev[j] + 1, prev[j - 1] + cost))
        prev = curr
    return prev[-1]


def _peel_upasargas(iast_form: str) -> list[tuple[str | None, str | None, str, str]]:
    """Return candidate ``(upasarga_iast, upasarga_deva, upasarga_sense, remainder_iast)`` splits.

    Always includes the bare (no-upasarga) form first, followed by valid preverb splits
    including common vowel-sandhi reversals.
    """
    splits: list[tuple[str | None, str | None, str, str]] = [(None, None, '', iast_form)]
    seen = {(None, iast_form)}

    for upa_iast, upa_deva, upa_sense in UPASARGAS:
        if iast_form.startswith(upa_iast) and len(iast_form) - len(upa_iast) >= 3:
            rem = iast_form[len(upa_iast):]
            if (upa_iast, rem) not in seen:
                seen.add((upa_iast, rem))
                splits.append((upa_iast, upa_deva, upa_sense, rem))
        # Handle common vowel sandhi: pra+a -> prā, upa+a -> upā, anu+a -> anva, vi+a -> vya
        if upa_iast.endswith('a') and iast_form.startswith(upa_iast[:-1] + 'ā'):
            rem = 'a' + iast_form[len(upa_iast):]
            if len(rem) >= 3 and (upa_iast, rem) not in seen:
                seen.add((upa_iast, rem))
                splits.append((upa_iast, upa_deva, upa_sense, rem))
        if upa_iast == 'vi' and iast_form.startswith('vy') and len(iast_form) >= 5:
            rem = iast_form[2:]
            if (upa_iast, rem) not in seen:
                seen.add((upa_iast, rem))
                splits.append((upa_iast, upa_deva, upa_sense, rem))
        if upa_iast == 'anu' and iast_form.startswith('anv') and len(iast_form) >= 6:
            rem = iast_form[3:]
            if (upa_iast, rem) not in seen:
                seen.add((upa_iast, rem))
                splits.append((upa_iast, upa_deva, upa_sense, rem))

    return splits


@functools.cache
def _build_index() -> dict[str, list[dict]]:
    """Build the reverse index (lazily, on first call).

    Maps every generated form string to a list of analyses, since
    different roots can theoretically produce the same surface form.
    """
    index: dict[str, list[dict]] = {}

    purusha_keys = ['prathama', 'madhyama', 'uttama']
    vacana_keys = ['ekavacana', 'dvivacana', 'bahuvacana']

    for dhatu_root, dhatu_data in DHATU_DATA.items():
        pada_code = dhatu_data['pada']
        padas = []
        if pada_code in ('P', 'U'):
            padas.append('parasmaipada')
        if pada_code in ('A', 'U'):
            padas.append('ātmanepada')

        for lakara in TIN_PRATYAYA:
            for pada in padas:
                result = conjugate(dhatu_root, lakara=lakara, pada=pada)
                if result is None:
                    continue

                for p_key in purusha_keys:
                    for v_key in vacana_keys:
                        form = result['forms'][p_key][v_key]
                        if not form:
                            continue

                        entry = {
                            'dhatu': dhatu_root,
                            'dhatu_deva': iast_to_devanagari(dhatu_root),
                            'gana': dhatu_data['gana'],
                            'gana_name': GANA_NAMES.get(dhatu_data['gana'], ''),
                            'meaning': dhatu_data['meaning'],
                            'lakara': lakara,
                            'pada': pada,
                            'purusha': p_key,
                            'vacana': v_key,
                            'form': form,
                            'form_deva': iast_to_devanagari(form),
                            'stem': result.get('stem', ''),
                        }

                        index.setdefault(form, []).append(entry)

    return index


@functools.cache
def _build_stem_catalog() -> list[dict]:
    """Precompute dhātu stems for Pāṇinian morphological fallback."""
    stems = []
    for dhatu_root, dhatu_data in DHATU_DATA.items():
        lat = conjugate(dhatu_root, lakara='laṭ')
        stem = lat.get('stem', dhatu_root) if lat else dhatu_root
        stems.append({
            'dhatu': dhatu_root,
            'dhatu_deva': iast_to_devanagari(dhatu_root),
            'stem': stem.lower(),
            'gana': dhatu_data['gana'],
            'gana_name': GANA_NAMES.get(dhatu_data['gana'], ''),
            'meaning': dhatu_data['meaning'],
            'pada_code': dhatu_data['pada'],
        })
    return stems


def get_root(form: str) -> list[dict]:
    """Look up the dhātu root(s) for a conjugated word form (IAST or Devanagari).

    Args:
        form: A conjugated Sanskrit verb form in IAST or Devanagari (e.g. ``'bhavati'`` or ``'भवति'``).

    Returns:
        A list of matching analyses. Each dict contains:
        ``dhatu``, ``gana``, ``meaning``, ``lakara``, ``pada``,
        ``purusha``, ``vacana``. Returns an empty list if no match.
    """
    norm = _normalize_to_iast(form)
    if not norm:
        return []
    return [dict(entry) for entry in _build_index().get(norm, [])]


def get_root_summary(form: str) -> list[str]:
    """Return human-readable summaries for a conjugated form."""
    results = get_root(form)
    summaries = []
    for r in results:
        summaries.append(
            f"√{r['dhatu']} ({r['meaning']}) — "
            f"{r['lakara']}, {r['purusha']} puruṣa, "
            f"{r['vacana']}, {r['pada']}"
        )
    return summaries


def _score_semantic_context(
    candidate: dict[str, Any],
    context_tokens: set[str],
    context_raw: str,
) -> tuple[float, list[str]]:
    """Compute semantic & tense compatibility boost from surrounding context."""
    if not context_tokens:
        return 0.0, []

    reasons: list[str] = []
    boost = 0.0

    # 1. Meaning / gloss overlap (prioritizing idiomatic upasarga-shifted meaning)
    effective_meaning = candidate.get('effective_meaning') or candidate.get('meaning', '')
    meaning_tokens = _tokenize_semantics(effective_meaning)
    upasarga_sense = candidate.get('upasarga_sense', '')
    if upasarga_sense:
        meaning_tokens |= _tokenize_semantics(upasarga_sense)

    overlap = context_tokens & meaning_tokens
    if overlap:
        # Cosine-style overlap normalized by sqrt(|meaning|)
        sim = len(overlap) / max(1.0, math.sqrt(len(meaning_tokens) * min(len(context_tokens), 8)))
        boost += min(1.8, sim * 2.4)
        reasons.append(f"semantic match ({', '.join(sorted(overlap)[:3])})")

    # 2. Idiomatic upasarga-root pair bonus when context matches shifted meaning
    if candidate.get('idiomatic_shift') and overlap:
        boost += 0.65
        reasons.append(f"idiomatic {candidate['upasarga']}+√{candidate['dhatu']} sense")

    # 3. Lakāra tense/mood cue match
    lakara = candidate.get('lakara', '')
    cues = LAKARA_CONTEXT_CUES.get(lakara, set())
    cue_hits = context_tokens & cues
    if cue_hits:
        boost += 0.45
        reasons.append(f"{lakara} cue ({', '.join(sorted(cue_hits)[:2])})")
    if lakara == 'loṭ' and '!' in context_raw:
        boost += 0.35
        reasons.append('imperative punctuation')

    return boost, reasons


@functools.cache
def _build_periphrastic_aux_suffixes() -> tuple[tuple[str, str, str, str, str], ...]:
    """Build (suffix, aux_root, pada, purusha, vacana) for ām-liṭ periphrastic perfect."""
    purusha_keys = ['prathama', 'madhyama', 'uttama']
    vacana_keys = ['ekavacana', 'dvivacana', 'bahuvacana']
    entries: list[tuple[str, str, str, str, str]] = []

    aux_connectors: dict[str, tuple[str, ...]] = {
        'bhū': ('ām', 'āṃ'),
        'kṛ': ('āñ', 'āṃ', 'ām', 'ān'),
        'as': ('ām',),
    }

    for aux_root, connectors in aux_connectors.items():
        pada_tables = SPECIAL_LIT_TABLES.get(aux_root, {})
        for pada, grid in pada_tables.items():
            for p_idx, p_key in enumerate(purusha_keys):
                for v_idx, v_key in enumerate(vacana_keys):
                    aux_form = grid[p_idx][v_idx]
                    for conn in connectors:
                        entries.append((conn + aux_form, aux_root, pada, p_key, v_key))

    entries.sort(key=lambda x: -len(x[0]))
    return tuple(entries)


def _reverse_causative_candidates(base: str) -> list[tuple[str, bool]]:
    """Map a pre-ām base (e.g. ``janay``, ``coray``, ``kāray``, ``ās``) to ``(dhatu, is_causative)``."""
    results: list[tuple[str, bool]] = []
    seen: set[str] = set()

    def _add(root: str, is_caus: bool) -> None:
        if root in DHATU_DATA and root not in seen:
            seen.add(root)
            results.append((root, is_caus))

    # 1. Exact Gaṇa 10 (curādi) stem match: e.g. coray + a = coraya → cur
    stem_with_a = base + 'a'
    for root, spec_stem in SPECIAL_STEMS.items():
        if spec_stem == stem_with_a and DHATU_DATA.get(root, {}).get('gana') == 10:
            _add(root, False)

    # 2. Direct non-causative root match (e.g. āsāñcakre → ās, īkṣāñcakre → īkṣ, vidāñcakāra → vid)
    _add(base, False)

    # 3. Causative (ṇic) or Gaṇa 10 '-ay-' suffix stripping + vṛddhi/guṇa reversal
    if base.endswith('ay') and len(base) >= 4:
        core = base[:-2]
        is_gana10 = DHATU_DATA.get(core, {}).get('gana') == 10
        _add(core, not is_gana10)

        # Irregular/special -āp- causatives: sthāpay → sthā, dāpay → dā, jñāpay → jñā
        if core.endswith('āp') and len(core) >= 3:
            _add(core[:-1], True)

        # Reverse vṛddhi / guṇa vowel strengthening on the causative core
        # Order: multi-char diphthongs/sequences first, then single vowels
        replacements = (
            ('āv', 'ū'), ('āv', 'u'),
            ('āy', 'ī'), ('āy', 'i'),
            ('ār', 'ṛ'), ('ar', 'ṛ'),
            ('ā', 'a'),
            ('o', 'u'), ('o', 'ū'),
            ('e', 'i'), ('e', 'ī'),
            ('ai', 'i'), ('au', 'u'),
        )
        for src, dst in replacements:
            idx = core.find(src)
            if idx != -1:
                cand = core[:idx] + dst + core[idx + len(src):]
                cand_g10 = DHATU_DATA.get(cand, {}).get('gana') == 10
                _add(cand, not cand_g10)

    return results


def _periphrastic_lit_lookup(
    iast_remainder: str,
    upa_iast: str | None,
    upa_deva: str | None,
    upa_sense: str,
) -> list[dict[str, Any]]:
    """Analyze Sanskrit periphrastic perfect (ām-liṭ: ``-āmbabhūva``, ``-āñcakāra``, ``-āmāsa``)."""
    candidates: list[dict[str, Any]] = []
    for suf, aux_root, pada, purusha, vacana in _build_periphrastic_aux_suffixes():
        if not iast_remainder.endswith(suf) or len(iast_remainder) <= len(suf) + 1:
            continue
        base = iast_remainder[:-len(suf)]
        matched_roots = _reverse_causative_candidates(base)
        if not matched_roots:
            continue

        for root, is_causative in matched_roots:
            info = DHATU_DATA[root]
            shifted = UPASARGA_MEANING_SHIFTS.get((upa_iast, root)) if upa_iast else None
            base_score = 0.98 if upa_iast is None else (0.97 if shifted else 0.93)
            candidates.append({
                'dhatu': root,
                'dhatu_deva': iast_to_devanagari(root),
                'gana': info['gana'],
                'gana_name': GANA_NAMES.get(info['gana'], ''),
                'meaning': info['meaning'],
                'effective_meaning': shifted or info['meaning'],
                'idiomatic_shift': bool(shifted),
                'upasarga': upa_iast,
                'upasarga_deva': upa_deva,
                'upasarga_sense': upa_sense,
                'lakara': 'liṭ',
                'pada': pada,
                'purusha': purusha,
                'vacana': vacana,
                'form': iast_remainder,
                'form_deva': iast_to_devanagari(iast_remainder),
                'stem': base,
                'suffix': suf,
                'auxiliary': aux_root,
                'is_causative': is_causative,
                'match_type': 'periphrastic_lit',
                'morph_score': base_score,
            })
        if candidates:
            break
    return candidates


def _morphological_fallback(
    iast_remainder: str,
    upa_iast: str | None,
    upa_deva: str | None,
    upa_sense: str,
) -> list[dict[str, Any]]:
    """Reverse Pāṇinian suffix + augment stripper for forms not in the exact index."""
    candidates: list[dict[str, Any]] = []
    stem_catalog = _build_stem_catalog()

    for suf, lakara, pada, purusha, vacana in _FALLBACK_SUFFIXES:
        if not iast_remainder.endswith(suf) or len(iast_remainder) <= len(suf) + 1:
            continue
        raw_stem = iast_remainder[:-len(suf)]
        # Strip imperfect aṭ-augment for laṅ
        if lakara == 'laṅ' and raw_stem.startswith('a') and len(raw_stem) >= 3:
            raw_stem = raw_stem[1:]
        # Strip trailing thematic vowel -a for stem comparison
        bare_stem = raw_stem[:-1] if raw_stem.endswith('a') and len(raw_stem) >= 3 else raw_stem

        for item in stem_catalog:
            cat_stem = item['stem']
            cat_bare = cat_stem[:-1] if cat_stem.endswith('a') and len(cat_stem) >= 3 else cat_stem
            dist = min(
                _levenshtein(raw_stem, cat_stem),
                _levenshtein(bare_stem, cat_bare),
                _levenshtein(bare_stem, item['dhatu'].lower()),
            )
            max_len = max(len(raw_stem), len(cat_stem), 1)
            sim = 1.0 - (dist / max_len)
            if sim < 0.62:
                continue

            shifted = UPASARGA_MEANING_SHIFTS.get((upa_iast, item['dhatu'])) if upa_iast else None
            candidates.append({
                'dhatu': item['dhatu'],
                'dhatu_deva': item['dhatu_deva'],
                'gana': item['gana'],
                'gana_name': item['gana_name'],
                'meaning': item['meaning'],
                'effective_meaning': shifted or item['meaning'],
                'idiomatic_shift': bool(shifted),
                'upasarga': upa_iast,
                'upasarga_deva': upa_deva,
                'upasarga_sense': upa_sense,
                'lakara': lakara,
                'pada': pada,
                'purusha': purusha,
                'vacana': vacana,
                'form': iast_remainder,
                'form_deva': iast_to_devanagari(iast_remainder),
                'stem': raw_stem,
                'suffix': suf,
                'match_type': 'morphological_fallback',
                'morph_score': round(0.45 + sim * 0.35, 3),
            })
        if candidates:
            break

    return candidates


def trace(
    form: str,
    context: str | None = None,
    *,
    top_k: int = 5,
) -> list[dict[str, Any]]:
    """Trace an inflected Sanskrit verbal form back to its most likely dhātu root(s).

    Supports Devanagari or IAST input, peels Sanskrit *upasargas* (preverbs) with
    common sandhi reversal, queries the exact reverse conjugation index, falls back
    to reverse Pāṇinian suffix/augment stripping, and ranks candidates using optional
    semantic ``context``.

    Args:
        form: Conjugated verbal form in Devanagari or IAST (e.g. ``'अनुभवति'``, ``'bhavati'``).
        context: Optional semantic/sentence context in English or Sanskrit to rank ambiguous roots.
        top_k: Maximum number of ranked root candidates to return (default 5).

    Returns:
        Ranked list of candidate dicts containing ``dhatu``, ``dhatu_deva``, ``upasarga``,
        ``upasarga_deva``, ``lakara``, ``pada``, ``purusha``, ``vacana``, ``meaning``,
        ``effective_meaning``, ``match_type``, ``probability``, ``confidence``, and ``reasons``.
    """
    norm = _normalize_to_iast(form)
    if not norm:
        return []

    index = _build_index()
    splits = _peel_upasargas(norm)
    context_raw = (context or '').strip()
    context_tokens = _tokenize_semantics(context_raw)

    raw_candidates: list[dict[str, Any]] = []
    seen_keys: set[tuple] = set()

    # 1. Exact index lookup over bare form + upasarga-peeled forms
    for upa_iast, upa_deva, upa_sense, rem in splits:
        hits = index.get(rem, [])
        for h in hits:
            dedup_key = (h['dhatu'], upa_iast, h['lakara'], h['pada'], h['purusha'], h['vacana'])
            if dedup_key in seen_keys:
                continue
            seen_keys.add(dedup_key)

            shifted = UPASARGA_MEANING_SHIFTS.get((upa_iast, h['dhatu'])) if upa_iast else None
            # Exact bare match starts at 1.0; exact upasarga+root match starts at 0.96 (0.99 if idiomatic)
            base_score = 1.0 if upa_iast is None else (0.99 if shifted else 0.94)
            raw_candidates.append({
                **h,
                'input_form': norm,
                'input_form_deva': iast_to_devanagari(norm),
                'upasarga': upa_iast,
                'upasarga_deva': upa_deva,
                'upasarga_sense': upa_sense,
                'effective_meaning': shifted or h['meaning'],
                'idiomatic_shift': bool(shifted),
                'match_type': 'exact_upasarga' if upa_iast else 'exact',
                'morph_score': base_score,
            })

    # 1b. Periphrastic perfect (ām-liṭ: -āmbabhūva, -āñcakāra, -āmāsa) with optional ṇic causative
    if not raw_candidates:
        for upa_iast, upa_deva, upa_sense, rem in splits:
            for cand in _periphrastic_lit_lookup(rem, upa_iast, upa_deva, upa_sense):
                dedup_key = (cand['dhatu'], upa_iast, cand['lakara'], cand['pada'], cand['purusha'], cand['vacana'])
                if dedup_key in seen_keys:
                    continue
                seen_keys.add(dedup_key)
                cand['input_form'] = norm
                cand['input_form_deva'] = iast_to_devanagari(norm)
                raw_candidates.append(cand)

    # 2. Reverse Pāṇinian morphological fallback if no exact index matches
    if not raw_candidates:
        for upa_iast, upa_deva, upa_sense, rem in splits:
            for cand in _morphological_fallback(rem, upa_iast, upa_deva, upa_sense):
                dedup_key = (cand['dhatu'], upa_iast, cand['lakara'], cand['pada'], cand['purusha'], cand['vacana'])
                if dedup_key in seen_keys:
                    continue
                seen_keys.add(dedup_key)
                cand['input_form'] = norm
                cand['input_form_deva'] = iast_to_devanagari(norm)
                raw_candidates.append(cand)

    if not raw_candidates:
        return []

    # 3. Combine morphological prior + semantic context score
    scored: list[dict[str, Any]] = []
    for cand in raw_candidates:
        sem_boost, sem_reasons = _score_semantic_context(cand, context_tokens, context_raw)
        if cand['match_type'] == 'exact_upasarga':
            primary_reason = f"exact match ({cand['upasarga']}+√{cand['dhatu']})"
        elif cand['match_type'] == 'exact':
            primary_reason = 'exact conjugation match'
        elif cand['match_type'] == 'periphrastic_lit':
            nic_tag = 'ṇic + ' if cand.get('is_causative') else ''
            primary_reason = f"periphrastic perfect ({nic_tag}ām + √{cand.get('auxiliary', 'bhū')} liṭ)"
        else:
            primary_reason = 'Pāṇinian suffix/stem match'
        reasons = [primary_reason]
        reasons.extend(sem_reasons)

        # Log-linear logit combining morphological fidelity and semantic alignment
        logit = cand['morph_score'] * 3.2 + sem_boost * 2.2
        scored.append({
            **cand,
            'semantic_score': round(sem_boost, 3),
            'reasons': reasons,
            '_logit': logit,
        })

    scored.sort(key=lambda c: (-c['_logit'], -c['morph_score'], c['dhatu']))
    top = scored[: max(1, int(top_k))]

    # Softmax posterior probability over top_k candidates
    max_logit = max(c['_logit'] for c in top)
    exps = [math.exp(c['_logit'] - max_logit) for c in top]
    total_exp = sum(exps) or 1.0

    results: list[dict[str, Any]] = []
    for cand, e_val in zip(top, exps):
        prob = round(e_val / total_exp, 4)
        # Calibrated confidence reflects both posterior share and morphological fidelity
        tier_scale = 0.98 if cand['match_type'].startswith('exact') else (0.96 if cand['match_type'] == 'periphrastic_lit' else 0.78)
        conf = round(min(0.99, prob * tier_scale), 3)
        clean = {k: v for k, v in cand.items() if k != '_logit'}
        clean['probability'] = prob
        clean['confidence'] = conf
        results.append(clean)

    return results
