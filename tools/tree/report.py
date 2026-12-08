#!/usr/bin/env python3
"""Tagalog Tree gap report: how full is each branch and twig?

    python3 tools/tree/report.py [--out report.md]

Counts, per twig: vault word notes hung there (leaves.py), by part of speech,
and how many Tatoeba sentence pairs mention one of the twig's English keywords
(a rough measure of how much practice material already exists). Compares the
word count with the twig's target (scheme.py) and gives a status:
bare < 25 %, thin < 50 %, growing < 80 %, full >= 80 %.
Standard library only; deterministic.
"""
import argparse, csv, re, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from scheme import BRANCHES
from leaves import LEAVES
from anthro_data import WORDS as ANTHRO
from idioms_data import IDIOMS, EXPRESSIONS
from riddles_data import RIDDLES
from verse_data import VERSES
from cousins_data import SETS as COUSINS, KAP_SETS as KAP
from usapan_data import NOTES as USAPAN
from nouns_data import ALL as NOUNS
from verbs_data import VERBS

VAULT = HERE.parent.parent / "TAHANAN Vault"
MULTI = ["leche flan", "madaling araw", "balang araw", "panginoong maylupa"]


def leaves_of(code):
    s, out = LEAVES.get(code, ""), []
    for m in MULTI:
        if m in s:
            out.append(m); s = s.replace(m, "")
    out += [w.replace("_", " ") for w in s.split()]
    out += [w[0] for w in ANTHRO if w[3] == code and w[0] not in out]
    for tl in [v[0] for v in VERBS if v[4] == code]:
        p = VAULT / "words" / f"{tl}.md"
        if tl not in out and p.exists():
            out.append(tl)
    for tl, *_ in NOUNS.get(code, []):
        p = VAULT / "words" / f"{tl}.md"
        if tl not in out and p.exists():
            out.append(tl)
    return out


def fruit_of(code):
    """Idioms, culture-bound expressions and riddles on a twig: [(name, kind)]."""
    return ([(e[0], "idiom") for e in IDIOMS if e[6] == code] + [(e[0], "pahayag") for e in EXPRESSIONS if e[6] == code]
            + [(r[0], "bugtong") for r in RIDDLES if r[5] == code] + [(v[0], "tula") for v in VERSES if v[6] == code]
            + [(n, "pinsan") for n, s in (COUSINS | KAP).items() if s[1] == code]
            + [(n, "usapan") for n, s in USAPAN.items() if s[1] == code])


def pos_of(word):
    p = VAULT / "words" / f"{word}.md"
    if not p.exists():
        raise SystemExit(f"leaves.py names a word with no note: {word}")
    m = re.search(r'^cat:\s*"?(\w+)', p.read_text(encoding="utf-8"), re.M)
    return m.group(1) if m else "?"


def tatoeba_rows():
    with open(VAULT / "_data/tatoeba/tags.tsv", encoding="utf-8") as f:
        return [r["english"].lower() for r in csv.DictReader(f, delimiter="\t")]


def status(have, target):
    r = have / target if target else 1
    return "bare" if r < .25 else "thin" if r < .5 else "growing" if r < .8 else "full"


def build():
    eng = tatoeba_rows()
    rows = []
    for code, (tl, en, ocm, twigs) in BRANCHES.items():
        for tc, ttl, ten, target, kw in twigs:
            words = leaves_of(tc)
            pos = {}
            for w in words:
                k = pos_of(w); pos[k] = pos.get(k, 0) + 1
            pat = re.compile(r"\b(" + "|".join(map(re.escape, kw.split())) + r")\b")
            sent = sum(1 for e in eng if pat.search(e))
            rows.append(dict(branch=code, btl=tl, ben=en, ocm=ocm, twig=tc, tl=ttl, en=ten,
                             target=target, have=len(words), pos=pos, sent=sent, fruit=len(fruit_of(tc)),
                             status=status(len(words), target)))
    return rows


def markdown(rows):
    out = ["# Tagalog Tree gap report", "",
           "| Twig | Tagalog | English | Words | Target | Status | n / v / d | Idioms and expressions | Tatoeba sentences |",
           "|---|---|---|---:|---:|---|---|---:|---:|"]
    last = None
    for r in rows:
        if r["branch"] != last:
            out.append(f"| **{r['branch']}** | **{r['btl']}** | **{r['ben']}** · OCM {r['ocm']} | | | | | | |")
            last = r["branch"]
        p = r["pos"]
        out.append(f"| {r['twig']} | {r['tl']} | {r['en']} | {r['have']} | {r['target']} | {r['status']} | "
                   f"{p.get('noun',0)} / {p.get('verb',0)} / {p.get('descriptor',0)+p.get('adjective',0)} | {r['fruit']} | {r['sent']} |")
    have = sum(min(r["have"], r["target"]) for r in rows); tgt = sum(r["target"] for r in rows)
    out += ["", f"Filled: {have} of {tgt} target slots ({100*have//tgt} %). Idioms and expressions: {sum(r['fruit'] for r in rows)}."]
    return "\n".join(out)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--out")
    a = ap.parse_args()
    md = markdown(build())
    if a.out: Path(a.out).write_text(md + "\n", encoding="utf-8")
    print(md)
