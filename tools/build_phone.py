#!/usr/bin/env python3
"""Build the phone copy of the app (a private claude.ai artifact).

  python3 tools/build_phone.py            # next version: V_1 -> V_1.1 -> V_1.2 ...
  python3 tools/build_phone.py --same     # rebuild with the current version
  python3 tools/build_phone.py --same --public --out /home/user/diwa-phone-public   # public copy

Writes a folder (default /home/user/diwa-phone) that is published with the
artifact tool's publish_files: index.html, tahanan-app.html, rooms.js,
data/app_data.js, fonts/tahanan-fonts.css, map/ph-map.js, map/ph-barangays.js.

Differences from the PC app, all on purpose:
- data is loaded from data/app_data.js (no ../)
- Leaflet comes from cdnjs (the artifact page may load it from there)
- the Philippine script fonts come from Google Fonts (tools/phone/tahanan-fonts.css)
- no Kapampangan pictures (someone else's art) and the Larawan pictures that exist in the vault are copied to larawan/ (about 72 KB each)
- the Blessica recordings are packed into audio/a-NN.mp3 bundles (a second recorded voice,
  such as MMS, into audio/b-NN.mp3) that the phone fetches only
  when a 🔈 needs one; the public copy carries only clips for text that is in the public data
- the version (tools/phone/VERSION) is shown under the title of both pages
"""
import argparse, json, re, shutil, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
WEB = ROOT / "app" / "web"
PHONE = ROOT / "tools" / "phone"
LEAFLET = "https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.9.4/leaflet.min"


def bump(v):
    parts = v.strip().removeprefix("V_").split(".")
    if len(parts) == 1:
        return f"V_{parts[0]}.1"
    return f"V_{parts[0]}.{int(parts[1]) + 1}"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--same", action="store_true", help="keep the current version")
    ap.add_argument("--out", default="/home/user/diwa-phone")
    ap.add_argument("--public", action="store_true", help="public copy: no person notes except Rose")
    a = ap.parse_args()
    vf = PHONE / "VERSION"
    ver = vf.read_text().strip()
    if not a.same:
        ver = bump(ver)
        vf.write_text(ver + "\n")
    out = Path(a.out)
    shutil.rmtree(out, ignore_errors=True)
    (out / "data").mkdir(parents=True)
    (out / "fonts").mkdir()
    (out / "map").mkdir()
    subprocess.run([sys.executable, str(ROOT / "app" / "build_data.py"), "--quiet"], check=True)

    for name in ("index.html", "tahanan-app.html"):
        s = (WEB / name).read_text(encoding="utf-8")
        s = s.replace('<script src="../data/app_data.js"></script>', '<script src="data/app_data.js"></script>')
        assert 'src="data/app_data.js"' in s, name
        if name == "index.html":
            # The StoryMap is its own private artifact, not part of the phone copies: drop its nav link.
            story = '<a href="storymap.html" title="A scrolling story map of the palace, centred on Rose">StoryMap</a>'
            assert story in s
            s = s.replace(story, "")
            a1 = "<small>Mind of the Hearth · Kapayapaan</small>"
            assert a1 in s
            s = s.replace(a1, f"<small>Mind of the Hearth · Kapayapaan · {ver}</small>")
        else:
            m = re.search(r'(<span class="shell-brand">TAHANAN)', s)
            assert m
            s = s.replace(m.group(1), m.group(1) + f' <small style="font-size:.55em;opacity:.7">{ver}</small>', 1)
        (out / name).write_text(s, encoding="utf-8")

    r = (WEB / "rooms.js").read_text(encoding="utf-8")
    for a2, b2 in (("loadOnce('vendor/leaflet/leaflet.css', true)", f"loadOnce('{LEAFLET}.css', true)"),
                   ("loadOnce('vendor/leaflet/leaflet.js')", f"loadOnce('{LEAFLET}.js')")):
        assert a2 in r, a2
        r = r.replace(a2, b2)
    (out / "rooms.js").write_text(r, encoding="utf-8")
    shutil.copy(PHONE / "tahanan-fonts.css", out / "fonts" / "tahanan-fonts.css")
    shutil.copy(WEB / "map" / "ph-map.js", out / "map" / "ph-map.js")
    shutil.copy(WEB / "map" / "ph-barangays.js", out / "map" / "ph-barangays.js")

    s = (ROOT / "app" / "data" / "app_data.js").read_text(encoding="utf-8")
    i, j = s.index("{"), s.rindex("}")
    d = json.loads(s[i:j + 1])
    for w in d.get("regional", []):
        w["image"] = ""
    d.setdefault("meta", {})["phone_version"] = ver
    data = s[:i] + json.dumps(d, ensure_ascii=False, separators=(",", ":")) + s[j + 1:]
    if a.public:
        data = make_public(out, data)
    i, j = data.index("{"), data.rindex("}")
    d = json.loads(data[i:j + 1])
    ship_pictures(out, d)
    d["audio"] = pack_audio(out, d)
    if a.public:  # the kapwa rule for sound: no recording of a private name or line in the public copy
        packs = [d["audio"].get("packs", {}), *d["audio"].get("voicePacks", {}).values()]
        keys = " ".join(k for P in packs for k in P.get("map", {}))
        for bad in (PUBLIC_NAME[0], *PRIVATE_WORDS):
            assert bad.lower().strip('"') not in keys, f"{bad!r} is in a public recording"
    data = data[:i] + json.dumps(d, ensure_ascii=False, separators=(",", ":")) + data[j + 1:]
    (out / "data" / "app_data.js").write_text(data, encoding="utf-8")
    print(f"{ver}: {'public' if a.public else 'private'} phone build in {out}")


# Public copy: Rose stays (she is the centre and is named in public posts); every other
# person note goes, and the second person's name becomes a neutral placeholder.
PUBLIC_NAME = ("Belle", "Bea")
# a name as a whole word, also right after a JSON escape such as \n
NAME_RE = r"(?:(?<=\\[nt])|(?<![A-Za-z])){}(?![A-Za-z])"


PRIVATE_WORDS = ("Araw natin", "monthsary", "became official", '"rose_day"', "home church")
PRIVATE_RES = [
    r" ?Our own rhythm sits on top:[^.]*?Agosto 1(?:\*\*|</strong>)?\.",  # summary sentence
    # the month may be a plain word or a link ([[Agosto]] / <a ...>Agosto</a>)
    r"<tr><td>(?:<a [^>]*>)?Agosto(?:</a>)?</td><td>1</td><td><strong>Araw natin</strong>.*?</tr>",  # html table row
    r"\| (?:\[\[)?Agosto(?:\]\])? \| 1 \| \*\*Araw natin\*\* \|[^\n]*\n",  # md table row
    r"<li>monthsary::.*?</li>\n?", r"- monthsary::[^\n]*\n",  # relation line
    # Rose's own church (a pook's "## Rose" section with a home-church:: field): private copy only
    r'<h3>Rose</h3>\n<div class="field"><span class="k">home-church</span>.*?</div>\n?',
    r"## Rose\n\nhome-church::[^\n]*\n",
]


PACK_BYTES = 1_500_000   # about 1.5 MB a bundle: one bundle is fetched the first time a 🔈 needs it


def pack_audio(out, d, folder=None):
    """Pack the recordings this copy can say into a few dozen bundles (one file per clip would be
    thousands of files). Only clips for text in THIS copy's data go in, so the public copy never
    carries a recording of a private line. Returns data.audio for the phone."""
    folder = Path(folder) if folder else ROOT / "TAHANAN Vault" / "_audio"
    empty = {"base": "", "voice": "", "voices": [], "files": {}}
    idx_path = folder / "index.json"
    if not idx_path.is_file():
        return empty
    idx = json.loads(idx_path.read_text(encoding="utf-8"))
    voice = idx.get("default") or next((k for k in idx if k != "default"), "")
    files = idx.get(voice, {})
    sys.path.insert(0, str(ROOT / "app"))
    sys.path.insert(0, str(ROOT / "app" / "tools"))
    import make_audio
    say = {k for _, _, k in make_audio.texts(d)} | {k for _, _, k in make_audio.cousin_texts(d)}
    (out / "audio").mkdir(exist_ok=True)
    out_audio = {"base": "", "voice": voice, "voices": [voice], "files": {},
                 "packs": _pack(out, folder, files, say, "a")}
    # Other recorded voices (the MMS second voice): their own b-, c-... bundles, same public filter
    others = [v for v in idx if v not in ("default", voice)]
    vp = {}
    for n, v in enumerate(others):
        packs = _pack(out, folder, idx[v], say, "bcdefgh"[n])
        if packs["map"]:
            vp[v] = packs
            out_audio["voices"].append(v)
    if vp:
        out_audio["voicePacks"] = vp
    return out_audio


def _pack(out, folder, files, say, prefix):
    """Concatenate the wanted clips into <prefix>-NN.mp3 bundles of about PACK_BYTES each."""
    want = sorted(say & set(files))
    want = [k for k in want if (folder / files[k]).is_file()]
    shards, cur, m = [], bytearray(), {}

    def flush():
        nonlocal cur
        if cur:
            name = f"{prefix}-{len(shards):02d}.mp3"
            (out / "audio" / name).write_bytes(bytes(cur))
            shards.append(name)
            cur = bytearray()
    for k in want:
        b = (folder / files[k]).read_bytes()
        if len(cur) + len(b) > PACK_BYTES:
            flush()
        m[k] = [len(shards), len(cur), len(b)]
        cur += b
    flush()
    assert all(m[k][0] < len(shards) for k in m)
    return {"base": "audio", "shards": shards, "map": m}


def ship_pictures(out, d):
    """Copy every Larawan picture made so far into larawan/ and point the data at it. The pictures
    follow the kapwa rule already (Rose only seen from behind, no real faces), so both copies get them."""
    media = ROOT / "TAHANAN Vault" / "_media" / "larawan"
    ok = set()

    def move(pic):
        if not pic:
            return ""
        f = media / Path(pic).name
        if not f.is_file():
            return ""
        (out / "larawan").mkdir(exist_ok=True)
        name = re.sub(r"[^\w.-]+", "-", f.stem) + f.suffix.lower()   # no spaces in phone file names
        if f.suffix.lower() == ".png" or f.stat().st_size > 400_000:
            name = re.sub(r"[^\w.-]+", "-", f.stem) + "-v.jpg"   # big versions shrink to 768 px for the phone
        if name not in ok:
            if name == f.name:
                shutil.copy(f, out / "larawan" / name)
            else:
                from PIL import Image
                im = Image.open(f).convert("RGB")
                im.thumbnail((768, 768))
                im.save(out / "larawan" / name, "JPEG", quality=82, optimize=True)
            ok.add(name)
        return "larawan/" + name
    for L in d.get("loci", []):
        for st in L.get("stations", []):
            if "pic" in st:
                st["pic"] = move(st["pic"])
                if not st["pic"]:
                    st.pop("pic")
    if isinstance(d.get("larawan"), dict):
        for e in d["larawan"].get("items", []):
            e["pic"] = move(e.get("pic"))
            if e.get("alts"):
                e["alts"] = [a for a in map(move, e["alts"]) if a]
                if not e["alts"]:
                    e.pop("alts")
        d["larawan"]["made"] = sum(1 for e in d["larawan"].get("items", []) if e["pic"])
    return len(ok)


def scrub_private(t):
    for r in PRIVATE_RES:
        t = re.sub(r, "", t, flags=re.S)
    return t


def make_public(out, data):
    s = data
    i, j = s.index("{"), s.rindex("}")
    d = json.loads(s[i:j + 1])
    d["people"] = [p for p in d.get("people", []) if p.get("name") == "Rose"]
    drop = {k for k, v in d.get("index", {}).items() if str(v.get("path", "")).startswith("people/") and k != "Rose"}
    for k in drop:
        d["index"].pop(k, None)
    d.get("learn", {}).pop("Belle", None)
    # our own day and the monthsary stay in the private copy only
    if isinstance(d.get("tree"), dict):
        d["tree"].pop("rose_day", None)
    d.setdefault("meta", {})["public"] = True
    # Tingin ng Dayuhan (the outsider's gaze) stays in the private copy only: no rows, no hub, no index entry
    d.pop("tingin", None)
    d.get("collections", {}).pop("tingin", None)
    for k in [k for k, v in d.get("index", {}).items() if str(v.get("path", "")).startswith("tingin/")]:
        d["index"].pop(k, None)
    for P in d.get("pook", []):
        for k in ("html", "facts_html"):
            if isinstance(P.get(k), str):
                P[k] = scrub_private(P[k])
    for notes in d.get("collections", {}).values():
        for n in notes if isinstance(notes, list) else []:
            for k in ("summary", "md", "html"):
                if isinstance(n.get(k), str):
                    n[k] = scrub_private(n[k])
    data = s[:i] + json.dumps(d, ensure_ascii=False, separators=(",", ":")) + s[j + 1:]
    old, new = PUBLIC_NAME
    data = re.sub(NAME_RE.format(old), new, data)
    for name in ("index.html", "tahanan-app.html", "rooms.js"):
        p = out / name
        t = re.sub(NAME_RE.format(old), new, p.read_text(encoding="utf-8"))
        p.write_text(t, encoding="utf-8")
    for bad in PRIVATE_WORDS:
        assert bad.lower() not in data.lower(), f"{bad!r} still in the public data"
    for bad in ("Tingin ng Dayuhan", "learningarena/Anthropology"):  # the outsider's gaze: private copy only
        assert bad not in data, f"{bad!r} is in the public data"
    for f in [out / "data" / "app_data.js", *(out / n for n in ("index.html", "tahanan-app.html", "rooms.js"))]:
        body = data if f.name == "app_data.js" else f.read_text(encoding="utf-8")
        assert old not in body, f"{old} still in {f.name}"
    return data


if __name__ == "__main__":
    main()
