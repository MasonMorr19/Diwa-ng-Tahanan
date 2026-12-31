"""Relations lines written by tools/hidden_links.py, shared with every generator.

Generators rebuild whole notes. Without this, they would erase the
`words-inside::`, `same-form::` and `tl-uses::` lines that hidden_links.py adds, and the two
--check steps would fight. Each generator calls keep_auto(old, new) before it
compares or writes, so the auto lines survive a rebuild. Standard library only.
"""
import re

AUTO_KEYS = ("words-inside", "same-form", "tl-uses")
AUTO_LINE = re.compile(r"^\s*[-*]\s+(?:%s)::.*\n?" % "|".join(AUTO_KEYS), re.M)
# Lines a generator must carry over: the auto lines plus hand-made bridges
# (`- tulay:: [[note]] · why`), so a bridge you write survives a rebuild.
KEEP_LINE = re.compile(r"^\s*[-*]\s+(?:%s|tulay)::.*\n?" % "|".join(AUTO_KEYS), re.M)


def put_line(text, line):
    """Drop old auto lines, then add `line` (may hold several lines) at the end of ## Relations."""
    text = AUTO_LINE.sub("", text)
    if not line:
        return text
    m = re.search(r"^## Relations[^\n]*\n", text, re.M)
    if not m:
        block = "## Relations\n\n" + line + "\n\n"
        pm = re.search(r"^## My palace", text, re.M)
        if pm:
            return text[:pm.start()] + block + text[pm.start():]
        return text.rstrip("\n") + "\n\n" + block.rstrip("\n") + "\n"
    nxt = re.search(r"^## ", text[m.end():], re.M)
    end = m.end() + nxt.start() if nxt else len(text)
    section = text[m.end():end].rstrip("\n")
    tail = "\n\n" + text[end:] if nxt else "\n"
    return text[:m.end()] + section + "\n" + line + tail


def keep_auto(old, new):
    """Carry the auto and tulay:: lines of the note on disk (`old`) into the rebuilt text."""
    if not old:
        return new
    lines = "".join(KEEP_LINE.findall(old)).rstrip("\n")
    if not lines:
        return new
    hand = "".join(l for l in KEEP_LINE.findall(old) if not AUTO_LINE.match(l))
    if hand:  # tulay lines: drop any copy the generator wrote, then re-add once
        new = KEEP_LINE.sub("", new)
    return put_line(new, lines)
