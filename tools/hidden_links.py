#!/usr/bin/env python3
"""Hidden links finder for the TAHANAN Vault (the "connection keeper").

Rose links to almost every note, so the vault health check always says
"everything is within 3 steps of Rose". That is true, but it hides how the
wings connect to EACH OTHER. This tool takes Rose and the index/map notes out
of the graph and asks three questions:

1. Wing bridges: how many direct links join each pair of wings (words,
   kuwento, kasaysayan, rehiyon ...)? Pairs with 0 links are blind spots.
2. Unlinked mentions: which notes name a word that has its own word note
   (in *italics*, the vault's way of writing Tagalog) but never link it?
3. Surprising pairs: which two notes in DIFFERENT wings share rare words
   (TF-IDF cosine) but sit 3 or more steps apart without Rose?

    python tools/hidden_links.py                    # print the report
    python tools/hidden_links.py --write            # also write the vault note
                                                    #   connections/Tulay - hidden links.md
    python tools/hidden_links.py --apply            # add the safe links to the notes
    python tools/hidden_links.py --check            # exit 1 if a generated link broke

--apply writes two kinds of Relations line, and nothing else:
  - words-inside:: [[w]], ...   in sentences, idioms, proverbs, riddles, poems,
    stories, debates and phrase notes, for content words (noun, verb,
    descriptor) written in italics that have their own word note.
  - same-form:: [[w]] · ...     in a Bisaya/Waray/Kapampangan word spelled
    exactly like a Tagalog word note (true twin, shifted cousin or false friend).
  - tl-uses:: [[note]], ...      in a Bisaya/Waray/Kapampangan word: up to 3 riddles,
    idioms, sayings or sentences that use its Tagalog bridge word (tl-word::).
Both lines are rebuilt from scratch on every run, so running twice is a no-op.

Standard library only. Same input gives the same output (sorted, no randomness).
"""
import argparse
import math
import re
import sys
from collections import Counter, defaultdict, deque
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from auto_lines import AUTO_LINE, put_line  # noqa: E402
from vault_health import DEFAULT_VAULT, HUB_TYPES, ROSE, read, resolve  # noqa: E402

OUT_NOTE = "connections/Tulay - hidden links.md"
SKIP_WINGS = {"_templates", "_drafts", "_data", "_media", "_audio", "_fonts"}
# Notes that link to nearly everything: drop them so real structure shows.
EXTRA_HUBS = {ROSE, "Sentence Bank", "Belle"}
STOP = set("""a an the of to in on and or is are was be it this that with for as by at from
not no but if so do does did can will his her their its they you your we our i me my
ang ng sa si ni na ay mga at ko mo niya ka ako ikaw siya kami tayo kayo sila ito iyan iyon
po ba pa din rin lang nga naman kung para may mayroon wala hindi oo dito doon diyan
note notes see also map word words sentence sentences tl en rose guess check teacher
verified type cat tags relations family palace sounds like imago placed""".split())
TOKEN = re.compile(r"[a-zà-ÿñ'-]{3,}")


def wing(path):
    parts = path.split("/")
    return parts[0] if len(parts) > 1 else "(root)"


def clean(body):
    body = re.sub(r"^## (Relations|My palace)\b.*", "", body, flags=re.S | re.M)
    body = re.sub(r"\[\[[^\]]*\]\]", " ", body)
    body = re.sub(r"https?://\S+", " ", body)
    return body.lower()


def build(vault):
    notes, files, _, _ = read(vault)
    keep = {k for k, n in notes.items()
            if not n["private"] and wing(n["path"]) not in SKIP_WINGS}
    hubs = {k for k in keep if notes[k]["meta"].get("type") in HUB_TYPES} | (EXTRA_HUBS & keep)
    core = keep - hubs
    adj = defaultdict(set)
    for a in core:
        for _, t in notes[a]["links"]:
            b = resolve(t, notes, files)
            if b in core and b != a:
                adj[a].add(b)
                adj[b].add(a)
    return notes, files, core, adj


def wing_matrix(notes, core, adj):
    pairs = Counter()
    for a in core:
        for b in adj[a]:
            if a < b:
                wa, wb = sorted((wing(notes[a]["path"]), wing(notes[b]["path"])))
                if wa != wb:
                    pairs[(wa, wb)] += 1
    sizes = Counter(wing(notes[k]["path"]) for k in core)
    return pairs, sizes


def unlinked_mentions(notes, core, adj):
    words = {}
    for k in core:
        m = notes[k]["meta"]
        if m.get("type") == "word":
            tl = (m.get("tl") or k).lower()
            if len(tl) >= 4:
                words[tl] = k
    out = []
    for k in sorted(core):
        if notes[k]["meta"].get("type") == "word":
            continue
        italics = set(re.findall(r"\*([^*\n]{3,40})\*", notes[k]["body"].lower()))
        toks = set()
        for it in italics:
            toks.update(TOKEN.findall(it))
        for t in sorted(toks):
            w = words.get(t)
            if w and w != k and w not in adj[k]:
                out.append((k, w))
    return out


def surprising_pairs(notes, core, adj, top=60):
    docs = {}
    for k in core:
        toks = [t for t in TOKEN.findall(clean(notes[k]["body"])) if t not in STOP]
        if len(toks) >= 12:
            docs[k] = Counter(toks)
    df = Counter()
    for c in docs.values():
        df.update(c.keys())
    n = len(docs)
    vec = {}
    for k, c in docs.items():
        v = {t: (1 + math.log(f)) * math.log(n / df[t]) for t, f in c.items()
             if 2 <= df[t] <= max(3, n // 200)}  # rare-but-shared words only
        norm = math.sqrt(sum(x * x for x in v.values())) or 1
        vec[k] = {t: x / norm for t, x in v.items()}
    inv = defaultdict(list)
    for k, v in vec.items():
        for t, x in v.items():
            inv[t].append((k, x))
    scores = defaultdict(float)
    shared = defaultdict(list)
    for t, lst in inv.items():
        for i in range(len(lst)):
            for j in range(i + 1, len(lst)):
                a, b = sorted((lst[i][0], lst[j][0]))
                if wing(notes[a]["path"]) == wing(notes[b]["path"]):
                    continue
                scores[(a, b)] += lst[i][1] * lst[j][1]
                shared[(a, b)].append(t)
    ranked = []
    for (a, b), s in sorted(scores.items(), key=lambda x: (-x[1], x[0])):
        if len(shared[(a, b)]) < 2 or b in adj[a]:
            continue
        d = distance(adj, a, b, limit=3)
        if d is None or d >= 3:
            ranked.append((s, a, b, sorted(shared[(a, b)], key=lambda t: df[t])[:5], d))
        if len(ranked) >= top:
            break
    return ranked


def distance(adj, a, b, limit=3):
    seen, q = {a: 0}, deque([a])
    while q:
        cur = q.popleft()
        if seen[cur] >= limit:
            continue
        for nxt in adj[cur]:
            if nxt not in seen:
                seen[nxt] = seen[cur] + 1
                if nxt == b:
                    return seen[nxt]
                q.append(nxt)
    return None


def islands(core, adj):
    seen, comps = set(), []
    for k in sorted(core):
        if k in seen:
            continue
        comp, q = [], deque([k])
        seen.add(k)
        while q:
            cur = q.popleft()
            comp.append(cur)
            for nxt in adj[cur]:
                if nxt not in seen:
                    seen.add(nxt)
                    q.append(nxt)
        comps.append(sorted(comp))
    return sorted(comps, key=lambda c: (-len(c), c[0]))


def tulay_links(notes):
    """Links on tulay:: (hand-made) and words-inside:: / same-form:: (auto) lines."""
    out = []
    for k, n in notes.items():
        for line in n["body"].splitlines():
            m = re.match(r"^\s*[-*]\s+(?:tulay|words-inside|same-form|tl-uses)::\s*(.*)$", line)
            if m:
                for t in re.findall(r"\[\[([^\]|#]+)", m.group(1)):
                    out.append((k, t.strip()))
    return out


def report(vault):
    notes, files, core, adj = build(vault)
    pairs, sizes = wing_matrix(notes, core, adj)
    comps = islands(core, adj)
    um = unlinked_mentions(notes, core, adj)
    sp = surprising_pairs(notes, core, adj)
    wings = sorted(w for w, s in sizes.items() if s >= 3)
    zero = [(a, b) for i, a in enumerate(wings) for b in wings[i + 1:] if pairs[(a, b)] == 0]
    return dict(notes=notes, files=files, core=core, adj=adj, pairs=pairs, sizes=sizes,
                comps=comps, um=um, sp=sp, wings=wings, zero=zero)


TEXT_WINGS = {"sentences", "sawikain", "salawikain", "bugtong", "tula", "pahayag",
              "kuwento", "balagtasan", "phrases"}
CONTENT_CATS = {"noun", "verb", "descriptor", "adjective"}
# Counterexamples found by reading the first run: the word note holds only one
# of two common meanings, so a spelling match links the wrong word.
# tayo = "we" vs note "build, set up"; puno = "full" vs "tree"; daan = "hundred"
# vs "road"; talon = "waterfall" vs "jump"; gabi = "taro" vs "night";
# bago = "before" vs "new".
HOMOGRAPHS = {"tayo", "puno", "daan", "talon", "gabi", "bago"}

# Hand-sorted from each note's own `en` field (ABVD / Wiktionary sources in the
# notes). twin = same meaning, cousin = related meaning that drifted,
# false = same spelling, unrelated meaning. All unverified by a teacher.
SAME_FORM_KIND = {
    "oo (Bis)": "twin", "kahoy (Bis)": "twin", "lungsod (Bis)": "twin",
    "layo (Bis)": "cousin", "ulap (Kap)": "cousin", "bukid (Bis)": "cousin",
    "paa (Bis)": "cousin", "sulat (Bis)": "cousin", "buhat (War)": "cousin",
    "baba (Bis)": "cousin", "gamot (War)": "cousin", "bili (Bis)": "cousin",
    "gubat (Bis)": "false", "langgam (Bis)": "false", "aso (Bis)": "false",
    "aso (War)": "false", "pako (Bis)": "false", "daan (Bis)": "false",
    "hain (Bis)": "false", "saka (Bis)": "false", "pila (Bis)": "false",
    "sala (Bis)": "false", "hawak (Bis)": "false", "hiya (War)": "false",
    "lingkod (War)": "false", "lawa (War)": "false", "ate (Kap)": "false",
}
KIND_LABEL = {"twin": "true twin, same meaning", "cousin": "cousin, meaning drifted",
              "false": "false friend, different meaning", None: "not sorted yet"}


def plain_links(body):
    """Links in a note, ignoring the lines this tool writes itself."""
    return {t.strip().lower() for t in re.findall(r"\[\[([^\]|#^]+)", AUTO_LINE.sub("", body))}


USE_ORDER = ("bugtong", "sawikain", "salawikain", "pahayag", "tula", "sentences",
             "kuwento", "balagtasan", "phrases")
MAX_USES = 3


def plan(notes, core):
    words = {}
    for k in core:
        m = notes[k]["meta"]
        if m.get("type") == "word" and m.get("cat") in CONTENT_CATS:
            tl = (m.get("tl") or k).lower()
            if len(tl) >= 4 and tl not in HOMOGRAPHS:
                words[tl] = k
    all_words = {(notes[k]["meta"].get("tl") or k).lower(): k for k in core
                 if notes[k]["meta"].get("type") == "word"}
    lines = defaultdict(list)
    used_in = defaultdict(set)  # Tagalog word note -> text notes that use it
    for k in sorted(core):
        n = notes[k]
        if wing(n["path"]) not in TEXT_WINGS:
            continue
        have = plain_links(n["body"])
        toks = set()
        for it in re.findall(r"\*([^*\n]{3,80})\*", n["body"].lower()):
            toks.update(TOKEN.findall(it))
        found = sorted({words[t] for t in toks if t in words}
                       - {k} - {w for w in words.values() if w.lower() in have})
        if found:
            lines[k].append("- words-inside:: " + ", ".join(f"[[{w}]]" for w in found)
                            + " · auto: same spelling, check the meaning")
        for w in set(found) | {all_words[h] for h in have if h in all_words}:
            used_in[w].add(k)
    for k in sorted(core):
        n = notes[k]
        if n["meta"].get("type") != "regional-word":
            continue
        have = plain_links(n["body"])
        w = all_words.get((n["meta"].get("word") or "").lower())
        if w and w.lower() not in have:
            kind = SAME_FORM_KIND.get(k)
            lines[k].append(f"- same-form:: [[{w}]] · Tagalog has the same spelling: "
                            f"{KIND_LABEL[kind]} · map [[Kambal at linlang]]")
        # Where the Tagalog bridge word is used: riddles, idioms, sentences.
        bridge = re.search(r"^\s*[-*]\s+tl-(?:word|note)::\s*\[\[([^\]|#]+)", n["body"], re.M)
        tw = bridge.group(1).strip() if bridge else None
        if tw in notes and used_in.get(tw):
            uses = sorted(used_in[tw] - {k}, key=lambda t: (USE_ORDER.index(wing(notes[t]["path"])), t))
            uses = [u for u in uses if u.lower() not in have][:MAX_USES]
            if uses:
                lines[k].append(f"- tl-uses:: " + ", ".join(f"[[{u}]]" for u in uses)
                                + f" · where Tagalog uses [[{tw}]]")
    return {k: "\n".join(v) for k, v in lines.items()}


def apply(vault, notes, core):
    lines = plan(notes, core)
    changed = 0
    for k, n in sorted(notes.items()):
        if k not in core and not AUTO_LINE.search(n["body"]):
            continue
        p = vault / n["path"]
        old = p.read_text(encoding="utf-8")
        new = put_line(old, lines.get(k))
        if new != old:
            p.write_text(new, encoding="utf-8")
            changed += 1
    return lines, changed


FRONT = """---
type: "map"
cat: "rule"
tags:
  - g/rule
  - connections
cssclasses:
  - g-rule
verified: "no"
made-by: "hidden-links"
---

"""


def esc(t):
    return t.replace("|", "\\|")


def write_note(vault, r):
    notes, core, adj = r["notes"], r["core"], r["adj"]
    sizes, pairs = r["sizes"], r["pairs"]
    comps = r["comps"]
    lonely = sorted(c[0] for c in comps if len(c) == 1)
    big = [w for w in r["wings"] if w != "(root)"]
    blind = sorted(((a, b) for a, b in r["zero"] if a in big and b in big),
                   key=lambda p: (-sizes[p[0]] * sizes[p[1]], p))
    touch = Counter()
    for (a, b) in pairs:
        touch[a] += 1
        touch[b] += 1
    L = [FRONT, "# Tulay · hidden links\n\n",
         "> [!rule] ⬜ The bridges we have not built yet\n",
         "> [[Rose]] links to almost every note, so every note is close to her. That is the heart of the vault, "
         "but it also hides how the other wings meet each other. This map takes Rose and the index notes out "
         "for a moment and shows what is left: wings that never touch, notes that share rare words but sit far "
         "apart, and words that only Rose holds. Made by `tools/hidden_links.py`; do not edit by hand, "
         "run it again instead.\n\n",
         "## The numbers\n\n| | |\n|---|---|\n",
         f"| Notes in the graph (no Rose, no index notes) | {len(core)} |\n",
         f"| Pieces it falls into without Rose | {len(comps)} (largest {len(comps[0])}) |\n",
         f"| Notes only Rose holds | {len(lonely)} |\n",
         f"| Wing pairs that never link | {len(r['zero'])} of {len(r['wings']) * (len(r['wings']) - 1) // 2} |\n",
         f"| Italic words still not linked to their word note | {len(r['um'])} |\n\n",
         "## Wings and how many other wings they touch\n\n",
         " · ".join(f"{w} {touch[w]}" for w in sorted(big, key=lambda w: (touch[w], w))), "\n\n",
         "The low numbers are the wings to bridge first.\n\n",
         "## Wings that never meet (biggest pairs first)\n\n",
         "Each row is a question to answer with one new note or one `tulay::` line: "
         "*what does a note in this wing have to do with a note in that one?*\n\n",
         "| Wing | Wing | Notes | Notes |\n|---|---|---|---|\n"]
    for a, b in blind[:30]:
        L.append(f"| {a} | {b} | {sizes[a]} | {sizes[b]} |\n")
    L += ["\n## Surprising pairs\n\n",
          "Two notes in different wings that share rare words but are 3 or more steps apart "
          "(without Rose). Read both. If the link is real, add `- tulay:: [[other note]] · why` "
          "under Relations in one of them.\n\n",
          "| Note | Note | Shared words |\n|---|---|---|\n"]
    for s_, a, b, shared, d in r["sp"][:40]:
        L.append(f"| [[{a}]] | [[{b}]] | {esc(', '.join(shared))} |\n")
    by_wing = defaultdict(list)
    for k in lonely:
        by_wing[wing(notes[k]["path"])].append(k)
    L += ["\n## Notes only Rose holds\n\n",
          "These notes link to Rose (or an index) and to nothing else. Give each one a neighbour: "
          "a sentence, an idiom, a place, a station.\n\n"]
    for w in sorted(by_wing):
        L.append(f"- **{w}** ({len(by_wing[w])}): " + ", ".join(f"[[{k}]]" for k in by_wing[w]) + "\n")
    L += ["\n## How to keep the connections\n\n",
          "1. After any big import, run `python tools/hidden_links.py --apply --write`. "
          "It relinks words inside sentences and sayings, and same-spelling cousin words, then rebuilds this map.\n",
          "2. Once a week, pick three surprising pairs. For each, write one Tagalog sentence that uses both notes, "
          "and add a `tulay::` line. A bridge you wrote yourself is remembered; a bridge a script made is only a hint.\n",
          "3. Pick one row of *Wings that never meet* and make one note that belongs to both.\n",
          "4. In Obsidian, search `[\"words-inside\"]` or `tulay::` to see the bridges, "
          "and colour the graph by folder to see which wings stay apart.\n\n",
          "Every bridge ends at home: [[kapayapaan]] · [[Rose]] · [[Connections]] · [[Kambal at linlang]]\n"]
    (vault / OUT_NOTE).write_text("".join(L), encoding="utf-8")
    write_twins(vault, notes, core)


def write_twins(vault, notes, core):
    rows = defaultdict(list)
    for k in sorted(core):
        n = notes[k]
        if n["meta"].get("type") != "regional-word":
            continue
        m = re.search(r"same-form::\s*\[\[([^\]]+)\]\]", n["body"])
        if not m:
            continue
        w = m.group(1)
        rows[SAME_FORM_KIND.get(k)].append((n["meta"].get("word", k), k, n["meta"].get("lang", ""),
                                             n["meta"].get("en", ""), w, notes[w]["meta"].get("en", "")))
    L = [FRONT.replace('made-by: "hidden-links"', 'made-by: "hidden-links"'),
         "# Kambal at linlang · twins and false friends\n\n",
         "> [!rule] ⬜ Same spelling, three kinds of meaning\n",
         "> One example first: Bisaya *gubat* means **war**, Tagalog *gubat* means **forest**. Same letters, "
         "different worlds. Each row below is a word in a cousin language spelled exactly like a Tagalog word. "
         "Some are true twins, some drifted, some only look alike. The meanings come from each note's own "
         "sources (ABVD, Wiktionary, the Kapampangan posts); none is teacher-checked yet ⚠️.\n\n"]
    for kind, title, how in (("false", "Linlang · false friends", "Say both meanings out loud, then make one sentence where the Tagalog meaning is clear."),
                             ("cousin", "Magpinsan · meaning drifted", "Find the thread between the two meanings: body part, place, action."),
                             ("twin", "Kambal · true twins", "One word, two languages. Easy wins."),
                             (None, "Not sorted yet", "Decide: twin, cousin or false friend, then add it to SAME_FORM_KIND in the tool.")):
        if not rows.get(kind):
            continue
        L += [f"## {title}\n\n{how}\n\n| Word | Language | Means there | Tagalog note | Means in Tagalog |\n|---|---|---|---|---|\n"]
        for word, k, lang, en, w, ten in rows[kind]:
            L.append(f"| [[{k}]] | {lang} | {esc(en)} | [[{w}]] | {esc(ten)} |\n")
        L.append("\n")
    L += ["## Why it matters\n\n",
          "Kapwa across islands: a visitor from Cebu who hears *gubat* thinks of war, a Tagalog speaker thinks of trees. "
          "Knowing the false friends is a small act of peace: you hear what the other person means, not what you expected.\n\n",
          "Practise: [[ex-51 Linlang]] (which shore? two meanings, drifted cousins, a peace line).\n\n",
          "Peace word: [[kapayapaan]] · home: [[Rose]] · more: [[Cousin words]] · [[Mix-ups]] · [[Tulay - hidden links]]\n"]
    (vault / "connections/Kambal at linlang.md").write_text("".join(L), encoding="utf-8")


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--vault", default=str(DEFAULT_VAULT))
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--apply", action="store_true")
    ap.add_argument("--write", action="store_true")
    args = ap.parse_args(argv)
    vault = Path(args.vault)
    if args.apply:
        notes, _, core, _ = build(vault)
        lines, changed = apply(vault, notes, core)
        print(f"apply: {len(lines)} notes carry an auto line, {changed} files changed")
    r = report(vault)
    if args.write:
        write_note(vault, r)
    tl = tulay_links(r["notes"])
    broken = [(a, b) for a, b in tl if resolve(b, r["notes"], r["files"]) is None]
    if args.check:
        lines = plan(r["notes"], r["core"])
        stale = [k for k in r["core"] if bool(AUTO_LINE.search(r["notes"][k]["body"])) != (k in lines)]
        if stale:
            print(f"STALE auto lines in {len(stale)} notes, e.g. {sorted(stale)[:5]}: run --apply")
            return 1
    print(f"Notes in the graph without Rose and hubs: {len(r['core'])}")
    print(f"Islands (pieces that fall apart without Rose): {len(r['comps'])}; "
          f"largest {len(r['comps'][0])}; single notes {sum(len(c) == 1 for c in r['comps'])}")
    print(f"Wing pairs with no direct link: {len(r['zero'])} of "
          f"{len(r['wings']) * (len(r['wings']) - 1) // 2}")
    print(f"Unlinked mentions: {len(r['um'])}")
    print(f"Surprising pairs: {len(r['sp'])}")
    print(f"tulay:: links: {len(tl)} (broken {len(broken)})")
    for s, a, b, shared, d in r["sp"][:25]:
        print(f"  {s:.2f}  {a}  <->  {b}   [{', '.join(shared)}]")
    if args.check and broken:
        for a, b in broken:
            print(f"BROKEN tulay in {a}: [[{b}]]")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
