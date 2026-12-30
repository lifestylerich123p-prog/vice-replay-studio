"""Website traffic (owner Nov 29: Cloudflare key with Account Analytics Read only; "Website traffic, audience conversion
and revenue": ET days, partial vs complete, sampling from Cloudflare's metadata, measures kept apart, campaign paths).
Synthetic data only: no real account ID, no network."""
import datetime as dt
import json
import unittest

from studio import sitelinks, webcampaigns, webstats

FAKE_ACCT = "f" * 32
ET = webstats.ET


def g(dim, value, count, visits=None):
    r = {"count": count, "dimensions": {dim: value}}
    if visits is not None:
        r["sum"] = {"visits": visits}
    return r


def day_resp(pv=30, visits=20, sample=1, clicks=(("2026-11-28T15:00:00Z", "/v/ig/", "", 5),)):
    return {"data": {"viewer": {"accounts": [{
        "total": [{"count": pv, "sum": {"visits": visits}, "avg": {"sampleInterval": sample},
                   "confidence": {"count": {"lower": pv - 5, "upper": pv + 5, "sampleSize": pv // sample, "isValid": sample == 1}}}],
        "bots": [],
        "pages": [g("requestPath", "/", 12, 10), g("requestPath", "/v/ig/", 5, 5), g("requestPath", "/es/progreso/", 4, 1),
                  g("requestPath", "/guides/other/", pv - 21, visits - 16)],
        "refs": [g("refererHost", "", pv - 21, visits - 11), g("refererHost", "vicereplay.com", 10, 0), g("refererHost", "www.google.com", 6, 6),
                 g("refererHost", "com.google.android.googlequicksearchbox", 1, 1), g("refererHost", "m.facebook.com", 4, 4)],
        "devices": [g("deviceType", "mobile", pv)], "countries": [g("countryName", "US", pv, visits)],
        "clicks": [{"count": n, "dimensions": {"datetimeHour": h, "requestPath": p, "refererHost": r}} for h, p, r, n in clicks],
        "typed": [],
    }]}}}


def fake_call(resp_for, accounts=({"id": FAKE_ACCT},)):
    calls = []

    def call(method, path, body=None):
        calls.append((method, path, body))
        if path.startswith("accounts"):
            return {"success": True, "result": list(accounts)}
        return resp_for(body["variables"]) if callable(resp_for) else resp_for
    return call, calls


class Grouping(unittest.TestCase):
    def test_referrer_groups(self):
        self.assertEqual(webstats.ref_group("com.google.android.googlequicksearchbox"), "Google")   # the 1-visit gap
        self.assertEqual(webstats.ref_group("www.google.com"), "Google")
        self.assertEqual(webstats.ref_group("l.instagram.com"), "Instagram")
        self.assertEqual(webstats.ref_group("m.facebook.com"), "Facebook")
        self.assertEqual(webstats.ref_group("www.youtube.com"), "YouTube")
        self.assertEqual(webstats.ref_group(""), "Direct / none")
        self.assertEqual(webstats.ref_group("vicereplay.com"), "Internal")
        self.assertEqual(webstats.ref_group("example.org"), "Other")

    def test_et_days_are_dst_safe(self):
        s, e = webstats.et_window(dt.date(2026, 11, 1))            # DST ends: a 25-hour day
        utc = dt.timezone.utc
        self.assertEqual((e.astimezone(utc) - s.astimezone(utc)).total_seconds(), 25 * 3600)
        s, e = webstats.et_window(dt.date(2026, 11, 28))
        self.assertEqual(s.astimezone(dt.timezone.utc).hour, 5)     # midnight ET = 05:00 UTC in November


class Store(unittest.TestCase):
    NOW = dt.datetime(2026, 11, 29, 20, 0, tzinfo=dt.timezone.utc)  # 3 PM ET

    def store(self, resp_for=None):
        call, calls = fake_call(resp_for or (lambda v: day_resp()))
        st, fetched = webstats.update(14, now=self.NOW, call=call, store={"days": {}}, save=False)
        return st, fetched, calls

    def test_today_is_partial_and_past_days_complete(self):
        st, fetched, _ = self.store()
        self.assertEqual(fetched[0], "2026-11-18")                  # never before the first day with data
        self.assertTrue(st["days"]["2026-11-28"]["complete"])
        self.assertFalse(st["days"]["2026-11-29"]["complete"])
        self.assertIn("T15:00", st["days"]["2026-11-29"]["window_et"][1])  # read through 3 PM ET, not the whole day

    def test_complete_days_are_not_read_twice(self):
        st, _, _ = self.store()
        call, calls = fake_call(lambda v: day_resp())
        webstats.update(14, now=self.NOW, call=call, store=st, save=False)
        self.assertEqual(len([c for c in calls if c[1] == "graphql"]), 1)   # only today again

    def test_an_answer_without_data_never_becomes_a_zero_day(self):
        """Dec 30: one empty Cloudflare answer replaced Dec 29 (86 page views stored) with 0 and closed the day."""
        empty = {"data": {"viewer": {"accounts": [{"total": [], "pages": [], "refs": []}]}}}
        run = lambda resp, st, now: webstats.update(14, now=now, call=fake_call(resp)[0], store=st, save=False)  # noqa: E731
        st, _, _ = self.store()
        next_day = self.NOW + dt.timedelta(days=1)
        st, fetched = run(empty, st, next_day)
        self.assertEqual(fetched, [])
        self.assertEqual((st["days"]["2026-11-29"]["page_views"], st["days"]["2026-11-29"]["complete"]), (30, False))
        self.assertNotIn("2026-11-30", st["days"])                   # today: left out, not 0
        self.assertIn("Today: unavailable", "\n".join(webstats.report_lines(st, next_day)))
        st, fetched = run(day_resp(41, 30), st, next_day)            # the next good answer fills both
        self.assertEqual(fetched, ["2026-11-29", "2026-11-30"])
        self.assertTrue(st["days"]["2026-11-29"]["complete"])
        answers = iter([empty, day_resp(41, 30)])                    # one bad answer, then a good second try
        st2, _, _ = self.store()
        st2["days"]["2026-11-29"]["complete"] = True
        st2, _ = run(lambda v: next(answers), st2, next_day)
        self.assertEqual(st2["days"]["2026-11-30"]["page_views"], 41)
        quiet, _ = run(empty, {"days": {}}, self.NOW)                # a site nobody visits yet: a real 0
        self.assertEqual(quiet["days"]["2026-11-28"]["page_views"], 0)

    def test_parts_of_an_answer_that_disagree_are_read_again(self):
        """Dec 30: the total came back empty and countries as 100 + 100 while pages and referrers said 116."""
        good, bad = day_resp(116, 59), day_resp(116, 59)
        acct = bad["data"]["viewer"]["accounts"][0]
        acct["total"] = []
        rec = lambda resp: webstats.window_record(resp["data"]["viewer"]["accounts"][0], self.NOW, self.NOW, True, self.NOW)  # noqa: E731
        self.assertEqual(webstats.gaps(rec(good)), ([], []))
        self.assertEqual(webstats.gaps(rec(bad)), (["total"], []))
        st, fetched = webstats.update(2, now=self.NOW, call=fake_call(bad)[0], store={"days": {}}, save=False)
        self.assertEqual((fetched, st["days"]), ([], {}))
        side = day_resp(116, 59, clicks=())                          # Dec 27: 5 taps on the pages, none in the tap list
        side["data"]["viewer"]["accounts"][0]["countries"] = [g("countryName", "US", 100, 100), g("countryName", "BR", 100, 0)]
        self.assertEqual(webstats.gaps(rec(side)), ([], ["taps", "countries"]))
        st, _ = webstats.update(2, now=self.NOW, call=fake_call(side)[0], store={"days": {}}, save=False)
        self.assertEqual(st["days"]["2026-11-28"]["page_views"], 116)   # the page views count, the rest is read again
        _, fetched = webstats.update(2, now=self.NOW, call=fake_call(good)[0], store=st, save=False)
        self.assertEqual(fetched, ["2026-11-27", "2026-11-28", "2026-11-29"])
        self.assertEqual(webstats.gaps(st["days"]["2026-11-28"]), ([], []))

    def test_funnel_reread_changes_only_funnel_rows_of_complete_days(self):
        # Impl 002.2: a page that joins FUNNEL_PATHS gets a before-period of referring-page rows; nothing else changes
        st, _, _ = self.store()
        st["days"]["2026-11-28"]["page_views"] = 999            # stored value must survive the re-read
        self.assertIn("/guides/gta-6-ps5-pro-worth-it/", st["days"]["2026-11-28"]["funnel_paths"])

        def resp(v):
            r = day_resp()
            r["data"]["viewer"]["accounts"][0]["funnel"] = [{"count": 2, "sum": {"visits": 0}, "dimensions": {
                "datetimeHour": "2026-11-28T15:00:00Z", "requestPath": "/guides/gta-6-ps5-pro-worth-it/",
                "refererHost": "vicereplay.com", "refererPath": "/"}}]
            return r
        call, calls = fake_call(resp)
        st, done = webstats.refetch_funnel(3, now=self.NOW, call=call, store=st, save=False)
        self.assertEqual(done, ["2026-11-26", "2026-11-27", "2026-11-28"])   # complete days only, today (partial) skipped
        d = st["days"]["2026-11-28"]
        self.assertEqual(d["page_views"], 999)
        self.assertEqual(d["funnel"][0][1:4], ["/guides/gta-6-ps5-pro-worth-it/", "vicereplay.com", "/"])
        self.assertIn("funnel_reread", d)
        self.assertNotIn("funnel_reread", st["days"]["2026-11-25"])

    def test_sampling_comes_from_cloudflare_metadata(self):
        st, _, _ = self.store(lambda v: day_resp(pv=40, visits=40, sample=10))
        d = st["days"]["2026-11-25"]
        self.assertFalse(d["exact"])
        self.assertEqual(d["confidence_95"]["lower"], 35)
        st, _, _ = self.store(lambda v: day_resp(pv=40, visits=40, sample=1))   # round numbers, but exact
        self.assertTrue(st["days"]["2026-11-25"]["exact"])

    def test_period_and_report_keep_measures_apart(self):
        st, _, _ = self.store()
        p = webstats.period(st, dt.date(2026, 11, 22), dt.date(2026, 11, 28))
        self.assertTrue(p["complete"] and p["exact"])
        self.assertEqual((p["page_views"], p["visits"]), (210, 140))
        self.assertEqual(p["ref_groups"]["Google"], [49, 49])                  # web + Android app together
        self.assertEqual(p["spanish_page_views"], 28)
        text = "\n".join(webstats.report_lines(st, now=self.NOW))
        self.assertIn("last 7 complete days ET (Nov 22-Nov 28)", text)
        self.assertIn("Today (PARTIAL", text)
        self.assertIn("not people", text)
        self.assertIn("unique visitors unavailable", text)
        self.assertIn("affiliate clicks unavailable", text)
        self.assertNotIn(FAKE_ACCT, json.dumps(st))                           # the account ID is never stored

    def test_sweep_spikes_are_flagged_and_verified_sweeps_taken_out(self):
        # Dec 14 breakdown: Dec 1 (crawler) and Dec 6 (ChatGPT audit) were site-wide sweeps, not readers
        def day(pv, noref):
            return {"complete": True, "exact": True, "page_views": pv, "visits": noref, "refs": {"": [noref, noref]},
                    "pages": {}, "window_et": ["", ""]}
        st = {"days": {(dt.date(2026, 11, 20) + dt.timedelta(days=i)).isoformat(): day(25, 10) for i in range(24)}}
        st["days"]["2026-12-06"] = day(134, 112)
        st["days"]["2026-12-01"] = day(91, 20)            # a busy day of internal browsing is not a sweep
        cur = webstats.period(st, dt.date(2026, 12, 6), dt.date(2026, 12, 12))
        prev = webstats.period(st, dt.date(2026, 11, 29), dt.date(2026, 12, 5))
        self.assertEqual([d.isoformat() for d, _, _ in webstats.spike_days(st, dt.date(2026, 11, 29), dt.date(2026, 12, 12))],
                         ["2026-12-06"])
        text = "\n".join(webstats.spike_lines(st, cur, prev, sweeps={}))
        self.assertIn("⚠ Dec 6: 134 page views", text)                         # unexplained: warn, never subtract
        self.assertNotIn("Without verified", text)
        sweeps = {"2026-12-06": {"page_views": 114, "visits": 103, "what": "site audit"}}
        text = "\n".join(webstats.spike_lines(st, cur, prev, sweeps=sweeps))
        self.assertNotIn("⚠", text)
        self.assertIn(f"{cur['page_views'] - 114:,} vs {prev['page_views']:,} page views", text)
        self.assertIn("Dec 6 114 (site audit)", text)
        self.assertEqual(cur["page_views"], 6 * 25 + 134)                       # raw totals are never changed
        stored = webstats.load_sweeps()                                         # the real file parses and has evidence
        self.assertTrue(stored and all(v.get("evidence") and v["page_views"] > 0 for v in stored.values()))
        # Dec 23: a sweep day recorded without "visits" crashed the report (spike_lines subtracts both numbers)
        self.assertTrue(all(isinstance(v.get("visits"), int) and v["visits"] >= 0 for v in stored.values()), stored)

    def test_errors_are_unavailable_not_zero(self):
        call, _ = fake_call({"errors": [{"message": "not authorized for that account"}], "data": None})
        with self.assertRaises(webstats.Unavailable) as e:
            webstats.update(3, now=self.NOW, call=call, store={"days": {}}, save=False)
        self.assertIn("Account Analytics: Read", str(e.exception))
        call, _ = fake_call(day_resp(), accounts=({"id": "a" * 32}, {"id": "b" * 32}))
        with self.assertRaises(webstats.Unavailable):                          # never guess between accounts
            webstats.update(3, now=self.NOW, call=call, store={"days": {}}, save=False)


class Campaigns(unittest.TestCase):
    def test_campaign_paths_cover_every_platform_topic_and_owner_tests(self):
        c = sitelinks.campaign_links()
        for topic in ("map", "tracker", "vehicles", "hardware"):
            for key in ("yt-en", "yt-es", "ig", "ig-es", "igs", "igs-es", "tt", "tt-es", "fb", "fb-es"):
                self.assertIn(f"/v/{topic}-{key}/", c)
            self.assertEqual(c[f"/v/test-{topic}/"]["kind"], "owner-test")
        self.assertEqual(c["/v/tracker-yt-es/"]["target"], "/es/progreso/")
        self.assertEqual(c["/mapa/"]["kind"], "typed")
        self.assertTrue(all(v["target"].startswith("/") for v in c.values()))   # always an existing page on our site

    def test_checkpoints_final_only_when_data_reaches_them(self):
        now = dt.datetime(2026, 11, 29, 20, 0, tzinfo=dt.timezone.utc)
        resp = lambda v: day_resp(clicks=[("2026-11-29T19:00:00Z", "/v/ig/", "m.facebook.com", 3),     # noqa: E731
                                          ("2026-11-29T19:00:00Z", "/v/ig/", "l.instagram.com", 1),
                                          ("2026-11-29T19:00:00Z", "/v/test-tracker/", "", 2)]
                                  if v["s"].startswith("2026-11-29") else [])
        call, _ = fake_call(resp)
        st, _ = webstats.update(14, now=now, call=call, store={"days": {}}, save=False)
        pl = [{"id": "ig", "paths": ["/v/ig/"], "placed_utc": "2026-11-29T19:00:00Z", "where": "bio", "platform": "ig",
               "topic": "site", "lang": "en"}]
        res = webcampaigns.evaluate(st, pl, now=now)
        c24 = res["placements"][0]["checkpoints"]["24h"]
        self.assertEqual((c24["clicks"], c24["final"]), (4, False))
        self.assertEqual(c24["by_source"], {"Facebook": 3, "Instagram": 1})
        self.assertEqual(res["owner_test_clicks"], {"/v/test-tracker/": 2})   # reported apart, not a campaign result
        self.assertIn("so far", webcampaigns.lines(res)[0])



class PartialAndEmptyWindows(unittest.TestCase):
    """Dec 23 (upgrade scan round 2 DH-3): a window whose last day was read at 1:13 PM was called "last 7 complete days
    ... [only 7/7 days stored]" and compared week on week (+82%); an empty store printed "0 page views, 0 visits"."""
    NOW = dt.datetime(2026, 12, 23, 14, 40, tzinfo=dt.timezone.utc)   # 9:40 AM ET: Dec 22 still as read at 1:13 PM

    def day(self, d, complete=True):
        end = "23:59" if complete else "13:13"
        return {"window_et": [f"{d}T00:00-05:00", f"{d}T{end}-05:00"], "complete": complete,
                "read_at_et": f"{d}T{end}-05:00", "exact": True, "page_views": 50, "visits": 40, "bot_page_views": 0,
                "pages": {"/es/guias/mapa-gta-6/": [5, 5]}, "refs": {"": [40, 40]}, "clicks": [], "funnel": [], "events": []}

    def store(self, partial_last):
        last = dt.date(2026, 12, 22)
        return {"days": {(last - dt.timedelta(days=i)).isoformat(): self.day((last - dt.timedelta(days=i)).isoformat(),
                                                                              complete=not (partial_last and i == 0))
                         for i in range(14)}}

    def lines(self, st):
        import tempfile
        from pathlib import Path
        from unittest import mock
        with tempfile.TemporaryDirectory() as d, \
                mock.patch.object(webstats, "SWEEPS", Path(d) / "none.json"):   # no live sweeps file
            return "\n".join(webstats.report_lines(st, now=self.NOW))

    def test_partial_day_is_named_and_not_compared(self):
        p = webstats.period(self.store(True), dt.date(2026, 12, 16), dt.date(2026, 12, 22))
        self.assertEqual(p["partial_days"], [["2026-12-22", "2026-12-22T13:13-05:00"]])
        self.assertEqual(webstats.window_note(p), "; 2026-12-22 still partial (read 1:13 PM ET)")
        text = self.lines(self.store(True))
        self.assertIn("Website, last 7 days ET (Dec 16-Dec 22): 350 page views", text)
        self.assertIn("[2026-12-22 still partial (read 1:13 PM ET)]", text)
        self.assertNotIn("7/7 days stored", text)
        self.assertNotIn("last 7 complete days", text)
        self.assertIn("change not computed (a partial or missing day is never compared with complete days", text)
        self.assertNotIn("change +", text)

    def test_complete_window_is_compared_as_before(self):
        text = self.lines(self.store(False))
        self.assertIn("last 7 complete days ET (Dec 16-Dec 22)", text)
        self.assertIn("change +0% page views, +0% visits", text)
        self.assertEqual(webstats.window_note(webstats.period(self.store(False), dt.date(2026, 12, 16),
                                                              dt.date(2026, 12, 22))), "")

    def test_previous_window_with_gaps_names_the_gap_not_the_data_start(self):
        """Dec 23 (round 2 review, DH-3-b): a previous window after Nov 18 with missing days said "data starts Nov 18"."""
        st = self.store(False)
        for i in range(9, 14):                                  # Dec 9..13 missing: Dec 14-15 left in Dec 9..15
            st["days"].pop((dt.date(2026, 12, 22) - dt.timedelta(days=i)).isoformat())
        text = self.lines(st)
        self.assertIn("Previous 7 days (Dec 9-Dec 15): not comparable (only 2/7 days stored; refreshed by python -m "
                      "studio.webstats in the 1:05 PM report)", text)
        self.assertNotIn("data starts", text)

    def test_no_stored_day_is_unavailable_not_zero(self):
        text = self.lines({"days": {}})
        self.assertIn("Website, last 7 days ET (Dec 16-Dec 22): unavailable (no stored days in 2026-12-16..2026-12-22 ET; "
                      "refreshed by python -m studio.webstats in the 1:05 PM report)", text)
        self.assertNotIn("0 page views", text)
        self.assertNotIn("Visits by source", text)
        self.assertNotIn("Spanish pages: 0", text)


if __name__ == "__main__":
    unittest.main()
