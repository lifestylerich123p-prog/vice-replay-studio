import contextlib
import datetime as dt
import io
import json
import tempfile
import unittest
from pathlib import Path

from studio import guidelaunch as gl

WEB = {
    # Dec 23 (upgrade scan round 2 DH-2): the day lists the pages its referring-page rows were collected for; without
    # it, internal and video-link arrivals are "unavailable", never 0
    "2026-12-01": {"complete": True, "pages": {"/guides/x/": [5, 3]},
                   "funnel_paths": ["/guides/x/", "/guides/gta-6-map-leonida-places/"],
                   "funnel": [["h", "/guides/x/", "vicereplay.com", "/", 2, 0], ["h", "/guides/x/", "vicereplay.com", "/v/x-short/", 4, 0],
                              ["h", "/guides/gta-6-map-leonida-places/", "vicereplay.com", "/guides/x/", 1, 0]]},
    "2026-12-02": {"complete": False, "pages": {"/guides/x/": [9, 9]}},
}
BATCH = {"id": "b", "published_at": "2026-11-30T13:47:00-05:00",
         "pages": [{"path": "/guides/x/", "lang": "en", "kind": "new", "baseline": None}]}


class SearchHalfStaysOpen(unittest.TestCase):
    """Dec 29: a checkpoint opens the day its window ends, Search Console lags two days, and --save closed the search
    half unread every time."""
    B = {**BATCH, "search_pending": ["24 h"]}

    def test_waits_for_the_lag_then_asks_for_the_pull_then_reads_once(self):
        old = {"covered_to": "2026-11-30", "pages": {}}
        self.assertEqual(gl.search_due(self.B, old, dt.date(2026, 12, 2)), ([], []))     # lag not over: silent
        lines, finished = gl.search_due(self.B, old, dt.date(2026, 12, 3))
        self.assertIn("Search Console pull", lines[0])
        self.assertEqual(finished, [])                                                   # still open
        new = {"covered_to": "2026-12-01", "pages": {"/guides/x/": {"2026-12-01": {"clicks": 1, "impressions": 4, "position": 8.0}}}}
        lines, finished = gl.search_due(self.B, new, dt.date(2026, 12, 3))
        self.assertIn('"impressions": 4', lines[0])
        self.assertEqual(finished, ["24 h"])

    def test_save_keeps_the_search_half_open_until_it_was_read(self):
        class Day(dt.date):
            now = dt.date(2026, 12, 2)

            @classmethod
            def today(cls):
                return cls.now
        with tempfile.TemporaryDirectory() as tmp:
            f = Path(tmp) / "l.json"
            f.write_text(json.dumps({"batches": [BATCH]}))
            store = {"covered_to": "2026-11-30", "pages": {}}
            old = gl.LAUNCHES, gl.load, gl.load_search, gl.dt.date
            try:
                gl.LAUNCHES, gl.load = f, lambda: (json.loads(f.read_text()), WEB, None)
                gl.load_search, gl.dt.date = lambda: store, Day
                with contextlib.redirect_stdout(io.StringIO()):
                    gl.main(["--due", "--save"])
                b = json.loads(f.read_text())["batches"][0]
                self.assertEqual((b["read_out"], b["search_pending"]), (["24 h"], ["24 h"]))
                store["covered_to"], Day.now = "2026-12-01", Day(2026, 12, 3)
                with contextlib.redirect_stdout(io.StringIO()) as out:
                    gl.main(["--due", "--save"])
                self.assertIn("search half", out.getvalue())
                self.assertEqual(json.loads(f.read_text())["batches"][0]["search_pending"], [])
            finally:
                gl.LAUNCHES, gl.load, gl.load_search, gl.dt.date = old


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
            old_l, old_load, old_date, old_sd = gl.LAUNCHES, gl.load, gl.dt.date, gl.load_search
            try:
                gl.LAUNCHES = f
                gl.load = lambda: (json.loads(f.read_text()), WEB2, None)
                gl.load_search = lambda: None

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
                gl.LAUNCHES, gl.load, gl.dt.date, gl.load_search = old_l, old_load, old_date, old_sd
            self.assertIn("buy 7 d [en] /guides/x/", outs[0])
            self.assertIn("no baseline stored", outs[0])
            self.assertEqual(outs[1].strip(), "no launch checkpoint due")
            self.assertEqual(json.loads(f.read_text())["batches"][0]["read_out"], ["7 d"])


def _rows(page, days):
    return [{"date": d, "page": "https://vicereplay.com" + page, "clicks": c, "impressions": i, "position": p}
            for d, (c, i, p) in days.items()]


class SearchLayers(unittest.TestCase):
    """Impl 002.3 (owner Dec 6): search position in the commercial readout; demand, ranking, arrivals, affiliate clicks
    and earnings kept apart; the Dec 5 baseline preserved; a partial window is never read as the full period."""

    def _store(self):
        sd = {}
        gl.merge_search_rows(sd, _rows("/guides/x/", {"2026-12-01": (1, 30, 10.0), "2026-12-02": (0, 10, 20.0)}),
                             "2026-12-03", None, "2026-11-20")   # an unfiltered pull from Nov 20 (Dec 23: --from)
        return sd

    def test_position_is_impression_weighted_and_missing_days_inside_the_range_are_zero(self):
        w = gl.search_window(self._store(), "/guides/x/", "2026-12-01", "2026-12-03")
        self.assertEqual((w["clicks"], w["impressions"], w["position"], w["days_with_impressions"]), (1, 40, 12.5, 2))

    def test_window_past_the_stored_range_is_not_yet_never_zero(self):
        w = gl.search_window(self._store(), "/guides/x/", "2026-12-01", "2026-12-04")
        self.assertIsInstance(w, str)
        self.assertIn("not yet", w)
        self.assertIn("not yet", gl.search_window(None, "/guides/x/", "2026-12-01", "2026-12-01"))

    def test_merge_updates_a_day_keeps_the_rest_and_never_moves_coverage_back(self):
        sd = self._store()
        gl.merge_search_rows(sd, _rows("/guides/x/", {"2026-12-02": (2, 12, 18.0)}), "2026-12-02")
        days = sd["pages"]["/guides/x/"]
        self.assertEqual(days["2026-12-02"]["impressions"], 12)
        self.assertIn("2026-12-01", days)
        self.assertEqual(sd["covered_to"], "2026-12-03")

    def test_page_outside_a_filtered_pull_is_unavailable_never_zero(self):
        """Dec 23 (lesson L-search-store-gaps): the 1:05 PM pull was filtered to the buying pages, and the readouts read
        every other guide's missing days as 0 impressions (shops guide 7 d: 9 reported, 59 real)."""
        sd = {}
        gl.merge_search_rows(sd, _rows("/guides/gta-6-ps5-pro-worth-it/", {"2026-11-20": (0, 9, 11.0)}) +
                             _rows("/", {"2026-11-21": (1, 5, 8.0)}), "2026-11-22", ["~ps5-pro", "=/"])
        w = gl.search_window(sd, "/guides/gta-6-shopping-guide/", "2026-11-20", "2026-11-22")
        self.assertIsInstance(w, str)
        self.assertIn("unavailable", w)
        self.assertIn("3 of 3 days", w)
        self.assertEqual(gl.search_window(sd, "/guides/gta-6-ps5-pro-worth-it/", "2026-11-20", "2026-11-22")["impressions"], 9)
        self.assertEqual(gl.search_window(sd, "/", "2026-11-20", "2026-11-22")["impressions"], 5)
        self.assertIn("unavailable", gl.search_window(sd, "/links/", "2026-11-20", "2026-11-20"))   # '=/' is exact

    def test_a_later_full_pull_makes_the_days_readable_and_days_before_any_pull_stay_unavailable(self):
        sd = {}
        gl.merge_search_rows(sd, _rows("/", {"2026-12-01": (0, 3, 9.0)}), "2026-12-02", ["=/"])
        gl.merge_search_rows(sd, _rows("/guides/x/", {"2026-12-02": (0, 4, 15.0)}), "2026-12-03", None, "2026-12-01")
        self.assertEqual(sd["coverage"]["2026-12-01"], "all")
        w = gl.search_window(sd, "/guides/x/", "2026-12-01", "2026-12-03")
        self.assertEqual((w["impressions"], w["days_with_impressions"]), (4, 1))
        self.assertIn("unavailable", gl.search_window(sd, "/guides/x/", "2026-11-30", "2026-12-03"))
        gl.merge_search_rows(sd, _rows("/", {"2026-12-01": (0, 3, 9.0)}), "2026-12-01", ["=/"])   # never narrows "all"
        self.assertEqual(sd["coverage"]["2026-12-01"], "all")

    def test_a_store_without_coverage_keeps_the_old_reading(self):
        sd = {"covered_to": "2026-12-03", "pages": {"/guides/x/": {"2026-12-01": {"clicks": 0, "impressions": 2, "position": 5.0}}}}
        self.assertEqual(gl.search_window(sd, "/guides/x/", "2026-12-01", "2026-12-03")["impressions"], 2)

    def test_cli_refuses_a_page_filter_without_a_kind(self):
        with tempfile.TemporaryDirectory() as tmp:
            rows = Path(tmp) / "rows.json"
            rows.write_text(json.dumps(_rows("/", {"2026-12-01": (0, 1, 3.0)})))
            old = gl.SEARCH_DAILY
            gl.SEARCH_DAILY = Path(tmp) / "store.json"
            try:
                buf = io.StringIO()
                with contextlib.redirect_stdout(buf):
                    code = gl.main(["--search-rows", str(rows), "--covered-to", "2026-12-01", "--pages-filter", "ps5-pro"])
            finally:
                gl.SEARCH_DAILY = old
            self.assertEqual(code, 2)
            self.assertIn("usage", buf.getvalue())
            self.assertFalse((Path(tmp) / "store.json").exists())

    def test_the_real_store_records_coverage_for_every_stored_day(self):
        store = gl.load_search()
        if not store:
            self.skipTest("no search store")
        days = {d for p in store["pages"].values() for d in p}
        self.assertTrue(days <= set(store.get("coverage") or {}), "every stored day needs a coverage entry")

    def test_reading_separates_ranking_from_demand(self):
        fell = gl.search_reading({"clicks": 1, "impressions": 184, "position": 11.1},
                                 {"clicks": 0, "impressions": 24, "position": 18.2})
        self.assertIn("ranking fell", fell)
        self.assertIn("can't be separated", fell)
        self.assertIn("preliminary", fell)
        demand = gl.search_reading({"clicks": 2, "impressions": 200, "position": 9.0},
                                   {"clicks": 4, "impressions": 400, "position": 9.5})
        self.assertIn("ranking about the same", demand)
        self.assertIn("a demand change", demand)
        self.assertNotIn("preliminary", demand)
        self.assertIn("not comparable", gl.search_reading("not yet", {"clicks": 0, "impressions": 1, "position": 3}))

    def test_short_history_is_labelled_partial(self):
        w = gl.page_window(WEB2, "/guides/x/", "2026-11-15", "2026-12-14")   # 30-day window, 14 days stored
        self.assertIn("14 of 30 days stored", w["partial"])
        self.assertNotIn("partial", gl.page_window(WEB2, "/guides/x/", "2026-12-08", "2026-12-14"))

    def test_stored_baseline_is_preserved_and_only_gets_missing_search(self):
        import contextlib, io, json, tempfile
        from pathlib import Path
        stored = {"end": "2026-12-03", "computed": "2026-12-04",
                  "pages": {"/guides/x/": {"7 d": {"page_views": 99, "arrivals": 7}}}}
        launches = {"batches": [dict(B2, checkpoints=[["7 d", 7]], baseline_windows=stored)]}
        with tempfile.TemporaryDirectory() as d:
            f = Path(d) / "l.json"
            f.write_text(json.dumps(launches))
            old = gl.LAUNCHES, gl.load, gl.load_search
            try:
                gl.LAUNCHES = f
                gl.load = lambda: (json.loads(f.read_text()), WEB2, None)
                gl.load_search = self._store
                with contextlib.redirect_stdout(io.StringIO()):
                    gl.main(["--baseline", "buy", "--end", "2026-12-14"])   # a later end must not replace it
                    gl.main(["--baseline", "buy", "--end", "2026-12-14"])
            finally:
                gl.LAUNCHES, gl.load, gl.load_search = old
            bw = json.loads(f.read_text())["batches"][0]["baseline_windows"]
            self.assertEqual(bw["end"], "2026-12-03")
            w = bw["pages"]["/guides/x/"]["7 d"]
            self.assertEqual((w["page_views"], w["arrivals"]), (99, 7))
            self.assertEqual(w["search"]["impressions"], 40)

    def test_due_line_prints_each_layer_and_the_no_attribution_note(self):
        import contextlib, io, json, tempfile
        from pathlib import Path
        sd = {}
        gl.merge_search_rows(sd, _rows("/guides/x/", {"2026-12-09": (0, 5, 9.0)}), "2026-12-14", None, "2026-12-01")
        base = {"end": "2026-12-07", "pages": {"/guides/x/": {"7 d": {"arrivals": 3, "from_home": 0, "search": {
            "clicks": 0, "impressions": 14, "position": 17.9}}}}}
        b = dict(B2, published_at="2026-12-07T09:00:00-05:00", checkpoints=[["7 d", 7]], baseline_windows=base,
                 readout_note="no attribution")
        with tempfile.TemporaryDirectory() as d:
            f = Path(d) / "l.json"
            f.write_text(json.dumps({"batches": [b]}))
            old = gl.LAUNCHES, gl.load, gl.load_search, gl.dt.date
            try:
                gl.LAUNCHES = f
                gl.load = lambda: (json.loads(f.read_text()), WEB2, None)
                gl.load_search = lambda: sd

                class D(dt.date):
                    @classmethod
                    def today(cls):
                        return dt.date(2026, 12, 15)
                gl.dt.date = D
                buf = io.StringIO()
                with contextlib.redirect_stdout(buf):
                    gl.main(["--due"])
            finally:
                gl.LAUNCHES, gl.load, gl.load_search, gl.dt.date = old
            out = buf.getvalue()
            self.assertIn("ranking improved (avg position 17.9 -> 9.0", out)
            self.assertIn("arrivals 3 ->", out)
            self.assertIn("affiliate clicks: per page from Dec 9 as page views with an affiliate-link click (our on-page count, not Amazon's)", out)
            self.assertIn("earnings: only from imported reports", out)
            self.assertIn("note: no attribution", out)


if __name__ == "__main__":
    unittest.main()


class SnapshotSelection(unittest.TestCase):
    """Dec 6: a query-level file (searchconsole-<day>-queries.json) sorted last and crashed --due; every reader of the
    per-page snapshot must pick only the day-named files."""
    def test_query_files_are_not_page_snapshots(self):
        import json
        import tempfile
        from pathlib import Path
        from unittest import mock
        with tempfile.TemporaryDirectory() as tmp:
            d = Path(tmp)
            (d / "web-daily.json").write_text(json.dumps({"days": {}}))
            (d / "searchconsole-2026-12-02.json").write_text(json.dumps({"pages": []}))
            (d / "searchconsole-2026-12-06-queries.json").write_text(json.dumps({"last_28d": {}}))
            with mock.patch.object(gl, "LEARN", d), mock.patch.object(gl, "LAUNCHES", d / "none.json"):
                _, _, sc = gl.load()
        self.assertEqual(sc["_day"], "2026-12-02")
        for mod in ("guidelaunch", "oppscore", "outcomes", "xplat"):
            src = (Path(gl.__file__).parent / f"{mod}.py").read_text()
            self.assertNotIn('glob("searchconsole-*.json")', src, mod)


class ReferringRowsNotCollected(unittest.TestCase):
    """Dec 23 (upgrade scan round 2 DH-2): a page outside webstats FUNNEL_PATHS has no referring-page rows, so its
    internal and video-link arrivals are unknown; they were printed (and stored in baselines) as 0."""
    WEB = {"2026-12-15": {"complete": True, "funnel_paths": ["/guides/other/"], "pages": {"/guides/x/": [5, 2]},
                          "funnel": [["h", "/guides/other/", "vicereplay.com", "/v/other-short/", 3, 0],
                                     ["h", "/map/", "vicereplay.com", "/guides/x/", 1, 0]]},
           "2026-12-16": {"complete": True, "funnel_paths": ["/guides/other/"], "pages": {"/guides/x/": [4, 1]},
                          "funnel": []}}

    def test_page_outside_funnel_paths_is_unavailable_not_zero(self):
        w = gl.page_window(self.WEB, "/guides/x/", "2026-12-15", "2026-12-16")
        for k in ("internal_arrivals", "from_video_links", "from_home", "from_links"):
            self.assertIsInstance(w[k], str, k)
            self.assertTrue(w[k].startswith("unavailable"), w[k])
            self.assertIn("2 of 2 days", w[k])
        self.assertEqual((w["page_views"], w["arrivals"]), (9, 3))   # page rows are collected: still numbers
        self.assertEqual(w["to_map_or_tracker"], 1)                   # keyed on the map rows, which are collected

    def test_page_inside_funnel_paths_keeps_numbers(self):
        web = {k: dict(v, funnel_paths=["/guides/x/"]) for k, v in self.WEB.items()}
        web["2026-12-15"]["funnel"] = [["h", "/guides/x/", "vicereplay.com", "/v/x-short/", 3, 0],
                                       ["h", "/guides/x/", "vicereplay.com", "/", 2, 0]]
        w = gl.page_window(web, "/guides/x/", "2026-12-15", "2026-12-16")
        self.assertEqual((w["internal_arrivals"], w["from_video_links"], w["from_home"]), (2, 3, 2))

    def test_one_day_without_rows_makes_the_window_unavailable(self):
        web = {k: dict(v, funnel_paths=["/guides/x/"]) for k, v in self.WEB.items()}
        web["2026-12-16"] = dict(web["2026-12-16"], funnel_paths=[])
        w = gl.page_window(web, "/guides/x/", "2026-12-15", "2026-12-16")
        self.assertIn("1 of 2 days", w["internal_arrivals"])
        self.assertIn("1 of 2 days", w["from_video_links"])

    def test_stored_zero_baseline_is_shown_unavailable_but_never_rewritten(self):
        import contextlib, io, json, tempfile
        from pathlib import Path
        why = "unavailable (referring-page rows not collected on 7 of 7 days)"
        stored = {"end": "2026-12-06", "pages": {"/guides/x/": {"7 d": {
            "page_views": 5, "arrivals": 0, "internal_arrivals": 0, "from_video_links": 0, "to_map_or_tracker": 0,
            "from_home": why, "from_links": why}}}}
        b = dict(B2, published_at="2026-12-07T09:00:00-05:00", checkpoints=[["7 d", 7]], baseline_windows=stored)
        with tempfile.TemporaryDirectory() as d:
            f = Path(d) / "l.json"
            f.write_text(json.dumps({"batches": [b]}))
            old = gl.LAUNCHES, gl.load, gl.load_search, gl.dt.date
            try:
                gl.LAUNCHES = f
                gl.load = lambda: (json.loads(f.read_text()), WEB2, None)
                gl.load_search = lambda: None

                class D(dt.date):
                    @classmethod
                    def today(cls):
                        return dt.date(2026, 12, 15)
                gl.dt.date = D
                buf = io.StringIO()
                with contextlib.redirect_stdout(buf):
                    gl.main(["--due", "--save"])
            finally:
                gl.LAUNCHES, gl.load, gl.load_search, gl.dt.date = old
            before = buf.getvalue().split("| before: ", 1)[1]
            self.assertIn(f'"internal_arrivals": "{why}"', before)
            self.assertIn(f'"from_video_links": "{why}"', before)
            self.assertNotIn('"internal_arrivals": 0', before)
            kept = json.loads(f.read_text())["batches"][0]
            self.assertEqual(kept["read_out"], ["7 d"])   # --save wrote the file ...
            w = kept["baseline_windows"]["pages"]["/guides/x/"]["7 d"]
            self.assertEqual((w["internal_arrivals"], w["from_video_links"]), (0, 0))   # ... and kept the stored numbers

    def test_shown_baseline_leaves_measured_windows_alone(self):
        base = {"internal_arrivals": 0, "from_video_links": 2, "from_home": 0}
        self.assertIs(gl.shown_baseline(base), base)
        self.assertIsNone(gl.shown_baseline(None))
        self.assertEqual(gl.shown_baseline("unavailable (no complete day stored)"), "unavailable (no complete day stored)")
