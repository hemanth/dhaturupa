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


SPECIAL_WEAK_STEMS: dict[str, str] = {
    # Gaṇa 2
    'ad':   'ad',
    'as':   'as',
    'han':  'han',
    'brū':  'brūv',
    'vac':  'uc',
    # Gaṇa 3
    'hu':   'juhu',
    'dā':   'dad',
    'dhā':  'dadh',
    'hā':   'jah',
    'bhī':  'bibhī',
    # Gaṇa 5
    'śru':  'śṛṇu',
    'āp':   'āpnu',
    # Gaṇa 7
    'rudh': 'rundh',
    'bhid': 'bhind',
    'yuj':  'yuñj',
    'chid': 'chind',
    'bhuj': 'bhuñj',
    # Gaṇa 8
    'kṛ':   'kuru',
    'tan':  'tanu',
    # Gaṇa 9
    'krī':  'krīṇī',
    'jñā':  'jānī',
    'grah': 'gṛhṇī',
    'pū':   'punī',
    'bandh':'badhnī',
}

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
    'pā':    'piba',
    'pat':   'pata',
    'vṛt':   'varta',
    # Gaṇa 2
    'ad':    'ad',
    'as':    'as',
    'han':   'han',
    'i':     'e',
    'brū':   'bravi',
    'śī':    'śe',
    'dviṣ':  'dviṣ',
    'vid':   'vid',
    'yā':    'yā',
    'vac':   'vac',
    # Gaṇa 3
    'hu':    'juho',
    'dā':    'dadā',
    'dhā':   'dadhā',
    'mā':    'mimī',
    'hā':    'jahā',
    'bhī':   'bibhe',
    # Gaṇa 4
    'div':   'dīvya',
    'man':   'manya',
    'yudh':  'yudhya',
    # Gaṇa 5
    'śru':   'śṛṇo',
    'āp':    'āpno',
    # Gaṇa 7
    'rudh':  'ruṇadh',
    'bhid':  'bhinad',
    'yuj':   'yunaj',
    'chid':  'chinad',
    'bhuj':  'bhunaj',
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

def _get_strong_weak_stems(dhatu: str, gana: int, root_vowel: str) -> tuple[str, str]:
    """Return (strong_stem, weak_stem)."""
    if dhatu in SPECIAL_STEMS:
        strong = SPECIAL_STEMS[dhatu]
        weak = SPECIAL_WEAK_STEMS.get(dhatu, strong)
        return strong, weak

    vikarana = VIKARANA[gana]

    if gana == 1:
        guna_vowel = apply_guna(root_vowel)
        base = _replace_vowel(dhatu, root_vowel, guna_vowel)
        stem = base + vikarana
        return stem, stem

    elif gana == 2:
        guna_vowel = apply_guna(root_vowel)
        strong = _replace_vowel(dhatu, root_vowel, guna_vowel)
        return strong, dhatu

    elif gana == 3:
        if not dhatu:
            return dhatu, dhatu
        first_cons = dhatu[0] if dhatu[0] not in 'aāiīuūṛṝḷeo' else ''
        short_vowel = root_vowel
        if short_vowel in ('ā', 'e', 'ai'): short_vowel = 'a'
        elif short_vowel in ('ī',): short_vowel = 'i'
        elif short_vowel in ('ū', 'o', 'au'): short_vowel = 'u'
        elif short_vowel in ('ṝ',): short_vowel = 'ṛ'
        
        redup = first_cons + short_vowel
        weak = redup + dhatu
        guna_vowel = apply_guna(root_vowel)
        strong_base = _replace_vowel(dhatu, root_vowel, guna_vowel)
        strong = redup + strong_base
        return strong, weak

    elif gana == 4:
        stem = dhatu + vikarana
        return stem, stem

    elif gana == 5:
        return dhatu + 'no', dhatu + 'nu'

    elif gana == 6:
        stem = dhatu + vikarana
        return stem, stem

    elif gana == 7:
        if len(dhatu) > 1:
            strong = dhatu[:-1] + 'na' + dhatu[-1]
            weak = dhatu[:-1] + 'n' + dhatu[-1]
        else:
            strong = dhatu + 'na'
            weak = dhatu + 'n'
        return strong, weak

    elif gana == 8:
        return dhatu + 'o', dhatu + 'u'

    elif gana == 9:
        return dhatu + 'nā', dhatu + 'nī'

    elif gana == 10:
        guna_vowel = apply_guna(root_vowel)
        base = _replace_vowel(dhatu, root_vowel, guna_vowel)
        stem = base + vikarana
        return stem, stem

    return dhatu, dhatu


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
        if ending_start in 'aāiīuūṛṝḷeo':
            return stem[:-1] + 'av' + ending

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

    # ── stem ends in 'o' (gaṇa 5 strong 'no', gaṇa 8 strong 'o', special stems) ──
    if stem_end == 'o':
        if ending_start in 'aāiīuūeṛṝḷo':
            # o + vowel → av + vowel  (e.g. karo + anti → karavanti... 
            # but typically the weak stem is used for these positions)
            return stem[:-1] + 'av' + ending
        # o + consonant → keep o (default concatenation)

    # ── stem ends in 'u' or 'ū' (gaṇa 5 weak 'nu', gaṇa 8 weak 'u') ──
    if stem_end in ('u', 'ū'):
        if ending_start in 'aāiīuūeṛṝḷo':
            # u/ū + vowel → v + vowel  (e.g. kuru + anti → kurvanti)
            return stem[:-1] + 'v' + ending
        # u/ū + consonant → keep (default concatenation)

    # ── stem ends in 'ī' (gaṇa 9 weak 'nī') ──
    if stem_end == 'ī':
        if ending_start in 'aāiīuūeṛṝḷo':
            # ī + vowel → iy + vowel  (e.g. krīṇī + anti → krīṇīyanti... 
            # simplified: ī before vowel)
            return stem[:-1] + 'iy' + ending
        # ī + consonant → keep (default)

    # ── stem ends in 'a' + consonant-initial ending ──
    # Aṣṭādhyāyī 7.3.101: ato dīrgho yañi — stem-final 'a' lengthens
    # to 'ā' before the consonant-initial uttama pratyayas (mi, vaḥ, maḥ)
    if stem_end == 'a' and ending_start not in 'aāeioṛṝḷiīuū':
        if ending in ('mi', 'vaḥ', 'maḥ', 'vahe', 'mahe'):
            return stem[:-1] + 'ā' + ending

    # ── Internal consonant sandhi (hal-sandhi) at stem–ending boundary ──
    # Bartholomae's law (Pāṇini 8.2.40 jhaṣas tathor dho 'dhaḥ + 8.4.53 jhalāṃ jaś jhaśi):
    # voiced aspirate + t/th → voiced stop + dh (e.g. ruṇadh + ti → ruṇaddhi, rundh + taḥ → runddhaḥ)
    if stem.endswith(('dh', 'bh', 'gh')):
        lead = stem[:-2]
        asp = stem[-2:]
        voiced = {'dh': 'd', 'bh': 'b', 'gh': 'g'}[asp]
        unvoiced = {'dh': 't', 'bh': 'p', 'gh': 'k'}[asp]
        if ending.startswith('th'):
            return lead + voiced + 'dh' + ending[2:]
        if ending.startswith('t'):
            return lead + voiced + 'dh' + ending[1:]
        if ending.startswith('s'):
            if asp == 'gh':
                return lead + 'kṣ' + ending[1:]
            return lead + unvoiced + ending

    # Voiced dental stop d + t/th/s → tt/tth/ts (e.g. bhinad + ti → bhinatti, ad + ti → atti)
    if stem_end == 'd':
        if ending.startswith('th'):
            return stem[:-1] + 'tth' + ending[2:]
        if ending.startswith('t'):
            return stem[:-1] + 'tt' + ending[1:]
        if ending.startswith('s'):
            return stem[:-1] + 't' + ending

    # Palatal j/c + t/th/s → kt/kth/kṣ (e.g. yunaj + ti → yunakti, vac + ti → vakti)
    if stem_end in ('j', 'c'):
        if ending.startswith('th'):
            return stem[:-1] + 'kth' + ending[2:]
        if ending.startswith('t'):
            return stem[:-1] + 'kt' + ending[1:]
        if ending.startswith('s'):
            return stem[:-1] + 'kṣ' + ending[1:]

    # Retroflex/palatal sibilant ṣ/ś + t/th/s → ṣṭ/ṣṭh/kṣ (e.g. dviṣ + ti → dveṣṭi, piṇaṣ + ti → pinaṣṭi)
    if stem_end in ('ṣ', 'ś'):
        if ending.startswith('th'):
            return stem[:-1] + 'ṣṭh' + ending[2:]
        if ending.startswith('t'):
            return stem[:-1] + 'ṣṭ' + ending[1:]
        if ending.startswith('s'):
            return stem[:-1] + 'kṣ' + ending[1:]

    # Default: simple concatenation
    return stem + ending


# ═══════════════════════════════════════════════════════════════════════════
# Liṭ (Perfect / parokṣa-bhūta) canonical tables & abhyāsa reduplication
# ═══════════════════════════════════════════════════════════════════════════

SPECIAL_LIT_TABLES: dict[str, dict[str, list[list[str]]]] = {
    'bhū': {
        'parasmaipada': [
            ['babhūva', 'babhūvatuḥ', 'babhūvuḥ'],
            ['babhūvitha', 'babhūvathuḥ', 'babhūva'],
            ['babhūva', 'babhūviva', 'babhūvima'],
        ],
    },
    'kṛ': {
        'parasmaipada': [
            ['cakāra', 'cakratuḥ', 'cakruḥ'],
            ['cakartha', 'cakrathuḥ', 'cakra'],
            ['cakāra', 'cakṛva', 'cakṛma'],
        ],
        'ātmanepada': [
            ['cakre', 'cakrāte', 'cakrire'],
            ['cakṛṣe', 'cakrāthe', 'cakṛḍhve'],
            ['cakre', 'cakṛvahe', 'cakṛmahe'],
        ],
    },
    'as': {
        'parasmaipada': [
            ['āsa', 'āsatuḥ', 'āsuḥ'],
            ['āsitha', 'āsathuḥ', 'āsa'],
            ['āsa', 'āsiva', 'āsima'],
        ],
    },
    'gam': {
        'parasmaipada': [
            ['jagāma', 'jagmatuḥ', 'jagmuḥ'],
            ['jagantha', 'jagmathuḥ', 'jagma'],
            ['jagāma', 'jagmiva', 'jagmima'],
        ],
    },
    'vac': {
        'parasmaipada': [
            ['uvāca', 'ūcatuḥ', 'ūcuḥ'],
            ['uvaktha', 'ūcathuḥ', 'ūca'],
            ['uvāca', 'ūciva', 'ūcima'],
        ],
    },
    'dā': {
        'parasmaipada': [
            ['dadau', 'dadatuḥ', 'daduḥ'],
            ['daditha', 'dadathuḥ', 'dada'],
            ['dadau', 'dadiva', 'dadima'],
        ],
        'ātmanepada': [
            ['dade', 'dadāte', 'dadire'],
            ['dadiṣe', 'dadāthe', 'dadiḍhve'],
            ['dade', 'dadivahe', 'dadimahe'],
        ],
    },
    'dhā': {
        'parasmaipada': [
            ['dadhau', 'dadhatuḥ', 'dadhuḥ'],
            ['dadhitha', 'dadhathuḥ', 'dadha'],
            ['dadhau', 'dadhiva', 'dadhima'],
        ],
        'ātmanepada': [
            ['dadhe', 'dadhāte', 'dadhire'],
            ['dadhiṣe', 'dadhāthe', 'dadhiḍhve'],
            ['dadhe', 'dadhivahe', 'dadhimahe'],
        ],
    },
    'sthā': {
        'parasmaipada': [
            ['tasthau', 'tasthatuḥ', 'tasthuḥ'],
            ['tasthitha', 'tasthathuḥ', 'tastha'],
            ['tasthau', 'tasthiva', 'tasthima'],
        ],
    },
    'pā': {
        'parasmaipada': [
            ['papau', 'papatuḥ', 'papuḥ'],
            ['papitha', 'papathuḥ', 'papa'],
            ['papau', 'papiva', 'papima'],
        ],
    },
    'jñā': {
        'parasmaipada': [
            ['jajñau', 'jajñatuḥ', 'jajñuḥ'],
            ['jajñitha', 'jajñathuḥ', 'jajña'],
            ['jajñau', 'jajñiva', 'jajñima'],
        ],
        'ātmanepada': [
            ['jajñe', 'jajñāte', 'jajñire'],
            ['jajñiṣe', 'jajñāthe', 'jajñiḍhve'],
            ['jajñe', 'jajñivahe', 'jajñimahe'],
        ],
    },
    'dṛś': {
        'parasmaipada': [
            ['dadarśa', 'dadṛśatuḥ', 'dadṛśuḥ'],
            ['dadarśitha', 'dadṛśathuḥ', 'dadṛśa'],
            ['dadarśa', 'dadṛśiva', 'dadṛśima'],
        ],
    },
    'han': {
        'parasmaipada': [
            ['jaghāna', 'jaghnatuḥ', 'jaghnuḥ'],
            ['jaghantha', 'jaghnathuḥ', 'jaghna'],
            ['jaghāna', 'jaghniva', 'jaghnima'],
        ],
        'ātmanepada': [
            ['jaghne', 'jaghnāte', 'jaghnire'],
            ['jaghniṣe', 'jaghnāthe', 'jaghniḍhve'],
            ['jaghne', 'jaghnivahe', 'jaghnimahe'],
        ],
    },
    'jan': {
        'ātmanepada': [
            ['jajñe', 'jajñāte', 'jajñire'],
            ['jajñiṣe', 'jajñāthe', 'jajñiḍhve'],
            ['jajñe', 'jajñivahe', 'jajñimahe'],
        ],
    },
    'i': {
        'parasmaipada': [
            ['iyāya', 'īyatuḥ', 'īyuḥ'],
            ['iyayitha', 'īyathuḥ', 'īya'],
            ['iyāya', 'īyiva', 'īyima'],
        ],
    },
    'śru': {
        'parasmaipada': [
            ['śuśrāva', 'śuśruvatuḥ', 'śuśruvuḥ'],
            ['śuśrotha', 'śuśruvathuḥ', 'śuśruva'],
            ['śuśrāva', 'śuśruva', 'śuśruma'],
        ],
    },
    'nī': {
        'parasmaipada': [
            ['nināya', 'ninyatuḥ', 'ninyuḥ'],
            ['ninayitha', 'ninyathuḥ', 'ninya'],
            ['nināya', 'ninyiva', 'ninyima'],
        ],
        'ātmanepada': [
            ['ninye', 'ninyāte', 'ninyire'],
            ['ninyiṣe', 'ninyāthe', 'ninyiḍhve'],
            ['ninye', 'ninyivahe', 'ninyimahe'],
        ],
    },
    'ji': {
        'parasmaipada': [
            ['jigāya', 'jigyatuḥ', 'jigyuḥ'],
            ['jigayitha', 'jigyathuḥ', 'jigya'],
            ['jigāya', 'jigyiva', 'jigyima'],
        ],
    },
    'labh': {
        'ātmanepada': [
            ['lebhe', 'lebhāte', 'lebhire'],
            ['lebhiṣe', 'lebhāthe', 'lebhiḍhve'],
            ['lebhe', 'lebhivahe', 'lebhimahe'],
        ],
    },
    'man': {
        'ātmanepada': [
            ['mene', 'menāte', 'menire'],
            ['meniṣe', 'menāthe', 'meniḍhve'],
            ['mene', 'menivahe', 'menimahe'],
        ],
    },
    'pat': {
        'parasmaipada': [
            ['papāta', 'petatuḥ', 'petuḥ'],
            ['petitha', 'petathuḥ', 'peta'],
            ['papāta', 'petiva', 'petima'],
        ],
    },
    'vad': {
        'parasmaipada': [
            ['uvāda', 'ūdatuḥ', 'ūduḥ'],
            ['uvaditha', 'ūdathuḥ', 'ūda'],
            ['uvāda', 'ūdiva', 'ūdima'],
        ],
    },
    'vas': {
        'parasmaipada': [
            ['uvāsa', 'ūṣatuḥ', 'ūṣuḥ'],
            ['uvasitha', 'ūṣathuḥ', 'ūṣa'],
            ['uvāsa', 'ūṣiva', 'ūṣima'],
        ],
    },
    'grah': {
        'parasmaipada': [
            ['jagrāha', 'jagṛhatuḥ', 'jagṛhuḥ'],
            ['jagrahitha', 'jagṛhathuḥ', 'jagṛha'],
            ['jagrāha', 'jagṛhiva', 'jagṛhima'],
        ],
    },
    'āp': {
        'parasmaipada': [
            ['āpa', 'āpatuḥ', 'āpuḥ'],
            ['āpitha', 'āpathuḥ', 'āpa'],
            ['āpa', 'āpiva', 'āpima'],
        ],
    },
    'vid': {
        'parasmaipada': [
            ['viveda', 'vividatuḥ', 'vividuḥ'],
            ['viveditha', 'vividathuḥ', 'vivida'],
            ['viveda', 'vividiva', 'vividima'],
        ],
    },
    'rudh': {
        'parasmaipada': [
            ['rurodha', 'rurudhatuḥ', 'rurudhuḥ'],
            ['rurodhitha', 'rurudhathuḥ', 'rurudha'],
            ['rurodha', 'rurudhiva', 'rurudhima'],
        ],
        'ātmanepada': [
            ['rurudhe', 'rurudhāte', 'rurudhire'],
            ['rurudhiṣe', 'rurudhāthe', 'rurudhiḍhve'],
            ['rurudhe', 'rurudhivahe', 'rurudhimahe'],
        ],
    },
    'bhid': {
        'parasmaipada': [
            ['bibheda', 'bibhidatuḥ', 'bibhiduḥ'],
            ['bibheditha', 'bibhidathuḥ', 'bibhida'],
            ['bibheda', 'bibhidiva', 'bibhidima'],
        ],
    },
    'chid': {
        'parasmaipada': [
            ['ciccheda', 'cicchidatuḥ', 'cicchiduḥ'],
            ['ciccheditha', 'cicchidathuḥ', 'cicchida'],
            ['ciccheda', 'cicchidiva', 'cicchidima'],
        ],
    },
    'yuj': {
        'parasmaipada': [
            ['yuyoja', 'yuyujatuḥ', 'yuyujuḥ'],
            ['yuyojitha', 'yuyujathuḥ', 'yuyuja'],
            ['yuyoja', 'yuyujiva', 'yuyujima'],
        ],
        'ātmanepada': [
            ['yuyuje', 'yuyujāte', 'yuyujire'],
            ['yuyujiṣe', 'yuyujāthe', 'yuyujiḍhve'],
            ['yuyuje', 'yuyujivahe', 'yuyujimahe'],
        ],
    },
    'bhuj': {
        'parasmaipada': [
            ['bubhoja', 'bubhujatuḥ', 'bubhujuḥ'],
            ['bubhojitha', 'bubhujathuḥ', 'bubhuja'],
            ['bubhoja', 'bubhujiva', 'bubhujima'],
        ],
        'ātmanepada': [
            ['bubhuje', 'bubhujāte', 'bubhujire'],
            ['bubhujiṣe', 'bubhujāthe', 'bubhujiḍhve'],
            ['bubhuje', 'bubhujivahe', 'bubhujimahe'],
        ],
    },
    'smṛ': {
        'parasmaipada': [
            ['sasmāra', 'sasmaratuḥ', 'sasmaruḥ'],
            ['sasmartha', 'sasmarathuḥ', 'sasmara'],
            ['sasmāra', 'sasmariva', 'sasmarima'],
        ],
    },
    'vṛt': {
        'ātmanepada': [
            ['vavṛte', 'vavṛtāte', 'vavṛtire'],
            ['vavṛtiṣe', 'vavṛtāthe', 'vavṛtiḍhve'],
            ['vavṛte', 'vavṛtivahe', 'vavṛtimahe'],
        ],
    },
    'yā': {
        'parasmaipada': [
            ['yayau', 'yayatuḥ', 'yayuḥ'],
            ['yayitha', 'yayathuḥ', 'yaya'],
            ['yayau', 'yayiva', 'yayima'],
        ],
    },
    'hā': {
        'parasmaipada': [
            ['jahau', 'jahatuḥ', 'jahuḥ'],
            ['jahitha', 'jahathuḥ', 'jaha'],
            ['jahau', 'jahiva', 'jahima'],
        ],
    },
    'bhī': {
        'parasmaipada': [
            ['bibhāya', 'bibhyatuḥ', 'bibhyuḥ'],
            ['bibhayitha', 'bibhyathuḥ', 'bibhya'],
            ['bibhāya', 'bibhyiva', 'bibhyima'],
        ],
    },
    'hṛ': {
        'parasmaipada': [
            ['jahāra', 'jahratuḥ', 'jahruḥ'],
            ['jahartha', 'jahrathuḥ', 'jahra'],
            ['jahāra', 'jahṛva', 'jahṛma'],
        ],
    },
}

_ABHYASA_MAP: dict[str, str] = {
    'kh': 'c', 'k': 'c',
    'gh': 'j', 'g': 'j', 'h': 'j',
    'ch': 'c', 'jh': 'j',
    'ṭh': 'ṭ', 'ḍh': 'ḍ',
    'th': 't', 'dh': 'd',
    'ph': 'p', 'bh': 'b',
}


def _build_lit_stems(dhatu: str, root_vowel: str) -> tuple[str, str]:
    """Build (strong_stem, weak_stem) for regular Pāṇinian liṭ (abhyāsa reduplication)."""
    vowels = set('aāiīuūṛṝḷeo')
    if not dhatu or dhatu[0] in vowels:
        # Vowel-initial roots lengthen initial vowel (e.g., ad → ād, as → ās)
        vrddhi_v = apply_vrddhi(dhatu[0]) if dhatu else ''
        stem = vrddhi_v + dhatu[1:]
        return stem, stem

    # Extract initial consonant (handle s+stop like sth → t, sp → p, and aspirated digraphs)
    cons_source = dhatu
    if len(dhatu) >= 2 and dhatu[0] in ('s', 'ś', 'ṣ') and dhatu[1] not in vowels and dhatu[1] not in ('y', 'r', 'l', 'v', 'm', 'n'):
        cons_source = dhatu[1:]

    if len(cons_source) >= 2 and cons_source[:2] in _ABHYASA_MAP:
        abhyasa_c = _ABHYASA_MAP[cons_source[:2]]
    else:
        abhyasa_c = _ABHYASA_MAP.get(cons_source[0], cons_source[0])

    # Abhyāsa vowel: shorten & flatten ṛ/ṝ → a
    if root_vowel in ('i', 'ī'):
        abhyasa_v = 'i'
    elif root_vowel in ('u', 'ū'):
        abhyasa_v = 'u'
    else:
        abhyasa_v = 'a'

    abhyasa = abhyasa_c + abhyasa_v

    # Strong stem: vṛddhi for medial 'a' before single consonant or final vowel, else guṇa
    v_idx = dhatu.find(root_vowel)
    after_v = dhatu[v_idx + len(root_vowel):] if v_idx != -1 else ''
    # Count consonants after root_vowel (treat digraph aspirates as 1 consonant)
    single_final_c = len(after_v) == 1 or after_v in ('kh', 'gh', 'ch', 'jh', 'ṭh', 'ḍh', 'th', 'dh', 'ph', 'bh')
    if root_vowel == 'a' and single_final_c:
        strong_base = _replace_vowel(dhatu, root_vowel, 'ā')
    elif not after_v:
        strong_base = _replace_vowel(dhatu, root_vowel, apply_vrddhi(root_vowel))
    else:
        strong_base = _replace_vowel(dhatu, root_vowel, apply_guna(root_vowel))

    return abhyasa + strong_base, abhyasa + dhatu


def _add_augment(stem: str) -> str:
    """Add the ``a-`` augment prefix for laṅ, luṅ, and lṛṅ lakāras."""
    # Standard: prefix 'a' to the stem
    # If stem starts with a vowel, vṛddhi applies
    if stem and stem[0] in 'aāiīuūṛṝḷeo':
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
    if not isinstance(dhatu_root, str) or not dhatu_root:
        return None

    dhatu_data = DHATU_DATA.get(dhatu_root)
    if dhatu_data is None:
        return None

    if lakara not in TIN_PRATYAYA:
        return None

    resolved_pada = _resolve_pada(dhatu_data, pada)
    gana = dhatu_data['gana']
    root_vowel = dhatu_data['root_vowel']

    # Build present stem
    strong_stem, weak_stem = _get_strong_weak_stems(dhatu_root, gana, root_vowel)

    # Select endings
    endings_set = TIN_PRATYAYA[lakara]
    if resolved_pada not in endings_set:
        resolved_pada = 'parasmaipada'
    endings = endings_set[resolved_pada]

    # Apply augment for past/conditional lakāras
    use_augment = lakara in ('laṅ', 'luṅ', 'lṛṅ')

    # Fast-path canonical liṭ (perfect) tables for major & irregular roots
    if lakara == 'liṭ' and dhatu_root in SPECIAL_LIT_TABLES:
        lit_pada_table = SPECIAL_LIT_TABLES[dhatu_root].get(resolved_pada)
        if lit_pada_table is not None:
            purusha_keys = ['prathama', 'madhyama', 'uttama']
            vacana_keys = ['ekavacana', 'dvivacana', 'bahuvacana']
            forms = {
                p_key: {v_key: lit_pada_table[p_idx][v_idx] for v_idx, v_key in enumerate(vacana_keys)}
                for p_idx, p_key in enumerate(purusha_keys)
            }
            return {
                'dhatu': dhatu_root,
                'gana': gana,
                'gana_name': GANA_NAMES.get(gana, ''),
                'meaning': dhatu_data['meaning'],
                'lakara': lakara,
                'lakara_name': LAKARA_NAMES.get(lakara, lakara),
                'pada': resolved_pada,
                'stem': lit_pada_table[0][0],
                'forms': forms,
            }

    # For future lakāras, use the root directly (not present stem)
    if lakara in ('lṛṭ', 'lṛṅ'):
        # Future stem: apply guṇa to root vowel
        guna_v = apply_guna(root_vowel)
        future_stem = _replace_vowel(dhatu_root, root_vowel, guna_v)
        working_strong = future_stem
        working_weak = future_stem
    elif lakara == 'liṭ':
        working_strong, working_weak = _build_lit_stems(dhatu_root, root_vowel)
    elif lakara in ('luṭ', 'luṅ', 'āśīrliṅ'):
        # Use root (or guṇa form) as base
        guna_v = apply_guna(root_vowel)
        base_stem = _replace_vowel(dhatu_root, root_vowel, guna_v)
        working_strong = base_stem
        working_weak = base_stem
    else:
        working_strong = strong_stem
        working_weak = weak_stem

    # Generate the 3×3 form grid
    purusha_keys = ['prathama', 'madhyama', 'uttama']
    vacana_keys = ['ekavacana', 'dvivacana', 'bahuvacana']

    forms: dict[str, dict[str, str]] = {}
    for p_idx, p_key in enumerate(purusha_keys):
        forms[p_key] = {}
        for v_idx, v_key in enumerate(vacana_keys):
            ending = endings[p_idx][v_idx]

            if lakara == 'loṭ':
                is_strong = (resolved_pada == 'parasmaipada' and p_key == 'prathama' and v_key == 'ekavacana') or (p_key == 'uttama')
            elif lakara == 'liṭ':
                is_strong = (resolved_pada == 'parasmaipada' and v_key == 'ekavacana')
            else:
                # Pāṇini 1.2.4 (sārvadhātukam apit): Parasmaipada singular is strong; dual/plural and Ātmanepada are weak
                is_strong = (resolved_pada == 'parasmaipada' and v_key == 'ekavacana')
            working_stem = working_strong if is_strong else working_weak
            
            if lakara == 'vidhiliṅ' and not working_stem.endswith('a'):
                if resolved_pada == 'parasmaipada':
                    alt_vidhilin_p = {
                        'et': 'yāt', 'etām': 'yātām', 'eyuḥ': 'yuḥ',
                        'eḥ': 'yāḥ', 'etam': 'yātam', 'eta': 'yāta',
                        'eyam': 'yām', 'eva': 'yāva', 'ema': 'yāma'
                    }
                    ending = alt_vidhilin_p.get(ending, ending)
                else:
                    alt_vidhilin_a = {
                        'eta': 'īta', 'eyātām': 'īyātām', 'eran': 'īran',
                        'ethāḥ': 'īthāḥ', 'eyāthām': 'īyāthām', 'edhvam': 'īdhvam',
                        'eya': 'īya', 'evahi': 'īvahi', 'emahi': 'īmahi'
                    }
                    ending = alt_vidhilin_a.get(ending, ending)
                    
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
        'stem': strong_stem,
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
    if not isinstance(dhatu_root, str) or not dhatu_root:
        return None

    if dhatu_root not in DHATU_DATA:
        return None

    results: dict[str, dict] = {}
    for lakara in TIN_PRATYAYA:
        table = conjugate(dhatu_root, lakara=lakara, pada=pada)
        if table is not None:
            results[lakara] = table
    return results
