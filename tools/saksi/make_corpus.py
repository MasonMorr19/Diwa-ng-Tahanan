#!/usr/bin/env python3
"""Tatlong Saksi (three witnesses): the crowd witness's word lists, from the Tatoeba bank.

Writes TAHANAN Vault/_data/saksi/corpus.json: every Tagalog word and every two-word pair
heard in the 9,000 Tatoeba sentences (CC BY 2.0 FR), with counts. The app's Saksi room asks
"have people written these word pairs before?" as a cheap, offline stand-in for a language model.
Zero dependencies, fixed order: the same bank gives the same file.

  python3 tools/saksi/make_corpus.py           write
  python3 tools/saksi/make_corpus.py --check   fail if the file is out of date
"""
import argparse
import csv
import json
import re
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
TSV = ROOT / "TAHANAN Vault" / "_data" / "tatoeba" / "tags.tsv"
OUT = ROOT / "TAHANAN Vault" / "_data" / "saksi" / "corpus.json"
WORD = re.compile(r"[a-zñ][a-zñ'-]*")


def words(text):
    return WORD.findall(text.lower().replace("’", "'"))


def build():
    uni, bi, n = Counter(), Counter(), 0
    for r in csv.DictReader(TSV.open(encoding="utf-8"), delimiter="\t"):
        w = words(r["tagalog"])
        if not w:
            continue
        n += 1
        uni.update(w)
        bi.update(" ".join(p) for p in zip(w, w[1:]))
    return {
        "about": "Word and word-pair counts from the Tatoeba bank, for the crowd witness in the Saksi room. Made by tools/saksi/make_corpus.py; never edit by hand.",
        "source": "Tatoeba (CC BY 2.0 FR) via _data/tatoeba/tags.tsv",
        "sentences": n,
        "uni": dict(sorted(uni.items())),
        # pairs as one string "a b|c d|..." with counts in the same order, to keep the phone file small
        "bi": "|".join(sorted(bi)),
        "bi_n": [bi[k] for k in sorted(bi)],
    }


def main(argv=None):
    ap = argparse.ArgumentParser(description="Make the Saksi crowd corpus")
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args(argv)
    data = build()
    text = json.dumps(data, ensure_ascii=False, separators=(",", ":")) + "\n"
    print(f"Saksi corpus: {data['sentences']} sentences, {len(data['uni'])} words, {len(data['bi_n'])} word pairs")
    if a.check:
        if not OUT.exists() or OUT.read_text(encoding="utf-8") != text:
            print("  _data/saksi/corpus.json is out of date (run python3 tools/saksi/make_corpus.py)")
            return 1
        print("  corpus.json is up to date")
        return 0
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(text, encoding="utf-8")
    print(f"  wrote {OUT.relative_to(ROOT).as_posix()} ({len(text.encode()) // 1024} KB)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
