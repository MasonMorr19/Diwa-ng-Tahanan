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
            gen.run(args + ["--steps", "2"], make=paint)   # other settings or painter: still made once
            self.assertEqual(len(calls), 3)
            gen.run(args + ["--redo"], make=paint)         # only --redo paints them again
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


    def test_online_painter_is_used_when_asked(self):
        import threading
        import urllib.request
        lap, web = [], []
        laptop = lambda *a: (lap.append(a[2]), FakeImage())[1]
        online = lambda *a: (web.append((a[3], a[4])), FakeImage())[1]
        with tempfile.TemporaryDirectory() as d:
            srv, _ = serve.build(["--out", f"{d}/L", "--media", "", "--port", "0", "--no-browser"], make=laptop, online=online)
            threading.Thread(target=srv.serve_forever, daemon=True).start()
            base = f"http://127.0.0.1:{srv.server_address[1]}"
            post = lambda path: json.loads(urllib.request.urlopen(urllib.request.Request(base + path, method="POST")).read())
            try:
                ids = [i["id"] for i in self.data["items"][:2]]
                post("/make?where=online&id=" + ids[0])
                post("/make?id=" + ids[1])
                self.assertEqual((len(web), len(lap)), (1, 1))
                self.assertEqual(web[0], (4, 768))                  # FLUX.1-schnell: 4 steps, 768 px
                idx = json.loads(Path(d, "L", "index.json").read_text(encoding="utf-8"))
                self.assertEqual(idx[ids[0]]["model"], gen.ONLINE)
                self.assertTrue(post("/make?id=" + ids[0])["cached"])   # made online, kept on the laptop too
                gen.run(["--out", f"{d}/L", "--media", "", "--only", ids[0]], make=laptop)
                self.assertEqual(len(lap), 1)                       # the overnight run keeps it
                ping = json.loads(urllib.request.urlopen(base + "/ping").read())
                self.assertTrue(ping["online"])
            finally:
                srv.shutdown()
                srv.server_close()

    def test_quota_message(self):
        class Boom:
            def predict(self, *a, **k):
                raise RuntimeError("You have exceeded your GPU quota (60s requested vs. 0s left).")
        make = gen.load_online(client=Boom())
        with self.assertRaises(gen.QuotaError):
            make("p", "n", 1, 4, 768)


if __name__ == "__main__":
    unittest.main()


class Alternates(unittest.TestCase):
    """A second painter's version (<id>.png, '<id> - Copy.jpg') shows as 'Other version', never as a new picture."""

    def test_other_versions_are_found(self):
        sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
        import build_data as bd
        with tempfile.TemporaryDirectory() as d:
            v = Path(d)
            (v / "_data" / "larawan").mkdir(parents=True)
            (v / "_media" / "larawan").mkdir(parents=True)
            items = [{"id": "st-001-a", "kind": "station", "station": 1, "file": "st-001-a.jpg", "prompt": "p", "title": "t"},
                     {"id": "st-001-ab", "kind": "station", "station": 2, "file": "st-001-ab.jpg", "prompt": "p", "title": "t"}]
            (v / "_data" / "larawan" / "prompts.json").write_text(json.dumps({"items": items}), encoding="utf-8")
            for n in ("st-001-a.jpg", "st-001-a.png", "st-001-a - Copy.jpg", "st-001-ab.jpg"):
                (v / "_media" / "larawan" / n).write_bytes(b"x")
            loci = [{"stations": [{}, {}]}]
            out = bd.add_larawan(loci, v)
            a, ab = out["items"]
            self.assertEqual(out["made"], 2)
            self.assertEqual(sorted(Path(x).name for x in a["alts"]), ["st-001-a - Copy.jpg", "st-001-a.png"])
            self.assertNotIn("alts", ab)  # st-001-ab is its own picture, not a version of st-001-a
