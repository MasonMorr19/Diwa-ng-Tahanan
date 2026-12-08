#!/usr/bin/env python3
"""OCM sorter: a meaning model reads every word and sentence and suggests where it sits on the
Tagalog Tree (the OCM-style branches in scheme.py). It only SUGGESTS: the hand-sorted tree stays
the master. Run it on the PC (the model is a ~1.8 GB download, free, Apache-2.0):

    py tools/tree/ocm_sort.py            (LaBSE: 109 languages including Tagalog)

Writes  TAHANAN Vault/_data/puno/ocm_suggestions.json  and the review note
        TAHANAN Vault/puno/Mungkahi ng makina.md  with four lists:
  1. Sentences by twig: where each sentence's meaning sits (the tree has no sentence sorting yet)
  2. Second look: words whose meaning sits far from the twig they were sorted into
  3. No good home: words and sentences that fit no twig well, candidates for NEW OCM twigs
     (the HRAF expansion: which parts of life the tree is still missing)
  4. Near twins: sentences that say almost the same thing (drill duplicates, or Net links to add)

Nothing here is a fact about Tagalog: it is a machine's guess about meaning, for a person to check.
"""
from __future__ import annotations

import argparse
import json
import math
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
VAULT = ROOT / "TAHANAN Vault"
OUT_JSON = VAULT / "_data" / "puno" / "ocm_suggestions.json"
OUT_NOTE = VAULT / "puno" / "Mungkahi ng makina.md"
MODEL = "sentence-transformers/LaBSE"
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(ROOT / "app"))
from scheme import BRANCHES  # noqa: E402


def twigs():
    out = []
    for code, (tl, en, ocm, tw) in BRANCHES.items():
        for (tc, ttl, ten, _target, kw) in tw:
            out.append({"code": tc, "branch": code, "tl": ttl, "en": ten, "ocm": ocm,
                        "text": f"{ten} ({ttl}). {en}. {kw}"})
    return out


def load_encoder(model):
    try:
        from sentence_transformers import SentenceTransformer
    except ImportError:
        print("installing sentence-transformers (first run only)...")
        subprocess.check_call([sys.executable, "-m", "pip", "install", "--quiet", "sentence-transformers"])
        from sentence_transformers import SentenceTransformer
    m = SentenceTransformer(model, device="cpu")
    return lambda texts: [list(map(float, v)) for v in m.encode(texts, batch_size=64, normalize_embeddings=True,
                                                                  show_progress_bar=True)]


def cos(a, b):
    return sum(x * y for x, y in zip(a, b))


def unit(v):
    n = math.sqrt(sum(x * x for x in v)) or 1.0
    return [x / n for x in v]


def sort(data, encode, low=0.25, twin=0.92, far=0.08):
    T = twigs()
    tv = [unit(v) for v in encode([t["text"] for t in T])]
    placed = {w: tw["code"] for b in data["tree"]["branches"] for tw in b["twigs"] for w in tw["words"]}
    words = [w for w in data["words"] if w.get("en")]
    sents = [s for s in data["sentences"] if s.get("en") and len(s["tl"].split()) > 1]
    wv = [unit(v) for v in encode([f"{w['tl']} — {w['en']}" for w in words])]
    sv = [unit(v) for v in encode([f"{s['tl']} — {s['en']}" for s in sents])]

    def best(v, k=3):
        sc = sorted(((cos(v, t), T[i]["code"]) for i, t in enumerate(tv)), reverse=True)[:k]
        return [{"twig": c, "score": round(x, 3)} for x, c in sc]

    res = {"model": data.get("_model", ""), "twigs": {t["code"]: f"{t['tl']} · {t['en']}" for t in T},
           "sentences": [], "second_look": [], "no_home": [], "twins": []}
    for s, v in zip(sents, sv):
        b = best(v)
        res["sentences"].append({"tl": s["tl"], "en": s["en"], "top": b})
        if b[0]["score"] < low:
            res["no_home"].append({"kind": "sentence", "tl": s["tl"], "en": s["en"], "best": b[0]})
    tindex = {t["code"]: i for i, t in enumerate(T)}
    for w, v in zip(words, wv):
        b = best(v)
        if b[0]["score"] < low:
            res["no_home"].append({"kind": "word", "tl": w["tl"], "en": w["en"], "best": b[0]})
        here = placed.get(w["name"]) or placed.get(w["tl"])
        if here and here in tindex and b[0]["twig"] != here:
            mine = cos(v, tv[tindex[here]])
            if b[0]["score"] - mine > far:
                res["second_look"].append({"tl": w["tl"], "en": w["en"], "now": here, "now_score": round(mine, 3),
                                           "suggest": b[0]["twig"], "score": b[0]["score"]})
    for i in range(len(sents)):                 # near twins (O(n^2) on ~2k sentences: a few seconds)
        for j in range(i + 1, len(sents)):
            c = cos(sv[i], sv[j])
            if c >= twin and sents[i]["tl"].lower() != sents[j]["tl"].lower():
                res["twins"].append({"a": sents[i]["tl"], "b": sents[j]["tl"], "score": round(c, 3)})
    res["second_look"].sort(key=lambda x: x["now_score"] - x["score"])
    res["no_home"].sort(key=lambda x: x["best"]["score"])
    res["twins"].sort(key=lambda x: -x["score"])
    return res


def note(res):
    tw = res["twigs"]
    by = {}
    for s in res["sentences"]:
        by.setdefault(s["top"][0]["twig"], []).append(s)
    L = ["---", 'type: "index"', "tags:", "  - puno", "  - ocm", 'made-by: "ocm_sort"', 'verified: "no"', "---", "",
         "# Mungkahi ng makina", "",
         f"> [!warning] Machine suggestions ({res['model']}), not facts. Check each one; move a word only by hand "
         "(tools/tree/leaves.py), then this list is made again. Back to [[Tagalog Tree]] · [[Rose]].", "",
         "## 1. Sentences by twig", ""]
    for code in sorted(by):
        L.append(f"### {code} {tw.get(code, '')} ({len(by[code])})")
        L += [f"- {s['tl']} · *{s['en']}* ({s['top'][0]['score']})" for s in by[code][:12]]
        if len(by[code]) > 12:
            L.append(f"- … and {len(by[code]) - 12} more in _data/puno/ocm_suggestions.json")
        L.append("")
    L += ["## 2. Second look: words that may sit on the wrong twig", "", "| Word | English | Now | Suggested |", "|---|---|---|---|"]
    L += [f"| [[{x['tl']}]] | {x['en']} | {x['now']} ({x['now_score']}) | {x['suggest']} {tw.get(x['suggest'], '')} ({x['score']}) |"
          for x in res["second_look"][:80]]
    L += ["", "## 3. No good home: candidates for new OCM twigs", "",
          "These fit no twig well. Groups of them point to parts of life the tree is missing (the HRAF expansion).", ""]
    L += [f"- {x['kind']}: {x['tl']} · *{x['en']}* (best {x['best']['twig']}, {x['best']['score']})" for x in res["no_home"][:80]]
    L += ["", "## 4. Near twins: sentences that say almost the same thing", ""]
    L += [f"- {x['a']} ⇄ {x['b']} ({x['score']})" for x in res["twins"][:60]]
    return "\n".join(L) + "\n"


def main(argv=None, encode=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--model", default=MODEL)
    ap.add_argument("--data", default=str(ROOT / "app" / "data" / "app_data.json"), help="built app data")
    a = ap.parse_args(argv)
    p = Path(a.data)
    if not p.exists():
        sys.exit(f"{p} not found: run  py app/build_data.py  first")
    data = json.loads(p.read_text(encoding="utf-8"))
    data["_model"] = a.model
    res = sort(data, encode or load_encoder(a.model))
    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(res, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    OUT_NOTE.write_text(note(res), encoding="utf-8")
    print(f"{len(res['sentences'])} sentences sorted, {len(res['second_look'])} words for a second look, "
          f"{len(res['no_home'])} with no good home, {len(res['twins'])} near twins")
    print(f"wrote {OUT_JSON.relative_to(ROOT)} and {OUT_NOTE.relative_to(ROOT)}")
    return res


if __name__ == "__main__":
    main()
