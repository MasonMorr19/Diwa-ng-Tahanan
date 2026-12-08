"""Record the vault in a real Filipino voice, once, so the app can speak offline.

    py tools/make_audio.py                 (or double-click make_audio.bat)
    py tools/make_audio.py --voice angelo  (the male voice)

Uses Microsoft's free neural Filipino voices (fil-PH Blessica / Angelo) through the
edge-tts package. It needs the internet only while it runs. Every word, word form,
sentence and syllable in your vault becomes a small mp3 in  TAHANAN Vault/_audio/ ,
listed in _audio/index.json. Files that already exist are skipped, so re-run it
whenever you add notes and only the new ones are recorded.

The app looks in _audio first and plays the recording; it only falls back to the
browser's own voice for text that has no recording yet.
"""
from __future__ import annotations

import argparse
import asyncio
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HERE))
import build_data  # noqa: E402
import tahanan_codes as codes  # noqa: E402

VOICES = {"blessica": "fil-PH-BlessicaNeural", "angelo": "fil-PH-AngeloNeural"}


SAY_KEYS = {"tl", "po", "nasa_tl", "rose_image"}      # every field the app puts behind a 🔈 button
SAY_LISTS = {"rose_line", "rose", "lines"}


def sweep(data):
    """Every other speakable string in the app data (riddles, idioms, verse, wheel, tree, rooms...),
    so the whole app speaks in the recorded voice, not only Tinig. Long texts are also split into
    sentences, because the app plays a long text sentence by sentence when it has no single clip."""
    found = []

    def add(t):
        t = str(t).replace("🌹", "").strip()
        if t and any(ch.isalpha() for ch in t) and len(t) <= 400:
            found.append(t)
            parts = [x.strip() for x in re.split(r"(?<=[.!?…])\s+|\s+[—·]\s+", t) if x.strip()]
            if len(parts) > 1:
                found.extend(parts)

    def walk(o):
        if isinstance(o, dict):
            for k, v in o.items():
                if k in SAY_KEYS and isinstance(v, str):
                    add(v)
                elif k in SAY_LISTS and isinstance(v, list):
                    for x in v:
                        if isinstance(x, str):
                            add(x)
                        else:
                            walk(x)
                else:
                    walk(v)
        elif isinstance(o, list):
            for x in o:
                walk(x)
    walk({k: v for k, v in data.items() if k != "audio"})
    return found


def texts(data):
    """(kind, text) for everything the app can say."""
    out = []
    for w in data["words"]:
        out.append(("word", w["tl"]))
        for forms in (w.get("forms") or {}).values():
            out += [("word", f) for f in forms if f]
    for s in data["sentences"]:
        out.append(("sentence", s["tl"]))
    for ps in data.get("phrases", []):
        for ph in ps["phrases"]:
            out.append(("sentence", ph["tl"].replace("...", "…")))
    for r in data.get("regional", []):
        if r.get("tl"):
            out.append(("word", r["tl"]))
        for line in (r.get("rose_line") or [])[:1]:
            out.append(("sentence", line.replace("🌹", "").strip()))
    for L in data["loci"]:
        out.append(("word", L["name"]))
        for st in L["stations"]:
            if st.get("item"):
                out.append(("word", st["item"]))
            if st.get("sentence"):
                out.append(("sentence", st["sentence"]))
    out += [("sentence", t) for t in sweep(data)]
    sylls = set()
    given = {w["tl"].lower(): w["syllables"] for w in data["words"] if w.get("syllables")}
    for kind, t in list(out):
        for word in t.replace("—", " ").split():
            word = word.strip(".,!?;:\"“”()«»…")
            if word:
                sylls.update(s.lower() for s in (given.get(word.lower()) or codes.syllables(word)))
    out += [("syllable", s) for s in sorted(sylls) if any(ch in codes.VOWELS for ch in s)]
    seen, uniq = set(), []
    for kind, t in out:
        k = ("syl:" if kind == "syllable" else "") + codes.audio_key(t)
        if t and k not in seen:
            seen.add(k)
            uniq.append((kind, t, k))
    return uniq


async def record(items, folder: Path, voice: str, index: dict, workers: int = 4):
    import edge_tts
    q = asyncio.Queue()
    for it in items:
        q.put_nowait(it)
    done = {"n": 0, "fail": 0}

    async def worker():
        while not q.empty():
            kind, text, key = q.get_nowait()
            name = codes.audio_file(voice + "|" + key)
            path = folder / name
            if not path.exists():
                say = text
                if kind == "syllable":
                    say = text + "."  # a full stop makes the voice say the syllable, not spell it
                try:
                    rate = "-10%" if kind == "syllable" else "+0%"
                    await edge_tts.Communicate(say, voice, rate=rate).save(str(path))
                except Exception as e:  # network hiccup: skip, it is retried next run
                    done["fail"] += 1
                    print(f"  could not record {text!r}: {e.__class__.__name__}")
                    path.unlink(missing_ok=True)
                    continue
            index[key] = name
            done["n"] += 1
            if done["n"] % 50 == 0:
                print(f"  {done['n']} / {len(items)}")

    await asyncio.gather(*(worker() for _ in range(workers)))
    return done


def main(argv=None):
    ap = argparse.ArgumentParser(description="Record the vault in a Filipino neural voice.")
    ap.add_argument("--vault", default=str(build_data.DEFAULT_VAULT))
    ap.add_argument("--voice", default="blessica", choices=sorted(VOICES))
    a = ap.parse_args(argv)
    try:
        import edge_tts  # noqa: F401
    except ImportError:
        sys.exit("Please install the voice package first:   py -m pip install -U edge-tts")
    vault = Path(a.vault).resolve()
    voice = VOICES[a.voice]
    data = build_data.build(vault)
    folder = vault / "_audio"
    folder.mkdir(exist_ok=True)
    idx_path = folder / "index.json"
    idx = json.loads(idx_path.read_text(encoding="utf-8")) if idx_path.exists() else {}
    index = idx.setdefault(voice, {})
    items = texts(data)
    print(f"Recording {len(items)} words, sentences and syllables with {voice} into {folder}")
    done = asyncio.run(record(items, folder, voice, index))
    idx["default"] = voice
    idx_path.write_text(json.dumps(idx, ensure_ascii=False, indent=0), encoding="utf-8")
    print(f"Done: {done['n']} ready" + (f", {done['fail']} failed (run again to retry)" if done["fail"] else "") + ".")
    print("Now rebuild (run_browser.bat does it) and the app speaks with this voice, even offline.")


if __name__ == "__main__":
    main()
