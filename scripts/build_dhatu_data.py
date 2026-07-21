#!/usr/bin/env python3
"""Build script: Merge Vidyut Dhātupāṭha into dhaturupa's data.

Strategy:
1. Keep ALL existing hand-curated roots (they have correct IAST forms,
   English meanings, and special stems).
2. Parse the Vidyut TSV and add NEW roots that we don't already have.
3. For Vidyut roots, use a best-effort SLP1→IAST conversion with
   anubandha stripping.

The Vidyut Dhātupāṭha uses the Pāṇinian upadeśa form with it-letters:
  - Prefix it: qu (ḍu), Ru (ṇu), Yi (ñi)
  - Suffix it: trailing vowels (a, i, u after consonant), ir, ~\\, ~, ^
  - Y (ñ) as it → ubhayapada
  - ~e → ātmanepada

Source: https://github.com/ambuda-org/vidyut

Usage:
    python3 scripts/build_dhatu_data.py
"""

from __future__ import annotations
import urllib.request
import re
import sys
import os

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

TSV_URL = "https://raw.githubusercontent.com/ambuda-org/vidyut/main/vidyut-prakriya/data/dhatupatha.tsv"

# ── SLP1 → IAST ───────────────────────────────────────────────────────────
_SLP1 = {
    'a': 'a', 'A': 'ā', 'i': 'i', 'I': 'ī', 'u': 'u', 'U': 'ū',
    'f': 'ṛ', 'F': 'ṝ', 'x': 'ḷ', 'X': 'ḹ',
    'e': 'e', 'E': 'ai', 'o': 'o', 'O': 'au',
    'k': 'k', 'K': 'kh', 'g': 'g', 'G': 'gh', 'N': 'ṅ',
    'c': 'c', 'C': 'ch', 'j': 'j', 'J': 'jh', 'Y': 'ñ',
    'w': 'ṭ', 'W': 'ṭh', 'q': 'ḍ', 'Q': 'ḍh', 'R': 'ṇ',
    't': 't', 'T': 'th', 'd': 'd', 'D': 'dh', 'n': 'n',
    'p': 'p', 'P': 'ph', 'b': 'b', 'B': 'bh', 'm': 'm',
    'y': 'y', 'r': 'r', 'l': 'l', 'v': 'v',
    'S': 'ś', 'z': 'ṣ', 's': 's', 'h': 'h',
    'M': 'ṃ', 'H': 'ḥ',
}

IAST_VOWELS = set('aāiīuūṛṝḷḹeaioau')


def slp1_to_iast(text: str) -> str:
    """Convert SLP1 to IAST character by character."""
    return ''.join(_SLP1.get(ch, ch) for ch in text)


def clean_dhatu(raw: str) -> tuple[str, str, int | None]:
    """Parse a Dhātupāṭha upadeśa entry.

    Returns (clean_root_iast, pada_code, None).
    """
    s = raw.strip()

    # Determine pada from markers BEFORE stripping
    pada = 'P'
    if 'Y' in s:      # ñ (Ñ) as it-letter → ubhayapada / ātmanepada
        pada = 'U'
    if s.endswith('~e') or 'I~' in s:
        pada = 'A'

    # Step 1: Remove ALL accent/marker characters (~, \, ^)
    # These are Pāṇinian svarita/anudātta markers that can appear anywhere
    s = s.replace('\\', '').replace('^', '')
    # Remove trailing ~ and ~e
    s = re.sub(r'~e?$', '', s)
    # Remove any remaining embedded ~
    s = s.replace('~', '')

    # Step 2: Remove prefix it-letters
    for prefix in ['qu', 'qU', 'Ru', 'RU', 'Yi']:
        if s.startswith(prefix):
            s = s[len(prefix):]
            if prefix == 'Yi':
                pada = 'U'
            break

    # Step 3: Remove suffix it-letters
    # Remove trailing 'ir' (e.g., rudhir → rudh)
    if s.endswith('ir'):
        s = s[:-2]
    # Remove trailing 'Y' (ñ marker)
    if s.endswith('Y'):
        s = s[:-1]
        pada = 'U'

    # Remove trailing vowel after consonant (it-letter)
    # But careful: don't strip if the root IS the vowel (single char roots)
    if len(s) > 1:
        for v in ('U', 'u', 'I', 'i', 'a'):
            if s.endswith(v) and s[-2] not in 'aAiIuUfFxXeEoO':
                s = s[:-1]
                break

    # Step 4: Convert SLP1 → IAST
    iast = slp1_to_iast(s)

    # Reject if empty or just whitespace
    if not iast.strip():
        return '', pada, None

    return iast, pada, None


def find_root_vowel(root: str) -> str:
    """Find the principal vowel of a root."""
    for ch in reversed(root):
        if ch in 'aāiīuūṛṝḷ':
            return ch
    return 'a'


def download_tsv() -> str:
    """Download the dhatupatha TSV."""
    print(f"Downloading {TSV_URL}...")
    req = urllib.request.Request(TSV_URL, headers={'User-Agent': 'dhaturupa-build/1.0'})
    with urllib.request.urlopen(req) as resp:
        return resp.read().decode('utf-8')


def parse_tsv(content: str) -> list[dict]:
    """Parse TSV into a list of parsed entries."""
    lines = content.strip().split('\n')
    entries = []
    for line in lines[1:]:
        parts = line.split('\t')
        if len(parts) < 3:
            continue
        code = parts[0].strip()
        dhatu_raw = parts[1].strip()
        artha_slp1 = parts[2].strip()

        gana = int(code.split('.')[0])
        root, pada, _ = clean_dhatu(dhatu_raw)

        if not root:
            continue

        entries.append({
            'code': code,
            'raw': dhatu_raw,
            'root': root,
            'gana': gana,
            'pada': pada,
            'artha': slp1_to_iast(artha_slp1),
            'root_vowel': find_root_vowel(root),
        })
    return entries


def main():
    # Load existing data
    from dhaturupa.data.dhatu_data import DHATU_DATA, GANA_NAMES

    print(f"Existing roots: {len(DHATU_DATA)}")

    # Download and parse
    content = download_tsv()
    vidyut_entries = parse_tsv(content)
    print(f"Vidyut entries parsed: {len(vidyut_entries)}")

    # Deduplicate vidyut entries (keep first per root)
    vidyut_by_root: dict[str, dict] = {}
    for e in vidyut_entries:
        if e['root'] not in vidyut_by_root:
            vidyut_by_root[e['root']] = e

    print(f"Vidyut unique roots: {len(vidyut_by_root)}")

    # Merge: keep all existing, add new from vidyut
    merged = dict(DHATU_DATA)  # copy existing
    added = 0
    for root, entry in vidyut_by_root.items():
        if root not in merged and len(root) >= 2:
            merged[root] = {
                'gana': entry['gana'],
                'pada': entry['pada'],
                'meaning': entry['artha'],
                'root_vowel': entry['root_vowel'],
            }
            added += 1

    print(f"Added {added} new roots from Vidyut")
    print(f"Total merged roots: {len(merged)}")

    # Count by gana
    from collections import Counter
    gana_counts = Counter(v['gana'] for v in merged.values())
    for g in sorted(gana_counts):
        print(f"  Gaṇa {g:2d}: {gana_counts[g]:3d}")

    # Generate the Python file
    lines = [
        '"""Dhātu (verb root) database.',
        '',
        'Hand-curated core roots with English meanings, expanded with',
        'additional roots from the Pāṇinian Dhātupāṭha via ambuda-org/vidyut.',
        '',
        'Source: https://github.com/ambuda-org/vidyut',
        '"""',
        '',
        'from __future__ import annotations',
        '',
        'GANA_NAMES: dict[int, str] = {',
    ]
    for g, name in GANA_NAMES.items():
        lines.append(f"    {g}: '{name}',")
    lines.append('}')
    lines.append('')
    lines.append('')
    lines.append('DHATU_DATA: dict[str, dict] = {')

    for gana in range(1, 11):
        gana_entries = {k: v for k, v in sorted(merged.items()) if v['gana'] == gana}
        if not gana_entries:
            continue
        lines.append(f"    # ── Gaṇa {gana} ({GANA_NAMES.get(gana, '')}) "
                     f"({len(gana_entries)} roots) ──")
        for root, info in sorted(gana_entries.items()):
            meaning = info['meaning'].replace("'", "\\'").replace('\n', ' ')
            if len(meaning) > 60:
                meaning = meaning[:57] + '...'
            lines.append(
                f"    '{root}': "
                f"{{'gana': {info['gana']}, "
                f"'pada': '{info['pada']}', "
                f"'meaning': '{meaning}', "
                f"'root_vowel': '{info['root_vowel']}'}},",
            )

    lines.append('}')
    lines.append('')

    outpath = os.path.join(os.path.dirname(__file__), '..', 'src', 'dhaturupa', 'data', 'dhatu_data.py')
    outpath = os.path.normpath(outpath)
    with open(outpath, 'w') as f:
        f.write('\n'.join(lines))
    print(f"\nWrote {outpath}")


if __name__ == '__main__':
    main()
