#!/usr/bin/env python3
"""Grow new leaves (word notes) on the Tagalog Tree from nouns_data.py, using Tatoeba as evidence.

    python3 tools/tree/make_leaves.py          # write notes
    python3 tools/tree/make_leaves.py --check  # exit 1 if anything would change

A candidate becomes a word note only if a sentence pair in TAHANAN Vault/_data/tatoeba/tags.tsv
uses the Tagalog word (or its linked form, -ng) and the English side matches the gloss regex.
The note quotes up to two of the shortest such pairs, credited to Tatoeba (CC BY 2.0 FR).
A word on more than one twig gets one note that hangs on each (a bridge leaf).
Candidates without evidence are listed in puno/Naghihintay.md, the waiting list.
Words that already have a note are left alone. Only `made-by: "tree"` notes are overwritten.
Deterministic: same input, same files.
"""
import argparse, csv, re, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # tools/, for auto_lines
from auto_lines import keep_auto  # noqa: E402
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent.parent / "app"))
from nouns_data import ALL
import net
from scheme import TWIGS, BRANCHES
from tahanan_codes import syllables

VAULT = HERE.parent.parent / "TAHANAN Vault"
MARK = 'made-by: "tree"\n'
TOK = re.compile(r"[a-zñ'-]+")
# Sentences on these topics are skipped as examples: this is a gentle study app, often shared.
HEAVY = re.compile(r"\b(sex\w*|kill\w*|cancer|suicide|murder\w*|naked|drunk|guns?|rape\w*|die[sd]?|dead|death|races?|racis\w*)\b", re.I)

# Single sentences skipped by id: a person described by skin colour, an animal run over,
# and an odd first example where a plainer one exists.
EXCLUDE = {"8635154", "2281230", "2782240",
           # round three: insults (ka, relihiyon), smoking, an odd piano scene, "they smell bad"
           "1616220", "2055657", "3667721", "1358353", "2141969", "2882293",
           "2921298", "8635093", "8635096", "8635111"}


def bname(code):
    return f"Sanga {code} - {BRANCHES[code][0]}"


def bank():
    with open(VAULT / "_data/tatoeba/tags.tsv", encoding="utf-8") as f:
        rows = list(csv.DictReader(f, delimiter="\t"))
    return [(r, set(TOK.findall(r["tagalog"].lower()))) for r in rows]


def forms(tl):
    f = {tl, tl + "ng", tl + "'t", tl + "'y"}
    if tl.endswith("n"):
        f.add(tl[:-1] + "ng")
    return f


def evidence(rows, tl, rx):
    p = re.compile(r"\b(" + rx + r")", re.I)
    fs = forms(tl.lower())
    hits = [r for r, t in rows if t & fs and r["tgl_id"] not in EXCLUDE and p.search(r["english"]) and not HEAVY.search(r["english"]) and len(r["tagalog"]) <= 140]
    hits.sort(key=lambda r: (len(r["tagalog"]), r["tgl_id"]))
    return hits


def existing():
    out = {}
    for p in VAULT.rglob("*.md"):
        out.setdefault(p.stem.lower(), []).append(p)
    return out


def plan():
    rows = bank()
    have = existing()
    merged = {}   # tl -> {"en": [...], "twigs": [...], "rx": [...]}
    order = []
    for twig, lst in ALL.items():
        if twig not in TWIGS:
            raise SystemExit(f"unknown twig {twig}")
        for tl, en, rx, *pos in lst:
            m = merged.setdefault(tl, {"en": [], "twigs": [], "rx": []})
            if pos:
                m["pos"] = pos[0]
            if tl not in order:
                order.append(tl)
            for part in en.split("; "):
                if part not in m["en"]:
                    m["en"].append(part)
            if twig not in m["twigs"]:
                m["twigs"].append(twig)
            m["rx"].append(rx)
    from verbs_data import VERBS
    for root, cls, ven, vrx, vtwig in VERBS:
        if root in merged:
            merged[root]["twigs"].append(vtwig)
            merged[root]["verb"] = (cls, ven, vrx)
    files, grown, waiting, skipped = {}, {}, {}, []
    for tl in order:
        m = merged[tl]
        hand = [p for p in have.get(tl.lower(), []) if MARK not in p.read_text(encoding="utf-8")]
        if hand:
            skipped.append(tl)
            continue
        hits = evidence(rows, tl, "|".join(m["rx"]))
        if not hits:
            for t in m["twigs"]:
                waiting.setdefault(t, []).append(f"{tl} ({'; '.join(m['en'])})")
            continue
        grown[tl] = m["twigs"]
        extra = []
        if "verb" in m:
            from make_verbs import seen_forms, forms_section
            cls, ven, vrx = m["verb"]
            fs, seen, vex = seen_forms(rows, tl, cls, vrx)
            if seen:
                extra = forms_section(fs, seen) + [f"As a verb (class **{cls}**): {ven}.", ""]
                hits = hits[:1] + [r for r in vex if r not in hits[:1]][:1]
        files[VAULT / "words" / f"{tl}.md"] = net.tag(note(tl, m, hits[:2], extra), tl)
    from make_verbs import plan as verb_plan
    files[VAULT / "puno" / "Naghihintay.md"] = waiting_note(waiting, verb_plan()[3])
    return files, grown, skipped


def note(tl, m, hits, extra=()):
    en = "; ".join(m["en"])
    syl = "·".join(syllables(tl))
    cat, icon, label = {"descriptor": ("descriptor", "⬛", "Descriptor"),
                        "pronoun": ("pronoun", "🟩", "Pronoun"),
                        "linker": ("linker", "🟧", "Linker / connector"),
                        "particle": ("linker", "🟧", "Particle")}.get(m.get("pos"), ("noun", "🟫", "Noun"))
    L = ["---", 'type: "word"', f'cat: "{cat}"', f'tl: "{tl}"', f'en: "{en}"', "tags:", f"  - g/{cat}", "  - tree-leaf",
         "cssclasses:", f"  - g-{cat}", 'verified: "no"', MARK.rstrip(), "---", "",
         f"# {tl}", "", f"> [!{cat}] {icon} {label} · {en}", f"> *{tl}* · {en}.", "",
         "## Sound", "", f"syllables:: {syl}", ""] + list(extra) + ["## Sentence", ""]
    for r in hits:
        tid = r["tgl_id"]
        ref = f"Tatoeba, LASER test set row {tid.split('-')[1]}" if tid.startswith("laser-") else f"Tatoeba #{tid}"
        L.append(f"- *{r['tagalog']}* · {r['english']} ({ref})")
    L += ["", "## Sources", "",
          "- Used with this meaning in the Tatoeba sentence(s) above (tatoeba.org, CC BY 2.0 FR), "
          "from the vault's [[Sentence Bank]] data.",
          "- Sorted onto the tree by hand in `tools/tree/nouns_data.py`.", "",
          "## Relations", ""]
    codes = sorted({TWIGS[t][0] for t in m["twigs"]})
    L += [f"- sanga:: [[{bname(c)}]]" for c in codes]
    L += ["- person:: [[Rose]]", "", "## My palace", "", "placed-at::", "sounds-like::", "imago::", ""]
    return "\n".join(L)


def waiting_note(waiting, verbs=()):
    L = ["---", 'type: "index"', 'cat: "noun"', "tags:", "  - tree", "cssclasses:", "  - g-noun",
         'verified: "no"', MARK.rstrip(), "---", "", "# Naghihintay · words waiting for evidence", "",
         "> [!noun] 🌱 Seeds, not leaves yet",
         "> These words belong on the tree, but the vault's Tatoeba bank has no sentence that uses them "
         "with this meaning. They become notes once a second source is found.", ""]
    for t in sorted(waiting):
        code, tw = TWIGS[t]
        L.append(f"- **{t} {tw[2]}** ([[{bname(code)}]]): " + ", ".join(waiting[t]))
    if verbs:
        L += ["", "## Verbs waiting", "",
              "No built actor form (for example *nag-* or *-um-*) of these roots appears in the Tatoeba bank yet: "
              + ", ".join(verbs) + "."]
    L += ["", "## Relations", "", "- tree:: [[Tagalog Tree]]", "- report:: [[Gap report]]", "- person:: [[Rose]]", ""]
    return "\n".join(L)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--check", action="store_true")
    a = ap.parse_args()
    files, grown, skipped = plan()
    changed = 0
    for p, txt in files.items():
        old = p.read_text(encoding="utf-8") if p.exists() else None
        txt = keep_auto(old, txt)  # keep hidden_links.py lines
        if old != txt:
            changed += 1
            if not a.check:
                p.parent.mkdir(parents=True, exist_ok=True)
                p.write_text(txt, encoding="utf-8")
    print(f"{len(grown)} leaves with evidence, {len(skipped)} already in the vault; "
          f"{'would change' if a.check else 'wrote'} {changed} files")
    sys.exit(1 if a.check and changed else 0)
