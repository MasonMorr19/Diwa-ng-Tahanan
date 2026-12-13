"""Second Tagalog voice (Meta MMS): the text it is given, and its own phone bundles."""
import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "app"))
sys.path.insert(0, str(ROOT / "app" / "tools"))
sys.path.insert(0, str(ROOT / "tools"))


class MmsText(unittest.TestCase):
    def test_doubled_vowels_keep_both_syllables(self):
        from make_audio import mms_text
        # ka-pa-ya-pa-an has five syllables; without the hyphen MMS says four
        self.assertEqual(mms_text("Kapayapaan"), "kapayapa-an")
        self.assertEqual(mms_text("Maaga pa!", set("abcdefghijklmnopqrstuvwxyzñ -")), "ma-aga pa")
        self.assertEqual(mms_text("maalaala"), "ma-ala-ala")

    def test_accents_go_but_enye_stays(self):
        from make_audio import mms_text
        self.assertEqual(mms_text("Mabúhay"), "mabuhay")
        self.assertEqual(mms_text("Señor, saan ka?", set("abcdefghijklmnopqrstuvwxyzñ -'")), "señor sa-an ka")

    def test_already_split_text_is_left_alone(self):
        from make_audio import mms_text
        self.assertEqual(mms_text("pag-ibig"), "pag-ibig")
        self.assertEqual(mms_text("ka-pa-ya-pa-an"), "ka-pa-ya-pa-an")


class SecondVoiceBundles(unittest.TestCase):
    def test_second_voice_gets_its_own_bundles(self):
        import build_phone
        with tempfile.TemporaryDirectory() as t:
            folder, out = Path(t) / "_audio", Path(t) / "out"
            folder.mkdir()
            out.mkdir()
            (folder / "b1.mp3").write_bytes(b"BLESSICA-bahay")
            (folder / "m1.mp3").write_bytes(b"MMS-bahay")
            (folder / "m2.mp3").write_bytes(b"MMS-private")
            (folder / "index.json").write_text(json.dumps({
                "fil-PH-BlessicaNeural": {"bahay": "b1.mp3"},
                "facebook/mms-tts-tgl": {"bahay": "m1.mp3", "lihim na linya": "m2.mp3"},
                "default": "fil-PH-BlessicaNeural"}), encoding="utf-8")
            a = build_phone.pack_audio(out, {"words": [{"tl": "bahay"}], "sentences": [], "loci": []}, folder)
            self.assertEqual(a["voice"], "fil-PH-BlessicaNeural")
            self.assertEqual(a["voices"], ["fil-PH-BlessicaNeural", "facebook/mms-tts-tgl"])
            P = a["voicePacks"]["facebook/mms-tts-tgl"]
            self.assertEqual(P["shards"], ["b-00.mp3"])
            s, off, n = P["map"]["bahay"]
            self.assertEqual((out / "audio" / P["shards"][s]).read_bytes()[off:off + n], b"MMS-bahay")
            self.assertNotIn("lihim na linya", P["map"])   # only text in this copy is packed
            self.assertEqual(a["packs"]["shards"], ["a-00.mp3"])


if __name__ == "__main__":
    unittest.main()
