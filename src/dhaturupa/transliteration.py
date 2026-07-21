"""Transliteration utilities for Sanskrit text.

Supports conversion between IAST (International Alphabet of Sanskrit
Transliteration) and Devanāgarī script.
"""

from __future__ import annotations

# ── IAST → Devanāgarī independent-vowel forms ────────────────────────────
IAST_TO_DEVANAGARI: dict[str, str] = {
    # Vowels
    'a': 'अ', 'ā': 'आ', 'i': 'इ', 'ī': 'ई',
    'u': 'उ', 'ū': 'ऊ', 'ṛ': 'ऋ', 'ṝ': 'ॠ',
    'ḷ': 'ऌ', 'ḹ': 'ॡ', 'e': 'ए', 'ai': 'ऐ',
    'o': 'ओ', 'au': 'औ',
    # Consonants — Velars
    'k': 'क', 'kh': 'ख', 'g': 'ग', 'gh': 'घ', 'ṅ': 'ङ',
    # Palatals
    'c': 'च', 'ch': 'छ', 'j': 'ज', 'jh': 'झ', 'ñ': 'ञ',
    # Retroflex
    'ṭ': 'ट', 'ṭh': 'ठ', 'ḍ': 'ड', 'ḍh': 'ढ', 'ṇ': 'ण',
    # Dental
    't': 'त', 'th': 'थ', 'd': 'द', 'dh': 'ध', 'n': 'न',
    # Labial
    'p': 'प', 'ph': 'फ', 'b': 'ब', 'bh': 'भ', 'm': 'म',
    # Semivowels
    'y': 'य', 'r': 'र', 'l': 'ल', 'v': 'व',
    # Sibilants
    'ś': 'श', 'ṣ': 'ष', 's': 'स',
    # Aspirate
    'h': 'ह',
    # Anusvāra & Visarga
    'ṃ': 'ं', 'ḥ': 'ः',
}

# ── Dependent vowel-signs (mātrā) after a consonant ──────────────────────
DEVANAGARI_MATRA: dict[str, str] = {
    'a': '',      # inherent — no sign needed
    'ā': 'ा', 'i': 'ि', 'ī': 'ी',
    'u': 'ु', 'ū': 'ू', 'ṛ': 'ृ', 'ṝ': 'ॄ',
    'ḷ': 'ॢ', 'ḹ': 'ॣ', 'e': 'े', 'ai': 'ै',
    'o': 'ो', 'au': 'ौ',
}

VOWELS = set('aāiīuūṛṝḷḹeēoō')

# Two-char IAST sequences that map to *consonants* (aspirates)
_ASPIRATES = {'kh', 'gh', 'ch', 'jh', 'ṭh', 'ḍh', 'th', 'dh', 'ph', 'bh'}


def iast_to_devanagari(text: str) -> str:
    """Convert IAST transliteration to Devanāgarī script.

    >>> iast_to_devanagari('bhavati')
    'भवति'
    """
    if not isinstance(text, str):
        raise TypeError("Input must be a string")
    text = text.lower()
    
    result: list[str] = []
    i = 0
    prev_was_consonant = False

    while i < len(text):
        two = text[i:i + 2] if i + 1 < len(text) else ''

        # ── diphthongs (ai, au) ──
        if two in ('ai', 'au'):
            if prev_was_consonant:
                result.append(DEVANAGARI_MATRA[two])
            else:
                result.append(IAST_TO_DEVANAGARI[two])
            prev_was_consonant = False
            i += 2
            continue

        # ── aspirated consonants ──
        if two in _ASPIRATES:
            if prev_was_consonant:
                result.append('्')
            result.append(IAST_TO_DEVANAGARI[two])
            prev_was_consonant = True
            i += 2
            continue

        char = text[i]

        if char in IAST_TO_DEVANAGARI:
            if char in VOWELS:
                if prev_was_consonant:
                    result.append(DEVANAGARI_MATRA.get(char, ''))
                else:
                    result.append(IAST_TO_DEVANAGARI[char])
                prev_was_consonant = False
            elif char in ('ṃ', 'ḥ'):
                # Anusvāra and visarga — not consonants, no halant needed
                if prev_was_consonant:
                    result.append(DEVANAGARI_MATRA.get('a', ''))  # implicit 'a' before visarga
                result.append(IAST_TO_DEVANAGARI[char])
                prev_was_consonant = False
            else:
                if prev_was_consonant:
                    result.append('्')
                result.append(IAST_TO_DEVANAGARI[char])
                prev_was_consonant = True
        else:
            if prev_was_consonant:
                result.append('्')
            result.append(char)
            prev_was_consonant = False

        i += 1

    # Trailing consonant gets implicit halant
    if prev_was_consonant:
        result.append('्')

    return ''.join(result)


def devanagari_to_iast(text: str) -> str:
    """Convert Devanāgarī script to IAST transliteration.

    >>> devanagari_to_iast('भवति')
    'bhavati'
    """
    if not isinstance(text, str):
        raise TypeError("Input must be a string")
        
    deva_to_iast = {v: k for k, v in IAST_TO_DEVANAGARI.items()}
    matra_to_iast = {v: k for k, v in DEVANAGARI_MATRA.items() if v}

    independent_vowels = set('अआइईउऊऋॠऌॡएऐओऔ')
    anusvara_visarga = set('ंः')

    result: list[str] = []
    i = 0

    while i < len(text):
        char = text[i]

        # Halant — suppress the inherent 'a'
        if char == '्':
            if result and result[-1] == 'a':
                result.pop()
            i += 1
            continue

        # Dependent vowel sign
        if char in matra_to_iast:
            if result and result[-1] == 'a':
                result.pop()
            result.append(matra_to_iast[char])
            i += 1
            continue

        if char in deva_to_iast:
            result.append(deva_to_iast[char])
            # Add inherent 'a' after consonants
            if char not in independent_vowels and char not in anusvara_visarga:
                result.append('a')
            i += 1
            continue

        result.append(char)
        i += 1

    return ''.join(result)
