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
            args = ["--out", f"{d}/L", "--media", f"{d}/m", "--only", ids]
            idx = gen.run(args, make=paint)
            self.assertEqual(len(idx), 3)
            self.assertEqual(len(list(Path(d, "m").glob("*.jpg"))), 3)
            gen.run(args, make=paint)                      # second run: nothing new to make
            self.assertEqual(len(calls), 3)
            page = Path(d, "L", "index.html").read_text(encoding="utf-8")
            self.assertEqual(page.count('class="card"'), 3)
            self.assertIn("What word lives here?", page)
            gen.run(args + ["--steps", "2"], make=paint)   # new settings: those 3 are made again
            self.assertEqual(len(calls), 6)


if __name__ == "__main__":
    unittest.main()
