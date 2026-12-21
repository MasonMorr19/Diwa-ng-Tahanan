"""Stress marks for every Bisaya, Waray, Kapampangan and Tagalog word, from dictionaries that mark them.

    python3 tools/rehiyon/make_stress.py                # fetch sources (once) and write the note
    python3 tools/rehiyon/make_stress.py --src /tmp/x   # use downloaded copies in /tmp/x/{kk,acd,abvd}

Writes "TAHANAN Vault/rehiyon/Stress marks.md" and "grammar/Tagalog stress marks.md" (made-by: "stress"): a table with each word, the
word with its marks, the stressed beat and which sources say so. The app shows the marked word on
the Rehiyon cards; the clip is still filed under the plain word.

Sources (each marks stress with an accent; one vote each):
  W  Wiktionary, via kaikki.org (canonical head form, e.g. dáhon; for Tagalog, where an unmarked
     head means malumay, the /phonemic/ pronunciation: /ˈbahaj/ = báhay)
  A  ACD, Austronesian Comparative Dictionary (Blust & Trussel), CLDF lexibank/acd
  B  ABVD, Austronesian Basic Vocabulary Database, CLDF lexibank/abvd
A mark is shown when 2+ sources agree ("2 sources"), or when only one source has the word
("1 source", marked in the table). When sources disagree and no two agree, no mark is shown.

How marks are written (the Filipino convention, also Wiktionary's):
  á  stress on that vowel                     (dáhon, kamót)
  à  on the last vowel: stress on the one before it, and the word ends in a glottal stop  (banà)
  â  on the last vowel: stressed, and ends in a glottal stop                             (dugô)
"""
from __future__ import annotations

import argparse
import csv
import json
import re
import sys
import unicodedata
import urllib.request
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
VAULT = ROOT / "TAHANAN Vault"
OUT = VAULT / "rehiyon" / "Stress marks.md"
UA = {"User-Agent": "DiwaStudyApp/1.0 (personal language-learning notes)"}
KK = {"Bisaya": "Cebuano", "Waray": "Waray-Waray", "Kapampangan": "Kapampangan", "Tagalog": "Tagalog"}
CLDF_LANG = {"Bisaya": ("Cebuano",), "Waray": ("Waray-Waray", "Samar-Leyte"), "Kapampangan": ("Kapampangan",),
             "Tagalog": ("Tagalog",)}
COUSINS = ("Bisaya", "Waray", "Kapampangan")
OUT_TL = VAULT / "grammar" / "Tagalog stress marks.md"
URLS = {
    "kk": "https://kaikki.org/dictionary/{0}/kaikki.org-dictionary-{1}.jsonl",
    "acd": "https://raw.githubusercontent.com/lexibank/acd/main/cldf/{0}",
    "abvd": "https://raw.githubusercontent.com/lexibank/abvd/main/cldf/{0}",
}
VOW = "aeiou"


def fetch(src: Path):
    """Download the sources once into src/ (skipped when the files are already there)."""
    for name in ("acd", "abvd"):
        for f in ("forms.csv", "languages.csv"):
            p = src / name / f
            if not p.exists():
                p.parent.mkdir(parents=True, exist_ok=True)
                with urllib.request.urlopen(urllib.request.Request(URLS[name].format(f), headers=UA), timeout=120) as r:
                    p.write_bytes(r.read())
    for k in KK.values():
        p = src / "kk" / f"{k}.jsonl"
        if not p.exists():
            p.parent.mkdir(parents=True, exist_ok=True)
            url = URLS["kk"].format(k, k.replace("-", "").replace(" ", ""))
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=300) as r:
                p.write_bytes(r.read())


def letters(s: str) -> str:
    """Plain letters only: 'kaqilí' -> 'kaili', 'a-nú' -> 'anu', 'dáhon' -> 'dahon'."""
    t = unicodedata.normalize("NFD", s.lower())
    t = "".join(c for c in t if unicodedata.category(c) != "Mn")
    return re.sub(r"[^a-zñ]", "", t.replace("q", ""))


def first_form(v: str) -> str:
    """The first written form in a dictionary cell: 'lakát (lumakát)' -> 'lakát', 'a ~ b' -> 'a'."""
    v = re.sub(r"\(.*?\)", "", v)
    return re.split(r"[~,;/]| or ", v)[0].strip()


def stress_of(form: str):
    """(stressed vowel counted from the end, 0 = last; glottal ending) from a marked form, or None
    when nothing is marked. 'dáhon' -> (1, False), 'kamót' -> (0, False), 'banà' -> (1, True),
    'dugô' -> (0, True), 'dugóʔ' -> (0, True)."""
    t = unicodedata.normalize("NFD", form.lower().replace("q", "ʔ"))
    vowels = []   # marks on each vowel, in order
    for c in t:
        if c in VOW:
            vowels.append("")
        elif unicodedata.category(c) == "Mn" and vowels:
            vowels[-1] += c
    glottal = t.rstrip().endswith("ʔ")
    for i, m in enumerate(vowels):
        back = len(vowels) - 1 - i
        if "\u0301" in m:            # acute
            return back, glottal
        if "\u0302" in m:            # circumflex: stressed, glottal end
            return back, True
        if "\u0300" in m:            # grave on the last vowel: stress before it, glottal end
            return (1 if back == 0 and len(vowels) > 1 else back), True
    return None


def mark(word: str, back: int, glottal: bool) -> str:
    """Put the mark on our own spelling of the word: ('dahon', 1, False) -> 'dáhon'."""
    plain = unicodedata.normalize("NFC", word)
    idx = [i for i, c in enumerate(plain) if c.lower() in VOW]
    if back >= len(idx):
        return word
    if glottal and back == 1 and len(idx) > 1:   # malumì: grave on the last vowel
        pos, acc = idx[-1], "\u0300"
    elif glottal and back == 0:                   # maragsâ: circumflex on the last vowel
        pos, acc = idx[-1], "\u0302"
    else:
        pos, acc = idx[len(idx) - 1 - back], "\u0301"
    return unicodedata.normalize("NFC", plain[:pos + 1] + acc + plain[pos + 1:])


def wiktionary(src: Path, lang: str, words: dict):
    """{plain word: [(back, glottal, gloss text)]} from canonical head forms."""
    out = {}
    p = src / "kk" / f"{KK[lang]}.jsonl"
    for ln in p.open(encoding="utf-8"):
        e = json.loads(ln)
        key = letters(e.get("word", ""))
        if key not in words:
            continue
        gl = " ".join(g for s in e.get("senses", []) for g in s.get("glosses", [])).lower()
        found = False
        for f in e.get("forms", []):
            if "canonical" in f.get("tags", []) and letters(f["form"]) == key:
                st = stress_of(f["form"])
                if st:
                    out.setdefault(key, []).append((*st, gl))
                    found = True
        if not found and lang == "Tagalog":
            # Tagalog Wiktionary leaves the head of a malumay word unmarked (báhay is written
            # bahay) and gives its stress in the pronunciation, so read it from there instead.
            for snd in e.get("sounds", []):
                st = stress_of_ipa(snd.get("ipa", ""))
                if st:
                    out.setdefault(key, []).append((*st, gl))
                    break
    return out


def stress_of_ipa(ipa: str):
    """(stressed vowel counted from the end, glottal ending) from a phonemic transcription:
    '/ˈbahaj/' -> (1, False), '/kapajaˈpaʔan/' -> (1, False), '/suŋˈkaʔ/' -> (0, True).
    Only /phonemic/ forms are read; a word of one vowel or with no stress mark gives None."""
    m = re.fullmatch(r"\s*/([^/]+)/\s*", ipa or "")
    if not m or "ˈ" not in m.group(1):
        return None
    t = m.group(1).split(",")[0].strip()
    head, _, tail = t.partition("ˈ")
    vowels_after = [c for c in tail if c in VOW]
    if not vowels_after or len([c for c in head if c in VOW]) + len(vowels_after) < 2:
        return None
    return len(vowels_after) - 1, t.rstrip().endswith("ʔ")


def cldf(src: Path, name: str, lang: str, words: dict):
    """{plain word: [(back, glottal, gloss)]} from ACD or ABVD forms of this language."""
    langs = {r["ID"] for r in csv.DictReader((src / name / "languages.csv").open(encoding="utf-8"))
             if r["Name"] in CLDF_LANG[lang]}
    params = {}
    pp = src / name / "parameters.csv"
    if pp.exists():
        params = {r["ID"]: (r.get("Name") or "").lower() for r in csv.DictReader(pp.open(encoding="utf-8"))}
    out = {}
    for r in csv.DictReader((src / name / "forms.csv").open(encoding="utf-8")):
        if r["Language_ID"] not in langs:
            continue
        v = first_form(r.get("Value") or r.get("Form") or "")
        key = letters(v)
        if key in words:
            st = stress_of(v)
            if st:
                out.setdefault(key, []).append((*st, params.get(r.get("Parameter_ID", ""), "")))
    return out


def pick(cands, en: str):
    """One reading per source: the one whose gloss mentions our English meaning, else the most common."""
    if not cands:
        return None
    words = [w for w in re.findall(r"[a-z]+", en.lower()) if len(w) > 2]
    fit = [c for c in cands if any(re.search(rf"\b{w}\b", c[2]) for w in words)]   # 'tired', not 'tiredness'
    pool = fit or cands
    best = Counter((b, g) for b, g, _ in pool).most_common()
    if not fit and len(best) > 1 and best[0][1] == best[1][1]:
        return "?"   # two readings, nothing to choose between them
    return best[0][0]


def rows_for(src: Path, regional):
    out = []
    for lang in KK:
        words = {}
        for r in regional:
            if r["lang"] == lang:
                words.setdefault(letters(first_form(r["word"].split(" (")[0])), []).append(r)
        w_ = wiktionary(src, lang, words)
        a_ = cldf(src, "acd", lang, words)
        b_ = cldf(src, "abvd", lang, words)
        for key, rs in sorted(words.items()):
            for r in rs:
                votes = {}
                for code, d in (("W", w_), ("A", a_), ("B", b_)):
                    v = pick(d.get(key, []), r.get("en", ""))
                    if v and v != "?":
                        votes[code] = v
                c = Counter(votes.values()).most_common()
                word = first_form(r["word"].split(" (")[0])
                if not c:
                    out.append((lang, r, word, "", "", "no source marks it"))
                    continue
                (back, glottal), n = c[0]
                if len(votes) > 1 and n < 2:
                    out.append((lang, r, word, "", "", "sources disagree: " + ", ".join(
                        f"{k} {mark(word, *v)}" for k, v in sorted(votes.items()))))
                    continue
                agree = "".join(sorted(k for k, v in votes.items() if v == (back, glottal)))
                note = "1 source" if len(agree) == 1 else ""
                if len(votes) > len(agree):
                    note = "; ".join(x for x in [note, "other: " + ", ".join(
                        f"{k} {mark(word, *v)}" for k, v in sorted(votes.items()) if v != (back, glottal))] if x)
                out.append((lang, r, word, mark(word, back, glottal), agree, note))
    return out


def note(rows) -> str:
    rows = [r for r in rows if r[0] in COUSINS]
    n2 = sum(1 for *_, m, a, _ in rows if m and len(a) >= 2)
    n1 = sum(1 for *_, m, a, _ in rows if m and len(a) == 1)
    n0 = len(rows) - n2 - n1
    head = f"""---
type: "map"
cat: "noun"
tags:
  - g/noun
  - rehiyon
cssclasses:
  - g-noun
verified: "no"
made-by: "stress"
---

# Stress marks

> [!noun] 🟫 Where the weight falls
> Every word of the [[Bisaya]], [[Waray]] and [[Kapampangan]] wings, with the beat that carries the stress. *dahon* is said **DA**-hon, so it is written *dáhon*; *kamot* is ka-**MOT**, *kamót*. In Tagalog the same marks are taught in school (*malumì*, *maragsâ*), so Rose would read them at a glance.

**How to read the marks.** *á* = say this beat louder and longer. *à* on the last vowel = stress the beat before it and close with a catch in the throat (glottal stop). *â* on the last vowel = stress the last beat and close with that catch.

**Where they come from.** Three dictionaries that mark stress, one vote each: **W** Wiktionary (kaikki.org), **A** the Austronesian Comparative Dictionary (Blust and Trussel), **B** the Austronesian Basic Vocabulary Database. Shown when two agree, or when only one has the word (marked *1 source*). When they disagree, no mark is shown and both readings are listed. Spelling and stress vary by town: a native speaker's ear wins.

{n2} words have marks from 2 or more sources, {n1} from 1 source, {n0} have none yet.
"""
    body = []
    for lang in COUSINS:
        body += [f"\n## {lang}\n", "| Word | With marks | Sources | Note |", "|---|---|---|---|"]
        for L, r, word, marked, agree, why in rows:
            if L == lang:
                body.append(f"| [[{r['name']}\\|{word}]] | {marked or '—'} | {agree or '—'} | {why} |")
    return head + "\n".join(body) + "\n"


def note_tl(rows) -> str:
    """The Tagalog list (grammar/Tagalog stress marks.md), in the same table shape."""
    rows = [r for r in rows if r[0] == "Tagalog"]
    n2 = sum(1 for *_, m, a, _ in rows if m and len(a) >= 2)
    n1 = sum(1 for *_, m, a, _ in rows if m and len(a) == 1)
    head = f"""---
type: "map"
cat: "grammar"
tags:
  - g/grammar
  - tunog
verified: "no"
made-by: "stress"
---

# Tagalog stress marks

> [!grammar] 🔊 Tuldik: where the weight falls
> Tagalog writes stress with three marks (*tuldik*), taught in school though left out in everyday writing: *pahilís* (´) on the stressed beat, *paiwà* (`) for *malumì*, *pakupyâ* (^) for *maragsâ*. *bu**ká**s* (tomorrow) and ***bu**kas* (open) are told apart only by the stress. [[Rose]] reads them at a glance.

**The four kinds.** *malumay*: stress on the beat before the last, no catch (*báhay*). *mabilís*: stress on the last beat (*kamáy*). *malumì*: beat before the last, ends in a catch in the throat (*batà*). *maragsâ*: last beat, ends in a catch (*dugô*). The last two are the glottal stop that plain spelling hides.

**Where they come from.** Three dictionaries that mark stress, one vote each: **W** Wiktionary (kaikki.org), **A** the Austronesian Comparative Dictionary (from Panganiban 1966 and English 1986), **B** the Austronesian Basic Vocabulary Database. Shown when two agree, or when only one has the word (*1 source*). When they disagree, no mark is shown and the readings are listed. See also [[Stress marks]] for the cousin languages.

{n2} words have marks from 2 or more sources, {n1} from 1 source, {len(rows) - n2 - n1} have none yet.

| Word | With marks | Sources | Note |
|---|---|---|---|
"""
    return head + "\n".join(f"| [[{r['name']}\\|{word}]] | {marked or '—'} | {agree or '—'} | {why} |"
                             for _, r, word, marked, agree, why in rows) + "\n"


def tagalog_from_vault():
    sys.path.insert(0, str(ROOT / "app"))
    import build_data
    return [{"lang": "Tagalog", "name": w["name"], "word": w["tl"], "en": w["en"]}
            for w in build_data.build(VAULT)["words"]]


def regional_from_vault():
    sys.path.insert(0, str(ROOT / "app"))
    import build_data
    return build_data.build(VAULT)["regional"]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--src", default=str(ROOT / ".cache" / "stress"), help="folder for the downloaded sources")
    a = ap.parse_args()
    src = Path(a.src)
    fetch(src)
    rows = rows_for(src, regional_from_vault() + tagalog_from_vault())
    OUT.write_text(note(rows), encoding="utf-8")
    OUT_TL.write_text(note_tl(rows), encoding="utf-8")
    for name, langs in (("cousins", COUSINS), ("Tagalog", ("Tagalog",))):
        c = Counter(("2+" if len(ag) >= 2 else "1") if m else "none" for L, _, _, m, ag, _ in rows if L in langs)
        print(f"{name}: {dict(c)}")


if __name__ == "__main__":
    main()
