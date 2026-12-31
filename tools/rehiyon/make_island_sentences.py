#!/usr/bin/env python3
"""Real sentences in Bisaya, Kapampangan and Waray, next to their Tagalog bridge.

The Rehiyon wing had words but no sentences, so the cousin languages never met
the Tagalog sentences, riddles and idioms. This takes the example sentences that
Wiktionary gives for the cousin words already in the vault, and writes one map
note per language: the sentence, its English, the cousin word note and the
Tagalog bridge word. Each cousin word note already lists (tl-uses::, from
tools/hidden_links.py) the Tagalog riddles, idioms and sentences that use that
bridge word, so the walk goes: cousin sentence -> cousin word -> Tagalog word ->
Tagalog riddle.

    python3 tools/rehiyon/make_island_sentences.py --fetch   # download from kaikki.org, refresh the JSON
    python3 tools/rehiyon/make_island_sentences.py           # write the three notes from the JSON
    python3 tools/rehiyon/make_island_sentences.py --check   # exit 1 if a note would change

The JSON (tools/rehiyon/wiktionary_examples.json) is committed, so the notes
rebuild offline and identically. Wiktionary text is CC BY-SA 4.0.
"""
import argparse
import json
import re
import sys
import tempfile
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
VAULT = ROOT / "TAHANAN Vault"
DATA = HERE / "wiktionary_examples.json"
MARK = 'made-by: "island-sentences"'
LANGS = [  # (vault language, code in note names, folder, kaikki name, kaikki file)
    ("Bisaya", "Bis", "bisaya", "Cebuano", "Cebuano"),
    ("Kapampangan", "Kap", "kapampangan", "Kapampangan", "Kapampangan"),
    ("Waray", "War", "waray", "Waray-Waray", "WarayWaray"),
]
READ_ON = "20 December 2026"


def cousin_words(folder, code):
    out = {}
    for p in sorted((VAULT / "rehiyon" / folder).glob(f"* ({code}).md")):
        out[p.stem[: -len(f" ({code})")].lower()] = p.stem
    return out


def usable(text, en):
    if not en or en.startswith("(please add") or "\n" in text:
        return False
    n = len(text.split())
    return 3 <= n <= 20 and not re.match(r"^\d{4}\b", text)


def fetch():
    data = {}
    with tempfile.TemporaryDirectory() as tmp:
        for lang, code, folder, kname, kfile in LANGS:
            url = f"https://kaikki.org/dictionary/{kname}/kaikki.org-dictionary-{kfile}.jsonl"
            path = Path(tmp) / f"{kfile}.jsonl"
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (generic research client)"})
            with urllib.request.urlopen(req, timeout=300) as r, open(path, "wb") as f:
                f.write(r.read())
            words = cousin_words(folder, code)
            rows = set()
            for line in path.open(encoding="utf-8"):
                try:
                    e = json.loads(line)
                except ValueError:
                    continue
                w = (e.get("word") or "").lower()
                if w not in words:
                    continue
                for s in e.get("senses", []):
                    for x in s.get("examples", []):
                        text = (x.get("text") or "").strip()
                        en = (x.get("english") or x.get("translation") or "").strip()
                        if usable(text, en):
                            rows.add((w, text, en))
            data[lang] = {"source": f"https://kaikki.org/dictionary/{kname}/", "read": READ_ON,
                          "rows": [list(r) for r in sorted(rows)]}
            print(f"{lang}: {len(rows)} sentences for {len({r[0] for r in rows})} words")
    DATA.write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


def bridge(stem, folder):
    text = (VAULT / "rehiyon" / folder / f"{stem}.md").read_text(encoding="utf-8")
    m = re.search(r"^\s*[-*]\s+tl-(?:word|note)::\s*\[\[([^\]|#]+)", text, re.M)
    return m.group(1).strip() if m else None


def esc(t):
    return t.replace("|", "\\|")


def plan():
    data = json.loads(DATA.read_text(encoding="utf-8"))
    files = {}
    for lang, code, folder, kname, _ in LANGS:
        d = data.get(lang, {"rows": [], "source": "", "read": READ_ON})
        words = cousin_words(folder, code)
        rows = [r for r in d["rows"] if r[0] in words]
        title = f"{lang} sentences"
        L = ["---\n", 'type: "map"\n', 'cat: "rule"\n', "tags:\n", "  - g/rule\n",
             f"  - rehiyon/{folder}\n", "cssclasses:\n", "  - g-rule\n", 'verified: "no"\n', MARK + "\n",
             "---\n\n", f"# {title} · mga pangungusap\n\n",
             f"> [!rule] ⬜ {lang} in whole sentences, each one a bridge to Tagalog\n"]
        if rows:
            w, t, en = rows[0]
            tw = bridge(words[w], folder)
            L.append(f"> One example first: *{t}* · {en} The word *{w}* is the bridge: "
                     f"its Tagalog twin is *{tw or '?'}*. Open the word note to find the Tagalog riddles, "
                     "idioms and sentences that use it (tl-uses).\n\n")
        else:
            L.append("> No sentences yet.\n\n")
        L.append(f"These are the example sentences Wiktionary gives for the {lang} words already in the vault "
                 f"({len(rows)} sentences, {len({r[0] for r in rows})} words). They are real {lang}, written "
                 "by Wiktionary editors, not by me. Nothing here is checked by a teacher yet ⚠️.\n\n")
        if lang == "Waray":
            L.append("Waray is thin on Wiktionary, so there is only a little here. More Waray sentences need "
                     "another source (a speaker, a Waray book or radio). That gap is noted, not filled with guesses.\n\n")
        L.append(f"| {lang} | English | Word | Tagalog bridge |\n|---|---|---|---|\n")
        for w, t, en in rows:
            tw = bridge(words[w], folder)
            L.append(f"| *{esc(t)}* | {esc(en)} | [[{words[w]}]] | {f'[[{tw}]]' if tw else '—'} |\n")
        L += ["\n## How to use it\n\n",
              "1. Read the sentence aloud. Find the bridge word.\n",
              "2. Say the Tagalog bridge word, then one Tagalog sentence with it.\n",
              "3. Open the word note and follow its tl-uses line to a Tagalog riddle or idiom.\n\n",
              "## Source\n\n",
              f"- [Wiktionary, {kname} entries, read through kaikki.org on {d['read']}]({d['source']}), CC BY-SA 4.0. "
              "Made by `tools/rehiyon/make_island_sentences.py`; do not edit by hand.\n\n",
              "## Relations\n\n",
              f"- wing:: [[{lang}]]\n",
              "- map:: [[Tulay - hidden links]]\n",
              "- peace-thread:: [[kapayapaan]]\n",
              "- person:: [[Rose]]\n"]
        files[VAULT / "rehiyon" / folder / f"{title}.md"] = "".join(L)
    return files


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--fetch", action="store_true")
    a = ap.parse_args(argv)
    if a.fetch:
        fetch()
    changed = []
    for p, txt in plan().items():
        old = p.read_text(encoding="utf-8") if p.exists() else None
        if old is not None and MARK not in old:
            sys.exit(f"refusing to overwrite a hand-written note: {p}")
        if old != txt:
            changed.append(p)
            if not a.check:
                p.write_text(txt, encoding="utf-8")
    print(f"{'would change' if a.check else 'wrote'} {len(changed)} files")
    return 1 if a.check and changed else 0


if __name__ == "__main__":
    sys.exit(main())
