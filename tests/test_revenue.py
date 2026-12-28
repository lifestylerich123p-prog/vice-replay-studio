"""Associates Central report import (owner Phase 8 #11). Synthetic fixtures only: never real revenue."""
import datetime as dt
import tempfile
import unittest
from pathlib import Path

from studio import revenue

EARN = """Fee-Earnings reports from 11-01-2026 to 11-26-2026
Category,Name,ASIN,Seller,Tracking ID,Date Shipped,Price($),Items Shipped,Returns,Revenue($),Ad Fees($),Device Type Group,Direct
Electronics,Example SSD,B0TESTSSD1,Amazon.com,vicereplay-20,2026-11-24 10:00:00,100.00,1,0,100.00,3.00,DESKTOP,Y
Electronics,Example SSD,B0TESTSSD1,Amazon.com,vicereplay-20,2026-11-25 10:00:00,100.00,1,1,0.00,0.00,PHONE,Y
"""
ORDERS = """Fee-Orders reports from 11-01-2026 to 11-26-2026
Category,Name,ASIN,Date,Qty,Price($),Link Type,Tag,Indirect Sales,Device Type Group
Electronics,Example SSD,B0TESTSSD1,2026-11-23 09:00:00,2,100.00,Text,vicereplay-20,No,DESKTOP
Electronics,Example SSD,B0TESTSSD1,2026-12-30 09:00:00,1,100.00,Text,vicereplay-20,No,DESKTOP
"""


class RevenueTest(unittest.TestCase):
    def _file(self, text):
        f = Path(self.d.name) / f"r{len(list(Path(self.d.name).iterdir()))}.csv"
        f.write_text(text)
        return f

    def setUp(self):
        self.d = tempfile.TemporaryDirectory()
        self.led = {"imports": {}, "records": {}}

    def tearDown(self):
        self.d.cleanup()

    def test_earnings_are_shipped_minus_returns_and_orders_stay_separate(self):
        today = dt.date(2026, 11, 26)
        revenue.import_file(self._file(EARN), self.led, today, write=False)
        r = revenue.import_file(self._file(ORDERS), self.led, today, write=False)
        self.assertTrue(any("future" in p or "outside" in p for p in r["problems"]))  # Dec 30 row refused
        s = revenue.summary(self.led)
        self.assertEqual((s["shipped"], s["returned"], s["ordered"]), (2, 1, 2))
        self.assertEqual(s["verified_earnings_usd"], 3.0)

    def test_same_file_twice_is_refused(self):
        f = self._file(EARN)
        revenue.import_file(f, self.led, dt.date(2026, 11, 26), write=False)
        with self.assertRaises(ValueError):
            revenue.import_file(f, self.led, dt.date(2026, 11, 26), write=False)

    def test_nothing_imported_means_unavailable(self):
        self.assertIsNone(revenue.summary(self.led))

    def test_not_a_report(self):
        with self.assertRaises(ValueError):
            revenue.parse("hello,world\n1,2\n")

    def test_expenses_unverified_is_never_zero_and_groups_stay_apart(self):
        import json
        p = Path(self.d.name) / "costs.json"
        p.write_text(json.dumps({"direct": [{"item": "domain", "amount_usd": 12.0}, {"item": "host", "amount_usd": None}],
                                 "shared": [{"item": "AI plan", "amount_usd": 50.0}]}))
        e = revenue.expenses(p)
        self.assertIsNone(e["direct"]["total_usd"])          # one unverified amount: no total, never 0
        self.assertEqual(e["direct"]["verified"], 1)
        self.assertEqual(e["shared"]["total_usd"], 50.0)      # shared never added into direct
        self.assertIsNone(revenue.expenses(Path(self.d.name) / "missing.json"))

    def test_real_register_has_no_invented_amounts(self):
        import json
        d = json.loads(revenue.COSTS.read_text())
        for it in d["direct"] + d["shared"]:
            if it.get("amount_usd") is not None:
                self.assertTrue(it.get("basis"), f"{it['item']}: an amount needs a basis (bill/statement)")


class SiteClickCount(unittest.TestCase):
    """Dec 23 (upgrade scan round 2 DH-8): the report showed the on-page affiliate click count (live since Dec 9) as
    "Not available (the site has no click tracking)". Synthetic stores, fixed clock; never the live store."""
    NOW = dt.datetime(2026, 12, 23, 14, 40, tzinfo=dt.timezone.utc)   # last complete ET day: Dec 22

    def _store(self, days):
        return {"days": {d: {"complete": True, "events": ev} for d, ev in days.items()}}

    def test_measured_days_are_counted_and_labelled(self):
        st = self._store({"2026-12-21": [["2026-12-21T15:00:00Z", "/e/aff/", "/gear/", 1]],
                          "2026-12-22": [["2026-12-22T15:00:00Z", "/e/affrz/", "/gear/", 2]],
                          "2026-12-15": [["2026-12-15T15:00:00Z", "/e/aff/", "/gear/", 9]]})   # outside the 7 days
        line = revenue.site_clicks_line(st, self.NOW)
        self.assertIn("Amazon 1, Razer 2", line)
        self.assertIn("2026-12-21..2026-12-22; 2 of 7 complete days measured", line)
        self.assertIn("never revenue", line)
        self.assertIn("not Amazon's clicks", line)
        self.assertNotIn("no click tracking", line)

    def test_no_measured_day_is_not_measured_never_zero(self):
        line = revenue.site_clicks_line({"days": {"2026-12-20": {"complete": True}}}, self.NOW)   # read without events
        self.assertIn("not measured yet", line)
        self.assertNotIn("Amazon 0", line)
        early = revenue.site_clicks_line({"days": {}}, dt.datetime(2026, 12, 5, 15, 0, tzinfo=dt.timezone.utc))
        self.assertIn("not measured (the on-page affiliate click count starts 2026-12-09)", early)

    def test_unreadable_store_is_unavailable(self):
        self.assertIn("): not measured yet", revenue.site_clicks_line({"days": None}, self.NOW))   # empty days: not 0
        from unittest import mock
        from studio import webstats
        with mock.patch.object(webstats, "load", side_effect=ValueError("broken json")):
            self.assertEqual(revenue.site_clicks_line(None, self.NOW),
                             "Clicks counted on vicereplay.com itself: unavailable (ValueError)")

    def test_report_uses_the_count(self):
        from unittest import mock
        from studio import webstats
        st = self._store({"2026-12-22": [["2026-12-22T15:00:00Z", "/e/aff/", "/guides/gta-6-pc-specs/", 3]]})
        with mock.patch.object(webstats, "load", return_value=st), \
                mock.patch.object(revenue, "impact_summary", return_value=None), \
                mock.patch.object(revenue, "summary", return_value=None), \
                mock.patch.object(revenue, "latest_snapshot", return_value=None), \
                mock.patch.object(revenue, "expenses", return_value=None):
            out = revenue.report(now=self.NOW)
        self.assertIn("Clicks counted on vicereplay.com itself (2026-12-22..2026-12-22; 1 of 7 complete days measured)", out)
        self.assertIn("Amazon 3, Razer 0", out)
        self.assertNotIn("no click tracking", out)

    def test_zero_counted_never_reads_as_zero_clicks(self):
        """Dec 28: the stores showed clicks on days our count had none (L-aff-count-misses-dec28)."""
        from studio.sitelinks import AFF_COUNT_NOTE
        st = self._store({"2026-12-22": []})
        self.assertIn("0 here is not proof of 0 clicks", AFF_COUNT_NOTE)
        line = revenue.site_clicks_line(st, self.NOW)
        self.assertIn("Amazon 0, Razer 0", line)
        self.assertIn(AFF_COUNT_NOTE, line)

    def test_razer_dashboard_reading_is_shown(self):
        from unittest import mock
        rec = {"merchant": "razer", "period": "P", "as_of": "2026-01-02", "source": "synthetic", "clicks": 7, "conversions": 0}
        with mock.patch.object(revenue, "latest_snapshot", side_effect=lambda m, *a: rec if m == "razer" else None):
            out = revenue.report(now=self.NOW)
        self.assertIn("dashboard snapshot 2026-01-02 (P; synthetic): clicks 7 · conversions 0 · pending Not available", out)


if __name__ == "__main__":
    unittest.main()
