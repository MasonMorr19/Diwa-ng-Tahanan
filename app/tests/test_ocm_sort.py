"""The OCM sorter's plumbing works with a fake meaning model (the real one, LaBSE, runs on the PC)."""
import hashlib
import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(ROOT / "tools" / "tree"))
import ocm_sort  # noqa: E402


def fake_encode(texts):
    """Bag of words hashed into 64 numbers: similar words give similar vectors."""
    out = []
    for t in texts:
        v = [0.0] * 64
        for w in t.lower().replace("—", " ").split():
            v[int(hashlib.md5(w.strip(".,()").encode()).hexdigest(), 16) % 64] += 1
        out.append(v)
    return out


class OcmSort(unittest.TestCase):
    def test_sorts_and_writes_note(self):
        data = {"tree": {"branches": [{"twigs": [{"code": "01.1", "words": ["kamay"]}, {"code": "03.1", "words": ["nanay"]}]}]},
                "words": [{"name": "kamay", "tl": "kamay", "en": "hand"}, {"name": "nanay", "tl": "nanay", "en": "hand"}],
                "sentences": [{"tl": "Mahal ko ang nanay ko.", "en": "I love my mother."},
                              {"tl": "Mahal ko ang nanay ko!", "en": "I love my mother."}]}
        res = ocm_sort.sort(data, fake_encode, low=0.0, twin=0.9)
        self.assertEqual(len(res["sentences"]), 2)
        self.assertEqual(len(res["twins"]), 1)
        self.assertIn(res["sentences"][0]["top"][0]["twig"], res["twigs"])
        text = ocm_sort.note(res)
        self.assertIn("Machine suggestions", text)
        self.assertIn("[[Tagalog Tree]]", text)


if __name__ == "__main__":
    unittest.main()
