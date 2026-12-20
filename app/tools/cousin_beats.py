"""Beat spellings for the cousin voices (Bisaya, Waray, Kapampangan).

The MMS voices swallow sounds in plain spellings, so each word is given to the voice in beats:
syllables joined by '-' (a short break), and an open first 'a' beat gets an h so it is not
clipped: abaga -> ah-ba-ga, baha -> bah-ha, amping -> ahm-ping, bag-o -> bah-go. This copies the
style of the 22 spellings written by hand in review_cousins.html (2026-12-20); it matches 20 of
them, and the hand rows always win.

    py app/tools/cousin_beats.py          fill TAHANAN Vault/_audio/say_as.tsv (keeps every row there)
    py app/tools/cousin_beats.py --check  print hand rows next to what the rule gives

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
    a = ap.parse_args()
    folder = root / "TAHANAN Vault" / "_audio"
    if a.check:
        for line in (folder / "say_as.tsv").read_text(encoding="utf-8").splitlines():
            q = line.split("\t")
            if len(q) >= 3 and not line.startswith("#"):
                print("=" if beats(q[1]) == q[2] else "x", q[1], q[2], beats(q[1]), sep="\t")
    else:
        data = json.loads((root / "app" / "data" / "app_data.json").read_text(encoding="utf-8"))
        kept, added = fill(folder, data)
        print(f"say_as.tsv: {kept} rows kept, {added} added")
