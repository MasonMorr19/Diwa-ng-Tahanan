#!/usr/bin/env python3
"""Make one month's monthsary carousel for Rose: tiles.html, caption.txt, review.md (+ PNGs with --png).

    python3 tools/monthsary/monthsary.py                      # the next monthsary after today
    python3 tools/monthsary/monthsary.py --date 2027-01-01    # a given month
    python3 tools/monthsary/monthsary.py --png                # also render tile-01.png ... (needs Node + Playwright)
    python3 tools/monthsary/monthsary.py --clean              # hide the warning marks for the final post

Same inputs give the same files (no randomness). Output: monthsary/<yyyy-mm>/ at the repo root.
"""
from __future__ import annotations

import argparse
import base64
import datetime as dt
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, HERE)
import calendar_ph as cal  # noqa: E402
import content  # noqa: E402
from captions import caption, review  # noqa: E402
from style import CSS  # noqa: E402
from tiles_html import page, render_tile  # noqa: E402

VAULT = os.path.join(ROOT, "TAHANAN Vault")
FONT = os.path.join(VAULT, "_fonts", "NotoSansTagalog-Regular.ttf")
# Rose is the only person a public tile may name. These names and places must never appear.
FORBIDDEN = ["Belle", "TALA", "DAKILA", "ILOG", "LAKAN", "KOVA", "BALIK", "Marilao", "hospital", "ospital"]


def next_monthsary(today: dt.date) -> dt.date:
    if today.day == 1:
        return today
    return dt.date(today.year + (today.month == 12), today.month % 12 + 1, 1)


def build(day: dt.date, since: dt.date, out: str, clean: bool = False) -> list[dict]:
    tiles = content.tiles(day, since, VAULT)
    n = cal.months_between(since, day)
    label = f"#{n} · {cal.MONTHS_TL[day.month - 1]} {day.year}"
    with open(FONT, "rb") as fh:
        font = base64.b64encode(fh.read()).decode()
    body = "\n".join(render_tile(t, clean, label) for t in tiles)
    doc = page("Monthsary " + label, CSS.replace("FONT_B64", font), body)
    for word in FORBIDDEN:
        assert not re.search(rf"\b{word}\b", body), f"private name or place on a public tile: {word}"
    os.makedirs(out, exist_ok=True)
    files = [("tiles.html", doc), ("caption.txt", caption(day, n, tiles, clean)), ("review.md", review(tiles))]
    for name, text in files:
        with open(os.path.join(out, name), "w", encoding="utf-8", newline="\n") as fh:
            fh.write(text)
    return tiles


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--date", help="monthsary date YYYY-MM-01 (default: the next one)")
    ap.add_argument("--since", default=cal.DEFAULT_SINCE.isoformat(), help="the day you became official")
    ap.add_argument("--out", help="output folder (default monthsary/<yyyy-mm>)")
    ap.add_argument("--clean", action="store_true", help="hide the warning marks")
    ap.add_argument("--png", action="store_true", help="render PNG tiles with Node + Playwright")
    a = ap.parse_args()
    day = dt.date.fromisoformat(a.date) if a.date else next_monthsary(dt.date.today())
    since = dt.date.fromisoformat(a.since)
    assert day.day == since.day, f"a monthsary falls on day {since.day} of the month, not {day.day}"
    out = a.out or os.path.join(ROOT, "monthsary", day.strftime("%Y-%m"))
    tiles = build(day, since, out, a.clean)
    print(f"{len(tiles)} tiles for {day} -> {out}")
    if a.png:
        subprocess.run(["node", os.path.join(HERE, "render.js"), os.path.join(out, "tiles.html"), out], check=True)


if __name__ == "__main__":
    main()
