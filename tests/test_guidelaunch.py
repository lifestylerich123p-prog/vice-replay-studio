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


FP = ["/guides/x/", "/"]
WEB2 = {f"2026-12-{d:02d}": {"complete": True, "funnel_paths": FP, "pages": {"/guides/x/": [d, 1]},
                              "funnel": [["h", "/guides/x/", "vicereplay.com", "/", 1, 0],
                                         ["h", "/guides/x/", "vicereplay.com", "/links/", 2, 0]]} for d in range(1, 31)}
B2 = {"id": "buy", "published_at": None, "checkpoints": [["7 d", 7], ["14 d", 14], ["30 d", 30]],
      "pages": [{"path": "/guides/x/", "lang": "en", "kind": "improved", "baseline": None}]}


class BuyingPagesMeasurement(unittest.TestCase):
    """Impl 002.2 (owner Dec 6): comparable 7/14/30-day periods, homepage referrals, never 0 for missing data."""

    def test_not_deployed_is_not_zero(self):
        r = gl.evaluate(B2, WEB2, None, dt.date(2026, 12, 30))[0]
        self.assertEqual(r["checkpoints"], {"7 d": "not deployed yet", "14 d": "not deployed yet", "30 d": "not deployed yet"})

    def test_baseline_uses_same_length_windows_ending_before_release(self):
        base = gl.baseline(B2, WEB2, "2026-12-14")["/guides/x/"]
        self.assertEqual(base["7 d"]["days"], "2026-12-08..2026-12-14")
        self.assertEqual(base["7 d"]["page_views"], sum(range(8, 15)))
        self.assertEqual(base["14 d"]["complete_days"], 14)
        self.assertEqual(base["30 d"]["complete_days"], 14)          # only what is stored; never padded
        self.assertEqual((base["7 d"]["from_home"], base["7 d"]["from_links"]), (7, 14))

    def test_custom_checkpoints_after_release(self):
        b = dict(B2, published_at="2026-12-07T09:00:00-05:00")
        r = gl.evaluate(b, WEB2, None, dt.date(2026, 12, 15))[0]["checkpoints"]
        self.assertEqual(r["7 d"]["site"]["days"], "2026-12-08..2026-12-14")
        self.assertEqual((r["14 d"], r["30 d"]), ("not yet", "not yet"))
        self.assertNotIn("24 h", r)

    def test_referrals_unavailable_where_rows_were_not_collected(self):
        web = {k: dict(v) for k, v in WEB2.items()}
        web["2026-12-10"] = dict(web["2026-12-10"], funnel_paths=["/"])
        w = gl.page_window(web, "/guides/x/", "2026-12-08", "2026-12-14")
        self.assertIn("unavailable", w["from_home"])
        self.assertIn("1 of 7", w["from_home"])
        self.assertEqual(w["page_views"], sum(range(8, 15)))        # page views are still known

    def test_due_reads_each_checkpoint_once(self):
        import contextlib, io, json, tempfile
        from pathlib import Path
        launches = {"batches": [dict(B2, published_at="2026-12-07T09:00:00-05:00")]}
        with tempfile.TemporaryDirectory() as d:
            f = Path(d) / "l.json"
            f.write_text(json.dumps(launches))
            old_l, old_load, old_date = gl.LAUNCHES, gl.load, gl.dt.date
            try:
                gl.LAUNCHES = f
                gl.load = lambda: (json.loads(f.read_text()), WEB2, None)

                class D(dt.date):
                    @classmethod
                    def today(cls):
                        return dt.date(2026, 12, 15)
                gl.dt.date = D
                outs = []
                for _ in range(2):
                    buf = io.StringIO()
                    with contextlib.redirect_stdout(buf):
                        gl.main(["--due", "--save"])
                    outs.append(buf.getvalue())
            finally:
                gl.LAUNCHES, gl.load, gl.dt.date = old_l, old_load, old_date
            self.assertIn("buy 7 d [en] /guides/x/", outs[0])
            self.assertIn("no baseline stored", outs[0])
            self.assertEqual(outs[1].strip(), "no launch checkpoint due")
            self.assertEqual(json.loads(f.read_text())["batches"][0]["read_out"], ["7 d"])


if __name__ == "__main__":
    unittest.main()
