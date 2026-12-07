"""Tagalog Net lines for word notes (data in net_data.py).

    python3 tools/tree/net.py           # write the Net lines into every word note
    python3 tools/tree/net.py --check   # exit 1 if anything would change

The generators (make_leaves, make_verbs, make_fruit) put the same lines into the notes they
write, right after the sanga:: lines, so every script agrees and reruns change nothing.
This script owns only the six Net keys: it strips them from a note and writes them again.
"""
import argparse, re, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
VAULT = HERE.parent.parent / "TAHANAN Vault"
WORDS = VAULT / "words"
sys.path.insert(0, str(HERE))
from net_data import KASALUNGAT, KASINGKAHULUGAN, URI_NG, BAHAGI_NG, GAWA_SA, NASA, SENSE

KEYS = ("kasalungat", "kasingkahulugan", "uri-ng", "bahagi-ng", "gawa-sa", "nasa")
OWNED = re.compile(r"^- (" + "|".join(KEYS) + r"):: .*\n", re.M)


def _hand_opposites():
    out = set()
    for p in WORDS.glob("*.md"):
        for m in re.finditer(r"^- opposite:: \[\[([^\]|#]+)", p.read_text(encoding="utf-8"), re.M):
            out.add(frozenset((p.stem, m.group(1))))
    return out


def table():
    """word -> ordered list of (key, target)."""
    t = {}
    add = lambda w, k, x: t.setdefault(w, []).append((k, x)) if (k, x) not in t.get(w, []) else None
    hand = _hand_opposites()
    for a, b in KASALUNGAT:
        if frozenset((a, b)) in hand:
            continue
        add(a, "kasalungat", b); add(b, "kasalungat", a)
    for a, b in KASINGKAHULUGAN:
        add(a, "kasingkahulugan", b); add(b, "kasingkahulugan", a)
    for wide, narrow in URI_NG.items():
        for n in narrow.split():
            add(n, "uri-ng", wide)
    for whole, parts in BAHAGI_NG.items():
        for p in parts.split():
            add(p, "bahagi-ng", whole)
    for thing, srcs in GAWA_SA.items():
        for s in srcs.split():
            add(thing, "gawa-sa", s)
    for thing, place in NASA.items():
        add(thing, "nasa", place)
    names = {p.stem for p in WORDS.glob("*.md")}
    missing = sorted({w for w in t if w not in names} | {x for v in t.values() for _, x in v if x not in names})
    if missing:
        raise SystemExit("Net names words with no note: " + ", ".join(missing))
    order = {k: i for i, k in enumerate(KEYS)}
    return {w: sorted(v, key=lambda kx: (order[kx[0]], kx[1].lower())) for w, v in t.items()}


_T = None


def lines(word):
    global _T
    if _T is None:
        _T = table()
    out = []
    for k, x in _T.get(word, []):
        sense = SENSE.get((word, x)) or SENSE.get((x, word))
        out.append(f"- {k}:: [[{x}]]" + (f" ({sense})" if sense and k == "kasalungat" else ""))
    return out


def tag(text, word):
    text = OWNED.sub("", text)
    add = "".join(l + "\n" for l in lines(word))
    if not add:
        return text
    m = re.search(r"\n## Relations\n\n?((?:- sanga:: .*\n)*)", text)
    if not m:
        return text.rstrip("\n") + "\n\n## Relations\n\n" + add
    return text[:m.end()] + add + text[m.end():]


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--check", action="store_true")
    a = ap.parse_args()
    changed = n = 0
    for p in sorted(WORDS.glob("*.md")):
        old = p.read_text(encoding="utf-8")
        new = tag(old, p.stem)
        n += len(lines(p.stem))
        if new != old:
            changed += 1
            if not a.check:
                p.write_text(new, encoding="utf-8")
    print(f"{n} Net lines on {len(_T)} words; {'would change' if a.check else 'wrote'} {changed} files")
    sys.exit(1 if a.check and changed else 0)
