"""Beat spellings for the cousin voices (Bisaya, Waray, Kapampangan).

The MMS voices swallow sounds in plain spellings, so each word is given to the voice in beats:
syllables joined by '-' (a short break), and an open first 'a' beat gets an h so it is not
clipped: abaga -> ah-ba-ga, baha -> bah-ha, amping -> ahm-ping, bag-o -> bah-go. This copies the
style of the 22 spellings written by hand in review_cousins.html (2026-12-20); it matches 20 of
them, and the hand rows always win.

    py app/tools/cousin_beats.py          fill TAHANAN Vault/_audio/say_as.tsv (keeps every row there)
    py app/tools/cousin_beats.py --check  print hand rows next to what the rule gives
    py app/tools/cousin_beats.py --restress all --add-to redo.txt   stress spellings for every word, queued to record

Running it twice gives the same file. A word of one beat (ug, tun) is left as written.
"""
import sys
import re, unicodedata
V = set("aeiou")

def strip(t):
    t = t.replace("ñ", "\0").replace("Ñ", "\0")
    t = "".join(c for c in unicodedata.normalize("NFD", t) if unicodedata.category(c) != "Mn")
    return t.replace("\0", "ny").lower()

def units(w):  # 'ng' is one consonant
    out, i = [], 0
    while i < len(w):
        if w[i:i+2] == "ng": out.append("ng"); i += 2
        else: out.append(w[i]); i += 1
    return out

def syllables(w):
    u = units(w)
    nuc = [i for i, x in enumerate(u) if x in V]
    if len(nuc) < 2:
        return ["".join(u)]
    cuts = []
    for a, b in zip(nuc, nuc[1:]):
        n = b - a - 1            # consonants between two vowels
        cuts.append(a + 1 if n <= 1 else a + 2)   # V-V, V-CV, VC-CV, VC-CCV
    parts, s = [], 0
    for c in cuts:
        parts.append("".join(u[s:c])); s = c
    parts.append("".join(u[s:]))
    return parts

def beat_word(w):
    w = re.sub(r"(?<=[^aeiou\-])-(?=[aeiou])", "", w)   # bag-o -> bago (the user's 'bah-go')
    pieces = []
    for chunk in w.split("-"):         # any other written hyphen stays a break
        if chunk: pieces += syllables(chunk)
    if len(pieces) < 2:
        return "-".join(pieces)
    out = list(pieces)
    for i, p in enumerate(pieces):
        nxt = pieces[i + 1] if i + 1 < len(pieces) else ""
        if p.endswith("a") and (i == 0 or nxt.startswith("h") or p == pieces[i - 1]):
            out[i] = p + "h"           # open 'a': first beat, before an h-beat, or said twice (ba-ba)
        elif i == 0 and re.fullmatch(r"[^aeiou]*a(m|n|ng)", p):
            out[i] = p[:-len(re.search(r"(m|n|ng)$", p).group())] + "h" + p[len(p.rstrip("mng")) :]
    return "-".join(out)


def beats(text):
    words = re.findall(r"[a-z\-]+|/", strip(text))
    return " ".join(w if w == "/" else beat_word(w) for w in words)


def stress_beats(text, back):
    """Beats with the length on the STRESSED beat (from the Stress marks note) instead of the first:
    ('dahon', 1) -> 'dah-hon', ('asawa', 1) -> 'a-sah-wa'. Only an open beat (not the last) gets the h, a closed
    one before m/n/ng gets it inside (kam-bal -> kahm-bal); one-word texts only."""
    w = strip(text)
    if not re.fullmatch(r"[a-z\-]+", w):
        return beats(text)
    w = re.sub(r"(?<=[^aeiou\-])-(?=[aeiou])", "", w)
    pieces = []
    for chunk in w.split("-"):
        if chunk: pieces += syllables(chunk)
    i = len(pieces) - 1 - back
    if len(pieces) < 2 or not 0 <= i < len(pieces):
        return beats(text)
    out = list(pieces)
    p = pieces[i]
    if p[-1] in V and i < len(pieces) - 1:      # a final open beat stays as it is: an h there is heard
        out[i] = p + "h"
    elif re.fullmatch(r"[^aeiou]*[aeiou](m|n|ng)", p):
        nas = re.search(r"(m|n|ng)$", p).group()
        out[i] = p[:-len(nas)] + "h" + nas
    return "-".join(out)


def stress_of_marked(marked):
    """How many beats from the end the stress is, from a marked word: 'dáhon' -> 1, 'kamót' -> 0."""
    t = unicodedata.normalize("NFD", marked.lower())
    vowels = []
    for c in t:
        if c in V:
            vowels.append("")
        elif unicodedata.category(c) == "Mn" and vowels:
            vowels[-1] += c
    for k, m in enumerate(vowels):
        back = len(vowels) - 1 - k
        if "\u0301" in m or "\u0302" in m:
            return back
        if "\u0300" in m:
            return 1 if back == 0 and len(vowels) > 1 else back
    return None


def restress(folder, data, redo_lines):
    """For each word marked Redo: if its say_as row is still the plain rule (not typed by hand)
    and the Stress marks note has its stress, respell it with the length on the stressed beat.
    Returns the rows changed as (lang, word, old, new)."""
    import make_audio
    codes = make_audio.codes
    marked = {(r["lang"], codes.audio_key(r["word"])): r.get("accented", "") for r in data.get("regional", [])}
    redo = None if redo_lines is None else {(L.strip(), codes.audio_key(w)) for L, w, *_ in (ln.split("\t") for ln in redo_lines if "\t" in ln)}
    p = folder / "say_as.tsv"
    lines = p.read_text(encoding="utf-8").splitlines()
    changed = []
    for k, line in enumerate(lines):
        q = line.split("\t")
        if line.startswith("#") or len(q) < 3:
            continue
        key = (q[0], codes.audio_key(q[1]))
        if (redo is not None and key not in redo) or q[2] != beats(q[1]):
            continue
        back = stress_of_marked(marked.get(key, ""))
        if back is None:
            continue
        new = stress_beats(q[1], back)
        if new != q[2]:
            changed.append((q[0], q[1], q[2], new))
            lines[k] = f"{q[0]}\t{q[1]}\t{new}"
    p.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return changed



def add_to_redo(path, rows):
    """Append (lang, word, ...) rows to a redo.txt as 'lang<TAB>word', skipping words already there.
    Returns how many were added."""
    have = path.read_text(encoding="utf-8").splitlines() if path.is_file() else []
    seen = {tuple(x.split("\t")[:2]) for x in have if "\t" in x}
    new = [f"{L}\t{w}" for L, w, *_ in rows if (L, w) not in seen]
    path.write_text("".join(x + "\n" for x in [x for x in have if x.strip()] + new), encoding="utf-8")
    return len(new)


def fill(folder, data):
    """Add a rule row for every cousin word that has no row yet. Returns (kept, added)."""
    import make_audio
    codes = make_audio.codes
    p = folder / "say_as.tsv"
    lines = p.read_text(encoding="utf-8").splitlines() if p.is_file() else ["# lang\tword\tsay it as"]
    have = {(x.split("\t")[0], codes.audio_key(x.split("\t")[1]))
            for x in lines if x and not x.startswith("#") and x.count("\t") >= 2}
    added = []
    for lang in ["Bisaya", "Waray", "Kapampangan"]:
        for _kind, text, key in make_audio.cousin_texts(data, lang):
            b = beats(text)
            if b != text and (lang, key) not in have:
                have.add((lang, key))
                added.append(f"{lang}\t{text}\t{b}")
    p.write_text("\n".join(lines + added) + "\n", encoding="utf-8")
    return len(have) - len(added), len(added)


if __name__ == "__main__":
    import argparse, json
    from pathlib import Path
    root = Path(__file__).resolve().parents[2]
    sys.path.insert(0, str(Path(__file__).parent))
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--add-to", default="", help="with --restress: add the respelled words to this redo.txt so they are recorded again")
    ap.add_argument("--restress", default="", help="a redo.txt: respell those words with the length on the stressed beat ('all' = every marked word)")
    a = ap.parse_args()
    folder = root / "TAHANAN Vault" / "_audio"
    if a.restress:
        data = json.loads((root / "app" / "data" / "app_data.json").read_text(encoding="utf-8"))
        rows = restress(folder, data, None if a.restress == "all" else Path(a.restress).read_text(encoding="utf-8").splitlines())
        for r in rows:
            print("\t".join(r))
        print(f"say_as.tsv: {len(rows)} marked words respelled by their stress")
        if a.add_to:
            print(f"{a.add_to}: {add_to_redo(Path(a.add_to), rows)} words added to record again")
    elif a.check:
        for line in (folder / "say_as.tsv").read_text(encoding="utf-8").splitlines():
            q = line.split("\t")
            if len(q) >= 3 and not line.startswith("#"):
                print("=" if beats(q[1]) == q[2] else "x", q[1], q[2], beats(q[1]), sep="\t")
    else:
        data = json.loads((root / "app" / "data" / "app_data.json").read_text(encoding="utf-8"))
        kept, added = fill(folder, data)
        print(f"say_as.tsv: {kept} rows kept, {added} added")
