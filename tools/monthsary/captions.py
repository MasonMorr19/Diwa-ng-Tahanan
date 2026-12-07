"""Instagram caption and the check-before-posting list for one monthsary."""
from __future__ import annotations

import calendar_ph as cal
import content

MARK = content.W.strip()


def strip_mark(s: str) -> str:
    return s.replace(" " + MARK, "").replace(MARK, "")


def caption(day, n: int, tiles: list[dict], clean: bool) -> str:
    e = strip_mark if clean else str
    lines = [e(tiles[0]["title"]), tiles[0]["sub"], "",
             f"{cal.tl_date(day)} · monthsary #{n}. {len(tiles) - 2} small lessons in Tagalog, with a little Bisaya, "
             "Kapampangan and Baybayin, all leading back to you.", ""]
    for t in tiles[1:-1]:
        lines.append(f"{t['n']:>2}. {e(t['title'])} · {e(t['sub'])}")
    lines += ["", e(tiles[-1]["title"]) + " " + tiles[-1]["sub"], "Kapayapaan.", "",
              "#monthsary #DiwaNgTahanan #Tagalog #Baybayin #Kapampangan #Bisaya #MahalKita #Kapayapaan"]
    return "\n".join(lines) + "\n"


def review(tiles: list[dict]) -> str:
    lines = ["# Check before posting", "",
             f"Lines marked {MARK} have not been checked by a speaker yet. Ask one, then post with --clean.", ""]
    for t in tiles:
        texts = [t["title"], t["sub"], t.get("note", ""), *t["rose"]] + [r[0] for r in t.get("rows", [])]
        lines += [f"- tile {t['n']}: {s}" for s in texts if MARK in s]
    lines += ["", "## Date sources (two each)", ""] + [f"- {s}" for s in cal.SOURCES]
    return "\n".join(lines) + "\n"
