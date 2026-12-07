"""Filipino calendar for the monthsary posts: fixed dates, moving feasts and the monthsary count.

Every date here was checked in two sources on 2026-12-07 (see SOURCES at the bottom).
Moving dates (Holy Week, Sacred Heart, National Heroes Day, first Fridays) are computed,
so the same code works for any year. Zero dependencies.
"""
from __future__ import annotations

import datetime as dt

MONTHS_TL = ["Enero", "Pebrero", "Marso", "Abril", "Mayo", "Hunyo", "Hulyo",
             "Agosto", "Setyembre", "Oktubre", "Nobyembre", "Disyembre"]
MONTHS_EN = ["January", "February", "March", "April", "May", "June", "July",
             "August", "September", "October", "November", "December"]
DAYS_TL = ["Lunes", "Martes", "Miyerkules", "Huwebes", "Biyernes", "Sabado", "Linggo"]

# Our day. Changed only if the start date changes (the user confirmed 2026 on 2026-12-07).
DEFAULT_SINCE = dt.date(2026, 8, 1)


def easter(year: int) -> dt.date:
    """Gregorian Easter Sunday (Anonymous Gregorian algorithm)."""
    a = year % 19
    b, c = divmod(year, 100)
    d, e = divmod(b, 4)
    f = (b + 8) // 25
    g = (b - f + 1) // 3
    h = (19 * a + b - d - g + 15) % 30
    i, k = divmod(c, 4)
    l = (32 + 2 * e + 2 * i - h - k) % 7
    m = (a + 11 * h + 22 * l) // 451
    month, day = divmod(h + l - 7 * m + 114, 31)
    return dt.date(year, month, day + 1)


def first_weekday(year: int, month: int, weekday: int) -> dt.date:
    """First given weekday (Mon=0 … Sun=6) of a month."""
    d = dt.date(year, month, 1)
    return d + dt.timedelta(days=(weekday - d.weekday()) % 7)


def first_friday(year: int, month: int) -> dt.date:
    return first_weekday(year, month, 4)


def last_monday(year: int, month: int) -> dt.date:
    nxt = dt.date(year + (month == 12), month % 12 + 1, 1)
    d = nxt - dt.timedelta(days=1)
    return d - dt.timedelta(days=d.weekday())


def sacred_heart(year: int) -> dt.date:
    """Solemnity of the Sacred Heart: the Friday 19 days after Pentecost (Easter + 68 days)."""
    return easter(year) + dt.timedelta(days=68)


def months_between(since: dt.date, day: dt.date) -> int:
    return (day.year - since.year) * 12 + (day.month - since.month)


def events(year: int) -> list[dict]:
    """All dates the posts use for one year: {date, tl, en, kind}. kind: holiday|faith|culture|ours."""
    e = easter(year)
    ev = [
        (dt.date(year, 1, 1), "Bagong Taon", "New Year's Day", "holiday"),
        (dt.date(year, 1, 9), "Traslacion ng Itim na Nazareno", "Feast of the Black Nazarene, Quiapo", "faith"),
        (dt.date(year, 2, 14), "Araw ng mga Puso", "Valentine's Day (Day of Hearts)", "culture"),
        (dt.date(year, 2, 25), "Anibersaryo ng EDSA", "EDSA People Power anniversary", "holiday"),
        (e - dt.timedelta(days=3), "Huwebes Santo", "Maundy Thursday", "holiday"),
        (e - dt.timedelta(days=2), "Biyernes Santo", "Good Friday", "holiday"),
        (e, "Pasko ng Pagkabuhay", "Easter Sunday", "faith"),
        (dt.date(year, 4, 9), "Araw ng Kagitingan", "Day of Valor", "holiday"),
        (dt.date(year, 5, 1), "Araw ng Paggawa", "Labour Day", "holiday"),
        (sacred_heart(year), "Kapistahan ng Sagradong Puso", "Feast of the Sacred Heart", "faith"),
        (dt.date(year, 6, 12), "Araw ng Kalayaan", "Independence Day", "holiday"),
        (dt.date(year, 8, 1), "Araw natin", "our day: we became official", "ours"),
        (dt.date(year, 8, 21), "Araw ni Ninoy Aquino", "Ninoy Aquino Day", "holiday"),
        (last_monday(year, 8), "Araw ng mga Bayani", "National Heroes Day", "holiday"),
        (dt.date(year, 9, 1), "Simula ng ber months", "the ber months begin: Christmas season", "culture"),
        (dt.date(year, 10, 3), "Boyfriend Day", "National Boyfriend Day (online fun day)", "culture"),
        (dt.date(year, 11, 1), "Undas: Todos los Santos", "All Saints' Day", "holiday"),
        (dt.date(year, 11, 2), "Araw ng mga Kaluluwa", "All Souls' Day", "faith"),
        (dt.date(year, 11, 30), "Araw ni Bonifacio", "Bonifacio Day", "holiday"),
        (dt.date(year, 12, 8), "Kalinis-linisang Paglilihi", "Feast of the Immaculate Conception", "holiday"),
        (dt.date(year, 12, 16), "Simula ng Simbang Gabi", "first of nine dawn Masses (16 to 24 Dec)", "faith"),
        (dt.date(year, 12, 24), "Noche Buena", "Christmas Eve", "holiday"),
        (dt.date(year, 12, 25), "Pasko", "Christmas Day", "holiday"),
        (dt.date(year, 12, 30), "Araw ni Rizal", "Rizal Day", "holiday"),
        (dt.date(year, 12, 31), "Bisperas ng Bagong Taon", "New Year's Eve", "holiday"),
    ]
    out = [{"date": d, "tl": tl, "en": en, "kind": k} for d, tl, en, k in ev]
    for m in range(1, 13):
        out.append({"date": first_friday(year, m), "tl": "Unang Biyernes",
                    "en": "First Friday: Sacred Heart devotion", "kind": "faith"})
    return sorted(out, key=lambda x: x["date"])


# Whole-month themes (two sources each, see SOURCES).
MONTH_THEMES = {
    1: ("Buwan ng Santo Niño", "month of the Holy Child; Sinulog in Cebu"),
    6: ("Buwan ng Sagradong Puso", "month of the Sacred Heart"),
    7: ("Buwan ng Nutrisyon", "Nutrition Month (PD 491, 1974)"),
    8: ("Buwan ng Wika", "Language Month (Proclamation 1041, 1997)"),
    9: ("Unang ber month", "Christmas songs start on September 1"),
    10: ("Buwan ng Santo Rosaryo", "month of the Holy Rosary"),
    11: ("Buwan ng mga Kaluluwa", "month of remembering the dead"),
    12: ("Buwan ng Pasko", "Christmas month: Simbang Gabi, Noche Buena"),
}


def month_events(year: int, month: int) -> list[dict]:
    return [e for e in events(year) if e["date"].month == month]


def tl_date(d: dt.date, weekday: bool = False) -> str:
    s = f"{MONTHS_TL[d.month - 1]} {d.day}, {d.year}"
    return f"{DAYS_TL[d.weekday()]}, {s}" if weekday else s


def en_date(d: dt.date) -> str:
    return f"{d.day} {MONTHS_EN[d.month - 1]} {d.year}"


SOURCES = [
    "Proclamation No. 1427 (2027 holidays): newsinfo.inquirer.net/2303491 and timeanddate.com/holidays/philippines/2027",
    "Aug 1 National Girlfriend Day, Oct 3 National Boyfriend Day (US-born online fun days): timeanddate.com/holidays/fun/girlfriends-day, cebudailynews.inquirer.net/?p=531206, sproutsocial.com",
    "Buwan ng Wika, Proclamation 1041 (1997): en.wikipedia.org/wiki/Buwan_ng_Wika, newsinfo.inquirer.net/1316234",
    "First Friday devotion and June as Sacred Heart month: veritasph.net (Nine First Fridays), davaocatholicherald.com, mb.com.ph 2024/6/2",
    "Ber months and Simbang Gabi: npr.org 2018/12/24, cnbc.com 2021/12/21",
    "January Santo Niño and Sinulog: mb.com.ph 2023/1/6, tpb.gov.ph festival calendar, en.wikipedia.org/wiki/Sinulog",
    "July Nutrition Month, PD 491: lawphil.net pd_491_1974, newsinfo.inquirer.net/1299832",
    "October Holy Rosary month: pna.gov.ph/articles/1081789, mb.com.ph 2022/10/02",
    "Rizal executed 30 Dec 1896; Bonifacio born 30 Nov 1863: vault kasaysayan/Jose Rizal, kasaysayan/Katipunan, Proclamation 1427",
    "Kaluguran daka / Gihigugma tika: sunstar.com.ph (14 ways), filipeanut.substack.com",
]
