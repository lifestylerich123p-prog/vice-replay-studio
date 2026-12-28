"""Verified publishing (owner Nov 30: "verified publishing results, not just scheduled confirmations ... if something
fails to publish, investigate and correct it immediately without compromising quality")."""
import datetime as dt
import json
import tempfile
import unittest
from pathlib import Path
from unittest import mock
from zoneinfo import ZoneInfo

from studio import approvals

ET = ZoneInfo("America/New_York")
NOW = dt.datetime(2026, 11, 30, 8, 30, tzinfo=ET)


def vid(privacy="private", upload="processed", publish_at="2026-11-30T13:00:00Z", **extra):
    st = {"privacyStatus": privacy, "uploadStatus": upload, "publishAt": publish_at, **extra}
    return {"status": st}


class Files(unittest.TestCase):
    """A small project with a readable queue and episode file: without them nothing is made public (Dec 27, F12)."""

    def setUp(self):
        d = tempfile.TemporaryDirectory()
        self.addCleanup(d.cleanup)
        self.root = Path(d.name)
        self.queue = self.root / "content" / "learn" / "approved_queue.json"
        self.episode = self.root / "episodes" / "x.json"
        for f, data in ((self.queue, {"items": []}), (self.episode, {"slug": "x"})):
            f.parent.mkdir(parents=True)
            f.write_text(json.dumps(data))
        p = mock.patch.object(approvals, "ROOT", self.root)
        p.start()
        self.addCleanup(p.stop)


class Diagnose(unittest.TestCase):
    def test_kinds(self):
        self.assertEqual(approvals.diagnose(None, NOW)[0], "missing")
        self.assertEqual(approvals.diagnose(vid(upload="rejected", rejectionReason="duplicate"), NOW)[0], "upload-rejected")
        self.assertEqual(approvals.diagnose(vid(upload="uploaded"), NOW)[0], "processing")
        self.assertEqual(approvals.diagnose(vid(publish_at="2026-11-30T13:25:00Z"), NOW)[0], "not-yet")      # 5 min late
        self.assertEqual(approvals.diagnose(vid(), NOW)[0], "missed-schedule")                              # 30 min late
        self.assertEqual(approvals.diagnose(vid(publish_at=None), NOW)[0], "unscheduled")

    def test_only_a_missed_schedule_is_auto_fixed(self):
        # rejected / processing / unscheduled must never be "fixed" by publishing
        for v in (vid(upload="rejected"), vid(upload="uploaded"), vid(publish_at=None)):
            self.assertNotEqual(approvals.diagnose(v, NOW)[0], "missed-schedule")


if __name__ == "__main__":
    unittest.main()


class RecoveryHold(Files):
    def test_recovery_needs_switch_on_scheduled_state_and_the_booked_slot(self):
        from unittest import mock
        r = {"platform": "youtube-en", "state": "SCHEDULED", "publish": ["2026-11-30", "8:00 AM"], "slug": "x"}
        v = vid(publish_at="2026-11-30T13:00:00Z")                                   # 8:00 AM ET
        on = {"on": True, "paused_reason": None, "max_per_day": 2, "failures": 0, "slots": []}
        with mock.patch.object(approvals, "auto_cfg", lambda p: on):
            self.assertIsNone(approvals.recovery_hold(r, v, NOW))
            self.assertIn("SCHEDULED", approvals.recovery_hold(dict(r, state="NEEDS_REVIEW"), v, NOW))
            self.assertIn("booked slot", approvals.recovery_hold(r, vid(publish_at="2026-11-30T15:00:00Z"), NOW))
        with mock.patch.object(approvals, "auto_cfg", lambda p: dict(on, on=False, paused_reason="2 failures")):
            self.assertIn("off", approvals.recovery_hold(r, v, NOW))

    def test_files_that_cannot_be_read_are_a_hold(self):
        """Dec 27 (F12): a damaged queue hid the owner's pause and the video was made public."""
        r = {"platform": "youtube-en", "state": "SCHEDULED", "publish": ["2026-11-30", "8:00 AM"], "slug": "x"}
        v = vid(publish_at="2026-11-30T13:00:00Z")
        on = {"on": True, "paused_reason": None, "max_per_day": 2, "failures": 0, "slots": []}
        with mock.patch.object(approvals, "auto_cfg", lambda p: on):
            good = json.dumps({"items": [], "paused": ["x"]})
            self.queue.write_text(good)
            self.assertIn("paused list", approvals.recovery_hold(r, v, NOW))
            for bad in ("<<<<<<< Updated upstream\n" + good, "[]"):
                self.queue.write_text(bad)
                self.assertIn("approved_queue.json unreadable", approvals.recovery_hold(r, v, NOW))
            self.queue.unlink()
            self.assertIn("approved_queue.json unreadable", approvals.recovery_hold(r, v, NOW))
            self.queue.write_text('{"items": []}')
            self.episode.write_text("{")
            self.assertIn("episode file unreadable", approvals.recovery_hold(r, v, NOW))
            self.episode.write_text('{"slug": "x"}')
            self.assertIsNone(approvals.recovery_hold(r, v, NOW))


class EmergencyStop(Files):
    def test_recovery_is_refused_while_the_emergency_stop_is_on(self):
        """Dec 22 (audit PC-6): the stop covers `approvals verify --fix` making a video public, like every posting path."""
        import json
        import tempfile
        from pathlib import Path
        from unittest import mock
        from studio import safety
        r = {"platform": "youtube-en", "state": "SCHEDULED", "publish": ["2026-11-30", "8:00 AM"], "slug": "x",
             "video_id": "Zz0_testid1"}
        v = vid(publish_at="2026-11-30T13:00:00Z")
        on = {"on": True, "paused_reason": None, "max_per_day": 2, "failures": 0, "slots": []}
        with tempfile.TemporaryDirectory() as d:
            stop = Path(d) / "emergency-stop.json"
            stop.write_text(json.dumps({"stopped": True, "why": "owner check", "at": "2026-11-30T12:00:00Z"}))
            with mock.patch.object(approvals, "auto_cfg", lambda p: on), mock.patch.object(safety, "STOP", stop):
                self.assertIn("EMERGENCY STOP", approvals.recovery_hold(r, v, NOW))
                stop.write_text(json.dumps({"stopped": False}))
                self.assertIsNone(approvals.recovery_hold(r, v, NOW))
