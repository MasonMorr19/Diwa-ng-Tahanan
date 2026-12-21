#!/usr/bin/env python3
"""Write the bugtong (riddle) fruit of the Tagalog Tree into the vault.

    python3 tools/tree/make_riddles.py          # write notes
    python3 tools/tree/make_riddles.py --check  # exit 1 if anything would change

Writes bugtong/Bugtong - <answer>.md (type bugtong, two sources each) and the hub
bugtong/Mga Bugtong.md, whose table keeps the one-source riddles exactly as printed.
Only files that carry `made-by: tree` are ever overwritten. Run grow.py afterwards.
"""
import argparse, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # tools/, for auto_lines
from auto_lines import keep_auto  # noqa: E402
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE)); sys.path.insert(0, str(HERE.parent.parent / "app"))
from riddles_data import RIDDLES, WAITING, SRC
from scheme import TWIGS
from make_fruit import MARK, all_names, bname, twig_label, q
import tahanan_codes as codes

VAULT = HERE.parent.parent / "TAHANAN Vault"
DIR = VAULT / "bugtong"
HUB = "Mga Bugtong"


def bay(line):
    """Baybayin for a whole line, word by word, punctuation kept."""
    out = []
    for tok in line.replace("'", "").replace('"', '').split():
        core = tok.strip(".,;:!?/")
        b = codes.baybayin(core.lower()) if core else ""
        out.append(b + ("᜶" if tok.endswith((".", "?", "!")) else "᜵" if tok.endswith((",", ";")) else ""))
    return " ".join(out)


def riddle_note(r, names):
    name, tl, en, ans, ans_en, twig, old, old_src, srcs, mine, note = r[:11]
    kin = r[11] if len(r) > 11 else []
    code = TWIGS[twig][0]
    ans_link = f"[[{ans}]]" if ans in names else f"*{ans}*"
    L = [f'---\ntype: "bugtong"\ncat: "noun"\ntl: "{q(tl)}"\nen: "{q(en)}"\nanswer: "{ans}"\nlang: "Tagalog"\nsanga: "{twig}"\n'
         f'tags:\n  - tree\n  - bugtong\ncssclasses:\n  - g-noun\nverified: "no"\n{MARK}---\n',
         f"# {name}", "",
         f"> [!noun] 🍊 Bugtong · a riddle",
         f"> *{tl}*",
         f"> {en}", "",
         "> [!success]- Sagot · the answer",
         f"> {ans_link} · {ans_en}", "",
         "## Baybayin", "", bay(tl), "",
         "## Why it works", "", note, ""]
    if old:
        L += ["> [!old]- Old spelling · as printed in " + old_src, f"> *{old}*", ""]
    if kin:
        L += ["## The same picture in another language", ""]
        L += [f"- Starr no. {no} ({lang}): {en_k}" for no, lang, _, en_k in kin] + [""]
        L += ["> [!old]- Old spelling · the 1909 " + " and ".join(sorted({k[1].split(',')[0] for k in kin})) + " text"]
        L += [f"> *{txt}* (no. {no})  " for no, _, txt, _ in kin] + [""]
    if mine:
        L += ["⚠️ The riddle above is my own modern spelling of the old form. Not speaker-checked.", ""]
    L += ["## Say it", "",
          "Riddles start with *Bugtong-bugtong!* and the listener answers *Ano ito?* (What is it?). "
          "The English line is my own plain translation.", "",
          f"- *Rose, bugtong-bugtong! {tl} Ano ito?* · Rose, a riddle! … What is it?", "",
          "## Sources", ""] + [f"- [{SRC[s][0]}]({SRC[s][1]})" for s in srcs] + ["",
          "## Relations", "",
          f"- sanga:: [[{bname(code)}]] ({twig_label(twig)})"]
    if ans in names:
        L.append(f"- sagot:: [[{ans}]]")
    L += [f"- hub:: [[{HUB}]]", "- person:: [[Rose]]", ""]
    return "\n".join(L)


def hub(names):
    L = [f'---\ntype: "hub"\ncat: "noun"\ntags:\n  - tree\n  - bugtong\ncssclasses:\n  - g-noun\nverified: "no"\n{MARK}---\n',
         f"# {HUB}", "",
         "> [!noun] 🍊 Bugtong: riddles, the oldest Filipino word game",
         "> One person says *Bugtong-bugtong!* and a picture in words; the others answer *Ano ito?* and guess. "
         "Riddles teach how Tagalog sees everyday things: a coconut is two skies with water between, eyes are two black stones that travel far.", "",
         "## Riddles with two sources", "",
         "| Bugtong | Sagot (answer) | Twig |", "|---|---|---|"]
    for r in sorted(RIDDLES, key=lambda r: r[0]):
        L.append(f"| [[{r[0]}\\|{r[1]}]] | {r[3]} | {twig_label(r[5])} |")
    L += ["", "Cover the answer column and guess first. Each note hides its answer in a fold and has the riddle in Baybayin, "
          "the old form in a fold where there is one, and its sources.", "",
          "## Waiting for a second source", "",
          f"From [{SRC['starr'][0]}]({SRC['starr'][1]}), printed exactly as Starr has them, old spelling and all "
          "(*c* and *qu* for k, *u* for w, *nang* for ng). His English is kept, sometimes shortened. "
          "Starr calls the last group *Bisayan*, but words like *sang*, *nga*, *ua-ay* and *cag* look like Hiligaynon (Ilonggo), "
          "not the Cebuano of the [[Bisaya]] wing. Bawdy riddles and ones that need church history to make sense are left out.", "",
          f"> [!old]- Old spelling · {len(WAITING)} riddles as printed in 1909",
          "> | No. | Language | Riddle (1909 spelling) | English | Answer | Twig |", "> |---|---|---|---|---|---|"]
    for no, lang, txt, en, ans, twig, why in WAITING:
        L.append(f"> | {no} | {lang} | *{txt}* | {en} | {ans} | {twig} |")
    L += ["", "### What they mean", "",
          "Starr's English (shortened) and why each one works. Open the fold above for the riddles as printed in 1909.", "",
          "| No. | Language | English | Answer | Why it works |", "|---|---|---|---|---|"]
    for no, lang, txt, en, ans, twig, why in WAITING:
        L.append(f"| {no} | {lang.split(',')[0]} | {en} | {ans} | {why} |")
    L += ["", "## Relations", "", "- tree:: [[Tagalog Tree]]", "- culture:: [[Kultura]]",
          "- cousins:: [[Bisaya]], [[Kapampangan]]", "- script:: [[Baybayin]]", "- person:: [[Rose]]", ""]
    return "\n".join(L)


def plan():
    names = all_names() | {r[0] for r in RIDDLES} | {HUB}
    for must in ("Bisaya", "Kapampangan", "Baybayin", "Kultura", "Tagalog Tree", "Old barangay",
                 "Mga pamahiin - beliefs elders pass on"):
        assert must in names, f"hub links to a missing note: {must}"
    files = {DIR / f"{r[0]}.md": riddle_note(r, names) for r in RIDDLES}
    files[DIR / f"{HUB}.md"] = hub(names)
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
