"""Diwa ng Tahanan: the Streamlit app - GRAPHICAL EDITION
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

st.set_page_config(page_title="Diwa ng Tahanan", page_icon="🔥", layout="wide", initial_sidebar_state="collapsed")

# ---------------------------------------------------------------- fonts (base64)
def build_font_css() -> str:
    import base64
    css_path = HERE / "web" / "fonts" / "tahanan-fonts.css"
    if not css_path.exists():
        return ""
    css = css_path.read_text(encoding="utf-8")
    base = css_path.parent
    mime = {".woff2": "font/woff2", ".woff": "font/woff", ".ttf": "font/ttf", ".otf": "font/otf"}
    def repl(m):
        url = m.group(1).strip("'\"")
        if url.startswith("data:"): return m.group(0)
        f = (base / url).resolve()
        if f.exists() and f.suffix.lower() in mime:
            b64 = base64.b64encode(f.read_bytes()).decode("ascii")
            return f'url("data:{mime[f.suffix.lower()]};base64,{b64}")'
        return m.group(0)
    css = re.sub(r'url\(([^)]+)\)', repl, css)
    css = "@import url('https://fonts.googleapis.com/css2?family=Noto+Sans+Tagalog&display=swap');\n" + css
    return css

FONT_CSS = build_font_css()

# ---------------------------------------------------------------- theme + layout CSS
THEME_CSS = """
/* Hide sidebar and default chrome */
section[data-testid="stSidebar"] { display: none; }
[data-testid="stSidebarCollapsedControl"] { display: none; }
#MainMenu {visibility: hidden;} footer {visibility: hidden;} header {visibility: hidden;}

.block-container{padding-top:2rem;max-width:1120px;margin-left:auto;margin-right:auto}
html{font-size:18px}

/* STABLE BACKGROUND: No flashing, perfect contrast */
body {
    background-color: #0e0b09;
    background-image: url('https://images.unsplash.com/photo-1518509562904-e7a1f85593c8?w=1920&q=80');
    background-size: cover;
    background-position: center;
    background-attachment: fixed;
}
.ph-scrim { 
    position: fixed; inset: 0; z-index: -1; 
    background: rgba(10, 8, 6, 0.88); 
    backdrop-filter: blur(2px);
}

/* Top Navigation Bar (styled tabs) */
[data-testid="stTabs"] { 
    background: rgba(20, 16, 12, 0.95); 
    padding: 8px 12px; 
    border-radius: 12px; 
    border: 1px solid #3d2e24; 
    margin-bottom: 24px; 
    box-shadow: 0 4px 12px rgba(0,0,0,0.5);
}
button[data-baseweb="tab"] { 
    background: transparent; color: #a89a8c; border: none; 
    font-family: 'Cormorant Garamond', serif; font-size: 1.1rem; font-weight: 600;
    padding: 8px 16px; border-radius: 8px; transition: all 0.2s ease;
}
button[data-baseweb="tab"]:hover { color: #f3d3da; background: #241a12; }
button[data-baseweb="tab"][aria-selected="true"] { 
    background: #2a1e14; color: #fff; border-bottom: 2px solid #c0607a; 
}

/* --- INTERACTIVE CONTROLS: Easier to click --- */
/* Selectboxes / Dropdowns */
div[data-testid="stSelectbox"] div[data-baseweb="select"] {
    border-radius: 10px !important;
    border: 1px solid #3d2e24 !important;
    background: rgba(20, 16, 12, 0.85) !important;
    padding: 12px 16px !important; /* Larger padding = larger hit area */
    cursor: pointer !important;
    transition: all 0.2s ease !important;
}
div[data-testid="stSelectbox"] div[data-baseweb="select"]:hover {
    border-color: #c0607a !important;
    background: rgba(42, 30, 20, 0.95) !important;
    box-shadow: 0 0 15px rgba(192, 96, 122, 0.15);
}
div[data-testid="stSelectbox"] div[data-baseweb="select"] span {
    font-size: 1.05rem !important;
    color: #f1ead9 !important;
}

/* Radio buttons (like the Drill deck selector) */
div[data-testid="stRadio"] > div { gap: 10px; }
div[data-testid="stRadio"] label {
    padding: 10px 18px !important;
    border-radius: 8px !important;
    background: rgba(20, 16, 12, 0.85) !important;
    border: 1px solid #3d2e24 !important;
    cursor: pointer !important;
    transition: all 0.2s ease !important;
}
div[data-testid="stRadio"] label:hover {
    border-color: #c0607a !important;
    background: rgba(42, 30, 20, 0.95) !important;
}

/* Checkboxes */
div[data-testid="stCheckbox"] label {
    padding: 6px 12px !important;
    border-radius: 6px;
    cursor: pointer !important;
    transition: background 0.2s ease;
}
div[data-testid="stCheckbox"] label:hover {
    background: rgba(255,255,255,0.05);
}

/* Buttons */
button[kind="primary"], button[kind="secondary"] {
    padding: 10px 20px !important;
    border-radius: 8px !important;
    font-size: 1rem !important;
    cursor: pointer !important;
    transition: all 0.2s ease !important;
}
button[kind="primary"]:hover, button[kind="secondary"]:hover {
    transform: translateY(-1px);
    box-shadow: 0 4px 12px rgba(0,0,0,0.3);
}

/* Readable text on the dark hearth */
p,li,td,th,label,.stMarkdown{font-size:calc(1.06rem - 1pt);line-height:1.65;color:#f1ead9}
p strong,li strong,td strong,p b,li b{font-size:calc(1em + 2pt);color:#fff}
h1{font-size:calc(2.6rem - 2pt)!important;color:#fff!important}
h2{font-size:calc(2.1rem - 2pt)!important;color:#fff!important}
h3{color:#f3d3da!important}
h1,h2,h3{font-family:'Cormorant Garamond',Georgia,serif}

[data-testid="stMetricValue"]{color:#f3d3da!important}
[data-testid="stMetricLabel"]{color:#cbb89a!important}

.rose-img{font-family:Georgia,serif;font-style:italic;color:#e8a2b4;font-size:1.1rem}
.prompt{font-family:Georgia,serif;font-size:2.1rem;text-align:center;padding:1.2rem 0;color:#fff}
.answer{font-size:1.25rem;text-align:center;color:#f0c96a;font-weight:600}

/* Centered translucent modal card */
.modal-card{max-width:800px;margin:14px auto;padding:28px 30px;border-radius:20px;
  background:rgba(20,15,11,.9);backdrop-filter:blur(10px);
  border:1px solid #b08a3e;box-shadow:0 0 0 1px rgba(192,96,122,.4),0 18px 50px rgba(0,0,0,.6)}
.modal-head{display:flex;align-items:baseline;gap:14px;flex-wrap:wrap;
  border-bottom:1px solid #5a4535;padding-bottom:14px;margin-bottom:16px}
.modal-head .nm{font-family:'Cormorant Garamond',serif;font-size:2rem;color:#fff}
.modal-head .bb{font-family:'Tahanan PH Scripts',serif;font-size:1.5rem;color:#7fc4b4}
.modal-head .th{font-style:italic;color:#f0c96a}
.stn{background:rgba(255,255,255,.04);border-left:4px solid #c0607a;border-radius:10px;
  padding:12px 16px;margin:10px 0}
.stn .roman{color:#f3d3da;font-weight:700}
.stn .sent{font-family:'Cormorant Garamond',serif;font-size:1.25rem;color:#fff;margin-top:4px}
"""
st.markdown("<style>" + FONT_CSS + THEME_CSS + "</style>", unsafe_allow_html=True)
st.markdown('<div class="ph-scrim"></div>', unsafe_allow_html=True)

# ---------------------------------------------------------------- data
def vault_mtime(vault: Path) -> float:
    try: return max(p.stat().st_mtime for p in vault.rglob("*.md"))
    except ValueError: return 0.0

@st.cache_data(show_spinner="Reading your vault…")
def load(stamp: float):
    if not DATA.exists() or DATA.stat().st_mtime < stamp:
        build_data.main(["--quiet"])
    return json.loads(DATA.read_text(encoding="utf-8"))

D = load(vault_mtime(build_data.DEFAULT_VAULT))

def load_progress():
    try: p = json.loads(PROGRESS.read_text(encoding="utf-8"))
    except (OSError, ValueError): p = {}
    p.setdefault("drill", {}); p.setdefault("exercises", {}); p.setdefault("log", [])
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

def card(s): return P["drill"].get(s["key"], {"box": 0, "due": ""})
NEW_CAPS = [5, 10, 15, 20, 30, 0]
def new_cap(): return P.get("settings", {}).get("newPerDay", 10)
def new_today(): return sum(1 for c in P["drill"].values() if c.get("first") == today)
def fresh_order(s):
    try: lvl = int(s.get("level") or 2)
    except ValueError: lvl = 2
    return (0 if s.get("rose") else 1, lvl, len(s["tl"].split()), s["key"])
def is_due(s):
    c = card(s); return not c.get("due") or c["due"] <= today
def today_queue(pool):
    reviews = [s for s in pool if card(s).get("seen") and is_due(s)]
    fresh = sorted((s for s in pool if not card(s).get("seen")), key=fresh_order)
    cap = new_cap(); left = max(0, cap - new_today()) if cap else len(fresh)
    return reviews, fresh[:left], len(fresh)
def md_clean(md):
    md = re.sub(r"\[\[([^]|]+)\|([^\]]+)\]\]", r"\2", md)
    md = re.sub(r"\[\[([^\]]+)\]\]", r"\1", md)
    md = re.sub(r"^>\s*!\[(\w+)\][-+]?\s*", r"> **\1** · ", md, flags=re.M)
    return md
def _norm(t): return re.sub(r"[^a-z]", "", (t or "").lower())

NOTES = {}
for kind in ("grammar", "words", "loci", "people", "guides", "chains", "bridges"):
    for x in D.get(kind, []):
        NOTES[x["name"]] = (kind, x)

# ---------------------------------------------------------------- audio
def _clip(key):
    A = D.get("audio") or {}
    f = (A.get("files") or {}).get(key)
    if f:
        path = (HERE / "web" / A["base"] / f).resolve()
        if path.exists(): return path
    return None

def _tts(text):
    clip = _clip(codes.audio_key(text))
    if clip:
        st.audio(clip.read_bytes(), format="audio/mp3")
        return
    st.markdown(
        f"<button onclick=\"var u=new SpeechSynthesisUtterance({json.dumps(text)});"
        "var v=speechSynthesis.getVoices().find(x=>/fil|tl/i.test(x.lang));if(v)u.voice=v;"
        "speechSynthesis.speak(u)\" "
        "style='background:#c0607a;color:#fff;border:none;border-radius:8px;padding:6px 12px;cursor:pointer'>🔈 Blessica (browser)</button>", unsafe_allow_html=True)

def _syllable_row(text):
    sylls = [sy for w in text.split() for sy in codes.syllables(w.strip(".,!?;:“”()"))]
    st.markdown(" · ".join(f"**{sy}**" for sy in sylls))

# ---------------------------------------------------------------- color-coded sentence
COLORS = {"noun":"#d98a5b","verb":"#6fb3e8","descriptor":"#c9c2b6","linker":"#e8a24a",
          "pronoun":"#6fd9a0","marker":"#f0d24a","affix":"#c89ae8","particle":"#f08a8a",
          "default":"#cbb89a"}
def render_colorized_sentence(tl_words, en_text, baybayin_text):
    tl_html = ""
    for w in tl_words:
        col = COLORS.get((w.get("role") or "default").lower(), COLORS["default"])
        tl_html += (f'<span style="display:inline-block;padding:3px 9px;border-radius:8px;'
                    f'margin:3px;font-weight:600;background:{col}22;color:{col};'
                    f'border:1px solid {col}66">{w.get("word","")}</span> ')
    st.markdown(f"""
    <div style="background:rgba(20,15,11,.7);border-left:4px solid #c0607a;border-radius:14px;
    padding:20px;margin:14px auto;max-width:800px;box-shadow:0 8px 24px rgba(0,0,0,.4)">
      <div style="display:grid;grid-template-columns:1fr 1fr;gap:24px">
        <div><div style="font-size:.75rem;letter-spacing:.12em;color:#f3d3da;font-weight:700">TAGALOG</div>
        <div style="font-family:'Cormorant Garamond',serif;font-size:1.5rem;line-height:1.9">{tl_html}</div>
        <div style="font-family:'Tahanan PH Scripts',serif;font-size:1.3rem;color:#7fc4b4;margin-top:10px">{baybayin_text}</div></div>
        <div style="border-left:1px dashed #5a4535;padding-left:24px">
        <div style="font-size:.75rem;letter-spacing:.12em;color:#f0c96a;font-weight:700">ENGLISH</div>
        <div style="font-size:1.1rem;line-height:1.6;color:#f1ead9">{en_text}</div></div>
      </div></div>""", unsafe_allow_html=True)

# ---------------------------------------------------------------- pages
def locus_lit(L):
    by_note = {x["note"]: x["key"] for x in D["sentences"]}
    lit = 0
    for stn in L.get("stations", []):
        note = (stn.get("links") or {}).get("sentence")
        key = by_note.get(note)
        if key and (P.get("drill", {}).get(key, {}) or {}).get("seen"):
            lit += 1
    return lit, len(L.get("stations", []))

def render_locus_modal(name):
    L = next((x for x in D["loci"] if x["name"] == name), None)
    if not L: return
    lit, tot = locus_lit(L)
    home = name == D["rose"]["home"]
    st.markdown(f"""
    <div class="modal-card">
      <div class="modal-head">
        <span class="nm">{'🌹 ' if home else ''}{name}</span>
        <span class="bb">{codes.baybayin(name)}</span>
        <span class="th">{L.get('theme') or 'Theme Open'}</span>
        <span style="margin-left:auto;color:#f0c96a">🏮 {lit}/{tot}</span>
      </div>
      <div style="color:#f1ead9;margin-bottom:14px">{L.get('summary','')}</div>
    </div>""", unsafe_allow_html=True)
    for s in L.get("stations", []):
        with st.container():
            st.markdown(f"""<div class="stn">
              <span class="roman">{s.get('roman','')} · {s.get('stair','')}</span>
              <div style="color:#f1ead9">{s.get('item','')} — {s.get('meaning','')}</div>
              <div class="sent">{s.get('sentence','')}</div></div>""", unsafe_allow_html=True)
            if s.get("sentence"):
                _tts(s["sentence"])

def page_dashboard():
    st.title("🏮 Mga Ilaw na Nakasindí · Lanterns Lit")
    st.caption("Every road returns to Rose. Practise a station's sentence and its lantern lights — lanterns never go out.")
    loci = D["loci"]
    names = [L["name"] for L in loci]
    home = D["rose"]["home"]
    
    pick = st.selectbox("Choose a locus to explore", names, index=names.index(home) if home in names else 0)
    render_locus_modal(pick)

    total_lit = sum(locus_lit(L)[0] for L in loci)
    total_st = sum(locus_lit(L)[1] for L in loci)
    a, b, cc, d = st.columns(4)
    a.metric("🏮 Lanterns", f"{total_lit}/{total_st}")
    b.metric("✨ Loci Complete", sum(1 for L in loci if locus_lit(L)[0] == locus_lit(L)[1] and locus_lit(L)[1]))
    cc.metric("📍 Total Loci", len(loci))
    d.metric("📈 Progress", f"{round(100*total_lit/total_st) if total_st else 0}%")

def page_palace():
    st.title("🏰 Every Road Returns to Rose")
    loci = D["loci"]; names = [L["name"] for L in loci]; home = D["rose"]["home"]
    pick = st.selectbox("Walk a locus", names, index=names.index(home) if home in names else 0)
    L = next(x for x in loci if x["name"] == pick)
    lit, tot = locus_lit(L)
    st.markdown(f"""<div class="modal-card">
      <div class="modal-head"><span class="nm">{'🌹 ' if pick==home else ''}{pick}</span>
      <span class="bb">{codes.baybayin(pick)}</span>
      <span class="th">{L.get('theme') or 'Theme Open'}</span>
      <span style="margin-left:auto;color:#f0c96a">🏮 {lit}/{tot}</span></div>
      <div style="color:#f1ead9">{L.get('summary','')}</div></div>""", unsafe_allow_html=True)
    for s in L.get("stations", []):
        with st.expander(f"{s['roman']} · {s['stair']} · {s['slot']}", expanded=bool(s.get("item"))):
            if s.get("item"):
                st.markdown(f"**{s['item']}** — {s.get('meaning','')}  \n{s.get('imago','')}")
                seal = [f"{k}: {s[k]}" for k in ("statue","action","peg","sentence") if s.get(k)]
                if seal: st.caption(" · ".join(seal))
                if s.get("sentence"): _tts(s["sentence"])

def page_drill():
    st.title("📚 Say It, Then Check It")
    PEACE_RE = re.compile(r"kapayapaan|payapa|malasakit|kapwa|pag-ibig|mahal", re.I)
    def drill_cards():
        phrases, seen = [], set()
        for ps in D.get("phrases", []):
            for ph in ps["phrases"]:
                k = "ph:" + ph["tl"].strip().lower()
                if ph["en"] and k not in seen:
                    seen.add(k)
                    phrases.append({"key":k,"tl":ph["tl"],"en":ph["en"],"rules":[ps["name"]],
                        "locus":ps["locus"],"rose":bool(re.search(r"\bRose\b",ph["tl"])),
                        "peace":bool(PEACE_RE.search(ph["tl"]))})
        words = [{"key":"w:"+w["name"],"tl":w["tl"],"en":w["en"],"rules":[w["cat"]] if w["cat"] else [],
            "locus":"","rose":False,"peace":bool(PEACE_RE.search(w["tl"]))} for w in D["words"] if w["en"]]
        return {"Sentences":D["sentences"],"Phrases":phrases,"Words":words,
                "Everything":D["sentences"]+phrases+words}
    
    decks = drill_cards()
    src = st.radio("Drill", list(decks), horizontal=True, format_func=lambda k: f"{k} ({len(decks[k])})")
    cards = decks[src]
    rules = sorted({r for s in cards for r in s["rules"]})
    a, b, cc, d = st.columns(4)
    rule = a.selectbox("Rule", ["All"] + rules)
    locus = b.selectbox("Locus", ["All"] + [L["name"] for L in D["loci"]])
    mode = cc.selectbox("Direction", ["Tagalog → English", "English → Tagalog"])
    with d:
        only_rose = st.checkbox("With Rose"); only_peace = st.checkbox("Peace words")
        everything = st.checkbox("Include not-yet-due")
        cap = st.selectbox("New cards a day", NEW_CAPS,
                           index=NEW_CAPS.index(new_cap()) if new_cap() in NEW_CAPS else 1,
                           format_func=lambda n: str(n) if n else "No limit")
    if cap != new_cap():
        P.setdefault("settings", {})["newPerDay"] = cap; save_progress(P)
    pool = [s for s in cards if s["en"] and (rule=="All" or rule in s["rules"])
            and (locus=="All" or s["locus"]==locus) and (not only_rose or s["rose"]) and (not only_peace or s["peace"])]
    reviews, fresh, waiting = today_queue(pool)
    queue = pool[:] if everything else reviews + fresh
    sig = (src, rule, locus, only_rose, only_peace, everything, cap)
    if st.session_state.get("drill_sig") != sig:
        if everything:
            random.shuffle(queue); queue.sort(key=lambda s: card(s).get("box",0))
        else:
            random.shuffle(reviews); reviews.sort(key=lambda s: card(s).get("box",0)); queue = reviews + fresh
        st.session_state.update(drill_sig=sig, drill_q=[s["key"] for s in queue], drill_i=0, shown=False, right=0)
    keys = st.session_state.drill_q; by_key = {s["key"]: s for s in cards}; i = st.session_state.drill_i
    if i >= len(keys):
        if keys:
            msg = f"Tapos na! {st.session_state.right} right. Rose would be proud."
        elif waiting and not everything:
            msg = ("Tapos na for today: today's new cards are started and nothing else is due. "
                   "Come back tomorrow, or raise 'New cards a day'.")
        else:
            msg = "Nothing due here. Tick 'include not-yet-due' to practise anyway."
        st.success(msg)
        if keys and st.button("Go again"):
            st.session_state.drill_sig = None; st.rerun()
        return
    s = by_key[keys[i]]
    front, back = (s["tl"], s["en"]) if mode.startswith("Tagalog") else (s["en"], s["tl"])
    st.caption(f"{i+1} / {len(keys)} · box {card(s).get('box') or 'new'}")
    st.markdown(f'<div class="prompt">{front}</div>', unsafe_allow_html=True)
    tags = s["rules"] + ([s["locus"]] if s["locus"] else []) + (["Rose"] if s["rose"] else []) + (["Kapayapaan"] if s["peace"] else [])
    st.caption(" · ".join(tags) + (" ⚠️ check with a teacher" if s.get("unsure") else ""))
    if not st.session_state.shown:
        if st.button("Show", type="primary"):
            st.session_state.shown = True; st.rerun()
        return
    bb = codes.baybayin(s["tl"]) if mode.startswith("Tagalog") else codes.baybayin(s["en"])
    if s.get("words"):
        render_colorized_sentence(s["words"], back, bb)
    else:
        st.markdown(f'<div class="answer">{back}</div>', unsafe_allow_html=True)
        st.markdown(f'<div style="text-align:center;font-family:\'Tahanan PH Scripts\',serif;'
                    f'font-size:1.3rem;color:#7fc4b4;margin-top:8px">{bb}</div>', unsafe_allow_html=True)
    _tts(s["tl"] if mode.startswith("Tagalog") else s["tl"])
    g0, g1, g2 = st.columns(3)
    grade = None
    if g0.button("Again"): grade = 0
    if g1.button("Good"): grade = 1
    if g2.button("Easy"): grade = 2
    if grade is not None:
        old = card(s); box = 1 if grade == 0 else min(5, old.get("box",0)+grade)
        due = (dt.date.today() + dt.timedelta(days=INTERVALS[box])).isoformat()
        P["drill"][s["key"]] = {"box":box,"due":due,"seen":old.get("seen",0)+1,"last":today}
        first = old.get("first") or ("" if old.get("seen") else today)
        if first: P["drill"][s["key"]]["first"] = first
        log_today("reviews")
        if grade: log_today("correct")
        st.session_state.right += 1; save_progress(P)
        st.session_state.drill_i += 1; st.session_state.shown = False; st.rerun()

def page_forge():
    st.title("⚙️ Hurno ng Pandiwa · Verb Forge")
    verbs = [w for w in D["words"] if w.get("forms")]
    if not verbs:
        st.info("No verb notes with a Forms table yet."); return
    names = [w["name"] for w in verbs]
    pick = st.selectbox("Root", names, index=names.index("kain") if "kain" in names else 0,
                        format_func=lambda n: f"{n} · {next(w['en'] for w in verbs if w['name']==n)}")
    w = next(x for x in verbs if x["name"] == pick)
    focuses = list(w["forms"].keys()); aspects = ["Completed", "Incompleted", "Contemplated"]
    c1, c2 = st.columns(2)
    fi = c1.selectbox("Pokus (Focus)", range(len(focuses)), format_func=lambda i: focuses[i], key=f"foc-{pick}")
    ai = c2.selectbox("Aspekto (Aspect)", range(len(aspects)), format_func=lambda i: aspects[i], key=f"asp-{pick}")
    forged = w["forms"][focuses[fi]][ai]
    st.caption(f"Currently forging: **{focuses[fi]}** × **{aspects[ai]}**")
    st.markdown(f'<div class="answer" style="font-size:3rem;margin:20px 0">{forged}</div>', unsafe_allow_html=True)
    st.markdown(f'<div style="text-align:center;font-family:\'Tahanan PH Scripts\',serif;font-size:2rem;color:#7fc4b4">{codes.baybayin(forged)}</div>', unsafe_allow_html=True)

def page_listen():
    st.title("🎧 Hear It, Then Say It")
    loci = ["All loci"] + [L["name"] for L in D["loci"]]
    lo = st.selectbox("Locus", loci)
    pool = [x for x in D["sentences"] if x.get("en") and (lo=="All loci" or x.get("locus")==lo)]
    if not pool: st.info("No sentences here yet."); return
    key = f"lis-{lo}"
    if key not in st.session_state or st.button("Next sentence"):
        st.session_state[key] = random.randrange(len(pool))
    x = pool[st.session_state[key] % len(pool)]
    st.markdown(f'<div class="prompt">{x["en"]}</div>', unsafe_allow_html=True)
    if st.toggle("Show the Tagalog", key=f"{key}-show"):
        st.markdown(f'<div class="answer">{x["tl"]}<br><small style="font-family:\'Tahanan PH Scripts\',serif">{codes.baybayin(x["tl"])}</small></div>', unsafe_allow_html=True)
        _tts(x["tl"]); _syllable_row(x["tl"])

def page_pegs():
    st.title("🔢 Numbers Become Sounds, Sounds Become Pictures")
    left, right = st.columns([1,1.2])
    with left:
        q = st.text_input("Word or number","Rose").strip()
        if q.isdigit():
            exact=[w for w in D["words"] if w.get("major_tl")==q]
            st.markdown("Tagalog pegs: "+(", ".join(f"{w['tl']} ({w['en']})" for w in exact) or "none yet"))
        elif q:
            a,b=st.columns(2); a.metric("Tagalog",codes.major_tl(q) or "·"); b.metric("English",codes.major_en(q) or "·")
            st.markdown(f"### {codes.baybayin(q)}")
    with right:
        if D.get("major"): st.table(D["major"])

def page_baybayin():
    st.title("🔤 One Letter, One Syllable")
    t = st.text_input("Write it","Rose at Belle sa Pasig")
    old = st.toggle("Old style")
    st.markdown(f"<div style='font-family:\'Tahanan PH Scripts\',serif;font-size:2.4rem;color:#7fc4b4'>"
                f"{' '.join(codes.baybayin(x,old=old) for x in t.split())}</div>", unsafe_allow_html=True)

def offline_map(loci):
    web = HERE / "web"
    try:
        js=(web/"vendor"/"leaflet"/"leaflet.js").read_text(encoding="utf-8")
        css=(web/"vendor"/"leaflet"/"leaflet.css").read_text(encoding="utf-8")
        geo=(web/"map"/"ph-map.js").read_text(encoding="utf-8")
    except OSError:
        st.caption("Offline map files missing; showing list."); return
    home=D["rose"]["home"]
    pts=[{"name":L["name"],"lat":L["geo"]["lat"],"lon":L["geo"]["lon"],"home":L["name"]==home,
          "usa":L["geo"].get("country")=="USA"} for L in loci]
    html=f"""<style>{css}body{{margin:0}}#m{{height:540px;background:#0b1424}}</style><div id="m"></div>
    <script>{js}</script><script>{geo}</script><script>const P={json.dumps(pts)};
    const map=L.map('m',{{zoomSnap:.25}});const ph=P.filter(p=>!p.usa);
    map.fitBounds(L.latLngBounds(ph.map(p=>[p.lat,p.lon])).pad(.15));
    L.geoJSON(window.DIWA_GEO,{{style:{{color:'#3d5a6c',weight:.8,fillColor:'#1d3346',fillOpacity:.9}}}}).addTo(map);
    P.forEach(p=>L.circleMarker([p.lat,p.lon],{{radius:p.home?10:7,color:'#0b1424',weight:2,
    fillColor:p.home?'#d98a9a':'#5cc0a8',fillOpacity:1}}).bindTooltip(p.name,{{permanent:true,direction:'right'}}).addTo(map));</script>"""
    components.html(html, height=550)

def page_nest():
    st.title("🗺️ From the Wide World to the Hearth")
    loci=[L for L in D["loci"] if (L.get("geo") or {}).get("lat") is not None]
    if loci: offline_map(loci)

def page_culture():
    st.title("📖 The Rooms Beyond the Grammar")
    groups={k:v for k,v in D.get("collections",{}).items() if k not in ("baybayin","pegs")}
    if not groups: st.info("Notes will show here as they arrive."); return
    for tab,(k,notes) in zip(st.tabs(list(groups)),groups.items()):
        with tab:
            for n in notes:
                with st.expander(n["name"]):
                    if n.get("vocab"): st.table(n["vocab"])
                    st.markdown(md_clean(n.get("md","")))

def page_regional():
    st.title("🌾 Words from Beyond Manila")
    allw=D.get("regional",[])
    if not allw: st.info("No regional words yet."); return
    a,b,c3=st.columns(3)
    lang=a.selectbox("Language",sorted({w["lang"] for w in allw}))
    theme=b.selectbox("Theme",["All themes"]+sorted({w["theme"] for w in allw if w["theme"]}))
    season=c3.selectbox("Season",["All seasons"]+sorted({w["season"] for w in allw if w["season"]}))
    pool=[w for w in allw if w["lang"]==lang and theme in ("All themes",w["theme"]) and season in ("All seasons",w["season"])]
    if pool:
        w=st.selectbox("Word",[x["name"] for x in pool],format_func=lambda n:next(f"{x['word']} · {x['en']}" for x in pool if x["name"]==n))
        x=next(y for y in pool if y["name"]==w)
        st.subheader(f"{x['word']} · {x['en']}")
        if x["tl"]: st.markdown(f"Tagalog: **{x['tl']}** {codes.baybayin(x['tl'])}")

def page_phrases():
    st.title("🗣️ Ready-Made Phrases")
    sets=D.get("phrases",[])
    if not sets: st.info("No phrase notes yet."); return
    pick=st.selectbox("Set",[x["name"] for x in sets])
    cur=next(x for x in sets if x["name"]==pick)
    st.table([{"Tagalog":p["tl"],"Beats":p["beats"],"English":p["en"]} for p in cur["phrases"]])
    say=st.selectbox("Hear one",[p["tl"] for p in cur["phrases"]]); _tts(say)

def page_study():
    st.title("✍️ Study Guides")
    guides=D.get("study",[])
    if not guides: st.info("No study guides yet."); return
    P.setdefault("study",{})
    def pct(g):
        done=P["study"].get(g["name"],{}).get("done",{})
        return round(100*sum(1 for t in g["tasks"] if t["id"] in done)/len(g["tasks"])) if g["tasks"] else 0
    pick=st.selectbox("Guide",[g["name"] for g in guides])
    g=next(x for x in guides if x["name"]==pick); st.write(g["goal"])
    stt=P["study"].setdefault(g["name"],{"done":{}}); st.progress(pct(g)/100)
    for t in g["tasks"]:
        if st.checkbox(t["text"],value=t["id"] in stt["done"],key=f"study-{g['name']}-{t['id']}"):
            stt["done"][t["id"]]=today
        else: stt["done"].pop(t["id"],None)
    save_progress(P)

def page_exercises():
    st.title("📝 Rooms of Practice")
    ex=D["exercises"]
    if not ex: st.info("No exercises yet."); return
    pick=st.selectbox("Exercise",[e["name"] for e in ex])
    e=next(x for x in ex if x["name"]==pick)
    st.caption(f"{e['locus']} · {e['station']} · rules: {', '.join(e['rules'])}")
    st.info(e["recap"])
    for part in e["parts"]:
        st.subheader(part["title"]); st.markdown(md_clean(part["md"]))
    with st.expander("Answer key"): st.markdown(md_clean(e.get("answer_md","")) or "No key yet.")

def page_library(kind):
    items=D["grammar"] if kind=="grammar" else D["words"]
    st.title("📐 Grammar Rules" if kind=="grammar" else "🔠 Words in the Vault")
    q=st.text_input("Search").lower()
    shown=[x for x in items if not q or q in (x["name"]+" "+x.get("en","")+" "+x.get("summary","")).lower()]
    if not shown: st.caption("Nothing matches."); return
    pick=st.selectbox("Note",range(len(shown)),
        format_func=lambda k:shown[k]["name"]+(f" · {shown[k]['en']}" if shown[k].get("en") else ""))
    x=shown[pick]; st.caption(x.get("cat","")); st.markdown(md_clean(x.get("md","")))

def page_rose():
    st.title("🌹 Does Everything Lead Back to Rose?")
    r=D["rose_check"]; a,b,c2=st.columns(3)
    a.metric("Direct",len(r["direct"])); b.metric("Via notes",len(r["via"])); c2.metric("Loose",len(r["loose"]))
    st.write("\n".join(f"- {e['note']} ({e['type']})" for e in r["loose"]) or "None. Everything leads home.")

# ---------------------------------------------------------------- TOP NAVIGATION
tab_names = [
    "🏮 Dashboard", "🏰 Palace", "📚 Drill", "⚙️ Forge", "🎧 Listen",
    "🗺️ Map", "📖 Culture", "🌾 Regional", "🔤 Baybayin", "🔢 Pegs",
    "🗣️ Phrases", "✍️ Study", "📝 Exercises", "📐 Grammar", "🔠 Words", "🌹 Rose"
]
tabs = st.tabs(tab_names)

with tabs[0]: page_dashboard()
with tabs[1]: page_palace()
with tabs[2]: page_drill()
with tabs[3]: page_forge()
with tabs[4]: page_listen()
with tabs[5]: page_nest()
with tabs[6]: page_culture()
with tabs[7]: page_regional()
with tabs[8]: page_baybayin()
with tabs[9]: page_pegs()
with tabs[10]: page_phrases()
with tabs[11]: page_study()
with tabs[12]: page_exercises()
with tabs[13]: page_library("grammar")
with tabs[14]: page_library("words")
with tabs[15]: page_rose()