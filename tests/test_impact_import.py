"""Nov 29: Razer (Impact) report import. Synthetic test rows only; nothing here is real revenue."""
import datetime as dt
import tempfile
import unittest
from pathlib import Path

from studio import revenue

TODAY = dt.date(2026, 12, 20)
ACTIONS = ("Action Date,Status,Sale Amount,Payout\n2026-12-01,Approved,100.00,5.00\n2026-12-01,Pending,50.00,2.50\n"
           "2026-12-02,Reversed,80.00,4.00\n2027-01-01,Approved,10.00,1.00\n")
PERF = "Date,Clicks,Actions\n2026-12-01,12,1\n2026-12-02,8,0\n"


def write(text):
    f = Path(tempfile.mkdtemp()) / "r.csv"
    f.write_text(text)
    return f


class ImpactImport(unittest.TestCase):
    def test_actions_report_separates_approved_pending_reversed(self):
        store = {"imports": {}, "days": {}}
        r = revenue.import_impact(write(ACTIONS), today=TODAY, write=False, store=store)
        self.assertEqual(r["kind"], "actions")
        self.assertTrue(any("future" in p for p in r["problems"]))
        s = revenue.impact_summary(store)
        self.assertEqual((s["actions"], s["approved"], s["pending"], s["reversed"]), (3, 1, 1, 1))
        self.assertEqual(s["earnings_approved_usd"], 5.0)
        self.assertEqual(s["earnings_pending_usd"], 2.5)
        self.assertIsNone(s["clicks"])  # an actions export says nothing about clicks: not 0

    def test_performance_report_and_duplicate_file(self):
        store = {"imports": {}, "days": {}}
        f = write(PERF)
        revenue.import_impact(f, today=TODAY, write=False, store=store)
        self.assertEqual(revenue.impact_summary(store)["clicks"], 20)
        self.assertIsNone(revenue.impact_summary(store)["earnings_approved_usd"])
        with self.assertRaises(ValueError):
            revenue.import_impact(f, today=TODAY, write=False, store=store)

    def test_empty_is_unavailable_and_wrong_file_refused(self):
        self.assertIsNone(revenue.impact_summary({"imports": {}, "days": {}}))
        with self.assertRaises(ValueError):
            revenue.parse_impact("name,email\nx,y\n")


class Snapshots(unittest.TestCase):
    def test_snapshot_recorded_once_and_latest_wins(self):
        f = Path(tempfile.mkdtemp()) / "snap.json"
        revenue.add_snapshot("amazon", "Nov", {"clicks": 40, "ordered": 1, "shipped": 0, "earnings": 0.0}, "test", "2026-11-29", f)
        with self.assertRaises(ValueError):
            revenue.add_snapshot("amazon", "Nov", {"clicks": 40, "ordered": 1, "shipped": 0, "earnings": 0.0}, "test", "2026-11-29", f)
        revenue.add_snapshot("amazon", "Dec", {"clicks": 5}, "test", "2026-12-05", f)
        self.assertEqual(revenue.latest_snapshot("amazon", f)["period"], "Dec")
        self.assertIsNone(revenue.latest_snapshot("razer", f))


if __name__ == "__main__":
    unittest.main()
