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
- no Kapampangan pictures (someone else's art) and no recorded audio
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
    (out / "data" / "app_data.js").write_text(data, encoding="utf-8")
    print(f"{ver}: {'public' if a.public else 'private'} phone build in {out}")


# Public copy: Rose stays (she is the centre and is named in public posts); every other
# person note goes, and the second person's name becomes a neutral placeholder.
PUBLIC_NAME = ("Belle", "Bea")
# a name as a whole word, also right after a JSON escape such as \n
NAME_RE = r"(?:(?<=\\[nt])|(?<![A-Za-z])){}(?![A-Za-z])"


def make_public(out, data):
    s = data
    i, j = s.index("{"), s.rindex("}")
    d = json.loads(s[i:j + 1])
    d["people"] = [p for p in d.get("people", []) if p.get("name") == "Rose"]
    drop = {k for k, v in d.get("index", {}).items() if str(v.get("path", "")).startswith("people/") and k != "Rose"}
    for k in drop:
        d["index"].pop(k, None)
    d.get("learn", {}).pop("Belle", None)
    data = s[:i] + json.dumps(d, ensure_ascii=False, separators=(",", ":")) + s[j + 1:]
    old, new = PUBLIC_NAME
    data = re.sub(NAME_RE.format(old), new, data)
    for name in ("index.html", "tahanan-app.html", "rooms.js"):
        p = out / name
        t = re.sub(NAME_RE.format(old), new, p.read_text(encoding="utf-8"))
        p.write_text(t, encoding="utf-8")
    for f in [out / "data" / "app_data.js", *(out / n for n in ("index.html", "tahanan-app.html", "rooms.js"))]:
        body = data if f.name == "app_data.js" else f.read_text(encoding="utf-8")
        assert old not in body, f"{old} still in {f.name}"
    return data


if __name__ == "__main__":
    main()
