"""Compare cousin-language voices by ear, offline.

    py app/tools/voice_compare.py                 (20 words per language, every voice that loads)
    py app/tools/voice_compare.py --n 10 --qnvoice C:\\path\\to\\qnvoice-cebuano-voxcpm2

Writes TAHANAN Vault/_audio/compare/ : one mp3 per word and voice, and compare.html, a table with a
row per word and a 🔈 per voice. Nothing in the app changes: this page is only for choosing.

Voices tried (each is skipped, with a note on the page, if it cannot be loaded):
  - mms        facebook/mms-tts-ceb | -war | -pam, as the app uses them (beats from say_as.tsv,
               the same pauses), CC BY-NC 4.0
  - coco18     Coco-18/kapampangan-tts-model (Kapampangan only; VITS, no model card or licence:
               for listening only, not for the app until its licence is known)
  - qnvoice    CholoAsis/qnvoice-cebuano-voxcpm2 (Bisaya only; VoxCPM2 GGUF, Apache 2.0 weights,
               citation asked). Needs its own speak.py and a built voxcpm2-cli: pass the folder
               holding speak.py with --qnvoice. Given the plain word, not the beats (it reads
               normal Cebuano spelling).
"""
from __future__ import annotations

import argparse
import html
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tools"))
import build_data  # noqa: E402
import make_audio as ma  # noqa: E402

LANG_VOICE = {"Bisaya": "facebook/mms-tts-ceb", "Waray": "facebook/mms-tts-war", "Kapampangan": "facebook/mms-tts-pam"}


def pick_words(data, n: int) -> dict:
    """The first n words of each language in alphabetical order, so a second run compares the same words."""
    out = {}
    for lang in LANG_VOICE:
        words = sorted({r["word"] for r in data.get("regional", []) if r.get("lang") == lang}, key=str.lower)
        out[lang] = words[:n]
    return out


def save_mp3(path: Path, wav, rate: int):
    import av
    import numpy as np
    wav = np.concatenate([np.zeros(int(ma.COUSIN_LEAD * rate)), wav, np.zeros(int(ma.COUSIN_TAIL * rate))])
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


def vits_voice(repo: str, beats: bool):
    """A function (lang, word, say_as) -> (wav, rate) for a transformers VITS voice, or a note why not."""
    try:
        import torch
        from transformers import AutoTokenizer, VitsModel
        tok = AutoTokenizer.from_pretrained(repo)
        model = VitsModel.from_pretrained(repo).eval()
    except Exception as e:
        return None, f"{repo} did not load: {e.__class__.__name__}: {e}"
    vocab, rate = set(tok.get_vocab()), model.config.sampling_rate

    def say(lang, word, say_as):
        text = ma.mms_text(say_as.get((lang, ma.codes.audio_key(word)), word) if beats else word, vocab)
        torch.manual_seed(0)
        model.speaking_rate = ma.COUSIN_WORD_RATE
        with torch.no_grad():
            return model(**tok(text, return_tensors="pt")).waveform[0].numpy(), rate
    return say, ""


def qnvoice_voice(folder: str):
    """QnVoice runs as its own program: speak.py --text ... --output x.wav (see its model card)."""
    speak = Path(folder) / "speak.py" if folder else None
    if not speak or not speak.is_file():
        return None, "QnVoice Cebuano not set up (pass --qnvoice with the folder that holds its speak.py)"

    def say(lang, word, say_as, out: Path):
        wav = out.with_suffix(".wav")
        subprocess.run([sys.executable, str(speak), "--text", word, "--output", str(wav)], cwd=speak.parent,
                       check=True, capture_output=True, timeout=300)
        import av
        import numpy as np
        with av.open(str(wav)) as c:
            frames = [f.to_ndarray().astype(np.float32).mean(axis=0) for f in c.decode(audio=0)]
            rate = c.streams.audio[0].rate
        x = np.concatenate(frames)
        if np.abs(x).max() > 1.5:   # integer samples
            x = x / 32768.0
        wav.unlink(missing_ok=True)
        return x, rate
    return say, ""


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--vault", default=str(ROOT.parent / "TAHANAN Vault"))
    ap.add_argument("--n", type=int, default=20, help="words per language")
    ap.add_argument("--qnvoice", default="", help="folder with QnVoice Cebuano's speak.py (optional)")
    a = ap.parse_args()
    vault = Path(a.vault)
    data = build_data.build(vault)
    say_as = ma.read_say_as(vault / "_audio")
    out = vault / "_audio" / "compare"
    out.mkdir(parents=True, exist_ok=True)
    words = pick_words(data, a.n)
    voices = []   # (name, label, languages, function or None, note)
    for lang, repo in LANG_VOICE.items():
        f, note = vits_voice(repo, beats=True)
        voices.append(("mms", f"Meta MMS ({lang}, beats)", {lang}, f, note))
    f, note = vits_voice("Coco-18/kapampangan-tts-model", beats=False)
    voices.append(("coco18", "Coco-18 Kapampangan", {"Kapampangan"}, f, note))
    f, note = qnvoice_voice(a.qnvoice)
    voices.append(("qnvoice", "QnVoice Cebuano", {"Bisaya"}, f, note))
    total = sum(len(words[L]) for _, _, langs, f, _ in voices if f for L in langs)
    bar = ma.Progress(total, "compare")
    clips = {}   # (lang, word) -> [(label, file)]
    done = {"fail": 0}
    for name, label, langs, f, note in voices:
        if not f:
            print(f"  skipped: {note}", flush=True)
            continue
        for lang in langs:
            for w in words[lang]:
                bar.step(done, before=True)
                p = out / f"{name}-{ma.codes.audio_file(lang + '|' + w)}"
                try:
                    wav, rate = f(lang, w, say_as, p) if name == "qnvoice" else f(lang, w, say_as)
                    save_mp3(p, wav, rate)
                    clips.setdefault((lang, w), []).append((label, p.name))
                except Exception as e:
                    done["fail"] += 1
                    print(f"  {label} could not say {w!r}: {e.__class__.__name__}", flush=True)
    e = html.escape
    notes = "".join(f"<li>{e(label)}: {e(note)}</li>" for _, label, _, f, note in voices if not f)
    rows = "".join(
        f"<tr><td>{e(L)}</td><td class=w>{e(w)}</td><td>{e(say_as.get((L, ma.codes.audio_key(w)), ''))}</td><td>"
        + " ".join(f'<button onclick="new Audio(\'{e(fn)}\').play()">🔈 {e(lab)}</button>' for lab, fn in clips.get((L, w), []))
        + "</td></tr>" for L in LANG_VOICE for w in words[L])
    page = f"""<!DOCTYPE html><html><head><meta charset="utf-8"><title>Cousin voices compared</title>
<style>body{{font:18px system-ui;background:#0d1320;color:#eee;margin:24px}}table{{border-collapse:collapse;width:100%}}
td{{padding:6px 10px;border-bottom:1px solid #334}}.w{{font-size:24px;font-weight:600}}button{{font-size:17px;margin:2px}}</style></head><body>
<h1>Cousin voices compared</h1><p>The same words in each voice that could run on this computer, with the same pauses.
Listen, then say which voice should read each language. Nothing in the app changes until you choose.</p>
{f'<p>Not compared:</p><ul>{notes}</ul>' if notes else ''}
<table><tr><th>Language</th><th>Word</th><th>Beats</th><th>Voices</th></tr>{rows}</table></body></html>"""
    (out / "compare.html").write_text(page, encoding="utf-8")
    print(f"Done: {sum(len(v) for v in clips.values())} clips, {done['fail']} failed. Open {out / 'compare.html'}", flush=True)


if __name__ == "__main__":
    main()
