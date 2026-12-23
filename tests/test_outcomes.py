import contextlib
import datetime as dt
import unittest
from unittest import mock

from studio import funnel, lessons, outcomes, webstats


def web_store(last, days=10, page_views=40, spanish=3):
    """Dec 23 (upgrade scan CAL-1): a small Cloudflare day store ending at `last` (ET date), so the scorecard tests
    never read content/learn/web-daily.json, whose last stored day ages with the clock (they failed from Dec 30 when
    the store wasn't refreshed for 7 days, and every publish waits on the test suite)."""
    out = {}
    for i in range(days):
        d = (last - dt.timedelta(days=i)).isoformat()
        out[d] = {"complete": True, "exact": True, "page_views": page_views, "visits": page_views - 5, "bot_page_views": 0,
                  "pages": {"/guides/gta-6-map-leonida-places/": [page_views - spanish, page_views - spanish - 5],
                            "/es/guias/mapa-gta-6/": [spanish, spanish]},
                  "refs": {"": [30, 30], "www.youtube.com": [5, 5]}, "clicks": [[d + "T13:00:00Z", "/v/test-x/", "", 1]],
                  "funnel": [], "events": [[d + "T14:00:00Z", "/e/mark/", "/progress/", 2]]}
    return {"source": "test fixture", "days": out}


@contextlib.contextmanager
def fixture_web(store, now=None):
    """Both readers of the store (funnel and guide engagement) get the fixture; `now` fakes funnel's clock."""
    real = funnel.funnel
    with mock.patch.object(webstats, "load", lambda: store), \
            mock.patch.object(funnel, "funnel", lambda *a, **k: real(store, now or k.get("now"))):
        yield


def current_web_store():
    return web_store(webstats.last_complete(None) + dt.timedelta(days=1))


class Outcomes(unittest.TestCase):
    def test_unmeasured_window_is_never_zero(self):
        v = outcomes.tracker_value({"first": "2026-11-22", "last": "2026-11-28", "events": {}})
        self.assertIn("not measured", v)
        self.assertNotIn("0 counted", v)

    def test_measured_window_reports_counts_and_partial_start(self):
        self.assertEqual(outcomes.tracker_value({"first": "2026-11-29", "last": "2026-12-05", "events": {}}), "0 counted")
        v = outcomes.tracker_value({"first": "2026-11-23", "last": "2026-11-29", "events": {"mark": 2}})
        self.assertIn("mark 2", v)
        self.assertIn("partial", v)

    def test_every_row_names_its_source(self):
        with fixture_web(current_web_store()):
            rows = outcomes.scorecard()
        for r in rows:
            self.assertTrue(r["source"], r["outcome"])
            self.assertNotEqual(r["value"], 0, r["outcome"])          # a missing measure says so; never a bare zero
            self.assertNotEqual(str(r["value"]).strip(), "0", r["outcome"])

    def test_no_stored_days_in_the_window_is_unavailable_not_zero(self):
        # Dec 23 (CAL-1): the store stops Dec 22; on Jan 4 the window Dec 28..Jan 3 has no stored day
        jan4 = dt.datetime(2027, 1, 4, 14, 0, tzinfo=dt.timezone.utc)
        with fixture_web(web_store(dt.date(2026, 12, 22)), now=jan4):
            rows = {r["outcome"]: r for r in outcomes.visits_and_referrals()}
        for name in ("Visits (arrivals)", "Referrals", "Spanish page views", "Tracker interactions"):
            self.assertTrue(str(rows[name]["value"]).startswith("unavailable"), (name, rows[name]["value"]))
            self.assertIn("2026-12-28..2027-01-03", rows[name]["value"])
            self.assertNotIn("0 visits", rows[name]["value"])
        self.assertIn("Affiliate clicks -> orders -> commissions", rows)  # the Associates row has its own source

    def test_partly_stored_window_says_so(self):
        dec31 = dt.datetime(2026, 12, 31, 14, 0, tzinfo=dt.timezone.utc)   # window Dec 24..30: 3 days stored
        with fixture_web(web_store(dt.date(2026, 12, 26)), now=dec31):
            rows = {r["outcome"]: r for r in outcomes.visits_and_referrals()}
        self.assertIn("only 3/7 days stored", rows["Visits (arrivals)"]["value"])
        self.assertEqual(rows["Spanish page views"]["value"], "9 (2026-12-24..2026-12-30 ET; only 3/7 days stored)")

    def test_measured_zero_names_its_window(self):
        dec23 = dt.datetime(2026, 12, 23, 14, 0, tzinfo=dt.timezone.utc)
        with fixture_web(web_store(dt.date(2026, 12, 22), spanish=0), now=dec23):
            rows = {r["outcome"]: r for r in outcomes.visits_and_referrals()}
        self.assertEqual(rows["Spanish page views"]["value"], "0 (2026-12-16..2026-12-22 ET)")

    def test_guide_engagement_without_complete_days_is_unavailable(self):
        with fixture_web({"days": {}}):
            row = outcomes.guide_engagement()
        self.assertTrue(row["value"].startswith("unavailable"), row["value"])

    def test_recurrence_rate_waits_for_old_enough_lessons(self):
        self.assertIn("unavailable", lessons.recurrence_rate([{"date": "2999-01-01", "repeats": []}]))
        r = lessons.recurrence_rate([{"date": "2026-01-01", "repeats": [1]}, {"date": "2026-01-01", "repeats": []}])
        self.assertTrue(r.startswith("1/2 (50%)"))


if __name__ == "__main__":
    unittest.main()


class OrganicSearchSnapshotTest(unittest.TestCase):
    """Dec 8: saved snapshots keep 7-day sums under "totals"; a missing page list is unavailable, never 0."""

    def test_totals_snapshot_and_missing_pages_list(self):
        import json as _json
        import tempfile
        from pathlib import Path as _P
        from unittest import mock as _mock
        from studio import outcomes
        with tempfile.TemporaryDirectory() as tmp:
            snap = _P(tmp) / "searchconsole-2026-12-02.json"
            snap.write_text(_json.dumps({"source": "Windsor searchconsole, last_7d",
                                         "totals": {"clicks": 3, "impressions": 95, "queries": 46}}))
            with _mock.patch.object(outcomes, "LEARN", _P(tmp)):
                row = outcomes.organic_search()
        text = _json.dumps(row)
        self.assertIn("3 clicks / 95 impressions", text)
        self.assertNotIn("(28 d): 0", text)
        self.assertIn("no page list", text)
