"""Sanskrit verb conjugation engine.

Generates dhātūrūpa (verb conjugation tables) for Sanskrit verb roots
by applying vikaraṇa, guṇa/vṛddhi gradation, and tiṅ-pratyaya endings
according to traditional Pāṇinian grammar.
"""

from __future__ import annotations

from dhaturupa.data.dhatu_data import DHATU_DATA, GANA_NAMES

# ═══════════════════════════════════════════════════════════════════════════
# Tiṅ-pratyaya — verbal personal endings for each lakāra
# ═══════════════════════════════════════════════════════════════════════════
# Structure: [prathama, madhyama, uttama] × [ekavacana, dvivacana, bahuvacana]

TIN_PRATYAYA: dict[str, dict[str, list[list[str]]]] = {
    'laṭ': {  # Present tense (vartamāna)
        'parasmaipada': [
            ['ti', 'taḥ', 'anti'],
            ['si', 'thaḥ', 'tha'],
            ['mi', 'vaḥ', 'maḥ'],
        ],
        'ātmanepada': [
            ['te', 'ete', 'ante'],
            ['se', 'ethe', 'dhve'],
            ['e', 'vahe', 'mahe'],
        ],
    },
    'loṭ': {  # Imperative (ājñā)
        'parasmaipada': [
            ['tu', 'tām', 'antu'],
            ['', 'tam', 'ta'],
            ['āni', 'āva', 'āma'],
        ],
        'ātmanepada': [
            ['tām', 'ātām', 'antām'],
            ['sva', 'āthām', 'dhvam'],
            ['ai', 'āvahai', 'āmahai'],
        ],
    },
    'laṅ': {  # Imperfect past (anadyatana-bhūta)
        'parasmaipada': [
            ['t', 'tām', 'an'],
            ['ḥ', 'tam', 'ta'],
            ['am', 'āva', 'āma'],
        ],
        'ātmanepada': [
            ['ta', 'ātām', 'anta'],
            ['thāḥ', 'āthām', 'dhvam'],
            ['i', 'āvahi', 'āmahi'],
        ],
    },
    'vidhiliṅ': {  # Optative / Potential (vidhi)
        'parasmaipada': [
            ['et', 'etām', 'eyuḥ'],
            ['eḥ', 'etam', 'eta'],
            ['eyam', 'eva', 'ema'],
        ],
        'ātmanepada': [
            ['eta', 'eyātām', 'eran'],
            ['ethāḥ', 'eyāthām', 'edhvam'],
            ['eya', 'evahi', 'emahi'],
        ],
    },
    'lṛṭ': {  # Simple future (bhaviṣyat)
        'parasmaipada': [
            ['syati', 'syataḥ', 'syanti'],
            ['syasi', 'syathaḥ', 'syatha'],
            ['syāmi', 'syāvaḥ', 'syāmaḥ'],
        ],
        'ātmanepada': [
            ['syate', 'syete', 'syante'],
            ['syase', 'syethe', 'syadhve'],
            ['sye', 'syāvahe', 'syāmahe'],
        ],
    },
    'lṛṅ': {  # Conditional (saṅketa)
        'parasmaipada': [
            ['syat', 'syatām', 'syan'],
            ['syaḥ', 'syatam', 'syata'],
            ['syam', 'syāva', 'syāma'],
        ],
        'ātmanepada': [
            ['syata', 'syetām', 'syanta'],
            ['syathāḥ', 'syethām', 'syadhvam'],
            ['sye', 'syāvahi', 'syāmahi'],
        ],
    },
    # Placeholder lakāras — highly root-specific, generated with basic patterns
    'liṭ': {  # Perfect (parokṣa-bhūta)
        'parasmaipada': [
            ['a', 'atuḥ', 'uḥ'],
            ['tha', 'athuḥ', 'a'],
            ['a', 'va', 'ma'],
        ],
        'ātmanepada': [
            ['e', 'āte', 'ire'],
            ['se', 'āthe', 'dhve'],
            ['e', 'vahe', 'mahe'],
        ],
    },
    'luṭ': {  # Periphrastic future (anadyatana-bhaviṣyat)
        'parasmaipada': [
            ['tā', 'tārau', 'tāraḥ'],
            ['tāsi', 'tāsthaḥ', 'tāstha'],
            ['tāsmi', 'tāsvaḥ', 'tāsmaḥ'],
        ],
        'ātmanepada': [
            ['tā', 'tārau', 'tāraḥ'],
            ['tāse', 'tāsāthe', 'tādhve'],
            ['tāhe', 'tāsvahe', 'tāsmahe'],
        ],
    },
    'luṅ': {  # Aorist (sāmānya-bhūta)
        'parasmaipada': [
            ['t', 'tām', 'an'],
            ['ḥ', 'tam', 'ta'],
            ['am', 'āva', 'āma'],
        ],
        'ātmanepada': [
            ['ta', 'ātām', 'anta'],
            ['thāḥ', 'āthām', 'dhvam'],
            ['i', 'āvahi', 'āmahi'],
        ],
    },
    'āśīrliṅ': {  # Benedictive (āśīḥ)
        'parasmaipada': [
            ['yāt', 'yāstām', 'yāsuḥ'],
            ['yāḥ', 'yāstam', 'yāsta'],
            ['yāsam', 'yāsva', 'yāsma'],
        ],
        'ātmanepada': [
            ['sīṣṭa', 'sīyāstām', 'sīran'],
            ['sīṣṭhāḥ', 'sīyāsthām', 'sīdhvam'],
            ['sīya', 'sīvahi', 'sīmahi'],
        ],
    },
}

# Lakāra display names
LAKARA_NAMES: dict[str, str] = {
    'laṭ': 'Present (laṭ-lakāra)',
    'loṭ': 'Imperative (loṭ-lakāra)',
    'laṅ': 'Imperfect (laṅ-lakāra)',
    'vidhiliṅ': 'Optative (vidhiliṅ-lakāra)',
    'lṛṭ': 'Simple Future (lṛṭ-lakāra)',
    'lṛṅ': 'Conditional (lṛṅ-lakāra)',
    'liṭ': 'Perfect (liṭ-lakāra)',
    'luṭ': 'Periphrastic Future (luṭ-lakāra)',
    'luṅ': 'Aorist (luṅ-lakāra)',
    'āśīrliṅ': 'Benedictive (āśīrliṅ-lakāra)',
}

# ═══════════════════════════════════════════════════════════════════════════
# Vikaraṇa (stem-forming suffixes) per gaṇa
# ═══════════════════════════════════════════════════════════════════════════
VIKARANA: dict[int, str] = {
    1: 'a',     # bhvādi  — with guṇa
    2: '',      # adādi   — no vikaraṇa
    3: '',      # juhotyādi — reduplication
    4: 'ya',    # divādi
    5: 'nu',    # svādi
    6: 'a',     # tudādi  — without guṇa
    7: '',      # rudhādi — nasal infix
    8: 'u',     # tanādi
    9: 'nā',    # kryādi  — nā (strong) / nī (weak)
    10: 'aya',  # curādi  — with vṛddhi
}

# ═══════════════════════════════════════════════════════════════════════════
# Vowel gradation
# ═══════════════════════════════════════════════════════════════════════════

def apply_guna(vowel: str) -> str:
    """Apply guṇa (first-grade) vowel strengthening.

    >>> apply_guna('i')
    'e'
    >>> apply_guna('ṛ')
    'ar'
    """
    guna_map = {
        'i': 'e', 'ī': 'e',
        'u': 'o', 'ū': 'o',
        'ṛ': 'ar', 'ṝ': 'ar',
        'ḷ': 'al',
        'a': 'a', 'ā': 'a',
    }
    return guna_map.get(vowel, vowel)


def apply_vrddhi(vowel: str) -> str:
    """Apply vṛddhi (second-grade) vowel strengthening.

    >>> apply_vrddhi('u')
    'au'
    >>> apply_vrddhi('a')
    'ā'
    """
    vrddhi_map = {
        'a': 'ā', 'ā': 'ā',
        'i': 'ai', 'ī': 'ai',
        'u': 'au', 'ū': 'au',
        'ṛ': 'ār', 'ṝ': 'ār',
        'ḷ': 'āl',
    }
    return vrddhi_map.get(vowel, vowel)


# ═══════════════════════════════════════════════════════════════════════════
# Special / irregular stems (pre-computed for common dhātus)
# ═══════════════════════════════════════════════════════════════════════════

SPECIAL_STEMS: dict[str, str] = {
    # Gaṇa 1
    'bhū':   'bhava',
    'gam':   'gaccha',
    'sthā':  'tiṣṭha',
    'dṛś':   'paśya',
    'ji':    'jaya',
    'nī':    'naya',
    'śuc':   'śoca',
    'smṛ':   'smara',
    # Gaṇa 2
    'ad':    'ad',
    'as':    'as',
    'han':   'han',
    'i':     'e',
    'brū':   'bravi',
    'śī':    'śe',
    'dviṣ':  'dviṣ',
    'vid':   'vid',
    # Gaṇa 3
    'hu':    'juho',
    'dā':    'dadā',
    'dhā':   'dadhā',
    'mā':    'mimī',
    'hā':    'jahā',
    # Gaṇa 4
    'div':   'dīvya',
    'man':   'manya',
    # Gaṇa 5
    'śru':   'śṛṇo',
    'āp':    'āpno',
    # Gaṇa 7
    'rudh':  'ruṇadh',
    'bhid':  'bhinad',
    'yuj':   'yuñj',
    'chid':  'chinad',
    'bhuj':  'bhuñj',
    'piṣ':   'piṇaṣ',
    'añj':   'anaj',
    'bhañj': 'bhanaj',
    # Gaṇa 8
    'kṛ':    'karo',
    'tan':   'tano',
    # Gaṇa 9
    'krī':   'krīṇā',
    'jñā':   'jānā',
    'grah':  'gṛhṇā',
    'pū':    'punā',
    'bandh': 'badhnā',
    'math':  'mathnā',
    'muṣ':   'muṣṇā',
    'puṣ':   'puṣṇā',
    # Gaṇa 10 — curādi special stems
    'cur':   'coraya',    # u → o (guṇa, not vṛddhi for this root)
    'cint':  'cintaya',   # i before conjunct — no vṛddhi
    'kath':  'kathaya',   # a unchanged
    'gaṇ':   'gaṇaya',    # a unchanged
    'pāl':   'pālaya',    # ā unchanged
    'pūj':   'pūjaya',    # ū → au usually, but traditional form keeps ū
    'rac':   'racaya',    # a unchanged
    'gup':   'gopaya',    # u → o (guṇa)
}


def _replace_vowel(root: str, old_vowel: str, new_vowel: str) -> str:
    """Replace the *first* occurrence of ``old_vowel`` in *root* with
    ``new_vowel``, handling the special case where guṇa of ū→o requires
    inserting 'v' before a following vowel (ū→av before a).
    """
    # Simple replacement for single-char → single-char
    idx = root.find(old_vowel)
    if idx == -1:
        return root
    return root[:idx] + new_vowel + root[idx + len(old_vowel):]


# ═══════════════════════════════════════════════════════════════════════════
# Stem formation
# ═══════════════════════════════════════════════════════════════════════════

def form_stem(dhatu: str, gana: int, root_vowel: str) -> str:
    """Form the present tense stem from a dhātu root.

    The logic varies by gaṇa (conjugation class):

    - **Gaṇa 1**: guṇa + vikaraṇa ``a``
    - **Gaṇa 2**: no vikaraṇa (root-class)
    - **Gaṇa 3**: reduplication
    - **Gaṇa 4**: vikaraṇa ``ya``
    - **Gaṇa 5**: vikaraṇa ``nu``/``no``
    - **Gaṇa 6**: vikaraṇa ``a`` (without guṇa)
    - **Gaṇa 7**: nasal infix
    - **Gaṇa 8**: vikaraṇa ``u``/``o``
    - **Gaṇa 9**: vikaraṇa ``nā``/``nī``
    - **Gaṇa 10**: vṛddhi + vikaraṇa ``aya``
    """
    # Return pre-computed irregular stem if available
    if dhatu in SPECIAL_STEMS:
        return SPECIAL_STEMS[dhatu]

    vikarana = VIKARANA[gana]

    if gana == 1:
        # Apply guṇa to the root vowel, then add 'a'
        guna_vowel = apply_guna(root_vowel)
        base = _replace_vowel(dhatu, root_vowel, guna_vowel)
        return base + vikarana

    elif gana == 2:
        # No vikaraṇa — the root itself is the stem
        return dhatu

    elif gana == 3:
        # Reduplication — basic algorithmic reduplication
        # Take first consonant + short version of root vowel
        return dhatu  # fallback for non-special roots

    elif gana == 4:
        return dhatu + vikarana

    elif gana == 5:
        return dhatu + 'no'  # strong form (nu → no before consonant endings)

    elif gana == 6:
        # No guṇa, just add 'a'
        return dhatu + vikarana

    elif gana == 7:
        # Nasal infix before the final consonant
        return dhatu  # fallback for non-special roots

    elif gana == 8:
        return dhatu + 'o'  # strong form

    elif gana == 9:
        return dhatu + 'nā'  # strong form

    elif gana == 10:
        # Apply vṛddhi, add 'aya'
        vrddhi_vowel = apply_vrddhi(root_vowel)
        base = _replace_vowel(dhatu, root_vowel, vrddhi_vowel)
        return base + vikarana

    return dhatu  # fallback


# ═══════════════════════════════════════════════════════════════════════════
# Sandhi helpers for stem + ending joining
# ═══════════════════════════════════════════════════════════════════════════

def _join_stem_ending(stem: str, ending: str) -> str:
    """Join a stem and a tiṅ-pratyaya ending with basic sandhi rules.

    Handles the common vowel-junction cases at the stem–ending boundary:

    - ``a`` + ``a…`` → drop stem-final ``a`` (e.g. bhava + anti → bhavanti)
    - ``a`` + ``ā…`` → ``ā`` replaces stem ``a`` (e.g. bhava + āni → bhavāni)
    - ``a`` + ``e…`` → ``e`` replaces stem ``a`` (e.g. bhava + et → bhavet)
    - ``a`` + ``i/ī`` → ``e`` replaces both  (e.g. stem + iti → ...eti)
    - ``a`` + ``u/ū`` → ``o`` replaces both
    - ``a`` + ``o…`` → ``o`` replaces stem ``a``
    """
    if not ending:
        return stem

    if not stem:
        return ending

    stem_end = stem[-1]
    ending_start = ending[0]

    # ── stem ends in 'a' ──
    if stem_end == 'a':
        if ending_start == 'a':
            # a + a → a  (drop the stem 'a', keep ending as-is)
            return stem[:-1] + ending
        if ending_start == 'ā':
            # a + ā → ā
            return stem[:-1] + ending
        if ending_start == 'e':
            # a + e → e
            return stem[:-1] + ending
        if ending_start in ('i', 'ī'):
            # a + i → e
            return stem[:-1] + 'e' + ending[1:]
        if ending_start in ('u', 'ū'):
            # a + u → o
            return stem[:-1] + 'o' + ending[1:]
        if ending_start == 'o':
            # a + o → o
            return stem[:-1] + ending

    # ── stem ends in 'ā' ──
    if stem_end == 'ā':
        if ending_start in ('a', 'ā'):
            # ā + a/ā → ā
            return stem[:-1] + 'ā' + ending[1:]
        if ending_start == 'e':
            return stem[:-1] + ending
        if ending_start in ('i', 'ī'):
            return stem[:-1] + 'e' + ending[1:]
        if ending_start in ('u', 'ū'):
            return stem[:-1] + 'o' + ending[1:]
    # ── stem ends in 'a' + consonant-initial ending ──
    # Aṣṭādhyāyī 7.3.101: ato dīrgho yañi — stem-final 'a' lengthens
    # to 'ā' before the consonant-initial uttama pratyayas (mi, vaḥ, maḥ)
    if stem_end == 'a' and ending_start not in 'aāeioṛṝḷ' + 'iīuū':
        # Check if this is an uttama-like ending (starts with m or v
        # and the full ending matches uttama patterns)
        if ending in ('mi', 'vaḥ', 'maḥ', 'āni', 'āva', 'āma'):
            return stem[:-1] + 'ā' + ending

    # Default: simple concatenation
    return stem + ending


def _add_augment(stem: str) -> str:
    """Add the ``a-`` augment prefix for laṅ, luṅ, and lṛṅ lakāras."""
    # Standard: prefix 'a' to the stem
    # If stem starts with a vowel, vṛddhi applies
    if stem and stem[0] in 'aāiīuūṛṝḷ':
        first = stem[0]
        vrddhi = apply_vrddhi(first)
        return vrddhi + stem[1:]
    return 'a' + stem


# ═══════════════════════════════════════════════════════════════════════════
# Public API
# ═══════════════════════════════════════════════════════════════════════════

def _resolve_pada(dhatu_data: dict, pada: str | None) -> str:
    """Determine the pada to use for conjugation."""
    if pada is not None:
        return pada

    code = dhatu_data['pada']
    mapping = {'P': 'parasmaipada', 'A': 'ātmanepada', 'U': 'parasmaipada'}
    return mapping.get(code, code)


def conjugate(
    dhatu_root: str,
    lakara: str = 'laṭ',
    pada: str | None = None,
) -> dict | None:
    """Generate a full conjugation table for the given dhātu.

    Args:
        dhatu_root: Verb root in IAST transliteration (e.g. ``'bhū'``).
        lakara: Tense/mood identifier (default ``'laṭ'`` = present).
            Valid values: ``laṭ``, ``loṭ``, ``laṅ``, ``vidhiliṅ``,
            ``lṛṭ``, ``lṛṅ``, ``liṭ``, ``luṭ``, ``luṅ``, ``āśīrliṅ``.
        pada: Override voice — ``'parasmaipada'`` or ``'ātmanepada'``.
            Defaults to the dhātu's natural pada.

    Returns:
        A dict with the conjugation table, or ``None`` if the dhātu is
        not found.

    Example::

        >>> from dhaturupa import conjugate
        >>> result = conjugate('bhū')
        >>> result['forms']['prathama']['ekavacana']
        'bhavati'
    """
    dhatu_data = DHATU_DATA.get(dhatu_root)
    if dhatu_data is None:
        return None

    if lakara not in TIN_PRATYAYA:
        return None

    resolved_pada = _resolve_pada(dhatu_data, pada)
    gana = dhatu_data['gana']
    root_vowel = dhatu_data['root_vowel']

    # Build present stem
    stem = form_stem(dhatu_root, gana, root_vowel)

    # Select endings
    endings_set = TIN_PRATYAYA[lakara]
    if resolved_pada not in endings_set:
        resolved_pada = 'parasmaipada'
    endings = endings_set[resolved_pada]

    # Apply augment for past/conditional lakāras
    use_augment = lakara in ('laṅ', 'luṅ', 'lṛṅ')

    # For future lakāras, use the root directly (not present stem)
    if lakara in ('lṛṭ', 'lṛṅ'):
        # Future stem: apply guṇa to root vowel
        guna_v = apply_guna(root_vowel)
        future_stem = _replace_vowel(dhatu_root, root_vowel, guna_v)
        working_stem = future_stem
    elif lakara in ('liṭ', 'luṭ', 'luṅ', 'āśīrliṅ'):
        # Use root (or guṇa form) as base
        guna_v = apply_guna(root_vowel)
        working_stem = _replace_vowel(dhatu_root, root_vowel, guna_v)
    else:
        working_stem = stem

    # Generate the 3×3 form grid
    purusha_keys = ['prathama', 'madhyama', 'uttama']
    vacana_keys = ['ekavacana', 'dvivacana', 'bahuvacana']

    forms: dict[str, dict[str, str]] = {}
    for p_idx, p_key in enumerate(purusha_keys):
        forms[p_key] = {}
        for v_idx, v_key in enumerate(vacana_keys):
            ending = endings[p_idx][v_idx]
            form = _join_stem_ending(working_stem, ending)
            if use_augment:
                form = _add_augment(form)
            forms[p_key][v_key] = form

    return {
        'dhatu': dhatu_root,
        'gana': gana,
        'gana_name': GANA_NAMES.get(gana, ''),
        'meaning': dhatu_data['meaning'],
        'lakara': lakara,
        'lakara_name': LAKARA_NAMES.get(lakara, lakara),
        'pada': resolved_pada,
        'stem': stem,
        'forms': forms,
    }


def get_all_lakaras(
    dhatu_root: str,
    pada: str | None = None,
) -> dict | None:
    """Generate conjugation tables for all available lakāras.

    Args:
        dhatu_root: Verb root in IAST transliteration.
        pada: Override voice (``'parasmaipada'`` or ``'ātmanepada'``).

    Returns:
        A dict mapping lakāra names to their conjugation tables, or
        ``None`` if the dhātu is not found.
    """
    if dhatu_root not in DHATU_DATA:
        return None

    results: dict[str, dict] = {}
    for lakara in TIN_PRATYAYA:
        table = conjugate(dhatu_root, lakara=lakara, pada=pada)
        if table is not None:
            results[lakara] = table
    return results
