"""Experiment readouts (owner Nov 30): variant vs same-day control at 24 h / 72 h / 7 d, fair pairs only, Analytics
lag respected, small samples labelled, swipe-away never invented."""
import datetime as dt
import unittest
from zoneinfo import ZoneInfo

from studio import expreadout as ex

ET = ZoneInfo("America/New_York")
EXP = {"id": "t", "lang": "en", "variable": "opening frame", "experiment_slots": {"2026-12-01": "8:00 AM"},
       "applied": [{"date": "2026-12-01", "slot": "8:00 AM", "change": "already map-first"}]}
QUEUE = [{"slug": "gta6-sahara-arena-where", "item": "short", "en": ["2026-12-01", "8:00 AM"]},
         {"slug": "gta6-sell-jewelry-where", "item": "short", "en": ["2026-12-01", "6:00 PM"]}]
UPLOADS = {"A": {"slug": "gta6-sahara-arena-where", "item": "short"}, "B": {"slug": "gta6-sell-jewelry-where", "item": "short"}}


class Arms(unittest.TestCase):
    def test_variant_and_control_from_slots(self):
        rows = ex.arms(EXP, QUEUE, UPLOADS)
        self.assertIn(("2026-12-01", "variant", "8:00 AM", "gta6-sahara-arena-where", "A"), rows)
        self.assertIn(("2026-12-01", "control", "6:00 PM", "gta6-sell-jewelry-where", "B"), rows)

    def test_fair_pair_rules(self):
        v = {"slug": "gta6-sahara-arena-where", "applied": "already map-first"}
        c = {"slug": "gta6-sell-jewelry-where"}
        self.assertEqual(ex.pair_status(EXP, v, c), "valid")
        self.assertTrue(ex.pair_status(EXP, dict(v, applied="n/a: not a location Short"), c).startswith("excluded"))
        self.assertTrue(ex.pair_status(EXP, {"slug": "gta6-sell-jewelry-where", "applied": ""}, c).startswith("excluded"))


class Measure(unittest.TestCase):
    PUB = dt.datetime(2026, 12, 1, 8, 0, tzinfo=ET)

    def snaps(self):
        u = dt.timezone.utc
        return [(dt.datetime(2026, 12, 1, 12, tzinfo=u), {"A": 50}), (dt.datetime(2026, 12, 2, 14, tzinfo=u), {"A": 150})]

    def test_ages_not_reached_and_analytics_lag(self):
        r = ex.measure("A", self.PUB, self.PUB + dt.timedelta(hours=25), snaps=self.snaps(), analytics=lambda *a: {})
        self.assertEqual(r[72], {"status": "not reached"})
        self.assertTrue(r[24]["analytics"].startswith("pending"))
        self.assertEqual(r[24]["swiped_away"], "Studio only")
        self.assertIsNotNone(r[24]["views"])

    def test_low_view_retention_is_unavailable_not_zero(self):
        a = lambda *_: {"views": 4, "averageViewPercentage": 0, "likes": 1}
        r = ex.measure("A", self.PUB, self.PUB + dt.timedelta(days=5), snaps=[], analytics=a)
        self.assertTrue(str(r[24]["pct_viewed"]).startswith("unavailable"))
        self.assertEqual(r[24]["eng_per_1k"], 250.0)


class Verdict(unittest.TestCase):
    def rows(self, n):
        return [{"arm": arm, "video": f"{arm}{i}", "pair": "valid", "ages": {24: {"views": 10}, 72: {}, 168: {}}}
                for i in range(n) for arm in ("variant", "control")]

    def test_thresholds(self):
        self.assertTrue(ex.summarize(self.rows(3))["verdict"].startswith("insufficient"))
        self.assertTrue(ex.summarize(self.rows(7))["verdict"].startswith("preliminary"))
        self.assertTrue(ex.summarize(self.rows(10))["verdict"].startswith("enough"))

    def test_excluded_pairs_dont_count(self):
        rows = self.rows(6)
        for r in rows[:4]:
            r["pair"] = "excluded (n/a)"
        self.assertEqual(ex.summarize(rows)["variant"]["n"], 4)


if __name__ == "__main__":
    unittest.main()


class Ages(unittest.TestCase):
    def test_readout_covers_24h_72h_7d_and_28d(self):  # owner Dec 1 (Autopilot #7)
        from studio import expreadout
        self.assertEqual(expreadout.AGES, (24, 72, 168, 672))
