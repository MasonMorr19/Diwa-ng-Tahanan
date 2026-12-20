"""The connection keeper: auto links (words-inside, same-form, tl-uses) and hand bridges
(tulay) must survive a generator rebuild, and adding them twice must change nothing."""
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
from auto_lines import keep_auto, put_line  # noqa: E402
import hidden_links  # noqa: E402

NOTE = "# dila\n\n## Relations\n\n- hub:: [[Sawikain]]\n\n## My palace\n\nplaced-at::\n"


class AutoLines(unittest.TestCase):
    def test_put_line_goes_at_end_of_relations_and_is_idempotent(self):
        once = put_line(NOTE, "- words-inside:: [[dila]] · auto")
        self.assertIn("- hub:: [[Sawikain]]\n- words-inside:: [[dila]] · auto\n\n## My palace", once)
        self.assertEqual(put_line(once, "- words-inside:: [[dila]] · auto"), once)

    def test_put_line_with_nothing_removes_old_auto_lines(self):
        once = put_line(NOTE, "- same-form:: [[gubat]] · x")
        self.assertEqual(put_line(once, None), NOTE)

    def test_generator_rebuild_keeps_auto_and_tulay_lines(self):
        old = put_line(NOTE, "- tulay:: [[tao po]] · why\n- tl-uses:: [[Bugtong - X]] · y")
        rebuilt = keep_auto(old, NOTE)  # the generator writes the plain note again
        self.assertIn("- tulay:: [[tao po]] · why", rebuilt)
        self.assertIn("- tl-uses:: [[Bugtong - X]] · y", rebuilt)
        self.assertEqual(keep_auto(rebuilt, NOTE), rebuilt)

    def test_homographs_are_never_auto_linked(self):
        for w in ("tayo", "puno", "daan", "talon", "gabi", "bago"):
            self.assertIn(w, hidden_links.HOMOGRAPHS)


class VaultIsUpToDate(unittest.TestCase):
    def test_check_passes_on_the_vault(self):
        self.assertEqual(hidden_links.main(["--check"]), 0)


if __name__ == "__main__":
    unittest.main()
