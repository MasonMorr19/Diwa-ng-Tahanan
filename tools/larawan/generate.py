#!/usr/bin/env python3
"""Larawan: make the memory pictures once, on this computer, from the vault's prompts.

    py tools/larawan/generate.py --limit 3          (or double-click tools/larawan/larawan.bat)
    py tools/larawan/generate.py                    all pictures not made yet (run overnight)
    py tools/larawan/generate.py --only station     only station pictures (or chain, opposite, pook, or picture ids)
    py tools/larawan/generate.py --page-only        just rebuild the gallery page
    py tools/larawan/generate.py --limit 5          just the next 5 (one chunk)

Pictures are made in chunks of 5 (--chunk): after each chunk the gallery is updated and the
laptop rests --rest seconds. Closing the window between chunks loses nothing.

Prompts come from "TAHANAN Vault/_data/larawan/prompts.json" (written by make_prompts.py
from the station images, chains and opposites; Rose appears only as a red rose, never a face).
Each picture is made ONCE: a picture already in Larawan/index.json with the same prompt,
seed and model is skipped. A fixed seed per picture means a rerun gives the same picture.

Pictures go to two places:
  Larawan/<id>.jpg                        next to the vault, with Larawan/index.html (gallery + picture-first quiz)
  TAHANAN Vault/_media/larawan/<id>.jpg   so Obsidian can show them with ![[<id>.jpg]]
Neither folder is committed to git (see .gitignore).

Model: stabilityai/sd-turbo by default (runs on the processor, no graphics card needed,
1 step at 512 px). Its licence is Stability AI's non-commercial community licence: fine for
personal study, not for selling the pictures. --model picks another diffusers model.
"""
from __future__ import annotations

import argparse
import hashlib
import html
import json
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent     # tahanan_vault (repo root)
VAULT = ROOT / "TAHANAN Vault"
PROMPTS = VAULT / "_data" / "larawan" / "prompts.json"
OUT = ROOT / "Larawan"
MEDIA = VAULT / "_media" / "larawan"
MODEL = "stabilityai/sd-turbo"
# Online painter: the official FLUX.1-schnell Space (Apache-2.0 model) on Hugging Face ZeroGPU,
# called with YOUR free Hugging Face token (about 5 GPU minutes a day on a free account).
ONLINE_SPACE = "black-forest-labs/FLUX.1-schnell"
ONLINE = "online:" + ONLINE_SPACE
NEEDS = ["torch", "diffusers", "transformers", "accelerate", "PIL"]
PIP = {"PIL": "pillow"}


def ensure(mods):
    missing = []
    for m in mods:
        try:
            __import__(m)
        except Exception:
            missing.append(PIP.get(m, m))
    if missing:
        print("installing", " ".join(missing), "(first run only)...")
        subprocess.check_call([sys.executable, "-m", "pip", "install", "--quiet", *missing])


def key(item, model, steps, size):
    s = json.dumps([item["prompt"], item["seed"], model, steps, size], ensure_ascii=False)
    return hashlib.sha1(s.encode("utf-8")).hexdigest()[:12]


def with_reroll(item, index):
    """A picture you asked to paint again keeps its new seed: seed + number of re-rolls."""
    n = index.get(item["id"], {}).get("reroll", 0)
    return dict(item, seed=item["seed"] + n) if n else item


def full_prompt(item, style):
    # style first: the model reads only the first 77 tokens
    return f"{style}. {item['prompt']}"


def load_pipe(model):
    ensure(NEEDS)
    import torch
    from diffusers import AutoPipelineForText2Image
    torch.set_num_threads(max(1, os.cpu_count() or 1))
    cuda = torch.cuda.is_available()
    pipe = AutoPipelineForText2Image.from_pretrained(model, torch_dtype=torch.float16 if cuda else torch.float32)
    pipe = pipe.to("cuda" if cuda else "cpu")
    pipe.set_progress_bar_config(disable=True)

    def make(prompt, negative, seed, steps, size):
        g = torch.Generator("cpu").manual_seed(seed)
        guidance = 0.0 if "turbo" in model.lower() else 5.0
        kw = dict(prompt=prompt, num_inference_steps=steps, guidance_scale=guidance,
                  width=size, height=size, generator=g)
        if guidance > 0:
            kw["negative_prompt"] = negative
        return pipe(**kw).images[0]
    return make


class QuotaError(RuntimeError):
    pass


def load_online(space=ONLINE_SPACE, client=None):
    """Paint on a Hugging Face Space instead of this laptop. Returns make() like load_pipe."""
    if client is None:
        ensure(["gradio_client", "huggingface_hub", "PIL"])
        from gradio_client import Client
        from huggingface_hub import get_token
        tok = get_token()
        if not tok:
            raise RuntimeError("No Hugging Face token on this computer yet. Run:  hf auth login  (see the README)")
        try:
            client = Client(space, hf_token=tok, verbose=False)
        except TypeError:                       # newer gradio_client calls it token=
            client = Client(space, token=tok, verbose=False)

    def make(prompt, negative, seed, steps, size):
        try:
            res = client.predict(prompt, seed, False, size, size, max(steps, 4), api_name="/infer")
        except Exception as e:
            if "quota" in str(e).lower():
                raise QuotaError("Today's free Hugging Face GPU minutes are used up. Try tomorrow, or paint on the laptop.") from e
            raise
        path = res[0] if isinstance(res, (list, tuple)) else res
        if isinstance(path, dict):
            path = path.get("path") or path.get("url")
        from PIL import Image                   # only needed once a picture comes back
        return Image.open(path)
    return make


def made_already(i, index, out):
    """Made once: the file exists and was painted from this prompt and seed (by any painter)."""
    e = index.get(i["id"])
    return bool(e) and (out / i["file"]).exists() and e.get("key") == key(i, e.get("model"), e.get("steps"), e.get("size"))


def pick(items, only, limit):
    if only:
        want = set(only.split(","))
        items = [i for i in items if i["kind"] in want or i["id"] in want]
    return items[:limit] if limit else items


def load_own(out):
    p = out / "own.json"
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else []


def write_page(out, items, index):
    """Gallery: picture first, tap to reveal the word (recall before reading)."""
    cards, made = [], 0
    for o in reversed(load_own(out)):          # your own pictures first, newest first
        cards.append(f'<figure class="card" data-kind="own"><img loading="lazy" src="{html.escape(o["file"])}" alt="">'
                     f'<figcaption><b>{html.escape(o["text"])}</b></figcaption></figure>')
    for i in items:
        word = i.get("word") or i.get("title", "")
        sub = i.get("meaning") or i.get("title", "")
        done = i["id"] in index
        made += done
        pic = (f'<div class="pic"><img loading="lazy" src="{html.escape(i["file"])}" alt="">'
               f'<button class="again" data-id="{html.escape(i["id"])}" title="Paint a new version">🎲 Try again</button></div>' if done else
               f'<div class="blank"><button class="mk" data-id="{html.escape(i["id"])}">🖼️ Make this picture</button>'
               f'<small class="hint">{html.escape(i["prompt"])}</small></div>')
        cards.append(
            f'<figure class="card{"" if done else " todo"}" data-kind="{i["kind"]}">{pic}'
            f'<figcaption><button class="rev">What word lives here?</button><div class="ans" hidden><b>{html.escape(word)}</b>'
            f'<span>{html.escape(sub)}</span><small>{html.escape(i["title"])}</small></div></figcaption></figure>')
    page = f"""<!doctype html><html lang="tl"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>Larawan · memory pictures</title>
<style>body{{font:18px system-ui,sans-serif;margin:0;background:#fbf7f0;color:#2b2420}}
header{{padding:16px 20px}}h1{{margin:0 0 4px;font-size:28px}}p{{margin:4px 0}}
nav button{{font-size:17px;margin:4px 4px 0 0;padding:6px 12px;border-radius:16px;border:1px solid #b9a;background:#fff}}
main{{display:grid;grid-template-columns:repeat(auto-fill,minmax(260px,1fr));gap:16px;padding:0 20px 40px}}
.card{{margin:0;background:#fff;border-radius:12px;overflow:hidden;box-shadow:0 1px 4px #0002}}
.card img{{width:100%;aspect-ratio:1;display:block;background:#eee}}
figcaption{{padding:10px 12px}}figcaption button{{font-size:17px;padding:6px 10px}}
.ans b{{display:block;font-size:24px}}.ans span{{display:block}}.ans small{{color:#776}}
.blank{{aspect-ratio:1;display:flex;flex-direction:column;justify-content:center;gap:10px;padding:16px;background:#f1ebe2}}
.blank .hint{{color:#665;font-size:15px}}.mk{{font-size:18px;padding:10px}}body:not(.live) .mk{{display:none}}
body:not(.live) .todo,body:not(.live) .again{{display:none}}.pic{{position:relative}}
.again{{position:absolute;right:8px;bottom:8px;font-size:15px;padding:4px 8px;opacity:.85}}#own{{display:none;margin-top:8px}}body.live #own{{display:flex;gap:6px}}
#own input{{flex:1;font-size:17px;padding:6px}}#own button,#own select{{font-size:17px;padding:6px 12px}}</style>
<header><h1>🖼️ Larawan</h1><p>Look at the picture first. Say the word out loud, then tap to check.</p>
<p>{made} of {len(items)} pictures made · made once on this computer, never uploaded.</p>
<p class="livehint">Open <b>larawan_live.bat</b> to make any missing picture on the spot (about a minute each).</p>
<form id="own"><input id="ownt" placeholder="Make your own picture: describe a scene for a word…"><button>🖼️ Paint</button>
<select id="where" title="Where to paint"><option value="laptop">💻 this laptop</option><option value="online">☁️ Hugging Face (free daily minutes)</option></select></form>
<nav><button data-k="">All</button><button data-k="station">Stations</button><button data-k="chain">Chains</button><button data-k="opposite">Opposites</button><button data-k="pook">Pook</button><button data-k="own">Mine</button><button id="mix">Shuffle</button></nav></header>
<main>{''.join(cards)}</main>
<script>
document.querySelectorAll('.rev').forEach(b=>b.onclick=()=>{{b.hidden=true;b.nextElementSibling.hidden=false}});
const live=location.protocol.startsWith('http');
if(live){{document.body.classList.add('live');document.querySelector('.livehint').hidden=true}}
const W=document.getElementById('where');W.value=localStorage.getItem('diwa-larawan-where')||'laptop';
W.onchange=()=>localStorage.setItem('diwa-larawan-where',W.value);
if(live)fetch('/ping').then(r=>r.json()).then(p=>{{if(!p.online){{W.options[1].disabled=true;W.options[1].text='☁️ Hugging Face (needs your token: hf auth login)';if(W.value==='online')W.value='laptop'}}}});
const wh=()=>'&where='+W.value;
async function paint(url,box,btn){{btn.disabled=true;const t0=Date.now();
  const tick=setInterval(()=>btn.textContent='🎨 Painting… '+Math.round((Date.now()-t0)/1000)+' s',1000);
  try{{const r=await fetch(url,{{method:'POST'}});const j=await r.json();
    if(!r.ok)throw new Error(j.error||r.status);
    box.outerHTML='<img src="'+j.file+'?t='+Date.now()+'" alt="">'}}
  catch(e){{btn.textContent='⚠️ '+e.message;btn.disabled=false}}finally{{clearInterval(tick)}}}}
document.querySelectorAll('.mk').forEach(b=>b.onclick=()=>paint('/make?id='+encodeURIComponent(b.dataset.id)+wh(),b.parentNode,b));
document.querySelectorAll('.again').forEach(b=>b.onclick=()=>paint('/make?again=1&id='+encodeURIComponent(b.dataset.id)+wh(),b.previousElementSibling,b));
document.getElementById('own').onsubmit=e=>{{e.preventDefault();const t=document.getElementById('ownt').value.trim();if(!t)return;
  const f=document.createElement('figure');f.className='card';f.innerHTML='<div class="blank"><button class="mk">🎨</button><small class="hint"></small></div><figcaption><b></b></figcaption>';
  f.querySelector('.hint').textContent=t;f.querySelector('figcaption b').textContent=t;document.querySelector('main').prepend(f);
  const b=f.querySelector('.mk');paint('/own?text='+encodeURIComponent(t)+wh(),b.parentNode,b)}};
document.querySelectorAll('nav [data-k]').forEach(b=>b.onclick=()=>document.querySelectorAll('.card').forEach(c=>c.hidden=!!b.dataset.k&&c.dataset.kind!==b.dataset.k));
document.getElementById('mix').onclick=()=>{{const m=document.querySelector('main');[...m.children].sort(()=>Math.random()-.5).forEach(c=>m.appendChild(c))}};
</script></html>
"""
    (out / "index.html").write_text(page, encoding="utf-8")


def paint_one(i, style, make, out, media, index, model, steps, size):
    """Paint one picture, save it (and the Obsidian copy) and record it in index.json."""
    t = time.time()
    img = make(full_prompt(i, style), i["negative"], i["seed"], steps, size)
    img.convert("RGB").save(out / i["file"], "JPEG", quality=88)
    if media:
        shutil.copyfile(out / i["file"], media / i["file"])
    secs = round(time.time() - t, 1)
    reroll = index.get(i["id"], {}).get("reroll", 0)
    index[i["id"]] = {"key": key(i, model, steps, size), "model": model, "seed": i["seed"],
                      "steps": steps, "size": size, "seconds": secs, **({"reroll": reroll} if reroll else {})}
    (out / "index.json").write_text(json.dumps(index, ensure_ascii=False, indent=1), encoding="utf-8")
    return secs


def write_note(media, items, index):
    """An Obsidian note beside the pictures: each picture first, the word folded away."""
    L = ["---", 'type: "larawan"', "tags:", "  - larawan", "---", "", "# Larawan",
         "", "Look at the picture, say the word, then open the fold. Made by tools/larawan/generate.py.", ""]
    for i in items:
        if i["id"] not in index:
            continue
        word = i.get("word") or i["title"]
        L += [f"![[{i['file']}|300]]", "", f"> [!question]- {i['title'].split(' · ')[0]}: what word lives here?",
              f"> **{word}**" + (f" · {i['meaning']}" if i.get("meaning") else ""), f"> {i['title']}", ""]
    (media / "Larawan.md").write_text("\n".join(L), encoding="utf-8")


def run(argv=None, make=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--prompts", default=str(PROMPTS))
    ap.add_argument("--out", default=str(OUT))
    ap.add_argument("--media", default=str(MEDIA), help="copy for Obsidian ('' to skip)")
    ap.add_argument("--model", default=MODEL)
    ap.add_argument("--steps", type=int, default=1)
    ap.add_argument("--size", type=int, default=512)
    ap.add_argument("--only", default="")
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--online", action="store_true", help="paint on the free Hugging Face Space instead of this laptop")
    ap.add_argument("--chunk", type=int, default=5, help="pictures per chunk; the laptop rests between chunks")
    ap.add_argument("--rest", type=int, default=20, help="seconds to rest between chunks")
    ap.add_argument("--redo", action="store_true", help="make pictures again even if they exist")
    ap.add_argument("--page-only", action="store_true")
    a = ap.parse_args(argv)

    data = json.loads(Path(a.prompts).read_text(encoding="utf-8"))
    items, style = data["items"], data["style"]
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    media = Path(a.media) if a.media else None
    if media:
        media.mkdir(parents=True, exist_ok=True)
    idx_path = out / "index.json"
    index = json.loads(idx_path.read_text(encoding="utf-8")) if idx_path.exists() else {}

    if a.online:
        a.model, a.steps = ONLINE, max(a.steps, 4)
        a.size = a.size if a.size != 512 else 768
    todo = [] if a.page_only else [
        i for i in (with_reroll(x, index) for x in pick(items, a.only, 0))
        if a.redo or not made_already(i, index, out)]
    if a.limit:
        todo = todo[:a.limit]
    print(f"{len(items)} pictures in the bank, {len(index)} made, {len(todo)} to make now")
    made = 0
    for n, i in enumerate(todo, 1):
        if make is None:
            print(f"loading {a.model} (first run downloads it)...")
            make = load_online() if a.online else load_pipe(a.model)
        try:
            secs = paint_one(i, style, make, out, media, index, a.model, a.steps, a.size)
        except QuotaError as e:
            print(e)
            break
        made += 1
        print(f"[{n}/{len(todo)}] {i['id']}  {secs}s")
        if a.chunk and n % a.chunk == 0 and n < len(todo):
            # a chunk is done and saved: safe to close the window now; the next run carries on from here
            write_page(out, items, index)
            if media:
                write_note(media, items, index)
            print(f"-- chunk of {a.chunk} done ({n}/{len(todo)}). Resting {a.rest} s; close the window to stop safely.")
            time.sleep(a.rest)
    write_page(out, items, index)
    if media:
        write_note(media, items, index)
    print(f"made {made}; gallery: {out / 'index.html'}")
    return index


if __name__ == "__main__":
    run()
