"""Weekly growth targets (owner Dec 8 'Growth-phase strategy accepted' #6; decision growth-allocation-dec8)."""
import datetime as dt
import json
import unittest
from pathlib import Path

from studio import targets as t

ROOT = Path(__file__).resolve().parent.parent
WEEK = dt.date(2026, 12, 7)           # a Monday
PREV = WEEK - dt.timedelta(days=7)


def day(pages=None, refs=None, complete=True):
    pages = pages or {}
    refs = refs or {}
    return {"window_et": ["", ""], "complete": complete, "read_at_et": "2026-12-01T03:00-05:00", "exact": False,
            "page_views": sum(v[0] for v in pages.values()), "visits": sum(v[1] for v in pages.values()),
            "pages": pages, "refs": refs, "clicks": [], "events": [], "bot_page_views": 0}


def web_store(first, n, **kw):
    return {"days": {(first + dt.timedelta(days=i)).isoformat(): day(**kw) for i in range(n)}}


class Formula(unittest.TestCase):
    def test_ceil_and_min_step(self):
        self.assertEqual(t.target_for("flow", 100, 0.10, 1), 110)
        self.assertEqual(t.target_for("flow", 101, 0.10, 1), 112)       # ceil(111.1)
        self.assertEqual(t.target_for("flow", 0, 0.15, 2), 2)           # tiny base: min_step wins
        self.assertEqual(t.target_for("flow", 20, 0.05, 3), 23)

    def test_missing_baseline_sets_no_target(self):
        self.assertIsNone(t.target_for("flow", None, 0.10, 5))

    def test_floor_milestone_guard_keep_their_bar(self):
        self.assertEqual(t.target_for("floor", 68.5, 0.5, 9), 68.5)
        self.assertEqual(t.target_for("milestone", 1, 0.5, 9), 1)

    def test_status(self):
        self.assertEqual(t.status("flow", 5, None, True), "NO BASELINE")
        self.assertEqual(t.status("flow", None, 10, True), "UNAVAILABLE")   # never scored as zero
        self.assertEqual(t.status("flow", None, 10, False), "PENDING")
        self.assertEqual(t.status("flow", 50, 10, False), "PENDING")        # partial week is never a HIT
        self.assertEqual(t.status("flow", 10, 10, True), "HIT")
        self.assertEqual(t.status("flow", 9, 10, True), "MISS")


class YouTube(unittest.TestCase):
    def store(self, through, n=14, start=PREV - dt.timedelta(days=3)):
        days = {(start + dt.timedelta(days=i)).isoformat(): {"views": 10, "search": 4, "subs_net": 1} for i in range(n)}
        return {"youtube": {"en": {"days": {k: v for k, v in days.items() if k <= through}, "through": through}}}

    def test_window_pending_until_all_days_in(self):
        m = t.yt_window(self.store("2026-12-05"), "en", "views", PREV, PREV + dt.timedelta(days=6))
        self.assertFalse(m["complete"])
        m = t.yt_window(self.store("2026-12-06"), "en", "views", PREV, PREV + dt.timedelta(days=6))
        self.assertTrue(m["complete"])
        self.assertEqual(m["value"], 70)

    def test_window_before_any_data_is_none_not_zero(self):
        m = t.yt_window(self.store("2026-12-05"), "en", "views", WEEK, WEEK + dt.timedelta(days=6))
        self.assertIsNone(m["value"])

    def test_baseline_is_latest_complete_seven_days_not_scaled(self):
        ctx = {"store": self.store("2026-12-05"), "audit": None, "cfg": t.DEFAULT_CFG, "root": ROOT}
        b, where = t.baseline("yt_en_search_views", WEEK, ctx)
        self.assertEqual(b, 28)                                  # 7 days x 4, not 6 days scaled to 7
        self.assertEqual(where, "2026-11-29..2026-12-05")

    def test_fetch_merges_days_and_search(self):
        rows = [{"day": "2026-12-01", "insightTrafficSourceType": "SHORTS", "views": 7},
                {"day": "2026-12-01", "insightTrafficSourceType": "YT_SEARCH", "views": 3}]
        subs = [{"day": "2026-12-01", "subscribersGained": 2, "subscribersLost": 1}]
        rep = lambda tok, **p: rows if "insightTrafficSourceType" in p["dimensions"] else subs  # noqa: E731
        st = {}
        t.fetch_youtube(st, report=rep, tokens={"en": "x"})
        self.assertEqual(st["youtube"]["en"]["days"]["2026-12-01"], {"views": 10, "search": 3, "subs_net": 1})
        self.assertEqual(st["youtube"]["en"]["through"], "2026-12-01")


class Website(unittest.TestCase):
    def test_external_excludes_direct_and_internal_search_and_map(self):
        ws = web_store(PREV, 7, pages={"/guides/gta-6-map-leonida-places/": [5, 2], "/": [9, 9]},
                       refs={"": [10, 10], "vicereplay.com": [4, 0], "www.google.com": [3, 3],
                             "l.instagram.com": [2, 2], "duckduckgo.com": [1, 1]})
        last = PREV + dt.timedelta(days=6)
        self.assertEqual(t.web(ws, "web_external", PREV, last)["value"], 7 * 6)   # google + instagram + ddg
        self.assertEqual(t.web(ws, "web_search", PREV, last)["value"], 7 * 4)     # google + ddg
        self.assertEqual(t.web(ws, "web_map", PREV, last)["value"], 7 * 2)        # landings (visits), not page views
        self.assertTrue(t.web(ws, "web_search", PREV, last)["complete"])

    def test_partial_day_keeps_week_pending(self):
        ws = web_store(PREV, 7, refs={"www.google.com": [1, 1]})
        ws["days"][(PREV + dt.timedelta(days=6)).isoformat()]["complete"] = False
        self.assertFalse(t.web(ws, "web_search", PREV, PREV + dt.timedelta(days=6))["complete"])

    def test_search_hosts(self):
        self.assertTrue(t.is_search("www.google.com.mx"))
        self.assertTrue(t.is_search("search.brave.com"))
        self.assertFalse(t.is_search("l.instagram.com"))


class Money(unittest.TestCase):
    def test_no_covering_import_is_unavailable_never_clicks(self):
        led = {"imports": {}, "records": {}}
        m = t.amazon(led, "earnings", WEEK, WEEK + dt.timedelta(days=6))
        self.assertIsNone(m["value"])
        self.assertIn("clicks are never revenue", m["note"])

    def test_covering_import_counts_shipped_minus_returned(self):
        led = {"imports": {"h": {"kind": "earnings", "range": ["2026-12-01", "2026-12-31"]}},
               "records": {"a": {"kind": "earnings", "date": "2026-12-08", "shipped": 3, "returned": 1, "earnings": 1.5,
                                 "clicks": 99},
                           "b": {"kind": "earnings", "date": "2026-12-20", "shipped": 5, "returned": 0, "earnings": 9.0,
                                 "clicks": 0}}}
        self.assertEqual(t.amazon(led, "shipped", WEEK, WEEK + dt.timedelta(days=6))["value"], 2)
        self.assertEqual(t.amazon(led, "earnings", WEEK, WEEK + dt.timedelta(days=6))["value"], 1.5)


class SiteGuard(unittest.TestCase):
    def health(self, runs, issues=(), at="2026-12-15T12:00+00:00"):
        return {"site_health": {"at": at, "issues": list(issues), "runs": runs}}

    def test_failed_run_in_week_is_zero(self):
        st = self.health([["2026-12-08T10:00:00Z", "success"], ["2026-12-09T10:00:00Z", "failure"]])
        self.assertEqual(t.site_guard(st, WEEK, WEEK + dt.timedelta(days=6))["value"], 0)

    def test_no_runs_is_unavailable_not_fine(self):
        st = self.health([["2026-11-01T10:00:00Z", "success"]])
        self.assertIsNone(t.site_guard(st, WEEK, WEEK + dt.timedelta(days=6))["value"])
        self.assertIsNone(t.site_guard({}, WEEK, WEEK + dt.timedelta(days=6))["value"])

    def test_site_down_issue_open_during_week(self):
        st = self.health([["2026-12-08T10:00:00Z", "success"]],
                         [{"label": "site-down", "created": "2026-12-05T00:00:00Z", "closed": "2026-12-08T01:00:00Z"}])
        self.assertEqual(t.site_guard(st, WEEK, WEEK + dt.timedelta(days=6))["value"], 0)

    def test_clean_week(self):
        st = self.health([["2026-12-08T10:00:00Z", "success"]],
                         [{"label": "site-check", "created": "2026-12-08T00:00:00Z", "closed": None}])
        m = t.site_guard(st, WEEK, WEEK + dt.timedelta(days=6))
        self.assertEqual(m["value"], 1)
        self.assertTrue(m["complete"])


class LongForm(unittest.TestCase):
    """Dec 14: the shops guide was QA-passed and published (Dec 9) from another worker's container, so no local render
    existed and the week scored a false MISS; the gate's record is the evidence when the file isn't here."""
    def setUp(self):
        import tempfile
        self.tmp = Path(tempfile.mkdtemp())
        (self.tmp / "content" / "learn").mkdir(parents=True)

    def approvals(self, recs):
        (self.tmp / "content" / "learn" / "approvals.json").write_text(json.dumps(recs))

    def test_gate_record_counts_when_render_is_elsewhere(self):
        self.approvals({"gta6-x-guide:main:youtube-en": {"state": "PUBLISHED", "video_id": "abc",
                        "history": [["d", "RENDERED", "QA_PASSED", "ok"], ["d", "SCHEDULED", "PUBLISHED", ""]]}})
        m = t.longform("gta6-x-guide", WEEK, WEEK + dt.timedelta(days=6), self.tmp)
        self.assertEqual(m["value"], 1)
        self.assertTrue(m["complete"])

    def test_short_or_unpassed_record_does_not_count(self):
        self.approvals({"gta6-x-guide:short:youtube-en": {"state": "PUBLISHED", "history": [["d", "RENDERED", "QA_PASSED", ""]]},
                        "gta6-x-guide:main:youtube-en": {"state": "BLOCKED", "history": [["d", "RENDERED", "BLOCKED", "QA"]]}})
        self.assertEqual(t.longform("gta6-x-guide", WEEK, WEEK + dt.timedelta(days=6), self.tmp)["value"], 0)

    def test_no_record_no_render(self):
        self.assertEqual(t.longform("gta6-x-guide", WEEK, WEEK + dt.timedelta(days=6), self.tmp)["value"], 0)


class Allocation(unittest.TestCase):
    ALLOC = {"audience_acquisition": 40, "content_quality_retention": 25, "website_traffic_monetization": 20,
             "long_form": 10, "infrastructure": 5}

    def test_report_only_move(self):
        s = t.suggest({"acquisition": {"HIT": 0, "MISS": 3, "other": 0}, "quality": {"HIT": 4, "MISS": 0, "other": 0}},
                      self.ALLOC)
        self.assertIn("move 5 points from content_quality_retention", s)

    def test_needs_two_scored_lines(self):
        s = t.suggest({"acquisition": {"HIT": 0, "MISS": 1, "other": 5}}, self.ALLOC)
        self.assertTrue(s.startswith("no change"))

    def test_config_allocation_sums_to_100_and_rates_cover_flows(self):
        c = json.loads((ROOT / "config" / "channel.json").read_text())
        alloc = {k: v for k, v in c["effort_allocation"].items() if not k.startswith("_")}
        self.assertEqual(sum(alloc.values()), 100)
        self.assertEqual(alloc["audience_acquisition"], 40)
        flows = [k for k, (_a, kind, _l, _s) in t.METRICS.items() if kind in ("flow", "level")]
        for k in flows:
            self.assertIn(k, c["weekly_targets"]["rates"], k)
            self.assertIn(k, c["weekly_targets"]["min_step"], k)


class Store(unittest.TestCase):
    def test_set_and_review_roundtrip(self):
        ws = web_store(PREV, 14, refs={"www.google.com": [2, 2]})
        st = {"weeks": {}, "youtube": {}, "ig_followers": [["2026-12-07T23:00-05:00", 39]]}
        ctx = {"store": st, "audit": None, "cfg": {**t.DEFAULT_CFG, "rates": {"web_search": 0.2, "ig_followers": 0.05},
                                                   "min_step": {"web_search": 3, "ig_followers": 2}, "allocation": {}},
               "root": ROOT, "web": ws, "ledger": {"imports": {}, "records": {}}}
        rec = t.set_targets(WEEK, ctx, now=dt.datetime(2026, 12, 8, 5, tzinfo=dt.timezone.utc))
        self.assertEqual(rec["targets"]["web_search"]["baseline"], 14)
        self.assertEqual(rec["targets"]["web_search"]["target"], 17)
        self.assertIsNone(rec["targets"]["amz_earnings"]["target"])
        self.assertIsNone(rec["targets"]["yt_en_views"]["target"])       # no Analytics stored: no target, not 0
        self.assertEqual(rec["targets"]["ig_followers"]["target"], 41)
        out = t.review(WEEK, ctx)
        self.assertEqual(out["result"]["web_search"]["status"], "MISS")  # 14 < 17
        self.assertEqual(out["result"]["amz_earnings"]["status"], "NO BASELINE")
        self.assertIn("weekly targets", t.brief_line(st, now=dt.datetime(2026, 12, 9, tzinfo=dt.timezone.utc)))


class CohortAuditAge(unittest.TestCase):
    """Dec 23 (upgrade scan round 2 DH-4): with growth-audit.json frozen at Dec 9, every later week's quality lines stayed
    PENDING as "too early"; the note now names the audit's age and says STALE past 48 h (scoring rules unchanged)."""
    SHORTS = [{"id": f"v{i}", "published": f"2026-12-0{i + 1}T12:00:00+00:00", "at_72h": 100 + i, "avg_pct": 60}
              for i in range(5)]
    WK = (dt.date(2026, 11, 30), dt.date(2026, 12, 6))

    def audit(self, at):
        return {"en": {"at": at, "shorts": self.SHORTS, "medians": {"at_72h": 272.0}}}

    def test_stale_audit_says_so_instead_of_too_early(self):
        now = dt.datetime(2026, 12, 23, 14, 0, tzinfo=dt.timezone.utc)
        m = t.cohort(self.audit("2026-12-09T18:14+00:00"), "en", "at_72h", *self.WK, now=now)
        self.assertFalse(m["complete"])                              # Dec 9 is under 72 h after the week: still PENDING
        self.assertIn("13.8 d old: STALE", m["note"])
        self.assertIn("refresh with python -m studio.growth", m["note"])
        self.assertNotIn("too early", m["note"])

    def test_fresh_but_early_audit_keeps_too_early(self):
        now = dt.datetime(2026, 12, 9, 20, 0, tzinfo=dt.timezone.utc)
        m = t.cohort(self.audit("2026-12-09T18:14+00:00"), "en", "at_72h", *self.WK, now=now)
        self.assertIn("too early", m["note"])
        self.assertNotIn("STALE", m["note"])

    def test_complete_week_from_a_late_audit_is_scored_and_dated(self):
        now = dt.datetime(2026, 12, 23, 14, 0, tzinfo=dt.timezone.utc)
        m = t.cohort(self.audit("2026-12-12T18:14+00:00"), "en", "at_72h", *self.WK, now=now)
        self.assertTrue(m["complete"])
        self.assertEqual(m["value"], 102)
        self.assertIn("STALE", m["note"])                            # the value stands; its age is still stated

    def test_missing_audit_date_is_never_complete(self):
        m = t.cohort({"en": {"shorts": self.SHORTS}}, "en", "at_72h", *self.WK)
        self.assertFalse(m["complete"])
        self.assertIsNone(m["value"])
        self.assertIn("date unknown", m["note"])

    def test_floor_baseline_names_the_audit_age(self):
        ctx = {"audit": self.audit("2026-12-09T18:14+00:00"), "store": {}, "cfg": t.DEFAULT_CFG, "root": ROOT}
        b, where = t.baseline("yt_en_cohort_72h", dt.date(2026, 12, 21), ctx)
        self.assertEqual(b, 272.0)
        self.assertIn("growth audit 2026-12-09 18:14 UTC", where)
        self.assertIn("STALE", where)

    def test_given_now_reaches_the_audit_age(self):
        """Dec 23 (round 2 review, DH-4-b): baseline()/measure() dropped `now`, so set_targets/review labelled the
        audit's age by the wall clock. With now 20 h after the audit it is current; 14 d after, STALE."""
        ctx = {"audit": self.audit("2026-12-09T18:14+00:00"), "store": {}, "cfg": t.DEFAULT_CFG, "root": ROOT}
        early = dt.datetime(2026, 12, 10, 14, 14, tzinfo=dt.timezone.utc)
        _, where = t.baseline("yt_en_cohort_72h", dt.date(2026, 12, 14), ctx, now=early)
        self.assertIn("20 h old", where)
        self.assertNotIn("STALE", where)
        m = t.measure("yt_en_cohort_72h", *self.WK, ctx, now=early)
        self.assertNotIn("STALE", m["note"])
        late = dt.datetime(2026, 12, 23, 14, 0, tzinfo=dt.timezone.utc)
        self.assertIn("13.8 d old: STALE", t.measure("yt_en_cohort_72h", *self.WK, ctx, now=late)["note"])


class WebWindowNote(unittest.TestCase):
    def test_partial_day_is_named(self):
        st = web_store(WEEK, 7)
        st["days"][(WEEK + dt.timedelta(days=6)).isoformat()]["complete"] = False
        m = t.web(st, "web_es", WEEK, WEEK + dt.timedelta(days=6))
        self.assertFalse(m["complete"])
        self.assertIn("2026-12-13 still partial (read 3:00 AM ET)", m["note"])
        m = t.web(web_store(WEEK, 3), "web_es", WEEK, WEEK + dt.timedelta(days=6))
        self.assertIn("only 3/7 days stored", m["note"])


# Dec 23 (round 2 review, TEST-a): the guard comes last, so running this file directly runs every class
if __name__ == "__main__":
    unittest.main()
