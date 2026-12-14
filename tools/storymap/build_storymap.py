# -*- coding: utf-8 -*-
"""Build the Diwa ng Tahanan StoryMap (PRIVATE: names Rose and Belle; keep out of public copies).

    python3 tools/storymap/build_storymap.py            -> app/web/storymap.html (loads vendor/ and map/ files)
    python3 tools/storymap/build_storymap.py --check    -> fail if app/web/storymap.html is out of date
    python3 tools/storymap/build_storymap.py --inline OUT.html
                                                         -> one self-contained file (for the private artifact)

Content lives in content.py. Maps are offline: Leaflet from app/web/vendor/leaflet, Natural Earth outlines
from app/web/map/world.js (made by make_world.py) and app/web/map/ph-map.js. No tile server.
Deterministic: the same inputs give the same file.
"""
import html, json, pathlib, sys

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent.parent
WEB = ROOT / "app" / "web"
sys.path.insert(0, str(HERE))
from content import P, LOCI, CHAPTERS, CLOSING, WORKS, ROUTE  # noqa: E402

args = sys.argv[1:]
INLINE = "--inline" in args
CHECK = "--check" in args
out = args[args.index("--inline") + 1] if INLINE else str(WEB / "storymap.html")
leaflet_dir, world_js, ph_js = WEB / "vendor" / "leaflet", WEB / "map" / "world.js", WEB / "map" / "ph-map.js"
fonts_css = WEB / "fonts" / "tahanan-fonts.css"
R = lambda p: pathlib.Path(p).read_text(encoding="utf-8")

# Fail loudly on unknown places.
for ch in CHAPTERS:
    for c in ch["cards"]:
        for p in c["places"]:
            assert p in P, f"no coordinates for {p} ({c['title']})"
for n, _, _ in LOCI:
    assert n in P, n
assert len(LOCI) == 26, len(LOCI)

def say_html(say):
    out = []
    for tl, en, mine in say:
        out.append(f'<div class="say"><span class="tl">{html.escape(tl)}</span>{" <span class=warn title=\"My own Tagalog, not yet checked by a speaker\">⚠️</span>" if mine else ""}<span class="en">{html.escape(en)}</span></div>')
    return "".join(out)

maps = {}
nav, sections = [], []
for ch in CHAPTERS:
    nav.append(f'<a href="#{ch["id"]}"><span class="num">{ch["num"]}</span> {ch["tl"]}</a>')
    cards = []
    for i, c in enumerate(ch["cards"]):
        mid = f'm-{ch["id"]}-{i}'
        maps[mid] = [[p, *P[p]] for p in c["places"]]
        peace = ""
        if c.get("peace"):
            w, g = c["peace"]
            peace = f'<div class="peace"><span class="lbl">Salitang pangkapayapaan</span><span class="tl">{w}</span><span class="en">{g}</span></div>'
        cards.append(f'''
<article class="card">
  <div class="card-text">
    <div class="kicker">{ch["num"]}.{i+1} · {html.escape(c["title"])}</div>
    <h3 class="tl">{c.get("tl_title","")}</h3>
    <p>{c["body"]}</p>
    {say_html(c["say"])}
    {peace}
    <div class="rose"><span class="rose-mark">❀</span> <b>Kay Rose:</b> {c["rose"]}</div>
    <div class="src"><b>Source:</b> {c["src"]} <span class="vault">Vault: {html.escape(c["vault"])}</span></div>
  </div>
  <div class="card-map" id="{mid}"></div>
</article>''')
    sections.append(f'''
<section class="chapter" id="{ch["id"]}">
  <header class="ch-head"><div class="ch-num">{ch["num"]}</div><h2 class="tl">{ch["tl"]}</h2><div class="ch-en">{ch["en"]}</div><p class="ch-intro">{ch["intro"]}</p></header>
  {"".join(cards)}
</section>''')

assert sorted(set(ROUTE)) == sorted(n for n, _, _ in LOCI), "route must visit every locus"
maps["m-closing"] = [[n, *P[n]] for n in ROUTE]
loci = [{"name": n, "theme": t, "rose": r, "lat": P[n][0], "lon": P[n][1]} for n, t, r in LOCI]

works = "".join(f'<div class="wc"><h4>{k}</h4>' + "".join(f'<p>{e}</p>' for e in v) + "</div>" for k, v in WORKS.items())
w, g = CLOSING["peace"]

if INLINE:
    css_fonts = f"<style>{R(fonts_css)}</style>"
    css_leaflet = "<style>/* Leaflet 1.9.4 (BSD-2) */\n" + R(leaflet_dir / "leaflet.css") + "</style>"
    js_libs = ("<script>/* Leaflet 1.9.4 (BSD-2) */\n" + R(leaflet_dir / "leaflet.js").replace("</script", "<\\/script") + "\n</script>\n"
               f"<script>{R(world_js)}</script>\n<script>{R(ph_js)}</script>")
else:
    css_fonts = '<link rel="stylesheet" href="fonts/tahanan-fonts.css">'
    css_leaflet = '<link rel="stylesheet" href="vendor/leaflet/leaflet.css">'
    js_libs = ('<script src="vendor/leaflet/leaflet.js"></script>\n<script src="map/world.js"></script>\n'
               '<script src="map/ph-map.js"></script>')
page = f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Diwa ng Tahanan: A StoryMap of the Hearth</title>
<meta name="claude:search" content="A private scrolling story map of the Diwa ng Tahanan memory palace: Rose at the centre, 26 loci from Pasig to Washington, culture, kapwa, history toward peace, diplomacy and Filipino America, with offline maps.">
{css_fonts}
{css_leaflet}
<style>
:root {{ --sea:#0d1820; --land:#1d2a31; --edge:#3e515b; --gold:#e3b558; --gold-dim:#a8873f; --rose:#e48a9c; --rose-dim:#9c5866;
  --cream:#f3ead9; --muted:#b9ad97; --dim:#8a8170; --card:#13212a; --line:#29404c; }}
* {{ box-sizing:border-box; margin:0; padding:0; }}
html {{ scroll-behavior:smooth; }}
body {{ background:var(--sea); color:var(--cream); font-family:'Tahanan PH Scripts', Georgia, 'Times New Roman', serif; font-size:18px; line-height:1.7; }}
.tl {{ font-family:'Tahanan PH Scripts', Georgia, serif; }}
a {{ color:var(--gold); }}
i {{ color:#f7dfb0; }}
.hero {{ min-height:92vh; display:flex; flex-direction:column; justify-content:center; align-items:center; text-align:center; padding:60px 20px;
  background: radial-gradient(ellipse at 50% 40%, rgba(228,138,156,.16), transparent 60%), radial-gradient(ellipse at 50% 100%, rgba(227,181,88,.12), transparent 60%); }}
.hero .bay {{ font-size:3.2rem; color:var(--gold); letter-spacing:.15em; margin-bottom:10px; }}
.hero h1 {{ font-size:clamp(2.6rem,7vw,5rem); font-weight:700; color:var(--cream); line-height:1.1; }}
.hero .sub {{ font-size:1.25rem; color:var(--muted); margin-top:14px; font-style:italic; }}
.hero .tagline {{ font-size:1.9rem; color:var(--rose); margin-top:28px; }}
.hero .tagline-en {{ color:var(--muted); }}
.hero .private {{ margin-top:30px; font-size:.9rem; color:var(--dim); border:1px solid var(--line); padding:6px 14px; border-radius:20px; }}
nav.toc {{ position:sticky; top:0; z-index:1000; background:rgba(13,24,32,.94); border-bottom:1px solid var(--line); display:flex; gap:4px; overflow-x:auto; padding:8px 12px; backdrop-filter:blur(4px); }}
nav.toc a {{ white-space:nowrap; text-decoration:none; color:var(--cream); font-size:1.05rem; padding:4px 10px; border-radius:6px; }}
nav.toc a:hover {{ background:var(--card); }}
nav.toc .num {{ color:var(--gold); font-size:.85rem; }}
.wrap {{ max-width:1180px; margin:0 auto; padding:0 20px; }}
.intro {{ max-width:780px; margin:70px auto 30px; font-size:1.15rem; color:var(--muted); }}
.intro p + p {{ margin-top:14px; }}
#main-map {{ height:74vh; min-height:460px; border-top:1px solid var(--line); border-bottom:1px solid var(--line); }}
.map-tools {{ display:flex; flex-wrap:wrap; gap:8px; justify-content:center; padding:14px; }}
.map-tools button, .chip {{ background:var(--card); color:var(--cream); border:1px solid var(--line); border-radius:18px; padding:6px 14px; font:inherit; font-size:1rem; cursor:pointer; }}
.map-tools button.on, .map-tools button:hover, .chip:hover {{ border-color:var(--gold); color:var(--gold); }}
.chips {{ display:flex; flex-wrap:wrap; gap:6px; justify-content:center; padding:0 14px 30px; max-width:1100px; margin:0 auto; }}
.chip {{ font-size:.95rem; padding:3px 11px; }}
.chip.home {{ border-color:var(--rose); color:var(--rose); }}
.chapter {{ padding:80px 0 20px; }}
.ch-head {{ text-align:center; max-width:800px; margin:0 auto 40px; }}
.ch-num {{ color:var(--gold); font-size:1.1rem; letter-spacing:.3em; }}
.ch-head h2 {{ font-size:clamp(2.2rem,5vw,3.2rem); color:var(--cream); line-height:1.2; }}
.ch-en {{ color:var(--muted); font-style:italic; font-size:1.15rem; }}
.ch-intro {{ margin-top:18px; color:var(--muted); font-size:1.1rem; }}
.card {{ display:grid; grid-template-columns:minmax(0,1.25fr) minmax(0,1fr); gap:0; background:var(--card); border:1px solid var(--line); border-radius:10px; overflow:hidden; margin:0 auto 34px; max-width:1100px; }}
.card:nth-child(even) .card-map {{ order:-1; }}
.card-text {{ padding:30px 32px; }}
.kicker {{ color:var(--gold); font-size:.95rem; letter-spacing:.06em; }}
.card h3 {{ font-size:2rem; color:var(--cream); line-height:1.25; margin:4px 0 14px; }}
.card p {{ font-size:1.08rem; }}
.card-map {{ min-height:380px; border-left:1px solid var(--line); }}
ol.rungs {{ margin:12px 0 12px 1.6em; }}
ol.rungs li {{ margin:2px 0; color:var(--muted); }}
ol.rungs .tl {{ font-size:1.3rem; color:var(--cream); margin-right:8px; }}
.say {{ margin-top:14px; padding:10px 16px; border-left:3px solid var(--gold); background:rgba(227,181,88,.06); border-radius:0 6px 6px 0; }}
.say .tl {{ display:block; font-size:1.6rem; color:#fff6e6; line-height:1.35; }}
.say .en {{ display:block; color:var(--muted); font-size:1rem; font-style:italic; }}
.peace {{ margin-top:14px; display:flex; flex-wrap:wrap; align-items:baseline; gap:4px 12px; padding:10px 16px; border:1px dashed var(--rose-dim); border-radius:8px; }}
.peace .lbl {{ font-size:.85rem; color:var(--rose); letter-spacing:.05em; width:100%; }}
.peace .tl {{ font-size:1.7rem; color:var(--rose); }}
.peace .en {{ color:var(--muted); }}
.rose {{ margin-top:16px; color:var(--cream); font-size:1.05rem; }}
.rose-mark {{ color:var(--rose); }}
.src {{ margin-top:14px; font-size:.88rem; color:var(--dim); line-height:1.5; }}
.src .vault {{ display:block; }}
.warn {{ font-size:.9rem; }}
.closing {{ text-align:center; padding:90px 20px 40px; max-width:900px; margin:0 auto; }}
.closing h2 {{ font-size:clamp(2.4rem,6vw,3.6rem); color:var(--rose); }}
.closing p {{ font-size:1.15rem; color:var(--muted); margin:18px auto; max-width:760px; }}
.closing .say {{ text-align:left; max-width:520px; margin:14px auto; }}
#m-closing {{ height:60vh; min-height:400px; margin:30px 0; border:1px solid var(--line); border-radius:10px; }}
.final {{ font-size:4rem; color:var(--gold); margin:20px 0 6px; }}
.works {{ max-width:900px; margin:60px auto; padding:0 20px 80px; }}
.works h2 {{ font-size:2rem; color:var(--gold); margin-bottom:10px; }}
.works .note {{ color:var(--dim); font-size:.95rem; margin-bottom:18px; }}
.wc h4 {{ color:var(--cream); margin-top:18px; font-size:1.1rem; }}
.wc p {{ color:var(--muted); font-size:.95rem; padding-left:1.4em; text-indent:-1.4em; margin:4px 0; }}
.leaflet-container {{ background:var(--sea); font-family:Georgia, serif; }}
.leaflet-tooltip.lbl {{ background:rgba(13,24,32,.9); color:var(--cream); border:1px solid var(--gold-dim); font-size:13px; padding:1px 7px; box-shadow:none; }}
.leaflet-tooltip.lbl.home {{ border-color:var(--rose); color:var(--rose); font-weight:700; }}
.leaflet-tooltip.lbl::before {{ display:none; }}
.leaflet-popup-content-wrapper, .leaflet-popup-tip {{ background:var(--card); color:var(--cream); border:1px solid var(--gold-dim); }}
.leaflet-popup-content {{ font-size:15px; line-height:1.5; }}
.leaflet-popup-content b {{ color:var(--gold); font-size:17px; }}
.dot {{ width:14px; height:14px; border-radius:50%; background:var(--gold); border:2px solid #fff3d6; box-shadow:0 0 10px rgba(227,181,88,.8); }}
.dot.home {{ width:20px; height:20px; background:var(--rose); box-shadow:0 0 16px rgba(228,138,156,.95); }}
.dot.small {{ width:10px; height:10px; }}
@media (max-width:820px) {{ .card {{ grid-template-columns:1fr; }} .card-map {{ order:-1; min-height:280px; border-left:none; border-bottom:1px solid var(--line); }} .card-text {{ padding:22px 18px; }} body {{ font-size:17px; }} }}
</style>
</head>
<body>
<header class="hero">
  <div class="bay tl" title="tahanan in Baybayin">ᜆᜑᜈᜈ᜔</div>
  <h1 class="tl">Diwa ng Tahanan</h1>
  <div class="sub">Mind of the Hearth · A StoryMap of a memory palace</div>
  <div class="tagline tl">Lahat ng daan ay pauwi kay Rose. <span class="warn" title="My own Tagalog, not yet checked by a speaker">⚠️</span></div>
  <div class="tagline-en">Every road leads home to Rose.</div>
  <div class="private">Private copy · names Rose and Belle · not for sharing</div>
</header>
<nav class="toc">{"" if INLINE else '<a href="index.html"><span class="num">⌂</span> App</a>'}<a href="#lambat"><span class="num">◆</span> Ang Lambat</a>{"".join(nav)}<a href="#balik"><span class="num">❀</span> Balik kay Rose</a><a href="#works"><span class="num">§</span> Sources</a></nav>

<div class="wrap intro" id="lambat">
  <p><b class="tl" style="font-size:1.5rem;color:var(--gold)">Ang Lambat</b> · <i>the net</i>. This is the memory palace of the vault as a map: 26 loci from Pasig to Washington, each with one image of Rose. Gold lines run home to Pasig, which is marked in rose. Click a place to see its Rose image.</p>
  <p>Everything here comes from the TAHANAN Vault notes, retold in plain words, and each card names its sources. A ⚠️ marks a fact the vault marks uncertain, or Tagalog I wrote myself that a speaker has not checked yet. The maps are built into the page from Natural Earth outlines, so they work with no internet and behind a VPN.</p>
</div>
<div id="main-map"></div>
<div class="map-tools"><button data-view="ph" class="on">Pilipinas</button><button data-view="home">Ang Puso (Pasig · Bulacan)</button><button data-view="us">Amerika</button><button data-view="world">Buong mundo</button></div>
<div class="chips" id="chips"></div>

{"".join(sections)}

<section class="closing" id="balik">
  <div class="ch-num">❀</div>
  <h2 class="tl">{CLOSING["tl"]}</h2>
  <div class="ch-en">{CLOSING["en"]}</div>
  <p>{CLOSING["body"]}</p>
  <div id="m-closing"></div>
  {say_html(CLOSING["say"])}
  <div class="final tl">{w}</div>
  <div class="ch-en">{g}</div>
</section>

<section class="works" id="works">
  <h2>Mga Pinagkunan · Sources</h2>
  <p class="note">These are the sources the vault notes cite. The card text is my own retelling. Facts marked ⚠️ come from general history rather than these sources, or the sources disagree. Built 2026-12-13 from the TAHANAN Vault.</p>
  {works}
</section>

{js_libs}
<script>
const LOCI = {json.dumps(loci, ensure_ascii=False)};
const MAPS = {json.dumps(maps, ensure_ascii=False)};
const HOME = [{P["Pasig"][0]}, {P["Pasig"][1]}];
const HI = new Set(['Pasig', 'Bulacan', 'Caloocan', 'Manila']);
const shiftGeo = (g) => ({{ type: 'FeatureCollection', features: g.features.map(f => ({{ type: 'Feature', properties: f.properties,
  geometry: {{ type: f.geometry.type, coordinates: JSON.parse(JSON.stringify(f.geometry.coordinates), (k, v) => (Array.isArray(v) && typeof v[0] === 'number') ? [v[0] + 360, v[1]] : v) }} }})) }});
let SHIFTED = null;
function base(map, pacific) {{
  const r = L.canvas({{ padding: 0.4 }});
  const style = (f) => {{
    const p = f.properties || {{}}, prov = !!p.country, hi = prov && HI.has(p.name);
    return {{ color: hi ? '#e48a9c' : (prov ? '#33464f' : '#3e515b'), weight: hi ? 1.4 : (prov ? .5 : .8), fillColor: hi ? '#3a2a33' : '#1d2a31', fillOpacity: 1 }};
  }};
  const sets = [window.STORY_WORLD, window.DIWA_GEO];
  if (pacific) {{ SHIFTED = SHIFTED || sets.map(shiftGeo); sets.push(...SHIFTED); }}
  sets.forEach(g => L.geoJSON(g, {{ renderer: r, interactive: false, style }}).addTo(map));
  map.attributionControl.setPrefix(false);
  map.attributionControl.addAttribution('Natural Earth · offline');
}}
// Pick the shorter way round: across the Pacific (shift the Americas by +360) or not.
function pacificWins(pts) {{
  const lons = pts.map(p => p[2]);
  const span = a => Math.max(...a) - Math.min(...a);
  return span(lons.map(l => l < -30 ? l + 360 : l)) < span(lons);
}}
const fix = (pac) => (lat, lon) => [lat, pac && lon < -30 ? lon + 360 : lon];
const icon = (cls) => L.divIcon({{ className: '', html: `<div class="dot ${{cls}}"></div>`, iconSize: [20, 20], iconAnchor: [10, 10] }});
function arc(a, b) {{ // gentle curve between two points
  const [y1, x1] = a, [y2, x2] = b, mx = (x1 + x2) / 2, my = (y1 + y2) / 2, dx = x2 - x1, dy = y2 - y1;
  const bend = Math.min(0.18, 6 / (Math.hypot(dx, dy) + 1) + 0.08);
  const cx = mx - dy * bend, cy = my + dx * bend, out = [];
  for (let t = 0; t <= 1.0001; t += 0.04) out.push([(1 - t) * (1 - t) * y1 + 2 * (1 - t) * t * cy + t * t * y2, (1 - t) * (1 - t) * x1 + 2 * (1 - t) * t * cx + t * t * x2]);
  return out;
}}

// MAIN MAP
const main = L.map('main-map', {{ zoomControl: false, worldCopyJump: false, minZoom: 2 }});
L.control.zoom({{ position: 'bottomright' }}).addTo(main);
base(main, true);
const F = fix(true), home = F(...HOME);
const VIEWS = {{ ph: [[4.5, 116], [21, 127.5]], home: [[14.45, 120.6], [15.0, 121.2]], us: [[18, 190], [60, 290]], world: [[-5, 100], [62, 295]] }};
const markers = {{}};
LOCI.forEach(l => {{
  const ll = F(l.lat, l.lon), isHome = l.name === 'Pasig';
  if (!isHome) L.polyline(arc(ll, home), {{ color: '#e3b558', weight: 1.2, opacity: .45, dashArray: '4 7', interactive: false }}).addTo(main);
  markers[l.name] = L.marker(ll, {{ icon: icon(isHome ? 'home' : ''), zIndexOffset: isHome ? 1000 : 0 }}).addTo(main)
    .bindPopup(`<b>${{l.name}}</b><br><i>${{l.theme}}</i><br>❀ ${{l.rose}}`)
    .bindTooltip(l.name, {{ direction: 'right', offset: [10, 0], className: 'lbl' + (isHome ? ' home' : '') }});
}});
main.fitBounds(VIEWS.ph);
document.querySelectorAll('.map-tools button').forEach(b => b.onclick = () => {{
  document.querySelectorAll('.map-tools button').forEach(x => x.classList.toggle('on', x === b));
  main.flyToBounds(VIEWS[b.dataset.view], {{ duration: 1.1 }});
}});
const chips = document.getElementById('chips');
LOCI.forEach(l => {{
  const c = document.createElement('button'); c.className = 'chip' + (l.name === 'Pasig' ? ' home' : ''); c.textContent = l.name;
  c.onclick = () => {{ const m = markers[l.name]; main.flyTo(m.getLatLng(), Math.max(main.getZoom(), 7), {{ duration: 1 }}); setTimeout(() => m.openPopup(), 1050); }};
  chips.appendChild(c);
}});

// SMALL MAPS: built when scrolled near, so the page stays light.
function buildMini(id) {{
  const pts = MAPS[id], el = document.getElementById(id);
  const pac = pacificWins(pts), f = fix(pac), closing = id === 'm-closing';
  const m = L.map(el, {{ zoomControl: closing, scrollWheelZoom: false, dragging: true, attributionControl: true, minZoom: 1 }});
  base(m, pac);
  const lls = pts.map(p => f(p[1], p[2]));
  if (closing) {{
    for (let i = 0; i < lls.length - 1; i++) L.polyline(arc(lls[i], lls[i + 1]), {{ color: '#e48a9c', weight: 1.6, opacity: .7, interactive: false }}).addTo(m);
  }} else if (lls.length > 1) {{
    for (let i = 1; i < lls.length; i++) L.polyline(arc(lls[0], lls[i]), {{ color: '#e3b558', weight: 1.5, opacity: .65, dashArray: '4 6', interactive: false }}).addTo(m);
  }}
  const seen = new Set();
  pts.forEach((p, i) => {{
    if (seen.has(p[0])) return; seen.add(p[0]);
    const isHome = p[0] === 'Pasig';
    L.marker(lls[i], {{ icon: icon(isHome ? 'home' : (closing ? 'small' : '')) }}).addTo(m)
      .bindTooltip(p[0], {{ permanent: !closing || isHome, direction: i % 2 ? 'left' : 'right', offset: [i % 2 ? -10 : 10, 0], className: 'lbl' + (isHome ? ' home' : '') }});
  }});
  if (lls.length === 1) m.setView(lls[0], 9);
  else m.fitBounds(L.latLngBounds(lls), {{ padding: [50, 50], maxZoom: 9 }});
}}
const io = new IntersectionObserver(es => es.forEach(e => {{ if (e.isIntersecting) {{ io.unobserve(e.target); buildMini(e.target.id); }} }}), {{ rootMargin: '400px' }});
Object.keys(MAPS).forEach(id => io.observe(document.getElementById(id)));
</script>
</body>
</html>
'''
if CHECK:
    cur = pathlib.Path(out).read_text(encoding="utf-8") if pathlib.Path(out).exists() else ""
    assert cur == page, f"{out} is out of date: run python3 tools/storymap/build_storymap.py"
    print(f"{pathlib.Path(out).name} is up to date")
else:
    pathlib.Path(out).write_text(page, encoding="utf-8")
    print(out, len(page), "bytes;", sum(len(c["cards"]) for c in CHAPTERS), "cards;", len(maps), "maps")
