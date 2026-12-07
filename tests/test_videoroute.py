"""Dec 7 (OWNER-TODO #22 done): the route's video side at 24 h / 72 h / 7 d. Pending is never 0, a Short missing from
the RELATED_VIDEO detail is never called "not linked", money is never attributed, and only complete windows are saved."""
import datetime as dt
import unittest
from unittest import mock

from studio import videoroute as vr

VIDEOS = {"long": "LONG", "activated_at": "2026-12-07T16:05:00-05:00",
          "shorts": {"S1": {"status": "set (owner-reported)"}, "S2": {"status": "unknown"}}}
BATCH = {"id": "route", "checkpoints": [["24 h", 1], ["72 h", 3], ["7 d", 7]], "videos": VIDEOS}


def fake_report(through="2026-12-08"):
    def report(**p):
        if p.get("dimensions") == "day":
            return [{"day": "2026-12-07", "views": 9}, {"day": through, "views": 9}]
        if p.get("dimensions") == "insightTrafficSourceType":
            return [{"insightTrafficSourceType": "RELATED_VIDEO", "views": 7}, {"insightTrafficSourceType": "YT_SEARCH", "views": 3}]
        if p.get("dimensions") == "insightTrafficSourceDetail":
            return [{"insightTrafficSourceDetail": "S1", "views": 6}]
        if p.get("dimensions") == "video":
            return [{"video": "S1", "views": 400}]
        return [{"views": 10, "estimatedMinutesWatched": 12, "averageViewDuration": 70, "averageViewPercentage": 59.3,
                 "subscribersGained": 1, "subscribersLost": 0}]
    return report


class VideoRoute(unittest.TestCase):
    def test_window_starts_on_the_activation_day_in_pacific_time(self):
        self.assertEqual(vr.window(VIDEOS, 1), (dt.date(2026, 12, 7), dt.date(2026, 12, 8)))

    def test_unfinished_analytics_window_is_pending_not_zero(self):
        r = vr.readout(VIDEOS, 1, fake_report(through="2026-12-07"), dt.date(2026, 12, 9))
        self.assertIsInstance(r, str)
        self.assertTrue(r.startswith("pending"))

    def test_complete_window_reads_every_layer_and_evidence_wording(self):
        r = vr.readout(VIDEOS, 1, fake_report(), dt.date(2026, 12, 10))
        self.assertEqual(r["long"]["views"], 10)
        self.assertEqual(r["long"]["subs_per_1000_views"], 100.0)
        self.assertEqual(r["sources"]["RELATED_VIDEO"], 7)
        self.assertIn("6 long-video views came from it", r["shorts"]["S1"]["evidence"])
        self.assertIn("not proof the link is missing", r["shorts"]["S2"]["evidence"])
        self.assertEqual(r["shorts"]["S2"]["short_views"], 0)

    def test_due_saves_only_complete_windows_and_never_attributes_money(self):
        launches = {"batches": [dict(BATCH)]}
        with mock.patch.object(vr, "money_line", return_value=vr.NO_ATTRIBUTION):
            lines = vr.due_lines(launches, dt.date(2026, 12, 10), save=True, report=fake_report())
        b = launches["batches"][0]
        self.assertEqual(b["video_read_out"], ["24 h"])   # 72 h ends Dec 10: not over yet
        self.assertTrue(any("never attributed" in x for x in lines))
        pend = {"batches": [dict(BATCH)]}
        vr.due_lines(pend, dt.date(2026, 12, 10), save=True, report=fake_report(through="2026-12-07"))
        self.assertNotIn("video_read_out", pend["batches"][0])   # pending is reported again, not stored

    def test_failure_is_unavailable_not_zero(self):
        def broken(**p):
            raise RuntimeError("quota")
        lines = vr.due_lines({"batches": [dict(BATCH)]}, dt.date(2026, 12, 10), report=broken)
        self.assertTrue(lines and "unavailable" in lines[0])

    def test_batches_without_videos_are_ignored(self):
        self.assertEqual(vr.due_lines({"batches": [{"id": "x", "checkpoints": [["24 h", 1]]}]}, dt.date(2027, 1, 1)), [])


if __name__ == "__main__":
    unittest.main()
