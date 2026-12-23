"""Dec 23 (upgrade scan round 2 DH-6): a campaign checkpoint with no stored data is "no data yet" / "unavailable",
never a FINAL 0 or "0 so far" (studio/webcampaigns.py). Hermetic: synthetic stores, injected clock."""
import datetime as dt
import unittest

from studio import webcampaigns as wc

UTC = dt.timezone.utc


def _day(d, complete=True, clicks=(), read_at=None):
    nxt = (dt.date.fromisoformat(d) + dt.timedelta(days=1)).isoformat()
    row = {"window_et": [f"{d}T00:00-05:00", f"{nxt}T00:00-05:00"], "complete": complete, "clicks": list(clicks),
           "minutes": []}
    if not complete:
        row["read_at_et"] = read_at or f"{d}T12:00-05:00"
    return row


def _store(*days):
    return {"days": {d["window_et"][0][:10]: d for d in days}}


PL = [{"id": "tracker-ig", "paths": ["/v/tracker-ig/"], "placed_utc": "2026-12-10T15:00:00Z", "where": "IG caption",
       "platform": "ig", "topic": "tracker", "lang": "en"}]
NOW = dt.datetime(2026, 12, 23, 14, 40, tzinfo=UTC)


class NoDataIsNotZero(unittest.TestCase):
    def test_empty_store_is_no_data_never_final_zero(self):
        self.assertIsNone(wc.covered_until({"days": {}}))
        res = wc.evaluate({"days": {}}, PL, now=NOW)
        self.assertEqual(res["data_through"], "nothing stored")
        for name, _h in wc.CHECKS:
            c = res["placements"][0]["checkpoints"][name]
            self.assertIsNone(c["clicks"])
            self.assertFalse(c["final"])
            self.assertIn("no data yet (stored data ends nowhere)", c["status"])
        line = wc.lines(res)[0]
        self.assertIn("24h no data yet", line)
        self.assertNotIn("0 likely human", line)
        self.assertNotIn(" raw", line)

    def test_placement_after_the_stored_data_ends(self):
        st = _store(*(_day(f"2026-12-{d:02d}") for d in range(1, 6)))   # Dec 1-5 complete; placed Dec 10
        res = wc.evaluate(st, PL, now=NOW)
        c = res["placements"][0]["checkpoints"]["24h"]
        self.assertIsNone(c["clicks"])
        self.assertIn("no data yet (stored data ends 2026-12-06T00:00-05:00)", c["status"])
        self.assertNotIn("so far", wc.lines(res)[0])

    def test_missing_day_inside_a_window_is_unavailable(self):
        days = [_day(f"2026-12-{d:02d}", clicks=[(f"2026-12-{d:02d}T16:00:00Z", "/v/tracker-ig/", "l.instagram.com", 1)])
                for d in range(9, 20) if d != 12]                       # Dec 12 never stored
        res = wc.evaluate(_store(*days), PL, now=NOW)
        cps = res["placements"][0]["checkpoints"]
        self.assertEqual(cps["24h"]["clicks"], 1)                         # Dec 10 15:00Z .. Dec 11 15:00Z: both stored
        self.assertTrue(cps["24h"]["final"])
        for name in ("72h", "7d"):
            self.assertIsNone(cps[name]["clicks"])
            self.assertIn("day 2026-12-12 not stored", cps[name]["status"])
        line = wc.lines(res)[0]
        self.assertIn("24h 1 likely human / 1 raw", line)
        self.assertIn("72h unavailable: day 2026-12-12 not stored", line)

    def test_an_old_gap_does_not_freeze_later_placements(self):
        days = [_day(f"2026-12-{d:02d}") for d in range(1, 21) if d != 3]  # gap on Dec 3, long before the placement
        self.assertEqual(wc.covered_until(_store(*days)), dt.datetime(2026, 12, 21, 0, 0, tzinfo=dt.timezone(dt.timedelta(hours=-5))))
        c = wc.evaluate(_store(*days), PL, now=NOW)["placements"][0]["checkpoints"]["7d"]
        self.assertEqual((c["clicks"], c["final"]), (0, True))           # measured: a real 0

    def test_partial_day_still_reads_so_far(self):
        days = [_day("2026-12-10"), _day("2026-12-11", complete=False, read_at="2026-12-11T08:00-05:00")]
        res = wc.evaluate(_store(*days), PL, now=NOW)
        c = res["placements"][0]["checkpoints"]["24h"]
        self.assertEqual((c["clicks"], c["final"]), (0, False))
        self.assertEqual(c["so_far_through"], "2026-12-11T08:00-05:00")
        self.assertIn("24h 0 likely human / 0 raw so far", wc.lines(res)[0])

    def test_placement_before_the_store_starts_is_unavailable(self):
        days = [_day(f"2026-12-{d:02d}") for d in range(12, 20)]
        c = wc.evaluate(_store(*days), PL, now=NOW)["placements"][0]["checkpoints"]["24h"]
        self.assertIsNone(c["clicks"])
        self.assertIn("day 2026-12-10 not stored (+1 more)", c["status"])


if __name__ == "__main__":
    unittest.main()
