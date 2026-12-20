"""Unit tests for the app's own rules: syllables, Major System, Baybayin and the vault build.

    python -m unittest discover app/tests
"""
import json
import sys
import tempfile
import unittest
from pathlib import Path

APP = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(APP))
import build_data  # noqa: E402
import tahanan_codes as codes  # noqa: E402

VAULT = APP.parent / "TAHANAN Vault"


class Syllables(unittest.TestCase):
    def test_doubled_vowels_stay_apart(self):
        self.assertEqual(codes.syllables("ala"), ["a", "la"])
        self.assertEqual(codes.syllables("aala"), ["a", "a", "la"])
        self.assertEqual(codes.syllables("maalaala"), ["ma", "a", "la", "a", "la"])

    def test_consonant_clusters_and_ng(self):
        self.assertEqual(codes.syllables("bundok"), ["bun", "dok"])
        self.assertEqual(codes.syllables("ngayon"), ["nga", "yon"])
        self.assertEqual(codes.syllables("mangga"), ["mang", "ga"])
        self.assertEqual(codes.syllables("trabaho"), ["tra", "ba", "ho"])

    def test_hyphen_is_a_glottal_break(self):
        self.assertEqual(codes.syllables("pag-ibig"), ["pag", "i", "big"])


class Codes(unittest.TestCase):
    def test_rose_is_forty_in_both_systems(self):
        self.assertEqual(codes.major_tl("Rose"), "40")
        self.assertEqual(codes.major_en("Rose"), "40")

    def test_known_values(self):
        self.assertEqual(codes.major_tl("kapayapaan"), "7992")
        self.assertEqual(codes.major_tl("Pasig"), "907")

    def test_baybayin(self):
        self.assertEqual(codes.baybayin("Rose"), "ᜍᜓᜐ᜔")
        self.assertEqual(codes.baybayin("kapayapaan"), "ᜃᜉᜌᜉᜀᜈ᜔")

    def test_audio_key_is_stable(self):
        self.assertEqual(codes.audio_key("  Kumain   na Ako. "), "kumain na ako.")
        self.assertEqual(codes.audio_file("x"), codes.audio_file("x"))


class Inline(unittest.TestCase):
    def test_aliased_links_and_escaping(self):
        h = build_data.inline_html("[[Kahit kailan|Kahit kailan, nandito lang ako.]] & *ikaw* `code`")
        self.assertIn('data-note="Kahit kailan"', h)
        self.assertIn(">Kahit kailan, nandito lang ako.</a>", h)
        self.assertIn("&amp;", h)
        self.assertIn("<em>ikaw</em>", h)
        self.assertIn("<code>code</code>", h)


class ExerciseChecks(unittest.TestCase):
    def test_reads_blanks_and_key(self):
        part = "Choose one.\n\n1. Nagluto ___ Rose ___ adobo.\n2. Tumulong si Rose. → T___ ni Rose ang kapitbahay.\n3. malaki → ___ parol"
        key = "**A**\n1. si, ng\n2. **Tinulungan** ni Rose ang kapitbahay.\n3. malalaking parol\n\n**B**\n1. x"
        c = build_data.exercise_checks("A · Fill", part, key)
        self.assertEqual([x["answers"] for x in c], [[["si"], ["ng"]], [["Tinulungan", "inulungan"]], [["malalaking parol", "malalaking"]]])

    def test_one_line_keys_and_meanings(self):
        self.assertEqual(build_data.numbered_items("1. na 2. pa 3. lang"), {1: "na", 2: "pa", 3: "lang"})
        ans, _ = build_data.blank_answers("hanapbuhay, livelihood", 1)
        self.assertIn("hanapbuhay", ans[0])
        self.assertEqual(build_data.blank_answers("si, ng", 3)[0], None)  # wrong count: not marked, never guessed


class Tables(unittest.TestCase):
    def test_pipe_inside_a_link_does_not_split_the_cell(self):
        row = "| [[maayong buntag (Bis)|maayong buntag]] | *magandang umaga* | good morning |"
        self.assertEqual(build_data.split_row(row), ["[[maayong buntag (Bis)|maayong buntag]]", "*magandang umaga*", "good morning"])
        self.assertEqual(build_data.split_row(r"| [[a\|b]] | x |"), ["[[a|b]]", "x"])
        self.assertEqual(build_data.split_row("| a | b |"), ["a", "b"])


@unittest.skipUnless(VAULT.is_dir(), "vault not present")
class VaultBuild(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = build_data.build(VAULT)

    def test_word_syllables_are_only_syllables(self):
        # "ga·a·no (keep the two a's apart)" once recorded the bracket note as a syllable clip
        for w in self.data["words"]:
            for y in w.get("syllables") or []:
                self.assertRegex(y, r"^[^\s()]+$", w["tl"])

    def test_every_room_has_data(self):
        d = self.data
        for key in ("loci", "sentences", "exercises", "grammar", "words", "phrases", "study", "regional", "major"):
            self.assertTrue(d.get(key), f"{key} is empty")
        self.assertGreaterEqual(len(d["loci"]), 26)  # 13 + 4 + 5 California + Saint Malo + Hawaii + Juneau + Washington DC
        away = [L["name"] for L in d["loci"] if L["geo"]["country"] == "USA"]
        for n in ("Morro Bay", "Stockton", "San Francisco", "Delano", "Los Angeles", "Saint Malo", "Hawaii", "Juneau", "Washington DC"):
            self.assertIn(n, away)
        for L in d["loci"]:
            self.assertEqual(len(L["stations"]), 7, L["name"])
            self.assertTrue(all(st["item"] for st in L["stations"]), L["name"])
            self.assertIsNotNone(L["geo"]["lat"], L["name"])
        self.assertEqual(d["rose"]["home"], "Pasig")

    def test_tree_for_the_puno_room(self):
        t = self.data["tree"]
        self.assertIsNotNone(t, "TAHANAN Vault/_data/puno/tree.json is missing: run tools/tree/grow.py")
        self.assertEqual(len(t["branches"]), 34)
        self.assertEqual(sum(len(b["twigs"]) for b in t["branches"]), 97)
        names = {w["name"] for w in self.data["words"]}
        for b in t["branches"]:
            for tw in b["twigs"]:
                for w in tw["words"]:
                    self.assertIn(w, names, f"tree leaf {w} has no word note")
        months = sorted(m for x in t["seasons"] for m in x["months"])
        self.assertEqual(months, list(range(1, 13)), "every month has exactly one season")
        self.assertGreaterEqual(len(t["year"]), 15)
        riddles = [f for b in t["branches"] for tw in b["twigs"] for f in tw["fruit"] if f["kind"] == "bugtong"]
        self.assertGreaterEqual(len(riddles), 46)
        self.assertTrue(all(f.get("tl") for f in riddles), "every bugtong fruit carries its riddle line")
        verses = [f for b in t["branches"] for tw in b["twigs"] for f in tw["fruit"] if f["kind"] == "tula"]
        self.assertGreaterEqual(len(verses), 9)
        talk = [f for b in t["branches"] for tw in b["twigs"] for f in tw["fruit"] if f["kind"] == "usapan"]
        self.assertEqual(len(talk), 6, "six usapan sets hang on the tree")
        cousins = [f for b in t["branches"] for tw in b["twigs"] for f in tw["fruit"] if f["kind"] == "pinsan"]
        self.assertGreaterEqual(len(cousins), 1)
        self.assertTrue(all(f.get("tl") for f in cousins))
        vault = APP.parent / "TAHANAN Vault"
        for sub in ("bugtong", "tula", "pinsan"):
            for f in (vault / sub).glob("*.md"):
                txt = f.read_text(encoding="utf-8")
                if "Old spelling" in txt:
                    self.assertIn("> [!old]- Old spelling", txt, f"{f.name}: old spelling must sit in a closed fold")
        self.assertNotIn("| 1905 spelling | Tagalog", (vault / "pinsan" / "Pinsan - Ang lawas.md").read_text(encoding="utf-8"))

    def test_gulong_wheel_for_the_seventh_module(self):
        g = self.data["gulong"]
        self.assertIsNotNone(g, "TAHANAN Vault/_data/gulong/gulong.json is missing: run tools/gulong/make_gulong.py")
        syls = [l["syl"] for l in g["letters"]]
        self.assertEqual(len(syls), len(set(syls)))
        self.assertEqual(g["rose"]["peg"], "40")
        words = {w["name"] for w in self.data["words"]}
        self.assertEqual([r["syl"] for r in g["rose"]["wheel"]], syls, "one Rose word per letter, in ring order")
        for r in g["rose"]["wheel"]:
            self.assertIn(r["word"], words)
            self.assertIn("Rose", r["tl"])
        digits = {l["syl"]: l["digit"] for l in g["letters"]}
        self.assertEqual(digits["ra"] + digits["sa"], "40", "Rose's two letters spell her peg")
        lad = [r["tl"] for r in g["ladder"]]
        self.assertEqual(len(lad), 8)
        self.assertEqual((lad[0], lad[-1]), ("pakikitungo", "pakikiisa"), "civility at the bottom, oneness at the top")
        self.assertIn("Rose", g["ladder"][-1]["say"])
        self.assertEqual(len(g["gates"]), 3)
        for sc in g["scenes"]:
            self.assertEqual(len(sc["pass"]), 3)
            if not all(sc["pass"]):
                self.assertTrue(sc["why"], "a scene that stops at a gate says why: " + sc["tl"])
        for sc in g["scenes"]:
            if sc["better"]:
                self.assertTrue(sc["better_en"], "better line needs English for the drill: " + sc["better"])
        self.assertTrue((VAULT / "gulong" / "Gulong ni Rose.svg").exists())
        keys = [r["key"] for r in g["relations"]]
        self.assertEqual(keys[0], "kasalungat")
        for r in g["relations"]:
            self.assertIn("{w}", r["q"])
            self.assertTrue(any(k in w["relations"] for w in self.data["words"] for k in r["keys"]), r["key"])

    def test_public_phone_copy_drops_our_own_day(self):
        sys.path.insert(0, str(APP.parent / "tools"))
        import build_phone
        t = ("Our own rhythm sits on top: a monthsary on the 1st of every month, counted from **Agosto 1**.\n"
             "| Agosto | 1 | **Araw natin** | the day |\n- monthsary:: generator\n")
        out = build_phone.scrub_private(t)
        for bad in ("Araw natin", "monthsary", "Agosto 1"):
            self.assertNotIn(bad, out)

    def test_public_phone_copy_drops_roses_home_church(self):
        sys.path.insert(0, str(APP.parent / "tools"))
        import build_phone
        shrine = next(p for p in self.data["pook"] if p["name"] == "Santa Rosa I (Marilao)")
        self.assertEqual(shrine["parent_station"], 21)
        self.assertIn("home church", shrine["html"])  # the private copy keeps it
        out = build_phone.scrub_private(shrine["html"])
        self.assertNotIn("home church", out)
        self.assertIn("Divine Mercy", out)  # the public facts stay

    def test_pook_have_three_rooms_inside_a_locus(self):
        d = self.data
        names = {L["name"] for L in d["loci"]}
        self.assertGreaterEqual(len(d["pook"]), 34)
        for p in d["pook"]:
            self.assertIn(p["locus"], names, p["name"])
            self.assertEqual(len(p["rooms"]), 3, p["name"])
            self.assertTrue(all(r["item"] and r["tl"] and r["en"] for r in p["rooms"]), p["name"])
            self.assertTrue(p["nasa_tl"].startswith("Nasa "), p["name"])
            self.assertIsNotNone(p["geo"]["lat"], p["name"])

    def test_learn_more_links_and_barangay_outlines(self):
        d = self.data
        learn = d["learn"]
        for L in d["loci"]:
            self.assertTrue(learn.get(L["name"]), L["name"])
        self.assertTrue(all(x["u"].startswith("https://") for v in learn.values() for x in v))
        self.assertTrue(any("lawphil.net" in x["u"] for x in learn.get("Usapang pangkapayapaan", [])))
        self.assertTrue(all(p.get("html") for p in d["pook"]))
        js = (build_data.HERE / "web" / "map" / "ph-barangays.js").read_text(encoding="utf-8")
        self.assertTrue(js.lstrip().startswith("/*") and "window.DIWA_BRGY" in js)
        codes = [p["psgc"] for p in d["pook"] if p["psgc"]]
        found = [c for c in codes if '"p":"%s"' % c in js]
        self.assertGreaterEqual(len(found), len(codes) - 2, set(codes) - set(found))
        self.assertIn('class="ext"', build_data.inline_html("see [KWF](https://kwfdiksiyonaryo.ph/)"))

    def test_drill_cards_have_no_link_brackets(self):
        bad = [s["tl"] for s in self.data["sentences"] if "[[" in s["tl"] + s["en"] or "]]" in s["tl"] + s["en"]]
        self.assertEqual(bad, [], "table cells were split inside a [[link|alias]]")

    def test_bank_sentences_are_tagged(self):
        S = self.data["sentences"]
        self.assertTrue(all(s["level"] in (1, 2, 3, "1", "2", "3") for s in S), "every sentence has a level")
        af = [s for s in S if s["source"].endswith("Bank - actor-focus.md")]
        self.assertTrue(af and all("actor-focus" in s["rules"] for s in af), "bank rows carry the bank's grammar rule")
        self.assertTrue(any(s["words"] for s in af), "bank rows keep their vault-word links")
        placed = [s for s in S if "locus" in s.get("auto", [])]
        self.assertGreater(len(placed), 150)
        self.assertFalse([s["tl"] for s in S if build_data.CRUDE.search(s["tl"])])

    def test_level_by_length(self):
        self.assertEqual(build_data.level_by_length("Kumain ako."), 1)
        self.assertEqual(build_data.level_by_length("Pumunta ako sa palengke kahapon kasama si Rose."), 2)
        self.assertEqual(build_data.level_by_length("Pumunta ka na ba sa trabaho sa Linggo kasama ang mga kaibigan mo?"), 3)

    def test_rose_check_has_no_loose_notes(self):
        rc = self.data["rose_check"]
        self.assertEqual(rc["score"]["tied"], rc["score"]["total"], [e["note"] for e in rc["loose"]])

    def test_stations_are_plain_text(self):
        for L in self.data["loci"]:
            for st in L["stations"]:
                for k in ("item", "sentence"):
                    self.assertNotIn("[[", st.get(k, ""), f"{L['name']} {st['roman']} {k}")

    def test_written_files_load_in_the_browser_shape(self):
        with tempfile.TemporaryDirectory() as out:
            build_data.main(["--vault", str(VAULT), "--out", out, "--quiet"])
            js = (Path(out) / "app_data.js").read_text(encoding="utf-8")
            self.assertTrue(js.startswith("window.TAHANAN_DATA = "))
            json.loads(js[len("window.TAHANAN_DATA = "):].rstrip().rstrip(";"))


if __name__ == "__main__":
    unittest.main()
