"""Butas, the gap drill: every item has one right answer among its choices, and the build is repeatable."""
import json
import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(ROOT / "tools" / "butas"))
import make_butas  # noqa: E402


class Butas(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = make_butas.build()

    def test_file_is_up_to_date(self):
        text = json.dumps(self.data, ensure_ascii=False, indent=1) + "\n"
        self.assertEqual(make_butas.OUT.read_text(encoding="utf-8"), text, "run python3 tools/butas/make_butas.py")

    def test_items_are_sound(self):
        items = self.data["items"]
        self.assertGreater(len(items), 600)
        self.assertEqual(len({x["id"] for x in items}), len(items))
        for x in items:
            self.assertIn(x["answer"], x["choices"])
            self.assertEqual(len(set(x["choices"])), len(x["choices"]))
            self.assertGreaterEqual(len(x["choices"]), 2)
            self.assertTrue(x["en"])

    def test_aspect_gaps_agree_with_their_time_word(self):
        forms = make_butas.verb_forms()
        for x in self.data["items"]:
            if x["set"] != "aspect":
                continue
            words = set(re.findall(r"[a-zñ-]+", (x["a"] + x["answer"] + x["b"]).lower()))
            idx = forms[x["answer"].lower()][2]
            self.assertTrue(make_butas.TIME[idx] & words, x)

    def test_no_marker_gap_after_want_words(self):
        for x in self.data["items"]:
            if x["set"] == "markers":
                before = x["a"].lower().split()[-2:]
                self.assertFalse(set(before) & {"gusto", "ayaw", "kailangan"}, x)

    def test_personal_markers_sit_before_a_name(self):
        for x in self.data["items"]:
            if x["set"] == "personal":
                self.assertTrue(x["b"].strip()[:1].isupper(), x)


if __name__ == "__main__":
    unittest.main()
