"""Checks for the monthsary generator: dates, Tagalog ordinals, privacy, vault links, repeatability.

python3 -m unittest discover -v tools/monthsary
"""
import datetime as dt
import os
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import calendar_ph as cal  # noqa: E402
import content  # noqa: E402
import monthsary  # noqa: E402

SINCE = dt.date(2026, 8, 1)


def note_names(vault):
    names = set()
    for root, _, files in os.walk(vault):
        names.update(f[:-3] for f in files if f.endswith(".md"))
    return names


class Dates(unittest.TestCase):
    def test_moving_feasts_2027(self):
        # Checked against Proclamation 1427 (2027) and timeanddate.com.
        self.assertEqual(cal.easter(2027), dt.date(2027, 3, 28))
        self.assertEqual(cal.last_monday(2027, 8), dt.date(2027, 8, 30))
        self.assertEqual(cal.sacred_heart(2027), dt.date(2027, 6, 4))
        self.assertEqual(cal.first_friday(2027, 1), dt.date(2027, 1, 1))

    def test_easter_other_years(self):
        self.assertEqual(cal.easter(2026), dt.date(2026, 4, 5))
        self.assertEqual(cal.easter(2028), dt.date(2028, 4, 16))

    def test_fixed_days(self):
        days = {(e["date"].month, e["date"].day): e["tl"] for e in cal.events(2027)}
        self.assertEqual(days[(11, 30)], "Araw ni Bonifacio")
        self.assertEqual(days[(12, 30)], "Araw ni Rizal")
        self.assertEqual(days[(8, 1)], "Araw natin")

    def test_count(self):
        self.assertEqual(cal.months_between(SINCE, dt.date(2027, 1, 1)), 5)
        self.assertEqual(cal.months_between(SINCE, dt.date(2027, 8, 1)), 12)


class Words(unittest.TestCase):
    def test_ordinals(self):
        self.assertEqual(content.ordinal_tl(1, "taon"), "unang taon")
        self.assertEqual(content.ordinal_tl(5, "buwan"), "ikalimang buwan")
        self.assertEqual(content.ordinal_tl(4, "buwan"), "ikaapat na buwan")
        self.assertEqual(content.ordinal_tl(30, "buwan"), "ika-30 na buwan")

    def test_rose_in_baybayin_uses_da_ra(self):
        self.assertEqual(content.bay("Rose"), "ᜇᜓᜐ᜔")


class Tiles(unittest.TestCase):
    def test_every_month_for_two_years(self):
        names = note_names(monthsary.VAULT)
        for k in range(1, 25):
            day = dt.date(SINCE.year + (SINCE.month - 1 + k) // 12, (SINCE.month - 1 + k) % 12 + 1, 1)
            tiles = content.tiles(day, SINCE, monthsary.VAULT)
            self.assertLessEqual(len(tiles), 20, day)
            self.assertGreaterEqual(len(tiles), 12, day)
            for t in tiles:
                self.assertIn("Rose", t["rose"][0] + t["title"], f"{day} tile {t['n']} does not lead back to Rose")
                for v in t["vault"]:
                    self.assertIn(v, names, f"tile {t['n']} names a missing vault note: {v}")
            self.assertIn("kapayapaan", tiles[-1]["note"], "the last tile must end on peace")

    def test_anniversary_cover(self):
        tiles = content.tiles(dt.date(2027, 8, 1), SINCE, monthsary.VAULT)
        self.assertEqual(tiles[0]["title"], "Maligayang unang taon natin, Rose!")

    def test_build_is_repeatable_and_private(self):
        with tempfile.TemporaryDirectory() as a, tempfile.TemporaryDirectory() as b:
            monthsary.build(dt.date(2027, 1, 1), SINCE, a)
            monthsary.build(dt.date(2027, 1, 1), SINCE, b)
            for f in ("tiles.html", "caption.txt", "review.md"):
                with open(os.path.join(a, f), encoding="utf-8") as x, open(os.path.join(b, f), encoding="utf-8") as y:
                    self.assertEqual(x.read(), y.read(), f)

    def test_clean_hides_marks(self):
        with tempfile.TemporaryDirectory() as a:
            monthsary.build(dt.date(2027, 1, 1), SINCE, a, clean=True)
            with open(os.path.join(a, "caption.txt"), encoding="utf-8") as fh:
                self.assertNotIn(content.W.strip(), fh.read())


if __name__ == "__main__":
    unittest.main()
