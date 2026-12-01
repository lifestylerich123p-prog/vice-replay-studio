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

    def test_real_switch_is_off(self):
        self.p.stop()
        self.assertFalse(safety.stop_state().get("stopped"))
        self.p.start()


if __name__ == "__main__":
    unittest.main()
