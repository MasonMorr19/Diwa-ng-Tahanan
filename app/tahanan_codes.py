"""Major System codes and Baybayin for Tagalog words.

The rules mirror `pegs/Major System.md` and `baybayin/Baybayin.md` in the vault,
and web/rooms.js carries the same logic for live typing in the browser.

    >>> major_tl("kapayapaan"), major_en("Rose"), baybayin("Pasig")
    ('7992', '40', 'ᜉᜐᜒᜄ᜔')
"""
from __future__ import annotations

import re
import unicodedata

# Tagalog-sound Major System: 0 s, 1 t, 2 n, 3 m, 4 d/r, 5 l, 6 ng, 7 k/g, 8 h, 9 p/b; vowels, w, y free.
TL_DIGIT = {"s": "0", "z": "0", "t": "1", "n": "2", "m": "3", "d": "4", "r": "4", "l": "5",
            "ng": "6", "k": "7", "g": "7", "c": "7", "q": "7", "h": "8", "p": "9", "b": "9",
            "f": "9", "v": "9", "j": "4"}

BAY_CONS = {"k": "ᜃ", "g": "ᜄ", "ng": "ᜅ", "t": "ᜆ", "d": "ᜇ", "n": "ᜈ", "p": "ᜉ", "b": "ᜊ",
            "m": "ᜋ", "y": "ᜌ", "r": "ᜍ", "l": "ᜎ", "w": "ᜏ", "s": "ᜐ", "h": "ᜑ"}
BAY_VOWEL = {"a": "ᜀ", "e": "ᜁ", "i": "ᜁ", "o": "ᜂ", "u": "ᜂ"}
KUDLIT = {"a": "", "e": "ᜒ", "i": "ᜒ", "o": "ᜓ", "u": "ᜓ"}
VIRAMA = "᜔"
VOWELS = set("aeiou")
# English names said the Tagalog way (add more as the palace grows)
NAMES = {"rose": "ros", "belle": "bel"}


def _plain(word: str) -> str:
    w = unicodedata.normalize("NFD", word.lower())
    w = "".join(ch for ch in w if unicodedata.category(ch) != "Mn" or ch == "̃")
    w = w.replace("ñ", "ny")
    return re.sub(r"[^a-z]", "", w)


def _spanish(w: str) -> str:
    """Respell loan letters the way Tagalog says them."""
    w = NAMES.get(w, w)
    w = re.sub(r"([b-df-hj-np-tv-z])\1", r"\1", w)  # doubled consonants: one sound
    w = re.sub(r"c(?=[eiy])", "s", w)
    w = w.replace("ch", "ts").replace("qu", "k").replace("c", "k").replace("q", "k")
    w = w.replace("f", "p").replace("v", "b").replace("z", "s").replace("x", "ks").replace("j", "h")
    return w


def tl_sounds(word: str):
    """Split into Tagalog sound units: consonants (with 'ng' as one) and vowels."""
    w, out, i = _spanish(_plain(word)), [], 0
    while i < len(w):
        if w.startswith("ng", i):
            out.append("ng")
            i += 2
        else:
            out.append(w[i])
            i += 1
    return out


def major_tl(word: str) -> str:
    return "".join(TL_DIGIT.get(s, "") for s in tl_sounds(word))


def major_en(word: str) -> str:
    """Classic English Major System, read from spelling (good enough for pegs)."""
    w = _plain(word)
    w = re.sub(r"([a-z])\1", r"\1", w)
    w = re.sub(r"e$", "", w) if len(w) > 3 else w
    out, i = [], 0
    while i < len(w):
        two = w[i:i + 2]
        ch, nxt = w[i], w[i + 1:i + 2]
        if two in ("sh", "ch"):
            out.append("6"); i += 2; continue
        if two == "th":
            out.append("1"); i += 2; continue
        if two == "ph":
            out.append("8"); i += 2; continue
        if two == "ck":
            out.append("7"); i += 2; continue
        if ch in "sz":
            out.append("0")
        elif ch in "td":
            out.append("1")
        elif ch == "n":
            out.append("2")
        elif ch == "m":
            out.append("3")
        elif ch == "r":
            out.append("4")
        elif ch == "l":
            out.append("5")
        elif ch == "j":
            out.append("6")
        elif ch == "g":
            out.append("6" if nxt and nxt in "eiy" else "7")  # soft g as in gem
        elif ch in "kq":
            out.append("7")
        elif ch == "c":
            out.append("0" if nxt and nxt in "eiy" else "7")
        elif ch in "fv":
            out.append("8")
        elif ch in "pb":
            out.append("9")
        elif ch == "x":
            out.append("70")
        i += 1
    return "".join(out)


def baybayin(word: str, old: bool = False) -> str:
    """Modern Baybayin with the cross-kudlit; old=True drops final consonants and writes r as d."""
    s = tl_sounds(word)
    out, i = [], 0
    while i < len(s):
        u = s[i]
        if u in VOWELS:
            out.append(BAY_VOWEL[u])
            i += 1
            continue
        cons = "d" if (old and u == "r") else u
        glyph = BAY_CONS.get(cons)
        if glyph is None:
            i += 1
            continue
        if i + 1 < len(s) and s[i + 1] in VOWELS:
            out.append(glyph + KUDLIT[s[i + 1]])
            i += 2
        else:
            if not old:
                out.append(glyph + VIRAMA)
            i += 1
    return "".join(out)


if __name__ == "__main__":
    for w in ["Rose", "Belle", "Pasig", "ngayon", "hardin", "tahanan", "kapayapaan", "mahal", "bahay", "apoy", "salamat"]:
        print(f"{w:12} en={major_en(w):6} tl={major_tl(w):6} {baybayin(w)}  old:{baybayin(w, old=True)}")


# ---------------------------------------------------------------- syllables and audio keys
VOWELS = "aeiouáàâéèêíìîóòôúùû"


def _units(word: str):
    """Letters as sound units: 'ng' is one consonant, a hyphen is a glottal break."""
    w = unicodedata.normalize("NFC", word.lower())
    out, i = [], 0
    while i < len(w):
        if w.startswith("ng", i) and not w.startswith("ng̃", i):
            out.append("ng"); i += 2
        elif w[i].isalpha() or w[i] in "-'’":
            out.append("-" if w[i] in "-'’" else w[i]); i += 1
        else:
            i += 1
    return out


def syllables(word: str):
    """Tagalog syllables, keeping doubled vowels apart: 'aala' -> ['a', 'a', 'la'], 'bundok' -> ['bun', 'dok'].
    A hyphen (glottal stop, as in pag-ibig) always ends a syllable."""
    units = _units(NAMES.get(word.lower(), word))
    sylls = []
    # find vowel positions, treating '-' as a hard boundary
    chunks, buf = [], []
    for u in units:
        if u == "-":
            if buf:
                chunks.append(buf)
            buf = []
        else:
            buf.append(u)
    if buf:
        chunks.append(buf)
    for ch in chunks:
        vidx = [k for k, u in enumerate(ch) if u in VOWELS]
        if not vidx:
            sylls.append("".join(ch))
            continue
        start = 0
        for n, v in enumerate(vidx):
            if n + 1 < len(vidx):
                nxt = vidx[n + 1]
                cons = nxt - v - 1  # consonants between this vowel and the next
                end = v + 1 + (0 if cons <= 1 else (cons - 1))
            else:
                end = len(ch)
            sylls.append("".join(ch[start:end]))
            start = end
    return [s for s in sylls if s]


def audio_key(text: str) -> str:
    return re.sub(r"\s+", " ", unicodedata.normalize("NFC", str(text)).strip().lower())


def audio_file(key: str) -> str:
    import hashlib
    return hashlib.sha1(key.encode("utf-8")).hexdigest()[:16] + ".mp3"
