#!/usr/bin/env python3
"""Butas: the gap drill. Makes TAHANAN Vault/_data/butas/butas.json (zero dependencies).

Each item hides one word of a real Tatoeba sentence and offers the words a learner
would really confuse with it. The English is always shown, so the sentence has one
meaning and one right answer.

Sets (each tied to the vault's grammar notes):
  markers   ang · ng · sa          before a common noun        [[ang]] [[ng]] [[sa]]
  personal  si · ni · kay          before a person's name      [[si-ni-kay]]
  nang      ng · nang              object/owner vs when/how     [[nang]] [[ng]]
  aspect    kumain · kumakain · kakain, with a time word that settles it   [[aspect]]

No model is used yet: the choices are the whole confusion set, so nothing depends on a
guess. The RoBERTa ranking in the lab runbook can later reorder or drop items on the PC.
Fixed order, no randomness: the same vault gives the same file (the app shuffles).

  python3 tools/butas/make_butas.py           write
  python3 tools/butas/make_butas.py --check   fail if the file is out of date
"""
import argparse
import csv
import hashlib
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
VAULT = ROOT / "TAHANAN Vault"
TSV = VAULT / "_data" / "tatoeba" / "tags.tsv"
OUT = VAULT / "_data" / "butas" / "butas.json"
sys.path.insert(0, str(ROOT / "app"))

MAX_WORDS = 12          # short sentences read best in big type
PER_SENTENCE = 2        # at most two gaps from one sentence
CAP = {"aspect": 400, "nang": 250, "personal": 250, "markers": 600}
ORDER = ["aspect", "nang", "personal", "markers"]  # rarer sets first
SETS = {
    "markers": {"choices": ["ang", "ng", "sa"], "grammar": ["ang", "ng", "sa"],
                "rule": "Before a common noun: ang marks the noun the sentence is about, ng marks the doer or thing in a non-focus role (or the owner), sa marks a place, a direction or a person you give to."},
    "personal": {"choices": ["si", "ni", "kay"], "grammar": ["si-ni-kay"],
                 "rule": "Before a person's name, the markers change: si (in focus, like ang), ni (doer or owner, like ng), kay (to or for someone, like sa)."},
    "nang": {"choices": ["ng", "nang"], "grammar": ["nang", "ng"],
             "rule": "ng marks a noun (an object or an owner). nang joins a clause or tells how, when or how much: 'when', 'so that', 'in a ... way', or between a repeated verb."},
    "aspect": {"choices": [], "grammar": ["aspect", "completed", "incompleted", "contemplated"],
               "rule": "The time word decides the form: kahapon or kanina take the completed form (kumain), araw-araw or palagi the incompleted (kumakain), bukas or mamaya the contemplated (kakain)."},
}
TIME = {0: {"kahapon", "kanina"}, 1: {"araw-araw", "palagi", "lagi"}, 2: {"bukas", "mamaya"}}
TOKEN = re.compile(r"^([«“\"'(¿¡]*)(.*?)([.,!?;:»”\"')…]*)$")


def verb_forms():
    """{'kumain': ('kain', 'actor', 0, ['kumain','kumakain','kakain']), ...} from the vault's word notes."""
    import build_data
    notes = build_data.read_vault(VAULT)
    out = {}
    for w in build_data.build_words(notes):
        for focus, forms in sorted((w.get("forms") or {}).items()):
            if len(forms) == 3 and all(forms) and len(set(f.lower() for f in forms)) == 3:
                for i, f in enumerate(forms):
                    out.setdefault(f.lower(), (w["name"], focus, i, [x.lower() for x in forms]))
    return out


def match_case(word, like):
    return word[:1].upper() + word[1:] if like[:1].isupper() else word


def gaps_in(tl, forms):
    toks = tl.split()
    bare = [TOKEN.match(t).group(2) for t in toks]
    low = [b.lower() for b in bare]
    lowset = set(low)
    out = []
    for i, w in enumerate(low):
        nxt = bare[i + 1] if i + 1 < len(bare) else ""
        # after gusto/ayaw/kailangan both "ang" and "ng" are heard (gusto ko ang/ng ...), so no gap there
        soft = bool(set(low[max(0, i - 2):i]) & {"gusto", "ayaw", "kailangan", "nais", "ibig", "gustong-gusto"})
        if w in ("ang", "ng", "sa") and nxt and nxt[:1].islower() and not soft and not (w == "sa" and i and low[i - 1] in ("kaysa", "nasa")):
            out.append(("markers", i, SETS["markers"]["choices"]))
        elif w in ("si", "ni", "kay") and nxt[:1].isupper():
            out.append(("personal", i, SETS["personal"]["choices"]))
        if w == "nang":
            out.append(("nang", i, SETS["nang"]["choices"]))
        if w in forms:
            root, focus, idx, three = forms[w]
            said = [k for k, words in TIME.items() if words & lowset]
            if said == [idx]:  # exactly one kind of time word, and it agrees with the form
                out.append(("aspect", i, three))
    return toks, bare, out


def build():
    forms = verb_forms()
    rows = list(csv.DictReader(TSV.open(encoding="utf-8"), delimiter="\t"))
    rows.sort(key=lambda r: hashlib.sha1(r["tgl_id"].encode()).hexdigest())  # fixed, well-mixed order
    items, count = [], {k: 0 for k in SETS}
    for r in rows:
        tl, en = r["tagalog"].strip(), r["english"].strip()
        if not tl or not en or len(tl.split()) > MAX_WORDS:
            continue
        toks, bare, found = gaps_in(tl, forms)
        found.sort(key=lambda g: (ORDER.index(g[0]), g[1]))
        taken = 0
        for kind, i, choices in found:
            if taken >= PER_SENTENCE or count[kind] >= CAP[kind]:
                continue
            pre, word, post = TOKEN.match(toks[i]).groups()
            answer = word
            opts = sorted({match_case(c, word) for c in choices} | {answer}, key=str.lower)
            items.append({
                "id": f"t{r['tgl_id']}-{i}", "set": kind,
                # the sentence reads a + answer + b, spaces and punctuation included
                "a": " ".join(toks[:i]) + (" " if i else "") + pre,
                "b": post + (" " + " ".join(toks[i + 1:]) if i + 1 < len(toks) else ""),
                "answer": answer, "choices": opts, "en": en, "src": r["tgl_id"],
            })
            count[kind] += 1
            taken += 1
    items.sort(key=lambda x: (ORDER.index(x["set"]), x["id"]))
    return {
        "about": "Butas, the gap drill: real Tatoeba sentences (CC BY 2.0 FR) with one word hidden. Made by tools/butas/make_butas.py; never edit by hand. Tags were made by a pattern script and not checked by a person, so a learner can flag an item where two answers seem to fit.",
        "source": "Tatoeba via _data/tatoeba/tags.tsv; sentence page https://tatoeba.org/en/sentences/show/<src>",
        "sets": {k: {"rule": v["rule"], "grammar": v["grammar"], "count": count[k]} for k, v in SETS.items()},
        "items": items,
    }


def main(argv=None):
    ap = argparse.ArgumentParser(description="Make the Butas gap drill")
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args(argv)
    data = build()
    text = json.dumps(data, ensure_ascii=False, indent=1) + "\n"
    print("Butas: " + ", ".join(f"{k} {v['count']}" for k, v in data["sets"].items()) + f" · {len(data['items'])} gaps")
    bad = [x["id"] for x in data["items"] if x["answer"] not in x["choices"] or not x["answer"].strip() or len(set(x["choices"])) != len(x["choices"]) or not all(x["choices"])]
    if bad:
        print("  bad items: " + ", ".join(bad[:10]))
        return 1
    if a.check:
        if not OUT.exists() or OUT.read_text(encoding="utf-8") != text:
            print("  _data/butas/butas.json is out of date (run python3 tools/butas/make_butas.py)")
            return 1
        print("  butas.json is up to date")
        return 0
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(text, encoding="utf-8")
    print(f"  wrote {OUT.relative_to(ROOT).as_posix()} ({len(text.encode()) // 1024} KB)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
