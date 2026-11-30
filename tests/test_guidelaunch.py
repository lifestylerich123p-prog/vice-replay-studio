import datetime as dt
import unittest

from studio import guidelaunch as gl

WEB = {
    "2026-12-01": {"complete": True, "pages": {"/guides/x/": [5, 3]},
                   "funnel": [["h", "/guides/x/", "vicereplay.com", "/", 2, 0], ["h", "/guides/x/", "vicereplay.com", "/v/x-short/", 4, 0],
                              ["h", "/guides/gta-6-map-leonida-places/", "vicereplay.com", "/guides/x/", 1, 0]]},
    "2026-12-02": {"complete": False, "pages": {"/guides/x/": [9, 9]}},
}
BATCH = {"id": "b", "published_at": "2026-11-30T13:47:00-05:00",
         "pages": [{"path": "/guides/x/", "lang": "en", "kind": "new", "baseline": None}]}


class GuideLaunchTest(unittest.TestCase):
    def test_checkpoint_not_reached_is_not_zero(self):
        r = gl.evaluate(BATCH, WEB, None, dt.date(2026, 12, 1))[0]
        self.assertEqual(r["checkpoints"]["24 h"], "not yet")

    def test_24h_uses_complete_days_and_counts_navigation(self):
        r = gl.evaluate(BATCH, WEB, None, dt.date(2026, 12, 2))[0]["checkpoints"]["24 h"]
        self.assertEqual(r["site"]["page_views"], 5)          # the partial Dec 2 day is never counted
        self.assertEqual(r["site"]["internal_arrivals"], 2)
        self.assertEqual(r["site"]["from_video_links"], 4)     # video links are not internal navigation
        self.assertEqual(r["site"]["to_map_or_tracker"], 1)
        self.assertIn("not yet", r["search_28d"])             # no Search Console snapshot: lag, not zero

    def test_window_without_complete_days_is_unavailable(self):
        web = {"2026-12-01": {"complete": False, "pages": {}}}
        r = gl.evaluate(BATCH, web, None, dt.date(2026, 12, 2))[0]["checkpoints"]["24 h"]
        self.assertIn("unavailable", r["site"])

    def test_search_after_lag_reads_snapshot(self):
        sc = {"_day": "2026-12-05", "pages_28d": {}}   # 72 h ends Dec 3; snapshot covers it after the 2-day lag
        r = gl.evaluate(BATCH, WEB, sc, dt.date(2026, 12, 5))[0]["checkpoints"]["72 h"]
        self.assertIn("not proof of non-indexing", r["search_28d"])


if __name__ == "__main__":
    unittest.main()
