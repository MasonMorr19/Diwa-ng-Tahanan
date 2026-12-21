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


class CousinBeats(unittest.TestCase):
    """The beat rule copies the hand-written spellings from the review page."""
    def test_hand_spellings(self):
        import cousin_beats as cb
        for word, want in [("abaga", "ah-ba-ga"), ("adlaw", "ad-law"), ("amahan", "ah-mah-han"),
                           ("amping", "ahm-ping"), ("baba", "bah-bah"), ("babaye", "bah-bah-ye"),
                           ("bag-o", "bah-go"), ("bagag nawong", "bah-gag nah-wong"), ("baha", "bah-ha")]:
            self.assertEqual(cb.beats(word), want, word)

    def test_one_beat_and_ng(self):
        import cousin_beats as cb
        self.assertEqual(cb.beats("ug"), "ug")
        self.assertEqual(cb.beats("hangin"), "hah-ngin")      # ng is one sound
        self.assertEqual(cb.beats("bitoon"), "bi-to-on")
        self.assertEqual(cb.beats("bagiu / bagyu"), "bah-gi-u / bag-yu")

    def test_fill_keeps_hand_rows_and_is_idempotent(self):
        import cousin_beats as cb
        data = {"regional": [{"lang": "Waray", "word": "tiil"}, {"lang": "Waray", "word": "balay"}]}
        with tempfile.TemporaryDirectory() as d:
            Path(d, "say_as.tsv").write_text("Waray\ttiil\tti-il\n", encoding="utf-8")
            cb.fill(Path(d), data)
            first = Path(d, "say_as.tsv").read_text(encoding="utf-8")
            cb.fill(Path(d), data)
            self.assertEqual(first, Path(d, "say_as.tsv").read_text(encoding="utf-8"))
        self.assertEqual(first, "Waray\ttiil\tti-il\nWaray\tbalay\tbah-lay\n")


class ListeningCheck(unittest.TestCase):
    """The speech recogniser's transcript picks the clearest take; a lost ending must be flagged."""
    def test_whole_word_scores_full(self):
        self.assertEqual(make_audio.heard_score("dahon", "dahon"), 1.0)

    def test_cut_off_ending_is_unclear(self):
        self.assertLess(make_audio.heard_score("dahon", "daho"), make_audio.UNCLEAR)
        self.assertLess(make_audio.heard_score("abaga", "abag"), make_audio.UNCLEAR)

    def test_fit_score(self):
        self.assertEqual(make_audio.fit_score(3.0, 3.0, 4), 1.0)     # the word is the best guess
        self.assertEqual(make_audio.fit_score(2.0, 3.0, 4), 1.0)     # never above 1
        self.assertLess(make_audio.fit_score(9.0, 3.0, 4), make_audio.UNCLEAR)   # far less likely
        self.assertGreater(make_audio.fit_score(3.16, 3.0, 4), make_audio.GOOD_ENOUGH)

    def test_red_search_starts_with_the_old_takes(self):
        first = [(s, e) for s, e, _ in make_audio.RED_TAKES[:12]]
        for take in make_audio.COUSIN_TAKES:
            self.assertIn(take, first)
        self.assertEqual(len(make_audio.RED_TAKES), 24)

    def test_checks_keep_other_languages(self):
        with tempfile.TemporaryDirectory() as d:
            make_audio.write_checks(Path(d), "Waray", {"amay": ("amay", 1.0, "0")})
            make_audio.write_checks(Path(d), "Bisaya", {"dahon": ("daho", 0.6, "1-")})
            got = make_audio.read_checks(Path(d))
        self.assertEqual(got, {("Waray", "amay"): ("amay", 1.0), ("Bisaya", "dahon"): ("daho", 0.6)})


class StressMarks(unittest.TestCase):
    """Stress read from dictionary marks, put on our spelling, and used for the beats of a redo."""
    def setUp(self):
        sys.path.insert(0, str(ROOT.parent / "tools" / "rehiyon"))
        import make_stress
        self.ms = make_stress

    def test_reads_the_filipino_marks(self):
        self.assertEqual(self.ms.stress_of("dáhon"), (1, False))
        self.assertEqual(self.ms.stress_of("kamót"), (0, False))
        self.assertEqual(self.ms.stress_of("banà"), (1, True))
        self.assertEqual(self.ms.stress_of("dugóʔ"), (0, True))
        self.assertIsNone(self.ms.stress_of("dahon"))

    def test_marks_our_spelling(self):
        self.assertEqual(self.ms.mark("dahon", 1, False), "dáhon")
        self.assertEqual(self.ms.mark("bana", 1, True), "banà")
        self.assertEqual(self.ms.mark("dugo", 0, True), "dugô")

    def test_add_to_redo_keeps_marked_words(self):
        import cousin_beats as cb
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "redo.txt"
            p.write_text("Bisaya\tdahon\n", encoding="utf-8")
            self.assertEqual(cb.add_to_redo(p, [("Bisaya", "dahon", "x", "y"), ("Waray", "asawa", "x", "y")]), 1)
            self.assertEqual(p.read_text(encoding="utf-8"), "Bisaya\tdahon\nWaray\tasawa\n")

    def test_stress_moves_the_length(self):
        import cousin_beats as cb
        self.assertEqual(cb.stress_beats("asawa", cb.stress_of_marked("asáwa")), "a-sah-wa")
        self.assertEqual(cb.stress_beats("dahon", cb.stress_of_marked("dáhon")), "dah-hon")




class OtherWays(unittest.TestCase):
    def test_ways_read_and_winner_saved(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d)
            (p / "ways.tsv").write_text("Bisaya\tbato\tbato|ba-to\nWaray\tug\tug\n", encoding="utf-8")
            (p / "say_as.tsv").write_text("# head\nBisaya\tbato\tbah-to\nWaray\tbato\tbah-to\n", encoding="utf-8")
            k = codes.audio_key("bato")
            self.assertEqual(make_audio.read_ways(p / "ways.tsv", "Bisaya"), {k: ["bato", "ba-to"]})
            make_audio.save_ways(p, "Bisaya", {k: ("bato", "ba-to")})
            self.assertEqual((p / "say_as.tsv").read_text(encoding="utf-8"), "# head\nBisaya\tbato\tba-to\nWaray\tbato\tbah-to\n")


if __name__ == "__main__":
    unittest.main()
