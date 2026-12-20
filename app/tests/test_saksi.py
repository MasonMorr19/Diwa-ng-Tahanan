"""The crowd corpus for the Tatlong Saksi room is up to date and self-consistent."""
import json
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CORPUS = ROOT / "TAHANAN Vault" / "_data" / "saksi" / "corpus.json"


class TestSaksiCorpus(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.c = json.loads(CORPUS.read_text(encoding="utf-8"))

    def test_up_to_date(self):
        r = subprocess.run([sys.executable, str(ROOT / "tools/saksi/make_corpus.py"), "--check"], capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    def test_pairs_and_counts_line_up(self):
        pairs = self.c["bi"].split("|")
        self.assertEqual(len(pairs), len(self.c["bi_n"]))
        self.assertEqual(pairs, sorted(pairs))
        self.assertTrue(all(n >= 1 for n in self.c["bi_n"]))
        self.assertTrue(all(len(p.split(" ")) == 2 for p in pairs))

    def test_common_words_and_pairs(self):
        for w in ("ang", "ng", "sa", "ako", "kumain"):
            self.assertIn(w, self.c["uni"])
        pairs = set(self.c["bi"].split("|"))
        self.assertIn("ako ng", pairs)
        self.assertTrue(all(w == w.lower() for w in self.c["uni"]))
        self.assertGreater(self.c["sentences"], 1000)


if __name__ == "__main__":
    unittest.main()
