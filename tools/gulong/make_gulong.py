#!/usr/bin/env python3
"""Write the Gulong ng Loob (seventh module) notes and data into the vault.

    python3 tools/gulong/make_gulong.py          # write
    python3 tools/gulong/make_gulong.py --check  # exit 1 if anything would change

Writes gulong/Gulong ng Loob.md (the hub), gulong/Gulong ni Rose.md (the Rose wheel) and
_data/gulong/gulong.json, which app/build_data.py reads into data.gulong. Only notes that
carry `made-by: "gulong"` are overwritten. Same input, same output: running it twice
changes nothing.
"""
import argparse, json, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from gulong_data import LETTERS, ROSE_WHEEL, ROSE_PEG, ROSE_LETTERS, SOURCES, RELATIONS, LADDER, LADDER_SOURCES, GATES, SCENES, SCENE_SOURCES

VAULT = HERE.parent.parent / "TAHANAN Vault"
DIR = VAULT / "gulong"
JSON = VAULT / "_data" / "gulong" / "gulong.json"
MARK = 'made-by: "gulong"\n'


def words():
    return {p.stem for p in (VAULT / "words").glob("*.md")}


def front(title):
    return (f'---\ntype: "gulong"\ncat: "noun"\ntags:\n  - gulong\n  - memory-wheel\ncssclasses:\n  - g-noun\n'
            f'verified: "no"\n{MARK}---\n\n# {title}\n')


def cite(t, u):
    return f"[{t}]({u})" if u else t


def hub():
    L = [front("Gulong ng Loob"),
         "> [!noun] ☸️ The seventh module · the wheel of the inner self",
         "> One thing sits in the centre. A ring of Baybayin letters turns around it. In each letter you keep one "
         "vivid picture about the centre. Turn the ring and you walk around the thing you love, one letter at a time.",
         "",
         "## In plain words",
         "",
         "A memory wheel is a memory palace bent into a circle. The centre is the subject (here, first of all, "
         "[[Rose]]). The letters around it are the places. You visit every letter in order, so your mind never has "
         "to search for the next spot, and you cannot drift: there is always one more letter to fill.",
         "",
         "*Loob* is the inside of a person: the self that feels, decides and keeps faith (see [[loob]] and "
         "[[Kapwa - shared self]]). The wheel is called *Gulong ng Loob* because what you put on it is what you "
         "carry inside.",
         "",
         "## One example first",
         "",
         "Rose is in the centre (peg **40**). The ring stops on ᜆ *ta* (digit 1). The word there is [[tahanan]]:",
         "",
         "> *Nasa tahanan ang puso ko, kasama si Rose.*",
         "> My heart is at home, with Rose.",
         "",
         "## The ring",
         "",
         "| Letter | Sound | Major digit |",
         "|---|---|---|"]
    for g, s, ons, d in LETTERS:
        L.append(f"| {g} | {s} | {d or '–'} |")
    L += ["",
          f"Rose is **{ROSE_PEG}** in both Major Systems (r = 4, s = 0), so ᜍ *ra* and ᜐ *sa* are her two letters "
          "on the ring. Letters with no digit (the vowels, *ya*, *wa*) are free, as in [[Major System]].",
          "",
          "## The four ways to turn it",
          "",
          "1. **Ikot** (one wheel): a centre and its eighteen letters. The Rose wheel is [[Gulong ni Rose]]; any word "
          "in the vault can sit in the centre, and the app fills the letters from its links on the Tagalog Tree.",
          "2. **Pihit** (two wheels): letters outside, Net relations inside. Two things you know (a letter and a "
          "relation) give you a third: turn to ᜋ *ma* and *kasalungat* and the wheel asks *Ano ang kasalungat ng "
          "mahal?* (answer: [[mura]], cheap, in the price sense). This is Ramon Llull's art of combination with your "
          "own words. The six relations:",
          "",
          "   | Inner ring | English | The question |",
          "   |---|---|---|",
          *[f"   | *{lab}* | {en} | *{q.format(w='…')}* |" for _, lab, en, q, _k in RELATIONS],
          "",
          "3. **Hagdan** (the ladder): Virgilio Enriquez's eight levels of relating to others, from *pakikitungo* "
          "(civility) to *pakikiisa* (being one with), with Rose on the top rung. Bruno's wheels climb a ladder to "
          "oneness; this is a Filipino ladder that does the same. See [[Hagdan ng Kapwa]].",
          "4. **Tatlong Pintuan** (three gates): a habit wheel. Before you speak, a sentence passes three gates: "
          "*Totoo ba? Mabuti ba ang hangarin? Kailangan ba?* (Is it true? Is it meant well? Is it needed?). "
          "See [[Tatlong Pintuan]].",
          "",
          "## How to turn it (two minutes)",
          "",
          "1. Sit still. Picture the centre: Rose's face, or the word you chose.",
          "2. Go to the first letter, ᜀ *a*. See the picture there and say its sentence aloud.",
          "3. Move one letter on. Do not skip; the order is the point.",
          "4. Where a letter is empty, make your own picture. A funny, strange or loving one sticks best.",
          "5. Stop at the last letter, ᜑ *ha*, and come back to the centre.",
          "",
          "## Sources",
          ""]
    L += [f"- {cite(t, u)}" for t, u in SOURCES]
    L += ["- Where this differs from Bruno: his wheels used 30 Latin, Greek and Hebrew letters; this one uses the "
          "Baybayin letters, so the ring is also a reading lesson.",
          "",
          "## Relations",
          "",
          "- wheel:: [[Gulong ni Rose]]",
          "- ladder:: [[Hagdan ng Kapwa]]",
          "- gates:: [[Tatlong Pintuan]]",
          "- letters:: [[Baybayin]]",
          "- pegs:: [[Major System]]",
          "- tree:: [[Tagalog Tree]]",
          "- theme:: [[kapayapaan]], [[loob]]",
          "- person:: [[Rose]]",
          ""]
    return "\n".join(L)


def rose_note(have):
    L = [front("Gulong ni Rose"),
         "> [!noun] 🌹 The Rose wheel",
         f"> Rose sits in the centre, peg **{ROSE_PEG}**. Each Baybayin letter holds one word, one sentence for her "
         "and one picture to see. Walk it from ᜀ to ᜑ.",
         "",
         "| Letter | Digit | Word | Say it | English | See it |",
         "|---|---|---|---|---|---|"]
    for g, s, ons, d in LETTERS:
        w, tl, en, img = ROSE_WHEEL[s]
        assert w in have, f"Rose wheel word {w} has no note in words/"
        assert any(w.startswith(o) for o in ons), f"{w} does not start with {s}"
        mark = " 🌹" if s in ROSE_LETTERS else ""
        L.append(f"| {g} {s}{mark} | {d or '–'} | [[{w}]] | *{tl}* | {en} | {img} |")
    L += ["",
          "🌹 ᜍ *ra* and ᜐ *sa* are Rose's own letters: r = 4, s = 0, her peg 40.",
          "",
          "⚠️ The sentences are my own and not yet checked by a native speaker. They praise, plan or ask; none "
          "states a fact about Rose's life.",
          "",
          "## Make it yours",
          "",
          "Change any picture that does not feel true. In the app (Seven modules → Gulong ng Loob) your own picture "
          "and sentence for each letter are saved in the browser and shown beside these.",
          "",
          "## Relations",
          "",
          "- hub:: [[Gulong ng Loob]]",
          "- letters:: [[Baybayin]]",
          "- person:: [[Rose]]",
          ""]
    return "\n".join(L)


def ladder_note():
    L = [front("Hagdan ng Kapwa"),
         "> [!noun] 🪜 The ladder of kapwa",
         "> Eight ways of being with another person, from the politeness you give a stranger to being one with "
         "someone. Climb it one rung at a time. Rose stands on the top rung.",
         "",
         "## In plain words",
         "",
         "*Kapwa* is the self you share with others (see [[Kapwa - shared self]]). Virgilio Enriquez listed eight "
         "levels of interaction, and they are not only ideas: people really act differently at each one. In Giordano "
         "Bruno's memory wheels you climb a ladder toward oneness; here the ladder is a Filipino one, and its top "
         "rung, *pakikiisa*, means being one with.",
         "",
         "## One example first",
         "",
         "At the palengke you say *Magandang umaga po* to the vendor: that is **pakikitungo**, the first rung. With "
         "Rose you say *Kasama mo ako, anuman ang mangyari* (I am with you, whatever happens): that is "
         "**pakikiisa**, the last.",
         "",
         "## The eight rungs (lowest first)",
         "",
         "| Rung | Level | Enriquez's gloss | In plain words | Outsider or one of us | Say it | Who |",
         "|---|---|---|---|---|---|---|"]
    for i, (tl, gloss, plain, grp, say, en, who) in enumerate(LADDER, 1):
        g = {"ibang-tao": "ibang-tao (outsider)", "hindi ibang-tao": "hindi ibang-tao (one of us)"}.get(grp, "–")
        L.append(f"| {i} | **{tl}** | {gloss} | {plain} | {g} | *{say}* ({en}) | {who} |")
    L += ["",
          "**Outsider or one of us:** Carmen Santiago's study of food-sharing among middle-class families in "
          "Bulacan sorts five of the levels into *ibang-tao* (outsider) and *hindi ibang-tao* (one of us). The "
          "other three she does not place, so they are left blank here.",
          "",
          "⚠️ The plain words, the phrases and the *Who* column are my own; the phrases are not speaker-checked.",
          "",
          "## How to climb it",
          "",
          "1. Start at the bottom. Say the phrase aloud and picture someone you meet at that level.",
          "2. Give that person a codename, never a real name (people here stay private).",
          "3. Climb one rung. Ask: who is here for me? What would I say?",
          "4. At the top, say Rose's line slowly. End on *kapayapaan*.",
          "",
          "## Sources",
          ""]
    L += [f"- {cite(t, u)}" for t, u in LADDER_SOURCES]
    L += ["- My viewpoint: I am reading these as a learner from outside; a Filipino reader may place the rungs "
          "differently. Enriquez warns against reducing Filipino values to *pakikisama* alone.",
          "",
          "## Relations",
          "",
          "- hub:: [[Gulong ng Loob]]",
          "- concept:: [[Kapwa - shared self]], [[kapwa]], [[loob]]",
          "- theme:: [[kapayapaan]]",
          "- person:: [[Rose]]",
          ""]
    return "\n".join(L)


def gates_note():
    L = [front("Tatlong Pintuan"),
         "> [!noun] 🚪 The three gates of speech",
         "> Before a sentence leaves your mouth it passes three gates. If it stops at any gate, you stay quiet, and "
         "feel good about it. If it passes all three, you speak.",
         "",
         "## One example first",
         "",
         "You heard that a neighbour owes money: *May utang daw ang kapitbahay natin.* The little word "
         "[[daw]] says you only heard it. Gate one, *Totoo ba?*, asks if you know it is true. You don't, so you "
         "stay quiet.",
         "",
         "## The gates",
         "",
         "| Gate | Tagalog | English | Passes | Stops |",
         "|---|---|---|---|---|"]
    for i, (tl, en, yes, no) in enumerate(GATES, 1):
        L.append(f"| {i} | *{tl}* | {en} | {yes} | {no} |")
    L += ["",
          "The signs come from the speech wheel in Martin Faulks' talk on Bruno's memory wheels (feather for truth, "
          "stone for falsehood; heart for good intent, lightning for malice; open hand for needed, cross for not). "
          "The Tagalog wording of the gates is mine ⚠️.",
          "",
          "## Practice scenes",
          "",
          "| Where | You want to say | True? | Meant well? | Needed? | Then | Better |",
          "|---|---|---|---|---|---|---|"]
    yn = lambda b: "oo" if b else "hindi"
    for where, tl, en, (t, k, n), why, better, src in SCENES:
        then = "**Magsalita** (speak)" if (t and k and n) else "**Manahimik** (stay quiet)"
        cite_s = f" ({cite(*SCENE_SOURCES[src])})" if src else ""
        L.append(f"| {where} | *{tl}* ({en}) | {yn(t)} | {yn(k)} | {yn(n)} | {then} | {('*' + better + '*') if better and not better.startswith('(') else better}{cite_s} |")
    L += ["",
          "## How to rehearse",
          "",
          "1. Sit still and feel the wish to speak: *Gusto kong magsalita.*",
          "2. Walk the sentence through the gates, one at a time. Answer each one honestly: *oo* or *hindi*.",
          "3. If a gate stops it, stay quiet and feel good about the quiet. Then say the better line, if there is one.",
          "4. If it passes all three, say it aloud.",
          "5. Ten or twenty turns a day make it a habit, the talk says. This is how *kapayapaan* starts: in the mouth.",
          "",
          "⚠️ Scenes, verdicts and better lines are my own unless a source is named; not speaker-checked.",
          "",
          "## Relations",
          "",
          "- hub:: [[Gulong ng Loob]]",
          "- words:: [[daw]], [[utang]], [[luto]], [[asin]], [[subok]], [[lamay]], [[ingat]], [[ulan]]",
          "- theme:: [[kapayapaan]], [[loob]]",
          "- person:: [[Rose]]",
          ""]
    return "\n".join(L)


def data():
    return {
        "made_by": "tools/gulong/make_gulong.py",
        "letters": [{"glyph": g, "syl": s, "onsets": list(ons), "digit": d} for g, s, ons, d in LETTERS],
        "relations": [{"key": k, "label": lab, "en": en, "q": q, "keys": list(ks)} for k, lab, en, q, ks in RELATIONS],
        "ladder": [{"tl": t, "gloss": g, "plain": p, "group": gr, "say": sy, "en": e, "who": w}
                   for t, g, p, gr, sy, e, w in LADDER],
        "ladder_sources": [t for t, _ in LADDER_SOURCES],
        "gates": [{"tl": t, "en": e, "yes": y, "no": n} for t, e, y, n in GATES],
        "scenes": [{"where": w, "tl": t, "en": e, "pass": list(p), "why": why, "better": b,
                    "source": SCENE_SOURCES[src][0] if src else ""} for w, t, e, p, why, b, src in SCENES],
        "rose": {"peg": ROSE_PEG, "letters": list(ROSE_LETTERS),
                 "wheel": [{"syl": s, "word": ROSE_WHEEL[s][0], "tl": ROSE_WHEEL[s][1], "en": ROSE_WHEEL[s][2],
                            "image": ROSE_WHEEL[s][3]} for _, s, _, _ in LETTERS]},
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args()
    have = words()
    assert len({s for _, s, _, _ in LETTERS}) == len(LETTERS) == len(ROSE_WHEEL)
    out = {DIR / "Gulong ng Loob.md": hub(), DIR / "Gulong ni Rose.md": rose_note(have),
           DIR / "Hagdan ng Kapwa.md": ladder_note(),
           DIR / "Tatlong Pintuan.md": gates_note(),
           JSON: json.dumps(data(), ensure_ascii=False, indent=1) + "\n"}
    changed = []
    for p, text in out.items():
        old = p.read_text(encoding="utf-8") if p.exists() else None
        if old == text:
            continue
        if old is not None and p.suffix == ".md" and MARK not in old:
            sys.exit(f"{p} exists and was not made by this script; not touching it")
        changed.append(p)
        if not a.check:
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(text, encoding="utf-8")
    for p in changed:
        print(("would change " if a.check else "wrote ") + str(p.relative_to(VAULT)))
    if a.check and changed:
        sys.exit(1)
    if not changed:
        print("gulong: up to date")


if __name__ == "__main__":
    main()
