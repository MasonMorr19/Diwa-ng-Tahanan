"""What goes on each monthsary tile. Rose is the only person named. Nothing from people/ notes.

A tile is a dict:
  kicker  small label at the top          title  Tagalog headline       sub  English line
  script  big Baybayin line (optional)    rows   [(text, english, chip)] chip: TL BIS KAP BAY EN
  note    one plain-words paragraph       rose   (Tagalog, English): the line that ties it to Rose
  vault   vault notes this tile condenses (the test checks they exist)
  season  months the tile may appear in (None = every month)
"⚠️" marks Tagalog/Bisaya/Kapampangan that no speaker has checked yet; --clean hides the marks.
"""
from __future__ import annotations

import datetime as dt
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "app"))
from tahanan_codes import baybayin  # noqa: E402

import calendar_ph as cal  # noqa: E402

W = " ⚠️"  # unverified mark

ORD = ["", "una", "ikalawa", "ikatlo", "ikaapat", "ikalima", "ikaanim", "ikapito", "ikawalo",
       "ikasiyam", "ikasampu", "ikalabing-isa"]


def ordinal_tl(n: int, noun: str) -> str:
    """5, 'buwan' -> 'ikalimang buwan'. Linker -ng after a vowel, 'na' after a consonant."""
    if n < len(ORD):
        w = ORD[n]
        return f"{w}ng {noun}" if w[-1] in "aeiou" else f"{w} na {noun}"
    return f"ika-{n} na {noun}"


def bay(text: str) -> str:
    """Baybayin for a phrase; the particle 'ng' is said 'nang', so it is written ᜈᜅ᜔."""
    out = " ".join("ᜈᜅ᜔" if w.lower() == "ng" else baybayin(w) for w in text.split())
    # r is written with the shared da/ra letter: the newer ra letter (U+170D) is missing from many fonts.
    return out.replace("\u170d", "\u1707")


# Salawikain rotate by edition; edition 5 (Jan 2027) starts the list. Text from vault salawikain/.
SALAWIKAIN = [
    "Ang mabigat ay gumagaan kung pinagtutulungan",
    "Habang may buhay, may pag-asa",
    "Ang matapat na kaibigan, tunay na maaasahan",
    "Kapag may tiyaga, may nilaga",
    "Ang sakit ng kalingkingan, damdam ng buong katawan",
    "Huli man daw at magaling, naihahabol din",
    "Tularan mo ang palay, habang nagkakalaman ay lalong yumuyuko",
    "Ang hindi lumingon sa pinanggalingan ay hindi makararating sa paroroonan",
]


def read_salawikain(vault: str, name: str) -> tuple[str, str, str]:
    path = os.path.join(vault, "salawikain", name + ".md")
    with open(path, encoding="utf-8") as fh:
        text = fh.read()
    def field(k):
        m = re.search(rf'^{k}: "(.*)"$', text, re.M)
        assert m, f"{path} has no {k}:"
        return m.group(1).replace("*", "")
    return field("tl"), field("en"), field("meaning")


def tiles(day: dt.date, since: dt.date, vault: str) -> list[dict]:
    n = cal.months_between(since, day)
    assert n >= 1, f"{day} is not after {since}"
    year, month = day.year, day.month
    nxt = dt.date(year + (month == 12), month % 12 + 1, 1)
    ff = cal.first_friday(year, month)
    sh = cal.sacred_heart(year if day <= cal.sacred_heart(year) else year + 1)
    years, rem = divmod(n, 12)
    big = ordinal_tl(years, "taon") if rem == 0 else ordinal_tl(n, "buwan")
    big_en = (f"{years} year{'s' * (years > 1)}" if rem == 0 else f"{n} month{'s' * (n > 1)}")
    say_tl, say_en, say_mean = read_salawikain(vault, SALAWIKAIN[(n - 5) % len(SALAWIKAIN)])

    cover = dict(
        layout="cover", kicker="Diwa ng Tahanan · Monthsary",
        title=f"Maligayang {big} natin, Rose!", sub=f"Happy {big_en} together, Rose!",
        script=bay("Rose"), note=f"{cal.tl_date(day, weekday=True)} · {cal.en_date(day)}",
        rose=("Swipe: twenty small lessons, one heart.", ""), vault=["Rose"])

    lessons = [
        dict(kicker="Agosto 1 · Ang araw natin", title="Dito tayo nagsimula.",
             sub="August 1: this is where we began.",
             rows=[("Agosto 1", "National Girlfriend Day online (Boyfriend Day is Oct 3)", "EN"),
                   ("Buwan ng Wika", "August is Language Month (Proclamation 1041, 1997)", "TL"),
                   ("tuwing ika-1 ng buwan", "every 1st of the month: our monthsary", "TL")],
             note="We began on the first day of the Month of the Language. Fitting for two people learning to speak to each other.",
             rose=("Mula noon, ikaw na, Rose." + W, "Since then, it has been you, Rose."),
             vault=["Time river", "wika"]),
        dict(kicker="Pag-ibig · Love in four voices", title="Mahal kita.", sub="I love you.",
             script=bay("mahal kita"),
             rows=[("Mahal kita.", "Tagalog", "TL"), ("Gihigugma tika." + W, "Bisaya (Cebuano)", "BIS"),
                   ("Kaluguran daka." + W, "Kapampangan", "KAP")],
             note="kita is one small word for “I … you”: it packs ko (I) and ikaw (you) together.",
             rose=("Mahal kita, Rose.", "I love you, Rose."), vault=["mahal", "kita", "gugma (Bis)", "Love language"]),
        dict(kicker="Balarila · Names take their own markers", title="si · ni · kay",
             sub="Rose is a name, so she takes si, ni, kay instead of ang, ng, sa.",
             rows=[("Nagluto si Rose.", "Rose cooked. (si = the one we talk about)", "TL"),
                   ("Niluto ni Rose ang adobo.", "Rose cooked the adobo. (ni = by Rose)", "TL"),
                   ("Sumulat ako kay Rose.", "I wrote to Rose. (kay = to, for Rose)", "TL")],
             note="One rule, three jobs: topic, doer, and to/for. Put Rose in every slot and the rule sticks.",
             rose=("Para kay Rose ang post na ito.", "This post is for Rose."), vault=["si-ni-kay", "Rose", "S01 Rose and the markers"]),
        dict(kicker="Wika ng malasakit · Love sounds like care", title="Kumain ka na?",
             sub="Have you eaten? The most Filipino way to say I care.",
             rows=[("Ingat ka palagi.", "Take care, always.", "TL"), ("Nandito lang ako.", "I'm right here for you.", "TL"),
                   ("Basta ikaw.", "Anything, as long as it's you.", "TL")],
             note="In Filipino homes love is often said with food and care, not with big words.",
             rose=("Kumain ka na ba, Rose?", "Have you eaten yet, Rose?"), vault=["Love language", "Kain tayo - food and care"]),
        dict(kicker="Panahon · One river of time", title="Minahal · Minamahal · Mamahalin",
             sub="Loved · loving · will love: one root, three times.",
             rows=[("Minahal kita.", "I loved you. (done)", "TL"), ("Minamahal kita.", "I am loving you. (going on)", "TL"),
                   ("Mamahalin kita.", "I will love you. (still to come)", "TL"),
                   ("kahapon · ngayon · bukas", "yesterday · today · tomorrow", "TL")],
             note="Tagalog verbs show whether an action is done, going on, or still to come. The root mahal stays; the edges change.",
             rose=("Kahapon, ngayon, bukas: ikaw, Rose.", "Yesterday, today, tomorrow: you, Rose."),
             vault=["Time river", "in-pattern", "completed", "incompleted", "contemplated"]),
        dict(kicker="Kapayapaan · Peace", title="Kapayapaan", sub="peace: the word this whole project is built on",
             script=bay("kapayapaan"),
             rows=[("payapa → kapayapaan", "calm → peace (ka- -an makes a state)", "TL"), ("kalinaw", "peace (Bisaya)", "BIS"),
                   ("walang digmaan", "no war", "TL")],
             note="We learn war words only so peace has something to stand against. Every thread here ends on peace.",
             rose=("Sa piling mo, Rose, payapa ako." + W, "Beside you, Rose, I am at peace."),
             vault=["kapayapaan", "kalinaw (Bis)", "Peace thread", "digmaan"]),
        dict(kicker="Kapwa · The shared self", title="Hindi ka ibang tao.", sub="You are not an outsider to me.",
             rows=[("kapwa", "the self I share with others: fellow, not ‘other’", "TL"),
                   ("ibang tao", "an outsider", "TL"), ("hindi ibang tao", "one of us", "TL")],
             note="From inside Filipino life, kapwa means you and I are part of one self. English has no single word for it (Virgilio Enriquez).",
             rose=("Kapwa ko si Rose, at higit pa.", "Rose is my kapwa, and more."),
             vault=["kapwa", "Kapwa - shared self", "Pakikipagkapwa ladder"]),
        dict(kicker="Malasakit · Devoted care", title="Malasakit", sub="caring so much that your pain becomes mine",
             rows=[("sakit", "pain, sickness (the root)", "TL"), ("malasakit", "devoted care, concern", "TL"),
                   ("May malasakit si Rose.", "Rose truly cares.", "TL")],
             note="The root sakit is pain. Malasakit is choosing to feel someone else's.",
             rose=("Ang malasakit ni Rose ang nagpapagaan ng araw ko." + W, "Rose's care makes my day lighter."),
             vault=["malasakit", "sakit"]),
        dict(kicker="Tahanan · Hearth", title="Ikaw ang tahanan ko.", sub="You are my home.",
             rows=[("tahanan", "home, where one dwells", "TL"), ("bahay", "house, the building", "TL"),
                   ("balay", "house, home (Bisaya)", "BIS"), (bay("tahanan"), "tahanan in Baybayin", "BAY")],
             note="A bahay is built from wood. A tahanan is built from people. Diwa ng Tahanan means Mind of the Hearth.",
             rose=("Ang tahanan ay hindi lang bahay. Ikaw iyon, Rose.", "A home is not just a house. It's you, Rose."),
             vault=["tahanan", "bahay", "balay (Bis)"]),
        dict(kicker="Ilog · River", title="Ilog Pasig", sub="the river that runs through Metro Manila",
             rows=[("ilog", "river (Tagalog)", "TL"), ("ílug", "river (Kapampangan)", "KAP"), ("suba", "river (Bisaya)", "BIS"),
                   ("kami ni Rose", "Rose and I (literally: we, with Rose)", "TL")],
             note="Tagalog says “Rose and I” as kami ni Rose: the we-word first, then the name with ni.",
             rose=("Naglakad kami ni Rose sa tabi ng ilog.", "Rose and I walked by the river."),
             vault=["ilog", "ilug (Kap)", "suba (Bis)", "Pasig"]),
        dict(kicker="Baybayin · Writing her name", title="Rose", sub="Baybayin writes syllables: each letter is a consonant + a",
             script=bay("Rose"),
             rows=[("ᜇ", "da or ra: one letter for both sounds", "BAY"), ("ᜇᜓ", "a mark below (kudlit) turns da into do / ro", "BAY"),
                   ("ᜐ᜔", "sa + the cross below (krus-kudlit) = s", "BAY")],
             note="Before the cross was added (1620), final sounds went unwritten, so her name was simply ᜇᜓ." + W,
             rose=("Isinusulat ko ang pangalan mo, Rose.", "I am writing your name, Rose."), vault=["Baybayin", "Baybayin practice"]),
        dict(kicker="Salawikain · Proverb of the month", title=say_tl + ".", sub=say_en,
             rows=[], note=say_mean,
             rose=("Kapag magkasama tayo, Rose, gumagaan ang lahat.", "When we're together, Rose, everything gets lighter."),
             vault=["Salawikain"]),
        dict(kicker="Unang Biyernes · First Friday", title="Sagradong Puso", sub="the Sacred Heart of Jesus",
             script=bay("puso"),
             rows=[("Unang Biyernes", "first Friday of every month: Sacred Heart devotion", "TL"),
                   (f"{cal.MONTHS_TL[month - 1]} {ff.day}", f"this month's first Friday ({cal.en_date(ff)})", "TL"),
                   ("puso · kasingkasing", "heart (Tagalog · Bisaya)", "BIS")],
             note=f"June is the Sacred Heart's month. Next feast: {cal.en_date(sh)}.",
             rose=("Ipinagdarasal kita, Rose.", "I pray for you, Rose."), vault=["puso", "kasingkasing (Bis)"]),
        dict(kicker="Ber months · The longest Christmas", season={9, 10, 11, 12, 1},
             title="Setyembre hanggang Disyembre", sub="September to December: Christmas songs start on the 1st",
             rows=[("Oktúbri · Nobiémbri", "October · November (Kapampangan)", "KAP"),
                   ("Simbang Gabi", "nine dawn Masses, 16 to 24 December", "TL"),
                   ("Noche Buena · Pasko", "Christmas Eve feast · Christmas, 25 December", "TL")],
             note="When a month ends in -ber, the Philippines is already thinking about Christmas.",
             rose=("Ikaw ang pinakamagandang regalo, Rose.", "You are the best gift, Rose."),
             vault=["oktubri (Kap)", "nobiembri (Kap)"]),
        dict(kicker="Nobyembre 30 · Araw ni Bonifacio", season={11, 12, 1},
             title="Andrés Bonifacio", sub="born 30 November 1863; founded the Katipunan, 7 July 1892, in Tondo",
             rows=[("Mas mahalaga ang dangal kaysa sa ginto.", "Honour is worth more than gold. (Kartilya)", "TL"),
                   ("bayani", "hero", "TL"), ("kalayaan → kapayapaan", "freedom → peace", "TL")],
             note="We remember the fight so that we can keep the peace it was for.",
             rose=("Ang dangal mo, Rose, ay higit pa sa ginto." + W, "Your honour, Rose, is worth more than gold."),
             vault=["Katipunan", "Kartilya ng Katipunan", "kapayapaan"]),
        dict(kicker="Disyembre 30 · Araw ni Rizal", season={12, 1, 6},
             title="José Rizal", sub="born 19 June 1861 in Calamba; executed 30 December 1896 at Bagumbayan",
             rows=[("panulat", "pen, writing", "TL"), ("Noli Me Tángere (1887)", "the novel that made Filipinos see themselves", "EN"),
                   ("Mi último adiós", "his farewell poem", "EN")],
             note="Rizal chose the pen over the sword: reform through words. That road ends at kapayapaan.",
             rose=("Sa panulat ko, ikaw ang laging sinusulat, Rose." + W, "With my pen, it's always you I write, Rose."),
             vault=["Jose Rizal", "panulat", "kapayapaan"]),
    ]
    lessons = [t for t in lessons if not t.get("season") or month in t["season"]]

    # Year wheel: every monthsary of the coming 12 months with one key date.
    wheel = []
    for i in range(12):
        m0 = (month - 1 + i) % 12 + 1
        y0 = year + (month - 1 + i) // 12
        k = cal.months_between(since, dt.date(y0, m0, 1))
        ev = [e for e in cal.month_events(y0, m0) if e["tl"] != "Unang Biyernes"]
        key = next((e for e in ev if e["kind"] == "ours"), None) or next((e for e in ev if e["kind"] == "holiday"), None) or (ev[0] if ev else None)
        theme = cal.MONTH_THEMES.get(m0)
        label = f"{key['tl']} · {key['date'].day}" if key else (theme[0] if theme else "")
        wheel.append((cal.MONTHS_TL[m0 - 1], "taon natin" if k % 12 == 0 and k else f"#{k}", label, i == 0))
    year_tile = dict(layout="wheel", kicker="Taon natin · Our year", title="Isang taon ng mga monthsary",
                     sub="twelve monthsaries, one date in each", wheel=wheel,
                     rose=("Bawat buwan, may bagong dahilan, Rose.", "Every month, a new reason, Rose."), vault=["Time river"])

    evs = [e for e in cal.month_events(year, month)]
    theme = cal.MONTH_THEMES.get(month)
    rows = [(f"{cal.MONTHS_TL[month - 1]} {e['date'].day} · {e['tl']}", e["en"], "TL") for e in evs][:7]
    month_tile = dict(kicker=f"Ngayong {cal.MONTHS_TL[month - 1]} · This month",
                      title=theme[0] if theme else f"Ngayong {cal.MONTHS_TL[month - 1]}",
                      sub=theme[1] if theme else f"dates to know in {cal.MONTHS_EN[month - 1]}", rows=rows,
                      note=f"Our monthsary falls on {cal.DAYS_TL[day.weekday()]} ({day.strftime('%A')})." +
                           (" This time it is also the first Friday." if ff == day else ""),
                      rose=(f"Sa {cal.MONTHS_TL[month - 1]}, kasama kita, Rose.", f"In {cal.MONTHS_EN[month - 1]}, I'm with you, Rose."),
                      vault=["Time river"], compact=True)

    closing = dict(layout="cover", kicker="Hanggang sa susunod na buwan",
                   title="Ikaw ang tahanan ko, Rose.", sub="You are my home, Rose.", script=bay("kapayapaan"),
                   note=f"Next monthsary: {cal.tl_date(nxt)} · kapayapaan (peace)",
                   rose=("Rose binds everything.", ""), vault=["Rose", "kapayapaan"])

    out = [cover] + lessons + [year_tile, month_tile]
    out = out[:19] + [closing]
    cover["rose"] = (f"Swipe: {len(out) - 2} small lessons, one heart.", "")
    for i, t in enumerate(out, 1):
        t["n"], t["total"] = i, len(out)
        t.setdefault("layout", "lesson")
    return out
