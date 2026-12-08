"""Pronunciation coach: the local server hears a recording, deletes it, and talks only to the app."""
import json
import os
import sys
import threading
import unittest
import urllib.error
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import coach  # noqa: E402


class Coach(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.paths = []

        def hear(path):
            cls.paths.append(path)
            assert Path(path).read_bytes() == b"fake-audio"
            return {"heard": "magandang umaga", "words": [{"w": "magandang", "p": 0.9}, {"w": "umaga", "p": 0.3}]}
        cls.srv = coach.build(["--port", "0"], hear=hear)
        cls.url = f"http://127.0.0.1:{cls.srv.server_address[1]}"
        threading.Thread(target=cls.srv.serve_forever, daemon=True).start()

    @classmethod
    def tearDownClass(cls):
        cls.srv.shutdown()

    def post(self, body, origin="null"):
        req = urllib.request.Request(self.url + "/hear", data=body, method="POST", headers={"Origin": origin})
        return urllib.request.urlopen(req)

    def test_ping(self):
        with urllib.request.urlopen(self.url + "/ping") as r:
            self.assertTrue(json.load(r)["ok"])

    def test_hears_and_deletes_the_recording(self):
        with self.post(b"fake-audio") as r:
            j = json.load(r)
            self.assertEqual(r.headers["Access-Control-Allow-Origin"], "null")
        self.assertEqual(j["heard"], "magandang umaga")
        self.assertEqual(j["words"][1]["p"], 0.3)
        self.assertFalse(os.path.exists(self.paths[-1]))

    def test_websites_are_refused(self):
        with self.assertRaises(urllib.error.HTTPError) as e:
            self.post(b"fake-audio", origin="https://example.com")
        self.assertEqual(e.exception.code, 403)

    def test_empty_recording_is_refused(self):
        with self.assertRaises(urllib.error.HTTPError) as e:
            self.post(b"")
        self.assertEqual(e.exception.code, 400)


if __name__ == "__main__":
    unittest.main()
