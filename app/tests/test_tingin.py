"""Tingin ng Dayuhan: only Philippine rows, never the harm list, and never in the public phone copy."""
import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(ROOT / "tools" / "tingin"))
import make_tingin  # noqa: E402
import build_phone  # noqa: E402

ROWS = [
    {"idx": 1, "data_statue": "clean", "input": "Among the Tagalogs, what is owed to a benefactor?", "output": "A debt of gratitude."},
    {"idx": 2, "data_statue": "clean", "input": "Describe the skull of the Visayan.", "output": "..."},
    {"idx": 3, "data_statue": "clean", "input": "What do the Ifugao grow on terraces?", "output": "Rice"},
    {"idx": 4, "data_statue": "clean", "input": "The Moros of Mindanao were savage", "output": "x"},
    {"idx": 5, "data_statue": "noisy", "input": "Manila", "output": "x"},
    {"idx": 6, "data_statue": "clean", "input": "Kinship among the Samoans", "output": "x"},
    {"idx": 7, "data_statue": "clean", "input": "The racial type of the Filipinos", "output": "x"},
]


class TestTingin(unittest.TestCase):
    def test_keeps_only_clean_philippine_rows_off_the_harm_list(self):
        kept, n = make_tingin.pick(ROWS)
        self.assertEqual([r["idx"] for r in kept], [1, 3])
        self.assertEqual(n, {"rows": 7, "not_clean": 1, "philippine": 5, "dropped_harm": 3, "kept": 2})
        self.assertEqual(kept[1]["ocm"][0]["code"], "240")  # rice terraces: agriculture
        for r in kept:
            self.assertIsNone(make_tingin.HARM.search(r["input"] + r["output"]))

    def test_real_file_has_no_harm_words(self):
        f = make_tingin.OUT
        if not f.exists():
            self.skipTest("no tingin.json yet")
        d = json.loads(f.read_text(encoding="utf-8"))
        self.assertEqual(d["licence"], "Apache-2.0")
        for r in d["rows"]:
            self.assertIsNone(make_tingin.HARM.search(r["input"] + " " + r["output"]), r["idx"])
            self.assertTrue(make_tingin.PH.search(" ".join([r["input"], r["output"]])) or r["kept_because"], r["idx"])

    def test_public_phone_copy_drops_the_room(self):
        d = {"people": [], "index": {"Tingin ng Dayuhan": {"type": "hub", "path": "tingin/Tingin ng Dayuhan.md"}},
             "collections": {"tingin": [{"name": "Tingin ng Dayuhan", "html": "x"}], "rasad": []},
             "tingin": {"rows": [{"idx": 1, "input": "Among the Tagalogs"}]}, "pook": []}
        with tempfile.TemporaryDirectory() as t:
            out = Path(t)
            for name in ("index.html", "tahanan-app.html", "rooms.js"):
                (out / name).write_text("ok", encoding="utf-8")
            data = build_phone.make_public(out, "window.TAHANAN_DATA = " + json.dumps(d) + ";")
        self.assertNotIn("Tingin ng Dayuhan", data)
        self.assertNotIn("Among the Tagalogs", data)
        self.assertIn('"rasad"', data)


class TestPeaceGate(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if not (ROOT / "app" / "data" / "app_data.json").exists():  # CI runs tests before the build
            import subprocess, sys
            subprocess.run([sys.executable, str(ROOT / "app" / "build_data.py")], check=True, capture_output=True)

    def test_four_doors_two_sources_each(self):
        d = json.loads((ROOT / "app" / "data" / "app_data.json").read_text(encoding="utf-8"))["pintuan"]
        self.assertEqual([x["lang"] for x in d["doors"]], ["Tagalog", "Tatar", "Bashkir", "Turkish"])
        self.assertEqual([x["w"] for x in d["doors"]], ["kapayapaan", "тынычлык", "тыныслыҡ", "barış"])
        for x in d["doors"]:
            self.assertGreaterEqual(len(x["src"].split(" · ")), 2, x["w"])  # rule 10: two sources
        self.assertEqual(sum(x["affix"] == "(none)" for x in d["doors"]), 1)  # the counterexample stays


if __name__ == "__main__":
    unittest.main()
