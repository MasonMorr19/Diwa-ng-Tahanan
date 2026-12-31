#!/usr/bin/env python3
"""Write short verse (tula) from public-domain Tagalog books into the vault.

    python3 tools/tree/make_verse.py          # write notes
    python3 tools/tree/make_verse.py --check  # exit 1 if anything would change

Writes tula/<name>.md (type tula) and one hub per book, tula/<book title>.md.
Each note keeps the lines exactly as printed next to my modern spelling and English.
Only files that carry `made-by: tree` are ever overwritten. Run grow.py afterwards.
"""
import argparse, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # tools/, for auto_lines
from auto_lines import keep_auto  # noqa: E402
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from verse_data import BOOKS, VERSES
from scheme import TWIGS
from make_fruit import MARK, all_names, bname, twig_label, q
from make_riddles import bay

VAULT = HERE.parent.parent / "TAHANAN Vault"
DIR = VAULT / "tula"


def verse_note(v, names):
    name, book, section, orig, modern, en, twig, words, note, doubt = v
    B = BOOKS[book]
    missing = [w for w in words if w not in names]
    assert not missing, f"{name}: words with no note {missing}"
    L = [f'---\ntype: "tula"\ncat: "noun"\ntl: "{q(modern[0])}"\nen: "{q(en[0])}"\nbook: "{B["title"]}"\nauthor: "{B["author"]}"\n'
         f'year: {B["year"]}\nsanga: "{twig}"\ntags:\n  - tree\n  - tula\ncssclasses:\n  - g-noun\nverified: "no"\n{MARK}---\n',
         f"# {name}", "",
         f"> [!noun] 🍊 Tula · {B['author']}, *{B['title']}* ({B['year']}), {section}"]
    L += [f"> *{line}*" for line in modern]
    L += ["", "## In English", ""] + [f"{line}  " for line in en] + ["",
          "## Why it matters", "", note, "",
          f"> [!old]- Old spelling · as printed in {B['year']}"] + [f"> *{line}*  " for line in orig] + ["",
          "⚠️ The modern spelling and the English are mine. Not speaker-checked." + (f" {doubt}" if doubt else ""), "",
          "## Baybayin (first line)", "", bay(modern[0]), "",
          "## Say it", "", f"- *Rose, basahin natin ito nang malakas.* · Rose, let's read this aloud.", "",
          "## Sources", "", f"- [{B['src'][0]}]({B['src'][1]})", "",
          "## Relations", "",
          f"- sanga:: [[{bname(TWIGS[twig][0])}]] ({twig_label(twig)})",
          "- salita:: " + ", ".join(f"[[{w}]]" for w in words),
          f"- hub:: [[{B['title']}]]", "- person:: [[Rose]]", ""]
    return "\n".join(L)


def book_hub(key):
    B = BOOKS[key]
    vs = [v for v in VERSES if v[1] == key]
    L = [f'---\ntype: "hub"\ncat: "noun"\nauthor: "{B["author"]}"\nyear: {B["year"]}\ntags:\n  - tree\n  - tula\n'
         f'cssclasses:\n  - g-noun\nverified: "no"\n{MARK}---\n',
         f"# {B['title']}", "",
         f"> [!noun] 📜 {B['author']}, *{B['title']}* ({B['year']})", f"> {B['about']}", "",
         "## Verses in the vault", "", "| First line | English | Twig |", "|---|---|---|"]
    for v in vs:
        L.append(f"| [[{v[0]}\\|{v[4][0]}]] | {v[5][0]} | {twig_label(v[6])} |")
    L += ["", "The whole book is free to read at Project Gutenberg. Each note keeps the 1907 spelling next to my modern spelling and English.", "",
          "## Sources", "", f"- [{B['src'][0]}]({B['src'][1]})"] + [f"- [{n}]({u})" for n, u in B.get("about_src", [])] + ["",
          "## Relations", "", "- tree:: [[Tagalog Tree]]", "- culture:: [[Kultura]]", "- respect:: [[Respect ladder]]",
          "- word:: [[tula]]", "- person:: [[Rose]]", ""]
    return "\n".join(L)


def plan():
    names = all_names() | {v[0] for v in VERSES} | {b["title"] for b in BOOKS.values()}
    for must in ("Tagalog Tree", "Kultura", "Respect ladder", "tula", "Pampanga", "mano"):
        assert must in names, f"links to a missing note: {must}"
    files = {DIR / f"{v[0]}.md": verse_note(v, names) for v in VERSES}
    for k, b in BOOKS.items():
        files[DIR / f"{b['title']}.md"] = book_hub(k)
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
