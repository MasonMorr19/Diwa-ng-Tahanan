"""Theme sentence banks + bank totals, from TAHANAN Vault/_data/tatoeba/tags.tsv.

  python3 tools/make_theme_banks.py

Writes sentence-bank/"Bank - <theme>.md" for each THEME below (matched on the
English side by word, so no grammar guessing), then refreshes every count that
depends on tags.tsv: total: in each grammar bank, the hub table in
Sentence Bank.md and the "- bank::" line in each grammar note.
Same input gives the same output (rows are sorted, no randomness).
"""
import csv, re, pathlib, collections

ROOT = pathlib.Path(__file__).resolve().parent.parent
V = ROOT / "TAHANAN Vault"
TSV = V / "_data" / "tatoeba" / "tags.tsv"
SHOW = 24

THEMES = [
    # name, theme tag, english regex, blurb, palace loci, related notes, make-it-yours lines
    ("Work and labour", "work",
     r"work|works|worked|working|job|jobs|farm|farmer|farmers|field|fields|harvest|boss|salary|wage|wages|paid|pay|strike|union|factory|worker|workers|employ\w*|office|busy|tired",
     "work, jobs, farms, pay and being tired at the end of the day",
     ["Stockton", "Delano", "Hawaii", "Cabagan"],
     ["trabaho", "welga", "unyon", "sakada", "Welga ng Delano 1965", "Unang sakada 1906"],
     ["Rewrite one sentence as something a manong in [[Stockton]] might say after the asparagus season.",
      "Change the worker to a sakada in [[Hawaii]] and the place to a sugar field.",
      "Say one at the [[Delano]] stair for solidarity, then end with *kapayapaan*."]),
    ("Sea and fishing", "sea",
     r"sea|seas|ocean|fish|fishing|fisherman|fishermen|boat|boats|ship|ships|shore|beach|waves?|island|islands|shrimp|swim|swimming|port|harbou?r|sail\w*|lake|river",
     "the sea, boats, fish, islands and the shore",
     ["Morro Bay", "Saint Malo", "Siargao", "Palawan", "Boracay"],
     ["dagat", "bangka", "barko", "isda", "hipon", "latian", "Saint Malo 1915", "Paglapag 1587"],
     ["Put one sentence on the shore at [[Morro Bay]], where the galleon landed in 1587.",
      "Swap the fish for *hipon* and the place for the marsh village of [[Saint Malo]].",
      "Say one at [[Siargao]] and picture the boat coming in."]),
    ("Travel and transport", "travel",
     r"car|cars|bus|buses|train|trains|plane|planes|airport|travel\w*|trip|trips|ticket|tickets|drive|drove|driving|taxi|bicycle|bike|station|road|roads|journey|flight|abroad|visa|passport|subway|traffic",
     "getting around: buses, trains, planes, tickets, roads and going abroad",
     ["Maynila", "San Francisco", "Hawaii", "Pinellas Park"],
     ["dyip", "tren", "barko", "sakay", "Loanword roads"],
     ["Turn one sentence into a jeepney ride ([[dyip]]) across [[Maynila]].",
      "Make it the boat trip from Manila to [[Hawaii]] in 1906.",
      "Say where Rose would go first if she flew to [[San Francisco]]."]),
    ("Family", "family",
     r"mother|mom|mum|father|dad|parents?|brothers?|sisters?|sons?|daughters?|family|families|grandmother|grandfather|grandma|grandpa|uncle|aunt|cousins?|wife|husband|child|children|baby|siblings?",
     "parents, children, brothers, sisters and the wider family",
     ["Bulacan", "Pasig", "Stockton", "Los Angeles"],
     ["kapatid", "pamilya", "anak", "nanay", "tatay", "Kapwa - shared self", "Respect ladder"],
     ["Rewrite one sentence about Rose's family at the [[Bulacan]] hearth.",
      "Add *po* where an elder is speaking (see [[Respect ladder]]).",
      "Picture a family table in Little Manila, [[Stockton]], and say it there."]),
    ("Weather and seasons", "weather",
     r"rain|raining|rained|rainy|snow\w*|wind|windy|weather|hot|cold|sun|sunny|cloud\w*|storm\w*|typhoon|summer|winter|spring|autumn|fall|season|seasons|warm|humid|temperature|umbrella",
     "rain, heat, wind, storms and the seasons",
     ["Tacloban", "Baguio", "Hawaii", "Saint Malo"],
     ["ulan", "init", "lamig", "hangin", "araw", "Limbúlan", "Time river"],
     ["Say one sentence about the cool air of [[Baguio]] and one about the heat of a sugar field in [[Hawaii]].",
      "Put a storm sentence at [[Saint Malo]], the village the 1915 hurricane took.",
      "Rewrite one as a message to Rose: is it raining where she is?"]),
    ("Remembering and home", "remember",
     r"remember\w*|forg[eo]t\w*|memor\w*|home|house|houses|letters?|photos?|pictures?|past|history|miss|missed|childhood|old days|grew up|hometown|return\w*",
     "remembering, home, letters, photos and the past",
     ["San Francisco", "Los Angeles", "Pasig", "Pinellas Park"],
     ["alaala", "tahanan", "bahay", "sulat", "larawan", "pamana", "I-Hotel 1977"],
     ["Rewrite one as a line on the mural in Historic Filipinotown ([[Los Angeles]]).",
      "Make it something a tenant of the International Hotel ([[San Francisco]]) would remember.",
      "Say one at [[Pasig]], Rose's home station, and end with *tahanan*."]),
    ("Peace and fairness", "peace",
     r"peace|peaceful|fair|unfair|justice|rights|law|laws|free|freedom|vote|voted|equal|war|wars|fight|fought|forgive\w*|friends?|together|help|helped|helping",
     "peace, fairness, rights, helping and making up after a quarrel",
     ["Delano", "Caloocan", "Tacloban", "Pasig"],
     ["kapayapaan", "katarungan", "kapwa", "tulong", "Dialectics", "Diplomacy web"],
     ["Take one sentence about a fight and answer it with one about peace.",
      "Put a fairness sentence at [[Delano]] beside the 1965 strike.",
      "End every practice on *kapayapaan*, the word this whole palace walks toward."]),
]


# Rows matching CORE are shown first; EXCLUDE drops rows by their Tagalog side.
CORE = {
    "work": r"work\w*|job|farm\w*|harvest|wages?|strike|union|factory|workers?",
    "sea": r"sea|ocean|boats?|ships?|shrimp|fish\w*|waves?|shore|island",
    "travel": r"bus|train|plane|airport|ticket|taxi|travel\w*|trip|car",
    "family": r"mother|father|parents?|family|brother|sister|grandmother|grandfather",
    "weather": r"rain\w*|wind\w*|storm|typhoon|hot|sunny|weather|snow\w*",
    "remember": r"remember\w*|forg[eo]t\w*|memor\w*|home|letters?|photos?|miss",
    "peace": r"peace\w*|fair|unfair|justice|rights|freedom|equal|forgive\w*|war|vote",
}
EXCLUDE = {"weather": r"\bsipon\b"}
NOTES = {
    "weather": "*Cold* is two words in Tagalog: **sipon** is the cold you catch, **lamig** / *malamig* is the cold in the air. Rows about catching a cold are left out of this bank; see [[Mix-ups]] for more words where English and Tagalog split differently.",
    "peace": "Tagalog often says peace through people, not abstractions: *tulong* (help), *kaibigan* (friend), *magkasama* (together). That is why helping and friendship sentences sit here beside *kapayapaan* and *katarungan*.",
}


def read_rows():
    with open(TSV, encoding="utf-8") as f:
        return list(csv.DictReader(f, delimiter="\t", quoting=csv.QUOTE_NONE))


def cite(r):
    i = r["tgl_id"]
    if i.startswith("laser-"):
        return f"[LASER {i[6:]}](https://github.com/facebookresearch/LASER/tree/main/data/tatoeba/v1)"
    return f"[#{i}](https://tatoeba.org/en/sentences/show/{i})"


def cell(s):
    return s.replace("|", "\\|")


def exists(name):
    return any(V.rglob(f"{name}.md"))


def words(r, names):
    ws = [w for w in r["words"].split(",") if w and w in names]
    return ", ".join(f"[[{w}]]" for w in ws) or "·"


def theme_note(th, rows, names, have):
    name, tag, rx, blurb, loci, related, mine = th
    pat = re.compile(r"\b(?:" + rx + r")\b", re.I)
    ex = re.compile(EXCLUDE[tag], re.I) if tag in EXCLUDE else None
    core = re.compile(r"\b(?:" + CORE[tag] + r")\b", re.I)
    hits = [r for r in rows if pat.search(r["english"]) and not (ex and ex.search(r["tagalog"]))]
    pool = [r for r in hits if len(r["tagalog"]) <= 70]
    pool.sort(key=lambda r: (not core.search(r["english"]), -len([w for w in r["words"].split(",") if w in names]),
                             len(r["tagalog"]), r["tagalog"]))
    show, seen = [], set()
    for r in pool:
        k = r["tagalog"].lower().rstrip(".!?")
        if k in seen:
            continue
        seen.add(k); show.append(r)
        if len(show) == SHOW:
            break
    rel = [n for n in related if have(n)]
    L = ["---", 'type: "sentence-bank"', f'theme: "{tag}"', f"total: {len(hits)}",
         f"shown: {len(show)}", 'source: "Tatoeba (CC BY 2.0 FR)"', "tags:",
         "  - sentence-bank", f"  - {tag}", 'verified: "no"', "---", "",
         f"# Bank - {name}", "",
         f"> [!example] 🟫 Sentence bank · {name.lower()}",
         f"> {len(hits)} Tatoeba sentences talk about {blurb}. The {len(show)} below are short ones that use the most vault words.",
         "> Community-written and matched by English word, not by a person: a few may sound stiff. Check with a speaker before you trust one.",
         ""] + ([f"> [!tip] {NOTES[tag]}", ""] if tag in NOTES else []) + ["## Sentences", "",
         "| # | Tagalog | English | Vault words | Tatoeba |", "|---|---|---|---|---|"]
    for i, r in enumerate(show, 1):
        L.append(f"| {i} | {cell(r['tagalog'])} | {cell(r['english'])} | {words(r, names)} | {cite(r)} |")
    L += ["", "## Where it lives in the palace", "",
          "These loci carry this theme, so a sentence from here has a home there: "
          + ", ".join(f"[[{l}]]" for l in loci) + ".", "", "## Make it yours", ""]
    L += [f"- [ ] {m}" for m in mine]
    L += ["", "## Relations", "", "- hub:: [[Sentence Bank]]",
          "- loci:: " + ", ".join(f"[[{l}]]" for l in loci)]
    if rel:
        L.append("- related:: " + ", ".join(f"[[{n}]]" for n in rel))
    L += ["- person:: [[Rose]]", ""]
    return "\n".join(L), len(hits)


def sub(path, pattern, repl, count=1):
    t = path.read_text(encoding="utf-8")
    n = re.sub(pattern, repl, t, count=count, flags=re.M)
    if n != t:
        path.write_text(n, encoding="utf-8", newline="\n")


def main():
    rows = read_rows()
    names = {p.stem for p in (V / "words").glob("*.md")}
    cache = {}
    def have(n):
        if n not in cache:
            cache[n] = exists(n)
        return cache[n]
    out = V / "sentence-bank"
    made = []
    for th in THEMES:
        text, n = theme_note(th, rows, names, have)
        (out / f"Bank - {th[0]}.md").write_text(text, encoding="utf-8", newline="\n")
        made.append((th[0], n, th[3]))
    count = collections.Counter(t for r in rows for t in r["grammar"].split(",") if t)
    for p in sorted(out.glob("Bank - *.md")):
        t = p.read_text(encoding="utf-8")
        m = re.search(r'^grammar: "(.+)"$', t, re.M)
        if not m:
            continue
        g = m.group(1); n = count[g]
        sub(p, r"^total: \d+$", f"total: {n}")
        sub(p, r"^> \d+ Tatoeba sentences matched", f"> {n} Tatoeba sentences matched")
        hub = V / "Sentence Bank.md"
        sub(hub, r"^\| \[\[Bank - " + re.escape(g) + r"\]\] \| \[\[" + re.escape(g) + r"\]\] \| \d+ \|$",
            f"| [[Bank - {g}]] | [[{g}]] | {n} |")
        for gp in (V / "grammar").glob(f"{g}.md"):
            sub(gp, r"^- bank:: \[\[Bank - " + re.escape(g) + r"\]\] \(\d+ Tatoeba sentences\)$",
                f"- bank:: [[Bank - {g}]] ({n} Tatoeba sentences)")
    for name, n, blurb in made:
        sub(V / "Sentence Bank.md", r"^\| \[\[Bank - " + re.escape(name) + r"\]\] \| \d+ \|",
            f"| [[Bank - {name}]] | {n} |")
        print(f"{name}: {n}")
    print("rows", len(rows))


if __name__ == "__main__":
    main()
