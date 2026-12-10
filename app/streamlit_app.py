"""Diwa ng Tahanan: the Streamlit app - ENHANCED EDITION
streamlit run streamlit_app.py
Reads data/app_data.json and keeps your progress in progress.json.
"""
from __future__ import annotations
import datetime as dt
import json
import random
import re
from pathlib import Path
import streamlit as st
import streamlit.components.v1 as components
import build_data
import tahanan_codes as codes

HERE = Path(__file__).resolve().parent
DATA = HERE / "data" / "app_data.json"
PROGRESS = HERE / "progress.json"
INTERVALS = [0, 1, 2, 4, 8, 16]

st.set_page_config(page_title="Diwa ng Tahanan", page_icon="🔥", layout="wide")

_FONTS = HERE / "web" / "fonts" / "tahanan-fonts.css"
if _FONTS.exists():
    st.markdown(
        "<style>" + _FONTS.read_text(encoding="utf-8")
        + "\np,li,td,th,input,textarea,label,.stMarkdown,[data-testid='stMetricValue']{font-family:'Tahanan PH Scripts','Source Sans Pro',sans-serif}"
        + "\nh1,h2,h3{font-family:'Tahanan PH Scripts','Cormorant Garamond',Georgia,serif}"
        + "</style>",
        unsafe_allow_html=True,
    )

st.markdown(
    """<style>
.block-container{padding-top:2rem}
html{font-size:18px}
p,li,td,th,label,.stMarkdown{font-size:calc(1.08rem - 2pt);line-height:1.6}
p strong,li strong,td strong,p b,li b{font-size:calc(1em + 2pt)}
h1{font-size:calc(2.75rem - 2pt)!important}h2{font-size:calc(2.25rem - 2pt)!important}
h1,h2,h3{font-family:'Cormorant Garamond',Georgia,serif}
.rose-img{font-family:Georgia,serif;font-style:italic;color:#c0607a;font-size:1.1rem}
.prompt{font-family:Georgia,serif;font-size:2.1rem;text-align:center;padding:1.2rem 0}
.answer{font-size:1.2rem;text-align:center;color:#b08a3e}

/* UPGRADE 1: Color-coded exam prep */
.color-pill{display:inline-block;padding:3px 8px;border-radius:6px;font-weight:600;margin:2px}

/* UPGRADE 2: Palace staircase */
.locus-nav-title{font-family:'Cormorant Garamond',serif;font-size:1.2rem;color:#5a4f46;margin-bottom:12px;font-style:italic}
div[data-testid="stRadio"]>div{display:grid;grid-template-columns:repeat(auto-fill,minmax(140px,1fr));gap:12px;margin-bottom:24px}
div[data-testid="stRadio"]label{background:#ffffff;border:2px solid #e8d9a8;border-radius:12px;padding:16px 12px;text-align:center;cursor:pointer;transition:all 0.25s cubic-bezier(0.4,0,0.2,1);box-shadow:0 2px 4px rgba(0,0,0,0.03);font-family:'Source Sans 3',sans-serif;font-weight:600;color:#5a4f46}
div[data-testid="stRadio"]label:hover{border-color:#c0607a;transform:translateY(-3px);box-shadow:0 6px 12px rgba(192,96,122,0.15)}
div[data-testid="stRadio"]label[data-selected="true"]{background:linear-gradient(135deg,#fbe9ee 0%,#ffffff 100%);border-color:#c0607a;color:#c0607a;box-shadow:0 4px 16px rgba(192,96,122,0.25);transform:translateY(-2px)}
.locus-header{display:flex;align-items:center;gap:20px;background:linear-gradient(90deg,#fff 0%,#fbe9ee 100%);padding:24px;border-radius:16px;border-left:6px solid #c0607a;margin-bottom:20px;box-shadow:0 4px 12px rgba(0,0,0,0.04)}
.locus-number{font-family:'Cormorant Garamond',serif;font-size:3rem;font-weight:600;color:#c0607a;line-height:1}
.locus-info h2{font-family:'Cormorant Garamond',serif;font-size:2rem;margin:0;color:#2a2420}
.locus-theme{font-style:italic;color:#b08a3e;font-size:1.1rem;margin-top:4px}
.locus-summary{background:#fff;padding:16px 20px;border-radius:8px;border:1px dashed #d9cdb4;color:#5a4f46;margin-bottom:32px;line-height:1.6}
.staircase-title{font-family:'Cormorant Garamond',serif;font-size:1.4rem;color:#2a2420;margin-bottom:16px;border-bottom:2px solid #e8d9a8;padding-bottom:8px}
div[data-testid="stExpander"]{margin-bottom:12px;background:#ffffff;border-left:6px solid #c0607a;border-radius:0 12px 12px 0;box-shadow:0 2px 8px rgba(0,0,0,0.04);transition:all 0.3s cubic-bezier(0.4,0,0.2,1);overflow:hidden}
div[data-testid="stExpander"]:hover{box-shadow:0 6px 16px rgba(192,96,122,0.12);transform:translateX(4px)}
div[data-testid="stExpander"]:nth-of-type(1){margin-left:0%;border-left-color:#c0607a}
div[data-testid="stExpander"]:nth-of-type(2){margin-left:4%;border-left-color:#c8728a}
div[data-testid="stExpander"]:nth-of-type(3){margin-left:8%;border-left-color:#b08a3e}
div[data-testid="stExpander"]:nth-of-type(4){margin-left:12%;border-left-color:#c4a45e}
div[data-testid="stExpander"]:nth-of-type(5){margin-left:16%;border-left-color:#5c8c82}
div[data-testid="stExpander"]:nth-of-type(6){margin-left:20%;border-left-color:#75a399}
div[data-testid="stExpander"]:nth-of-type(7){margin-left:24%;border-left-color:#4a736a}
div[data-testid="stExpander"]summary{font-family:'Cormorant Garamond',serif;font-size:1.25rem;font-weight:600;color:#2a2420;padding:16px 20px;background:transparent}
div[data-testid="stExpander"]summary:hover{color:#c0607a}
.station-sentence{font-family:'Cormorant Garamond',serif;font-size:1.3rem;color:#c0607a;font-style:italic;background:#fbe9ee;padding:12px 16px;border-radius:8px;margin-top:8px;border-left:3px solid #c0607a}
</style>""",
    unsafe_allow_html=True,
)

# --- UPGRADE 1: Color palette for exam prep ---
COLORS = {
    "noun": "#8B5A2B",
    "verb": "#4A90E2",
    "descriptor": "#2C3E50",
    "linker": "#E67E22",
    "pronoun": "#2ECC71",
    "marker": "#F1C40F",
    "affix": "#9B59B6",
    "particle": "#E74C3C",
    "default": "#5a4f46",
}

def render_colorized_sentence(tl_words, en_text, baybayin_text):
    """Renders a beautiful, aligned, color-coded comparison row."""
    tl_html = ""
    for w in tl_words:
        word = w.get("word", "")
        role = w.get("role", "default").lower()
        color = COLORS.get(role, COLORS["default"])
        tl_html += f'<span class="color-pill" style="background-color:{color}15;color:{color};border:1px solid {color}40">{word}</span> '
    
    html_block = f"""
    <div style="background:#ffffff;border-left:4px solid #c0607a;border-radius:8px;padding:20px;margin:16px 0;box-shadow:0 4px 12px rgba(0,0,0,0.05)">
        <div style="display:grid;grid-template-columns:1fr 1fr;gap:24px;align-items:start">
            <div>
                <div style="font-size:0.75rem;text-transform:uppercase;letter-spacing:0.1em;color:#c0607a;margin-bottom:8px;font-weight:bold">Tagalog</div>
                <div style="font-family:'Cormorant Garamond',Georgia,serif;font-size:1.6rem;line-height:1.8">{tl_html}</div>
                <div style="font-family:'Tahanan PH Scripts',serif;font-size:1.3rem;color:#5c8c82;margin-top:12px;letter-spacing:0.05em">{baybayin_text}</div>
            </div>
            <div style="border-left:1px dashed #d9cdb4;padding-left:24px">
                <div style="font-size:0.75rem;text-transform:uppercase;letter-spacing:0.1em;color:#b08a3e;margin-bottom:8px;font-weight:bold">English</div>
                <div style="font-family:'Source Sans 3',system-ui,sans-serif;font-size:1.15rem;line-height:1.6;color:#5a4f46">{en_text}</div>
            </div>
        </div>
    </div>
    """
    st.markdown(html_block, unsafe_allow_html=True)

# --- DATA LOADING ---
def vault_mtime(vault: Path) -> float:
    try:
        return max(p.stat().st_mtime for p in vault.rglob("*.md"))
    except ValueError:
        return 0.0

@st.cache_data(show_spinner="Reading your vault…")
def load(stamp: float):
    if not DATA.exists() or DATA.stat().st_mtime < stamp:
        build_data.main(["--quiet"])
    return json.loads(DATA.read_text(encoding="utf-8"))

D = load(vault_mtime(build_data.DEFAULT_VAULT))

def load_progress():
    try:
        p = json.loads(PROGRESS.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        p = {}
    p.setdefault("drill", {})
    p.setdefault("exercises", {})
    p.setdefault("log", [])
    return p

def save_progress(p):
    PROGRESS.write_text(json.dumps(p, ensure_ascii=False, indent=1), encoding="utf-8")

if "P" not in st.session_state:
    st.session_state.P = load_progress()
P = st.session_state.P

today = dt.date.today().isoformat()

def log_today(kind):
    e = next((x for x in P["log"] if x["date"] == today), None)
    if not e:
        e = {"date": today, "reviews": 0, "correct": 0, "exercises": 0}
        P["log"].append(e)
    e[kind] = e.get(kind, 0) + 1

def card(s):
    return P["drill"].get(s["key"], {"box": 0, "due": ""})

NEW_CAPS = [5, 10, 15, 20, 30, 0]

def new_cap():
    return P.get("settings", {}).get("newPerDay", 10)

def new_today():
    return sum(1 for c in P["drill"].values() if c.get("first") == today)

def fresh_order(s):
    try:
        lvl = int(s.get("level") or 2)
    except ValueError:
        lvl = 2
    return (0 if s.get("rose") else 1, lvl, len(s["tl"].split()), s["key"])

def today_queue(pool):
    reviews = [s for s in pool if card(s).get("seen") and is_due(s)]
    fresh = sorted((s for s in pool if not card(s).get("seen")), key=fresh_order)
    cap = new_cap()
    left = max(0, cap - new_today()) if cap else len(fresh)
    return reviews, fresh[:left], len(fresh)

def is_due(s):
    c = card(s)
    return not c.get("due") or c["due"] <= today

def md_clean(md: str) -> str:
    md = re.sub(r"\[\[([^]|]+)\|([^\]]+)\]\]", r"\2", md)
    md = re.sub(r"\[\[([^\]]+)\]\]", r"\1", md)
    md = re.sub(r"^>\s*!\[(\w+)\][-+]?\s*", r"> **\1** · ", md, flags=re.M)
    return md

NOTES = {}
for kind in ("grammar", "words", "loci", "people", "guides", "chains", "bridges"):
    for x in D.get(kind, []):
        NOTES[x["name"]] = (kind, x)

# --- SIDEBAR ---
c = D["meta"]["counts"]
st.sidebar.title("Diwa ng Tahanan")
st.sidebar.caption("Mind of the Hearth · Kapayapaan")

page = st.sidebar.radio(
    "Go to",
    ["🌟 Talaan · dashboard", "Tahanan · palace", "Pagsasanay · drill", "Hurno · verb forge", "Tinig · listen", "Aral · study guides", "Exercises",
     "Mga Peg · major system", "Baybayin", "Pugad at Mapa · nest and map", "Parirala · phrases", "Kultura · culture", "Rehiyon · regional words",
     "Balarila · grammar", "Salita · words", "Rose check"],
)

_r, _f, _w = today_queue(D["sentences"])
st.sidebar.metric("For today", len(_r) + len(_f), help="Reviews due plus today's new cards")
st.sidebar.caption(f"Built {D['meta']['built']} from {D['meta']['vault']} · {c['notes']} notes")

if st.sidebar.button("Rebuild from the vault now"):
    build_data.main(["--quiet"])
    st.cache_data.clear()
    st.rerun()

up = st.sidebar.file_uploader("Import progress.json from the browser app", type="json")
if up is not None and st.sidebar.button("Use this progress"):
    st.session_state.P = json.loads(up.read())
    save_progress(st.session_state.P)
    st.rerun()

st.sidebar.download_button("Export progress.json", json.dumps(P, ensure_ascii=False, indent=1), "progress.json")

# --- UPGRADE 4: DASHBOARD ---
def page_dashboard():
    st.caption("TALAAN · DASHBOARD")
    st.title("Mga ilaw na nakasindí · Lanterns lit")
    st.write("Your palace glows brighter with every sentence you practise. Lanterns never go out.")
    
    by_note = {x["note"]: x["key"] for x in D["sentences"]}
    loci_progress = []
    
    for L in D["loci"]:
        stations = L.get("stations", [])
        lit = 0
        for stn in stations:
            sent_note = (stn.get("links") or {}).get("sentence")
            if sent_note:
                key = by_note.get(sent_note)
                if key and (P.get("drill", {}).get(key, {}) or {}).get("seen"):
                    lit += 1
        
        loci_progress.append({
            "name": L["name"],
            "theme": L.get("theme", "") or "theme open",
            "lit": lit,
            "total": len(stations),
            "home": L["name"] == D["rose"]["home"],
            "baybayin": L.get("baybayin", "")
        })
    
    total_lit = sum(l["lit"] for l in loci_progress)
    total_stations = sum(l["total"] for l in loci_progress)
    complete_loci = sum(1 for l in loci_progress if l["lit"] == l["total"] and l["total"] > 0)
    
    cols = st.columns(4)
    cols[0].metric("🏮 Lanterns lit", f"{total_lit}/{total_stations}")
    cols[1].metric("✨ Loci complete", f"{complete_loci}/{len(loci_progress)}")
    cols[2].metric("📍 Total loci", len(loci_progress))
    cols[3].metric("📈 Progress", f"{round(100*total_lit/total_stations) if total_stations else 0}%")
    
    log = P.get("log", [])
    days = []
    for i in range(13, -1, -1):
        d = (dt.date.today() - dt.timedelta(days=i)).isoformat()
        entry = next((e for e in log if e["date"] == d), {"date": d, "reviews": 0, "correct": 0})
        days.append({
            "date": d,
            "day": dt.date.fromisoformat(d).strftime("%a"),
            "reviews": entry.get("reviews", 0),
            "correct": entry.get("correct", 0)
        })
    
    font_css = ""
    if _FONTS.exists():
        font_css = _FONTS.read_text(encoding="utf-8")
    
    html_content = f"""
    <style>
        {font_css}
        .dash-wrap{{background:radial-gradient(ellipse at center,#1a1410 0%,#0a0806 100%);border-radius:20px;padding:40px 20px;position:relative;overflow:hidden;min-height:600px;font-family:'Source Sans 3',system-ui,sans-serif}}
        .dash-wrap::before{{content:'';position:absolute;inset:0;background:radial-gradient(circle at 30% 20%,rgba(192,96,122,0.08) 0%,transparent 50%),radial-gradient(circle at 70% 80%,rgba(176,138,62,0.08) 0%,transparent 50%);pointer-events:none}}
        .palace-ring{{position:relative;width:100%;max-width:700px;aspect-ratio:1;margin:0 auto}}
        .rose-center{{position:absolute;top:50%;left:50%;transform:translate(-50%,-50%);width:120px;height:120px;background:radial-gradient(circle,#c0607a 0%,#8a3a52 100%);border-radius:50%;display:flex;flex-direction:column;align-items:center;justify-content:center;color:#fff;font-family:'Cormorant Garamond',Georgia,serif;font-size:1.4rem;box-shadow:0 0 60px rgba(192,96,122,0.6),0 0 120px rgba(192,96,122,0.3);animation:rose-pulse 4s infinite alternate;z-index:10}}
        @keyframes rose-pulse{{0%{{box-shadow:0 0 60px rgba(192,96,122,0.6),0 0 120px rgba(192,96,122,0.3)}}100%{{box-shadow:0 0 80px rgba(192,96,122,0.8),0 0 160px rgba(192,96,122,0.4)}}}}
        .rose-center .rose-icon{{font-size:2.5rem;margin-bottom:4px}}
        .locus-orb{{position:absolute;top:50%;left:50%;width:80px;height:80px;margin:-40px 0 0 -40px;cursor:pointer;transition:transform 0.3s ease}}
        .locus-orb:hover{{transform:scale(1.15);z-index:5}}
        .locus-glow{{position:absolute;inset:-20px;border-radius:50%;background:radial-gradient(circle,rgba(176,138,62,0.8) 0%,rgba(176,138,62,0.3) 40%,transparent 70%);animation:orb-pulse 3s infinite alternate;opacity:var(--glow,0.3)}}
        .locus-orb.home .locus-glow{{background:radial-gradient(circle,rgba(192,96,122,0.9) 0%,rgba(192,96,122,0.4) 40%,transparent 70%)}}
        @keyframes orb-pulse{{0%{{transform:scale(0.95);opacity:calc(var(--glow,0.3)*0.8)}}100%{{transform:scale(1.05);opacity:var(--glow,0.3)}}}}
        .locus-core{{position:absolute;inset:0;border-radius:50%;background:radial-gradient(circle at 30% 30%,#3d2e24 0%,#1a120c 100%);border:2px solid #5a4535;display:flex;flex-direction:column;align-items:center;justify-content:center;color:#e8d9a8;font-family:'Source Sans 3',sans-serif;transition:all 0.3s ease}}
        .locus-orb:hover .locus-core{{border-color:#b08a3e;background:radial-gradient(circle at 30% 30%,#4a3a2e 0%,#2a1e14 100%)}}
        .locus-orb.home .locus-core{{border-color:#c0607a;background:radial-gradient(circle at 30% 30%,#4a2a35 0%,#2a141c 100%)}}
        .locus-name{{font-size:0.7rem;font-weight:600;text-align:center;line-height:1.1;padding:0 4px}}
        .locus-count{{font-size:0.65rem;color:#b08a3e;margin-top:2px}}
        .locus-orb.home .locus-count{{color:#f3d3da}}
        .rhythm-section{{margin-top:40px;padding:20px;background:rgba(255,255,255,0.03);border-radius:12px}}
        .rhythm-title{{color:#e8d9a8;font-family:'Cormorant Garamond',serif;font-size:1.3rem;margin-bottom:16px;text-align:center}}
        .rhythm-chart{{display:flex;align-items:flex-end;gap:6px;height:120px;padding:20px 10px}}
        .rhythm-bar{{flex:1;background:linear-gradient(to top,#b08a3e 0%,#e8d9a8 100%);border-radius:4px 4px 0 0;position:relative;min-height:4px;transition:all 0.3s ease;cursor:pointer}}
        .rhythm-bar:hover{{background:linear-gradient(to top,#c0607a 0%,#f3d3da 100%);transform:scaleY(1.05)}}
        .rhythm-bar .bar-label{{position:absolute;bottom:-20px;left:50%;transform:translateX(-50%);font-size:0.65rem;color:#a89a8c}}
        .rhythm-bar .bar-value{{position:absolute;top:-18px;left:50%;transform:translateX(-50%);font-size:0.7rem;color:#e8d9a8;opacity:0;transition:opacity 0.2s;white-space:nowrap}}
        .rhythm-bar:hover .bar-value{{opacity:1}}
        @media(max-width:768px){{.palace-ring{{max-width:100%}}.locus-orb{{width:60px;height:60px;margin:-30px 0 0 -30px}}.locus-name{{font-size:0.6rem}}.locus-count{{font-size:0.55rem}}.rose-center{{width:90px;height:90px;font-size:1.1rem}}.rose-center .rose-icon{{font-size:2rem}}}}
    </style>
    <div class="dash-wrap">
        <div class="palace-ring" id="ring"></div>
        <div class="rhythm-section">
            <div class="rhythm-title">Your rhythm · last 14 nights</div>
            <div class="rhythm-chart" id="rhythm"></div>
        </div>
    </div>
    <script>
        const LOCI={json.dumps(loci_progress)};
        const DAYS={json.dumps(days)};
        const ring=document.getElementById('ring');
        const step=360/LOCI.length;
        const radius=42;
        LOCI.forEach((loc,i)=>{{
            const angle=i*step-90;
            const rad=angle*Math.PI/180;
            const x=50+radius*Math.cos(rad);
            const y=50+radius*Math.sin(rad);
            const progress=loc.total>0?loc.lit/loc.total:0;
            const orb=document.createElement('div');
            orb.className='locus-orb'+(loc.home?' home':'');
            orb.style.left=x+'%';
            orb.style.top=y+'%';
            orb.style.setProperty('--glow',Math.max(0.2,progress));
            orb.title=`${{loc.name}} · ${{loc.lit}}/${{loc.total}}`;
            orb.innerHTML=`<div class="locus-glow"></div><div class="locus-core"><div class="locus-name">${{loc.name}}</div><div class="locus-count">${{loc.lit}}/${{loc.total}}</div></div>`;
            orb.addEventListener('click',()=>{{alert(`${{loc.name}} ${{loc.baybayin}}\\n${{loc.theme}}\\n${{loc.lit}}/${{loc.total}} lanterns lit\\n\\nGo to Tahanan · palace to walk this locus.`)}});
            ring.appendChild(orb);
        }});
        const rose=document.createElement('div');
        rose.className='rose-center';
        rose.innerHTML='<div class="rose-icon">🌹</div><div>Rose</div>';
        ring.appendChild(rose);
        const rhythm=document.getElementById('rhythm');
        const maxReviews=Math.max(1,...DAYS.map(d=>d.reviews));
        DAYS.forEach(d=>{{
            const bar=document.createElement('div');
            bar.className='rhythm-bar';
            const height=(d.reviews/maxReviews)*100;
            bar.style.height=height+'%';
            bar.innerHTML=`<div class="bar-value">${{d.reviews}} reviews</div><div class="bar-label">${{d.day}}</div>`;
            bar.title=`${{d.date}}: ${{d.reviews}} reviews, ${{d.correct}} correct`;
            rhythm.appendChild(bar);
        }});
    </script>
    """
    
    components.html(html_content, height=750, scrolling=False)
    
    st.markdown("---")
    st.subheader("🌙 Tonight's walk")
    
    suggestions = sorted(
        [l for l in loci_progress if l["lit"] < l["total"]],
        key=lambda x: (x["total"] - x["lit"]),
        reverse=True
    )[:3]
    
    if suggestions:
        for s in suggestions:
            progress_pct = round(100 * s["lit"] / s["total"]) if s["total"] > 0 else 0
            st.markdown(f"""
            <div style="background:linear-gradient(90deg,#1a1410 0%,#2a1e14 100%);border-left:4px solid {'#c0607a' if s['home'] else '#b08a3e'};padding:16px 20px;border-radius:8px;margin-bottom:12px">
                <div style="font-family:'Cormorant Garamond',serif;font-size:1.4rem;color:#e8d9a8;margin-bottom:4px">{s['name']} {s['baybayin']}</div>
                <div style="color:#a89a8c;font-size:0.9rem;margin-bottom:8px"><em>{s['theme']}</em></div>
                <div style="display:flex;align-items:center;gap:12px">
                    <div style="flex:1;height:8px;background:#3d2e24;border-radius:4px;overflow:hidden">
                        <div style="width:{progress_pct}%;height:100%;background:linear-gradient(90deg,#b08a3e 0%,#e8d9a8 100%)"></div>
                    </div>
                    <div style="color:#e8d9a8;font-size:0.9rem;font-weight:600">{s['lit']}/{s['total']} · {progress_pct}%</div>
                </div>
            </div>
            """, unsafe_allow_html=True)
    else:
        st.success("✨ All lanterns are lit! Walk the palace again to keep them burning bright.")
    
    st.markdown("---")
    col1, col2, col3 = st.columns(3)
    with col1:
        if st.button("🏮 Walk a locus", use_container_width=True):
            st.session_state["page"] = "Tahanan · palace"
            st.rerun()
    with col2:
        if st.button("📚 Start drill", use_container_width=True):
            st.session_state["page"] = "Pagsasanay · drill"
            st.rerun()
    with col3:
        if st.button("🔥 Forge verbs", use_container_width=True):
            st.session_state["page"] = "Hurno · verb forge"
            st.rerun()

# --- UPGRADE 2: PALACE WITH STAIRCASE ---
def page_palace():
    st.caption("MIND OF THE HEARTH")
    st.title("Every road returns to Rose")
    
    loci = D.get("loci", [])
    if not loci:
        st.info("No loci yet.")
        return

    st.markdown('<div class="locus-nav-title">Choose your locus to walk</div>', unsafe_allow_html=True)
    idx = st.radio(
        "Locus", 
        range(len(loci)), 
        format_func=lambda i: f"{loci[i]['name']}",
        label_visibility="collapsed",
        horizontal=False
    )
    
    L = loci[idx]
    
    st.markdown(f"""
    <div class="locus-header">
        <div class="locus-number">{idx + 1}</div>
        <div class="locus-info">
            <h2>{L.get('name', '')}</h2>
            <div class="locus-theme">{L.get('theme', '')}</div>
        </div>
    </div>
    """, unsafe_allow_html=True)
    
    if L.get("summary"):
        st.markdown(f'<div class="locus-summary">{L["summary"]}</div>', unsafe_allow_html=True)

    st.markdown('<div class="staircase-title">The Seven Stairs</div>', unsafe_allow_html=True)
    
    stairs = L.get("stations", [])
    for i, s in enumerate(stairs):
        stair_label = f"{'I II III IV V VI VII'.split()[i]} · {s.get('name','')}"
        
        with st.expander(stair_label, expanded=False):
            c1, c2 = st.columns([1, 2])
            with c1:
                if s.get("statue"): st.markdown(f"**Statue**\n{s['statue']}")
                if s.get("action"): st.markdown(f"**Action**\n{s['action']}")
                if s.get("peg"): st.markdown(f"**Peg**\n{s['peg']}")
                if s.get("sounds"): st.markdown(f"**Sounds**\n{s['sounds']}")
            with c2:
                if s.get("item") or s.get("meaning"):
                    st.markdown(f"**Item & Meaning**\n*{s.get('item','')}* — {s.get('meaning','')}")
                if s.get("sentence"):
                    st.markdown(f'<div class="station-sentence">{s["sentence"]}</div>', unsafe_allow_html=True)
                if s.get("image"):
                    st.markdown(f"*Image prompt: {s['image']}*")

# --- UPGRADE 3: ANIMATED VERB FORGE ---
def page_forge():
    st.caption("HURNO NG PANDIWA · VERB FORGE")
    st.title("Every form of a root, in one grid")
    st.write("The affix chooses the focus (who or what is the topic); the repeated first syllable marks the aspect.")
    
    verbs = [w for w in D["words"] if w.get("forms")]
    if not verbs:
        st.info("No verb notes with a Forms table yet.")
        return
    
    names = [w["name"] for w in verbs]
    pick = st.selectbox("Root", names, index=names.index("kain") if "kain" in names else 0,
                        format_func=lambda n: f"{n} · {next(w['en'] for w in verbs if w['name'] == n)}")
    
    w = next(x for x in verbs if x["name"] == pick)
    focuses = list(w["forms"].keys())
    aspects = ["Completed", "Incompleted", "Contemplated"]
    
    col1, col2 = st.columns(2)
    with col1:
        focus_idx = st.selectbox("Pokus (Focus)", range(len(focuses)), 
                                 format_func=lambda i: focuses[i], key=f"foc-{pick}")
    with col2:
        aspect_idx = st.selectbox("Aspekto (Aspect)", range(len(aspects)), 
                                  format_func=lambda i: aspects[i], key=f"asp-{pick}")
    
    current_focus = focuses[focus_idx]
    current_aspect = aspects[aspect_idx]
    forged_word = w["forms"][current_focus][aspect_idx]
    forged_bb = codes.baybayin(forged_word)
    root_bb = codes.baybayin(w["tl"])
    
    font_css = ""
    if _FONTS.exists():
        font_css = _FONTS.read_text(encoding="utf-8")
    
    forge_data = {
        "root": w["tl"],
        "root_bb": root_bb,
        "focuses": focuses,
        "aspects": aspects,
        "forms": w["forms"],
        "active_focus": focus_idx,
        "active_aspect": aspect_idx,
        "forged": forged_word,
        "forged_bb": forged_bb
    }
    
    html_content = f"""
    <style>
        {font_css}
        .forge-wrap{{font-family:'Source Sans 3',system-ui,sans-serif;background:radial-gradient(circle at center,#2a201a 0%,#140f0c 100%);border-radius:20px;padding:30px;display:flex;flex-direction:column;align-items:center;box-shadow:inset 0 0 40px rgba(0,0,0,0.6),0 10px 30px rgba(0,0,0,0.3);border:1px solid #3d2e24;position:relative;overflow:hidden}}
        .forge-wrap::before{{content:'';position:absolute;top:50%;left:50%;width:300px;height:300px;background:radial-gradient(circle,rgba(192,96,122,0.15) 0%,transparent 70%);transform:translate(-50%,-50%);pointer-events:none;animation:pulse-ember 4s infinite alternate}}
        @keyframes pulse-ember{{0%{{opacity:0.5;transform:translate(-50%,-50%) scale(0.9)}}100%{{opacity:1;transform:translate(-50%,-50%) scale(1.1)}}}}
        .wheels-container{{display:flex;gap:40px;margin:20px 0;z-index:2;flex-wrap:wrap;justify-content:center}}
        .wheel-group{{display:flex;flex-direction:column;align-items:center}}
        .wheel-label{{color:#e8d9a8;font-family:'Cormorant Garamond',serif;font-size:1.2rem;letter-spacing:0.1em;text-transform:uppercase;margin-bottom:15px;text-shadow:0 2px 4px rgba(0,0,0,0.8)}}
        .wheel-svg{{width:260px;height:260px;filter:drop-shadow(0 8px 16px rgba(0,0,0,0.5))}}
        .wheel-spin{{transition:transform 0.8s cubic-bezier(0.34,1.56,0.64,1);transform-origin:130px 130px}}
        .slice{{fill:#2c221a;stroke:#5a4535;stroke-width:2;transition:fill 0.3s ease}}
        .slice.active{{fill:#4a2a2a;stroke:#c0607a;stroke-width:3;filter:url(#glow)}}
        .slice-text{{fill:#a89a8c;font-size:14px;font-weight:600;text-anchor:middle;dominant-baseline:middle;pointer-events:none;transition:fill 0.3s ease}}
        .slice-text.active{{fill:#f3d3da;font-size:15px}}
        .pointer{{fill:#b08a3e;filter:drop-shadow(0 2px 4px rgba(0,0,0,0.8))}}
        .center-cap{{fill:#1a120c;stroke:#b08a3e;stroke-width:4}}
        .anvil{{margin-top:20px;text-align:center;z-index:2;min-height:120px;display:flex;flex-direction:column;justify-content:center}}
        .forged-word{{font-family:'Cormorant Garamond',serif;font-size:3.5rem;font-weight:600;color:#fff;text-shadow:0 0 20px rgba(192,96,122,0.8),0 0 40px rgba(176,138,62,0.6);margin:0;animation:strike 0.6s ease-out}}
        .forged-bb{{font-family:'Tahanan PH Scripts',serif;font-size:2.2rem;color:#e8d9a8;margin-top:8px;letter-spacing:0.1em;animation:strike 0.6s ease-out 0.1s backwards}}
        @keyframes strike{{0%{{opacity:0;transform:scale(1.5) translateY(-20px);filter:blur(10px)}}50%{{opacity:1;transform:scale(0.95) translateY(5px);filter:blur(0)}}100%{{transform:scale(1) translateY(0)}}}}
    </style>
    <div class="forge-wrap">
        <div class="wheels-container">
            <div class="wheel-group">
                <div class="wheel-label">Pokus · Focus</div>
                <svg class="wheel-svg" viewBox="0 0 260 260" id="focus-wheel">
                    <defs>
                        <filter id="glow" x="-20%" y="-20%" width="140%" height="140%">
                            <feGaussianBlur stdDeviation="4" result="blur" />
                            <feComposite in="SourceGraphic" in2="blur" operator="over" />
                        </filter>
                    </defs>
                    <polygon class="pointer" points="130,15 120,35 140,35" />
                    <g class="wheel-spin" id="focus-spin"></g>
                    <circle class="center-cap" cx="130" cy="130" r="35" />
                    <text x="130" y="125" fill="#e8d9a8" font-size="12" text-anchor="middle" font-family="sans-serif">ROOT</text>
                    <text x="130" y="145" fill="#c0607a" font-size="18" font-weight="bold" text-anchor="middle" font-family="'Cormorant Garamond',serif">{w["tl"]}</text>
                </svg>
            </div>
            <div class="wheel-group">
                <div class="wheel-label">Aspekto · Aspect</div>
                <svg class="wheel-svg" viewBox="0 0 260 260" id="aspect-wheel">
                    <polygon class="pointer" points="130,15 120,35 140,35" />
                    <g class="wheel-spin" id="aspect-spin"></g>
                    <circle class="center-cap" cx="130" cy="130" r="35" />
                    <text x="130" y="135" fill="#b08a3e" font-size="14" font-weight="bold" text-anchor="middle" font-family="sans-serif">FORGE</text>
                </svg>
            </div>
        </div>
        <div class="anvil">
            <h1 class="forged-word" id="out-word">{forged_word}</h1>
            <div class="forged-bb" id="out-bb">{forged_bb}</div>
        </div>
    </div>
    <script>
        const DATA={json.dumps(forge_data)};
        const CX=130,CY=130,R=110;
        function buildWheel(svgGroupId,items,activeIdx,rotationOffset){{
            const g=document.getElementById(svgGroupId);
            g.innerHTML='';
            const step=360/items.length;
            items.forEach((item,i)=>{{
                const startAngle=i*step-90;
                const endAngle=startAngle+step;
                const startRad=Math.PI/180*startAngle;
                const endRad=Math.PI/180*endAngle;
                const x1=CX+R*Math.cos(startRad);
                const y1=CY+R*Math.sin(startRad);
                const x2=CX+R*Math.cos(endRad);
                const y2=CY+R*Math.sin(endRad);
                const largeArc=step>180?1:0;
                const pathD=`M ${{CX}} ${{CY}} L ${{x1}} ${{y1}} A ${{R}} ${{R}} 0 ${{largeArc}} 1 ${{x2}} ${{y2}} Z`;
                const path=document.createElementNS("http://www.w3.org/2000/svg","path");
                path.setAttribute("d",pathD);
                path.setAttribute("class","slice"+(i===activeIdx?" active":""));
                g.appendChild(path);
                const midAngle=startAngle+step/2;
                const midRad=Math.PI/180*midAngle;
                const tx=CX+(R*0.65)*Math.cos(midRad);
                const ty=CY+(R*0.65)*Math.sin(midRad);
                const text=document.createElementNS("http://www.w3.org/2000/svg","text");
                text.setAttribute("x",tx);
                text.setAttribute("y",ty);
                text.setAttribute("class","slice-text"+(i===activeIdx?" active":""));
                text.setAttribute("transform",`rotate(${{midAngle+90}},${{tx}},${{ty}})`);
                text.textContent=item;
                g.appendChild(text);
            }});
            const targetAngle=-(activeIdx*step);
            g.style.transform=`rotate(${{targetAngle+rotationOffset}}deg)`;
        }}
        buildWheel("focus-spin",DATA.focuses,DATA.active_focus,0);
        buildWheel("aspect-spin",DATA.aspects,DATA.active_aspect,0);
    </script>
    """
    
    components.html(html_content, height=520, scrolling=False)
    
    st.markdown("---")
    quiz = st.toggle("Quiz me (hide the forms)", key=f"fq-{pick}")
    
    if not quiz:
        st.caption(f"Currently forging: **{current_focus}** × **{current_aspect}**")
    else:
        with st.form(f"forge-{pick}"):
            answers = {}
            for focus, forms in w["forms"].items():
                cols = st.columns(4)
                cols[0].markdown(f"**{focus}**")
                for j, (a, f) in enumerate(zip(aspects, forms)):
                    answers[(focus, j)] = (cols[j + 1].text_input(a, key=f"fi-{pick}-{focus}-{j}"), f)
            
            if st.form_submit_button("Check"):
                ok = sum(1 for v, f in answers.values() if _norm(v) == _norm(f))
                st.write(f"{ok} of {len(answers)} right " + (" · Magaling!" if ok == len(answers) else ""))
                for (focus, j), (v, f) in answers.items():
                    if _norm(v) != _norm(f):
                        st.caption(f"{focus} · {aspects[j]}: {f}")
                if ok == len(answers):
                    log_today("correct")
                    save_progress(P)
    
    ex = [x for x in D["sentences"] if any(pick in (sw.get("links") or []) for sw in x.get("words") or [])][:6]
    if ex:
        st.subheader("In your sentences")
        st.write("\n".join(f"- {x['tl']} ·  {x['en']}" for x in ex))

# --- UPGRADE 1: DRILL WITH COLOR-CODED VIEW ---
def page_drill():
    st.caption("PAGSASANAY · DRILL")
    st.title("Say it, then check it")
    
    PEACE_RE = re.compile(r"kapayapaan|payapa|malasakit|kapwa|pag-ibig|mahal", re.I)
    
    def drill_cards():
        phrases, seen = [], set()
        for ps in D.get("phrases", []):
            for ph in ps["phrases"]:
                k = "ph:" + ph["tl"].strip().lower()
                if ph["en"] and k not in seen:
                    seen.add(k)
                    phrases.append({"key": k, "tl": ph["tl"], "en": ph["en"], "rules": [ps["name"]], "locus": ps["locus"],
                                   "rose": bool(re.search(r"\bRose\b", ph["tl"])), "peace": bool(PEACE_RE.search(ph["tl"]))})
        
        words = [{"key": "w:" + w["name"], "tl": w["tl"], "en": w["en"], "rules": [w["cat"]] if w["cat"] else [], "locus": "",
                 "rose": False, "peace": bool(PEACE_RE.search(w["tl"]))} for w in D["words"] if w["en"]]
        
        return {"Sentences": D["sentences"], "Phrases": phrases, "Words": words,
                "Everything": D["sentences"] + phrases + words}
    
    decks = drill_cards()
    src = st.radio("Drill", list(decks), horizontal=True, format_func=lambda k: f"{k} ({len(decks[k])})")
    cards = decks[src]
    
    rules = sorted({r for s in cards for r in s["rules"]})
    a, b, cc, d = st.columns(4)
    rule = a.selectbox("Rule", ["All"] + rules)
    locus = b.selectbox("Locus", ["All"] + [L["name"] for L in D["loci"]])
    mode = cc.selectbox("Direction", ["Tagalog → English", "English → Tagalog"])
    with d:
        only_rose = st.checkbox("with Rose")
        only_peace = st.checkbox("peace words")
        everything = st.checkbox("include not-yet-due")
        cap = st.selectbox("New cards a day", NEW_CAPS, index=NEW_CAPS.index(new_cap()) if new_cap() in NEW_CAPS else 1,
                          format_func=lambda n: str(n) if n else "no limit")
    
    if cap != new_cap():
        P.setdefault("settings", {})["newPerDay"] = cap
        save_progress(P)
    
    pool = [s for s in cards if s["en"]
            and (rule == "All" or rule in s["rules"]) and (locus == "All" or s["locus"] == locus)
            and (not only_rose or s["rose"]) and (not only_peace or s["peace"])]
    
    reviews, fresh, waiting = today_queue(pool)
    queue = pool[:] if everything else reviews + fresh
    
    sig = (src, rule, locus, only_rose, only_peace, everything, cap)
    if st.session_state.get("drill_sig") != sig:
        if everything:
            random.shuffle(queue)
            queue.sort(key=lambda s: card(s).get("box", 0))
        else:
            random.shuffle(reviews)
            reviews.sort(key=lambda s: card(s).get("box", 0))
            queue = reviews + fresh
        st.session_state.update(drill_sig=sig, drill_q=[s["key"] for s in queue], drill_i=0, shown=False, right=0)
    
    keys = st.session_state.drill_q
    by_key = {s["key"]: s for s in cards}
    i = st.session_state.drill_i
    
    st.caption(f"{len(queue)} for today of {len(pool)} in this set · today: {new_today()} of "
              f"{cap or 'unlimited'} new cards started · {len(reviews)} reviews due")
    
    if i >= len(keys):
        st.success(f"Tapos na! {st.session_state.right} right. Rose would be proud." if keys else
                  "Tapos na for today: today's new cards are started and nothing else is due. "
                  "Come back tomorrow, or raise "New cards a day"." if waiting and not everything else
                  "Nothing due here. Tick "include not-yet-due" to practise anyway.")
        if keys and st.button("Go again"):
            st.session_state.drill_sig = None
            st.rerun()
        return
    
    s = by_key[keys[i]]
    front, back = (s["tl"], s["en"]) if mode.startswith("Tagalog") else (s["en"], s["tl"])
    
    st.caption(f"{i + 1} / {len(keys)} · box {card(s).get('box') or 'new'}")
    st.markdown(f'<div class="prompt">{front}</div>', unsafe_allow_html=True)
    
    tags = s["rules"] + ([s["locus"]] if s["locus"] else []) + (["Rose"] if s["rose"] else []) + (["kapayapaan"] if s["peace"] else [])
    st.caption(" · ".join(tags) + (" ⚠️ check with a teacher" if s.get("unsure") else ""))
    
    if not st.session_state.shown:
        if st.button("Show", type="primary"):
            st.session_state.shown = True
            st.rerun()
        return
    
    # UPGRADE 1: Color-coded view
    if s.get("words"):
        baybayin_text = codes.baybayin(s["tl"]) if mode.startswith("Tagalog") else codes.baybayin(s["en"])
        render_colorized_sentence(s["words"], back, baybayin_text)
    else:
        st.markdown(f'<div class="answer">{back}</div>', unsafe_allow_html=True)
        baybayin_text = codes.baybayin(s["tl"]) if mode.startswith("Tagalog") else codes.baybayin(s["en"])
        st.markdown(f'<div style="text-align:center;font-family:\'Tahanan PH Scripts\',serif;font-size:1.3rem;color:#5c8c82;margin-top:8px">{baybayin_text}</div>', unsafe_allow_html=True)
    
    g0, g1, g2 = st.columns(3)
    grade = None
    if g0.button("Again"):
        grade = 0
    if g1.button("Good"):
        grade = 1
    if g2.button("Easy"):
        grade = 2
    
    if grade is not None:
        old = card(s)
        box = 1 if grade == 0 else min(5, old.get("box", 0) + grade)
        due = (dt.date.today() + dt.timedelta(days=INTERVALS[box])).isoformat()
        P["drill"][s["key"]] = {"box": box, "due": due, "seen": old.get("seen", 0) + 1, "last": today}
        first = old.get("first") or ("" if old.get("seen") else today)
        if first:
            P["drill"][s["key"]]["first"] = first
        log_today("reviews")
        if grade:
            log_today("correct")
        st.session_state.right += 1
        save_progress(P)
        st.session_state.drill_i += 1
        st.session_state.shown = False
        st.rerun()

def _norm(t: str) -> str:
    return re.sub(r"[^a-z]", "", (t or "").lower())

# --- OTHER PAGES (unchanged) ---
def page_exercises():
    st.caption("MGA GAWAIN · EXERCISES")
    st.title("Fourteen rooms of practice")
    ex = D["exercises"]
    names = [f"{'✓ ' if P['exercises'].get(e['name'], {}).get('done') else ''}{e['name']}" for e in ex]
    pick = st.selectbox("Exercise", range(len(ex)), format_func=lambda k: names[k])
    e = ex[pick]
    st.caption(f"{e['locus']} · {e['station']} · rules: {', '.join(e['rules'])}")
    st.info(e["recap"])
    state = P["exercises"].setdefault(e["name"], {"answers": {}})
    for k, part in enumerate(e["parts"]):
        st.subheader(part["title"])
        st.markdown(md_clean(part["md"]))
        val = st.text_area("Your answers", state.get("answers", {}).get(str(k), ""), key=f"{e['name']}-{k}")
        if val != state.get("answers", {}).get(str(k), ""):
            state.setdefault("answers", {})[str(k)] = val
            save_progress(P)
    with st.expander("Answer key"):
        st.markdown(md_clean(e["answer_md"]) or "No answer key yet.")
    if st.button("Mark as done" if not state.get("done") else "Done ✓ (undo)"):
        state["done"] = not state.get("done")
        if state["done"]:
            state["date"] = today
            log_today("exercises")
            st.balloons()
        save_progress(P)
        st.rerun()

def page_library(kind):
    items = D["grammar"] if kind == "grammar" else D["words"]
    st.title("The rules, one idea per note" if kind == "grammar" else "Every word in the vault")
    q = st.text_input("Search").lower()
    shown = [x for x in items if not q or q in (x["name"] + " " + x.get("en", "") + " " + x.get("summary", "")).lower()]
    if not shown:
        st.caption("Nothing matches.")
        return
    pick = st.selectbox("Note", range(len(shown)),
                       format_func=lambda k: shown[k]["name"] + (f" · {shown[k]['en']}" if shown[k].get("en") else ""))
    x = shown[pick]
    st.caption(x.get("cat", ""))
    st.markdown(md_clean(x.get("md", "")))

def page_rose():
    st.title("Does everything lead back to Rose?")
    r = D["rose_check"]
    a, b, c2 = st.columns(3)
    a.metric("Link to Rose directly", len(r["direct"]))
    b.metric("Reach her through other notes", len(r["via"]))
    c2.metric("Loose", len(r["loose"]))
    st.subheader("Loose: tie these in next time")
    st.write("\n".join(f"- {e['note']} ({e['type']})" for e in r["loose"]) or "None. Everything leads home.")
    st.subheader("Through other notes")
    st.write("\n".join(f"- {e['note']}: {' → '.join(e['path'])}" for e in r["via"]))

ASPECTS = [("Completed", "naganap"), ("Incompleted", "nagaganap"), ("Contemplated", "magaganap")]

def _clip(key: str):
    A = D.get("audio") or {}
    f = (A.get("files") or {}).get(key)
    if f:
        path = (HERE / "web" / A["base"] / f).resolve()
        if path.exists():
            return path
    return None

def _tts(text: str):
    clip = _clip(codes.audio_key(text))
    if clip:
        st.audio(clip.read_bytes(), format="audio/mp3")
        return
    try:
        from gtts import gTTS
        import io
        buf = io.BytesIO()
        gTTS(text, lang="tl").write_to_fp(buf)
        st.audio(buf.getvalue(), format="audio/mp3")
    except ImportError:
        st.caption("No recording yet. Double-click make_audio.bat once to record your vault in a real Filipino voice.")
    except Exception as e:
        st.caption(f"Could not fetch the sound ({e.__class__.__name__}). make_audio.bat records it for offline use.")

def _syllable_row(text: str):
    sylls = [sy for w in text.split() for sy in codes.syllables(w.strip(".,!?;:""()"))]
    st.markdown(" · ".join(f"**{sy}**" for sy in sylls))
    clips = [(sy, _clip("syl:" + sy)) for sy in sylls]
    if all(c for _, c in clips) and clips:
        cols = st.columns(min(len(clips), 8))
        for n, (sy, c) in enumerate(clips[:8]):
            with cols[n]:
                st.caption(sy)
                st.audio(c.read_bytes(), format="audio/mp3")

def page_listen():
    st.caption("TINIG · LISTEN")
    st.title("Hear it, then say it")
    st.write("Read the English, say the Tagalog out loud, then play it to compare.")
    loci = ["All loci"] + [L["name"] for L in D["loci"]]
    lo = st.selectbox("Locus", loci)
    pool = [x for x in D["sentences"] if x.get("en") and (lo == "All loci" or x.get("locus") == lo)]
    if not pool:
        st.info("No sentences here yet.")
        return
    key = f"lis-{lo}"
    if key not in st.session_state or st.button("Next sentence"):
        st.session_state[key] = random.randrange(len(pool))
    x = pool[st.session_state[key] % len(pool)]
    st.markdown(f'<div class="prompt">{x["en"]}</div>', unsafe_allow_html=True)
    if st.toggle("Show the Tagalog", key=f"{key}-show-{st.session_state[key]}"):
        st.markdown(f'<div class="answer">{x["tl"]}<br><small>{codes.baybayin(x["tl"])}</small></div>', unsafe_allow_html=True)
    _tts(x["tl"])
    _syllable_row(x["tl"])
    st.subheader("Pantig · syllable by syllable")
    st.caption("A doubled vowel is two beats: aala (a·a·la) is longer than ala (a·la).")
    w = st.text_input("Word", "aala", key="syl-in")
    if w.strip():
        _syllable_row(w)
        _tts(w)

def page_pegs():
    st.caption("MGA PEG · THE MAJOR SYSTEM")
    st.title("Numbers become sounds, sounds become pictures")
    st.write("Type a word for its number in both systems and its Baybayin, or a number to find vault words that carry it.")
    left, right = st.columns([1, 1.2])
    with left:
        q = st.text_input("Word or number", "Rose").strip()
        if q.isdigit():
            exact = [w for w in D["words"] if w.get("major_tl") == q]
            exact_en = [w for w in D["words"] if w.get("major_en") == q]
            starts = [w for w in D["words"] if (w.get("major_tl") or "").startswith(q) and w.get("major_tl") != q][:20]
            st.markdown("Tagalog-sound pegs: " + (", ".join(f"{w['tl']} ({w['en']})" for w in exact) or "none yet"))
            st.markdown("English-sound pegs: " + (", ".join(f"{w['tl']} ({w['en']})" for w in exact_en) or "none yet"))
            if starts:
                st.markdown("Longer words that start with it: " + ", ".join(f"{w['tl']} {w['major_tl']}" for w in starts))
        elif q:
            a, b = st.columns(2)
            a.metric("Tagalog sounds", codes.major_tl(q) or "·")
            b.metric("English sounds", codes.major_en(q) or "·")
            st.markdown(f"### {codes.baybayin(q)}")
            st.caption(f"old style: {codes.baybayin(q, old=True)}")
    with right:
        st.subheader("Side by side")
        if D.get("major"):
            st.table(D["major"])
        else:
            st.info("Add the digit table to the peg-system note.")

def page_baybayin():
    st.caption("BAYBAYIN · THE NATIVE SCRIPT")
    st.title("One letter, one syllable")
    st.write("The script font travels with your vault (_fonts), so this shows on any computer.")
    t = st.text_input("Write it", "Rose at Belle sa Pasig")
    old = st.toggle("Old style (no final consonants, r written as d)")
    st.markdown(f"<div style='font-size:2.4rem'>{' '.join(codes.baybayin(x, old=old) for x in t.split())}</div>", unsafe_allow_html=True)
    st.subheader("Read it")
    pool = [w for w in D["words"] if 3 <= len(w["tl"]) <= 8 and " " not in w["tl"]]
    if len(pool) >= 4:
        if "bq" not in st.session_state or st.button("Another word"):
            st.session_state.bq = random.sample(range(len(pool)), 4)
        opts = [pool[i] for i in st.session_state.bq]
        ans = opts[0]
        st.markdown(f"<div style='font-size:2.6rem;text-align:center'>{codes.baybayin(ans['tl'])}</div>", unsafe_allow_html=True)
        shuffled = sorted(opts, key=lambda w: w["tl"])
        guess = st.radio("Which word is this?", [w["tl"] for w in shuffled], index=None, key=f"bg-{st.session_state.bq}")
        if guess:
            if guess == ans["tl"]:
                st.success(f"Tama! {ans['tl']}: {ans['en']}")
                log_today("correct")
                save_progress(P)
            else:
                st.error(f"It reads {ans['tl']} ({ans['en']}).")
    for n in D["collections"].get("baybayin", []):
        with st.expander(n["name"]):
            st.markdown(md_clean(n.get("md", "")))

def offline_map(loci):
    web = HERE / "web"
    try:
        js = (web / "vendor" / "leaflet" / "leaflet.js").read_text(encoding="utf-8")
        css = (web / "vendor" / "leaflet" / "leaflet.css").read_text(encoding="utf-8")
        geo = (web / "map" / "ph-map.js").read_text(encoding="utf-8")
    except OSError:
        st.caption("Offline map files are missing from app/web; showing a list instead.")
        return
    home = D["rose"]["home"]
    pts = [{"name": L["name"], "lat": L["geo"]["lat"], "lon": L["geo"]["lon"], "home": L["name"] == home,
           "usa": L["geo"].get("country") == "USA"} for L in loci]
    html_doc = f"""<style>{css}body{{margin:0}}#m{{height:560px;background:#0b1424}}
.leaflet-tooltip.t{{background:rgba(11,20,36,.85);color:#f1ead9;border:1px solid #3d5a6c;box-shadow:none;font:12px sans-serif;padding:2px 6px}}
.leaflet-tooltip.t:before{{display:none}}</style><div id="m"></div>
<script>{js}</script><script>{geo}</script><script>
const P={json.dumps(pts)};
const map=L.map('m',{{zoomSnap:.25}});map.attributionControl.setPrefix('');
const ph=P.filter(p=>!p.usa);
map.fitBounds(L.latLngBounds(ph.map(p=>[p.lat,p.lon])).pad(.15));
L.geoJSON(window.DIWA_GEO,{{style:{{color:'#3d5a6c',weight:.8,fillColor:'#1d3346',fillOpacity:.9}},
onEachFeature:(f,l)=>l.bindTooltip(f.properties.name,{{sticky:true}})}}).addTo(map);
const h=P.find(p=>p.home);
ph.forEach(p=>{{if(h&&p!==h)L.polyline([[h.lat,h.lon],[p.lat,p.lon]],{{color:'#c6a15b',weight:1.2,opacity:.6,dashArray:'4 4'}}).addTo(map);}});
P.forEach(p=>L.circleMarker([p.lat,p.lon],{{radius:p.home?10:7,color:'#0b1424',weight:2,fillColor:p.home?'#d98a9a':'#5cc0a8',fillOpacity:1}})
.bindTooltip(p.name,{{permanent:true,direction:'right',offset:[8,0],className:'t'}}).addTo(map));
</script>"""
    if hasattr(st, "iframe"):
        st.iframe(html_doc, height=570)
    else:
        components.html(html_doc, height=570)

def page_nest():
    st.caption("PUGAD AT MAPA · THE NESTED HEARTH")
    st.title("From the wide world to the hearth")
    st.caption("Places sit inside places, like nesting bowls.")
    loci = [L for L in D["loci"] if (L.get("geo") or {}).get("lat") is not None]
    if loci:
        offline_map(loci)
    tree = {}
    for L in loci:
        g = L["geo"]
        tree.setdefault(g.get("country") or "?", {}).setdefault(g.get("island") or "?", {}).setdefault(g.get("region") or "?", []).append(L)
    home = D["rose"]["home"]
    for country, islands in tree.items():
        with st.expander(f"{country} · {sum(len(r) for i in islands.values() for r in i.values())} loci", expanded=country != "USA"):
            for island, regions in islands.items():
                st.markdown(f"**{island}**")
                for region, ls in regions.items():
                    st.write(f"  {region}: " + ", ".join(("🌹 " if L["name"] == home else "") + f"{L['name']} ({L['theme'] or 'theme open'})" for L in ls))

def page_culture():
    st.caption("KULTURA · STORIES, CULTURE AND THE SIDE WINGS")
    st.title("The rooms beyond the grammar")
    groups = {k: v for k, v in D.get("collections", {}).items() if k not in ("baybayin", "pegs")}
    if not groups:
        st.info("Story and culture notes will show here as they arrive in the vault.")
        return
    tab_objs = st.tabs(list(groups))
    for tab, (k, notes) in zip(tab_objs, groups.items()):
        with tab:
            for n in notes:
                with st.expander(n["name"]):
                    if n.get("vocab"):
                        st.table(n["vocab"])
                    st.markdown(md_clean(n.get("md", "")))

def page_regional():
    st.caption("REHIYON · WORDS FROM BEYOND MANILA")
    st.title("Words from beyond Manila")
    allw = D.get("regional", [])
    if not allw:
        st.info("No regional words yet.")
        return
    a, b, c3 = st.columns(3)
    langs = sorted({w["lang"] for w in allw})
    lang = a.selectbox("Language", langs)
    themes = ["All themes"] + sorted({w["theme"] for w in allw if w["theme"]})
    theme = b.selectbox("Theme", themes)
    seasons = ["All seasons"] + sorted({w["season"] for w in allw if w["season"]})
    season = c3.selectbox("Season", seasons)
    pool = [w for w in allw if w["lang"] == lang and theme in ("All themes", w["theme"]) and season in ("All seasons", w["season"])]
    st.caption(f"{len(pool)} words")
    def show(w):
        st.caption(" · ".join(x for x in (w["pos"], w["theme"], w["season"]) if x))
        st.subheader(f"{w['word']} · {w['en']}")
        if w["sounds"]:
            st.caption(w["sounds"])
        if w["tl"]:
            st.markdown(f"Tagalog: **{w['tl']}** {codes.baybayin(w['tl'])}")
        if w["root"]:
            st.write(f"Root: {w['root']}")
        if w["forms"]:
            st.markdown("**Forms**\n" + "\n".join(f"- {f}" for f in w["forms"]))
        if w["example"]:
            st.markdown("**Example**\n" + "\n".join(f"- *{k}* {v}" for k, v in w["example"].items()))
        if w.get("rose_line"):
            st.markdown(f'<p class="rose-img">{w["rose_line"][0]}<br><small>{w["rose_line"][1] if len(w["rose_line"]) > 1 else ""}</small></p>', unsafe_allow_html=True)
        if w["note"]:
            st.caption(w["note"])
        if w["image"]:
            img = (HERE / "web" / w["image"]).resolve()
            if img.exists():
                st.image(str(img), width=320)
        st.caption(w["source"])
    if st.toggle("Quiz me"):
        if len(pool) < 2:
            st.info("Need at least two words for a quiz.")
            return
        if "rq" not in st.session_state or st.button("Next word") or st.session_state.rq[0] >= len(pool):
            i = random.randrange(len(pool))
            others = random.sample([j for j in range(len(pool)) if j != i], min(3, len(pool) - 1))
            st.session_state.rq = (i, sorted([i] + others, key=lambda _: random.random()))
        i, opts = st.session_state.rq
        ans = pool[i]
        st.markdown(f'<div class="prompt">{ans["word"]}</div>', unsafe_allow_html=True)
        guess = st.radio("What does it mean?", [pool[j]["en"] for j in opts if j < len(pool)], index=None, key=f"rqg-{st.session_state.rq}")
        if guess:
            log_today("reviews")
            if guess == ans["en"]:
                st.success("Tama!")
                log_today("correct")
            else:
                st.error(f"It means {ans['en']}.")
            save_progress(P)
            show(ans)
    else:
        pick = st.selectbox("Word", [w["name"] for w in pool], format_func=lambda n: next(f"{w['word']} · {w['en']}" for w in pool if w["name"] == n))
        show(next(w for w in pool if w["name"] == pick))

def page_phrases():
    st.caption("PARIRALA · PHRASE BANK")
    st.title("Ready-made phrases")
    sets = D.get("phrases", [])
    if not sets:
        st.info("No phrase notes yet.")
        return
    names = [x["name"] for x in sets]
    pick = st.selectbox("Set", names, format_func=lambda n: next(f"{x['name']} · {len(x['phrases'])} phrases" + (f" · {x['locus']}" if x["locus"] else "") for x in sets if x["name"] == n))
    cur = next(x for x in sets if x["name"] == pick)
    if cur["summary"]:
        st.caption(cur["summary"])
    if st.toggle("Quiz me (English first)"):
        for n, ph in enumerate(cur["phrases"]):
            with st.expander(ph["en"]):
                st.markdown(f"**{ph['tl']}**\n{ph['beats']}")
                _tts(ph["tl"])
    else:
        st.table([{"Tagalog": ph["tl"], "Beats": ph["beats"], "English": ph["en"], "Words": ", ".join(ph["links"])} for ph in cur["phrases"]])
    say = st.selectbox("Hear one", [ph["tl"] for ph in cur["phrases"]])
    _tts(say)
    _syllable_row(say)

def page_study():
    st.caption("ARAL · STUDY GUIDES")
    guides = D.get("study", [])
    if not guides:
        st.info("No study guides yet.")
        return
    P.setdefault("study", {})
    def pct(g):
        done = P["study"].get(g["name"], {}).get("done", {})
        return round(100 * sum(1 for t in g["tasks"] if t["id"] in done) / len(g["tasks"])) if g["tasks"] else 0
    names = [g["name"] for g in guides]
    pick = st.selectbox("Guide", names, format_func=lambda n: next(f"{g['name']} · {g['minutes']} min · {pct(g)}% done" for g in guides if g["name"] == n))
    g = next(x for x in guides if x["name"] == pick)
    st.title(g["name"])
    st.write(g["goal"])
    stt = P["study"].setdefault(g["name"], {"done": {}})
    st.progress(pct(g) / 100, text=f"{pct(g)}% done")
    if g.get("canvas"):
        with st.expander("The map", expanded=True):
            cv = g["canvas"]
            by = {n["id"]: n for n in cv["nodes"]}
            dot = ['digraph G { bgcolor="transparent"; layout=neato; overlap=false; node [shape=box, style="rounded,filled", fillcolor="#f6f1e4", fontname="Helvetica", fontsize=11]; edge [color="#b08a3e", fontsize=9];']
            for n in cv["nodes"]:
                if n["type"] == "file":
                    dot.append(f'"{n["id"]}" [label="{n["label"]}", pos="{n["x"] / 70},{-n["y"] / 70}!"];')
            for e in cv["edges"]:
                if by.get(e["fromNode"], {}).get("type") == "file" and by.get(e["toNode"], {}).get("type") == "file":
                    dot.append(f'"{e["fromNode"]}" -> "{e["toNode"]}" [label="{e.get("label") or ""}"];')
            dot.append("}")
            st.graphviz_chart("\n".join(dot))
    section = None
    changed = False
    for t in g["tasks"]:
        if t["section"] != section:
            section = t["section"]
            st.caption(section.upper())
        was = t["id"] in stt["done"]
        now = st.checkbox(t["text"], value=was, key=f"study-{g['name']}-{t['id']}")
        if now != was:
            changed = True
            if now:
                stt["done"][t["id"]] = today
            else:
                stt["done"].pop(t["id"], None)
    if changed:
        if pct(g) == 100 and not stt.get("finished"):
            stt["finished"] = today
            log_today("exercises")
            st.balloons()
        save_progress(P)
        st.rerun()
    if g["questions"]:
        st.subheader("Check yourself")
        for qq in g["questions"]:
            with st.expander(md_clean(re.sub(r"<[^>]+>", "", qq["q"]))):
                st.write(re.sub(r"<[^>]+>", "", qq["a"]))
    if g["beats"]:
        st.subheader("Say it in beats")
        for b in g["beats"]:
            st.markdown(f"**{b['tl']}** · {b['beats']}")
            _tts(b["tl"])
   if i >= len(keys):
   # --- BULLETPROOF SUCCESS MESSAGE ---
   if keys:
   msg = f"Tapos na! {st.session_state.right} right. Rose would be proud."
     elif waiting and not everything:
     msg = ("Tapos na for today: today's new cards are started and nothing else is due. "
     "Come back tomorrow, or raise 'New cards a day'.")
     else:
     msg = "Nothing due here. Tick 'include not-yet-due' to practise anyway."
           st.success(msg)
        if keys and st.button("Go again"):
        st.session_state.drill_sig = None
        st.rerun()
        return

# --- PAGE ROUTING ---
{
    "🌟 Talaan · dashboard": page_dashboard,
    "Tahanan · palace": page_palace,
    "Pagsasanay · drill": page_drill,
    "Hurno · verb forge": page_forge,
    "Tinig · listen": page_listen,
    "Aral · study guides": page_study,
    "Exercises": page_exercises,
    "Mga Peg · major system": page_pegs,
    "Baybayin": page_baybayin,
    "Pugad at Mapa · nest and map": page_nest,
    "Parirala · phrases": page_phrases,
    "Kultura · culture": page_culture,
    "Rehiyon · regional words": page_regional,
    "Balarila · grammar": lambda: page_library("grammar"),
    "Salita · words": lambda: page_library("words"),
    "Rose check": page_rose,
}[page]()
