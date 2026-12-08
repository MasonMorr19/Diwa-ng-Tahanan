"""Diwa ng Tahanan: the Streamlit app.

    streamlit run streamlit_app.py

Reads data/app_data.json (rebuilt from the vault automatically when the vault
has changed) and keeps your progress in progress.json next to this file, in
the same shape as the browser app's "export progress" file, so you can move
progress between the two.
"""
from __future__ import annotations

import datetime as dt
import json
import random
import re
from pathlib import Path

import streamlit as st

import build_data
import tahanan_codes as codes

HERE = Path(__file__).resolve().parent
DATA = HERE / "data" / "app_data.json"
PROGRESS = HERE / "progress.json"
INTERVALS = [0, 1, 2, 4, 8, 16]

st.set_page_config(page_title="Diwa ng Tahanan", page_icon="🔥", layout="wide")
_FONTS = HERE / "web" / "fonts" / "tahanan-fonts.css"
if _FONTS.exists():  # Baybayin and the other Philippine scripts, embedded so old system fonts don't show boxes
    st.markdown("<style>" + _FONTS.read_text(encoding="utf-8")
                + "\np,li,td,th,input,textarea,label,.stMarkdown,[data-testid='stMetricValue']{font-family:'Tahanan PH Scripts','Source Sans Pro',sans-serif}"
                + "\nh1,h2,h3{font-family:'Tahanan PH Scripts','Cormorant Garamond',Georgia,serif}</style>", unsafe_allow_html=True)
st.markdown(
    """<style>
    .block-container{padding-top:2rem}
    html{font-size:18px}
    /* English 2pt smaller in body text and big headings; Tagalog (bold, prompts) keeps its size */
    p,li,td,th,label,.stMarkdown{font-size:calc(1.08rem - 2pt);line-height:1.6}
    p strong,li strong,td strong,p b,li b{font-size:calc(1em + 2pt)}
    h1{font-size:calc(2.75rem - 2pt)!important}h2{font-size:calc(2.25rem - 2pt)!important}
    h1,h2,h3{font-family:'Cormorant Garamond',Georgia,serif}
    .rose-img{font-family:Georgia,serif;font-style:italic;color:#c0607a;font-size:1.1rem}
    .prompt{font-family:Georgia,serif;font-size:2.1rem;text-align:center;padding:1.2rem 0}
    .answer{font-size:1.2rem;text-align:center;color:#b08a3e}
    </style>""",
    unsafe_allow_html=True,
)


# ---------------------------------------------------------------- data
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


NEW_CAPS = [5, 10, 15, 20, 30, 0]  # new cards a day; 0 = no limit (same setting as the browser app)


def new_cap():
    return P.get("settings", {}).get("newPerDay", 10)


def new_today():
    return sum(1 for c in P["drill"].values() if c.get("first") == today)


def fresh_order(s):
    """Rose first, then easier levels, then shorter lines (the browser app's order)."""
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
    """Obsidian markdown -> Streamlit markdown (wikilinks to bold, callout markers off)."""
    md = re.sub(r"\[\[([^\]|]+)\|([^\]]+)\]\]", r"**\2**", md)
    md = re.sub(r"\[\[([^\]]+)\]\]", r"**\1**", md)
    md = re.sub(r"^>\s*\[!(\w+)\][-+]?\s*", r"> **\1** · ", md, flags=re.M)
    return md


NOTES = {}
for kind in ("grammar", "words", "loci", "people", "guides", "chains", "bridges"):
    for x in D.get(kind, []):
        NOTES[x["name"]] = (kind, x)


# ---------------------------------------------------------------- sidebar
c = D["meta"]["counts"]
st.sidebar.title("Diwa ng Tahanan")
st.sidebar.caption("Mind of the Hearth · Kapayapaan")
page = st.sidebar.radio(
    "Go to",
    ["Tahanan · palace", "Pagsasanay · drill", "Hurno · verb forge", "Tinig · listen", "Aral · study guides", "Exercises",
     "Mga Peg · major system", "Baybayin", "Pugad at Mapa · nest and map", "Parirala · phrases", "Kultura · culture", "Rehiyon · regional words",
     "Balarila · grammar", "Salita · words", "Rose check"],
)
_r, _f, _w = today_queue(D["sentences"])
st.sidebar.metric("For today", len(_r) + len(_f), help="Reviews due plus today's new cards (New cards a day, in the drill)")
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


# ---------------------------------------------------------------- pages
def page_palace():
    st.caption("MIND OF THE HEARTH")
    st.title("Every road returns to Rose")
    cols = st.columns(4)
    cols[0].metric("Sentences", c["sentences"])
    cols[1].metric("Exercises", c["exercises"])
    cols[2].metric("Stations filled", f"{c['stations_filled']}/{c['stations']}")
    by_note = {x["note"]: x["key"] for x in D["sentences"]}
    lit = sum(1 for l in D["loci"] for stn in l.get("stations", [])
              if (P.get("drill", {}).get(by_note.get((stn.get("links") or {}).get("sentence")), {}) or {}).get("seen"))
    cols[3].metric("Lanterns lit", f"{lit}/{c['stations']}", help="A station's lantern lights once you have practised its seal sentence. Lanterns never go out.")

    home = D["rose"]["home"]
    left, right = st.columns([1.2, 1])
    with left:
        dot = ['graph G { layout=circo; bgcolor="transparent"; node [fontname="Helvetica", fontsize=11, style=filled, color="#5c8c82", fillcolor="#f6f1e4"]; edge [color="#b9b2a0"];',
               '"Rose" [shape=circle, width=1.1, fillcolor="#f3d3da", color="#c0607a", fontsize=16];']
        for L in D["loci"]:
            fill = "#f3d3da" if L["name"] == home else "#f6f1e4"
            label = f'{L["name"]}\\n{L["theme"] or "theme open"}'
            dot.append(f'"{L["name"]}" [label="{label}", fillcolor="{fill}"]; "Rose" -- "{L["name"]}";')
        dot.append("}")
        st.graphviz_chart("\n".join(dot))
    with right:
        names = [L["name"] for L in D["loci"]]
        pick = st.selectbox("Walk a locus", names, index=names.index(home) if home in names else 0)
        L = next(x for x in D["loci"] if x["name"] == pick)
        st.subheader(f"{pick}  {L.get('baybayin', '')}")
        st.caption(f"{L['theme'] or 'theme open'}{' · Rose’s home' if pick == home else ''}")
        if L["rose_image"]:
            st.markdown(f'<p class="rose-img">{L["rose_image"]}</p>', unsafe_allow_html=True)
        if L["seeds"]:
            st.write("Seed words: " + " · ".join(L["seeds"]))
        for s in L["stations"]:
            with st.expander(f"{s['roman']} · {s['stair']} · {s['slot']}", expanded=bool(s["item"])):
                if s["item"]:
                    st.markdown(f"**{s['item']}** — {s['meaning']}  \n{s['imago']}")
                    seal = [f"{k}: {s[k]}" for k in ("statue", "action", "peg", "sentence") if s.get(k)]
                    if seal:
                        st.caption(" · ".join(seal))
                else:
                    st.caption("Empty: place a word here in Obsidian.")
        pooks = [p for p in D.get("pook", []) if p["locus"] == pick]
        if pooks:
            st.markdown("**Mga pook** · places inside this locus (door, main room, window)")
            for p in pooks:
                with st.expander(f"⌂ {p['name']} · {p['kind']} · station {p['parent_station']}"):
                    st.markdown(f"*{p['nasa_tl']}* {p['nasa_en']}")
                    st.caption(p["summary"])
                    for r in p["rooms"]:
                        st.markdown(f"**{r['num']} · {r['room_tl']}** ({r['stair']}) · **{r['item']}** — {r['meaning']}  \n{r['imago']}")
                        st.caption(" · ".join(f"{k}: {r[k]}" for k in ("statue", "action", "peg") if r.get(k)))
                        if r["tl"]:
                            st.markdown(f"> *{r['tl']}* · {r['en']}")
        if L["exercise"]:
            st.info(f"Exercise that lives here: {L['exercise']}")


PEACE_RE = re.compile(r"kapayapaan|payapa|malasakit|kapwa|pag-ibig|mahal", re.I)


def drill_cards():
    """Sentences, phrase-bank phrases and words, with the same keys as the browser app so progress is shared."""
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


def page_drill():
    st.caption("PAGSASANAY · DRILL")
    st.title("Say it, then check it")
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
                   "Come back tomorrow, or raise “New cards a day”." if waiting and not everything else
                   "Nothing due here. Tick “include not-yet-due” to practise anyway.")
        if keys and st.button("Go again"):
            st.session_state.drill_sig = None
            st.rerun()
        return
    s = by_key[keys[i]]
    front, back = (s["tl"], s["en"]) if mode.startswith("Tagalog") else (s["en"], s["tl"])
    st.caption(f"{i + 1} / {len(keys)} · box {card(s).get('box') or 'new'}")
    st.markdown(f'<div class="prompt">{front}</div>', unsafe_allow_html=True)
    tags = s["rules"] + ([s["locus"]] if s["locus"] else []) + (["Rose"] if s["rose"] else []) + (["kapayapaan"] if s["peace"] else [])
    st.caption(" · ".join(tags) + ("  ⚠️ check with a teacher" if s.get("unsure") else ""))
    if not st.session_state.shown:
        if st.button("Show", type="primary"):
            st.session_state.shown = True
            st.rerun()
        return
    st.markdown(f'<div class="answer">{back}</div>', unsafe_allow_html=True)
    if s.get("words"):
        with st.expander("Word by word"):
            st.table([{"word": w["word"], "role": w["role"]} for w in s["words"]])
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


# ---------------------------------------------------------------- new rooms
ASPECTS = [("Completed", "naganap"), ("Incompleted", "nagaganap"), ("Contemplated", "magaganap")]


def _norm(t: str) -> str:
    return re.sub(r"[^a-z]", "", (t or "").lower())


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
    st.subheader(f"{w['tl']}  {w.get('baybayin', '')}")
    rel = w.get("relations", {})
    if rel.get("pattern"):
        st.caption("Patterns: " + ", ".join(rel["pattern"]))
    quiz = st.toggle("Quiz me (hide the forms)", key=f"fq-{pick}")
    if not quiz:
        rows = []
        for focus, forms in w["forms"].items():
            row = {"Focus": focus}
            for (a, tl), f in zip(ASPECTS, forms):
                row[f"{a} ({tl})"] = f"{f}  {codes.baybayin(f)}"
            rows.append(row)
        st.table(rows)
    else:
        with st.form(f"forge-{pick}"):
            answers = {}
            for focus, forms in w["forms"].items():
                cols = st.columns(len(ASPECTS) + 1)
                cols[0].markdown(f"**{focus}**")
                for j, ((a, _), f) in enumerate(zip(ASPECTS, forms)):
                    answers[(focus, j)] = (cols[j + 1].text_input(a, key=f"fi-{pick}-{focus}-{j}"), f)
            if st.form_submit_button("Check"):
                ok = sum(1 for v, f in answers.values() if _norm(v) == _norm(f))
                st.write(f"{ok} of {len(answers)} right" + (" · Magaling!" if ok == len(answers) else ""))
                for (focus, j), (v, f) in answers.items():
                    if _norm(v) != _norm(f):
                        st.caption(f"{focus} · {ASPECTS[j][0]}: {f}")
                if ok == len(answers):
                    log_today("correct")
                    save_progress(P)
    ex = [x for x in D["sentences"] if any(pick in (sw.get("links") or []) for sw in x.get("words") or [])][:6]
    if ex:
        st.subheader("In your sentences")
        st.write("\n".join(f"- {x['tl']} · *{x['en']}*" for x in ex))


def _clip(key: str):
    A = D.get("audio") or {}
    f = (A.get("files") or {}).get(key)
    if f:
        path = (HERE / "web" / A["base"] / f).resolve()
        if path.exists():
            return path
    return None


def _tts(text: str):
    """Play the recording made by make_audio.bat; otherwise gTTS when installed (needs the internet)."""
    clip = _clip(codes.audio_key(text))
    if clip:
        st.audio(clip.read_bytes(), format="audio/mp3")
        return
    try:
        from gtts import gTTS  # type: ignore
        import io
        buf = io.BytesIO()
        gTTS(text, lang="tl").write_to_fp(buf)
        st.audio(buf.getvalue(), format="audio/mp3")
    except ImportError:
        st.caption("No recording yet. Double-click make_audio.bat once to record your vault in a real Filipino voice.")
    except Exception as e:  # offline or blocked
        st.caption(f"Could not fetch the sound ({e.__class__.__name__}). make_audio.bat records it for offline use.")


def _syllable_row(text: str):
    """Each syllable as its own little player, so a·a·la is clearly three beats."""
    sylls = [sy for w in text.split() for sy in codes.syllables(w.strip(".,!?;:\"“”()"))]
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
    st.write("Read the English, say the Tagalog out loud, then play it to compare. The microphone scoring lives in the browser app (Chrome or Edge).")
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
    st.caption("A doubled vowel is two beats: aala (a·a·la) is longer than ala (a·la). A hyphen is a catch in the throat, as in pag-ibig.")
    w = st.text_input("Word", "aala", key="syl-in")
    if w.strip():
        _syllable_row(w)
        _tts(w)


def page_pegs():
    st.caption("MGA PEG · THE MAJOR SYSTEM")
    st.title("Numbers become sounds, sounds become pictures")
    st.write("Type a word for its number in both systems and its Baybayin, or a number to find vault words that carry it. Rose is 40 in both.")
    left, right = st.columns([1, 1.2])
    with left:
        q = st.text_input("Word or number", "Rose").strip()
        if q.isdigit():
            exact = [w for w in D["words"] if w.get("major_tl") == q]
            exact_en = [w for w in D["words"] if w.get("major_en") == q]
            starts = [w for w in D["words"] if (w.get("major_tl") or "").startswith(q) and w.get("major_tl") != q][:20]
            st.markdown("**Tagalog-sound pegs:** " + (", ".join(f"{w['tl']} ({w['en']})" for w in exact) or "none yet"))
            st.markdown("**English-sound pegs:** " + (", ".join(f"{w['tl']} ({w['en']})" for w in exact_en) or "none yet"))
            if starts:
                st.markdown("**Longer words that start with it:** " + ", ".join(f"{w['tl']} {w['major_tl']}" for w in starts))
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
    """Leaflet and the province shapes are inlined from app/web, so the map needs no internet (works behind a VPN)."""
    import streamlit.components.v1 as components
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
    html_doc = f"""<style>{css} body{{margin:0}} #m{{height:560px;background:#0b1424}}
    .leaflet-tooltip.t{{background:rgba(11,20,36,.85);color:#f1ead9;border:1px solid #3d5a6c;box-shadow:none;font:12px sans-serif;padding:2px 6px}}
    .leaflet-tooltip.t:before{{display:none}}</style><div id="m"></div>
    <script>{js}</script><script>{geo}</script><script>
    const P = {json.dumps(pts)};
    const map = L.map('m', {{zoomSnap: .25}}); map.attributionControl.setPrefix('');
    const ph = P.filter(p => !p.usa);
    map.fitBounds(L.latLngBounds(ph.map(p => [p.lat, p.lon])).pad(.15));
    L.geoJSON(window.DIWA_GEO, {{style: {{color: '#3d5a6c', weight: .8, fillColor: '#1d3346', fillOpacity: .9}},
      onEachFeature: (f, l) => l.bindTooltip(f.properties.name, {{sticky: true}})}}).addTo(map);
    const h = P.find(p => p.home);
    ph.forEach(p => {{ if (h && p !== h) L.polyline([[h.lat, h.lon], [p.lat, p.lon]], {{color: '#c6a15b', weight: 1.2, opacity: .6, dashArray: '4 4'}}).addTo(map); }});
    P.forEach(p => L.circleMarker([p.lat, p.lon], {{radius: p.home ? 10 : 7, color: '#0b1424', weight: 2, fillColor: p.home ? '#d98a9a' : '#5cc0a8', fillOpacity: 1}})
      .bindTooltip(p.name, {{permanent: true, direction: 'right', offset: [8, 0], className: 't'}}).addTo(map));
    </script>"""
    if hasattr(st, "iframe"):
        st.iframe(html_doc, height=570)
    else:  # older Streamlit
        components.html(html_doc, height=570)


def page_nest():
    st.caption("PUGAD AT MAPA · THE NESTED HEARTH")
    st.title("From the wide world to the hearth")
    st.caption("Places sit inside places, like nesting bowls: the world holds the islands, the islands hold the provinces, the provinces hold your loci.")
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
        st.info("No regional words yet. Notes with type regional-word under rehiyon/ show up here, starting with Kapampangan.")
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
        st.subheader(f"{w['word']}  ·  {w['en']}")
        if w["sounds"]:
            st.caption(w["sounds"])
        if w["tl"]:
            st.markdown(f"Tagalog: **{w['tl']}**  {codes.baybayin(w['tl'])}")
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
        st.info("No phrase notes yet. Notes with type: phrases and a ## Phrases table show up here.")
        return
    names = [x["name"] for x in sets]
    pick = st.selectbox("Set", names, format_func=lambda n: next(f"{x['name']} · {len(x['phrases'])} phrases" + (f" · {x['locus']}" if x["locus"] else "") for x in sets if x["name"] == n))
    cur = next(x for x in sets if x["name"] == pick)
    if cur["summary"]:
        st.caption(cur["summary"])
    if st.toggle("Quiz me (English first)"):
        for n, ph in enumerate(cur["phrases"]):
            with st.expander(ph["en"]):
                st.markdown(f"**{ph['tl']}**  \n{ph['beats']}")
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
        st.info("No study guides yet. Notes with type: study-guide show up here.")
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


{
    "Tahanan · palace": page_palace,
    "Aral · study guides": page_study,
    "Parirala · phrases": page_phrases,
    "Rehiyon · regional words": page_regional,
    "Hurno · verb forge": page_forge,
    "Tinig · listen": page_listen,
    "Mga Peg · major system": page_pegs,
    "Baybayin": page_baybayin,
    "Pugad at Mapa · nest and map": page_nest,
    "Kultura · culture": page_culture,
    "Pagsasanay · drill": page_drill,
    "Exercises": page_exercises,
    "Balarila · grammar": lambda: page_library("grammar"),
    "Salita · words": lambda: page_library("words"),
    "Rose check": page_rose,
}[page]()
