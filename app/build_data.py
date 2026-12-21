#!/usr/bin/env python3
"""Diwa ng Tahanan: turn the Obsidian vault into app data.

Reads every note in the TAHANAN Vault (YAML frontmatter, inline `key::` fields,
wikilinks, station headings, practice-sentence tables, answer keys) and writes:

    app/data/app_data.json   read by the Streamlit app
    app/data/app_data.js     the same data as `window.TAHANAN_DATA`, so the
                             browser pages work when opened straight from disk

It also runs the Rose check: every locus, person, exercise and sentence should
lead back to Rose, either by a direct link or through a short chain of links.

No third-party packages: plain Python 3.8+ is enough.

Usage:
    python build_data.py                  # vault found next to app/
    python build_data.py --vault "D:/path/to/TAHANAN Vault"
"""
from __future__ import annotations

import argparse
import datetime as _dt
import html
import glob
import json
import os
import re
import sys
from collections import deque
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from tahanan_codes import audio_key, baybayin, major_en, major_tl  # noqa: E402

HERE = Path(__file__).resolve().parent
DEFAULT_VAULT = HERE.parent / "TAHANAN Vault"
OUT_DIR = HERE / "data"

ROSE = "Rose"
ROMAN = ["I", "II", "III", "IV", "V", "VI", "VII"]
PEACE_WORDS = [
    "kapayapaan", "payapa", "mapayapa", "tahimik", "katahimikan", "pag-asa",
    "patawad", "kapatawaran", "pagkakasundo", "malasakit", "yakap", "tahanan",
    "pagmamahal", "mahal", "kalinga", "ginhawa",
]
STATION_FIELDS = ("slot", "item", "meaning", "sounds", "imago", "reviewed", "statue", "action", "peg", "sentence")
# Where each locus sits, for the map and the nested hearth. A locus note can override
# with frontmatter lat / lon / region / island / country.
GEO = {
    "Pasig": (14.576, 121.085, "Metro Manila", "Luzon"),
    "Caloocan": (14.650, 120.980, "Metro Manila", "Luzon"),
    "Bulacan": (14.850, 120.810, "Bulacan", "Luzon"),
    "Marilao": (14.758, 120.948, "Bulacan", "Luzon"),
    "Baguio": (16.402, 120.596, "Cordillera", "Luzon"),
    "Zambales": (15.330, 119.980, "Central Luzon", "Luzon"),
    "Cabagan": (17.427, 121.770, "Cagayan Valley", "Luzon"),
    "Palawan": (9.740, 118.735, "Palawan", "Palawan"),
    "Boracay": (11.967, 121.925, "Aklan", "Visayas"),
    "Bohol": (9.650, 123.850, "Bohol", "Visayas"),
    "Tacloban": (11.244, 125.004, "Leyte", "Visayas"),
    "Siargao": (9.848, 126.046, "Surigao del Norte", "Mindanao"),
    "Laguna": (14.211, 121.165, "Laguna", "Luzon"),
    "Maynila": (14.617, 120.967, "Metro Manila", "Luzon"),
    "Pampanga": (15.034, 120.684, "Pampanga", "Luzon"),
    "Cebu": (10.316, 123.885, "Cebu", "Visayas"),
    "Pinellas Park": (27.842, -82.699, "Florida", "USA"),
    "Morro Bay": (35.372, -120.861, "California", "USA"),
    "Stockton": (37.950, -121.288, "California", "USA"),
    "San Francisco": (37.796, -122.405, "California", "USA"),
    "Delano": (35.769, -119.247, "California", "USA"),
    "Los Angeles": (34.072, -118.273, "California", "USA"),
    "Saint Malo": (29.878, -89.597, "Louisiana", "USA"),
    "Hawaii": (21.307, -157.858, "Hawaii", "USA"),
    "Juneau": (58.302, -134.42, "Alaska", "USA"),
    "Washington DC": (38.897, -77.036, "District of Columbia", "USA"),
}
HUB_TYPES = {"guide", "index", "map"}  # maps link to everything, so they prove nothing
RINGS = ["kaibigan", "kapatid", "tagapayo", "kasama", "kapwa"]

WIKILINK = re.compile(r"!?\[\[([^\]|#^]+)(?:#[^\]|]*)?(?:\|([^\]]+))?\]\]")
INLINE_FIELD = re.compile(r"^\s*(?:[-*]\s+)?([A-Za-z][\w -]*?)::\s*(.*)$")


# --------------------------------------------------------------------------
# Small, dependency-free YAML frontmatter reader (the subset Obsidian writes)
# --------------------------------------------------------------------------
def _scalar(v: str):
    v = v.strip()
    if not v:
        return ""
    if (v[0] == v[-1]) and v[0] in "\"'" and len(v) >= 2:
        inner = v[1:-1]
        return inner.replace('\\"', '"') if v[0] == '"' else inner.replace("''", "'")
    if v.startswith("[") and v.endswith("]"):
        body = v[1:-1].strip()
        if not body:
            return []
        parts, cur, q = [], "", None
        for ch in body:
            if q:
                cur += ch
                if ch == q:
                    q = None
            elif ch in "\"'":
                q = ch
                cur += ch
            elif ch == ",":
                parts.append(cur)
                cur = ""
            else:
                cur += ch
        parts.append(cur)
        return [_scalar(p) for p in parts if p.strip()]
    low = v.lower()
    if low in ("true", "false"):
        return low == "true"
    if re.fullmatch(r"-?\d+", v):
        return int(v)
    return v


def parse_frontmatter(text: str):
    """Return (meta dict, body text)."""
    if not text.startswith("---"):
        return {}, text
    m = re.match(r"^---\s*\n(.*?)\n---\s*(?:\n|$)", text, re.S)
    if not m:
        return {}, text
    meta, key = {}, None
    for raw in m.group(1).splitlines():
        if not raw.strip() or raw.lstrip().startswith("#"):
            continue
        item = re.match(r"^\s+-\s*(.*)$", raw) or re.match(r"^-\s+(.*)$", raw)
        if item and key:
            if not isinstance(meta.get(key), list):
                meta[key] = []
            meta[key].append(_scalar(item.group(1)))
            continue
        kv = re.match(r"^([\w-]+)\s*:\s*(.*)$", raw)
        if kv:
            key = kv.group(1)
            meta[key] = _scalar(kv.group(2))
    return meta, text[m.end():]


# --------------------------------------------------------------------------
# Markdown helpers
# --------------------------------------------------------------------------
def links_in(text: str):
    return [m.group(1).strip() for m in WIKILINK.finditer(text)]


def strip_md(text: str) -> str:
    text = WIKILINK.sub(lambda m: (m.group(2) or m.group(1)).strip(), text)
    text = re.sub(r"[*_`]", "", text)
    text = re.sub(r"[\U0001F7E5-\U0001F7EB\u2B1C\u2B1B]\s*", "", text)  # colour squares
    return re.sub(r"\s+", " ", text).strip()


EXTLINK = re.compile(r"\[([^\]\n]+)\]\((https?://[^)\s]+)\)")


def _ext(h: str) -> str:
    """[label](https://...) -> a link that opens in a new tab (the text is already escaped)."""
    return EXTLINK.sub(lambda m: f'<a class="ext" href="{m.group(2)}" target="_blank" rel="noopener">{m.group(1)}</a>', h)


def inline_html(text: str) -> str:
    """One line of Obsidian markdown -> safe HTML: [[a|b]] becomes a clickable note link, *x* italic, **x** bold."""
    out, last = [], 0
    for m in WIKILINK.finditer(text):
        out.append(html.escape(text[last:m.start()]))
        target, label = m.group(1).strip(), (m.group(2) or m.group(1)).strip()
        out.append(f'<a class="wl" data-note="{html.escape(target)}">{html.escape(label)}</a>')
        last = m.end()
    out.append(html.escape(text[last:]))
    h = _ext("".join(out))
    h = re.sub(r"^#+\s*", "", h)
    h = re.sub(r"`([^`]+)`", r"<code>\1</code>", h)
    h = re.sub(r"\*\*([^*]+)\*\*", r"<b>\1</b>", h)
    h = re.sub(r"(?<![\w*])\*([^*]+)\*(?![\w*])", r"<em>\1</em>", h)
    return h.strip()


def inline_fields(body: str):
    out = {}
    for line in body.splitlines():
        m = INLINE_FIELD.match(line)
        if m and not line.lstrip().startswith("|"):
            k, v = m.group(1).strip(), m.group(2).strip()
            out.setdefault(k, v)
    return out


def relations(body: str):
    """`- key:: [[a]], [[b]]` lines under any heading -> {key: [a, b]}."""
    rel = {}
    for line in body.splitlines():
        m = re.match(r"^\s*[-*]\s+([\w -]+?)::\s*(.*)$", line)
        if m:
            targets = links_in(m.group(2))
            if targets:
                rel.setdefault(m.group(1).strip(), []).extend(targets)
    return rel


def sections(body: str, level: int = 2):
    """Split body into [(heading, text)] at the given heading level."""
    pat = re.compile(r"^" + "#" * level + r" (.+)$", re.M)
    out, last, title = [], 0, ""
    for m in pat.finditer(body):
        out.append((title, body[last:m.start()]))
        title, last = m.group(1).strip(), m.end()
    out.append((title, body[last:]))
    return out


def split_row(s: str):
    """Split a table row on | but not on the | inside a [[link|alias]] or an escaped \\|."""
    cells, cur, depth, i = [], "", 0, 0
    s = s.strip()
    if s.startswith("|"):
        s = s[1:]
    if s.endswith("|") and not s.endswith("\\|"):
        s = s[:-1]
    while i < len(s):
        if s.startswith("[[", i):
            depth += 1; cur += "[["; i += 2; continue
        if s.startswith("]]", i) and depth:
            depth -= 1; cur += "]]"; i += 2; continue
        ch = s[i]
        if ch == "\\" and s.startswith("|", i + 1):
            cur += "|"; i += 2; continue
        if ch == "|" and not depth:
            cells.append(cur.strip()); cur = ""; i += 1; continue
        cur += ch; i += 1
    cells.append(cur.strip())
    return cells


def md_tables(text: str):
    """Yield tables as lists of row cell lists (header row first)."""
    rows = []
    for line in text.splitlines() + [""]:
        s = line.strip()
        if s.startswith(">"):
            s = s.lstrip(">").strip()
        if s.startswith("|") and s.endswith("|"):
            cells = split_row(s)
            if all(re.fullmatch(r":?-{2,}:?", c) for c in cells if c):
                continue
            rows.append(cells)
        elif rows:
            yield rows
            rows = []


def first_callout(body: str) -> str:
    lines, grab = [], False
    for line in body.splitlines():
        if re.match(r"^>\s*\[!", line):
            grab = True
            continue
        if grab:
            if line.startswith(">"):
                lines.append(line.lstrip(">").strip())
            else:
                break
    return strip_md(" ".join(lines))


# Minimal Markdown -> HTML for the browser pages (headings, lists, tables,
# callouts, inline styles, wikilinks, inline fields).
def _inline_html(s: str) -> str:
    s = html.escape(s, quote=False)

    def wl(m):
        target, label = m.group(1).strip(), (m.group(2) or m.group(1)).strip()
        return f'<a class="wl" data-note="{html.escape(target)}">{label}</a>'

    s = _ext(WIKILINK.sub(wl, s))
    s = re.sub(r"`([^`]+)`", r"<code>\1</code>", s)
    s = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", s)
    s = re.sub(r"(?<![\w*])\*([^*\n]+)\*(?![\w*])", r"<em>\1</em>", s)
    s = re.sub(r"(?<![\w_])_([^_\n]+)_(?![\w_])", r"<em>\1</em>", s)
    return s


def md_to_html(md: str) -> str:
    out, lines, i = [], md.splitlines(), 0

    def flush_para(buf):
        if buf:
            out.append("<p>" + _inline_html(" ".join(x.strip() for x in buf)) + "</p>")
        return []

    para = []
    while i < len(lines):
        line = lines[i]
        s = line.strip()
        if not s:
            para = flush_para(para)
            i += 1
            continue
        h = re.match(r"^(#{1,6})\s+(.*)$", s)
        if h:
            para = flush_para(para)
            n = min(len(h.group(1)) + 1, 6)
            out.append(f"<h{n}>{_inline_html(h.group(2))}</h{n}>")
            i += 1
            continue
        if s.startswith(">"):
            para = flush_para(para)
            block = []
            while i < len(lines) and lines[i].strip().startswith(">"):
                block.append(re.sub(r"^\s*>\s?", "", lines[i]))
                i += 1
            head = re.match(r"^\[!(\w+)\]([-+]?)\s*(.*)$", block[0].strip()) if block else None
            inner = md_to_html("\n".join(block[1:] if head else block))
            if head:
                kind, fold, title = head.group(1).lower(), head.group(2), head.group(3)
                if fold:
                    out.append(f'<details class="callout c-{kind}"><summary>{_inline_html(title) or kind}</summary>{inner}</details>')
                else:
                    t = f'<div class="callout-title">{_inline_html(title)}</div>' if title else ""
                    out.append(f'<div class="callout c-{kind}">{t}{inner}</div>')
            else:
                out.append(f"<blockquote>{inner}</blockquote>")
            continue
        if s.startswith("|"):
            para = flush_para(para)
            rows = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                cells = [c.strip() for c in lines[i].strip().strip("|").split("|")]
                if not all(re.fullmatch(r":?-{2,}:?", c) for c in cells if c):
                    rows.append(cells)
                i += 1
            if rows:
                head_row, *body_rows = rows
                t = "<table><thead><tr>" + "".join(f"<th>{_inline_html(c)}</th>" for c in head_row) + "</tr></thead><tbody>"
                t += "".join("<tr>" + "".join(f"<td>{_inline_html(c)}</td>" for c in r) + "</tr>" for r in body_rows)
                out.append(t + "</tbody></table>")
            continue
        lm = re.match(r"^(\s*)([-*]|\d+\.)\s+(.*)$", line)
        if lm:
            para = flush_para(para)
            ordered = lm.group(2)[0].isdigit()
            tag = "ol" if ordered else "ul"
            items = []
            while i < len(lines):
                m2 = re.match(r"^(\s*)([-*]|\d+\.)\s+(.*)$", lines[i])
                if not m2:
                    if lines[i].startswith("   ") and items and lines[i].strip():
                        items[-1] += " " + lines[i].strip()
                        i += 1
                        continue
                    break
                items.append(m2.group(3))
                i += 1
            out.append(f"<{tag}>" + "".join(f"<li>{_inline_html(x)}</li>" for x in items) + f"</{tag}>")
            continue
        f = INLINE_FIELD.match(line)
        if f:
            para = flush_para(para)
            val = f.group(2).strip()
            out.append(f'<div class="field"><span class="k">{html.escape(f.group(1))}</span> <span class="v">{_inline_html(val) if val else "<i>empty</i>"}</span></div>')
            i += 1
            continue
        para.append(line)
        i += 1
    flush_para(para)
    return "\n".join(out)


def drop_title(body: str) -> str:
    return re.sub(r"^\s*# .*\n", "", body, count=1)


# --------------------------------------------------------------------------
# Vault reading
# --------------------------------------------------------------------------
class Note:
    def __init__(self, path: Path, root: Path):
        self.path = path
        self.rel = path.relative_to(root).as_posix()
        self.name = path.stem
        self.folder = path.parent.relative_to(root).as_posix() if path.parent != root else ""
        text = path.read_text(encoding="utf-8", errors="replace").replace("\r\n", "\n")
        self.meta, self.body = parse_frontmatter(text)
        self.type = str(self.meta.get("type") or self.folder.rstrip("s") or "note")
        self.links = sorted(set(links_in(self.body)))


def read_vault(vault: Path):
    notes = {}
    for p in sorted(vault.rglob("*.md")):
        parts = p.relative_to(vault).parts
        if any(x.startswith(".") for x in parts) or parts[0].startswith("_"):
            continue
        n = Note(p, vault)
        notes[n.name] = n
    return notes


def build_loci(notes):
    loci = []
    for n in notes.values():
        if n.type != "locus":
            continue
        f = inline_fields(n.body)
        seeds_sec = dict(sections(n.body)).get("Seed words", "")
        stations = []
        for title, text in sections(n.body, 3):
            m = re.match(r"^([IVX]+)\s*[·.\-]\s*(.+)$", title)
            if not m:
                continue
            sf = inline_fields(text)
            st = {"roman": m.group(1), "stair": m.group(2).strip()}
            st.update({k: sf.get(k, "") for k in STATION_FIELDS})
            st.update({k.lower(): v for k, v in sf.items() if k.lower() not in st})  # seal fields etc.
            st["html"] = {k: inline_html(v) for k, v in st.items() if isinstance(v, str) and k not in ("roman", "stair")}
            st["links"] = {k: links_in(v)[0] for k, v in st.items() if isinstance(v, str) and links_in(v)}
            for k, v in list(st.items()):
                if isinstance(v, str) and k not in ("roman", "stair"):
                    st[k] = strip_md(v)
            stations.append(st)
        intro = first_callout(n.body)
        loci.append({
            "name": n.name,
            "theme": str(n.meta.get("theme") or f.get("theme", "")),
            "status": f.get("status", ""),
            "route": f.get("route", ""),
            "summary": intro,
            "seeds": links_in(seeds_sec),
            "relations": relations(n.body),
            "stations": stations,
            "filled": sum(1 for s in stations if s["item"]),
            "html": md_to_html(drop_title(n.body)),
        })
    return loci


def palace_order(loci, rose_note):
    """Order loci as they appear in Rose's palace table, then the rest."""
    order = []
    if rose_note:
        for title, text in sections(rose_note.body):
            for table in md_tables(text):
                if strip_md(table[0][0]).lower() != "locus":
                    continue
                for row in table[1:]:
                    for name in links_in(row[0] if row else ""):
                        if name not in order:
                            order.append(name)
    rank = {n: i for i, n in enumerate(order)}
    return sorted(loci, key=lambda L: (rank.get(L["name"], 999), L["name"]))


def rose_images(rose_note):
    imgs = {}
    if not rose_note:
        return imgs
    for _, text in sections(rose_note.body):
        for table in md_tables(text):
            hdr = [strip_md(c).lower() for c in table[0]]
            if "locus" not in hdr:
                continue
            for row in table[1:]:
                row = row + [""] * (len(hdr) - len(row))
                d = {hdr[k]: row[k] for k in range(len(hdr))}
                names = links_in(d.get("locus", ""))
                if names:
                    img_key = next((k for k in hdr if k.startswith("rose image")), None)
                    ex_key = next((k for k in hdr if k.startswith("exercise")), None)
                    imgs[names[0]] = {
                        "image": strip_md(d.get(img_key, "")) if img_key else "",
                        "exercise": (links_in(d.get(ex_key, "")) or [""])[0] if ex_key else "",
                    }
    return imgs


OTHER_LANGS = {"bisaya", "cebuano", "kapampangan", "ilocano", "ilokano", "hiligaynon", "waray",
               "bikol", "pangasinan", "chinese", "hokkien", "mandarin", "spanish", "bashkir", "tatar"}


def sentence_flags(tl: str, en: str):
    low = tl.lower()
    return {
        "rose": bool(re.search(r"\bRose\b", tl + " " + en)),
        "belle": "belle" in low,
        "peace": any(re.search(r"\b" + re.escape(w), low) for w in PEACE_WORDS),
    }


def build_sentences(notes, locus_names):
    out = []
    for n in notes.values():
        if n.type != "sentence":
            continue
        tl = n.name if n.name.endswith((".", "?", "!")) else n.name
        title = re.search(r"^# (.+)$", n.body, re.M)
        if title:
            tl = title.group(1).strip()
        rel = relations(n.body)
        rules = list(dict.fromkeys(rel.get("focus", []) + rel.get("uses", []) + rel.get("rule", []) + rel.get("rules", [])))
        extra = n.meta.get("rules") or []
        rules = list(dict.fromkeys(list(extra) + rules))
        words = []
        for table in md_tables(n.body):
            if table and strip_md(table[0][0]).lower() == "word":
                for row in table[1:]:
                    words.append({"word": strip_md(row[0]), "role": strip_md(row[1]) if len(row) > 1 else "",
                                  "links": links_in(row[2]) if len(row) > 2 else []})
        locus = n.meta.get("locus") or next((l for l in n.links if l in locus_names), "")
        en = str(n.meta.get("english", ""))
        out.append({
            "tl": tl, "en": en, "rules": rules, "locus": locus,
            "words": words, "source": n.rel, "note": n.name, "html": md_to_html(drop_title(n.body)),
            "verified": str(n.meta.get("verified", "no")).lower() in ("yes", "true"),
            "unsure": "⚠" in n.body,
            "level": n.meta.get("level", ""),
            **sentence_flags(tl, en),
        })
    later = []
    # Practice tables: any note whose "## Group · [[rule]]" sections hold # | Tagalog | English tables
    for n in notes.values():
        if n.type == "sentence":
            continue
        for title, text in sections(n.body):
            if not title or title.lower() == "relations":
                continue
            group_rules = links_in(title)
            if not group_rules and n.meta.get("grammar"):
                # sentence banks name their rule in the frontmatter (grammar: actor-focus)
                group_rules = [str(n.meta["grammar"])]
            group = strip_md(title.split("·")[0])
            for table in md_tables(text):
                hdr = [strip_md(c).lower() for c in table[0]]
                if "tagalog" not in hdr or "english" not in hdr:
                    continue
                # Tables that compare with another language (Bisaya, Kapampangan...) go last, so a
                # proper sentence note or phrase bank line wins when the same Tagalog appears twice
                dest = later if any(h in OTHER_LANGS for h in hdr) else out
                ti, ei = hdr.index("tagalog"), hdr.index("english")
                wi = next((k for k, h in enumerate(hdr) if h in ("vault words", "words")), None)
                for row in table[1:]:
                    if len(row) <= max(ti, ei):
                        continue
                    raw_tl = row[ti]
                    tl, en = strip_md(raw_tl).replace("⚠️", "").strip(), strip_md(row[ei]).replace("⚠️", "").strip()
                    if not tl:
                        continue
                    locus = next((l for l in locus_names if re.search(r"\b" + re.escape(l) + r"\b", tl)), "")
                    dest.append({
                        "tl": tl, "en": en, "rules": group_rules, "group": group, "locus": locus,
                        "words": [{"word": x, "role": "", "links": [x]} for x in links_in(row[wi])] if wi is not None and wi < len(row) else [],
                        "source": n.rel, "note": n.name, "verified": False,
                        "unsure": "⚠" in raw_tl or "⚠" in row[ei], "level": "",
                        **sentence_flags(tl, en),
                    })
    seen, uniq = set(), []
    for s in out + later:
        key = s["tl"].lower().rstrip(".?!")
        if key in seen or CRUDE.search(s["tl"]):
            continue
        seen.add(key)
        uniq.append(s)
    for i, s in enumerate(uniq):
        s["id"] = i
        s["key"] = re.sub(r"[^a-z0-9 -]", "", s["tl"].lower()).strip()
    return uniq


# Tatoeba is community-written and a few lines are crude; keep them out of a peace-first drill
CRUDE = re.compile(r"kantot|kantut|putang|tangina|pakyu|burat|pekpek|jakol|\bputa\b|\bgago\b|\btite\b|\bpuke\b", re.I)

# Seed words that are too common to place a sentence in one locus
LOCUS_STOP = {"at", "o", "kahit", "para", "kung", "ano", "kaya", "pero", "dahil", "init", "alaala", "dating", "aral", "luto",
              "uwi", "balik", "tira", "gabi", "alam", "gusto", "ayaw", "isip", "tingin", "galing", "nandito", "kumusta",
              "kain", "alala", "taga", "nang", "lakad", "alis", "ingat", "subok", "limot", "masaya", "maliit", "tapos"}


def level_by_length(tl: str) -> int:
    """A rough level for untagged sentences: up to 4 words = 1, up to 8 = 2, longer = 3."""
    n = len(tl.split())
    return 1 if n <= 4 else 2 if n <= 8 else 3


def auto_tag_sentences(sentences, loci, words):
    """Give untagged sentences (mostly the Tatoeba banks) a level by length and a locus by its seed
    words, and say so in s["auto"] so the app can show they are guesses, not the vault's own tags."""
    forms = {}
    for w in words:
        f = {str(w.get("tl") or w["name"]).lower()}
        for row in (w.get("forms") or {}).values():
            for x in row:
                f.update(y for y in re.split(r"[\s/,]+", str(x).lower()) if y)
        forms[w["name"]] = f
    seed_forms = []
    for L in loci:
        fs = set()
        # seed words, plus station items except the connector (V) and question (VI) stairs
        items = [st.get("item", "") for k, st in enumerate(L.get("stations") or []) if k not in (4, 5)]
        for sd in list(L.get("seeds") or []) + [x for x in items if x]:
            if sd.lower() in LOCUS_STOP:
                continue
            fs |= forms.get(sd, {sd.lower()})
        seed_forms.append((L["name"], fs))
    for s in sentences:
        auto = []
        if not s.get("level"):
            s["level"] = level_by_length(s["tl"])
            auto.append("level")
        if not s.get("locus"):
            toks = set(re.findall(r"[a-zñ-]+", s["tl"].lower()))
            linked = {x for w in s.get("words") or [] for x in w.get("links") or []}
            best, hits = "", 0
            for name, fs in seed_forms:
                n = len(toks & fs) + sum(1 for x in linked if x.lower() in fs)
                if n > hits:
                    best, hits = name, n
            if best:
                s["locus"] = best
                auto.append("locus")
        if auto:
            s["auto"] = auto


NUM_ITEM = re.compile(r"(?:(?<=\s)|^)(\d{1,2})\.\s+")


def numbered_items(text: str):
    """Split '1. a 2. b' (on one line or many) into {1: 'a', 2: 'b'}, numbers counting up from 1."""
    out, want, last, pos = {}, 1, None, 0
    for m in NUM_ITEM.finditer(text):
        if int(m.group(1)) != want:
            continue
        if last is not None:
            out[last[0]] = text[last[1]:m.start()].strip()
        last, want = (want, m.end()), want + 1
    if last is not None:
        rest = text[last[1]:]
        out[last[0]] = re.split(r"\n\s*\n", rest.strip())[0].strip()
    return out


def key_section(answer_md: str, letter: str) -> str:
    m = re.search(r"\*\*" + letter + r"\b[^*\n]*\*\*(.*?)(?=\n\s*\*\*[A-Z]\b|\Z)", answer_md, re.S)
    return m.group(1) if m else ""


def blank_answers(ans: str, k: int):
    """The expected words for k blanks, from one answer-key line; None when it can't be read safely."""
    note = " ".join(re.findall(r"\*\(([^)]*)\)\*", ans))
    bold = re.findall(r"\*\*([^*]+)\*\*", ans)
    if bold:
        parts = bold
        if len(parts) < k:
            parts = " ".join(parts).split()
    else:
        plain = re.sub(r"\*\([^)]*\)\*", "", ans)
        plain = re.sub(r"\([^)]*\)", lambda m: "", plain) if k > 1 else plain
        plain = plain.replace("⚠️", "").replace("*", "").strip(" .;")
        parts = [x.strip() for x in plain.split(",")] if k > 1 else [plain]
    if len(parts) != k:
        return None, note
    out = []
    for x in parts:
        alts = [x.strip()]
        m = re.match(r"^(.*?)\s*\(([^)]+)\)\s*$", x.strip())  # "mag- (nagluto)": either is right
        if m:
            alts = [m.group(1).strip(), m.group(2).strip()]
        alts += [a for y in list(alts) for a in y.split(" / ") if " / " in y]
        if "," in x and k == 1:
            alts.append(x.split(",")[0].strip())
        alts = [a for a in alts if a and len(a.split()) <= 4]
        if not alts:
            return None, note
        out.append(alts)
    return out, note


def exercise_checks(title: str, part_md: str, answer_md: str):
    """Fill-the-blank items that the app can mark: text around each ___ and the right answers."""
    m = re.match(r"\s*([A-Z])\b", title or "")
    if not m or "___" not in part_md:
        return []
    keys = numbered_items(key_section(answer_md, m.group(1)))
    checks = []
    for n, item in numbered_items(part_md).items():
        k = item.count("___")
        if not k or n not in keys:
            continue
        answers, note = blank_answers(keys[n], k)
        if not answers:
            continue
        segs = item.split("___")
        for j, alts in enumerate(answers):
            before = re.sub(r"[*_]", "", segs[j]).rstrip()
            after = re.sub(r"[*_]", "", segs[j + 1]).lstrip()
            pre = re.findall(r"(\S+)$", before) if not segs[j].endswith(" ") else []
            nxt = re.findall(r"^(\S+)", after) if not segs[j + 1].startswith(" ") or True else []
            extra = []
            for a in alts:
                if "," in a:
                    extra.append(a.split(",")[0].strip())  # "hanapbuhay, livelihood": the word is enough
                if pre and a.lower().startswith(pre[0].lower()) and len(a) > len(pre[0]):
                    extra.append(a[len(pre[0]):])  # "T___" + "Tinulungan": typing "inulungan" is right
                w = nxt[0].strip(".,!?") if nxt else ""
                if w and a.lower().endswith(" " + w.lower()):
                    extra.append(a[: -len(w) - 1].strip())  # "malalaking parol" when "parol" is printed after the blank
            answers[j] = list(dict.fromkeys(alts + extra))
        checks.append({"n": n, "segments": [inline_html(x) for x in segs], "answers": answers, "note": inline_html(note) if note else ""})
    return checks


def build_exercises(notes):
    out = []
    for n in notes.values():
        if n.type != "exercise":
            continue
        body = drop_title(n.body)
        key_md = ""
        km = re.search(r"^>\s*\[!success\][-+]?.*$((?:\n>.*)*)", body, re.M)
        if km:
            key_md = "\n".join(re.sub(r"^>\s?", "", l) for l in km.group(1).strip("\n").splitlines())
        questions = re.sub(r"^>\s*\[!success\][-+]?.*$((?:\n>.*)*)", "", body, flags=re.M)
        questions = re.split(r"^## Relations", questions, flags=re.M)[0]
        parts = []
        for title, text in sections(questions):
            if title:
                part = {"title": title, "md": text.strip(), "html": md_to_html(text),
                        "checks": exercise_checks(title, text, key_md)}
                items = numbered_items(text)
                if part["checks"] and len(part["checks"]) == len(items):
                    # every item can be marked: the app shows the lead-in, the items as inputs, then the rest
                    first = re.search(r"(?:(?<=\s)|^)1\.\s+", text)
                    last_item = items[max(items)]
                    tail = text[text.rfind(last_item) + len(last_item):] if last_item in text else ""
                    part["intro_html"] = md_to_html(text[: first.start()]) if first else ""
                    part["outro_html"] = md_to_html(tail) if tail.strip() else ""
                    part["checks_all"] = True
                parts.append(part)
        rules = n.meta.get("rules") or []
        out.append({
            "name": n.name,
            "num": (re.match(r"ex-(\d+)", n.name) or [None, "B"])[1],  # notes not named ex-NN (Baybayin practice) get "B"
            "title": re.sub(r"^ex-\d+\s*", "", n.name),
            "rules": rules if isinstance(rules, list) else [rules],
            "locus": n.meta.get("locus", ""), "station": n.meta.get("station", ""),
            "recap": first_callout(n.body),
            "parts": parts,
            "answer_md": key_md, "answer_html": md_to_html(key_md),
            "md": body,
            "verified": str(n.meta.get("verified", "no")).lower() in ("yes", "true"),
        })
    return sorted(out, key=lambda e: e["name"])


def build_grammar(notes):
    out = []
    for n in notes.values():
        if n.type not in ("grammar", "rule"):
            continue
        out.append({
            "name": n.name, "cat": n.meta.get("cat", ""), "summary": first_callout(n.body),
            "relations": relations(n.body), "html": md_to_html(drop_title(n.body)),
            "md": drop_title(n.body),
        })
    return sorted(out, key=lambda g: g["name"])


def build_words(notes):
    out = []
    for n in notes.values():
        if n.type != "word":
            continue
        forms = {}
        sec = dict(sections(n.body)).get("Forms", "")
        for table in md_tables(sec):
            for row in table[1:]:
                if len(row) >= 4:
                    forms[strip_md(row[0])] = [strip_md(x) for x in row[1:4]]
        palace = inline_fields(dict(sections(n.body)).get("My palace", ""))
        sound = inline_fields(dict(sections(n.body)).get("Sound", "")) or inline_fields(n.body)
        # "ga·a·no (keep the two a's apart)": the note in brackets is for the reader, not a syllable;
        # "ba·lang a·raw": a space ends a word, so it ends a syllable too
        sy = re.sub(r"\s*\([^)]*\)", "", strip_md(str(sound.get("syllables", ""))))
        out.append({
            "name": n.name, "tl": n.meta.get("tl", n.name), "en": n.meta.get("en", ""),
            "major_tl": major_tl(str(n.meta.get("tl", n.name))), "major_en": major_en(str(n.meta.get("tl", n.name))),
            "baybayin": baybayin(str(n.meta.get("tl", n.name))),
            "cat": n.meta.get("cat", ""), "core": str(n.meta.get("core", "")).lower() == "yes",
            "summary": first_callout(n.body), "forms": forms,
            "syllables": [x for x in re.split(r"[\s·•]+", sy) if x] if sy else [],
            "palace": {k: palace.get(k, "") for k in ("placed-at", "sounds-like", "imago")},
            "relations": relations(n.body), "html": md_to_html(drop_title(n.body)), "md": drop_title(n.body),
        })
    return sorted(out, key=lambda w: w["tl"].lower())


def build_people(notes):
    out = []
    for n in notes.values():
        if n.type not in ("person", "genius"):
            continue
        out.append({
            "name": n.name, "codename": n.meta.get("codename", n.name), "ring": n.meta.get("ring", ""),
            "locus": n.meta.get("locus", ""), "role": n.meta.get("role", ""),
            "summary": first_callout(n.body), "html": md_to_html(drop_title(n.body)),
        })
    return out


def build_simple(notes, kind, fields):
    out = []
    for n in notes.values():
        if n.type != kind:
            continue
        d = {"name": n.name, "html": md_to_html(drop_title(n.body)), "summary": first_callout(n.body)}
        for f in fields:
            v = n.meta.get(f, "")
            if isinstance(v, str) and WIKILINK.search(v):
                v = links_in(v)[0]
            d[f] = v
        out.append(d)
    return out


HANDLED_TYPES = {"study-guide", "phrases", "locus", "sentence", "exercise", "grammar", "rule", "word", "person", "genius", "chain", "regional-word", "pook"}


def _plain_meta(meta):
    out = {}
    for k, v in meta.items():
        if k in ("tags", "cssclasses"):
            continue
        if isinstance(v, list):
            v = [strip_md(str(x)) for x in v]
        elif isinstance(v, str):
            v = strip_md(v)
        out[k] = v
    return out


def read_canvas(vault: Path, name: str):
    """An Obsidian .canvas (JSON Canvas) -> {nodes, edges} with note names instead of paths."""
    hits = list(vault.rglob(name if name.endswith(".canvas") else name + ".canvas"))
    if not hits:
        return None
    try:
        c = json.loads(hits[0].read_text(encoding="utf-8"))
    except ValueError:
        return None
    nodes = []
    for nd in c.get("nodes", []):
        e = {k: nd.get(k) for k in ("id", "type", "x", "y", "width", "height", "color")}
        if nd.get("type") == "file":
            e["note"] = Path(nd.get("file", "")).stem
            e["label"] = e["note"]
        elif nd.get("type") == "text":
            txt = re.sub(r"^#+\s*", "", nd.get("text", "").strip())
            e["label"] = strip_md(txt)[:160]
            e["html"] = "<br>".join(inline_html(x) for x in txt.split("\n") if x.strip())
        else:
            e["label"] = nd.get("label") or ""
        nodes.append(e)
    edges = [{k: ed.get(k) for k in ("fromNode", "toNode", "label")} for ed in c.get("edges", [])]
    return {"name": hits[0].stem, "nodes": nodes, "edges": edges}


def build_study(notes, vault: Path):
    """study/ guides: goal callout, '- [ ]' tasks by section, '> [!question]-' fold-outs, beats, embedded canvas map."""
    out = []
    for n in notes.values():
        if n.type != "study-guide":
            continue
        tasks, questions, beats = [], [], []
        for title, text in sections(n.body):
            for line in text.splitlines():
                m = re.match(r"^\s*[-*]\s+\[( |x|X)\]\s+(.+)$", line)
                if m:
                    tasks.append({"id": f"{len(tasks)}", "section": title, "html": inline_html(m.group(2)),
                                  "text": strip_md(m.group(2)), "default": m.group(1).lower() == "x"})
            if title.lower().startswith("say it in beats"):
                for line in text.splitlines():
                    m = re.match(r"^\s*[-*]\s*(.+?)\s*(?:→|->)\s*(.+)$", line)
                    if m:
                        beats.append({"tl": strip_md(m.group(1)), "beats": strip_md(m.group(2))})
        for m in re.finditer(r"^>\s*\[!question\][-+]?\s*(.*)\n((?:>.*\n?)*)", n.body, re.M):
            ans = " ".join(re.sub(r"^>\s?", "", x) for x in m.group(2).splitlines()).strip()
            questions.append({"q": inline_html(m.group(1)), "a": inline_html(ans)})
        canvas = None
        cm = re.search(r"!\[\[([^\]|]+\.canvas)", n.body)
        if cm:
            canvas = read_canvas(vault, Path(cm.group(1)).name)
        rest = re.sub(r"^>\s*\[!question\][-+]?.*\n(?:>.*\n?)*", "", drop_title(n.body), flags=re.M)
        rest = re.sub(r"!\[\[[^\]]+\.canvas\]\]", "", rest)
        out.append({"name": n.name, "minutes": str(n.meta.get("minutes") or ""), "center": str(n.meta.get("center") or ""),
                    "cat": str(n.meta.get("cat") or ""), "goal": first_callout(n.body), "tasks": tasks,
                    "questions": questions, "beats": beats, "canvas": canvas, "links": n.links,
                    "html": md_to_html(rest)})
    return sorted(out, key=lambda x: x["name"].lower())


def phrase_bank_set(n):
    """Phrase Bank.md "## The phrases" table | Situation | Tagalog | English | ... | as the set "Casual and polite".
    A cell "Casual. / Polite po." splits into tl (casual) and po (polite); the situation carries down blank cells."""
    rows, sit = [], ""
    for table in md_tables(dict(sections(n.body)).get("The phrases", "")):
        head = [strip_md(h).lower() for h in table[0]]
        if "tagalog" not in head:
            continue
        si, ti, ei = head.index("situation") if "situation" in head else None, head.index("tagalog"), head.index("english")
        for row in table[1:]:
            if len(row) <= max(ti, ei):
                continue
            if si is not None and strip_md(row[si]):
                sit = strip_md(row[si])
            tl = strip_md(row[ti])
            if not tl:
                continue
            casual, _, polite = (x.strip() for x in tl.partition(" / "))
            if not re.search(r"\b(po|ho|opo)\b", polite, re.I):
                casual, polite = tl, ""
            rows.append({"tl": casual, "po": polite, "en": strip_md(row[ei]), "situation": sit,
                         "links": links_in(" ".join(row[ti + 1:])), "beats": ""})
    return {"name": "Casual and polite", "locus": "", "cat": "particle", "note": n.name,
            "summary": "Everyday phrases by situation. Where a polite version is given, it usually just adds po: say the casual one, then again with po.",
            "phrases": rows, "html": ""}


def build_phrases(notes):
    """phrases/ notes: a "## Phrases" table | Tagalog | English | Links |, grouped as phrase sets."""
    out = []
    for n in notes.values():
        if n.type != "phrases":
            continue
        sec = dict(sections(n.body))
        rows = []
        for table in md_tables(sec.get("Phrases", "")):
            head = [strip_md(h).lower() for h in table[0]]
            if "tagalog" not in head:
                continue
            ti, ei = head.index("tagalog"), head.index("english") if "english" in head else 1
            li = head.index("links") if "links" in head else None
            for row in table[1:]:
                if len(row) <= max(ti, ei):
                    continue
                tl = strip_md(row[ti])
                if tl:
                    rows.append({"tl": tl, "en": strip_md(row[ei]),
                                 "links": links_in(row[li]) if li is not None and li < len(row) else []})
        beats = {}
        for line in sec.get("Say it in beats", "").splitlines():
            m = re.match(r"^\s*[-*]\s*(.+?)\s*(?:→|->)\s*(.+)$", line)
            if m:
                beats[audio_key(strip_md(m.group(1)))] = strip_md(m.group(2))
        for r in rows:
            r["beats"] = beats.get(audio_key(r["tl"].rstrip(".?!… ")), "") or beats.get(audio_key(r["tl"]), "")
        out.append({"name": n.name, "locus": str(n.meta.get("locus") or ""), "cat": str(n.meta.get("cat") or ""),
                    "summary": first_callout(n.body), "phrases": rows, "html": md_to_html(drop_title(n.body))})
    bank = next((n for n in notes.values() if n.name == "Phrase Bank"), None)
    if bank:
        out.append(phrase_bank_set(bank))
    return sorted(out, key=lambda x: x["name"].lower())


REGIONAL_FIELDS = ["word", "lang", "sounds", "pos", "en", "tl", "root", "theme", "season", "cat", "source", "shot", "verified"]


def build_regional(notes, vault: Path):
    """One note per word in another Philippine language (rehiyon/<lang>/), type "regional-word"."""
    out = []
    web = HERE / "web"
    for n in notes.values():
        if n.type != "regional-word":
            continue
        m = n.meta
        e = {k: str(m.get(k) or "") for k in REGIONAL_FIELDS}
        e["name"] = n.name
        e["word"] = e["word"] or n.name
        e["lang"] = e["lang"] or (n.folder.split("/")[1].title() if n.folder.count("/") else "")
        img = str(m.get("image") or "")
        if not img:
            em = re.search(r"!\[\[([^\]|]+\.(?:png|jpe?g|webp|gif))", n.body, re.I)
            img = em.group(1) if em else ""
        e["image"] = os.path.relpath(vault / img, web).replace(os.sep, "/") if img and (vault / img).exists() else ""
        sec = dict(sections(n.body))
        e["forms"] = [strip_md(re.sub(r"^\s*[-*]\s+", "", x)) for x in sec.get("Forms", "").splitlines() if re.match(r"^\s*[-*]\s+", x)]
        ex = {}
        for line in sec.get("Example", "").splitlines():
            mm = re.match(r"^\s*[-*>]*\s*\**(Kap\w*|Tag\w*|Eng\w*|Kapampangan|Tagalog|English)\**\s*[:·-]\s*(.+)$", line, re.I)
            if mm:
                ex[mm.group(1)[:3].lower()] = strip_md(mm.group(2))
        e["example"] = ex
        rl = [strip_md(re.sub(r"^\s*>\s*", "", x)).strip() for x in sec.get("Rose line", "").splitlines() if x.strip().startswith(">")]
        e["rose_line"] = [x for x in rl if x][:2]
        e["note"] = strip_md(re.sub(r"!\[\[[^\]]+\]\]", "", sec.get("Note", ""))).strip()
        rel = {}
        for line in n.body.splitlines():
            mm = re.match(r"^\s*(?:[-*]\s+)?([\w -]+?)::\s*(.*)$", line)
            if mm and links_in(mm.group(2)):
                rel.setdefault(mm.group(1).strip(), []).extend(links_in(mm.group(2)))
        e["relations"] = rel
        tln = (rel.get("tl-word") or [""])[0]
        if tln not in notes:
            tln = e["tl"] if e["tl"] in notes else ""
        e["tl_note"] = tln
        e["summary"] = first_callout(n.body)
        body = re.sub(r"!\[\[[^\]]+\]\]", "", drop_title(n.body))
        e["html"] = md_to_html(body)
        out.append(e)
    marks = stress_marks(notes)
    for e in out:
        e["accented"], e["stress_src"] = marks.get(e["name"], ("", ""))
    return sorted(out, key=lambda w: (w["lang"], w["name"].lower()))


def stress_marks(notes, source="Stress marks"):
    """{note name: (word with stress marks, sources)} from rehiyon/Stress marks.md (cousin words)
    or grammar/Tagalog stress marks.md, whose rows read | [[note|word]] | dáhon | AW | note |.
    A row without a mark gives nothing."""
    n = notes.get(source)
    out = {}
    if not n:
        return out
    for line in n.body.splitlines():
        m = re.match(r"^\|\s*\[\[([^\]|\\]+)(?:\\?\|[^\]]*)?\]\]\s*\|\s*([^|]*?)\s*\|\s*([^|]*?)\s*\|\s*([^|]*?)\s*\|", line)
        if m and m.group(2) not in ("", "—"):
            out[m.group(1)] = (m.group(2), m.group(3) + (" · " + m.group(4) if m.group(4) else ""))
    return out


POOK_FIELDS = ("room", "stair", "item", "meaning", "sounds", "imago", "statue", "action", "peg", "sentence", "reviewed")


COUSIN_VOICE = {"Bisaya": "facebook/mms-tts-ceb", "Waray": "facebook/mms-tts-war", "Kapampangan": "facebook/mms-tts-pam"}


def build_pook(notes):
    """Sub-loci (pook/, type "pook"): a barangay or nayon inside a locus, hanging from one
    station, with three rooms ("### 29.1 · Pintuan · To Be") that are full seals."""
    out = []
    for n in notes.values():
        if n.type != "pook":
            continue
        f = inline_fields(n.body)
        m = n.meta
        rooms = []
        for title, text in sections(n.body, 3):
            mm = re.match(r"^(\d+\.\d+)\s*·\s*([^·]+?)\s*·\s*(.+)$", title)
            if not mm:
                continue
            sf = inline_fields(text)
            st = {"num": mm.group(1), "room_tl": mm.group(2).strip(), "stair_name": mm.group(3).strip()}
            st.update({k: sf.get(k, "") for k in POOK_FIELDS})
            sent = st.get("sentence", "")
            sm = re.match(r"^\*(.+?)\*\s*·\s*(.+)$", sent.strip())
            st["tl"], st["en"] = (sm.group(1), sm.group(2)) if sm else (strip_md(sent), "")
            st["html"] = {k: inline_html(v) for k, v in st.items() if isinstance(v, str) and k in POOK_FIELDS}
            for k in POOK_FIELDS:
                st[k] = strip_md(st[k])
            rooms.append(st)
        facts = dict(sections(n.body)).get("Facts", "")
        nasa = f.get("nasa", "")
        nm = re.match(r"^\*(.+?)\*\s*·\s*(.+)$", nasa.strip())
        lat, lon = m.get("lat"), m.get("lon")
        out.append({
            "name": n.name, "locus": str(m.get("locus", "")), "kind": str(m.get("kind", "")),
            "parent_station": int(m.get("parent_station") or 0), "unit": str(m.get("unit", "")),
            "psgc": str(m.get("psgc", "") or ""), "summary": first_callout(n.body),
            "nasa_tl": nm.group(1) if nm else strip_md(nasa), "nasa_en": nm.group(2) if nm else "",
            "geo": {"lat": float(lat) if lat not in (None, "") else None, "lon": float(lon) if lon not in (None, "") else None},
            "facts_html": md_to_html(facts), "rooms": rooms, "html": md_to_html(drop_title(n.body)),
            # a language pook (rehiyon): its room words are read by that language's own recorded voice
            "lang": str(m.get("lang", "") or ""), "voice": COUSIN_VOICE.get(str(m.get("lang", "") or ""), ""),
        })
    return sorted(out, key=lambda p: (p["parent_station"], p["name"]))


# "Learn more" links: the app works offline, these open the wider web when there is one.
WIKI = "https://en.wikipedia.org/wiki/"
WIKI_SEARCH = "https://en.wikipedia.org/w/index.php?search="
WIKT = "https://en.wiktionary.org/wiki/"
WIKT_SEARCH = "https://en.wiktionary.org/w/index.php?search="
KWF = "https://kwfdiksiyonaryo.ph/"
LOCUS_WIKI = {
    "Pinellas Park": "Pinellas_Park,_Florida", "Bulacan": "Bulacan", "Marilao": "Marilao", "Caloocan": "Caloocan",
    "Pasig": "Pasig", "Baguio": "Baguio", "Zambales": "Zambales", "Boracay": "Boracay", "Bohol": "Bohol",
    "Cabagan": "Cabagan", "Palawan": "Palawan", "Siargao": "Siargao", "Tacloban": "Tacloban",
    "Laguna": "Calamba,_Laguna", "Maynila": "Tondo,_Manila", "Pampanga": "Pampanga", "Cebu": "Cebu",
    "Morro Bay": "First_landing_of_Filipinos_in_the_United_States", "Stockton": "Little_Manila,_Stockton,_California",
    "San Francisco": "Manilatown,_San_Francisco", "Delano": "Delano_grape_strike", "Los Angeles": "Historic_Filipinotown,_Los_Angeles",
    "Saint Malo": "Saint_Malo,_Louisiana", "Hawaii": "Sakadas", "Juneau": "Filipinos_in_Alaska", "Washington DC": "Government_in_exile_of_the_Commonwealth_of_the_Philippines",
}
WIKT_LANG = {"Bisaya": ("Cebuano", "Cebuano"), "Kapampangan": ("Kapampangan", "Kapampangan"), "Waray": ("Waray-Waray", "Waray-Waray")}
SEARCH_TYPES = {"place", "history", "diplomacy", "culture", "concept"}


def _q(s: str) -> str:
    from urllib.parse import quote
    return quote(s.strip(), safe="")


def build_learn(notes, pook):
    """{note name: [{t: label, u: url}]} for words, regional words, loci, pook, places and history.
    Any note can add its own with a line  learn:: [label](https://...)."""
    out = {}
    add = lambda name, t, u: out.setdefault(name, []).append({"t": t, "u": u})
    single = re.compile(r"^[A-Za-zÀ-ÿ'\-]+$")
    for n in notes.values():
        m = n.meta
        if n.type == "word":
            tl = str(m.get("tl") or n.name).strip()
            if single.match(tl):
                add(n.name, "Wiktionary · Tagalog", WIKT + _q(tl.lower()) + "#Tagalog")
            add(n.name, "KWF Diksiyonaryo (search there)", KWF)
        elif n.type == "regional-word":
            lang = str(m.get("lang") or "")
            w = str(m.get("word") or n.name).strip()
            if lang in WIKT_LANG and single.match(w):
                add(n.name, "Wiktionary · " + WIKT_LANG[lang][0] + " (search)", WIKT_SEARCH + _q(w.lower()))
        elif n.type == "locus" and n.name in LOCUS_WIKI:
            add(n.name, "Wikipedia · " + LOCUS_WIKI[n.name].replace("_", " "), WIKI + LOCUS_WIKI[n.name])
        elif n.type in SEARCH_TYPES:
            add(n.name, "Wikipedia (search)", WIKI_SEARCH + _q(n.name.split(" - ")[0]))
        for line in n.body.splitlines():
            mm = re.match(r"^\s*(?:[-*]\s+)?learn::\s*(.+)$", line)
            if mm:
                for lm in EXTLINK.finditer(mm.group(1)):
                    add(n.name, lm.group(1), lm.group(2))
    for p in pook:
        town = re.sub(r"^(lungsod|bayan|lalawigan)\s+ng\s+", "", p.get("unit", "")).strip()
        add(p["name"], "Wikipedia (search)", WIKI_SEARCH + _q(f"{p['name']} {town}".strip()))
    return out


def build_collections(notes):
    """Every other note, grouped by top folder: stories/, kultura/, media/, side-wing/, baybayin/, pegs/ ..."""
    col = {}
    for n in notes.values():
        if n.type in HANDLED_TYPES or not n.folder:
            continue
        top = n.folder.split("/")[0]
        body = drop_title(n.body)
        vocab = []
        for title, text in sections(body):
            if re.search(r"vocab|talasalitaan|salita|words", title, re.I):
                for table in md_tables(text):
                    for row in table[1:]:
                        if len(row) >= 2:
                            vocab.append({"tl": strip_md(row[0]), "en": strip_md(row[1])})
        questions = []
        for title, text in sections(body):
            if re.search(r"question|tanong", title, re.I):
                questions += [strip_md(m.group(1)) for m in re.finditer(r"^\s*(?:\d+\.|[-*])\s+(.+)$", text, re.M)]
        col.setdefault(top, []).append({
            "name": n.name, "type": n.type, "folder": n.folder, "meta": _plain_meta(n.meta),
            "summary": first_callout(n.body), "html": md_to_html(body), "md": body,
            "vocab": vocab, "questions": questions, "links": n.links,
        })
    for v in col.values():
        v.sort(key=lambda x: x["name"].lower())
    return col


def build_major(notes):
    """Rows of the side-by-side table in the peg-system note."""
    rows = []
    for n in notes.values():
        if n.type != "peg-system":
            continue
        for _, text in sections(n.body):
            for table in md_tables(text):
                hdr = [strip_md(c).lower() for c in table[0]]
                if "digit" not in hdr:
                    continue
                for row in table[1:]:
                    row = row + [""] * (len(hdr) - len(row))
                    rows.append({hdr[k]: strip_md(row[k]) for k in range(len(hdr))})
    return rows


# --------------------------------------------------------------------------
# The Rose check
# --------------------------------------------------------------------------
def rose_check(notes, max_hops=4):
    out_links = {name: set(l for l in n.links if l in notes) for name, n in notes.items()}
    in_links = {name: set() for name in notes}
    for a, outs in out_links.items():
        for b in outs:
            in_links[b].add(a)
    # Paths found by walking outgoing links toward Rose.
    rev = {name: set() for name in notes}  # b -> notes linking to b
    for a, outs in out_links.items():
        for b in outs:
            rev[b].add(a)
    path_to_rose = {ROSE: [ROSE]} if ROSE in notes else {}
    q = deque([ROSE]) if ROSE in notes else deque()
    while q:
        cur = q.popleft()
        if len(path_to_rose[cur]) > max_hops:
            continue
        for prev in rev[cur]:
            if prev not in path_to_rose and notes[cur].type not in HUB_TYPES:
                path_to_rose[prev] = [prev] + path_to_rose[cur]
                q.append(prev)
    report = {"direct": [], "via": [], "named_by_rose": [], "loose": []}
    rose_out = out_links.get(ROSE, set())
    for name, n in sorted(notes.items()):
        if n.type not in ("locus", "person", "exercise", "sentence", "chain", "bridge") or name == ROSE:
            continue
        entry = {"note": name, "type": n.type}
        if ROSE in out_links[name]:
            report["direct"].append(entry)
        elif name in path_to_rose:
            entry["path"] = path_to_rose[name]
            report["via"].append(entry)
        elif name in rose_out:
            report["named_by_rose"].append(entry)
        else:
            report["loose"].append(entry)
    total = sum(len(v) for v in report.values())
    tied = total - len(report["loose"])
    report["score"] = {"tied": tied, "total": total}
    return report


# --------------------------------------------------------------------------
def add_larawan(loci, vault: Path, pook=()):
    """Larawan memory pictures. Returns data.larawan (every picture in the bank, with "pic" set
    only when it was made on this computer: tools/larawan/generate.py writes _media/larawan/),
    and gives each station st["pic"]. Nothing made, nothing shown."""
    pj = vault / "_data" / "larawan" / "prompts.json"
    if not pj.exists():
        return {"items": [], "made": 0}
    bank = json.loads(pj.read_text(encoding="utf-8"))
    web, media = HERE / "web", vault / "_media" / "larawan"
    keep = ("id", "kind", "station", "locus", "stair", "word", "meaning", "title", "prompt", "file", "from", "to", "pair", "pook", "room")
    items = []
    for i in bank["items"]:
        e = {k: i[k] for k in keep if k in i}
        f = media / i["file"]
        e["pic"] = os.path.relpath(f, web).replace(os.sep, "/") if f.exists() else ""
        # other versions of the same picture, e.g. <id>.png from another painter or "<id> - Copy.jpg"
        stem = Path(i["file"]).stem
        alts = sorted(a for a in media.glob(glob.escape(stem) + "*")
                      if a.name != i["file"] and a.suffix.lower() in (".jpg", ".jpeg", ".png", ".webp")
                      and (a.stem == stem or a.stem.startswith(stem + " ")))
        if alts:
            e["alts"] = [os.path.relpath(a, web).replace(os.sep, "/") for a in alts]
        items.append(e)
    by_station = {e["station"]: e["pic"] for e in items if e.get("kind") == "station"}
    n = 0
    for L in loci:
        for st in L["stations"]:
            n += 1
            if by_station.get(n):
                st["pic"] = by_station[n]
    by_room = {(e["pook"], e["room"]): e["pic"] for e in items if e.get("kind") == "pook" and e["pic"]}
    for P in pook:
        for r in P.get("rooms", []):
            if by_room.get((P["name"], r.get("num"))):
                r["pic"] = by_room[(P["name"], r["num"])]
    return {"items": items, "made": sum(1 for e in items if e["pic"]), "style": bank.get("style", "")}


def build(vault: Path):
    notes = read_vault(vault)
    if not notes:
        sys.exit(f"No notes found in {vault}")
    rose_note = notes.get(ROSE)
    loci = palace_order(build_loci(notes), rose_note)
    imgs = rose_images(rose_note)
    for L in loci:
        note = notes[L["name"]]
        g = GEO.get(L["name"])
        lat, lon = note.meta.get("lat"), note.meta.get("lon")
        L["geo"] = {
            "lat": float(lat) if lat not in (None, "") else (g[0] if g else None),
            "lon": float(lon) if lon not in (None, "") else (g[1] if g else None),
            "region": str(note.meta.get("region") or (g[2] if g else "")),
            "island": str(note.meta.get("island") or (g[3] if g else "")),
            "country": str(note.meta.get("country") or ("USA" if g and g[3] == "USA" else "Pilipinas")),
        }
        L["capital"] = str(note.meta.get("capital") or "")
        L["capital_now"] = str(note.meta.get("capital-now") or "")  # the country's capital today: a full star
        L["baybayin"] = baybayin(L["name"])
        L["rose_image"] = imgs.get(L["name"], {}).get("image", "")
        L["exercise"] = imgs.get(L["name"], {}).get("exercise", "")
    home = ""
    if rose_note:
        m = re.search(r"home station is \[\[([^\]|]+)", rose_note.body)
        home = m.group(1) if m else ""
    locus_names = [L["name"] for L in loci]
    sentences = build_sentences(notes, locus_names)
    exercises = build_exercises(notes)
    grammar = build_grammar(notes)
    words = build_words(notes)
    tl_marks = stress_marks(notes, "Tagalog stress marks")
    for w in words:
        w["accented"], w["stress_src"] = tl_marks.get(w["name"], ("", ""))
    auto_tag_sentences(sentences, loci, words)
    people = build_people(notes)
    chains = build_simple(notes, "chain", ["from", "to", "resonance", "kind", "rose"])
    bridges = build_simple(notes, "bridge", ["wing", "tl", "zh", "en", "leads_to"])
    guides = [{"name": n.name, "html": md_to_html(drop_title(n.body))}
              for n in notes.values() if n.type in ("guide", "index", "map", "note") and n.folder == ""]
    check = rose_check(notes)
    collections = build_collections(notes)
    regional = build_regional(notes, vault)
    pook = build_pook(notes)
    larawan = add_larawan(loci, vault, pook)   # stations and pook rooms get their pictures
    learn = build_learn(notes, pook)
    phrases = build_phrases(notes)
    study = build_study(notes, vault)
    audio = audio_index(vault)
    major = build_major(notes)
    verbs = [w for w in words if w["forms"]]
    # The Tagalog Tree (written into the vault by tools/tree/grow.py); missing file = no Puno room data.
    tp = vault / "_data" / "puno" / "tree.json"
    tree = json.loads(tp.read_text(encoding="utf-8")) if tp.exists() else None
    # The memory wheel (written into the vault by tools/gulong/make_gulong.py); missing file = no Gulong data.
    gp = vault / "_data" / "gulong" / "gulong.json"
    gulong = json.loads(gp.read_text(encoding="utf-8")) if gp.exists() else None
    # Butas, the gap drill (written into the vault by tools/butas/make_butas.py); missing file = no Butas room data.
    bp = vault / "_data" / "butas" / "butas.json"
    butas = json.loads(bp.read_text(encoding="utf-8")) if bp.exists() else None
    # Tatlong Saksi, the crowd witness's word lists (tools/saksi/make_corpus.py); missing file = no crowd witness.
    sp = vault / "_data" / "saksi" / "corpus.json"
    saksi = json.loads(sp.read_text(encoding="utf-8")) if sp.exists() else None
    # The Peace Gate (rasad/Pintuan ng Kapayapaan.md, type gate): its table of four peace words is the master.
    pintuan = None
    for n in notes.values():
        if n.type == "gate":
            for _, text in sections(drop_title(n.body)):
                for table in md_tables(text):
                    hdr = [strip_md(c).lower() for c in table[0]]
                    if "salita" in hdr:
                        keys = ["lang", "w", "root", "affix", "rootmean", "ex", "en", "src"]
                        pintuan = {"name": n.name, "summary": first_callout(n.body), "html": md_to_html(drop_title(n.body)),
                                   "doors": [dict(zip(keys, [strip_md(c) for c in row])) for row in table[1:]]}
    assert pintuan is None or len(pintuan["doors"]) == 4, "the Peace Gate has four doors"
    # Tingin ng Dayuhan, old outsider sentences (tools/tingin/make_tingin.py); PRIVATE copy only, missing file = empty room.
    tg = vault / "_data" / "tingin" / "tingin.json"
    tingin = json.loads(tg.read_text(encoding="utf-8")) if tg.exists() else None
    index = {name: {"type": n.type, "path": n.rel} for name, n in notes.items()}

    data = {
        "meta": {
            "title": "Diwa ng Tahanan",
            "built": _dt.datetime.now().strftime("%Y-%m-%d %H:%M"),
            "vault": vault.name,
            "counts": {
                "notes": len(notes), "loci": len(loci), "stations": sum(len(L["stations"]) for L in loci),
                "stations_filled": sum(L["filled"] for L in loci), "sentences": len(sentences),
                "exercises": len(exercises), "grammar": len(grammar), "words": len(words),
                "people": len(people), "chains": len(chains), "bridges": len(bridges), "regional": len(regional), "pook": len(pook), "pook_rooms": sum(len(p["rooms"]) for p in pook),
            },
            "rings": RINGS,
        },
        "rose": {"name": ROSE, "home": home, "html": md_to_html(drop_title(rose_note.body)) if rose_note else ""},
        "loci": loci, "sentences": sentences, "exercises": exercises, "grammar": grammar,
        "words": words, "people": people, "chains": chains, "bridges": bridges,
        "guides": guides, "rose_check": check, "index": index,
        "collections": collections, "regional": regional, "pook": pook, "learn": learn, "phrases": phrases, "study": study, "audio": audio, "major": major, "verbs": [w["name"] for w in verbs], "tree": tree, "gulong": gulong, "butas": butas, "saksi": saksi, "tingin": tingin, "pintuan": pintuan, "larawan": larawan,
        # Drop-in replacements for the hard-coded lists in tahanan-app.html
        "app": {
            "LOCI": [{"name": L["name"], "theme": L["theme"], "seeds": ", ".join(L["seeds"])} for L in loci],
            "PLACES": [L["name"] for L in loci if L["name"] != "Pinellas Park"],
            "LINKS": [{"id": f"v{i}", "from": ch["from"], "to": ch["to"], "resonance": ch.get("resonance", ""),
                       "type": ch.get("kind") if ch.get("kind") in ("fixed", "reversed", "fluid") else "fluid"}
                      for i, ch in enumerate(chains) if ch.get("from") and ch.get("to")],
        },
    }
    return data


def audio_index(vault: Path):
    """Recordings made by tools/make_audio.py: {base, voice, files: {text key: mp3}}."""
    idx = vault / "_audio" / "index.json"
    if not idx.is_file():
        return {"base": "", "voice": "", "voices": [], "files": {}}
    try:
        data = json.loads(idx.read_text(encoding="utf-8"))
    except ValueError:
        return {"base": "", "voice": "", "voices": [], "files": {}}
    voice = data.get("default") or next((k for k in data if k != "default"), "")
    base = os.path.relpath(vault / "_audio", HERE / "web").replace(os.sep, "/")
    return {"base": base, "voice": voice, "voices": [k for k in data if k != "default"],
            "files": data.get(voice, {}), "all": {k: v for k, v in data.items() if k != "default"}}


def copy_fonts(vault: Path) -> bool:
    """Copy the vault's embedded Philippine-script font css (_fonts/tahanan-fonts.css) next to the web app."""
    src = vault / "_fonts" / "tahanan-fonts.css"
    if not src.is_file():
        return False
    dst = HERE / "web" / "fonts" / "tahanan-fonts.css"
    dst.parent.mkdir(parents=True, exist_ok=True)
    if not dst.exists() or dst.read_bytes() != src.read_bytes():
        dst.write_bytes(src.read_bytes())
    return True


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--vault", default=os.environ.get("TAHANAN_VAULT", str(DEFAULT_VAULT)))
    ap.add_argument("--out", default=str(OUT_DIR))
    ap.add_argument("--quiet", action="store_true")
    a = ap.parse_args(argv)
    vault, out = Path(a.vault).expanduser().resolve(), Path(a.out).resolve()
    if not vault.is_dir():
        sys.exit(f"Vault folder not found: {vault}\nPass --vault \"path/to/TAHANAN Vault\".")
    data = build(vault)
    out.mkdir(parents=True, exist_ok=True)
    js = json.dumps(data, ensure_ascii=False, separators=(",", ":"))
    (out / "app_data.json").write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
    (out / "app_data.js").write_text("window.TAHANAN_DATA = " + js + ";\n", encoding="utf-8")
    fonts = copy_fonts(vault)
    if not a.quiet:
        c, rc = data["meta"]["counts"], data["rose_check"]
        print(f"Diwa ng Tahanan: read {c['notes']} notes from {vault}")
        print(f"  {c['loci']} loci ({c['stations_filled']}/{c['stations']} stations filled), "
              f"{c['sentences']} sentences, {c['exercises']} exercises, {c['grammar']} grammar notes, {c['words']} words")
        print(f"  Rose check: {rc['score']['tied']}/{rc['score']['total']} notes lead back to Rose")
        for e in rc["loose"][:12]:
            print(f"    loose: {e['note']} ({e['type']})")
        if len(rc["loose"]) > 12:
            print(f"    ... and {len(rc['loose']) - 12} more")
        print(f"  wrote {out / 'app_data.json'} and app_data.js" + (" (+ Philippine script fonts)" if fonts else ""))


if __name__ == "__main__":
    main()
