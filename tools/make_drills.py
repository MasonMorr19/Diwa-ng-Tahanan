#!/usr/bin/env python3
"""Drill generator for the TAHANAN vault (zero dependencies).

Reads TAHANAN Vault/_data/tatoeba/tags.tsv (Tatoeba sentences tagged with
grammar notes and vault words) and writes one drill note per grammar note:

  drills/Drill - <grammar>.md   fill the gap, build it, say it in Tagalog
  drills/Drills.md              hub that lists every drill

It also adds a "- drill:: [[Drill - <grammar>]]" line to each grammar note,
right under its "- bank::" line (only once).

Runs are repeatable: the same --seed gives the same drills. Change the seed
for a fresh set. Sentences already shown on the bank page are skipped.

  py tools\\make_drills.py                 write all drill notes
  py tools\\make_drills.py --seed 2        a fresh set
  py tools\\make_drills.py --quiz ang      quick quiz in the terminal
  py tools\\make_drills.py --quiz completed --n 5
"""
import argparse
import csv
import random
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
VAULT = ROOT / "TAHANAN Vault"
TSV = VAULT / "_data" / "tatoeba" / "tags.tsv"
OUT = VAULT / "drills"
MIN_SENTENCES = 8
GAP, BUILD, SAY = 10, 5, 5

# Small words to blank out for each grammar note. Notes not listed here
# blank a vault word instead (for verb patterns, the conjugated verb, with
# its root as the hint).
TARGETS = {
    "ang": "ang", "ng": "ng", "sa": "sa", "mga": "mga", "na": "na",
    "nang": "nang", "nasa": "nasa", "kita": "kita", "sana": "sana",
    "kahit": "kahit", "hanggang": "hanggang", "ba": "ba", "pa": "pa",
    "naman": "naman", "lang": "lang lamang", "din": "din rin",
    "po-opo": "po opo", "huwag": "huwag", "maging": "maging naging magiging",
    "si-ni-kay": "si ni kay sina nina kina",
    "ang-pronouns": "ako ka ikaw siya kami tayo kayo sila",
    "ng-pronouns": "ko mo niya namin natin ninyo nila",
    "sa-pronouns": "akin iyo kaniya kanya amin atin inyo kanila",
    "respect-pronouns": "kayo ninyo inyo po",
    "demonstratives": "ito iyan iyon nito niyan niyon dito diyan doon",
    "negation": "hindi wala huwag",
    "may-wala": "may mayroon meron wala",
    "question-words": "ano sino saan kailan bakit paano ilan magkano alin nasaan",
    "alin-ano": "alin ano", "nasaan-saan": "nasaan saan",
    "nandito": "nandito nandiyan nandoon narito nariyan naroon",
    "connectors": "at pero kasi dahil kaya ngunit subalit",
    "if-sentences": "kung kapag",
    "comparison": "mas kaysa kaysa sa",
    "gusto-ayaw": "gusto ayaw ibig",
    "time-markers": "kahapon bukas ngayon mamaya kanina",
    "ability-verbs": "kaya puwede pwede maaari",
    "opinion-words": "akala palagay tingin",
    "tara-tayo": "tara",
    "counting": "isa dalawa tatlo apat lima anim pito walo siyam sampu",
    "quantity-words": "lahat marami kaunti bawat ilan",
    "position-words": "ibabaw ilalim loob labas harap likod tabi gitna",
    "sequence-words": "una pagkatapos saka tapos bago",
    "linker": "na",
}
TARGETS = {k: v.split() for k, v in TARGETS.items()}
VERB_TAGS = {"completed", "incompleted", "contemplated", "recently-completed",
             "actor-focus", "object-focus", "verb-chains", "ma-involuntary",
             "commands", "maki-pakiki", "makipag-", "mag-an-reciprocal",
             "ipag-benefactive", "perception-verbs", "mang-verbs"}
WORD_RE = re.compile(r"[\w'-]+", re.UNICODE)


def load_rows():
    with TSV.open(encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f, delimiter="\t", quoting=csv.QUOTE_NONE):
            r["grammar"] = [g for g in r["grammar"].split(",") if g]
            r["words"] = [w for w in r["words"].split(",") if w]
            r["tokens"] = WORD_RE.findall(r["tagalog"])
            yield r


def word_gloss():
    """tl word -> English gloss, from the word notes' frontmatter."""
    gloss = {}
    for p in (VAULT / "words").glob("*.md"):
        m = re.search(r'^en:\s*"?([^"\n]*)"?', p.read_text(encoding="utf-8"), re.M)
        if m:
            gloss[p.stem.lower()] = m.group(1).strip()
    return gloss


def shown_on_bank(tag):
    p = VAULT / "sentence-bank" / f"Bank - {tag}.md"
    if not p.exists():
        return set()
    return set(re.findall(r"sentences/show/(\d+)", p.read_text(encoding="utf-8")))


def gap(row, tag, gloss):
    """Return (prompt, answer, hint) or None."""
    toks = row["tokens"]
    targets = TARGETS.get(tag)
    if targets:
        for t in toks:
            if t.lower() in targets:
                return blank(row["tagalog"], t), t, "/".join(targets[:8])
    # verb or word drill: prefer an inflected form of a vault word
    for w in row["words"]:
        for t in toks:
            tl = t.lower()
            if w in tl and tl != w and len(w) >= 3:
                return blank(row["tagalog"], t), t, f"root: {w}"
    if tag in VERB_TAGS or tag.endswith("-pattern"):
        return None  # verb drills only blank a conjugated verb
    for w in row["words"]:
        for t in toks:
            if t.lower() == w:
                return blank(row["tagalog"], t), t, gloss.get(w, w)
    return None


def blank(text, tok):
    return re.sub(r"(?<![\w'-])" + re.escape(tok) + r"(?![\w'-])", "___", text, count=1)


def tiles(row, rnd):
    t = [x.lower() for x in row["tokens"]]
    order = t[:]
    for _ in range(5):
        rnd.shuffle(order)
        if order != t:
            break
    return " / ".join(order)


def link(row):
    i = row['tgl_id']
    if i.startswith("laser-"):
        return f"[LASER {i[6:]}](https://github.com/facebookresearch/LASER/tree/main/data/tatoeba/v1)"
    return f"[#{i}](https://tatoeba.org/en/sentences/show/{i})"


def pick(rows, tag, seed):
    skip = shown_on_bank(tag)
    pool = [r for r in rows if tag in r["grammar"] and r["tgl_id"] not in skip
            and 3 <= len(r["tokens"]) <= 10]
    rnd = random.Random(f"{seed}:{tag}")
    rnd.shuffle(pool)
    pool.sort(key=lambda r: not r["words"])  # sentences with vault words first
    return pool, rnd


def drill_note(tag, rows, gloss, seed):
    pool, rnd = pick(rows, tag, seed)
    used, gaps = set(), []
    for r in pool:
        g = gap(r, tag, gloss)
        if g:
            gaps.append((r, g))
            used.add(r["tgl_id"])
        if len(gaps) == GAP:
            break
    rest = [r for r in pool if r["tgl_id"] not in used]
    build, say = rest[:BUILD], rest[BUILD:BUILD + SAY]
    if len(gaps) + len(build) + len(say) < MIN_SENTENCES:
        return None
    total = sum(1 for r in rows if tag in r["grammar"])
    words = sorted({w for r, _ in gaps for w in r["words"]} |
                   {w for r in build + say for w in r["words"]})
    L = ["---", 'type: "drill"', f'grammar: "{tag}"', f"seed: {seed}",
         f"pool: {total}", 'source: "Tatoeba (CC BY 2.0 FR)"',
         "tags:", "  - drill", 'verified: "no"', "---", "",
         f"# Drill - {tag}", "",
         f"> [!question] 🟨 Drill · [[{tag}]]",
         f"> {len(gaps)} gaps, {len(build)} builds and {len(say)} say-it items, "
         f"drawn from {total} Tatoeba sentences. Answers fold out below each part.",
         f"> More sentences: [[Bank - {tag}]] · all drills: [[Drills]]", "",
         "## Fill the gap", ""]
    for i, (r, (p, a, h)) in enumerate(gaps, 1):
        L.append(f"{i}. {p} *({h})*  \n   *{r['english']}*")
    L += ["", "> [!success]- Answers"]
    for i, (r, (p, a, h)) in enumerate(gaps, 1):
        L.append(f"> {i}. **{a}** · {r['tagalog']} {link(r)}")
    L += ["", "## Build it", "", "Put the tiles in order.", ""]
    for i, r in enumerate(build, 1):
        L.append(f"{i}. {tiles(r, rnd)}  \n   *{r['english']}*")
    L += ["", "> [!success]- Answers"]
    for i, r in enumerate(build, 1):
        L.append(f"> {i}. {r['tagalog']} {link(r)}")
    L += ["", "## Say it in Tagalog", "", "Say it out loud first, then check.", ""]
    for i, r in enumerate(say, 1):
        L.append(f"{i}. {r['english']}")
    L += ["", "> [!success]- Answers"]
    for i, r in enumerate(say, 1):
        L.append(f"> {i}. {r['tagalog']} {link(r)}")
    L += ["", "## Relations", "", f"- grammar:: [[{tag}]]", f"- bank:: [[Bank - {tag}]]",
          "- hub:: [[Drills]]"]
    if words:
        L.append("- words:: " + ", ".join(f"[[{w}]]" for w in words))
    L += ["", "*Sentences from Tatoeba (tatoeba.org), CC BY 2.0 FR. Auto-picked: "
          "a few may be near misses. ⚠️ Check with a speaker.*", ""]
    return "\n".join(L), len(gaps) + len(build) + len(say)


def hub(made, seed):
    L = ["---", 'type: "hub"', "tags:", "  - drill", 'verified: "no"', "---", "",
         "# Drills", "",
         "> [!question] 🟨 Practice drills from the sentence bank",
         f"> {len(made)} drills, one per grammar note: fill the gap, build the sentence "
         "from tiles, say it in Tagalog. Made by `tools/make_drills.py` "
         f"(seed {seed}); run it with another `--seed` for a fresh set, or "
         "`--quiz <grammar>` for a quick quiz in the terminal.",
         "> Back to [[Sentence Bank]] · [[Grammar Map]] · [[Rose]]", "",
         "| Drill | Grammar | Items |", "|---|---|---|"]
    for tag, n in sorted(made.items()):
        L.append(f"| [[Drill - {tag}]] | [[{tag}]] | {n} |")
    L.append("")
    return "\n".join(L)


def add_drill_line(tag):
    p = VAULT / "grammar" / f"{tag}.md"
    if not p.exists():
        return False
    s = p.read_text(encoding="utf-8")
    line = f"- drill:: [[Drill - {tag}]]"
    if line in s:
        return False
    m = re.search(r"^- bank::.*$", s, re.M)
    if not m:
        return False
    s = s[:m.end()] + "\n" + line + s[m.end():]
    p.write_text(s, encoding="utf-8", newline="\n")
    return True


def quiz(rows, tag, n):
    gloss = word_gloss()
    pool = [r for r in rows if tag in r["grammar"] and 3 <= len(r["tokens"]) <= 10]
    random.shuffle(pool)
    score = asked = 0
    for r in pool:
        g = gap(r, tag, gloss)
        if not g:
            continue
        p, a, h = g
        asked += 1
        print(f"\n{asked}. {p}   ({h})\n   {r['english']}")
        try:
            got = input("   > ").strip()
        except (EOFError, KeyboardInterrupt):
            break
        if got.lower() == a.lower():
            score += 1
            print("   ✓ Tama!")
        else:
            print(f"   ✗ {a}  ·  {r['tagalog']}")
        if asked == n:
            break
    print(f"\n{score}/{asked}")


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--quiz", metavar="GRAMMAR")
    ap.add_argument("--n", type=int, default=10)
    a = ap.parse_args()
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    rows = list(load_rows())
    if a.quiz:
        return quiz(rows, a.quiz, a.n)
    gloss = word_gloss()
    tags = sorted({g for r in rows for g in r["grammar"]
                   if (VAULT / "grammar" / f"{g}.md").exists()})
    OUT.mkdir(exist_ok=True)
    made, lines = {}, 0
    for tag in tags:
        res = drill_note(tag, rows, gloss, a.seed)
        if not res:
            continue
        text, n = res
        (OUT / f"Drill - {tag}.md").write_text(text, encoding="utf-8", newline="\n")
        made[tag] = n
        lines += add_drill_line(tag)
    (OUT / "Drills.md").write_text(hub(made, a.seed), encoding="utf-8", newline="\n")
    print(f"{len(made)} drills written to {OUT} ({sum(made.values())} items); "
          f"{lines} grammar notes got a drill link")


if __name__ == "__main__":
    main()
