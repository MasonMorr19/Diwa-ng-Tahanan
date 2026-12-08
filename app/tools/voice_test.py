"""Ear contest: which voice sounds most like real Tagalog?

    py tools/voice_test.py                (or double-click voice_test.bat)
    py tools/voice_test.py --whisper      (also let a speech recogniser listen back)
    py tools/voice_test.py --only edge,piper

Each engine reads the same 12 tricky lines (ala/aala, ng/nang, baka/baka, mga,
po/opo, a proverb, a dialogue...). Clips get random codes, so the page
app/voice_test/voices.html plays them as A, B, C... without names: you pick the
best one for each line, and only then does the page show which engine won.

Engines (each one is optional; one that fails to install is skipped and reported):
  edge-blessica, edge-angelo  Microsoft neural fil-PH voices (what make_audio.py uses today; needs internet)
  piper                       Piper tl_PH Filipino voice (IhorShevchuk/piper-voice-tl-filipino; offline, CPU)
  mms                         Meta MMS Tagalog VITS (facebook/mms-tts-tgl; offline after download, CPU, needs torch)

--whisper: faster-whisper ("small", language tl) transcribes every clip, and the
page shows how many words it got back: a robot check for clarity, not a judge of
naturalness. Your ear is the judge.

Licences: the Piper voice is CC BY-NC-SA 4.0 and MMS is CC-BY-NC 4.0. Fine for
personal study, not for selling. The clips stay on this computer (app/voice_test/
is not committed to git).
"""
from __future__ import annotations

import argparse
import asyncio
import json
import random
import re
import subprocess
import sys
import time
import wave
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent          # app/
OUT = HERE / "voice_test"
SEED = 1896                                             # fixed seed: same shuffle every run

# (Tagalog, English, what it tests)
LINES = [
    ("Ala-una na. Aalis na ako.", "It's one o'clock. I'm leaving now.", "ala vs aala: two a's must stay two beats"),
    ("Kumain ako ng mangga nang mabilis.", "I ate a mango quickly.", "ng (nang) and nang: both sound 'nang'"),
    ("Baka may baka sa daan.", "Maybe there's a cow on the road.", "baká (maybe) vs báka (cow): stress moves"),
    ("Nasaan ang mga bata?", "Where are the children?", "mga is said 'manga'; question rises"),
    ("Opo, kumain na po ako.", "Yes (polite), I have eaten.", "po and opo: soft and quick, not stressed"),
    ("Nagpapakapagod siya araw-araw.", "He (or she) wears himself out every day.", "long verb with repeated syllables"),
    ("Mag-review tayo mamaya, ha?", "Let's review later, okay?", "Taglish: English word inside Tagalog"),
    ("Saan ka pupunta?", "Where are you going?", "everyday question intonation"),
    ("Ang hindi lumingon sa pinanggalingan ay hindi makararating sa paroroonan.",
     "Whoever does not look back to where they came from will not reach where they are going.",
     "proverb rhythm: a long line with a pause in the middle"),
    ("Uuwi na tayo kay Rose sa Pasig.", "Now we will go home to Rose in Pasig.", "uuwi: three vowels, palace station 182"),
    ("Kumusta ka na? Mabuti naman, salamat!", "How are you? I'm fine, thanks!", "back-and-forth: two voices in one line"),
    ("Mahal kita.", "I love you.", "short and warm: kitá is stressed on its last syllable"),
]

ENGINES = ["edge-blessica", "edge-angelo", "piper", "mms"]


def pip(*pkgs):
    subprocess.run([sys.executable, "-m", "pip", "install", "--quiet", *pkgs], check=True)


def write_wav(path: Path, samples, rate: int):
    import numpy as np
    a = np.clip(np.asarray(samples, dtype="float32").reshape(-1), -1, 1)
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(1); wf.setsampwidth(2); wf.setframerate(rate)
        wf.writeframes((a * 32767).astype("int16").tobytes())


# ---------- engines: each returns a function text, path_stem -> file path ----------
def eng_edge(voice):
    pip("edge-tts>=7.4.2")   # older edge-tts gets "403 Invalid response status" from Microsoft
    import edge_tts

    def say(text, stem):
        p = stem.with_suffix(".mp3")
        asyncio.run(edge_tts.Communicate(text, voice).save(str(p)))
        return p
    return say


def eng_piper():
    pip("piper-tts", "huggingface_hub", "numpy")
    from huggingface_hub import hf_hub_download, list_repo_files
    repo = "IhorShevchuk/piper-voice-tl-filipino"
    onnx = [f for f in list_repo_files(repo) if f.endswith(".onnx")]
    assert onnx, "no .onnx file in " + repo
    model = hf_hub_download(repo, onnx[0]); hf_hub_download(repo, onnx[0] + ".json")
    from piper import PiperVoice
    v = PiperVoice.load(model)

    def say(text, stem):
        p = stem.with_suffix(".wav")
        with wave.open(str(p), "wb") as wf:
            if hasattr(v, "synthesize_wav"):
                v.synthesize_wav(text, wf)          # piper-tts 1.3+
            else:
                v.synthesize(text, wf)              # piper-tts 1.2
        return p
    return say


def eng_mms():
    pip("transformers", "torch", "numpy")
    import torch
    from transformers import AutoTokenizer, VitsModel
    tok = AutoTokenizer.from_pretrained("facebook/mms-tts-tgl")
    model = VitsModel.from_pretrained("facebook/mms-tts-tgl")

    def say(text, stem):
        torch.manual_seed(SEED)                     # MMS is random each run; fix it
        with torch.no_grad():
            wav = model(**tok(text, return_tensors="pt")).waveform[0].numpy()
        p = stem.with_suffix(".wav")
        write_wav(p, wav, model.config.sampling_rate)
        return p
    return say


def make_engine(name):
    if name == "edge-blessica":
        return eng_edge("fil-PH-BlessicaNeural")
    if name == "edge-angelo":
        return eng_edge("fil-PH-AngeloNeural")
    if name == "piper":
        return eng_piper()
    if name == "mms":
        return eng_mms()
    raise ValueError(name)


# ---------- whisper round trip ----------
def norm(s):
    return re.sub(r"[^a-zñ' -]", " ", s.lower().replace("-", " ")).split()


def word_score(said, heard):
    a, b = norm(said), norm(heard)
    left = list(b); hit = 0
    for w in a:
        if w in left:
            hit += 1; left.remove(w)
    return hit, len(a)


def av_compat():
    """faster-whisper 1.2 passes metadata_errors= to av.open, which newer PyAV (the only kind
    with wheels for Python 3.13) no longer accepts. Drop that one argument."""
    import av
    if getattr(av.open, "_diwa", False):
        return
    real = av.open

    def open_(*a, **kw):
        try:
            return real(*a, **kw)
        except TypeError as e:
            if "metadata_errors" not in str(e):
                raise
            kw.pop("metadata_errors", None)
            return real(*a, **kw)
    open_._diwa = True
    av.open = open_


def whisper_all(clips):
    pip("faster-whisper")
    av_compat()
    from faster_whisper import WhisperModel
    m = WhisperModel("small", device="cpu", compute_type="int8")
    for c in clips:
        segs, _ = m.transcribe(str(OUT / c["file"]), language="tl", beam_size=5)
        heard = " ".join(s.text.strip() for s in segs)
        hit, total = word_score(LINES[c["line"]][0], heard)
        c["heard"], c["hit"], c["total"] = heard, hit, total


# ---------- the page ----------
PAGE = """<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>Ear contest · Tagalog voices</title>
<style>
:root{--fz:1.15}body{font:calc(16px*var(--fz)) system-ui,sans-serif;background:#0d1424;color:#e8e4da;margin:0;padding:24px;max-width:900px;margin:auto}
h1{font:italic 2em Georgia,serif;margin:.2em 0}.sub{color:#b9b3a6}.line{background:#16203a;border:1px solid #2b3a5c;border-radius:12px;padding:14px 16px;margin:14px 0}
.tl{font-size:1.35em;font-weight:600}.en{color:#b9b3a6}.why{color:#d9b46a;font-size:.9em}.row{display:flex;flex-wrap:wrap;gap:8px;margin-top:10px}
button{font:inherit;background:#22304f;color:#e8e4da;border:1px solid #3a4c74;border-radius:8px;padding:8px 14px;cursor:pointer}
button.pick{background:#3b2f14;border-color:#d9b46a}button.chosen{background:#d9b46a;color:#0d1424}.tag{font-size:.85em;color:#9fd3c7}
#result{background:#1d2a1f;border:1px solid #4f7a55;border-radius:12px;padding:14px;margin-top:20px}table{border-collapse:collapse;width:100%}td,th{padding:6px;border-bottom:1px solid #2b3a5c;text-align:left}
</style></head><body>
<h1>Ear contest</h1><p class="sub">Every line is read by each voice, in a shuffled order with no names. Play them, then press <b>★ best</b> under the one that sounds most like a real Tagalog speaker. Trust your ear (and Rose's, if she will listen with you). When every line has a pick, press <b>Show the winner</b>.</p>
<div id="lines"></div><p><button id="reveal">Show the winner</button> <button id="reset">Start again</button></p><div id="result" hidden></div>
<script>
const DATA = __DATA__;
const KEY = 'diwa-voice-test-v1', picks = JSON.parse(localStorage.getItem(KEY) || '{}');
const L = document.getElementById('lines'); let audio = null;
function play(f){ if(audio) audio.pause(); audio = new Audio(f); audio.play(); }
DATA.lines.forEach((ln, i) => {
  const clips = DATA.clips.filter(c => c.line === i).sort((a, b) => a.order - b.order);
  const d = document.createElement('div'); d.className = 'line';
  d.innerHTML = `<div class="tl">${i + 1}. ${ln.tl}</div><div class="en">${ln.en}</div><div class="why">Listen for: ${ln.why}</div>` +
    clips.map((c, k) => `<div class="row"><button data-play="${c.file}">▶ ${String.fromCharCode(65 + k)}</button><button class="pick${picks[i] === c.code ? ' chosen' : ''}" data-line="${i}" data-code="${c.code}">★ best</button><span class="tag" data-heard="${c.code}" hidden></span></div>`).join('');
  L.appendChild(d);
});
L.addEventListener('click', e => {
  const b = e.target.closest('button'); if (!b) return;
  if (b.dataset.play) return play(b.dataset.play);
  picks[b.dataset.line] = b.dataset.code; localStorage.setItem(KEY, JSON.stringify(picks));
  b.closest('.line').querySelectorAll('.pick').forEach(x => x.classList.toggle('chosen', x === b));
});
document.getElementById('reset').onclick = () => { localStorage.removeItem(KEY); location.reload(); };
document.getElementById('reveal').onclick = () => {
  const n = Object.keys(picks).length;
  if (n < DATA.lines.length && !confirm(`Only ${n} of ${DATA.lines.length} lines have a pick. Show the result anyway?`)) return;
  const tally = {}, robot = {};
  DATA.engines.forEach(e => { tally[e] = 0; robot[e] = [0, 0]; });
  DATA.clips.forEach(c => { if (picks[c.line] === c.code) tally[c.engine]++; if (c.total) { robot[c.engine][0] += c.hit; robot[c.engine][1] += c.total; } });
  document.querySelectorAll('[data-heard]').forEach(s => { const c = DATA.clips.find(x => x.code === s.dataset.heard); s.hidden = false; s.textContent = c.engine + (c.heard != null ? ` · the robot heard: “${c.heard}” (${c.hit}/${c.total})` : ''); });
  const rows = DATA.engines.slice().sort((a, b) => tally[b] - tally[a]).map(e => `<tr><td>${e}</td><td>${tally[e]}</td><td>${robot[e][1] ? Math.round(100 * robot[e][0] / robot[e][1]) + '%' : '—'}</td></tr>`).join('');
  const R = document.getElementById('result'); R.hidden = false;
  R.innerHTML = `<b>Your ear's winner: ${DATA.engines.slice().sort((a, b) => tally[b] - tally[a])[0]}</b><table><tr><th>Voice</th><th>Your ★ picks</th><th>Words the robot heard back</th></tr>${rows}</table><p class="sub">Tell Claude the winner, and it can become the voice that make_audio uses. Skipped: ${DATA.skipped.map(s => s.engine + ' (' + s.why + ')').join(', ') || 'none'}.</p>`;
};
</script></body></html>"""


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--only", help="comma list of engines: " + ",".join(ENGINES))
    ap.add_argument("--whisper", action="store_true", help="let faster-whisper listen back to every clip")
    ap.add_argument("--page-only", action="store_true", help="rebuild voices.html from clips.json")
    a = ap.parse_args(argv)
    OUT.mkdir(exist_ok=True)
    data_path = OUT / "clips.json"
    if a.page_only:
        data = json.loads(data_path.read_text(encoding="utf-8"))
    else:
        engines = a.only.split(",") if a.only else ENGINES
        rng = random.Random(SEED)
        clips, skipped, done = [], [], []
        for name in engines:
            t0 = time.time()
            try:
                say = make_engine(name)
                for i, (tl, en, why) in enumerate(LINES):
                    code = "%06x" % rng.getrandbits(24)
                    f = say(tl, OUT / code)
                    clips.append({"line": i, "engine": name, "code": code, "file": f.name})
                done.append(name)
                print(f"  {name}: {len(LINES)} clips in {time.time() - t0:.0f}s")
            except Exception as e:  # one engine failing must not stop the contest, but say so loudly
                why = f"{type(e).__name__}: {e}"[:160]
                skipped.append({"engine": name, "why": why})
                print(f"  SKIPPED {name}: {why}")
        if not done:
            sys.exit("No engine worked, so there is nothing to compare. See the SKIPPED lines above.")
        for i in range(len(LINES)):                   # shuffle the order within each line
            group = [c for c in clips if c["line"] == i]
            order = list(range(len(group))); rng.shuffle(order)
            for c, o in zip(group, order):
                c["order"] = o
        if a.whisper:
            try:
                whisper_all(clips)
            except Exception as e:
                print(f"  Whisper check skipped: {type(e).__name__}: {e}"[:200])
        data = {"lines": [{"tl": t, "en": e, "why": w} for t, e, w in LINES], "engines": done, "clips": clips, "skipped": skipped}
        data_path.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
    page = OUT / "voices.html"
    page.write_text(PAGE.replace("__DATA__", json.dumps(data, ensure_ascii=False)), encoding="utf-8")
    print(f"\nOpen {page} in your browser and listen.")


if __name__ == "__main__":
    main()
