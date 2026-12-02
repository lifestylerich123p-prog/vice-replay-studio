"""Reserve placement safety (owner Dec 2): pure queue planning, idempotence, no slot theft, no uploaded reserves."""
import unittest

from studio import reserve


def q():
    return {"items": [{"slug": "held", "item": "short", "es": ["2026-12-07", "12:30 PM"]},
                      {"slug": "other", "item": "short", "es": ["2026-12-07", "7:00 PM"]}]}


class PlanQueue(unittest.TestCase):
    def test_replace_moves_the_slot_exactly(self):
        new, state = reserve.plan_queue(q(), "res", "es", ("2026-12-07", "12:30 PM"), replace="held")
        self.assertEqual(state, "placed")
        by = {i["slug"]: i for i in new["items"]}
        self.assertNotIn("es", by["held"])
        self.assertEqual(by["res"]["es"], ["2026-12-07", "12:30 PM"])
        self.assertEqual(by["other"]["es"], ["2026-12-07", "7:00 PM"])  # untouched
        self.assertIn("replaced_by", by["held"])

    def test_taken_slot_needs_an_explicit_replace(self):
        with self.assertRaises(ValueError):
            reserve.plan_queue(q(), "res", "es", ("2026-12-07", "12:30 PM"))

    def test_wrong_replace_target_is_refused(self):
        with self.assertRaises(ValueError):
            reserve.plan_queue(q(), "res", "es", ("2026-12-07", "12:30 PM"), replace="other")

    def test_rerun_after_interruption_is_idempotent(self):
        once, _ = reserve.plan_queue(q(), "res", "es", ("2026-12-07", "12:30 PM"), replace="held")
        again, state = reserve.plan_queue(once, "res", "es", ("2026-12-07", "12:30 PM"), replace="held")
        self.assertEqual(state, "already placed")
        self.assertEqual(again, once)

    def test_a_reserve_already_booked_elsewhere_is_not_free(self):
        base = q()
        base["items"].append({"slug": "res", "item": "short", "es": ["2026-12-20", "12:30 PM"]})
        with self.assertRaises(ValueError):
            reserve.plan_queue(base, "res", "es", ("2026-12-07", "12:30 PM"), replace="held")

    def test_input_queue_is_never_mutated(self):
        base = q()
        reserve.plan_queue(base, "res", "es", ("2026-12-07", "12:30 PM"), replace="held")
        self.assertEqual(base, q())


if __name__ == "__main__":
    unittest.main()
