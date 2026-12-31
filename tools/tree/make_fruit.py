#!/usr/bin/env python3
"""Write the Tagalog Tree's new fruit and leaves into the vault.

    python3 tools/tree/make_fruit.py          # write notes
    python3 tools/tree/make_fruit.py --check  # exit 1 if anything would change

Writes:
  sawikain/<idiom>.md + sawikain/Sawikain.md         (type idiom, hub)   from idioms_data.IDIOMS
  pahayag/<expression>.md + pahayag/Pahayag.md        (type pahayag, hub) from idioms_data.EXPRESSIONS
  words/<word>.md for anthro_data.WORDS                (type word)
Only files that carry `made-by: tree` are ever overwritten; a clash with a hand-made
note stops the script. Run tools/tree/grow.py afterwards to hang them on the tree.
"""
import argparse, os, re, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # tools/, for auto_lines
from auto_lines import keep_auto  # noqa: E402
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from idioms_data import IDIOMS, EXPRESSIONS, SOURCES, WAITING
from anthro_data import WORDS
import net
from scheme import TWIGS, BRANCHES

VAULT = HERE.parent.parent / "TAHANAN Vault"
MARK = 'made-by: "tree"\n'


def all_names():
    return {p.stem for p in VAULT.rglob("*.md") if not any(x.startswith(".") for x in p.relative_to(VAULT).parts)}


def bname(code):
    return f"Sanga {code} - {BRANCHES[code][0]}"


def twig_label(t):
    code, tw = TWIGS[t]
    return f"{t} {tw[1]} · {tw[2]}"


def src_lines(codes):
    out = []
    for c in codes.split():
        name, url = SOURCES[c]
        out.append(f"- [{name}]({url})" if url else f"- {name}")
    return out


def links(words, names):
    ws = []
    s = words
    for m in ["balang araw"]:
        if m in s:
            ws.append(m); s = s.replace(m, "")
    ws += s.split()
    missing = [w for w in ws if w not in names]
    if missing:
        raise SystemExit(f"links to notes that don't exist: {missing}")
    return ", ".join(f"[[{w}]]" for w in ws)


def fm(type_, extra):
    return f'---\ntype: "{type_}"\ncat: "noun"\n{extra}tags:\n  - tree\n  - {type_}\ncssclasses:\n  - g-noun\nverified: "no"\n{MARK}---\n'


def q(s):
    return s.replace('"', "'")


def idiom_note(e, kind, names):
    tl, lit, mean, setting, ex, exen, twig, words, srcs, note = e
    code = TWIGS[twig][0]
    L = [fm(kind, f'tl: "{q(tl)}"\nen: "{q(mean)}"\nliteral: "{q(lit)}"\nsanga: "{twig}"\n'),
         f"# {tl}", "",
         f"> [!noun] 🍊 {'Idiom' if kind == 'idiom' else 'Culture-bound expression'} · {mean}",
         f"> Word for word: *{lit}*.", "",
         "## Loob muna · from the inside", "", setting, ""]
    if note:
        L += [f"Note: {note}.", ""]
    L += ["## Say it", "", f"- *{ex}* · {exen}", "",
          "## Sources", ""] + src_lines(srcs) + ["",
          "## Relations", "",
          f"- sanga:: [[{bname(code)}]] ({twig_label(twig)})"]
    if words:
        L.append(f"- salita:: {links(words, names)}")
    L += [f"- hub:: [[{'Sawikain' if kind == 'idiom' else 'Pahayag'}]]"]
    if "Rose" in ex:
        L.append("- person:: [[Rose]]")
    L.append("")
    return "\n".join(L)


def word_note(w, names):
    tl, en, syl, twig, use, ex, exen, see, extra = w
    srcs = ["- Wiktionary, read through [kaikki.org](https://kaikki.org/dictionary/Tagalog/) on 7 December 2026"]
    srcs += [f"- {SOURCES[c][0]}" for c in extra.split()]
    L = [fm("word", f'tl: "{tl}"\nen: "{q(en)}"\n').replace('  - word\n', '  - g/noun\n  - anthropology\n')
         .replace('tags:\n  - tree\n', 'tags:\n'),
         f"# {tl}", "",
         f"> [!noun] 🟫 Noun · {en}", f"> *{tl}* · {en}.", "",
         "## Sound", "", f"syllables:: {syl}", "",
         "## Use", "", use, "",
         "## Sentence", "", f"- *{ex}* · {exen}", "",
         "## Sources", ""] + srcs + ["",
         "## Relations", "",
         f"- sanga:: [[{bname(TWIGS[twig][0])}]]",
         f"- see-also:: {links(see, names)}",
         "- person:: [[Rose]]", "",
         "## My palace", "", "placed-at::", "sounds-like::", "imago::", ""]
    return "\n".join(L)


def hub(kind, entries):
    title = "Sawikain" if kind == "idiom" else "Pahayag"
    L = [f'---\ntype: "hub"\ncat: "noun"\ntags:\n  - tree\ncssclasses:\n  - g-noun\nverified: "no"\n{MARK}---\n',
         f"# {title}", ""]
    if kind == "idiom":
        L += ["> [!noun] 🍊 Idioms: pictures that mean something else",
              "> A *sawikain* is a fixed phrase whose words paint one picture and mean another: *butas ang bulsa*, "
              "a hole in the pocket, means broke. (A *salawikain* is a whole proverb; see [[Salawikain]].)", ""]
    else:
        L += ["> [!noun] 🍊 Expressions that need the culture behind them",
              "> Words where a dictionary gloss is not enough: you need to know who says them, to whom, "
              "and what they feel. Values follow Filipino psychology's own terms first (see [[Kapwa - shared self]]).", ""]
    L += ["| Tagalog | Word for word | Means | Twig |", "|---|---|---|---|"]
    for e in sorted(entries, key=lambda e: e[0].lower()):
        L.append(f"| [[{e[0]}]] | {e[1]} | {e[2]} | {twig_label(e[6])} |")
    L += ["", "Every entry has at least two independent sources, listed on its note. "
          "The *from the inside* notes and example sentences are my own; nothing is speaker-checked yet.", ""]
    if kind == "pahayag":
        L += ["## Waiting for a second source", "",
              "Found in only one source so far, so not yet in the vault: " + WAITING + ".", ""]
    L += ["## Relations", "", "- tree:: [[Tagalog Tree]]", "- culture:: [[Kultura]]", "- map:: [[Mix-ups]]",
          "- person:: [[Rose]]", ""]
    return "\n".join(L)


def safe(name):
    return name.replace("/", "-")


def plan():
    names = all_names()
    new = {e[0] for e in IDIOMS + EXPRESSIONS} | {w[0] for w in WORDS}
    names |= new | {"Sawikain", "Pahayag"}
    files = {}
    for e in IDIOMS:
        files[VAULT / "sawikain" / f"{safe(e[0])}.md"] = idiom_note(e, "idiom", names)
    for e in EXPRESSIONS:
        files[VAULT / "pahayag" / f"{safe(e[0])}.md"] = idiom_note(e, "pahayag", names)
    for w in WORDS:
        files[VAULT / "words" / f"{w[0]}.md"] = net.tag(word_note(w, names), w[0])
    files[VAULT / "sawikain" / "Sawikain.md"] = hub("idiom", IDIOMS)
    files[VAULT / "pahayag" / "Pahayag.md"] = hub("pahayag", EXPRESSIONS)
    # fail loudly on a clash with a hand-made note anywhere in the vault
    by_name = {}
    for p in VAULT.rglob("*.md"):
        by_name.setdefault(p.stem, []).append(p)
    for p in files:
        for other in by_name.get(p.stem, []):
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
