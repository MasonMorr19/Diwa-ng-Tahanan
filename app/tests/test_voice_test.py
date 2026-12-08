"""The ear-contest page builds with fake engines (real voices need the PC and the internet)."""
import json
import sys
import tempfile
import unittest
import wave
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))
import voice_test as vt  # noqa: E402


def fake(name):
    if name == "broken":
        raise RuntimeError("no such voice")

    def say(text, stem):
        p = stem.with_suffix(".wav")
        with wave.open(str(p), "wb") as wf:
            wf.setnchannels(1); wf.setsampwidth(2); wf.setframerate(8000); wf.writeframes(b"\0\0" * 800)
        return p
    return say


class VoiceTest(unittest.TestCase):
    def test_blind_page(self):
        with tempfile.TemporaryDirectory() as d:
            vt.OUT, vt.make_engine = Path(d), fake
            vt.main(["--only", "one,two,broken"])
            data = json.loads((Path(d) / "clips.json").read_text(encoding="utf-8"))
            self.assertEqual(data["engines"], ["one", "two"])
            self.assertEqual(data["skipped"][0]["engine"], "broken")
            self.assertEqual(len(data["clips"]), 2 * len(vt.LINES))
            for i in range(len(vt.LINES)):          # each line: every engine once, orders 0..n-1
                self.assertEqual(sorted(c["order"] for c in data["clips"] if c["line"] == i), [0, 1])
            page = (Path(d) / "voices.html").read_text(encoding="utf-8")
            self.assertNotIn("__DATA__", page)
            self.assertNotIn('"engine": "one"', page.split("<script>")[0])  # names only inside data, never in the visible markup

    def test_word_score(self):
        self.assertEqual(vt.word_score("Saan ka pupunta?", "saan ka pupunta"), (3, 3))
        self.assertEqual(vt.word_score("Mahal kita.", "mahal ko"), (1, 2))


if __name__ == "__main__":
    unittest.main()
