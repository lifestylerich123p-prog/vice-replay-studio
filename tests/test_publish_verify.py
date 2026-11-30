"""Verified publishing (owner Nov 30: "verified publishing results, not just scheduled confirmations ... if something
fails to publish, investigate and correct it immediately without compromising quality")."""
import datetime as dt
import unittest
from zoneinfo import ZoneInfo

from studio import approvals

ET = ZoneInfo("America/New_York")
NOW = dt.datetime(2026, 11, 30, 8, 30, tzinfo=ET)


def vid(privacy="private", upload="processed", publish_at="2026-11-30T13:00:00Z", **extra):
    st = {"privacyStatus": privacy, "uploadStatus": upload, "publishAt": publish_at, **extra}
    return {"status": st}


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
