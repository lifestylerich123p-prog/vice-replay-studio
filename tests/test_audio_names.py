import json
import unittest
from pathlib import Path

from studio import audio_names

ROOT = Path(__file__).resolve().parent.parent


class AudioNamesTests(unittest.TestCase):
    def test_names_are_unique_and_include_map_labels(self):
        n = audio_names.names()
        self.assertEqual(len(n), len({x.lower() for x in n}))
        labels = {p["at"] for p in json.loads((ROOT / "site" / "map-pins.json").read_text())["pins"]}
        self.assertTrue(labels <= set(n))
        for core in ("Leonida", "Jason", "Lucia", "GTA 6", "Vice City"):
            self.assertIn(core, n)

    def test_voice_follows_channel_config(self):
        cfg = json.loads((ROOT / "config" / "channel.json").read_text())
        self.assertEqual(audio_names.voice_for("en"), cfg["voice"])
        self.assertEqual(audio_names.voice_for("es"), cfg["voice_es"])

    def test_classify_is_a_candidate_not_a_verdict(self):
        self.assertEqual(audio_names.classify("Key Lento", "next stop key lento", True), "ok")
        self.assertEqual(audio_names.classify("Key Lento", "next stop kylento", False), "listen")

    def test_requirements_file_is_consistent(self):
        req = json.loads((ROOT / "content" / "learn" / "audio-requirements.json").read_text())
        cfg = json.loads((ROOT / "config" / "channel.json").read_text())
        self.assertEqual(req["channels"]["vice-replay-en"]["narrator"]["voice"], cfg["voice"])
        self.assertEqual(req["channels"]["vice-replay-es"]["narrator"]["voice"], cfg["voice_es"])
        self.assertEqual(req["shared_standard"]["loudness"]["integrated_lufs"], -14)
        for lang in ("en", "es"):
            self.assertTrue(req["reference_exports"][lang])
            for w in req["pronunciation_watchlist"][lang]:
                self.assertIn("assessment", w)


if __name__ == "__main__":
    unittest.main()
