"""Dhātu (verb root) data for Sanskrit conjugation.

Each entry maps a root in IAST transliteration to its metadata:
- gana:       gaṇa number (1–10)
- pada:       'P' (parasmaipada), 'A' (ātmanepada), or 'U' (ubhayapada)
- meaning:    English gloss
- root_vowel: the vowel inside the root that undergoes guṇa / vṛddhi
"""

from __future__ import annotations

# ---------------------------------------------------------------------------
# Gaṇa names
# ---------------------------------------------------------------------------
GANA_NAMES: dict[int, str] = {
    1: 'bhvādi',
    2: 'adādi',
    3: 'juhotyādi',
    4: 'divādi',
    5: 'svādi',
    6: 'tudādi',
    7: 'rudhādi',
    8: 'tanādi',
    9: 'kryādi',
    10: 'curādi',
}

# ---------------------------------------------------------------------------
# Dhātu database  (~90 roots covering all 10 gaṇas)
# ---------------------------------------------------------------------------
DHATU_DATA: dict[str, dict] = {
    # ── Gaṇa 1 — bhvādi (vikaraṇa: śap → a, with guṇa) ──────────────────
    'bhū':   {'gana': 1, 'pada': 'P', 'meaning': 'to be, to become',    'root_vowel': 'ū'},
    'gam':   {'gana': 1, 'pada': 'P', 'meaning': 'to go',               'root_vowel': 'a'},
    'car':   {'gana': 1, 'pada': 'P', 'meaning': 'to move, to walk',    'root_vowel': 'a'},
    'ji':    {'gana': 1, 'pada': 'P', 'meaning': 'to conquer',          'root_vowel': 'i'},
    'nī':    {'gana': 1, 'pada': 'U', 'meaning': 'to lead',             'root_vowel': 'ī'},
    'pac':   {'gana': 1, 'pada': 'U', 'meaning': 'to cook',             'root_vowel': 'a'},
    'paṭh':  {'gana': 1, 'pada': 'P', 'meaning': 'to read, to recite', 'root_vowel': 'a'},
    'śuc':   {'gana': 1, 'pada': 'P', 'meaning': 'to grieve',           'root_vowel': 'u'},
    'dah':   {'gana': 1, 'pada': 'P', 'meaning': 'to burn',             'root_vowel': 'a'},
    'sthā':  {'gana': 1, 'pada': 'P', 'meaning': 'to stand',            'root_vowel': 'ā'},
    'has':   {'gana': 1, 'pada': 'P', 'meaning': 'to laugh',            'root_vowel': 'a'},
    'tyaj':  {'gana': 1, 'pada': 'P', 'meaning': 'to abandon',          'root_vowel': 'a'},
    'vad':   {'gana': 1, 'pada': 'P', 'meaning': 'to speak',            'root_vowel': 'a'},
    'dṛś':   {'gana': 1, 'pada': 'P', 'meaning': 'to see',              'root_vowel': 'ṛ'},
    'dhāv':  {'gana': 1, 'pada': 'P', 'meaning': 'to run',              'root_vowel': 'ā'},
    'kṣi':   {'gana': 1, 'pada': 'P', 'meaning': 'to destroy',          'root_vowel': 'i'},
    'budh':  {'gana': 1, 'pada': 'U', 'meaning': 'to know, to awaken',  'root_vowel': 'u'},
    'smṛ':   {'gana': 1, 'pada': 'P', 'meaning': 'to remember',         'root_vowel': 'ṛ'},
    'pā':    {'gana': 1, 'pada': 'P', 'meaning': 'to drink',            'root_vowel': 'ā'},
    'pat':   {'gana': 1, 'pada': 'P', 'meaning': 'to fall',             'root_vowel': 'a'},
    'vṛt':   {'gana': 1, 'pada': 'A', 'meaning': 'to exist',            'root_vowel': 'ṛ'},

    # ── Gaṇa 2 — adādi (no vikaraṇa) ────────────────────────────────────
    'ad':    {'gana': 2, 'pada': 'P', 'meaning': 'to eat',              'root_vowel': 'a'},
    'as':    {'gana': 2, 'pada': 'P', 'meaning': 'to be',               'root_vowel': 'a'},
    'han':   {'gana': 2, 'pada': 'P', 'meaning': 'to kill',             'root_vowel': 'a'},
    'i':     {'gana': 2, 'pada': 'P', 'meaning': 'to go',               'root_vowel': 'i'},
    'brū':   {'gana': 2, 'pada': 'U', 'meaning': 'to speak, to say',    'root_vowel': 'ū'},
    'śī':    {'gana': 2, 'pada': 'A', 'meaning': 'to sleep, to lie down','root_vowel': 'ī'},
    'dviṣ':  {'gana': 2, 'pada': 'U', 'meaning': 'to hate',             'root_vowel': 'i'},
    'vid':   {'gana': 2, 'pada': 'P', 'meaning': 'to know',             'root_vowel': 'i'},
    'yā':    {'gana': 2, 'pada': 'P', 'meaning': 'to go',               'root_vowel': 'ā'},
    'vac':   {'gana': 2, 'pada': 'P', 'meaning': 'to speak',            'root_vowel': 'a'},

    # ── Gaṇa 3 — juhotyādi (reduplication) ───────────────────────────────
    'hu':    {'gana': 3, 'pada': 'P', 'meaning': 'to sacrifice, to offer','root_vowel': 'u'},
    'dā':    {'gana': 3, 'pada': 'U', 'meaning': 'to give',              'root_vowel': 'ā'},
    'dhā':   {'gana': 3, 'pada': 'U', 'meaning': 'to place, to hold',    'root_vowel': 'ā'},
    'mā':    {'gana': 3, 'pada': 'A', 'meaning': 'to measure',           'root_vowel': 'ā'},
    'hā':    {'gana': 3, 'pada': 'P', 'meaning': 'to abandon, to leave', 'root_vowel': 'ā'},
    'bhī':   {'gana': 3, 'pada': 'P', 'meaning': 'to fear',              'root_vowel': 'ī'},

    # ── Gaṇa 4 — divādi (vikaraṇa: ya) ──────────────────────────────────
    'div':   {'gana': 4, 'pada': 'P', 'meaning': 'to play, to shine',   'root_vowel': 'i'},
    'nṛt':   {'gana': 4, 'pada': 'P', 'meaning': 'to dance',            'root_vowel': 'ṛ'},
    'krudh': {'gana': 4, 'pada': 'P', 'meaning': 'to be angry',         'root_vowel': 'u'},
    'man':   {'gana': 4, 'pada': 'A', 'meaning': 'to think',            'root_vowel': 'a'},
    'jan':   {'gana': 4, 'pada': 'A', 'meaning': 'to be born',          'root_vowel': 'a'},
    'naś':   {'gana': 4, 'pada': 'P', 'meaning': 'to perish, to be lost','root_vowel': 'a'},
    'tuṣ':   {'gana': 4, 'pada': 'P', 'meaning': 'to be pleased',       'root_vowel': 'u'},
    'mad':   {'gana': 4, 'pada': 'P', 'meaning': 'to rejoice, to be intoxicated','root_vowel': 'a'},
    'lubh':  {'gana': 4, 'pada': 'P', 'meaning': 'to desire, to covet', 'root_vowel': 'u'},
    'kṣam':  {'gana': 4, 'pada': 'A', 'meaning': 'to tolerate, to forgive','root_vowel': 'a'},
    'śam':   {'gana': 4, 'pada': 'P', 'meaning': 'to be calm',          'root_vowel': 'a'},
    'dam':   {'gana': 4, 'pada': 'P', 'meaning': 'to tame',             'root_vowel': 'a'},
    'yudh':  {'gana': 4, 'pada': 'A', 'meaning': 'to fight',            'root_vowel': 'u'},

    # ── Gaṇa 5 — svādi (vikaraṇa: nu) ───────────────────────────────────
    'su':    {'gana': 5, 'pada': 'U', 'meaning': 'to press out (soma)', 'root_vowel': 'u'},
    'śru':   {'gana': 5, 'pada': 'P', 'meaning': 'to hear',             'root_vowel': 'u'},
    'ci':    {'gana': 5, 'pada': 'U', 'meaning': 'to gather, to collect','root_vowel': 'i'},
    'āp':    {'gana': 5, 'pada': 'P', 'meaning': 'to obtain, to reach', 'root_vowel': 'ā'},
    'śak':   {'gana': 5, 'pada': 'P', 'meaning': 'to be able',          'root_vowel': 'a'},
    'ṛ':     {'gana': 5, 'pada': 'P', 'meaning': 'to go, to move',      'root_vowel': 'ṛ'},

    # ── Gaṇa 6 — tudādi (vikaraṇa: a, *no* guṇa) ───────────────────────
    'tud':   {'gana': 6, 'pada': 'U', 'meaning': 'to strike, to push',  'root_vowel': 'u'},
    'viś':   {'gana': 6, 'pada': 'P', 'meaning': 'to enter',            'root_vowel': 'i'},
    'likh':  {'gana': 6, 'pada': 'P', 'meaning': 'to write, to scratch','root_vowel': 'i'},
    'muc':   {'gana': 6, 'pada': 'U', 'meaning': 'to release, to free', 'root_vowel': 'u'},
    'pṛcch': {'gana': 6, 'pada': 'P', 'meaning': 'to ask',              'root_vowel': 'ṛ'},
    'kṛṣ':   {'gana': 6, 'pada': 'U', 'meaning': 'to plough, to drag', 'root_vowel': 'ṛ'},
    'spṛś':  {'gana': 6, 'pada': 'P', 'meaning': 'to touch',            'root_vowel': 'ṛ'},
    'sṛj':   {'gana': 6, 'pada': 'P', 'meaning': 'to create, to emit', 'root_vowel': 'ṛ'},
    'iṣ':    {'gana': 6, 'pada': 'P', 'meaning': 'to wish, to desire', 'root_vowel': 'i'},
    'kṣip':  {'gana': 6, 'pada': 'U', 'meaning': 'to throw',            'root_vowel': 'i'},
    'mil':   {'gana': 6, 'pada': 'P', 'meaning': 'to meet',             'root_vowel': 'i'},
    'mṛ':    {'gana': 6, 'pada': 'A', 'meaning': 'to die',              'root_vowel': 'ṛ'},

    # ── Gaṇa 7 — rudhādi (nasal infix na/n) ─────────────────────────────
    'rudh':  {'gana': 7, 'pada': 'U', 'meaning': 'to obstruct',         'root_vowel': 'u'},
    'bhid':  {'gana': 7, 'pada': 'U', 'meaning': 'to split, to break', 'root_vowel': 'i'},
    'yuj':   {'gana': 7, 'pada': 'U', 'meaning': 'to join, to yoke',   'root_vowel': 'u'},
    'chid':  {'gana': 7, 'pada': 'U', 'meaning': 'to cut',              'root_vowel': 'i'},
    'bhuj':  {'gana': 7, 'pada': 'U', 'meaning': 'to enjoy, to eat',   'root_vowel': 'u'},
    'piṣ':   {'gana': 7, 'pada': 'P', 'meaning': 'to grind',            'root_vowel': 'i'},
    'añj':   {'gana': 7, 'pada': 'P', 'meaning': 'to anoint',           'root_vowel': 'a'},
    'bhañj': {'gana': 7, 'pada': 'P', 'meaning': 'to break',            'root_vowel': 'a'},

    # ── Gaṇa 8 — tanādi (vikaraṇa: u) ───────────────────────────────────
    'tan':   {'gana': 8, 'pada': 'U', 'meaning': 'to stretch, to extend','root_vowel': 'a'},
    'kṛ':    {'gana': 8, 'pada': 'U', 'meaning': 'to do, to make',       'root_vowel': 'ṛ'},
    'san':   {'gana': 8, 'pada': 'U', 'meaning': 'to obtain',            'root_vowel': 'a'},
    'van':   {'gana': 8, 'pada': 'U', 'meaning': 'to wish, to like',     'root_vowel': 'a'},
    'man8':  {'gana': 8, 'pada': 'A', 'meaning': 'to think (tanādi)',    'root_vowel': 'a'},

    # ── Gaṇa 9 — kryādi (vikaraṇa: nā / nī) ────────────────────────────
    'krī':   {'gana': 9, 'pada': 'U', 'meaning': 'to buy',               'root_vowel': 'ī'},
    'jñā':   {'gana': 9, 'pada': 'U', 'meaning': 'to know',              'root_vowel': 'ā'},
    'grah':  {'gana': 9, 'pada': 'U', 'meaning': 'to seize, to take',    'root_vowel': 'a'},
    'pū':    {'gana': 9, 'pada': 'U', 'meaning': 'to purify',            'root_vowel': 'ū'},
    'bandh': {'gana': 9, 'pada': 'P', 'meaning': 'to bind',              'root_vowel': 'a'},
    'math':  {'gana': 9, 'pada': 'P', 'meaning': 'to churn',             'root_vowel': 'a'},
    'muṣ':   {'gana': 9, 'pada': 'P', 'meaning': 'to steal',             'root_vowel': 'u'},
    'puṣ':   {'gana': 9, 'pada': 'P', 'meaning': 'to nourish',           'root_vowel': 'u'},

    # ── Gaṇa 10 — curādi (vikaraṇa: aya, with vṛddhi) ──────────────────
    'cur':   {'gana': 10, 'pada': 'U', 'meaning': 'to steal',            'root_vowel': 'u'},
    'cint':  {'gana': 10, 'pada': 'U', 'meaning': 'to think',            'root_vowel': 'i'},
    'gaṇ':   {'gana': 10, 'pada': 'U', 'meaning': 'to count',            'root_vowel': 'a'},
    'kath':  {'gana': 10, 'pada': 'U', 'meaning': 'to tell, to narrate', 'root_vowel': 'a'},
    'pāl':   {'gana': 10, 'pada': 'U', 'meaning': 'to protect',          'root_vowel': 'ā'},
    'pūj':   {'gana': 10, 'pada': 'U', 'meaning': 'to worship',          'root_vowel': 'ū'},
    'rac':   {'gana': 10, 'pada': 'U', 'meaning': 'to compose, to arrange','root_vowel': 'a'},
    'gup':   {'gana': 10, 'pada': 'U', 'meaning': 'to protect, to hide',  'root_vowel': 'u'},
}
