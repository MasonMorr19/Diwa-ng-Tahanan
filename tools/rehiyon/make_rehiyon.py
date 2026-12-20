#!/usr/bin/env python3
"""Write sourced regional words into the vault: the Waray wing, and more Bisaya and Kapampangan words.

    python3 tools/rehiyon/make_rehiyon.py          # write notes
    python3 tools/rehiyon/make_rehiyon.py --check  # exit 1 if anything would change

Waray (waray_data.py): one note per word (rehiyon/waray/<word> (War).md, type regional-word),
the hub rehiyon/Waray.md and the map connections/Waray cousins.md.
Bisaya (bisaya_data.py) and Kapampangan (kapampangan_data.py): one note per word in
rehiyon/bisaya/ and rehiyon/kapampangan/, plus a map connections/More <lang> words.md.
Their hubs are hand-written and link to those maps.
Every word has two or more sources (codes in each data file's SOURCES).
Only files carrying `made-by: "rehiyon"` are overwritten.
"""
import argparse, sys
from collections import Counter
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # tools/, for auto_lines
from auto_lines import keep_auto  # noqa: E402

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(ROOT / "app"))
import waray_data, bisaya_data, kapampangan_data, pook_data
from waray_data import SHORT, SOURCES, THEMES, WORDS
import tahanan_codes as codes

VAULT = ROOT / "TAHANAN Vault"
DIR = VAULT / "rehiyon" / "waray"
HUB = VAULT / "rehiyon" / "Waray.md"
MAP = VAULT / "connections" / "Waray cousins.md"
MARK = 'made-by: "rehiyon"\n'
LOCUS = "Tacloban"
POS = {"num": "num.", "noun": "n.", "verb": "v.", "adj": "adj.", "pron": "pron.", "adv": "adv.", "conj": "conj."}


def all_names():
    return {p.stem for p in VAULT.rglob("*.md") if "/." not in p.as_posix()}


def beats(w):
    return "-".join("·".join(codes.syllables(part)) for part in w.lower().split("-") if part)


def fname(w, suf="War"):
    return f"{w} ({suf})"


def tl_link(tl, names):
    return f"[[{tl}]]" if tl in names else f"*{tl}*"


def q(s):
    return s.replace('"', '\\"')


def word_note(row, names, L_=None):
    L_ = L_ or LANGS["Waray"]
    SHORT, SOURCES, THEMES = L_["data"].SHORT, L_["data"].SOURCES, L_["data"].THEMES
    w, en, tl, pos, theme, src, note = row
    lang = L_["lang"]
    L = [f'---\ntype: "regional-word"\ncat: "noun"\nlang: "{lang}"\n'
         f'word: "{q(w)}"\nsounds: "{beats(w)}"\npos: "{POS[pos]}"\nen: "{q(en)}"\ntl: "{q(tl)}"\n'
         f'theme: "{THEMES[theme]}"\nsource: "{len(src.split())} sources: {q(", ".join(SHORT[c] for c in src.split()))}"\n'
         f'tags:\n  - g/noun\n  - rehiyon/{L_["tag"]}\ncssclasses:\n  - g-noun\nverified: "no"\n' + MARK + "---\n",
         f"# {w}", "",
         f"> [!noun] 🟫 {lang} · {THEMES[theme]}",
         f"> **{w}** ({beats(w)}) · *{POS[pos]}* · {en}.", "",
         "## Tagalog bridge", "", f"{lang} **{w}** = Tagalog {tl_link(tl, names)}", ""]
    if note:
        L += ["## Note", "", note, ""]
    L += ["## Sources", ""] + [f"- [{SOURCES[c][0]}]({SOURCES[c][1]})" for c in src.split()] + [""]
    L += ["## Relations", "", f"- wing:: [[{L_['wing']}]]", f"- map:: [[{L_['map']}]]", f"- locus:: [[{L_['locus']}]]"]
    if tl in names:
        L.append(f"- tl-word:: [[{tl}]]")
    L += ["", "## My palace", "", "placed-at::", "sounds-like::", "imago::", ""]
    return "\n".join(L)


def cousins_map(names):
    L = ['---\ntype: "map"\ncat: "noun"\ntags:\n  - g/noun\n  - connections\n  - rehiyon/waray\n'
         'cssclasses:\n  - g-noun\nverified: "no"\n' + MARK + "---\n",
         "# Waray cousins", "",
         "> [!noun] 🟫 Connection map",
         f"> Waray (Winaray) is the language of Samar, Leyte and Biliran, and of [[{LOCUS}]]. Each row joins a note in the "
         "[[Waray]] wing to the Tagalog word it echoes. Say both aloud and listen for the sound that moved.", "",
         "## Four patterns to listen for", "",
         "1. **Tagalog *l*, Waray *r*.** *ilong* / *irong* (nose), *ulan* / *uran* (rain), *tulog* / *turog* (sleep), *sila* / *hira* (they).",
         "2. **Tagalog *s*, Waray *h*.** *siya* / *hiya* (he, she), *sino* / *hino* (who). Wikipedia cites Lobel (2009): this *s* to *h* change is shared by neighbouring languages, not only Waray's own.",
         "3. **The kept *l*.** Where Tagalog lost an old *l*, Waray often kept it: *araw* / *adlaw* (sun), *buwan* / *bulan* (moon), *daan* / *dalan* (road), *tainga* / *talinga* (ear). Bisaya does the same: see [[Bisaya cousins]].",
         "4. **Same sound, other meaning.** *aso* is smoke in Waray but a dog in Tagalog; *gamot* is a root in Waray but medicine in Tagalog; *hiya* is *he* or *she* in Waray but shame in Tagalog. See [[Mix-ups]].",
         "",
         "These are patterns to notice in the rows below, not rules that hold for every word.", ""]
    for key, title in THEMES.items():
        rows = [r for r in WORDS if r[4] == key]
        if not rows:
            continue
        L += [f"### {title}", "", "| Waray | Tagalog | English |", "|---|---|---|"]
        L += [f"| [[{fname(r[0])}|{r[0]}]] | {tl_link(r[2], names)} | {r[1]} |" for r in rows]
        L.append("")
    L += ["## Relations", "", "- wing:: [[Waray]]", f"- locus:: [[{LOCUS}]]", "- also:: [[Bisaya cousins]], [[Cousin words]]",
          "- person:: [[Rose]]", ""]
    return "\n".join(L)


def hub(names):
    n = Counter(r[4] for r in WORDS)
    L = ['---\ntype: "hub"\ncat: "noun"\ntags:\n  - g/noun\n  - rehiyon/waray\n  - hub\ncssclasses:\n  - g-noun\nverified: "no"\n' + MARK + "---\n",
         "# Waray", "",
         "> [!noun] 🟫 Rehiyon · Waray (Winaray)",
         "> The language of Eastern Visayas: Samar, Leyte and Biliran. Wikipedia gives about 3.6 million native speakers (2015 census) "
         "and calls it the third most spoken Bisayan language, after Cebuano and Hiligaynon. It is a cousin of Bisaya, not a dialect of it.", "",
         "## Where it lives in the palace", "",
         f"- [[{LOCUS}]] (stations 85–91, *Return*): Wikipedia says Tacloban speaks the standard dialect. Its place note is [[San Juanico Bridge]], "
         "which joins Samar to Leyte; Waray says *tulay* for bridge, just like Tagalog.",
         "- [[Bisaya]] and [[Cebu]]: the nearest cousin. Many words are shared (*balay*, *tawo*, *dako*, *kaon*).", "",
         "## First phrases", "",
         "From Wikibooks (Wikijunior: Languages/Waray). Each phrase rests on that one page; the words inside it are checked in two sources ⚠️.", "",
         "| Waray | Tagalog | English |", "|---|---|---|",
         "| *Maupay nga aga!* | *Magandang umaga!* | Good morning! |",
         "| *Maupay nga kulop!* | *Magandang hapon!* | Good afternoon! |",
         "| *Maupay nga gab-i!* | *Magandang gabi!* | Good evening! |",
         "| *Kumusta?* | *Kumusta?* | How are you? |",
         "| *Maupay man, salamat.* | *Mabuti naman, salamat.* | I'm fine, thank you. |",
         "| *Damo nga salamat.* | *Maraming salamat.* | Thank you very much. |",
         "| *Waray sapayan.* | *Walang anuman.* | You're welcome. |",
         "| *Ano imo ngaran?* | *Ano ang pangalan mo?* | What's your name? |",
         "| *Maaram ka mag-Iningles?* | *Marunong ka bang mag-Ingles?* | Do you speak English? |", "",
         "## Say it in beats", "",
         "- maupay nga aga → *ma·u·pay nga a·ga*", "- damo nga salamat → *da·mo nga sa·la·mat*",
         "- A hyphen inside a word (*tul-an*, *bag-o*, *gab-i*) is a short catch in the throat.", "",
         "## The words", "",
         f"{len(WORDS)} words, every one in two or more sources: " + ", ".join(f"{THEMES[k].lower()} ({n[k]})" for k in THEMES if n[k]) + ". "
         "All of them, grouped by theme and set beside Tagalog: [[Waray cousins]].", "",
         "## Waiting for a second source", "",
         "Words seen in only one source stay out of the notes until a second one confirms them: "
         "*kalayo* (fire), *bana* (husband), *bukid* (mountain), *bagyo* (storm), *uyab* (sweetheart), *malipayon* (happy), *oo* (yes).", "",
         "## What this wing may miss", "",
         "The words come from word lists, dictionaries and a wiki, not from a speaker. Wikipedia notes that Waray has many dialects "
         "(Lobel 2009 counts 25) and that some towns (Abuyog, Culaba) lean towards Cebuano, so a speaker from another town may say some words differently. "
         "Every note is marked unverified until a Waray speaker checks it.", "",
         "## Sources", ""] + [f"- [{t}]({u})" for t, u in SOURCES.values()] + [
         "", "## Peace word", "", "Waray *maupay* (good) is a good place to start; Tagalog [[kapayapaan]] (peace) is where every wing ends.", "",
         "## Relations", "", "- map:: [[Waray cousins]]", f"- locus:: [[{LOCUS}]]", "- also:: [[Bisaya]], [[Kapampangan]]",
         "- person:: [[Rose]]", ""]
    return "\n".join(L)


def more_map(L_, names):
    d = L_["data"]
    L = ['---\ntype: "map"\ncat: "noun"\ntags:\n  - g/noun\n  - connections\n'
         f'  - rehiyon/{L_["tag"]}\ncssclasses:\n  - g-noun\nverified: "no"\n' + MARK + "---\n",
         f"# {L_['map']}", "",
         "> [!noun] 🟫 Connection map",
         f"> {len(d.WORDS)} more {L_['lang']} words for the [[{L_['wing']}]] wing, each one found both in the Austronesian Basic Vocabulary Database "
         "and in Wiktionary. Say the word and its Tagalog bridge aloud, and listen for the sound that moved.", ""]
    for key, title in d.THEMES.items():
        rows = [r for r in d.WORDS if r[4] == key]
        if rows:
            L += [f"### {title.capitalize()}", "", f"| {L_['lang']} | Tagalog | English |", "|---|---|---|"]
            L += [f"| [[{fname(r[0], L_['suf'])}|{r[0]}]] | {tl_link(r[2], names)} | {r[1]} |" for r in rows] + [""]
    L += ["## Sources", ""] + [f"- [{t}]({u})" for t, u in d.SOURCES.values()] + [
          "", "## Relations", "", f"- wing:: [[{L_['wing']}]]", f"- locus:: [[{L_['locus']}]]", "- map:: [[Mix-ups]]",
          "- person:: [[Rose]]", ""]
    return "\n".join(L)


LANGS = {
    "Waray": {"lang": "Waray", "data": waray_data, "suf": "War", "tag": "waray", "wing": "Waray", "map": "Waray cousins", "locus": "Tacloban"},
    "Bisaya": {"lang": "Bisaya", "data": bisaya_data, "suf": "Bis", "tag": "bisaya", "wing": "Bisaya", "map": "More Bisaya words", "locus": "Cebu"},
    "Kapampangan": {"lang": "Kapampangan", "data": kapampangan_data, "suf": "Kap", "tag": "kapampangan", "wing": "Kapampangan", "map": "More Kapampangan words", "locus": "Pampanga"},
}


def check_rows(L_):
    seen = set()
    d = L_["data"]
    for r in d.WORDS:
        assert r[0] not in seen, f"duplicate {L_['lang']} word {r[0]}"
        seen.add(r[0])
        assert len(r[5].split()) >= 2, f"{r[0]}: needs two sources"
        assert all(c in d.SOURCES for c in r[5].split()), f"{r[0]}: unknown source code"
        assert r[4] in d.THEMES and r[3] in POS, f"{r[0]}: bad theme or pos"


def pook_note(P, names):
    lang, loc, n = P["lang"], P["locus"], P["station"]
    for r in P["rooms"]:
        assert r[0] in names, f"{P['name']}: room word has no note: {r[0]}"
    L = ['---\ntype: "pook"\ncat: "noun"\n' f'kind: "{P["kind"]}"\nlocus: "{loc}"\nparent_station: {n}\nunit: "{P["unit"]}"\npsgc: ""\n'
         f'lang: "{lang}"\nlat: {P["lat"]}\nlon: {P["lon"]}\n'
         'tags:\n  - g/noun\n  - pook\n' f'  - rehiyon/{lang.lower()}\n' 'cssclasses:\n  - g-noun\nverified: "no"\n' + MARK + "---\n",
         f"# {P['name']}", "",
         f"> [!noun] 🟫 Pook · {lang} · inside [[{loc}]] · hangs from station {n}", f"> {P['summary']}", "",
         f"nasa:: *{P['nasa'][0]}* · {P['nasa'][1]}",
         f"kind:: {P['kind']} (a place inside the locus, not an official barangay)",
         f"language:: [[{lang}]] (every room teaches a {lang} word, with its Tagalog bridge)", "",
         "## Facts", ""] + [f"- {f}" for f in P["facts"]] + ["", "## Sources", ""] + [f"- [{t}]({u})" for t, u in P["sources"]] + [
         "", "## Rooms", "", "> [!tip] A language pook",
         f"> This pook hangs from station {n} of [[{loc}]], its seventh stair. The rooms carry on round the stairs (VII, then I and II), "
         f"and each one holds a **{lang}** word: say the {lang} word, then the Tagalog one, then the sentence.", ""]
    for i, (word, tl, mean, stl, sen, imago, statue, action) in enumerate(P["rooms"]):
        roman, stair = pook_data.STAIRS[i]
        room, rdesc = pook_data.ROOMS[i]
        where = ["at the door", "in the main room", "at the window"][i]
        L += [f"### {n}.{i + 1} · {room} · {stair}", f"room:: {rdesc}", f"stair:: {roman} · {stair}",
              f"item:: [[{word}|{word.split(' (')[0]}]]", f"meaning:: {mean} · Tagalog {('[[' + tl + ']]') if tl in names else '*' + tl + '*'}",
              f"sounds:: {beats(word.split(' (')[0])}", f"imago:: {imago}", f"statue:: {statue}", f"action:: {action}",
              f"peg:: {n} · {P['peg']} · {where}", f"sentence:: *{stl}* · {sen.replace('*', '')}", "reviewed::", ""]
    L += ["## Relations", "", f"- locus:: [[{loc}]]", "- hub:: [[Mga Pook]]", f"- language:: [[{lang}]]",
          "- grammar:: [[place-nesting]], [[nasa]]", "- words:: [[pook]], [[pintuan]], [[sala]], [[bintana]]", "- person:: [[Rose]]", ""]
    return "\n".join(L)


def plan():
    names = all_names()
    for L_ in LANGS.values():
        names |= {fname(r[0], L_["suf"]) for r in L_["data"].WORDS} | {L_["map"]}
    names |= {"Waray"}
    for L_ in LANGS.values():
        check_rows(L_)
    out = {}
    for key in ("Bisaya", "Kapampangan"):
        L_ = LANGS[key]
        folder = VAULT / "rehiyon" / L_["tag"]
        for r in L_["data"].WORDS:
            out[folder / (fname(r[0], L_["suf"]) + ".md")] = word_note(r, names, L_)
        out[VAULT / "connections" / (L_["map"] + ".md")] = more_map(L_, names)
    for P in pook_data.POOK:
        out[VAULT / "pook" / (P["name"] + ".md")] = pook_note(P, names)
    return {**out, **plan_waray(names)}


def plan_waray(names):
    for must in (LOCUS, "Bisaya", "Bisaya cousins", "Cousin words", "Mix-ups", "Kapampangan", "Cebu", "San Juanico Bridge", "kapayapaan", "Rose"):
        assert must in names, f"missing note {must}"
    out = {DIR / (fname(r[0]) + ".md"): word_note(r, names) for r in WORDS}
    out[HUB] = hub(names)
    out[MAP] = cousins_map(names)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args()
    changed = []
    for path, text in plan().items():
        old = path.read_text(encoding="utf-8") if path.exists() else None
        text = keep_auto(old, text)  # keep hidden_links.py lines
        if old is not None and MARK not in old:
            sys.exit(f"refusing to overwrite a hand-written note: {path}")
        if old != text:
            changed.append(path)
            if not a.check:
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(text, encoding="utf-8")
    if a.check:
        if changed:
            sys.exit(f"{len(changed)} regional notes are out of date; run tools/rehiyon/make_rehiyon.py")
        print("Regional words up to date")
    else:
        print(f"wrote {len(changed)} files (" + ", ".join(f"{k} {len(v['data'].WORDS)}" for k, v in LANGS.items()) + " words)")


if __name__ == "__main__":
    main()
