"""Record the vault in a real Filipino voice, once, so the app can speak offline.

    py tools/make_audio.py                 (or double-click make_audio.bat)
    py tools/make_audio.py --voice angelo  (the male voice)
    py tools/make_audio.py --voice angelo --only balagtasan   (Angelo reads the debates: the second poet)
    py tools/make_audio.py --voice cousins   (Bisaya, Waray and Kapampangan words in their own MMS voices)
    py tools/make_audio.py --voice cousins --again   (record every cousin word again, e.g. after a change of pace)
    py tools/make_audio.py --voice cousins --red     (only the words still red on the review page, 24 takes each)
    py tools/make_audio.py --voice cousins --redo "TAHANAN Vault/_audio/redo.txt"   (only the words you marked)

Cousin words get a short silence before and after (so a short word is not swallowed and the
next one does not run into it) and a slower pace. After recording, open
TAHANAN Vault/_audio/review_cousins.html (offline) to listen to each clip, mark the bad ones and
type how a word should be said; it saves redo.txt, and say_as.tsv keeps your spellings for every
later recording.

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
import time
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


# Cousin voices: silence around each clip and a slower pace for single words (seconds, MMS speaking_rate)
COUSIN_LEAD, COUSIN_TAIL, COUSIN_WORD_RATE, COUSIN_LINE_RATE = 0.25, 0.6, 0.75, 0.9
# The MMS voice sometimes swallows a word's last sound. Each cousin word is recorded in up to four
# takes (seed, ending); Meta's MMS speech recogniser listens to each and the take it hears best is kept.
COUSIN_TAKES = [(0, ""), (0, "-"), (1, ""), (2, "-")]
# --red (words still unclear): a wider search, 24 takes = 6 seeds x 2 endings x 2 paces, the first
# four being the takes above, so the kept clip can only get better. Stops early at GOOD_ENOUGH.
RED_TAKES = [(sd, end, rt) for rt in (COUSIN_WORD_RATE, 0.65) for sd in range(6) for end in ("", "-")]
ASR_MODEL = "facebook/mms-1b-all"   # speech to text for 1,100+ languages (CC BY-NC 4.0), ~4 GB once
ASR_LANG = {"Bisaya": "ceb", "Waray": "war", "Kapampangan": "pam"}
GOOD_ENOUGH = 0.95   # stop trying takes once one is heard this well
UNCLEAR = 0.85       # below this a clip gets ⚠ on the review page (a lost last sound scores ~0.77)

# --ways: a word marked again although its spelling did not change gets other spellings and new seeds
WAYS_TAKES = [(6, ""), (7, "-"), (8, ""), (9, "-")]


def read_ways(path: Path, lang: str) -> dict:
    """ways.tsv: lang<TAB>word<TAB>spelling|spelling. Word key -> the spellings to try."""
    out = {}
    for ln in path.read_text(encoding="utf-8").splitlines():
        q = ln.split("\t")
        if len(q) >= 3 and q[0] == lang:
            out[codes.audio_key(q[1])] = [x for x in q[2].split("|") if x]
    return out


def save_ways(folder: Path, lang: str, won: dict):
    """Write the spelling that was heard best back to say_as.tsv, so a later run repeats it."""
    p, seen = folder / "say_as.tsv", set()
    lines = p.read_text(encoding="utf-8").splitlines() if p.is_file() else []
    for i, ln in enumerate(lines):
        q = ln.split("\t")
        if len(q) >= 3 and q[0] == lang and codes.audio_key(q[1]) in won:
            key = codes.audio_key(q[1])
            lines[i] = f"{lang}\t{q[1]}\t{won[key][1]}"
            seen.add(key)
    lines += [f"{lang}\t{w}\t{sp}" for k, (w, sp) in won.items() if k not in seen]
    p.write_text("\n".join(lines) + "\n", encoding="utf-8")


def plain_letters(text: str) -> str:
    """Only the letters of a word, lower case, no accents: what a listener should hear."""
    import unicodedata
    t = unicodedata.normalize("NFD", str(text).split(" (")[0].split("/")[0].lower())
    return "".join(c for c in t if c.isalpha() and unicodedata.category(c) != "Mn")


def heard_score(word: str, heard: str) -> float:
    """0..1: how close what the recogniser heard is to the word, with extra weight on the ending,
    because a cut-off clip loses its last sound. 'dahon' heard as 'dahon' = 1.0, as 'daho' < UNCLEAR."""
    from difflib import SequenceMatcher
    w, h = plain_letters(word), plain_letters(heard)
    if not w or not h:
        return 0.0
    whole = SequenceMatcher(None, w, h).ratio()
    end = SequenceMatcher(None, w[-2:], h[-2:]).ratio()
    return round(0.7 * whole + 0.3 * end, 3)


def fit_score(target_nll: float, heard_nll: float, letters: int) -> float:
    """0..1: how believable the intended word is to the recogniser, next to its own best guess.
    Both are CTC losses (minus log probability) of the same clip; 1.0 = the word is as likely as the
    best guess. Unlike comparing letters, this is not fooled when the recogniser invents an
    extra sound in front of a short word ('bato' heard as 'langto')."""
    import math
    gap = max(0.0, target_nll - heard_nll) / max(1, letters)
    return round(min(1.0, math.exp(-gap)), 3)


def asr_judge(lang: str):
    """A function (wav as np.float32 at `rate`, rate, word) -> (text heard, score 0..1), from MMS speech
    recognition in this language, or None when it cannot be loaded (no internet the first time,
    or too little memory). The score is the better of the letter match and the CTC fit."""
    code = ASR_LANG.get(lang)
    if not code:
        return None
    try:
        import numpy as np
        import torch
        from transformers import AutoProcessor, Wav2Vec2ForCTC
        proc = AutoProcessor.from_pretrained(ASR_MODEL, target_lang=code)
        model = Wav2Vec2ForCTC.from_pretrained(ASR_MODEL, target_lang=code, ignore_mismatched_sizes=True).eval()
    except Exception as e:   # the clips are still recorded, only without the listening check
        print(f"  (listening check off for {lang}: {e.__class__.__name__}: {e})", flush=True)
        return None

    blank = proc.tokenizer.pad_token_id
    known = set(proc.tokenizer.get_vocab())

    def nll(logp, text: str) -> float:
        ids = [proc.tokenizer.convert_tokens_to_ids(c) for c in text if c in known]
        if not ids:
            return float("inf")
        return float(torch.nn.functional.ctc_loss(
            logp, torch.tensor([ids]), torch.tensor([logp.shape[0]]), torch.tensor([len(ids)]),
            blank=blank, reduction="sum", zero_infinity=True))

    def hear(wav, rate: int, word: str):
        if rate != 16000:
            n = int(len(wav) * 16000 / rate)
            wav = np.interp(np.linspace(0, len(wav) - 1, n), np.arange(len(wav)), wav)
        inp = proc(np.asarray(wav, dtype=np.float32), sampling_rate=16000, return_tensors="pt")
        with torch.no_grad():
            logits = model(**inp).logits
        heard = proc.decode(torch.argmax(logits, dim=-1)[0])
        logp = torch.log_softmax(logits[0].float(), dim=-1)[:, None, :]   # (time, batch 1, letters)
        target, guess = plain_letters(word), plain_letters(heard)
        fit = fit_score(nll(logp, target), nll(logp, guess), len(target)) if guess else 0.0
        return heard, max(heard_score(word, heard), fit)
    return hear


def write_checks(folder: Path, lang: str, checks: dict):
    """_audio/cousin_check.tsv: lang, word key, what the recogniser heard, score, take. Rows of
    other languages are kept, so the review page can show every language."""
    p = folder / "cousin_check.tsv"
    rows = {}
    if p.is_file():
        for ln in p.read_text(encoding="utf-8").splitlines()[1:]:
            parts = ln.split("\t")
            if len(parts) >= 4:
                rows[(parts[0], parts[1])] = parts
    for key, (heard, score, take) in checks.items():
        rows[(lang, key)] = [lang, key, heard, f"{score:.3f}", take]
    p.write_text("lang\tword\theard\tscore\ttake\n" + "".join("\t".join(r) + "\n" for _, r in sorted(rows.items())),
                 encoding="utf-8")


def read_checks(folder: Path) -> dict:
    p, out = folder / "cousin_check.tsv", {}
    if p.is_file():
        for ln in p.read_text(encoding="utf-8").splitlines()[1:]:
            parts = ln.split("\t")
            if len(parts) >= 4:
                out[(parts[0], parts[1])] = (parts[2], float(parts[3]))
    return out



class Progress:
    """One live line per step: '  Waray 37 / 109 · 1 failed · about 2 min left'. Printed with
    flush, so a visible window (or a log file) shows it as it happens."""
    def __init__(self, total: int, label: str = "", every: int = 1):
        self.total, self.label, self.every, self.t0, self.k = total, label, every, time.time(), 0

    def step(self, done: dict, before: bool = False):
        """before=True: called as item k starts, so k-1 are finished."""
        self.k += 1
        if self.k % self.every and self.k != self.total:
            return
        fin = self.k - 1 if before else self.k
        left = ""
        if fin:
            secs = (time.time() - self.t0) / fin * (self.total - fin)
            left = f" · about {int(secs // 60)} min {int(secs % 60)} s left" if fin < self.total else " · finished"
        fail = f" · {done['fail']} failed" if done.get("fail") else ""
        print(f"  {self.label + ' ' if self.label else ''}{self.k} / {self.total}{fail}{left}", flush=True)


def read_say_as(folder: Path) -> dict:
    """say_as.tsv: lines 'lang<TAB>word<TAB>how to say it' (e.g. Waray  tiil  ti-il). The voice is
    given the spelling on the right; the clip is still filed under the word, so the app finds it."""
    out, p = {}, folder / "say_as.tsv"
    if p.is_file():
        for line in p.read_text(encoding="utf-8").splitlines():
            parts = [x.strip() for x in line.split("\t")]
            if len(parts) >= 3 and parts[1] and parts[2] and not line.startswith("#"):
                out[(parts[0], codes.audio_key(parts[1]))] = parts[2]
    return out


def record_mms(items, folder: Path, voice: str, index: dict, limit: int = 0, cousin: str = "", takes=None,
               again=frozenset(), say_as=None, check: bool = True, ways=None):
    """Same job as record(), with Meta's MMS voices on this computer (no internet after
    the first download, about 2-3 s a clip on a laptop). A clip already made is kept, unless its
    key is in `again` (or again is True: every clip). cousin = the Rehiyon language for a cousin
    voice: those clips get silence around them and a slower pace, and say_as spellings."""
    import av
    import numpy as np
    import torch
    from transformers import AutoTokenizer, VitsModel
    tok = AutoTokenizer.from_pretrained(voice)
    model = VitsModel.from_pretrained(voice).eval()
    vocab, rate = set(tok.get_vocab()), model.config.sampling_rate
    say_as = say_as or {}
    judge = asr_judge(cousin) if cousin and check else None
    checks, won = {}, {}
    done = {"n": 0, "fail": 0, "made": 0}
    bar = Progress(len(items), cousin or voice, every=1 if cousin else 10)
    for kind, text, key in items:
        bar.step(done, before=True)
        name = codes.audio_file(voice + "|" + key)
        path = folder / name
        redo = again is True or key in again
        if redo or not path.exists():
            if limit and done["made"] >= limit:
                continue   # this chunk is full; clips made before are still listed below
            say = mms_text(say_as.get((cousin, key), text), vocab)
            if not say:
                continue
            try:
                if cousin:
                    model.speaking_rate = COUSIN_WORD_RATE if len(say.split()) <= 2 else COUSIN_LINE_RATE
                best = None
                base = model.speaking_rate
                tries = [(say, "", t) for t in ((takes or COUSIN_TAKES) if judge else [(0, "")])]
                if judge and ways and key in ways:
                    tries = [(mms_text(sp, vocab), sp, t) for t in WAYS_TAKES for sp in ways[key]]
                for say, spelling, (seed, ending, *pace) in tries:
                    if cousin:
                        model.speaking_rate = pace[0] if pace and len(say.split()) <= 2 else base
                    torch.manual_seed(seed)   # same text and seed, same clip
                    with torch.no_grad():
                        w = model(**tok(say + ending, return_tensors="pt")).waveform[0].numpy()
                    if not judge:
                        best = (w, "", 0.0, "")
                        break
                    heard, score = judge(np.concatenate([np.zeros(int(0.1 * rate)), w, np.zeros(int(0.3 * rate))]), rate, text)
                    if best is None or score > best[2]:
                        best = (w, heard, score, f"{seed}{ending}" + (f"@{pace[0]}" if pace else ""))
                        if spelling:
                            won[key] = (text, spelling)
                    if score >= GOOD_ENOUGH:
                        break
                wav = best[0]
                if judge:
                    checks[key] = best[1:]
                if cousin:
                    fade = min(len(wav), int(0.01 * rate))   # a 10 ms soft end against a click, not a cut
                    if fade:
                        wav[-fade:] *= np.linspace(1, 0, fade)
                    wav = np.concatenate([np.zeros(int(COUSIN_LEAD * rate)), wav, np.zeros(int(COUSIN_TAIL * rate))])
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
    if checks:
        write_checks(folder, cousin, checks)
        if won:
            save_ways(folder, cousin, won)
        low = sum(1 for _, s, _ in checks.values() if s < UNCLEAR)
        print(f"  listening check: {len(checks)} heard, {low} still unclear (marked ⚠ on the review page)", flush=True)
    return done


def review_page(data, folder: Path, idx: dict):
    """review_cousins.html: every cousin clip with its word, meaning, Tagalog bridge and beats.
    Tick the bad ones, type how a word should be said, and save redo.txt + say_as.tsv (offline)."""
    import html
    checks = read_checks(folder)
    rows = []
    for v, lang in COUSINS.items():
        files = idx.get(VOICES[v], {})
        for r in sorted((r for r in data.get("regional", []) if r.get("lang") == lang), key=lambda r: r["word"].lower()):
            f = files.get(codes.audio_key(r["word"]))
            if f:
                heard, score = checks.get((lang, codes.audio_key(r["word"])), ("", None))
                rows.append((lang, r["word"], r.get("en", ""), r.get("tl", ""), r.get("sounds", ""), f, heard, score))
    e = html.escape

    def heard_cell(h, s):
        if s is None:
            return "<td></td>"
        return f'<td class="{"low" if s < UNCLEAR else "ok"}">{"⚠ " if s < UNCLEAR else ""}{e(h)} <small>{s:.2f}</small></td>'
    body = "".join(
        f'<tr data-lang="{e(L)}" data-word="{e(w)}" data-low="{1 if s is not None and s < UNCLEAR else 0}"><td>{e(L)}</td><td><button onclick="play(this)" data-f="{e(f)}">🔈</button></td>'
        f'<td class="w">{e(w)}</td><td>{e(en)}</td><td>{e(tl)}</td><td>{e(so)}</td>{heard_cell(h, s)}'
        f'<td><input type="checkbox" class="bad"></td><td><input class="as" placeholder="e.g. ti-il"></td></tr>' for L, w, en, tl, so, f, h, s in rows)
    page = f"""<!DOCTYPE html><html><head><meta charset="utf-8"><title>Cousin voices: listen and mark</title>
<style>body{{font:18px system-ui;background:#0d1320;color:#eee;margin:24px}}table{{border-collapse:collapse;width:100%}}
td,th{{padding:6px 10px;border-bottom:1px solid #334}}.w{{font-size:24px;font-weight:600}}button{{font-size:20px}}
input.as{{font-size:18px;width:9em}}td.low{{color:#ffb4a8}}td.ok{{color:#9fd8a8}}tr.marked{{background:#4a2330}}.bar{{position:sticky;top:0;background:#0d1320;padding:10px 0}}</style></head><body>
<h1>Cousin voices: listen and mark</h1>
<p><b>Heard as</b> is what Meta's MMS speech recogniser heard in the clip (1.00 = the whole word, ending included); ⚠ means it is still unclear, so start with those. Press 🔈 (or Space for the next one). Tick the clips that sound wrong. If you know how the word should be said, type it in beats (a hyphen is a short break, e.g. <b>ti-il</b>). Then press <b>Save</b>: put <code>redo.txt</code> and <code>say_as.tsv</code> in <code>TAHANAN Vault\\_audio</code> and run <code>make_audio.bat --voice cousins --redo "..\\TAHANAN Vault\\_audio\\redo.txt"</code>.</p>
<div class="bar"><select id="lang" onchange="filt()"><option value="">All languages</option><option>Bisaya</option><option>Waray</option><option>Kapampangan</option></select> <label><input type="checkbox" id="lowOnly" onchange="filt()"> only ⚠ unclear</label>
<button onclick="next()">▶ Next</button> <button onclick="save()">💾 Save</button> <span id="n"></span></div>
<table><thead><tr><th>Language</th><th></th><th>Word</th><th>English</th><th>Tagalog</th><th>Beats</th><th>Heard as</th><th>Redo</th><th>Say it as</th></tr></thead><tbody>{body}</tbody></table>
<script>
const a=new Audio();let cur=-1;const rows=()=>[...document.querySelectorAll('tbody tr')].filter(r=>r.style.display!=='none');
function play(b){{a.src=b.dataset.f;a.play();cur=rows().indexOf(b.closest('tr'));}}
function next(){{const R=rows();cur=(cur+1)%R.length;R[cur].scrollIntoView({{block:'center'}});play(R[cur].querySelector('button'));}}
function filt(){{const L=document.getElementById('lang').value,lo=document.getElementById('lowOnly').checked;document.querySelectorAll('tbody tr').forEach(r=>r.style.display=(!L||r.dataset.lang===L)&&(!lo||r.dataset.low==='1')?'':'none');cur=-1;}}
document.addEventListener('change',e=>{{if(e.target.classList.contains('bad'))e.target.closest('tr').classList.toggle('marked',e.target.checked);count();}});
document.addEventListener('keydown',e=>{{if(e.code==='Space'&&e.target.tagName!=='INPUT'){{e.preventDefault();next();}}}});
function count(){{document.getElementById('n').textContent=document.querySelectorAll('.bad:checked').length+' marked';}}
function dl(name,text){{const u=URL.createObjectURL(new Blob([text],{{type:'text/plain'}}));const l=document.createElement('a');l.href=u;l.download=name;l.click();}}
function save(){{const R=[...document.querySelectorAll('tbody tr')];
const redo=R.filter(r=>r.querySelector('.bad').checked||r.querySelector('.as').value.trim()).map(r=>r.dataset.lang+'\\t'+r.dataset.word);
const as=R.filter(r=>r.querySelector('.as').value.trim()).map(r=>r.dataset.lang+'\\t'+r.dataset.word+'\\t'+r.querySelector('.as').value.trim());
dl('redo.txt',redo.join('\\n')+'\\n');if(as.length)dl('say_as.tsv','# lang\\tword\\tsay it as\\n'+as.join('\\n')+'\\n');}}
count();
</script></body></html>"""
    (folder / "review_cousins.html").write_text(page, encoding="utf-8")
    return len(rows)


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
    bar = Progress(len(items), voice, every=25)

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
            bar.step(done)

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
    ap.add_argument("--again", action="store_true", help="cousin voices: record every word again (replaces the clips)")
    ap.add_argument("--no-check", action="store_true", help="cousin voices: skip the listening check (one take per word)")
    ap.add_argument("--red", action="store_true",
                    help="cousin voices: record again every word still marked ⚠ (red) on the review page, with 24 takes each")
    ap.add_argument("--ways", default="", help="cousin voices, with --redo: a ways.tsv of other spellings to try (lang<TAB>word<TAB>a|b|c)")
    ap.add_argument("--redo", default="", help="cousin voices: a redo.txt from review_cousins.html (lines: language<TAB>word)")
    a = ap.parse_args(argv)
    if a.voice == "cousins":
        for v in COUSINS:
            main(["--vault", a.vault, "--voice", v] + (["--limit", str(a.limit)] if a.limit else [])
                 + (["--again"] if a.again else []) + (["--redo", a.redo] if a.redo else [])
                 + (["--red"] if a.red else []) + (["--ways", a.ways] if a.ways else []) + (["--no-check"] if a.no_check else []))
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
    if a.voice in COUSINS:
        lang = COUSINS[a.voice]
        again = True if a.again else frozenset()
        if a.redo:
            marked = [ln.split("\t") for ln in Path(a.redo).read_text(encoding="utf-8").splitlines() if "\t" in ln]
            again = frozenset(codes.audio_key(w) for L, w, *_ in marked if L.strip() == lang)
            keys = {k for _, _, k in items}
            items = [it for it in items if it[2] in again]
            print(f"  {len(items)} marked {lang} words to record again" + ("" if again <= keys else " (some marked words are no longer in the vault)"))
        if a.red:
            red = {k for (L, k), (_, sc) in read_checks(folder).items() if L == lang and sc < UNCLEAR}
            again = frozenset(red) if again is True else again | red
            items = [it for it in items if it[2] in again]
            print(f"  {len(items)} {lang} words still unclear (red), recording again with up to {len(RED_TAKES)} takes each")
        done = record_mms(items, folder, voice, index, a.limit, cousin=lang, again=again, say_as=read_say_as(folder),
                          check=not a.no_check, takes=RED_TAKES if a.red else None,
                          ways=read_ways(Path(a.ways), lang) if a.ways else None)
    elif mms:
        done = record_mms(items, folder, voice, index, a.limit)
    else:
        done = asyncio.run(record(items, folder, voice, index))
    if a.voice not in COUSINS and (a.default or not idx.get("default")):
        idx["default"] = voice   # a second voice never replaces the first one unless asked
    idx_path.write_text(json.dumps(idx, ensure_ascii=False, indent=0), encoding="utf-8")
    if a.voice in COUSINS:
        print(f"Review page: {folder / 'review_cousins.html'} ({review_page(data, folder, idx)} clips)")
    print(f"Done: {done['n']} ready" + (f", {done['fail']} failed (run again to retry)" if done["fail"] else "") + ".")
    print("Now rebuild (run_browser.bat does it) and the app speaks with this voice, even offline.")


if __name__ == "__main__":
    main()
