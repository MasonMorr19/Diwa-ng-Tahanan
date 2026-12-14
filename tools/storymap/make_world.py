"""Build app/web/map/world.js (window.STORY_WORLD) from Natural Earth (public domain): 50m countries
plus any chosen 10m admin-1 regions. Douglas-Peucker simplify, round coords. Deterministic.

    B=https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson
    curl -sSfLO $B/ne_50m_admin_0_countries.geojson; curl -sSfLO $B/ne_10m_admin_1_states_provinces.geojson
    python3 tools/storymap/make_world.py ne_50m_admin_0_countries.geojson ne_10m_admin_1_states_provinces.geojson app/web/map/world.js
(The Diwa StoryMap uses countries only; the Bashkir StoryMap adds RUS:Bashkortostan RUS:Tatarstan ...)
"""
import json, sys

def dp(pts, tol):
    if len(pts) < 3: return pts
    a, b = pts[0], pts[-1]
    dx, dy = b[0]-a[0], b[1]-a[1]; n = (dx*dx+dy*dy) ** .5
    best, idx = -1, 0
    for i in range(1, len(pts)-1):
        p = pts[i]
        d = abs(dy*p[0]-dx*p[1]+b[0]*a[1]-b[1]*a[0])/n if n else ((p[0]-a[0])**2+(p[1]-a[1])**2)**.5
        if d > best: best, idx = d, i
    if best <= tol: return [a, b]
    return dp(pts[:idx+1], tol)[:-1] + dp(pts[idx:], tol)

def ring(r, tol, nd):
    s = dp(r, tol)
    s = [[round(x, nd), round(y, nd)] for x, y in s]
    return s if len(s) >= 4 else None

def geom(g, tol, nd):
    polys = [g["coordinates"]] if g["type"] == "Polygon" else g["coordinates"]
    out = []
    for p in polys:
        rs = [ring(r, tol, nd) for r in p]
        if rs[0] is None: continue
        out.append([r for r in rs if r])
    return {"type": "MultiPolygon", "coordinates": out} if out else None

def main(countries, admin1, out, regions):
    feats = []
    for f in json.load(open(countries))["features"]:
        g = geom(f["geometry"], 0.04, 2)
        if g: feats.append({"type": "Feature", "properties": {"name": f["properties"]["NAME"], "kind": "country", "iso": f["properties"]["ADM0_A3"]}, "geometry": g})
    want = set(regions)
    for f in json.load(open(admin1))["features"]:
        p = f["properties"]
        key = f'{p["adm0_a3"]}:{p["name"]}'
        if key in want:
            g = geom(f["geometry"], 0.01, 3)
            feats.append({"type": "Feature", "properties": {"name": p["name"], "kind": "region", "iso": p["adm0_a3"]}, "geometry": g})
            want.discard(key)
    assert not want, f"missing regions: {want}"
    head = "/* World countries (Natural Earth 1:50m) + regions " + ", ".join(regions) + " (Natural Earth 1:10m admin-1). Public domain. Offline base map, no tile server. */\n"
    open(out, "w").write(head + "window.STORY_WORLD = " + json.dumps({"type": "FeatureCollection", "features": feats}, separators=(",", ":")) + ";\n")
    print(out, len(feats), "features")

if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4:])
