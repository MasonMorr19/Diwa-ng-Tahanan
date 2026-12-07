#!/usr/bin/env python3
"""Vault health check for the TAHANAN Vault.

Reads every note and reports how healthy the Zettelkasten is: broken links,
notes with too few links, how far each note is from Rose, how many palace
stations are filled, and whether the shapes the app depends on are intact.

    python tools/vault_health.py                 # report to the terminal
    python tools/vault_health.py --summary out.md  # also write a Markdown report

Exit code 1 only for problems that would break the app or Obsidian
(an unreadable front matter block, a phrase note whose beats lines lost their
shape, two notes with the same name). Everything else is feedback, not failure.
No dependencies beyond the Python standard library.
"""
import argparse
import os
import re
import sys
from collections import Counter, defaultdict, deque
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_VAULT = ROOT / "TAHANAN Vault"
ROSE = "Rose"
WIKILINK = re.compile(r"(!?)\[\[([^\]|#^]+)(?:[#^][^\]|]*)?(?:\|[^\]]*)?\]\]")
HUB_TYPES = {"index", "map", "moc", "hub", "sentence-bank", "drill", "sanga"}
STAIRS = ("I", "II", "III", "IV", "V", "VI", "VII")


def front_matter(text):
    if not text.startswith("---"):
        return None, text
    m = re.match(r"^---\s*\n(.*?)\n---\s*(?:\n|$)", text, re.S)
    if not m:
        return False, text
    meta = {}
    for line in m.group(1).splitlines():
        kv = re.match(r"^([\w-]+)\s*:\s*(.*)$", line)
        if kv:
            meta[kv.group(1)] = kv.group(2).strip().strip('"')
    return meta, text[m.end():]


def strip_code(text):
    text = re.sub(r"```.*?```", "", text, flags=re.S)
    return re.sub(r"`[^`\n]*`", "", text)


def read(vault):
    notes, files, dupes, bad_fm = {}, set(), [], []
    for p in sorted(vault.rglob("*")):
        rel = p.relative_to(vault)
        if any(part.startswith(".") for part in rel.parts):
            continue
        if p.is_file():
            files.add(p.name)
            files.add(str(rel).replace(os.sep, "/"))
        if p.suffix != ".md" or not p.is_file():
            continue
        text = p.read_text(encoding="utf-8", errors="replace")
        meta, body = front_matter(text)
        if meta is False:
            bad_fm.append(str(rel))
            meta = {}
        name = p.stem
        if name in notes:
            dupes.append((name, notes[name]["path"], str(rel)))
        links = [(bool(m.group(1)), m.group(2).strip()) for m in WIKILINK.finditer(strip_code(body))]
        notes[name] = {"path": str(rel), "meta": meta or {}, "body": body, "links": links,
                       "private": rel.parts[0].startswith("_")}
    return notes, files, dupes, bad_fm


def resolve(target, notes, files):
    t = target.rstrip("\\").strip().replace("\\", "/")
    base = t.rsplit("/", 1)[-1]
    if base in notes or t in notes:
        return base if base in notes else t
    if base.endswith(".md") and base[:-3] in notes:
        return base[:-3]
    if t in files or base in files:
        return "<file>"
    return None


def steps_to_rose(graph, notes):
    """Undirected distance to Rose, not passing through index/map notes."""
    und = defaultdict(set)
    for a, outs in graph.items():
        for b in outs:
            und[a].add(b)
            und[b].add(a)
    dist = {ROSE: 0}
    q = deque([ROSE])
    while q:
        cur = q.popleft()
        if cur != ROSE and notes[cur]["meta"].get("type") in HUB_TYPES:
            continue
        for nxt in und[cur]:
            if nxt not in dist:
                dist[nxt] = dist[cur] + 1
                q.append(nxt)
    return dist


def stations(notes):
    filled, total, empty = 0, 0, []
    for name, n in notes.items():
        if n["meta"].get("type") != "locus" or n["private"]:
            continue
        for m in re.finditer(r"^### (\S+) · [^\n]*\n(.*?)(?=^### |^## |\Z)", n["body"], re.S | re.M):
            if m.group(1) not in STAIRS:
                continue
            total += 1
            if re.search(r"^item::[ \t]*\S", m.group(2), re.M):
                filled += 1
            else:
                empty.append(f"{name} {m.group(1)}")
    return filled, total, empty


def shape_problems(notes):
    errs = []
    for name, n in notes.items():
        t = n["meta"].get("type")
        if t == "phrases":
            sec = re.search(r"^## Say it in beats\s*\n(.*?)(?=^## |\Z)", n["body"], re.S | re.M)
            if sec:
                for line in sec.group(1).splitlines():
                    if line.startswith("- ") and not re.match(r"^- .+ → \*.+\*\s*$", line):
                        errs.append(f"{n['path']}: beats line should read '- X → *X·beats*': {line.strip()[:60]}")
        if t == "study-guide":
            if not re.search(r"^- \[[ x]\] ", n["body"], re.M):
                errs.append(f"{n['path']}: study guide has no '- [ ]' tasks")
    return errs


def main(argv=None):
    ap = argparse.ArgumentParser(description="Vault health check")
    ap.add_argument("--vault", default=str(DEFAULT_VAULT))
    ap.add_argument("--summary", help="write a Markdown report to this file (appends)")
    a = ap.parse_args(argv)
    vault = Path(a.vault)
    if not vault.is_dir():
        sys.exit(f"Vault not found: {vault}")

    notes, files, dupes, bad_fm = read(vault)
    graph, broken, n_links = defaultdict(set), [], 0
    for name, n in notes.items():
        for embed, target in n["links"]:
            r = resolve(target, notes, files)
            if r is None:
                broken.append((n["path"], target))
            elif r != "<file>":
                n_links += 1
                if r != name:
                    graph[name].add(r)
    inbound = Counter(b for outs in graph.values() for b in outs)
    degree = {k: len(graph[k]) + inbound[k] for k in notes}
    public = [k for k in notes if not notes[k]["private"]]
    weak = sorted((k for k in public if degree[k] <= 2), key=lambda k: (degree[k], k))
    dist = steps_to_rose(graph, notes) if ROSE in notes else {}
    far = sorted(k for k in public if k not in dist)
    hist = Counter(min(dist[k], 4) for k in public if k in dist and k != ROSE)
    hubs = sorted(public, key=lambda k: -inbound[k])[:10]
    types = Counter(notes[k]["meta"].get("type", "(none)") for k in public)
    filled, total, empty = stations(notes)
    unverified = sum(1 for k in public if notes[k]["meta"].get("verified", "").lower() == "no")
    warn_lines = sum(n["body"].count("⚠️") for n in notes.values())
    shapes = shape_problems(notes)

    errors = []
    errors += [f"{p}: front matter block is not closed with '---'" for p in bad_fm]
    errors += [f"two notes named '{a_}': {p1} and {p2}" for a_, p1, p2 in dupes]
    errors += shapes

    L = []
    ok = "✅" if not errors else "❌"
    L.append(f"## {ok} Vault health")
    L.append("")
    L.append(f"| | |\n|---|---|")
    L.append(f"| Notes | {len(public)} (+{len(notes) - len(public)} in _ folders) |")
    L.append(f"| Links between notes | {n_links} |")
    L.append(f"| Palace stations filled | {filled} / {total} |")
    L.append(f"| Notes within 3 steps of Rose | {sum(v for s, v in hist.items() if s <= 3)} / {len(public) - 1} |")
    L.append(f"| Weak notes (2 links or fewer) | {len(weak)} |")
    L.append(f"| Broken links | {len(broken)} |")
    L.append(f"| Still unverified (`verified: no`) | {unverified} |")
    L.append(f"| ⚠️ marks in the text | {warn_lines} |")
    L.append("")
    L.append("**Steps to Rose:** " + " · ".join(
        f"{'4+' if s == 4 else s} step{'s' if s != 1 else ''}: {hist[s]}" for s in sorted(hist)) +
        (f" · only through an index: {len(far)}" if far else ""))
    L.append("")
    L.append("**Biggest hubs:** " + ", ".join(f"{k} ({inbound[k]})" for k in hubs))
    L.append("")
    L.append("**Note types:** " + ", ".join(f"{t} {c}" for t, c in types.most_common()))
    if errors:
        L += ["", "### ❌ Must fix (breaks the app or Obsidian)", ""] + [f"- {e}" for e in errors[:40]]
    if broken:
        L += ["", f"<details><summary>Broken links ({len(broken)})</summary>", ""]
        L += [f"- `{p}` → [[{t}]]" for p, t in broken[:80]]
        L += ["", "</details>"]
    if weak:
        L += ["", f"<details><summary>Weak notes to link up next ({len(weak)})</summary>", ""]
        L += [f"- {k} ({degree[k]})" for k in weak[:80]]
        L += ["", "</details>"]
    if far:
        L += ["", f"<details><summary>Reach Rose only through an index or map ({len(far)})</summary>", ""]
        L += [f"- {k}" for k in far[:80]] + ["", "</details>"]
    if empty:
        by_locus = defaultdict(list)
        for s in empty:
            loc, st = s.rsplit(" ", 1)
            by_locus[loc].append(st)
        L += ["", f"<details><summary>Empty stations ({len(empty)})</summary>", ""]
        L += [f"- {loc}: {', '.join(sts)}" for loc, sts in sorted(by_locus.items())]
        L += ["", "</details>"]
    report = "\n".join(L) + "\n"
    print(report)
    if a.summary:
        with open(a.summary, "a", encoding="utf-8") as f:
            f.write(report)
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
