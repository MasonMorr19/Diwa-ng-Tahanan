#!/usr/bin/env python3
"""Write Bisaya cousin tables for the Tagalog Tree into the vault.

    python3 tools/tree/make_cousins.py          # write notes
    python3 tools/tree/make_cousins.py --check  # exit 1 if anything would change

Writes pinsan/<name>.md (type pinsan): Bisaya (Cebuano) words next to their Tagalog leaf,
with the 1905 spelling, the modern spelling from Wiktionary, and Badlit (the Visayan name
for the same script as Baybayin). Only `made-by: tree` files are overwritten. Run grow.py afterwards.
"""
import argparse, sys, unicodedata
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # tools/, for auto_lines
from auto_lines import keep_auto  # noqa: E402
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from cousins_data import SETS, BOOK, WIKI, KAP_SETS, ABVD_KAP, WIKI_KAP
from scheme import TWIGS
from make_fruit import MARK, all_names, bname, twig_label, q
from make_riddles import bay

VAULT = HERE.parent.parent / "TAHANAN Vault"
DIR = VAULT / "pinsan"


def plain(w):
    """Stress marks off, for the Badlit line (the script does not write stress)."""
    return "".join(c for c in unicodedata.normalize("NFD", w) if unicodedata.category(c) != "Mn")


def note(name, title, twig, intro, rows, names):
    for en, old, ceb, tl, nt in rows:
        assert tl in names, f"{name}: Tagalog leaf with no note: {tl}"
        for link in [x.split("]]")[0] for x in nt.split("[[")[1:]]:
            assert link in names, f"{name}: note links to a missing note: {link}"
    tl0, ceb0 = rows[0][3], rows[0][2]
    L = [f'---\ntype: "pinsan"\ncat: "noun"\ntl: "{q(title)}"\nlang: "Bisaya"\nsanga: "{twig}"\n'
         f'tags:\n  - tree\n  - pinsan\n  - bisaya\ncssclasses:\n  - g-noun\nverified: "no"\n{MARK}---\n',
         f"# {name}", "",
         f"> [!noun] 🍊 Pinsan · cousin words · {title}", f"> {intro}", "",
         "| English | Bisaya today | Badlit | Tagalog | Note |", "|---|---|---|---|---|"]
    for en, old, ceb, tl, nt in rows:
        L.append(f"| {en} | **{ceb}** | {bay(plain(ceb))} | [[{tl}]] | {nt} |")
    L += ["", "Accent marks in *Bisaya today* show the stressed syllable, as Wiktionary gives it. "
          "*Badlit* is the Visayan name for the same old script as Baybayin; it is written here with the modern final-consonant mark.", "",
          "> [!old]- Old spelling · as printed in 1905",
          "> The 1905 book spells Bisaya the Spanish way: *c* for k (*camot* = kamót), *u* before a vowel for w (*lauas* = láwas), "
          "*o* where today's spelling has u (*olo* = ulo).", ">",
          "> | English | 1905 spelling | Bisaya today |", "> |---|---|---|"]
    L += [f"> | {en} | *{old}* | {ceb} |" for en, old, ceb, tl, nt in rows]
    L += ["",
          "## Say it", "",
          "- *Rose, unsa ni sa Tagalog?* · Rose, what is this in Tagalog? (Bisaya: *unsa* = what; see [[unsa (Bis)]])", "",
          "⚠️ The tables pair each word by meaning; how the words feel in daily speech is not speaker-checked.", "",
          "## Sources", "", f"- [{BOOK[0]}]({BOOK[1]})", f"- [{WIKI[0]}]({WIKI[1]})", "",
          "## Relations", "",
          f"- sanga:: [[{bname(TWIGS[twig][0])}]] ({twig_label(twig)})",
          "- cousins:: [[Bisaya]], [[Bisaya cousins]]", "- map:: [[Mix-ups]]", "- script:: [[Baybayin]]",
          "- person:: [[Rose]]", ""]
    return "\n".join(L)


def note_kap(name, title, twig, intro, rows, names):
    for en, kap, tl, nt in rows:
        assert tl in names, f"{name}: Tagalog leaf with no note: {tl}"
    L = [f'---\ntype: "pinsan"\ncat: "noun"\ntl: "{q(title)}"\nlang: "Kapampangan"\nsanga: "{twig}"\n'
         f'tags:\n  - tree\n  - pinsan\n  - kapampangan\ncssclasses:\n  - g-noun\nverified: "no"\n{MARK}---\n',
         f"# {name}", "",
         f"> [!noun] 🍊 Pinsan · cousin words · {title}", f"> {intro}", "",
         "| English | Kapampangan | Tagalog | Note |", "|---|---|---|---|"]
    L += [f"| {en} | **{kap}** | [[{tl}]] | {nt} |" for en, kap, tl, nt in rows]
    L += ["", "Accent marks show the stressed syllable, as Wiktionary gives it. Kapampangan has its own old script, "
          "*Kulitan*, which is not drawn here (Baybayin letters would be the wrong script).", "",
          "## Say it", "", "- *Rose, ano ito sa Kapampangan?* · Rose, what is this in Kapampangan?", "",
          "⚠️ The tables pair each word by meaning; how the words feel in daily speech is not speaker-checked.", "",
          "## Sources", "", f"- [{ABVD_KAP[0]}]({ABVD_KAP[1]})", f"- [{WIKI_KAP[0]}]({WIKI_KAP[1]})", "",
          "## Relations", "",
          f"- sanga:: [[{bname(TWIGS[twig][0])}]] ({twig_label(twig)})",
          "- cousins:: [[Kapampangan]], [[Pinsan - Ang lawas]]", "- person:: [[Rose]]", ""]
    return "\n".join(L)


def plan():
    names = all_names() | set(SETS) | set(KAP_SETS)
    for must in ("Bisaya", "Bisaya cousins", "Mix-ups", "Baybayin", "unsa (Bis)"):
        assert must in names, f"links to a missing note: {must}"
    files = {DIR / f"{n}.md": note(n, *s, names) for n, s in SETS.items()}
    files |= {DIR / f"{n}.md": note_kap(n, *s, names) for n, s in KAP_SETS.items()}
    for p in files:
        for other in VAULT.rglob(p.name):
            if other != p or MARK not in other.read_text(encoding="utf-8"):
                raise SystemExit(f"name clash with a hand-made note: {other}")
    return files


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--check", action="store_true")
    a = ap.parse_args()
    changed = 0
    for p, txt in plan().items():
        old = p.read_text(encoding="utf-8") if p.exists() else None
        txt = keep_auto(old, txt)  # keep hidden_links.py lines
        if old != txt:
            changed += 1
            if not a.check:
                p.parent.mkdir(parents=True, exist_ok=True)
                p.write_text(txt, encoding="utf-8")
    print(f"{'would change' if a.check else 'wrote'} {changed} files")
    sys.exit(1 if a.check and changed else 0)
