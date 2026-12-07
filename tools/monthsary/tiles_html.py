"""Turn tile dicts into markup for one tile, built with a tiny el() helper."""
from __future__ import annotations

import html
import re

from captions import strip_mark

CHIPS = {"TL": "Tagalog", "BIS": "Bisaya", "KAP": "Kapampangan", "BAY": "Baybayin", "EN": "English"}
LT, GT = "<", ">"


def el(tag: str, cls: str = "", *kids: str, id_: str = "") -> str:
    attrs = (f' class="{cls}"' if cls else "") + (f' id="{id_}"' if id_ else "")
    return LT + tag + attrs + GT + "".join(kids) + LT + "/" + tag + GT


def page(title: str, css: str, body: str) -> str:
    head = el("head", "", LT + "meta charset='utf-8'" + GT, el("title", "", html.escape(title)), el("style", "", css))
    return LT + "!DOCTYPE html" + GT + LT + "html lang='tl'" + GT + head + el("body", "", body) + LT + "/html" + GT + "\n"


def render_tile(t: dict, clean: bool, label: str) -> str:
    def e(s: str) -> str:
        return html.escape(strip_mark(s) if clean else s)

    cls = "tile" + (" cover" if t["layout"] == "cover" else "") + (" compact" if t.get("compact") else "")
    parts = [el("div", "top", el("span", "", e(t["kicker"])), el("span", "", f'{t["n"]}/{t["total"]}')),
             el("h1", "", e(t["title"])), el("div", "sub", e(t["sub"]))]
    if t.get("script"):
        parts.append(el("div", "script", e(t["script"])))
    if t.get("rows"):
        rows = []
        for text, en, chip in t["rows"]:
            bayt = " bayt" if re.fullmatch(r"[ᜀ-ᜟ ]+", text) else ""
            rows.append(el("div", f"row {chip}", el("span", "chip", CHIPS[chip]),
                           el("div", "", el("div", "t" + bayt, e(text)), el("div", "e", e(en)))))
        parts.append(el("div", "rows", *rows))
    if t.get("wheel"):
        cells = [el("div", "wm" + (" now" if now else ""), el("b", "", e(name)), el("i", "", e(num)), el("div", "", e(lab)))
                 for name, num, lab, now in t["wheel"]]
        parts.append(el("div", "wheel", *cells))
    if t.get("note"):
        parts.append(el("div", "note", e(t["note"])))
    tl, en = t["rose"]
    band = [el("div", "t", e(tl))] + ([el("div", "e", e(en))] if en else [])
    band.append(el("div", "f", el("span", "", "Diwa ng Tahanan"), el("span", "", e(label))))
    parts.append(el("div", "rose", *band))
    return el("section", cls, *parts, id_=f'tile-{t["n"]:02d}')
