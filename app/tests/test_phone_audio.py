"""Phone copy: recordings are packed into bundles, each clip comes back byte for byte."""
import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
AUDIO = ROOT / "TAHANAN Vault" / "_audio"


@unittest.skipUnless((AUDIO / "index.json").is_file(), "no recordings in this checkout")
class PhoneAudio(unittest.TestCase):
    def test_bundles_hold_each_clip_exactly(self):
        import build_phone
        idx = json.loads((AUDIO / "index.json").read_text(encoding="utf-8"))
        files = idx[idx["default"]]
        words = [k for k in files if not k.startswith("syl:") and " " not in k][:30]
        d = {"words": [{"tl": w} for w in words], "sentences": [], "loci": []}
        with tempfile.TemporaryDirectory() as t:
            out = Path(t)
            a = build_phone.pack_audio(out, d)
            m = a["packs"]["map"]
            for w in words:
                s, off, n = m[w]
                blob = (out / "audio" / a["packs"]["shards"][s]).read_bytes()[off:off + n]
                self.assertEqual(blob, (AUDIO / files[w]).read_bytes(), w)
            self.assertFalse(any(k not in m for k in words))
            self.assertTrue(all(k in {x for x in m} for k in words))

    def test_only_text_in_this_copy_is_packed(self):
        import build_phone
        with tempfile.TemporaryDirectory() as t:
            a = build_phone.pack_audio(Path(t), {"words": [{"tl": "bahay"}], "sentences": [], "loci": []})
            self.assertLessEqual(len(a["packs"]["map"]), 10)   # the word and its syllables, nothing else


if __name__ == "__main__":
    unittest.main()
