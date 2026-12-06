"""Dec 1: a Short the gate holds keeps its place and number in the map series, so the numbers already rendered on
later Shorts (some uploaded) stay right. Dec 5: only while a later member is already uploaded; otherwise the held Short
releases its number to the Short that actually airs (no gap nothing forces, the promised "SPOT #N NEXT" is kept)."""
import unittest

from studio import mapseries


class HeldKeepsNumber(unittest.TestCase):
    q = [{"slug": "a", "en": ["2026-12-01", "8:00 AM"]},
         {"slug": "held", "en_held": {"slot": ["2026-12-02", "8:00 AM"], "why": "gate hold"}},
         {"slug": "b", "en": ["2026-12-02", "6:00 PM"]}]
    eps = {s: {"series": mapseries.SERIES} for s in ("a", "held", "b")}

    def _n(self, uploads, lang="en", q=None):
        return [(m["slug"], m["n"]) for m in mapseries.members(q or self.q, uploads, lambda s: self.eps[s], lang)]

    def test_held_item_keeps_its_number_when_a_later_short_is_uploaded(self):
        up = {"vidA": {"slug": "a"}, "vidB": {"slug": "b"}}
        self.assertEqual(self._n(up), [("a", 1), ("held", 2), ("b", 3)])

    def test_held_item_releases_its_number_when_nothing_later_is_uploaded(self):
        self.assertEqual(self._n({"vidA": {"slug": "a"}}), [("a", 1), ("b", 2)])
        self.assertEqual(self._n({}), [("a", 1), ("b", 2)])

    def test_booking_a_held_short_gives_it_the_number_where_it_airs(self):
        q = [self.q[0], {"slug": "held", "en": ["2026-12-20", "8:00 AM"]}, self.q[2]]
        self.assertEqual(self._n({"vidA": {"slug": "a"}}, q=q), [("a", 1), ("b", 2), ("held", 3)])

    def test_uploaded_short_numbered_without_the_placeholder_keeps_its_number(self):
        # Dec 6 regression: white-fox + black-panther held (Dec 5), military-base-jets rendered as #14 and uploaded
        # on Dec 6; the placeholders must not push it (and every booked Short after it) up by two
        q = [{"slug": "a", "en": ["2026-12-04", "8:00 AM"]},
             {"slug": "fox", "en_held": {"slot": ["2026-12-05", "6:00 PM"], "why": "gate hold"}},
             {"slug": "panther", "en_held": {"slot": ["2026-12-05", "6:00 PM"], "why": "gate hold"}},
             {"slug": "jets", "en": ["2026-12-07", "6:00 PM"]},
             {"slug": "red", "en": ["2026-12-08", "8:00 AM"]},
             {"slug": "stanier", "en": ["2026-12-08", "6:00 PM"]}]
        eps = {"a": {"series": mapseries.SERIES, "spot": 1}, "fox": {"series": mapseries.SERIES, "spot": 2},
               "panther": {"series": mapseries.SERIES, "spot": 3}, "jets": {"series": mapseries.SERIES, "spot": 2},
               "red": {"series": mapseries.SERIES, "spot": 3}, "stanier": {"series": mapseries.SERIES, "spot": 4}}
        ms = mapseries.members(q, {"vA": {"slug": "a"}, "vJ": {"slug": "jets"}}, lambda s: eps[s], "en")
        self.assertEqual([(m["slug"], m["n"]) for m in ms], [("a", 1), ("jets", 2), ("red", 3), ("stanier", 4)])
        self.assertEqual(mapseries.stale(ms), [])

    def test_placeholder_kept_when_the_later_upload_shows_the_gap(self):
        eps = {"a": {"series": mapseries.SERIES, "spot": 1}, "held": {"series": mapseries.SERIES, "spot": 2},
               "b": {"series": mapseries.SERIES, "spot": 3}}
        ms = mapseries.members(self.q, {"vA": {"slug": "a"}, "vB": {"slug": "b"}}, lambda s: eps[s], "en")
        self.assertEqual([(m["slug"], m["n"]) for m in ms], [("a", 1), ("held", 2), ("b", 3)])

    def test_spanish_placeholder_after_the_last_upload_is_released_too(self):
        q = [{"slug": "a", "es": ["2026-12-01", "7:00 PM"]},
             {"slug": "held", "es_held": {"slot": ["2026-12-02", "7:00 PM"], "why": "gate hold"}},
             {"slug": "b", "es": ["2026-12-03", "7:00 PM"]}]
        eps = dict(self.eps, a={"series": mapseries.SERIES, "spot_es": 5})
        ms = mapseries.members(q, {"vidA": {"slug": "a"}}, lambda s: eps[s], "es")
        self.assertEqual([(m["slug"], m["n"]) for m in ms], [("a", 5), ("b", 6)])


if __name__ == "__main__":
    unittest.main()
