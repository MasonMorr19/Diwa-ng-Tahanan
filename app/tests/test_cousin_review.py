"""Proofreading the cousin voices: the review page's say_as.tsv is read back with the same
keys the app uses, so a respelled word is still filed under its own clip name."""
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import make_audio  # noqa: E402
import tahanan_codes as codes  # noqa: E402


class CousinReview(unittest.TestCase):
    def test_say_as_keys_match_clip_keys(self):
        with tempfile.TemporaryDirectory() as d:
            Path(d, "say_as.tsv").write_text("# lang\tword\tsay it as\nWaray\ttiil\tti-il\nBisaya\tbulak\t\n",
                                             encoding="utf-8")
            got = make_audio.read_say_as(Path(d))
        self.assertEqual(got, {("Waray", codes.audio_key("tiil")): "ti-il"})

    def test_no_file_means_no_respellings(self):
        with tempfile.TemporaryDirectory() as d:
            self.assertEqual(make_audio.read_say_as(Path(d)), {})


if __name__ == "__main__":
    unittest.main()
