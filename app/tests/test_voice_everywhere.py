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

    def test_balagtasan_verse_is_recorded(self):
        """Every line of every debate (both poets and the lakandiwa) is on the list, and
        --only balagtasan gives exactly those lines (Angelo's duet part)."""
        notes = [n for n in self.data["collections"].get("balagtasan", []) if n.get("type") == "balagtasan"]
        self.assertTrue(notes)
        lines = [m.group(1) for n in notes for ln in n["md"].split("\n") if (m := make_audio.VERSE.match(ln))]
        self.assertGreaterEqual(len(lines), 100)
        for t in lines:
            self.assertTrue(self.said(t), t)
        only = {k for _, _, k in make_audio.texts(self.data, {"balagtasan"})}
        self.assertEqual(only, {codes.audio_key(t.replace("🌹", "").strip()) for t in lines})

    def test_cousin_languages_stay_out_of_the_tagalog_voice(self):
        self.assertFalse(make_audio.verse({"collections": {"pinsan": [{"md": "- *Maayong buntag* · good morning"}]}}))

    def test_long_text_splits_into_recorded_pieces(self):
        found = make_audio.sweep({"x": [{"tl": "Magandang umaga. Kumain ka na ba? Oo — salamat."}]})
        for piece in ("Magandang umaga.", "Kumain ka na ba?", "Oo", "salamat."):
            self.assertIn(piece, found)


if __name__ == "__main__":
    unittest.main()


@unittest.skipUnless(DATA.exists(), "build the app data first")
def test_cousin_voices_read_only_their_own_words():
    d = json.loads(DATA.read_text(encoding="utf-8"))
    for v, lang in make_audio.COUSINS.items():
        words = make_audio.cousin_texts(d, lang)
        assert len(words) >= 50, (lang, len(words))
        mine = {r["word"] for r in d["regional"] if r["lang"] == lang}
        assert {t for _, t, _ in words} <= mine
        assert make_audio.VOICES[v].startswith("facebook/mms-tts-")
