"""Blessica everywhere: every text the app puts behind a 🔈 button is on the recording list,
and a long text can be played sentence by sentence from recorded pieces."""
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tools"))
import make_audio  # noqa: E402
import tahanan_codes as codes  # noqa: E402

DATA = ROOT / "data" / "app_data.json"


@unittest.skipUnless(DATA.exists(), "build the app data first")
class VoiceEverywhere(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads(DATA.read_text(encoding="utf-8"))
        cls.keys = {k for _, _, k in make_audio.texts(cls.data)}

    def said(self, t):
        return codes.audio_key(t.replace("🌹", "")) in self.keys

    def test_every_tl_field_is_recorded(self):
        missing = []

        def walk(o):
            if isinstance(o, dict):
                for k, v in o.items():
                    if k in make_audio.SAY_KEYS and isinstance(v, str) and v.strip() and len(v) <= 400 and not self.said(v):
                        missing.append(v)
                    elif k != "audio":
                        walk(v)
            elif isinstance(o, list):
                for x in o:
                    walk(x)
        walk(self.data)
        self.assertEqual(missing[:5], [])

    def test_rooms_beyond_tinig_are_covered(self):
        for path in (("gulong", "scenes"), ("tree", "year")):
            items = self.data
            for p in path:
                items = items.get(p, {}) if isinstance(items, dict) else {}
            for x in items if isinstance(items, list) else []:
                if isinstance(x, dict) and x.get("tl"):
                    self.assertTrue(self.said(x["tl"]), x["tl"])

    def test_long_text_splits_into_recorded_pieces(self):
        found = make_audio.sweep({"x": [{"tl": "Magandang umaga. Kumain ka na ba? Oo — salamat."}]})
        for piece in ("Magandang umaga.", "Kumain ka na ba?", "Oo", "salamat."):
            self.assertIn(piece, found)


if __name__ == "__main__":
    unittest.main()
