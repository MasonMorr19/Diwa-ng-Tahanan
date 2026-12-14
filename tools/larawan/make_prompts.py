#!/usr/bin/env python3
"""Turn the palace's connections into picture prompts for the Larawan generator.

    python3 tools/larawan/make_prompts.py          # write
    python3 tools/larawan/make_prompts.py --check  # exit 1 if the file would change

Reads the vault through app/build_data.py (stations: imago, statue, action, peg; chains)
and connections/Opposites.md, and writes _data/larawan/prompts.json: one entry per memory
picture, each with a fixed seed, so the picture is made once and the same prompt always
gives the same picture. tools/larawan/generate.py (on the PC) makes the pictures.

Privacy rules, applied to every prompt:
- Rose is never drawn as a face: she becomes a woman seen from behind with a red rose.
- Belle and the codenamed people become "a friend"; no real person's likeness.
"""
import argparse, json, re, sys, zlib
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
VAULT = ROOT / "TAHANAN Vault"
OUT = VAULT / "_data" / "larawan" / "prompts.json"
sys.path.insert(0, str(ROOT / "app"))

# Small CPU models (SD-Turbo, CLIP) read only 77 tokens, about 55 English words, and drop the rest.
# So the generator puts this short style FIRST, and every prompt is cut to MAX_WORDS, most
# important part first: the scene, then the peg (the Major System picture), then who and what.
STYLE = "storybook illustration, warm colours"
MAX_WORDS = 45
NEGATIVE = ("photograph of a real person, celebrity likeness, face close-up, gore, blood, weapons pointed at people, "
            "nudity, blurry, extra limbs, watermark")
ROSE = "a young woman seen from behind with a red rose in her hair"
ROSE_AGAIN = "the woman with the red rose"
FRIEND = "a friend"
VERSION = 1


def seed(pid):
    return zlib.crc32(pid.encode("utf-8")) % 2**31


def slug(s):
    s = re.sub(r"[^\w\s-]", "", s.lower(), flags=re.UNICODE)
    return re.sub(r"[\s_]+", "-", s).strip("-")


def plain(s):
    """Drop markdown marks and [[link|alias]] brackets."""
    s = re.sub(r"\[\[([^\]|]+)\|([^\]]+)\]\]", r"\2", s or "")
    s = re.sub(r"\[\[([^\]]+)\]\]", r"\1", s)
    return re.sub(r"[*_`]", "", s).strip()


class Guard:
    """Swaps private people for safe stand-ins, once per prompt for the long form."""

    def __init__(self, codenames):
        self.codenames = sorted(codenames, key=len, reverse=True)

    def __call__(self, text):
        seen = {"rose": False}

        def rose(m):
            first = not seen["rose"]
            seen["rose"] = True
            out = ROSE if first else ROSE_AGAIN
            return out + (" and her" if m.group(1) else "")

        text = re.sub(r"\bRose(’s|'s)?\b(?! (?:bud|bush|petal|garden|bloom))", rose, text)
        text = re.sub(r"\bBelle\b", FRIEND, text)
        for c in self.codenames:
            text = re.sub(rf"\b{re.escape(c)}\b", FRIEND, text)
        return text


def cut(text, n=None):
    """Keep the first n words (the model never sees the rest), ending on a full stop if one is near."""
    n = n or MAX_WORDS
    w = text.split()
    if len(w) <= n:
        return text
    t = " ".join(w[:n])
    stop = t.rfind(".")
    return t[:stop + 1] if stop > len(t) * 0.6 else t.rstrip(",;:") + "."


def peg_detail(peg):
    """'29 · *nipa* (nipa palm, n·p)' -> 'nipa palm'; '1 · tuwa (joy): ...' -> 'joy: ...'."""
    p = plain(peg)
    if "·" in p:
        p = p.split("·", 1)[1].strip()
    m = re.match(r"([^()]+?)\s*\(([^)]+)\)(.*)", p)
    if m:
        gloss = m.group(2).split(",")[0].strip()
        return (gloss + m.group(3)).strip(" :")
    return p


def station_entries(data, guard):
    out, n = [], 0
    for L in data["loci"]:
        place = L["name"]
        for s in L["stations"]:
            n += 1
            if not s.get("imago"):
                continue
            bits = [plain(s["imago"]).rstrip(".") + "."]
            if s.get("peg"):
                bits.append(f"Also visible: {peg_detail(s['peg'])}.")
            for k in ("statue", "action"):
                if s.get(k):
                    t = plain(s[k]).rstrip(".")
                    bits.append(t[0].upper() + t[1:] + ".")
            pid = f"st-{n:03d}-{slug(place)}-{slug(s.get('stair', ''))}"
            out.append({
                "id": pid, "kind": "station", "station": n, "locus": place, "stair": s.get("stair", ""),
                "word": plain(s.get("item", "")), "meaning": plain(s.get("meaning", "")),
                "title": f"{n} · {place} · {s.get('stair', '')} · {plain(s.get('item', ''))}",
                "prompt": cut(guard(" ".join(bits))),
            })
    return out


def pook_entries(data, guard):
    """The places inside each locus (pook: barangay, nayon, street): three rooms each, door, main
    room and window, made from the same fields as a station (imago, peg, statue, action)."""
    out = []
    for P in data.get("pook", []):
        for r in P.get("rooms", []):
            if not r.get("imago"):
                continue
            bits = [plain(r["imago"]).rstrip(".") + "."]
            if r.get("peg"):
                bits.append(f"Also visible: {peg_detail(r['peg'])}.")
            for k in ("statue", "action"):
                if r.get(k):
                    t = plain(r[k]).rstrip(".")
                    bits.append(t[0].upper() + t[1:] + ".")
            pid = f"pk-{r['num'].replace('.', '-')}-{slug(P['name'])}-{slug(r.get('room_tl', ''))}"
            out.append({
                "id": pid, "kind": "pook", "locus": P["locus"], "pook": P["name"], "room": r["num"],
                "stair": r.get("stair_name", ""), "word": plain(r.get("item", "")), "meaning": plain(r.get("meaning", "")),
                "title": f"{r['num']} · {P['name']} · {r.get('room_tl', '')} · {plain(r.get('item', ''))}",
                "prompt": cut(guard(" ".join(bits))),
            })
    return out


def chain_entries(data, guard):
    out = []
    for ch in data["chains"]:
        if not (ch.get("from") and ch.get("to")):
            continue
        scene = (f"A long road from {ch['from']} to {ch['to']}, both places visible at once. "
                 f"Mood: {plain(ch.get('resonance', ''))}.")
        if ch.get("rose"):
            scene += f" On the road: {plain(ch['rose'])}"
        pid = f"ch-{slug(ch['from'])}-to-{slug(ch['to'])}"
        out.append({"id": pid, "kind": "chain", "from": ch["from"], "to": ch["to"],
                    "title": f"{ch['from']} → {ch['to']}", "prompt": cut(guard(scene))})
    return out


ROW = re.compile(r"^\|\s*\[\[([^\]|]+)(?:\|[^\]]*)?\]\]\s*\|\s*\[\[([^\]|]+)(?:\|[^\]]*)?\]\]\s*\|\s*([^|]+?)\s*\|")


def opposite_entries(guard):
    out = []
    for line in (VAULT / "connections" / "Opposites.md").read_text(encoding="utf-8").splitlines():
        m = ROW.match(line)
        if not m or "·" not in m.group(3):
            continue
        a, b = m.group(1).strip(), m.group(2).strip()
        ea, eb = (x.strip() for x in m.group(3).split("·", 1))
        scene = (f"Split picture, two halves: left half {ea}, right half {eb}. "
                 f"Same person, same place; only the feeling or state changes.")
        out.append({"id": f"op-{slug(a)}-{slug(b)}", "kind": "opposite", "word": a, "pair": b,
                    "title": f"{a} · {b} ({ea} · {eb})", "prompt": cut(guard(scene))})
    return out


def make():
    from build_data import build
    data = build(VAULT)
    codenames = [p["name"] for p in data.get("people", []) if p.get("name", "").isupper()]
    guard = Guard(codenames)
    items = station_entries(data, guard) + chain_entries(data, guard) + opposite_entries(guard) + pook_entries(data, guard)
    ids = [i["id"] for i in items]
    assert len(ids) == len(set(ids)), "duplicate picture ids"
    for i in items:
        i["seed"] = seed(i["id"])
        i["negative"] = NEGATIVE
        i["file"] = f"{i['id']}.jpg"
        assert not re.search(r"\bRose\b(?! (?:bud|bush|petal|garden|bloom))", i["prompt"]), i["id"]
        assert "Belle" not in i["prompt"], i["id"]
    kinds = {}
    for i in items:
        kinds[i["kind"]] = kinds.get(i["kind"], 0) + 1
    return {"version": VERSION, "style": STYLE, "counts": kinds, "items": items}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args(argv)
    text = json.dumps(make(), ensure_ascii=False, indent=1) + "\n"
    old = OUT.read_text(encoding="utf-8") if OUT.exists() else ""
    if a.check:
        if text != old:
            sys.exit(f"{OUT.relative_to(ROOT)} is out of date: run python3 tools/larawan/make_prompts.py")
        print("larawan prompts up to date")
        return
    OUT.parent.mkdir(parents=True, exist_ok=True)
    if text != old:
        OUT.write_text(text, encoding="utf-8")
    print(f"wrote {OUT.relative_to(ROOT)}: {json.loads(text)['counts']}")


if __name__ == "__main__":
    main()
