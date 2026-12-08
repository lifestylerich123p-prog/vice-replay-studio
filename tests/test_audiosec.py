"""studio.audiosec: lock parsing, drift detection, evidence-safe cleanup, committed lock files (no venv needed)."""
import json
import unittest
from pathlib import Path
from unittest import mock

from studio import audiosec

ROOT = Path(__file__).resolve().parent.parent


class AudioSecTest(unittest.TestCase):
    def test_parse_freeze_refuses_unpinned(self):
        self.assertEqual(audiosec.parse_freeze("Resemblyzer==0.1.4\nfaster_whisper==1.2.1\n"),
                         {"resemblyzer": ("Resemblyzer", "0.1.4"), "faster-whisper": ("faster_whisper", "1.2.1")})
        with self.assertRaises(ValueError):
            audiosec.parse_freeze("mypkg @ file:///tmp/x\n")

    def test_lock_round_trip_and_drift(self):
        lock = audiosec.parse_lock("# c\nlibrosa==1.0.1 \\\n    --hash=sha256:aa \\\n    --hash=sha256:bb\ntorch==2.15.0\n")
        self.assertEqual(lock, {"librosa": ("1.0.1", ["aa", "bb"]), "torch": ("2.15.0", [])})
        inst = audiosec.parse_freeze("librosa==1.0.1\ntorch==2.16.0\nnumpy==2.0\n")
        d = audiosec.drift(inst, lock)
        self.assertIn("torch: installed 2.16.0, lock 2.15.0", d)
        self.assertTrue(any("numpy" in p and "not in the lock" in p for p in d))
        self.assertEqual(audiosec.drift(audiosec.parse_freeze("librosa==1.0.1\ntorch==2.15.0\n"), lock), [])

    def test_clean_never_removes_evidence(self):
        import tempfile
        with tempfile.TemporaryDirectory() as td:
            lab = Path(td) / "output" / "audiolab"
            (lab / "_work").mkdir(parents=True)
            (lab / "_work" / "tts-1.wav").write_bytes(b"x" * 10)
            (lab / "holdout2").mkdir()
            (lab / "holdout2" / "key.json").write_text("{}")
            with mock.patch.object(audiosec, "LAB", lab), mock.patch.object(audiosec, "ROOT", Path(td)):
                out = audiosec.clean()
                self.assertEqual(out["removed"], ["output/audiolab/_work"])
                self.assertTrue((lab / "holdout2" / "key.json").exists())
                (lab / "_work" / "set").mkdir(parents=True)
                (lab / "_work" / "set" / "review.json").write_text("{}")
                with self.assertRaises(SystemExit):
                    audiosec.clean()

    def test_committed_locks_are_complete(self):
        lock = audiosec.parse_lock((ROOT / "config" / "audio-venv.lock").read_text())
        self.assertGreater(len(lock), 50)
        for name in ("torch", "faster-whisper", "resemblyzer", "audiobox-aesthetics", "setuptools"):
            self.assertIn(name, lock)
            self.assertTrue(lock[name][1], f"{name} has no sha256 in the lock")
        models = json.loads((ROOT / "config" / "audio-models.lock.json").read_text())["models"]
        self.assertEqual(set(models), set(audiosec.MODEL_FILES))
        for m in models.values():
            self.assertRegex(m["sha256"] or "", r"^[0-9a-f]{64}$")

    def test_every_advisory_has_an_accepted_reason(self):
        cfg = json.loads((ROOT / "config" / "audio-director.json").read_text())["security"]
        rep = json.loads((ROOT / "content" / "learn" / "audio-security.json").read_text())
        for v in rep["audit"]["vulnerabilities"]:
            self.assertIn(v["id"], cfg["accepted_risks"])
        self.assertEqual(rep["audit"]["unaccepted"], [])
        self.assertTrue(rep["offline"]["ok"])


if __name__ == "__main__":
    unittest.main()
