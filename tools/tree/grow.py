#!/usr/bin/env python3
"""Grow the Tagalog Tree (Puno ng Tagalog) in the vault.

    python3 tools/tree/grow.py            # write puno/ and the sanga:: lines
    python3 tools/tree/grow.py --check    # fail if anything would change

Writes TAHANAN Vault/puno/:
  Tagalog Tree.md          the hub: roots (Rose), trunk (grammar), branches, Net link key
  Sanga NN - <name>.md     one note per branch: OCM codes, Rose line, twigs and their leaves,
                           bridge leaves, fruit (phrase sets, culture notes)
  Gap report.md            the table from report.py
and gives every word note on the tree a `- sanga:: [[Sanga NN - <name>]]` relation.
Running it twice gives the same files (idempotent). Standard library only.
"""
import argparse, re, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # tools/, for auto_lines
from auto_lines import keep_auto  # noqa: E402
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import net
from scheme import BRANCHES
from rose_lines import ROSE
from fruit import FRUIT
from report import build, markdown, leaves_of, fruit_of
from riddles_data import RIDDLES
from verse_data import VERSES
from cousins_data import SETS as COUSINS, KAP_SETS as KAP
from usapan_data import NOTES as USAPAN
RIDDLE_TL = {r[0]: r[1] for r in RIDDLES} | {v[0]: v[4][0] for v in VERSES} | {n: s[0] for n, s in (COUSINS | KAP).items()} | {n: s[0] for n, s in USAPAN.items()}

VAULT = HERE.parent.parent / "TAHANAN Vault"
PUNO = VAULT / "puno"
FM = '---\ntype: "{type}"\ncat: "noun"\ntags:\n  - tree\ncssclasses:\n  - g-noun\nverified: "no"\n{extra}---\n'

NET = [
    ("sanga", "branch of the tree this leaf hangs on", "OCM category"),
    ("kasingkahulugan", "same meaning (synonym)", "SYN"),
    ("kasalungat", "opposite (antonym)", "ANT"),
    ("uri-ng", "is a kind of", "ISA"),
    ("bahagi-ng", "is part of", "PART_OF"),
    ("gawa-sa", "is made from", "MADE_FROM"),
    ("nasa", "is found at", "LOCATED_AT"),
    ("ugat", "shares a root (Tagalog extra: one root, many affixes)", "(new)"),
    ("hiram-sa", "loanword from Spanish, Hokkien, English...", "(new)"),
    ("kultura", "cultural link: a custom, value or setting", "CULT_ASSOC"),
    ("alamat", "folklore or legend link", "MYTH_LINK"),
]


def bname(code):
    return f"Sanga {code} - {BRANCHES[code][0]}"


def word_branches():
    out = {}
    for code, b in BRANCHES.items():
        for t in b[3]:
            for w in leaves_of(t[0]):
                out.setdefault(w, [])
                if code not in out[w]:
                    out[w].append(code)
    return out


def twig_of(word):
    return [t[0] for b in BRANCHES.values() for t in b[3] if word in leaves_of(t[0])]


def branch_note(code, rows):
    tl, en, ocm, twigs = BRANCHES[code]
    rtl, ren = ROSE[code]
    L = [FM.format(type="sanga", extra=f'sanga: "{code}"\nocm: "{ocm}"\n'),
         f"# Sanga {code} · {tl}", "",
         f"> [!noun] 🌳 {en}",
         f"> OCM {ocm}. One branch of the [[Tagalog Tree]].", "",
         "## Ugat · the root", "",
         f"- *{rtl}* · {ren}", "- person:: [[Rose]]", "",
         "## Mga sangay · twigs", ""]
    for tc, ttl, ten, target, kw in twigs:
        r = next(x for x in rows if x["twig"] == tc)
        words = leaves_of(tc)
        L.append(f"### {tc} {ttl} · {ten}")
        L.append("")
        L.append(f"{r['have']} of {target} words · {r['status']} · {r['sent']} Tatoeba sentences touch it")
        L.append("")
        L.append("- dahon:: " + (", ".join(f"[[{w}]]" for w in words) if words else "*(empty: a gap to fill)*"))
        fr = fruit_of(tc)
        if fr:
            L.append("- bunga:: " + ", ".join(f"[[{n}]]" for n, k in fr))
        L.append("")
    bridges = sorted(w for w, bs in word_branches().items() if code in bs and len(bs) > 1)
    if bridges:
        L += ["## Tulay · bridge leaves", "",
              "These words also hang on another branch. Each one is a path across the tree.", ""]
        for w in bridges:
            others = [b for b in word_branches()[w] if b != code]
            L.append(f"- [[{w}]] → " + ", ".join(f"[[{bname(o)}]]" for o in others))
        L.append("")
    if code in FRUIT:
        L += ["## Bunga · fruit", "", "Phrase sets and culture notes that grow from this branch.", "", "- bunga:: " + ", ".join(f"[[{n}]]" for n in FRUIT[code]), ""]
    if code == "23":
        L += ["Every war word on this branch ends on a peace word: [[kapayapaan]].", ""]
    L += ["## Relations", "", "- tree:: [[Tagalog Tree]]", f"- report:: [[Gap report]]", ""]
    return "\n".join(L)


def hub(rows):
    have = sum(min(r["have"], r["target"]) for r in rows); tgt = sum(r["target"] for r in rows)
    L = [FM.format(type="hub", extra=""), "# Tagalog Tree · Puno ng Tagalog", "",
         "> [!noun] 🌳 Every word, sentence and idea, filed by the part of life it belongs to",
         "> Modelled on two tools from the Bashkir palace: the **OCM culture codes** (the anthropologists' "
         "Outline of Cultural Materials, which says *which part of life* a word belongs to) and **BashkortNet** "
         "(which says *how words touch each other*).", "",
         "![[Puno.svg]]", "",
         "*The picture is drawn by `tools/tree/poster.js` with the app's Puno room code; the app's Puno room is the same tree to tap and zoom.*", "",
         "## How the tree is built", "",
         "- **Ugat · roots = [[Rose]].** Every branch opens with a Rose sentence.",
         "- **Katawan · trunk = grammar.** One root grows many words through affixes: see [[Grammar Map]] and [[Root families]].",
         f"- **Sanga · branches:** {len(BRANCHES)} areas of life, each with its OCM codes.",
         "- **Sangay · twigs:** smaller areas inside a branch, numbered like 14.1.",
         "- **Dahon · leaves:** word notes. A leaf on two branches is a **bridge**.",
         "- **Bunga · fruit:** sentences, phrase sets, proverbs, [[Sawikain|idioms]], [[Pahayag|culture-bound expressions]] and culture notes.", "",
         "## Mga sanga · the branches", "",
         "| # | Sanga | Branch | Words / target | OCM |", "|---|---|---|---|---|"]
    for code, (tl, en, ocm, twigs) in BRANCHES.items():
        h = sum(r["have"] for r in rows if r["branch"] == code)
        t = sum(r["target"] for r in rows if r["branch"] == code)
        L.append(f"| {code} | [[{bname(code)}\\|{tl}]] | {en} | {h} / {t} | {ocm} |")
    L += ["", f"Filled: {have} of {tgt} target words. The [[Gap report]] shows every twig.", "",
          "## The Net · how leaves link", "",
          "Write these as relation lines under `## Relations` in any note. They are plain Obsidian links, "
          "so they show in the graph view and travel with the Zettelkasten.", "",
          "| Line | Means | BashkortNet |", "|---|---|---|"]
    for k, m, b in NET:
        L.append(f"| `{k}::` | {m} | {b} |")
    L += ["", "Example, on [[bahay]]: `- bahagi-ng:: [[bayan]]`, `- kultura:: [[Bahay at silong]]`.", "",
          "## Where the numbers come from", "",
          "Targets are a rough guess (15 to 40 words a twig, sized by how often the area comes up in daily life). "
          "Tatoeba counts come from the vault's own [[Sentence Bank]] data. "
          "`python3 tools/tree/grow.py` rebuilds this folder; `tools/tree/leaves.py` says which word hangs where.", "",
          "## Relations", "", "- person:: [[Rose]]", "- map:: [[Grammar Map]]", "- map:: [[Word Index]]",
          "- culture:: [[Kultura]]", ""]
    return "\n".join(L)


def gap(rows):
    md = markdown(rows).replace("# Tagalog Tree gap report", "# Gap report")
    md = re.sub(r"\| \*\*(\d\d)\*\* \| \*\*([^*]+)\*\*", lambda m: f"| **{m.group(1)}** | **[[{bname(m.group(1))}\\|{m.group(2)}]]**", md)
    return FM.format(type="index", extra="") + "\n" + md + "\n\nStatus: bare under 25 %, thin under 50 %, growing under 80 %, full from 80 %.\n\n## Relations\n\n- tree:: [[Tagalog Tree]]\n- person:: [[Rose]]\n"


def tag_word(text, branches):
    text = re.sub(r"^- sanga:: .*\n", "", text, flags=re.M)
    line = "".join(f"- sanga:: [[{bname(b)}]]\n" for b in branches)
    if "\n## Relations\n" in text:
        return text.replace("\n## Relations\n\n", "\n## Relations\n\n" + line, 1) if "\n## Relations\n\n" in text \
            else text.replace("\n## Relations\n", "\n## Relations\n" + line, 1)
    return text.rstrip("\n") + "\n\n## Relations\n\n" + line


# The sky over the tree follows the Philippine year. A general guide only: regions differ.
# Sources: PAGASA "Climate of the Philippines" (bagong.pagasa.dost.gov.ph/information/climate-philippines),
# Wikipedia "Climate of the Philippines", Inquirer "Weather 101" (2017). Checked 2026-12-08.
SEASONS = [
    {"key": "amihan", "tl": "Amihan", "en": "cool northeast wind, dry and breezy", "months": [12, 1, 2]},
    {"key": "tag-init", "tl": "Tag-init", "en": "hot dry season", "months": [3, 4, 5]},
    {"key": "habagat", "tl": "Habagat", "en": "southwest monsoon, the rains", "months": [6, 7, 8, 9]},
    {"key": "pagitan", "tl": "Tag-ulan, pa-amihan", "en": "rains easing, typhoons, the cool wind returns", "months": [10, 11]},
]
MONTHS = {m: i + 1 for i, m in enumerate("Enero Pebrero Marso Abril Mayo Hunyo Hulyo Agosto Setyembre Oktubre Nobyembre Disyembre".split())}


def year_rows():
    """Dates from kultura/Mga petsa - the Filipino year.md, for the sky's 'next' banner.
    The bold private row (our own day) is kept apart as rose_day; build_phone --public drops it."""
    p = VAULT / "kultura" / "Mga petsa - the Filipino year.md"
    out, rose_day = [], None
    for line in p.read_text(encoding="utf-8").splitlines():
        c = [x.strip() for x in line.strip().strip("|").split("|")]
        if c:  # month cells may be links: [[Marso]]/[[Abril]]
            c[0] = re.sub(r"\[\[([^\]|]+)(?:\|[^\]]+)?\]\]", r"\1", c[0])
        if len(c) != 4 or not c[0].split("/")[0] in MONTHS:
            continue
        ms = [MONTHS[m] for m in c[0].split("/")]
        if c[2].startswith("**"):
            d = re.match(r"\d+", c[1])
            assert d, f"private row has no day: {line}"
            rose_day = int(d.group())
            continue
        d = re.match(r"(\d+)", c[1])
        out.append({"m": ms, "d": int(d.group(1)) if d else None, "when": c[1],
                    "tl": c[2], "en": re.sub(r"\[\[([^\]|]+)(?:\|[^\]]+)?\]\]", r"\1", c[3])})
    assert len(out) >= 15, f"only {len(out)} dates parsed from Mga petsa"
    return out, rose_day


def tree_json(rows):
    """The tree as data for the app's Puno room: _data/puno/tree.json (read by app/build_data.py)."""
    import json
    from make_fruit import safe
    seeds = {}
    nag = PUNO / "Naghihintay.md"
    if nag.exists():
        for m in re.finditer(r"^- \*\*(\d\d\.\d) [^*]+\*\* \(\[\[[^\]]+\]\]\): (.+)$", nag.read_text(encoding="utf-8"), re.M):
            seeds[m.group(1)] = re.findall(r"([^,()]+?) \(([^)]*)\)", m.group(2))
    by = {}
    for r in rows:
        by.setdefault(r["branch"], []).append(r)
    out = []
    for code, (tl, en, ocm, _tw) in BRANCHES.items():
        twigs = []
        for r in by[code]:
            fr = [dict({"name": f, "note": safe(f), "kind": k}, **({"tl": RIDDLE_TL[f]} if k in ("bugtong", "tula", "pinsan", "usapan") else {}))
                  for f, k in fruit_of(r["twig"])]
            twigs.append({"code": r["twig"], "tl": r["tl"], "en": r["en"], "target": r["target"],
                          "have": r["have"], "status": r["status"], "words": leaves_of(r["twig"]),
                          "fruit": fr, "seeds": [[a.strip(), b] for a, b in seeds.get(r["twig"], [])]})
        rs = ROSE.get(code)
        out.append({"code": code, "tl": tl, "en": en, "ocm": ocm, "note": bname(code),
                    "rose": list(rs) if rs else None, "twigs": twigs})
    have = sum(min(r["have"], r["target"]) for r in rows); tgt = sum(r["target"] for r in rows)
    netl = {w: [[k, x] for k, x in v] for w, v in sorted(net.table().items())}
    year, rose_day = year_rows()
    data = {"made_by": "tools/tree/grow.py", "have": have, "target": tgt, "branches": out, "net": netl,
            "seasons": SEASONS, "year": year, "rose_day": rose_day}
    return json.dumps(data, ensure_ascii=False, indent=1, sort_keys=False) + "\n"


def plan():
    rows = build()
    files = {PUNO / "Tagalog Tree.md": hub(rows), PUNO / "Gap report.md": gap(rows),
             VAULT / "_data" / "puno" / "tree.json": tree_json(rows)}
    for code in BRANCHES:
        files[PUNO / f"{bname(code)}.md"] = branch_note(code, rows)
    for w, bs in word_branches().items():
        p = VAULT / "words" / f"{w}.md"
        files[p] = net.tag(tag_word(p.read_text(encoding="utf-8"), bs), w)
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
