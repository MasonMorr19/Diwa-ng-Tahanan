#!/usr/bin/env python3
"""Tingin ng Dayuhan (the outsider's gaze): Philippine rows of the learningarena/Anthropology set.

The set (Apache-2.0, https://huggingface.co/datasets/learningarena/Anthropology) is drawn from old
ethnography books, colonial-era ones among them. It is NOT a fact bank. We keep only rows about the
Philippines, drop every row on the harm list (race science, skulls, "savage"/"primitive" wording and the
like; we count them, never keep their text), and show each kept row in the app as a quote from an
outsider, never as a fact. PRIVATE COPY ONLY: tools/build_phone.py --public drops it, with an assert.

  python3 tools/tingin/make_tingin.py --src anthropology.parquet   (or .jsonl / .json)
Writes TAHANAN Vault/_data/tingin/tingin.json. Fixed order (by dataset idx): same input, same file.
"""
import argparse
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
OUT = ROOT / "TAHANAN Vault" / "_data" / "tingin" / "tingin.json"
DATASET = "learningarena/Anthropology"

# A row is Philippine when it names the islands, a people or a place there (whole words, any case).
PH = re.compile(r"\b(philippin\w*|filipin\w*|tagal\w*|tagalog|luzon|visaya\w*|bisaya\w*|mindanao|igorot\w*|ifugao|bontoc|"
                r"kalinga|moros?|maranao|tausug|manila|pampang\w*|kapampangan|ilocan\w*|ilokan\w*|cebu\w*|aeta|agta|"
                r"barangays?|datus?|bikol\w*|bicol\w*|waray|sulu|palawan|mangyan\w*|tinguian\w*)\b", re.I)
# The harm list: rows that measure bodies or rank people (race science and its words). Counted, never kept.
HARM = re.compile(r"(skull|crani|cephal|\brac(?:e|es|ial|ially)\b|savage|primitive|inferior|barbar|uncivili[sz]|"
                  r"heathen|cannibal|negrito|negro|head-?hunt|half-?caste|stature|anthropometr|physical|\bheight\b|\bhair\b|\bskin\b|pigment|\bblood\b|genetic|shorter than|taller than)", re.I)
# A rough OCM branch from the row's own words (Murdock et al., Outline of Cultural Materials).
OCM = [("590", "Family", r"famil|marriage|marr(y|ied)|kin\b|kinship|bride|husband|wife|children|household"),
       ("240", "Agriculture", r"rice|farm|crop|harvest|terrace|field|plant|agricultur"),
       ("770", "Religious beliefs", r"religio|spirit|\bgods?\b|deit|anito|\bsouls?\b|belief|ritual|sacrific|priest|shaman"),
       ("620", "Intra-community relations", r"debt|gratitude|reciproc|neighbo|community|feast"),
       ("660", "Political behaviour", r"chief|\bdatus?\b|ruler|\blaws?\b|\bwars?\b|\braids?\b|politic|govern|colonial"),
       ("360", "Settlements", r"village|barangay|\bhouses?\b|settlement|\btowns?\b"),
       ("530", "Arts", r"\bsongs?\b|danc|music|\barts?\b|weav|tattoo|ornament"),
       ("190", "Language", r"language|\bwords?\b|speak|dialect")]


def load(src):
    p = Path(src)
    if p.suffix == ".parquet":
        import pyarrow.parquet as pq   # only needed for the parquet download
        return pq.read_table(p).to_pylist()
    text = p.read_text(encoding="utf-8")
    return json.loads(text) if p.suffix == ".json" else [json.loads(l) for l in text.splitlines() if l.strip()]


ASK = re.compile(r"\s*Please (?:fill in|provide|first provide|select|choose)\b.*?(?=\s*Options:|$)", re.S)


def plain(q):
    """The question without the dataset's exam instructions ("Please select all correct answers...")."""
    return re.sub(r"[ \t]+", " ", ASK.sub("", q)).strip()


def ocm_of(text):
    return [{"code": c, "name": n} for c, n, rx in OCM if re.search(rx, text, re.I)][:2] or [{"code": "100", "name": "Orientation"}]


def pick(rows):
    """(kept rows, counts). A row is kept when it is clean, Philippine and not on the harm list."""
    kept, n = [], {"rows": len(rows), "not_clean": 0, "philippine": 0, "dropped_harm": 0}
    for r in rows:
        if (r.get("data_statue") or "clean") != "clean":
            n["not_clean"] += 1
            continue
        text = " ".join(str(r.get(k) or "") for k in ("input", "output", "choices"))
        m = PH.search(text)
        if not m:
            continue
        n["philippine"] += 1
        if HARM.search(text):
            n["dropped_harm"] += 1
            continue
        kept.append({"idx": int(r["idx"]), "type": r.get("type") or "", "input": plain(r.get("input") or ""),
                     "output": (r.get("output") or "").strip(), "ocm": ocm_of(text), "kept_because": m.group(0)})
    kept.sort(key=lambda x: x["idx"])
    n["kept"] = len(kept)
    return kept, n


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--src", required=True, help="the dataset as .parquet, .jsonl or .json")
    a = ap.parse_args()
    kept, n = pick(load(a.src))
    assert not any(HARM.search(r["input"] + " " + r["output"]) for r in kept), "a harm-list word got through"
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps({"source": DATASET, "licence": "Apache-2.0", "counts": n, "rows": kept},
                              ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"{n['rows']} rows · {n['philippine']} Philippine · {n['dropped_harm']} dropped by the harm list · {n['kept']} kept -> {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    sys.exit(main())
