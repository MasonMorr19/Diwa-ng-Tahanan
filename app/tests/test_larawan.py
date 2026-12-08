"""Larawan picture bank: prompts are safe and stable; the generator makes each picture once.

Real pictures need the PC (the model is a 2.5 GB download), so a fake painter stands in here.
"""
import json
import re
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(ROOT / "tools" / "larawan"))
import generate as gen  # noqa: E402
import serve  # noqa: E402

PROMPTS = ROOT / "TAHANAN Vault" / "_data" / "larawan" / "prompts.json"


class FakeImage:
    def convert(self, mode):
        return self

    def save(self, path, fmt, quality=0):
        Path(path).write_bytes(b"\xff\xd8fake\xff\xd9")


class Larawan(unittest.TestCase):
    def setUp(self):
        self.data = json.loads(PROMPTS.read_text(encoding="utf-8"))

    def test_bank_covers_every_station(self):
        st = [i for i in self.data["items"] if i["kind"] == "station"]
        self.assertGreaterEqual(len(st), 182)
        self.assertEqual(len({i["id"] for i in self.data["items"]}), len(self.data["items"]))

    def test_no_private_faces(self):
        for i in self.data["items"]:
            self.assertNotRegex(i["prompt"], r"\bBelle\b", i["id"])
            self.assertIsNone(re.search(r"\bRose\b(?! (?:bud|bush|petal|garden|bloom))", i["prompt"]), i["id"])
            self.assertIn("face close-up", i["negative"])

    def test_fits_77_tokens(self):
        # SD-Turbo's text encoder reads 77 tokens (~55 words); style goes first, prompts are cut
        for i in self.data["items"]:
            full = gen.full_prompt(i, self.data["style"])
            self.assertTrue(full.startswith(self.data["style"]), i["id"])
            self.assertLessEqual(len(full.split()), 52, i["id"])

    def test_made_once(self):
        calls = []

        def paint(prompt, negative, seed, steps, size):
            calls.append(seed)
            return FakeImage()

        with tempfile.TemporaryDirectory() as d:
            ids = ",".join(i["id"] for i in self.data["items"][:3])
            args = ["--out", f"{d}/L", "--media", f"{d}/m", "--only", ids, "--chunk", "2", "--rest", "0"]
            idx = gen.run(args, make=paint)
            self.assertEqual(len(idx), 3)
            self.assertEqual(len(list(Path(d, "m").glob("*.jpg"))), 3)
            note = Path(d, "m", "Larawan.md").read_text(encoding="utf-8")
            self.assertEqual(note.count("![["), 3)
            self.assertIn("[!question]-", note)
            gen.run(args, make=paint)                      # second run: nothing new to make
            self.assertEqual(len(calls), 3)
            page = Path(d, "L", "index.html").read_text(encoding="utf-8")
            self.assertEqual(page.count('class="card"'), 3)
            self.assertIn("What word lives here?", page)
            gen.run(args + ["--steps", "2"], make=paint)   # new settings: those 3 are made again
            self.assertEqual(len(calls), 6)


    def test_live_server_paints_on_the_spot(self):
        import threading
        import urllib.parse
        import urllib.request
        calls = []

        def paint(prompt, negative, seed, steps, size):
            calls.append(prompt)
            return FakeImage()

        with tempfile.TemporaryDirectory() as d:
            srv, _ = serve.build(["--out", f"{d}/L", "--media", "", "--port", "0", "--no-browser"], make=paint)
            threading.Thread(target=srv.serve_forever, daemon=True).start()
            base = f"http://127.0.0.1:{srv.server_address[1]}"
            try:
                page = urllib.request.urlopen(base + "/").read().decode("utf-8")
                self.assertIn("Make this picture", page)
                pid = self.data["items"][0]["id"]
                post = lambda path: json.loads(urllib.request.urlopen(urllib.request.Request(base + path, method="POST")).read())
                r = post("/make?id=" + pid)
                self.assertFalse(r["cached"])
                self.assertTrue(Path(d, "L", r["file"]).exists())
                self.assertTrue(post("/make?id=" + pid)["cached"])          # made once
                self.assertFalse(post("/make?again=1&id=" + pid)["cached"])  # 🎲 try again: new seed
                idx = json.loads(Path(d, "L", "index.json").read_text(encoding="utf-8"))
                self.assertEqual(idx[pid]["reroll"], 1)
                self.assertEqual(idx[pid]["seed"], self.data["items"][0]["seed"] + 1)
                self.assertTrue(post("/make?id=" + pid)["cached"])          # the new version is kept
                self.assertEqual(gen.run(["--out", f"{d}/L", "--media", "", "--only", pid], make=paint), idx)
                r = post("/own?text=" + urllib.parse.quote("a carabao reading a book under a mango tree"))
                self.assertTrue(r["file"].startswith("own-"))
                self.assertEqual(len(calls), 3)
                self.assertTrue(calls[2].startswith(self.data["style"]))
                page = Path(d, "L", "index.html").read_text(encoding="utf-8")
                self.assertIn("carabao reading", page)
                with self.assertRaises(urllib.error.HTTPError):
                    post("/make?id=nope")
            finally:
                srv.shutdown()
                srv.server_close()


if __name__ == "__main__":
    unittest.main()
