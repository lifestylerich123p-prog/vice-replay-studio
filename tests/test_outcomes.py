import unittest

from studio import lessons, outcomes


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
        for r in outcomes.scorecard():
            self.assertTrue(r["source"], r["outcome"])
            self.assertNotEqual(r["value"], 0, r["outcome"])          # a missing measure says so; never a bare zero

    def test_recurrence_rate_waits_for_old_enough_lessons(self):
        self.assertIn("unavailable", lessons.recurrence_rate([{"date": "2999-01-01", "repeats": []}]))
        r = lessons.recurrence_rate([{"date": "2026-01-01", "repeats": [1]}, {"date": "2026-01-01", "repeats": []}])
        self.assertTrue(r.startswith("1/2 (50%)"))


if __name__ == "__main__":
    unittest.main()
