"""Dec 1: a Short the gate holds keeps its place and number in the map series until it's formally dropped, so the
numbers already rendered on later Shorts (some uploaded) stay right."""
import unittest

from studio import mapseries


class HeldKeepsNumber(unittest.TestCase):
    def test_held_item_keeps_its_slot_in_the_order(self):
        q = [{"slug": "a", "en": ["2026-12-01", "8:00 AM"]},
             {"slug": "held", "en_held": {"slot": ["2026-12-02", "8:00 AM"], "why": "gate hold"}},
             {"slug": "b", "en": ["2026-12-02", "6:00 PM"]}]
        eps = {s: {"series": mapseries.SERIES} for s in ("a", "held", "b")}
        ms = mapseries.members(q, {}, lambda s: eps[s], "en")
        self.assertEqual([(m["slug"], m["n"]) for m in ms], [("a", 1), ("held", 2), ("b", 3)])


if __name__ == "__main__":
    unittest.main()
