"""Owner Dec 1 (Autopilot #11): atomic writes for the gate/registries/queue and one emergency stop that every posting
path honours (gate uploads, our comments, Instagram)."""
import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from studio import approvals, comments, safety


class Atomic(unittest.TestCase):
    def test_write_json_replaces_whole_file_and_leaves_no_temp(self):
        d = Path(tempfile.mkdtemp())
        p = d / "x.json"
        p.write_text('{"old": true}')
        safety.write_json(p, {"new": [1, 2]})
        self.assertEqual(json.loads(p.read_text()), {"new": [1, 2]})
        self.assertEqual([f for f in os.listdir(d) if f.endswith(".tmp")], [])

    def test_failed_write_keeps_the_old_file(self):
        d = Path(tempfile.mkdtemp())
        p = d / "x.json"
        p.write_text('{"old": true}')
        with self.assertRaises(TypeError):
            safety.write_json(p, {"bad": object()})
        self.assertEqual(json.loads(p.read_text()), {"old": True})
        self.assertEqual([f for f in os.listdir(d) if f.endswith(".tmp")], [])


class EmergencyStop(unittest.TestCase):
    def setUp(self):
        self.f = Path(tempfile.mkdtemp()) / "emergency-stop.json"
        self.p = mock.patch.object(safety, "STOP", self.f)
        self.p.start()

    def tearDown(self):
        self.p.stop()

    def test_off_by_default_and_on_when_set(self):
        safety.check()  # no file -> no stop
        safety.write_json(self.f, {"stopped": True, "why": "test"})
        with self.assertRaises(safety.Stopped):
            safety.check("upload")

    def test_gate_require_and_comments_refuse_while_stopped(self):
        safety.write_json(self.f, {"stopped": True, "why": "test"})
        with self.assertRaises(approvals.Blocked):
            approvals.require("x", "short", "youtube-en", store={})
        with self.assertRaises(comments.Fail):
            comments.post("V1", "Found it? Reply ✅", req=lambda *a, **k: ({}, {}), tok="t")

    # Dec 22 (audit OPS-6): a switch file that exists but can't be parsed must stop everything, never read as "off"
    def test_conflict_markers_in_the_switch_fail_closed(self):
        self.f.write_text('<<<<<<< Updated upstream\n{"stopped": true, "why": "owner"}\n=======\n'
                          '{"stopped": false}\n>>>>>>> Stashed changes\n')
        self.assertTrue(safety.stop_state()["stopped"])
        with self.assertRaises(safety.Stopped) as e:
            safety.check("upload")
        self.assertIn("unreadable or malformed", str(e.exception))
        self.assertNotIn("since None", str(e.exception))
        with self.assertRaises(approvals.Blocked):
            approvals.require("x", "short", "youtube-en", store={})
        with self.assertRaises(comments.Fail):
            comments.post("V1", "Found it? Reply ✅", req=lambda *a, **k: ({}, {}), tok="t")

    def test_truncated_empty_or_non_object_switch_fails_closed(self):
        for text in ('{"stopped": tr', "", "[]", "true", '"stopped"', "null", b"\xff\xfe{".decode("latin-1")):
            self.f.write_text(text, encoding="latin-1")
            with self.subTest(text=text), self.assertRaises(safety.Stopped):
                safety.check("upload")

    def test_unreadable_switch_fails_closed(self):
        self.f.mkdir()  # exists, but can't be read as a file
        with self.assertRaises(safety.Stopped):
            safety.check("Instagram post")

    def test_missing_switch_is_off_and_resume_clears_a_broken_one(self):
        self.assertEqual(safety.stop_state(), {"stopped": False})
        self.f.write_text("<<<<<<< ours\n")
        with mock.patch("sys.stdout"):
            safety.main(["resume"])
        safety.check("upload")
        self.assertFalse(safety.stop_state()["stopped"])

    def test_real_switch_is_off(self):
        self.p.stop()
        self.assertFalse(safety.stop_state().get("stopped"))
        self.p.start()


if __name__ == "__main__":
    unittest.main()
