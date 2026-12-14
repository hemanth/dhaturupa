#!/usr/bin/env python3
"""Bhaṭṭikāvya (Rāvaṇavadhaḥ) Tiṅanta Benchmark for dhaturupa.trace().

36 attested classical Sanskrit verbal forms drawn from Bhaṭṭikāvya (Sargas 14–22
Tiṅanta-kāṇḍa + user-reported cases) spanning laṭ, laṅ, liṭ, lṛṭ, luṭ, luṅ,
karmaṇi yak passive, ṇic causative, and sandhied upasargas.
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from dhaturupa import trace

# (form, expected_root_set, expected_lakara, ref_note)
BHATTI_BENCH: list[tuple[str, set[str], str, str]] = [
    # ── User-reported & classic Bhaṭṭikāvya touchstones ──
    ("प्राबोधि", {"budh"}, "luṅ", "ciṇ passive aorist + pra"),
    ("न्यस्तारि", {"stṛ", "stṝ"}, "luṅ", "ciṇ passive aorist + ni (yaṇ)"),
    ("व्यजेष्टि", {"ji"}, "luṅ", "sigmatic aorist + vi (yaṇ)"),
    ("हूयते", {"hu", "hve"}, "laṭ", "yak passive (7.4.25 u->ū)"),
    ("बभूव", {"bhū"}, "liṭ", "canonical liṭ"),
    ("एति", {"i"}, "laṭ", "Gaṇa 2 laṭ"),
    ("रुणद्धि", {"rudh"}, "laṭ", "Gaṇa 7 hal-sandhi"),
    ("चकार", {"kṛ"}, "liṭ", "canonical liṭ"),
    ("जनयाम्बभूव", {"jan"}, "liṭ", "ṇic + ām-liṭ"),

    # ── Sarga 14 (Liṭ — Perfect) ──
    ("वादयांचक्रिरे", {"vad"}, "liṭ", "BK 14.3 ṇic + āṃ-liṭ A 3pl"),
    ("निजघ्निरे", {"han"}, "liṭ", "BK 14.2 ni + han liṭ 3pl"),
    ("जगाम", {"gam"}, "liṭ", "liṭ 3sg"),
    ("उवाच", {"vac"}, "liṭ", "liṭ 3sg"),
    ("ददौ", {"dā"}, "liṭ", "liṭ 3sg"),

    # ── Sarga 15 (Luṅ — Aorist) ──
    ("अभैषीत्", {"bhī"}, "luṅ", "BK 15.1 s-aorist"),
    ("अभाषिषत", {"bhāṣ"}, "luṅ", "BK 15.6 iṣ-aorist A 3pl"),
    ("अकार्षीत्", {"kṛ"}, "luṅ", "s-aorist"),
    ("अभूत्", {"bhū"}, "luṅ", "root aorist"),
    ("अवोचत्", {"vac"}, "luṅ", "a-aorist"),
    ("अदात्", {"dā"}, "luṅ", "root aorist"),
    ("अद्राक्षीत्", {"dṛś"}, "luṅ", "s-aorist"),

    # ── Sarga 16 (Lṛṭ — Simple Future, seṭ/aniṭ + sandhi) ──
    ("छेत्स्यति", {"chid"}, "lṛṭ", "BK 16.3 d+s->ts lṛṭ"),
    ("नेष्यति", {"nī"}, "lṛṭ", "BK 16.4 nī + ṣyati lṛṭ"),
    ("विचरिष्यति", {"car"}, "lṛṭ", "BK 16.5 vi + car + iṣyati"),
    ("तप्स्यति", {"tap"}, "lṛṭ", "BK 16.6 tap + syati"),
    ("वास्यति", {"vā"}, "lṛṭ", "BK 16.6 vā + syati"),
    ("श्लाघिष्ये", {"ślāgh"}, "lṛṭ", "BK 16.4 seṭ A 1sg lṛṭ"),

    # ── Sarga 17 (Laṅ — Imperfect) ──
    ("अपूजयन्", {"pūj"}, "laṅ", "BK 17.2 Gaṇa 10 laṅ 3pl"),
    ("अबध्नात्", {"bandh"}, "laṅ", "BK 17.6 Gaṇa 9 laṅ 3sg"),
    ("अमुञ्चत्", {"muc"}, "laṅ", "BK 17.6 Gaṇa 6 laṅ 3sg"),

    # ── Sarga 18 (Laṭ — Present + Karmaṇi Passive) ──
    ("शेते", {"śī"}, "laṭ", "BK 18.2 Gaṇa 2 A 3sg"),
    ("भजन्ति", {"bhaj"}, "laṭ", "BK 18.4 Gaṇa 1 3pl"),
    ("पश्यन्ति", {"dṛś"}, "laṭ", "BK 18.6 dṛś->paśya 3pl"),
    ("क्रियते", {"kṛ"}, "laṭ", "karmaṇi yak passive"),

    # ── Sarga 22 (Luṭ — Periphrastic Future) ──
    ("सेवितासे", {"sev"}, "luṭ", "BK 22.3 seṭ luṭ A 2sg"),
    ("द्रष्टासि", {"dṛś"}, "luṭ", "BK 22.6 aniṭ luṭ P 2sg"),
]


def main() -> None:
    top1_root = 0
    top3_root = 0
    exact_both = 0
    failures = []

    for form, exp_roots, exp_lak, note in BHATTI_BENCH:
        res = trace(form, top_k=5)
        roots = [r["dhatu"] for r in res]
        r1 = res[0] if res else None
        hit1 = bool(r1 and r1["dhatu"] in exp_roots)
        hit3 = any(r in exp_roots for r in roots[:3])
        hit_both = bool(hit1 and r1["lakara"] == exp_lak)
        top1_root += int(hit1)
        top3_root += int(hit3)
        exact_both += int(hit_both)
        if not hit_both:
            got = (r1["dhatu"], r1["lakara"], r1["match_type"]) if r1 else None
            failures.append((form, sorted(exp_roots), exp_lak, got, note))

    n = len(BHATTI_BENCH)
    print(f"Bhaṭṭikāvya Benchmark (N={n}):")
    print(f"  Top-1 Root Accuracy:          {top1_root}/{n} ({top1_root/n*100:.1f}%)")
    print(f"  Top-3 Root Recall:            {top3_root}/{n} ({top3_root/n*100:.1f}%)")
    print(f"  Top-1 Root + Lakāra Accuracy: {exact_both}/{n} ({exact_both/n*100:.1f}%)")
    if failures:
        print(f"\nMisses ({len(failures)}):")
        for form, er, el, got, note in failures:
            print(f"  {form:14s} exp=({er}, {el}) got={got}  [{note}]")


if __name__ == "__main__":
    main()
