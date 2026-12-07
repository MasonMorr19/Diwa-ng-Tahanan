#!/usr/bin/env python3
"""Fetch the open datasets the app bundles, and cut them down to the palace.

  python3 tools/fetch_sources.py                 # download (if missing) and rebuild
  python3 tools/fetch_sources.py --geojson F     # use a barangays.geojson you already have
  python3 tools/fetch_sources.py --psgc F        # and/or a barangay_flat.json you already have

What it makes (both are committed, so the app never needs the internet):
  app/web/map/ph-barangays.js            window.DIWA_BRGY, barangay outlines of every locus town
  TAHANAN Vault/_data/psgc/loci-barangays.tsv   barangays of those towns with 2026 PSGC codes

Sources (credits are in the vault note "Pinagmulan"):
  - Barangay outlines: PSA PSGC + NAMRIA boundaries (2023 snapshot), packaged by the
    barangay-boundaries-repository project (GitHub release v2026.4.13.0, CC BY-IGO 3.0).
  - PSGC list: the `barangay` package on PyPI (data/barangay_flat.json, PSA PSGC release).

Run it on a computer whose network reaches github.com and pypi.org. Nothing else changes:
run app/build_data.py afterwards as usual. Standard library only.
"""
from __future__ import annotations

import argparse
import csv
import io
import json
import math
import re
import sys
import unicodedata
import urllib.request
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CACHE = ROOT / "_cache"  # git-ignored download folder
OUT_JS = ROOT / "app" / "web" / "map" / "ph-barangays.js"
OUT_TSV = ROOT / "TAHANAN Vault" / "_data" / "psgc" / "loci-barangays.tsv"
GEO_URL = ("https://github.com/bendlikeabamboo/barangay-boundaries-repository/releases/download/"
           "v2026.4.13.0/barangays.geojson")
GEO_MD5 = "acf5d9329fcd4b79287bb9b47696f781"
PYPI = "https://pypi.org/pypi/barangay/json"

# (locus, province or district as the outlines name it, town as the outlines name it, PSGC town code, bbox or None)
# bbox = (south, west, north, east) keeps only part of a big city.
TOWNS = [
    ("Bulacan", "Bulacan", "City of Malolos (Capital)", "0301410000", None),
    ("Bulacan", "Bulacan", "Santa Maria", "0301423000", None),
    ("Marilao", "Bulacan", "Marilao", "0301411000", None),
    ("Caloocan", "Metropolitan Manila Third District", "Caloocan City", "1380100000", None),
    ("Pasig", "Metropolitan Manila Second District", "City of Pasig", "1381200000", None),
    ("Baguio", "Benguet", "Baguio City", "1430300000", None),
    ("Zambales", "Zambales", "San Antonio", "0307109000", None),
    ("Boracay", "Aklan", "Malay", "0600412000", None),
    ("Bohol", "Bohol", "Tagbilaran City (Capital)", "0701242000", None),
    ("Bohol", "Bohol", "Carmen", "0701212000", None),
    ("Cabagan", "Isabela", "Cabagan", "0203106000", None),
    ("Palawan", "Palawan", "Puerto Princesa City (Capital)", "1731500000", None),
    ("Siargao", "Surigao del Norte", "General Luna", "1606710000", None),
    ("Tacloban", "Leyte", "Tacloban City (Capital)", "0831600000", None),
    ("Laguna", "Laguna", "City of Calamba", "0403405000", None),
    # Manila has ~900 small barangays: keep Tondo and Binondo only
    ("Maynila", "Metropolitan Manila First District", "City of Manila", "1380600000", (14.595, 120.955, 14.645, 120.990)),
    ("Pampanga", "Pampanga", "Bacolor", "0305404000", None),
    ("Pampanga", "Pampanga", "City of San Fernando (Capital)", "0305416000", None),
    ("Cebu", "Cebu", "Cebu City (Capital)", "0730600000", None),
    ("Cebu", "Cebu", "Lapu-Lapu City (Opon)", "0731100000", None),
]
TOL = 0.00006  # Douglas-Peucker tolerance in degrees (~6 m)


def fetch(url: str, dest: Path) -> Path:
    dest.parent.mkdir(parents=True, exist_ok=True)
    if not dest.exists():
        print("downloading", url)
        with urllib.request.urlopen(url, timeout=300) as r, open(dest, "wb") as f:
            while chunk := r.read(1 << 20):
                f.write(chunk)
    return dest


def psgc_flat(path: Path | None):
    if path is None:
        meta = json.load(urllib.request.urlopen(PYPI, timeout=60))
        whl = next(u for u in meta["urls"] if u["filename"].endswith(".whl"))
        w = fetch(whl["url"], CACHE / whl["filename"])
        with zipfile.ZipFile(w) as z:
            name = next(n for n in z.namelist() if n.endswith("data/barangay_flat.json"))
            return json.loads(z.read(name))
    return json.loads(path.read_text(encoding="utf-8"))


def norm(s: str) -> str:
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower()
    s = re.sub(r"\(pob\.?\)|\(poblacion\)|poblacion|barangay|brgy\.?", " ", s)
    return re.sub(r"[^a-z0-9]+", " ", s).strip()


def dp(pts, tol):
    """Douglas-Peucker on a ring [[lon, lat], ...]."""
    if len(pts) < 5:
        return pts
    keep = [False] * len(pts)
    keep[0] = keep[-1] = True
    stack = [(0, len(pts) - 1)]
    while stack:
        a, b = stack.pop()
        (x1, y1), (x2, y2) = pts[a], pts[b]
        dx, dy = x2 - x1, y2 - y1
        L = math.hypot(dx, dy) or 1e-12
        best, idx = 0.0, -1
        for i in range(a + 1, b):
            x0, y0 = pts[i]
            d = abs(dy * x0 - dx * y0 + x2 * y1 - y2 * x1) / L
            if d > best:
                best, idx = d, i
        if best > tol and idx > 0:
            keep[idx] = True
            stack += [(a, idx), (idx, b)]
    out = [p for p, k in zip(pts, keep) if k]
    return out if len(out) >= 4 else pts


def clean_ring(r):
    r = dp([[round(x, 5), round(y, 5)] for x, y in r], TOL)
    return [[round(x, 5), round(y, 5)] for x, y in r]


def centre(geom):
    ring = geom["coordinates"][0] if geom["type"] == "Polygon" else geom["coordinates"][0][0]
    return sum(p[1] for p in ring) / len(ring), sum(p[0] for p in ring) / len(ring)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--geojson", type=Path, help="barangays.geojson already on disk")
    ap.add_argument("--psgc", type=Path, help="barangay_flat.json already on disk")
    a = ap.parse_args(argv)

    geo_path = a.geojson or fetch(GEO_URL, CACHE / "barangays.geojson")
    print("reading", geo_path)
    gj = json.loads(geo_path.read_text(encoding="utf-8"))
    flat = psgc_flat(a.psgc)

    # PSGC 2026: town code -> {normalised barangay name: (name, code)}
    by_code = {r["psgc_id"]: r for r in flat}
    towns = {}
    for r in flat:
        if r.get("type") == "barangay":
            parent = by_code.get(r.get("parent_psgc_id"))
            # Manila barangays hang from sub-municipalities (Tondo I ...): walk up to the city
            while parent and str(parent.get("type", "")).lower().startswith("sub"):
                parent = by_code.get(parent.get("parent_psgc_id"))
            if parent:
                towns.setdefault(parent["psgc_id"], {})[norm(r["name"])] = (r["name"], r["psgc_id"])

    feats, rows, missing = [], [], 0
    want = {(adm2, adm3): (locus, ptown, bbox) for locus, adm2, adm3, ptown, bbox in TOWNS}
    for f in gj["features"]:
        p = f["properties"]
        key = (p.get("ADM2_EN"), p.get("ADM3_EN"))
        if key not in want:
            continue
        locus, ptown, bbox = want[key]
        g = f["geometry"]
        lat, lon = centre(g)
        if bbox and not (bbox[0] <= lat <= bbox[2] and bbox[1] <= lon <= bbox[3]):
            continue
        if g["type"] == "Polygon":
            coords = [clean_ring(r) for r in g["coordinates"][:1]]
            geom = {"type": "Polygon", "coordinates": coords}
        else:
            polys = sorted(g["coordinates"], key=lambda pl: -len(pl[0]))[:3]
            geom = {"type": "MultiPolygon", "coordinates": [[clean_ring(pl[0])] for pl in polys]}
        name = p.get("ADM4_EN", "")
        hit = towns.get(ptown, {}).get(norm(name))
        if not hit:
            missing += 1
        town = re.sub(r"\s*\(.*\)$", "", key[1])
        feats.append({"type": "Feature", "properties": {"n": name, "t": town, "l": locus, "p": hit[1] if hit else ""}, "geometry": geom})
        rows.append([locus, town, name, hit[1] if hit else "", f"{lat:.5f}", f"{lon:.5f}"])

    feats.sort(key=lambda x: (x["properties"]["l"], x["properties"]["t"], x["properties"]["n"]))
    rows.sort()
    body = json.dumps({"type": "FeatureCollection", "features": feats}, ensure_ascii=False, separators=(",", ":"))
    OUT_JS.write_text(
        "/* Barangay outlines of the palace towns. PSA PSGC + NAMRIA boundaries (2023), via the\n"
        "   barangay-boundaries-repository project (CC BY-IGO 3.0). Made by tools/fetch_sources.py. */\n"
        "window.DIWA_BRGY = " + body + ";\n", encoding="utf-8")
    OUT_TSV.parent.mkdir(parents=True, exist_ok=True)
    buf = io.StringIO()
    w = csv.writer(buf, delimiter="\t", lineterminator="\n")
    w.writerow(["locus", "town", "barangay", "psgc_2026", "lat", "lon"])
    w.writerows(rows)
    OUT_TSV.write_text(buf.getvalue(), encoding="utf-8")
    print(f"{len(feats)} barangays, {OUT_JS.stat().st_size // 1024} KB -> {OUT_JS.relative_to(ROOT)}")
    print(f"PSGC 2026 code found for {len(feats) - missing}, not found for {missing} (renamed or merged since 2023)")
    print(f"table -> {OUT_TSV.relative_to(ROOT)}")


if __name__ == "__main__":
    sys.exit(main())
