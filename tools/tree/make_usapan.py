#!/usr/bin/env python3
"""Write conversational Tagalog (usapan) phrase sets into phrases/.

    python3 tools/tree/make_usapan.py          # write notes
    python3 tools/tree/make_usapan.py --check  # exit 1 if anything would change

Writes six phrase-set notes (type phrases, so the app's Parirala room shows them):
fillers, quick reactions, short dialogues, short spoken forms, po/opo and Taglish. Every Tatoeba line is checked against
_data/tatoeba/tags.tsv. Only files carrying `made-by: tree` are overwritten.
"""
import argparse, csv, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # tools/, for auto_lines
from auto_lines import keep_auto  # noqa: E402
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE)); sys.path.insert(0, str(HERE.parent.parent / "app"))
from usapan_data import (SRC, FILLERS, REACTIONS, DIALOGUES, NOTES, DIALOGUE_SRC, SHORT_FORMS,
                         PO_PAIRS, PO_RULES, HO_VIEWS, TAGLISH, TAGLISH_RULES)
from scheme import TWIGS
from make_fruit import MARK, all_names, bname, twig_label
import tahanan_codes as codes

VAULT = HERE.parent.parent / "TAHANAN Vault"
DIR = VAULT / "phrases"


def tatoeba():
    with open(VAULT / "_data/tatoeba/tags.tsv", encoding="utf-8") as f:
        return {r[0]: (r[2], r[3]) for r in csv.reader(f, delimiter="\t", quoting=csv.QUOTE_NONE)}


def beats(line):
    words = line.replace("…", " ").split()
    out = []
    for w in words:
        core = w.strip(".,;:!?\"'")
        if not core:
            continue
        out.append("-".join("·".join(codes.syllables(part)) for part in core.lower().split("-") if part))
    return " ".join(out)


def cite(s):
    t, u = SRC[s]
    return f"[{t}]({u})" if u else t


def head(name, title, twig, intro, tags):
    return [f'---\ntype: "phrases"\ncat: "particle"\nsanga: "{twig}"\ntags:\n  - tree\n  - usapan\n  - phrase-bank\n'
            f'cssclasses:\n  - g-particle\nverified: "no"\n{MARK}---\n',
            f"# {name}", "", f"> [!particle] 💬 Usapan · {title}", f"> {intro}", ""]


def tail(twig, extra=()):
    return ["## Relations", "", f"- sanga:: [[{bname(TWIGS[twig][0])}]] ({twig_label(twig)})", "- hub:: [[Phrase Bank]]",
            *extra, "- person:: [[Rose]]", ""]


def fillers(tt, names):
    name = "Usapan - Fillers"; title, twig, intro = NOTES[name]
    L = head(name, title, twig, intro, ())
    L += ["## Phrases", "", "| Tagalog | English | Links |", "|---|---|---|"]
    for w, *_r in FILLERS:
        _, _, tl, en, ex, *_ = (w, *_r)
        L.append(f"| {tl} | {en} | {'[[' + w + ']]' if w in names else ''} |")
    L += ["", "## What each word does", ""]
    for w, does, tl, en, ex, srcs, who in FILLERS:
        if ex.startswith("tt:"):
            assert tl in tt.get(ex[3:], ("",))[0], f"Tatoeba {ex} does not match: {tl}"
        src = f"Tatoeba {ex[3:]}" if ex.startswith("tt:") else SRC[ex][0].split(",")[0]
        L += [f"### {w}", "", does, "", f"- *{tl}* · {en} ({src})", f"- Who to whom: {who}",
              "- Sources: " + "; ".join(cite(s) for s in srcs), ""]
    L += ["⚠️ The descriptions are my summaries of the sources; how they feel in real talk is not speaker-checked.", "",
          "## Say it in beats", ""] + [f"- {tl} → *{beats(tl)}*" for _, _, tl, *_ in FILLERS] + ["",
          "## Rose lines", "", "> 🌹 Rose, maganda ang araw, di ba?", "> *Rose, it's a lovely day, isn't it?*", ""]
    links = [f"[[{w}]]" for w in ("kasi", "pala", "naman", "nga", "ba") if w in names]
    return name, "\n".join(L + tail(twig, ["- words:: " + ", ".join(links), "- see:: [[Interjections]]"]))


def reactions(tt, names):
    name = "Usapan - Quick reactions"; title, twig, intro = NOTES[name]
    L = head(name, title, twig, intro, ())
    L += ["## Phrases", "", "| Tagalog | English | When you say it |", "|---|---|---|"]
    for tl, en, i, when in REACTIONS:
        assert tl in tt.get(str(i), ("",))[0], f"Tatoeba {i} does not match: {tl}"
        L.append(f"| {tl} | {en} | {when} |")
    L += ["", "Every line is a Tatoeba sentence (ids: " + ", ".join(str(r[2]) for r in REACTIONS) + "). The *when* column is my own note ⚠️.", "",
          "## Say it in beats", ""] + [f"- {tl} → *{beats(tl)}*" for tl, *_ in REACTIONS] + ["",
          "## Rose lines", "", "> 🌹 Talaga, Rose? Ang galing naman!", "> *Really, Rose? How wonderful!*", ""]
    return name, "\n".join(L + tail(twig, ["- see:: [[Usapan - Fillers]], [[Usapan - Short dialogues]]"]))


def dialogues(tt, names):
    name = "Usapan - Short dialogues"; title, twig, intro = NOTES[name]
    L = head(name, title, twig, intro, ())
    L += ["## Phrases", "", "| Tagalog | English | Links |", "|---|---|---|"]
    seen = set()
    for _, _, _, lines, _ in DIALOGUES:
        for sp, tl, en, i in lines:
            assert tl in tt.get(str(i), ("",))[0], f"Tatoeba {i} does not match: {tl}"
            if tl not in seen:
                seen.add(tl); L.append(f"| {tl} | {en} |  |")
    L += [""]
    for t, setting, who, lines, notice in DIALOGUES:
        L += [f"## {t}", "", f"*{setting}* {who}", ""]
        L += [f"> **{sp}:** *{tl}*  \n> {en}" + ("  " if k < len(lines) - 1 else "") for k, (sp, tl, en, i) in enumerate(lines)]
        L += ["", f"What to notice: {notice}", ""]
        if t in DIALOGUE_SRC:
            L += ["Sources for the greeting: " + "; ".join(cite(s) for s in DIALOGUE_SRC[t]), ""]
    ids = [str(i) for d in DIALOGUES for *_, i in d[3]]
    L += ["⚠️ Each line is a real Tatoeba sentence (ids " + ", ".join(ids) + "); putting them together as a conversation is my own arrangement. Not speaker-checked.", "",
          "## Say it in beats", ""] + [f"- {tl} → *{beats(tl)}*" for tl in sorted(seen)] + ["",
          "## Rose lines", "", "> 🌹 Rose, kumain ka na ba?", "> *Rose, have you eaten yet?*", ""]
    return name, "\n".join(L + tail(twig, ["- see:: [[Usapan - Fillers]], [[Usapan - Quick reactions]], [[Greetings]]"]))


def check(tt, tl, i, en=None):
    row = tt.get(str(i), ("", ""))
    assert tl in row[0], f"Tatoeba {i} does not match: {tl}"
    assert en is None or en == row[1], f"Tatoeba {i} English differs: {en!r} vs {row[1]!r}"


def sname(s):
    return {"devos": "De Vos", "kaikki": "Wiktionary", "tatoeba": "Tatoeba"}.get(s, SRC[s][0].split(",")[0])


def where(src):
    return f"Tatoeba {src}" if not isinstance(src, str) or src.startswith("laser-") else sname(src)


def short_forms(tt, names):
    name = "Usapan - Short spoken forms"; title, twig, intro = NOTES[name]
    L = head(name, title, twig, intro, ())
    L += ["## Phrases", "", "| Tagalog | English | Links |", "|---|---|---|"]
    for full, short, tl, en, i, srcs, note in SHORT_FORMS:
        if i:
            check(tt, tl, i, en)
            L.append(f"| {tl} | {en} | {'[[' + full.split()[0] + ']]' if full.split()[0] in names else ''} |")
    L += ["", "## Long and short", "", "| Book form | Said | What it is | Sources |", "|---|---|---|---|"]
    for full, short, tl, en, i, srcs, note in SHORT_FORMS:
        L.append(f"| {full} | **{short}** | {note} | {', '.join(sname(s) for s in srcs)} |")
    L += ["", "## Heard in real lines", ""]
    L += [f"- *{tl}* · {en} ({where(i)}): **{short}** for *{full}*" for full, short, tl, en, i, *_ in SHORT_FORMS if i]
    L += ["", "Sources: " + "; ".join(cite(s) for s in sorted({s for r in SHORT_FORMS for s in r[5]})), "",
          "⚠️ The notes are my summaries. Which short forms sound natural to an elder is not speaker-checked: with *po*, many people keep the long forms.", "",
          "## Say it in beats", ""] + [f"- {tl} → *{beats(tl)}*" for _, _, tl, _, i, *_ in SHORT_FORMS if i] + ["",
          "## Rose lines", "", "> 🌹 Rose, ang ganda mo, 'di ba?", "> *Rose, you're beautiful, aren't you?*", ""]
    links = [f"[[{w}]]" for w in ("ito", "iyan", "iyon", "huwag", "hindi", "bakit", "ayaw") if w in names]
    return name, "\n".join(L + tail(twig, ["- words:: " + ", ".join(links), "- see:: [[Usapan - Fillers]], [[Usapan - Taglish]]"]))


def po_ladder(tt, names):
    name = "Usapan - Po at opo"; title, twig, intro = NOTES[name]
    L = head(name, title, twig, intro, ())
    L += ["## Phrases", "", "| Tagalog | English | Links |", "|---|---|---|"]
    for plain, ps, polite, qs, en, what in PO_PAIRS:
        for tl, s in ((plain, ps), (polite, qs)):
            if not isinstance(s, str) or s.startswith("laser-"):
                check(tt, tl, s)
        L.append(f"| {polite} | {en} | [[po]] |")
    L += ["", "## To a friend, to an elder", "", "| To a friend | To an elder or stranger | English | What changed |", "|---|---|---|---|"]
    for plain, ps, polite, qs, en, what in PO_PAIRS:
        L.append(f"| {plain} ({where(ps)}) | **{polite}** ({where(qs)}) | {en} | {what} |")
    L += ["", "## The rules", ""]
    L += [f"- {r} ({', '.join(sname(s) for s in srcs)})" for r, srcs in PO_RULES]
    L += ["", "## Po or ho? The sources disagree", ""]
    L += [f"- {sname(s)}: {v}" for s, v in HO_VIEWS]
    L += ["", "So: *po* is the safe default. *Ho* is fine and common, but whether it sounds less formal depends on who you ask ⚠️.", "",
          "## Loob muna (the inside view)", "",
          "*Po* is not only grammar. It shows *galang* (respect) and keeps *hiya* (social face) smooth for both people: you place yourself kindly in the order of age, "
          "and the elder can answer warmly without *po*. My summary, from the sources above and [[Respect ladder]] ⚠️.", "",
          "Sources: " + "; ".join(cite(s) for s in sorted({s for _, ss in PO_RULES for s in ss} | {"tatoeba"})), "",
          "## Say it in beats", ""] + [f"- {p[2]} → *{beats(p[2])}*" for p in PO_PAIRS] + ["",
          "## Rose lines", "", "> 🌹 Kumusta ka, Rose?", "> *How are you, Rose?* No *po* here: partners and friends say *ka*.", ""]
    links = [f"[[{w}]]" for w in ("po", "opo", "kayo", "ikaw") if w in names]
    return name, "\n".join(L + tail(twig, ["- words:: " + ", ".join(links), "- see:: [[Respect ladder]], [[Greetings]], [[Usapan - Short dialogues]]"]))


def taglish(tt, names):
    name = "Usapan - Taglish"; title, twig, intro = NOTES[name]
    L = head(name, title, twig, intro, ())
    L += ["## Phrases", "", "| Tagalog | English | What to notice |", "|---|---|---|"]
    for tl, en, i, what in TAGLISH:
        check(tt, tl, i, en)
        L.append(f"| {tl} | {en} | {what} |")
    L += ["", "## How it works", ""]
    L += [f"- {r} ({', '.join(sname(s) for s in srcs)})" for r, srcs in TAGLISH_RULES]
    L += ["", "## Spelling: two habits", "",
          "Some writers keep the English spelling (*nag-enjoy*, *mag-shopping*); others spell by sound (*bisi*, *wik-end*, *magteteyk-awt*, *awt op stak*). "
          "Both turn up in the Tatoeba lines above. Which one people prefer, and where, is my observation, not a sourced rule ⚠️.", "",
          "Every line is a Tatoeba sentence (ids: " + ", ".join(str(r[2]) for r in TAGLISH) + ").", "",
          "Sources: " + "; ".join(cite(s) for s in ("devos", "wikitaglish", "tatoeba")), "",
          "## Say it in beats", ""] + [f"- {tl} → *{beats(tl)}*" for tl, *_ in TAGLISH] + ["",
          "## Rose lines", "", "> 🌹 Rose, nag-enjoy ka ba ngayong araw?", "> *Rose, did you have fun today?*", ""]
    return name, "\n".join(L + tail(twig, ["- see:: [[Loanword roads]], [[Usapan - Short spoken forms]], [[Mix-ups]]"]))


def plan():
    names = all_names() | set(NOTES)
    for must in ("Phrase Bank", "Interjections", "Greetings", "Rose", "Respect ladder", "Loanword roads", "Mix-ups", "po"):
        assert must in names, f"links to a missing note: {must}"
    tt = tatoeba()
    files = dict((DIR / f"{n}.md", t) for n, t in (f(tt, names) for f in (fillers, reactions, dialogues, short_forms, po_ladder, taglish)))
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
                p.write_text(txt, encoding="utf-8")
    print(f"{'would change' if a.check else 'wrote'} {changed} files")
    sys.exit(1 if a.check and changed else 0)
