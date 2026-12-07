"""Add US state outlines to the offline Mapa (app/web/map/ph-map.js).

Usage: python3 tools/add_us_states.py <ne_50m_admin_1_states_provinces.geojson> California [Louisiana ...]
Source: Natural Earth 1:50m admin-1 (public domain), from
https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson/ne_50m_admin_1_states_provinces.geojson
Idempotent: a state already in the file is replaced, not duplicated. Coordinates rounded to 3 decimals.
"""
import json, sys, pathlib

MAP = pathlib.Path(__file__).resolve().parent.parent / "app" / "web" / "map" / "ph-map.js"

def rnd(c):
    return [rnd(x) for x in c] if isinstance(c[0], list) else [round(c[0], 3), round(c[1], 3)]

def main(src, names):
    ne = json.load(open(src, encoding="utf-8"))
    found = {f["properties"]["name"]: f for f in ne["features"]
             if f["properties"].get("adm0_a3") == "USA" and f["properties"]["name"] in names}
    missing = set(names) - set(found)
    assert not missing, f"not in source: {missing}"
    text = MAP.read_text(encoding="utf-8")
    head, body = text.split("window.DIWA_GEO = ", 1)
    geo = json.loads(body.strip().rstrip(";"))
    geo["features"] = [f for f in geo["features"] if f["properties"]["name"] not in names]
    for n in names:
        f = found[n]
        geo["features"].append({"type": "Feature",
            "properties": {"name": n, "region": f["properties"].get("region") or "", "country": "USA"},
            "geometry": {"type": f["geometry"]["type"], "coordinates": rnd(f["geometry"]["coordinates"])}})
    usa = sorted(f["properties"]["name"] for f in geo["features"] if f["properties"]["country"] == "USA")
    head = f"/* Philippine provinces + US states ({', '.join(usa)}), simplified from Natural Earth admin-1 (public domain). Offline map for the Mapa room. */\n"
    MAP.write_text(head + "window.DIWA_GEO = " + json.dumps(geo, separators=(",", ":")) + ";\n", encoding="utf-8")
    print(f"{MAP.name}: {len(geo['features'])} features; USA: {', '.join(usa)}")

if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2:])
