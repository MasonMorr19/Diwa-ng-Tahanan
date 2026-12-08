"""Pronunciation coach: a speech recogniser on THIS computer listens to you in Tinig.

    py tools/coach.py                 (or double-click coach.bat; leave the window open)
    py tools/coach.py --model medium  (more accurate Tagalog, slower, about 1.5 GB)

The browser's own microphone check in Chrome or Edge sends your voice to Google or
Microsoft. This one does not: Whisper (faster-whisper, MIT licence, the same "small"
model as the ear contest) runs on your processor, and the recording is deleted as soon
as it has been heard. When this window is open, Tinig shows "🎧 This computer" as the
listener, and under each word you see what Whisper heard and how sure it was.

Only the app opened from disk or from this computer may call it (http://127.0.0.1:8766).
Whisper is a machine guess, not a native speaker: a low score can be Whisper's fault.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import tempfile
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse

PORT = 8766
MAX_BYTES = 8 * 1024 * 1024          # about two minutes of browser audio; a sentence is far less
SURE = 0.5                           # a word heard with less confidence than this is marked unclear


def allowed_origin(origin):
    """The app opened from disk (Origin: null) or from this computer may call the coach. Websites may not."""
    if origin == "null":
        return True
    u = urlparse(origin or "")
    return u.scheme in ("http", "https") and u.hostname in ("127.0.0.1", "localhost")


def load_whisper(model="small"):
    """Returns hear(path) -> {"heard": text, "words": [{"w", "p"}]}."""
    try:
        import faster_whisper  # noqa: F401
    except ImportError:
        import subprocess
        subprocess.run([sys.executable, "-m", "pip", "install", "--quiet", "faster-whisper"], check=True)
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from voice_test import av_compat  # newer PyAV dropped an argument faster-whisper still passes
    av_compat()
    from faster_whisper import WhisperModel
    print(f"Loading Whisper '{model}' (the first time it downloads)...")
    m = WhisperModel(model, device="cpu", compute_type="int8")

    def hear(path):
        segs, _ = m.transcribe(path, language="tl", beam_size=5, word_timestamps=True, vad_filter=True)
        words = []
        for s in segs:
            for w in (s.words or []):
                words.append({"w": w.word.strip(), "p": round(float(w.probability), 2)})
        return {"heard": " ".join(x["w"] for x in words).strip(), "words": words}
    return hear


def make_handler(hear, model):
    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *a):
            pass

        def end_headers(self):
            o = self.headers.get("Origin")
            if o and allowed_origin(o):
                self.send_header("Access-Control-Allow-Origin", o)
                self.send_header("Vary", "Origin")
            super().end_headers()

        def _json(self, code, obj):
            body = json.dumps(obj, ensure_ascii=False).encode("utf-8")
            self.send_response(code)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def do_OPTIONS(self):
            self.send_response(204)
            self.send_header("Access-Control-Allow-Methods", "GET, POST")
            self.send_header("Access-Control-Allow-Headers", "Content-Type")
            self.end_headers()

        def do_GET(self):
            if urlparse(self.path).path == "/ping":
                return self._json(200, {"ok": True, "model": model, "sure": SURE})
            return self._json(404, {"error": "unknown"})

        def do_POST(self):
            o = self.headers.get("Origin")
            if o and not allowed_origin(o):
                return self._json(403, {"error": "only the app on this computer may use the coach"})
            if urlparse(self.path).path != "/hear":
                return self._json(404, {"error": "unknown"})
            n = int(self.headers.get("Content-Length") or 0)
            if not 0 < n <= MAX_BYTES:
                return self._json(400, {"error": "send one short recording"})
            data = self.rfile.read(n)
            fd, path = tempfile.mkstemp(suffix=".webm")
            try:
                with os.fdopen(fd, "wb") as f:
                    f.write(data)
                code, out = 200, hear(path)
            except Exception as e:  # say why on the page instead of failing silently
                code, out = 500, {"error": f"{type(e).__name__}: {e}"[:300]}
            finally:
                os.remove(path)          # the recording never stays on disk, even before we answer
            return self._json(code, out)
    return Handler


def build(argv=None, hear=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--model", default="small", help="Whisper size: tiny, base, small (default), medium")
    ap.add_argument("--port", type=int, default=PORT)
    a = ap.parse_args(argv)
    hear = hear or load_whisper(a.model)
    return ThreadingHTTPServer(("127.0.0.1", a.port), make_handler(hear, a.model))


def main(argv=None):
    srv = build(argv)
    print(f"Pronunciation coach ready at http://127.0.0.1:{srv.server_address[1]}/ping")
    print("Open Tinig in the app and pick '🎧 This computer'. Close this window to stop.")
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
