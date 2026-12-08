#!/usr/bin/env python3
"""Larawan live: make memory pictures on the spot, from the gallery page.

    py tools/larawan/serve.py          (or double-click tools/larawan/larawan_live.bat)

Opens http://127.0.0.1:8765/ : the same gallery as Larawan/index.html, plus
  🖼️ Make this picture   on every picture not made yet (about a minute on a laptop)
  Make your own picture   type any scene; it is painted and kept under "Mine"
Every picture is still made only ONCE and saved in Larawan/ (and the Obsidian copy in
_media/larawan/). The server listens only on this computer (127.0.0.1) and paints one
picture at a time. Close the window to stop it.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
import threading
import webbrowser
import zlib
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

sys.path.insert(0, str(Path(__file__).resolve().parent))
import generate as gen  # noqa: E402

NEGATIVE_OWN = "photograph of a real person, celebrity likeness, gore, nudity, blurry, watermark"


class Studio:
    """Holds the model (loaded on first use) and paints one picture at a time."""

    def __init__(self, a, make=None, online=None):
        self.a = a
        self.out = Path(a.out)
        self.media = Path(a.media) if a.media else None
        self.make = make
        self.online = online
        self.lock = threading.Lock()
        self.out.mkdir(parents=True, exist_ok=True)
        if self.media:
            self.media.mkdir(parents=True, exist_ok=True)

    def data(self):
        return json.loads(Path(self.a.prompts).read_text(encoding="utf-8"))

    def index(self):
        p = self.out / "index.json"
        return json.loads(p.read_text(encoding="utf-8")) if p.exists() else {}

    def _paint(self, item, style, index, where="laptop"):
        if where == "online":
            if self.online is None:
                self.online = gen.load_online()
            return gen.paint_one(item, style, self.online, self.out, self.media, index, gen.ONLINE, 4, 768)
        if self.make is None:
            print(f"loading {self.a.model} (first time only)...")
            self.make = gen.load_pipe(self.a.model)
        return gen.paint_one(item, style, self.make, self.out, self.media, index,
                             self.a.model, self.a.steps, self.a.size)

    def online_ready(self):
        if self.online is not None:
            return True
        try:
            from huggingface_hub import get_token
            return bool(get_token())
        except Exception:
            return False

    def make_id(self, pid, again=False, where="laptop"):
        with self.lock:
            d = self.data()
            item = next((i for i in d["items"] if i["id"] == pid), None)
            if not item:
                raise KeyError(f"no picture called {pid}")
            index = self.index()
            if again:       # a new seed; the old picture is replaced, the new one is kept from now on
                index.setdefault(pid, {})["reroll"] = index.get(pid, {}).get("reroll", 0) + 1
                index[pid]["key"] = ""
            item = gen.with_reroll(item, index)
            done = gen.made_already(item, index, self.out)
            secs = 0 if done else self._paint(item, d["style"], index, where)
            gen.write_page(self.out, d["items"], index)
            if self.media:
                gen.write_note(self.media, d["items"], index)
            print(f"{pid}: {'already made' if done else f'{secs}s'}")
            return {"file": item["file"], "seconds": secs, "cached": done}

    def make_own(self, text, where="laptop"):
        text = " ".join(text.split())[:400]
        if not text:
            raise ValueError("type a scene first")
        pid = "own-" + hashlib.sha1(text.encode("utf-8")).hexdigest()[:10]
        item = {"id": pid, "prompt": " ".join(text.split()[:45]), "negative": NEGATIVE_OWN,
                "seed": zlib.crc32(pid.encode()) % 2**31, "file": pid + ".jpg"}
        with self.lock:
            d = self.data()
            index = self.index()
            own = gen.load_own(self.out)
            done = (self.out / item["file"]).exists()
            secs = 0 if done else self._paint(item, d["style"], index, where)
            if not any(o["id"] == pid for o in own):
                own.append({"id": pid, "text": text, "file": item["file"]})
                (self.out / "own.json").write_text(json.dumps(own, ensure_ascii=False, indent=1), encoding="utf-8")
            gen.write_page(self.out, d["items"], index)
            return {"file": item["file"], "seconds": secs, "cached": done}


def allowed_origin(origin):
    """The app opened from disk (Origin: null) or from this computer may call the painter.
    Websites may not: they get no CORS header, so the browser hides the answer from them."""
    if origin == "null":
        return True
    u = urlparse(origin or "")
    return u.scheme in ("http", "https") and u.hostname in ("127.0.0.1", "localhost")


class Handler(SimpleHTTPRequestHandler):
    studio: Studio = None

    def log_message(self, *a):
        pass

    def end_headers(self):
        o = self.headers.get("Origin")
        if o and allowed_origin(o):
            self.send_header("Access-Control-Allow-Origin", o)
            self.send_header("Vary", "Origin")
        super().end_headers()

    def do_OPTIONS(self):
        self.send_response(204)
        self.send_header("Access-Control-Allow-Methods", "GET, POST")
        self.end_headers()

    def do_GET(self):
        if urlparse(self.path).path == "/ping":
            return self._json(200, {"ok": True, "made": len(self.studio.index()), "model": self.studio.a.model,
                                    "online": self.studio.online_ready(), "space": gen.ONLINE_SPACE})
        return super().do_GET()

    def _json(self, code, obj):
        body = json.dumps(obj, ensure_ascii=False).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_POST(self):
        o = self.headers.get("Origin")
        if o and not allowed_origin(o):
            return self._json(403, {"error": "only the app on this computer may paint"})
        u = urlparse(self.path)
        q = {k: v[0] for k, v in parse_qs(u.query).items()}
        try:
            if u.path == "/make":
                return self._json(200, self.studio.make_id(q.get("id", ""), q.get("again") == "1", q.get("where", "laptop")))
            if u.path == "/own":
                return self._json(200, self.studio.make_own(q.get("text", ""), q.get("where", "laptop")))
            return self._json(404, {"error": "unknown"})
        except gen.QuotaError as e:
            return self._json(429, {"error": str(e)})
        except (KeyError, ValueError) as e:
            return self._json(400, {"error": str(e).strip("'")})
        except Exception as e:  # show the reason on the button instead of a silent failure
            return self._json(500, {"error": f"{type(e).__name__}: {e}"})


def build(argv=None, make=None, online=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--prompts", default=str(gen.PROMPTS))
    ap.add_argument("--out", default=str(gen.OUT))
    ap.add_argument("--media", default=str(gen.MEDIA))
    ap.add_argument("--model", default=gen.MODEL)
    ap.add_argument("--steps", type=int, default=1)
    ap.add_argument("--size", type=int, default=512)
    ap.add_argument("--port", type=int, default=8765)
    ap.add_argument("--no-browser", action="store_true")
    a = ap.parse_args(argv)
    studio = Studio(a, make, online)
    d = studio.data()
    gen.write_page(studio.out, d["items"], studio.index())
    handler = partial(type("H", (Handler,), {"studio": studio}), directory=str(studio.out))
    srv = ThreadingHTTPServer(("127.0.0.1", a.port), handler)
    return srv, a


def main():
    srv, a = build()
    url = f"http://127.0.0.1:{srv.server_address[1]}/"
    print(f"Larawan live at {url}  (close this window to stop)")
    if not a.no_browser:
        webbrowser.open(url)
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
