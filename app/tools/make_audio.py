"""Record the vault in a real Filipino voice, once, so the app can speak offline.

    py tools/make_audio.py                 (or double-click make_audio.bat)
    py tools/make_audio.py --voice angelo  (the male voice)
    py tools/make_audio.py --voice angelo --only balagtasan   (Angelo reads the debates: the second poet)
    py tools/make_audio.py --voice cousins   (Bisaya, Waray and Kapampangan words in their own MMS voices)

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

VOICES = {"blessica": "fil-PH-BlessicaNeural", "angelo": "fil-PH-AngeloNeural",
          "mms": "facebook/mms-tts-tgl",   # Meta's MMS Tagalog voice: runs on this computer, CC BY-NC 4.0
          # Cousin languages: Meta's MMS voices for Cebuano (Bisaya), Waray and Kapampangan (same
          # licence). They read only the words of their own Rehiyon wing and never become the default.
          "mms-ceb": "facebook/mms-tts-ceb", "mms-war": "facebook/mms-tts-war", "mms-pam": "facebook/mms-tts-pam"}
COUSINS = {"mms-ceb": "Bisaya", "mms-war": "Waray", "mms-pam": "Kapampangan"}   # voice -> Rehiyon lang
MMS_VOWELS = "aeiou"


def mms_text(text: str, vocab=None) -> str:
    """What the MMS voice is given. It knows only plain lower-case letters, ñ, - and '.
    Accents are dropped (á -> a), and a hyphen goes between two identical vowels
    (kapayapaan -> kapayapa-an, maaga -> ma-aga) so both syllables are said:
    without it MMS runs them together and "kapayapaan" loses a syllable."""
    import unicodedata
    t = unicodedata.normalize("NFC", str(text)).lower().replace("ñ", "\0")
    t = "".join(c for c in unicodedata.normalize("NFD", t) if unicodedata.category(c) != "Mn").replace("\0", "ñ")
    t = re.sub(r"([aeiou])(?=\1)", r"\1-", t)
    if vocab:
        t = "".join(c if c in vocab else " " for c in t)
    return " ".join(t.split())


def record_mms(items, folder: Path, voice: str, index: dict, limit: int = 0):
    """Same job as record(), with Meta's MMS Tagalog voice on this computer (no internet after
    the first download, about 2-3 s a clip on a laptop). A clip already made is kept."""
    import av
    import numpy as np
    import torch
    from transformers import AutoTokenizer, VitsModel
    tok = AutoTokenizer.from_pretrained(voice)
    model = VitsModel.from_pretrained(voice).eval()
    vocab, rate = set(tok.get_vocab()), model.config.sampling_rate
    done = {"n": 0, "fail": 0, "made": 0}
    for kind, text, key in items:
        name = codes.audio_file(voice + "|" + key)
        path = folder / name
        if not path.exists():
            if limit and done["made"] >= limit:
                continue   # this chunk is full; clips made before are still listed below
            say = mms_text(text, vocab)
            if not say:
                continue
            try:
                torch.manual_seed(0)   # same text, same clip
                with torch.no_grad():
                    wav = model(**tok(say, return_tensors="pt")).waveform[0].numpy()
                pcm = (np.clip(wav, -1, 1) * 32767).astype(np.int16)
                with av.open(str(path), "w", format="mp3") as c:
                    st = c.add_stream("mp3", rate=rate)
                    st.layout = "mono"
                    fr = av.AudioFrame.from_ndarray(pcm[None, :], format="s16", layout="mono")
                    fr.sample_rate = rate
                    for pk in st.encode(fr):
                        c.mux(pk)
                    for pk in st.encode(None):
                        c.mux(pk)
                done["made"] += 1
            except Exception as e:
                done["fail"] += 1
                print(f"  could not record {text!r}: {e.__class__.__name__}")
                path.unlink(missing_ok=True)
                continue
        index[key] = name
        done["n"] += 1
        if done["n"] % 100 == 0:
            print(f"  {done['n']} / {len(items)}")
    return done


SAY_KEYS = {"tl", "po", "nasa_tl", "rose_image"}      # every field the app puts behind a 🔈 button
SAY_LISTS = {"rose_line", "rose", "lines"}
# Verse in collection notes is written "- *Tagalog line* · English", one line per bullet
# (balagtasan, bugtong, sawikain, tula, pahayag...). The app reads these lines straight from the
# note's markdown, so they are not in any field the sweep sees: collect them here.
VERSE = re.compile(r"^\s*[-*]\s+\*(.+?)\*\s+·\s+\S")
NOT_TAGALOG = {"pinsan", "rehiyon"}   # cousin languages: a Tagalog voice would say them wrong


def verse(data, only=None):
    """Tagalog verse lines from collection notes, e.g. every line of every Balagtasan."""
    out = []
    for name, notes in (data.get("collections") or {}).items():
        if name in NOT_TAGALOG or (only and name not in only):
            continue
        for n in notes:
            for ln in (n.get("md") or "").split("\n"):
                m = VERSE.match(ln)
                if m:
                    t = m.group(1).replace("🌹", "").strip()
                    if any(ch.isalpha() for ch in t):
                        out.append(t)
    return out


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


def cousin_texts(data, lang=None):
    """(kind, text) for the regional words of one cousin language (all of them if lang is None):
    the word itself, which the Rehiyon room reads with that language's own voice."""
    out = [("word", r["word"]) for r in data.get("regional", [])
           if r.get("word") and (lang is None or r.get("lang") == lang)]
    return _uniq(out)


def texts(data, only=None):
    """(kind, text) for everything the app can say. only = a set of collection names
    (e.g. {"balagtasan"}): just the verse of those notes, no words or syllables."""
    if only:
        return _uniq([("sentence", t) for t in verse(data, only)])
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
    out += [("sentence", t) for t in verse(data)]
    sylls = set()
    given = {w["tl"].lower(): w["syllables"] for w in data["words"] if w.get("syllables")}
    for kind, t in list(out):
        for word in t.replace("—", " ").split():
            word = word.strip(".,!?;:\"“”()«»…")
            if word:
                sylls.update(s.lower() for s in (given.get(word.lower()) or codes.syllables(word)))
    out += [("syllable", s) for s in sorted(sylls) if any(ch in codes.VOWELS for ch in s)]
    return _uniq(out)


def _uniq(out):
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
    ap.add_argument("--voice", default="blessica", choices=sorted(VOICES) + ["cousins"],
                    help="cousins = the three cousin-language voices one after another")
    ap.add_argument("--limit", type=int, default=0, help="MMS only: make at most this many new clips (a chunk)")
    ap.add_argument("--default", action="store_true", help="make this voice the app's first voice")
    ap.add_argument("--only", default="", help="record only the verse of these collections, comma separated (e.g. balagtasan)")
    a = ap.parse_args(argv)
    if a.voice == "cousins":
        for v in COUSINS:
            main(["--vault", a.vault, "--voice", v] + (["--limit", str(a.limit)] if a.limit else []))
        return
    mms = a.voice.startswith("mms")
    try:
        if mms:
            import transformers, torch, av  # noqa: F401,E401
        else:
            import edge_tts  # noqa: F401
    except ImportError:
        sys.exit("Please install the voice package first:   py -m pip install -U "
                 + ("transformers torch av" if mms else "edge-tts"))
    vault = Path(a.vault).resolve()
    voice = VOICES[a.voice]
    data = build_data.build(vault)
    folder = vault / "_audio"
    folder.mkdir(exist_ok=True)
    idx_path = folder / "index.json"
    idx = json.loads(idx_path.read_text(encoding="utf-8")) if idx_path.exists() else {}
    index = idx.setdefault(voice, {})
    only = {x.strip() for x in a.only.split(",") if x.strip()} or None
    items = cousin_texts(data, COUSINS[a.voice]) if a.voice in COUSINS else texts(data, only)
    print(f"Recording {len(items)} words, sentences and syllables with {voice} into {folder}")
    if mms:
        done = record_mms(items, folder, voice, index, a.limit)
    else:
        done = asyncio.run(record(items, folder, voice, index))
    if a.voice not in COUSINS and (a.default or not idx.get("default")):
        idx["default"] = voice   # a second voice never replaces the first one unless asked
    idx_path.write_text(json.dumps(idx, ensure_ascii=False, indent=0), encoding="utf-8")
    print(f"Done: {done['n']} ready" + (f", {done['fail']} failed (run again to retry)" if done["fail"] else "") + ".")
    print("Now rebuild (run_browser.bat does it) and the app speaks with this voice, even offline.")


if __name__ == "__main__":
    main()
