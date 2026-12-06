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
st.markdown(
    """<style>
    .block-container{padding-top:2rem}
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
    ["Tahanan · palace", "Pagsasanay · drill", "Hurno · verb forge", "Tinig · listen", "Exercises",
     "Mga Peg · major system", "Baybayin", "Pugad at Mapa · nest and map", "Kultura · culture",
     "Balarila · grammar", "Salita · words", "Rose check"],
)
due_n = sum(1 for s in D["sentences"] if is_due(s))
st.sidebar.metric("Due today", due_n)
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
    cols = st.columns(5)
    rc = D["rose_check"]["score"]
    cols[0].metric("Due today", due_n)
    cols[1].metric("Sentences", c["sentences"])
    cols[2].metric("Exercises", c["exercises"])
    cols[3].metric("Stations filled", f"{c['stations_filled']}/{c['stations']}")
    cols[4].metric("Tied to Rose", f"{rc['tied']}/{rc['total']}")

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
        if L["exercise"]:
            st.info(f"Exercise that lives here: {L['exercise']}")


def page_drill():
    st.caption("PAGSASANAY · SENTENCE DRILL")
    st.title("Say it, then check it")
    rules = sorted({r for s in D["sentences"] for r in s["rules"]})
    a, b, cc, d = st.columns(4)
    rule = a.selectbox("Rule", ["All"] + rules)
    locus = b.selectbox("Locus", ["All"] + [L["name"] for L in D["loci"]])
    mode = cc.selectbox("Direction", ["Tagalog → English", "English → Tagalog"])
    with d:
        only_rose = st.checkbox("with Rose")
        only_peace = st.checkbox("peace words")
        everything = st.checkbox("include not-yet-due")
    pool = [s for s in D["sentences"] if s["en"]
            and (rule == "All" or rule in s["rules"]) and (locus == "All" or s["locus"] == locus)
            and (not only_rose or s["rose"]) and (not only_peace or s["peace"])]
    queue = [s for s in pool if everything or is_due(s)]
    sig = (rule, locus, only_rose, only_peace, everything)
    if st.session_state.get("drill_sig") != sig:
        random.shuffle(queue)
        queue.sort(key=lambda s: card(s).get("box", 0))
        st.session_state.update(drill_sig=sig, drill_q=[s["key"] for s in queue], drill_i=0, shown=False, right=0)
    keys = st.session_state.drill_q
    by_key = {s["key"]: s for s in D["sentences"]}
    i = st.session_state.drill_i
    st.caption(f"{len(queue)} due of {len(pool)} in this set")
    if i >= len(keys):
        st.success(f"Tapos na! {st.session_state.right} right. Rose would be proud." if keys else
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
    st.caption(" · ".join(tags) + ("  ⚠️ check with a teacher" if s["unsure"] else ""))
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


def _tts(text: str):
    """Play text with gTTS when it is installed (needs the internet). Otherwise say how to listen."""
    try:
        from gtts import gTTS  # type: ignore
        import io
        buf = io.BytesIO()
        gTTS(text, lang="tl").write_to_fp(buf)
        st.audio(buf.getvalue(), format="audio/mp3")
    except ImportError:
        st.caption("For sound here, run `py -m pip install gTTS`. The browser app's Tinig room speaks without it.")
    except Exception as e:  # offline or blocked
        st.caption(f"Could not fetch the sound ({e.__class__.__name__}).")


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
    st.write("If you see empty boxes, install the free Noto Sans Tagalog font.")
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


def page_nest():
    st.caption("PUGAD AT MAPA · THE NESTED HEARTH")
    st.title("Zoom in until you reach her door")
    loci = [L for L in D["loci"] if (L.get("geo") or {}).get("lat") is not None]
    if loci:
        st.map([{"lat": L["geo"]["lat"], "lon": L["geo"]["lon"]} for L in loci], zoom=4)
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


{
    "Tahanan · palace": page_palace,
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
