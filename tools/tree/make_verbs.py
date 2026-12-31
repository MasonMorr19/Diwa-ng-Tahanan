#!/usr/bin/env python3
"""Grow verb leaves on the Tagalog Tree from verbs_data.py.

    python3 tools/tree/make_verbs.py          # write notes
    python3 tools/tree/make_verbs.py --check  # exit 1 if anything would change

Builds the actor-focus forms by rule (um / mag / ma) and keeps a verb only if one built form
appears in a Tatoeba pair in the vault's bank whose English matches the gloss. The note's forms
table marks which forms were seen in Tatoeba. Words with a hand-made note are left alone (but
hang on the twig). The rest wait in puno/Naghihintay.md (written by make_leaves.py).
"""
import argparse, re, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # tools/, for auto_lines
from auto_lines import keep_auto  # noqa: E402
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from verbs_data import VERBS
import net
from scheme import TWIGS
from make_leaves import bank, bname, existing, HEAVY, MARK, VAULT
sys.path.insert(0, str(HERE.parent.parent / "app"))
from tahanan_codes import syllables

VOW = "aeiou"


def cv(root):
    """First consonant + first vowel (or just the first vowel): the syllable Tagalog doubles."""
    if root[0] in VOW:
        return root[0]
    if root.startswith("ng"):
        return "ng" + root[2]
    if root[1] not in VOW:
        return None
    return root[:2]


def infix_um(word):
    if word[0] in VOW:
        return "um" + word
    c = 2 if word.startswith("ng") else 1
    return word[:c] + "um" + word[c:]


def forms(root, cls):
    if cv(root) is None:
        return None
    r = cv(root) + root
    if cls == "um":
        return infix_um(root), infix_um(r), r
    pre = {"mag": ("nag", "mag"), "ma": ("na", "ma")}[cls]
    j = "-" if cls == "mag" and root[0] in VOW else ""
    return pre[0] + j + root, pre[0] + j + r, pre[1] + j + r


def plan():
    rows = bank()
    have = existing()
    files, grown, skipped, waiting = {}, [], [], []
    from nouns_data import ALL as NOUNS
    from make_leaves import evidence
    nrx = {}
    for lst in NOUNS.values():
        for n in lst:
            nrx.setdefault(n[0], []).append(n[2])
    nouns = {n for n, rxs in nrx.items() if evidence(rows, n, "|".join(rxs))}
    for root, cls, en, rx, twig in VERBS:
        if twig not in TWIGS:
            raise SystemExit(f"unknown twig {twig}")
        if root in nouns:
            continue  # make_leaves.py writes one note for the root, with these forms in it
        hand = [p for p in have.get(root.lower(), []) if MARK not in p.read_text(encoding="utf-8")]
        if hand:
            skipped.append(root)
            continue
        fs = forms(root, cls)
        if fs is None:
            waiting.append(f"{root} ({en}; starts with a consonant cluster)")
            continue
        p = re.compile(r"\b(" + rx + r")", re.I)
        seen, ex = [], []
        for f in fs:
            hits = [r for r, t in rows if f in t and p.search(r["english"])
                    and not HEAVY.search(r["english"]) and len(r["tagalog"]) <= 140]
            hits.sort(key=lambda r: (len(r["tagalog"]), r["tgl_id"]))
            if hits:
                seen.append(f)
                if hits[0] not in ex:
                    ex.append(hits[0])
        if not seen:
            waiting.append(f"{root} ({en})")
            continue
        grown.append(root)
        files[VAULT / "words" / f"{root}.md"] = net.tag(note(root, cls, en, twig, fs, seen, ex[:2]), root)
    return files, grown, skipped, waiting


def ref(r):
    tid = r["tgl_id"]
    return f"Tatoeba, LASER test set row {tid.split('-')[1]}" if tid.startswith("laser-") else f"Tatoeba #{tid}"


def forms_section(fs, seen):
    mark = lambda f: f"**{f}**" if f in seen else f
    return ["## Forms", "",
            "| Focus | Completed | Incompleted | Contemplated |", "|---|---|---|---|",
            f"| actor | {mark(fs[0])} | {mark(fs[1])} | {mark(fs[2])} |", "",
            "Forms in **bold** appear in Tatoeba; the others are built by the rule in the pattern note. "
            "Object-focus forms are left for you to add: their endings change from root to root.", ""]


def seen_forms(rows, root, cls, rx):
    fs = forms(root, cls)
    if fs is None:
        return None, [], []
    p = re.compile(r"\b(" + rx + r")", re.I)
    seen, ex = [], []
    for f in fs:
        hits = [r for r, t in rows if f in t and p.search(r["english"])
                and not HEAVY.search(r["english"]) and len(r["tagalog"]) <= 140]
        hits.sort(key=lambda r: (len(r["tagalog"]), r["tgl_id"]))
        if hits:
            seen.append(f)
            if hits[0] not in ex:
                ex.append(hits[0])
    return fs, seen, ex


def all_twigs(root, twig):
    from nouns_data import ALL as NOUNS
    return [twig] + [t for t, lst in NOUNS.items() if any(n[0] == root for n in lst)]


def note(root, cls, en, twig, fs, seen, ex):
    pat = {"um": "um-pattern", "mag": "mag-pattern", "ma": "ma-pattern"}[cls]
    L = ["---", 'type: "word"', 'cat: "verb"', f'tl: "{root}"', f'en: "{en}"', "tags:", "  - g/verb", "  - tree-leaf",
         "cssclasses:", "  - g-verb", 'verified: "no"', MARK.rstrip(), "---", "",
         f"# {root}", "", f"> [!verb] 🟦 Verb root · {en}", f"> *{root}* ({en}). Class **{cls}**.", "",
         "## Sound", "", f"syllables:: {'·'.join(syllables(root))}", "",
         ] + forms_section(fs, seen) + ["## Sentence", ""]
    L += [f"- *{r['tagalog']}* · {r['english']} ({ref(r)})" for r in ex]
    L += ["", "## Sources", "",
          "- Forms seen in the Tatoeba sentence(s) above (tatoeba.org, CC BY 2.0 FR), from the vault's [[Sentence Bank]] data.",
          "- Class and twig set by hand in `tools/tree/verbs_data.py`.", "",
          "## Relations", "",
          ] + [f"- sanga:: [[{bname(c)}]]" for c in sorted({TWIGS[t][0] for t in all_twigs(root, twig)})] + [
          f"- pattern:: [[{pat}]]", "- focus:: [[actor-focus]]", "- aspect:: [[aspect]]",
          "- person:: [[Rose]]", "", "## My palace", "", "placed-at::", "sounds-like::", "imago::", ""]
    return "\n".join(L)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--check", action="store_true")
    a = ap.parse_args()
    files, grown, skipped, waiting = plan()
    changed = 0
    for p, txt in files.items():
        old = p.read_text(encoding="utf-8") if p.exists() else None
        txt = keep_auto(old, txt)  # keep hidden_links.py lines
        if old != txt:
            changed += 1
            if not a.check:
                p.write_text(txt, encoding="utf-8")
    print(f"{len(grown)} verbs with evidence, {len(skipped)} already in the vault, {len(waiting)} waiting: "
          f"{', '.join(waiting)}; {'would change' if a.check else 'wrote'} {changed} files")
    sys.exit(1 if a.check and changed else 0)
