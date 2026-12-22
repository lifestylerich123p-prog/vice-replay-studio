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

    # Impl 002.1 #1 (Dec 6): held, rejected, cancelled and early-uploaded candidates must not advance the numbering
    def test_parked_replaced_and_paused_items_get_no_number(self):
        # parked (es_parked) / replaced (slot removed) / cancelled items have no slot for that channel; `paused` items
        # live outside "items" and are never passed in
        q = [{"slug": "a", "en": ["2026-12-01", "8:00 AM"]},
             {"slug": "parked", "es_parked": "versus Short parked", "es_parked_note": "x"},
             {"slug": "replaced", "replaced_by": "2026-12-02: b (studio.reserve place)"},
             {"slug": "b", "en": ["2026-12-02", "8:00 AM"]}]
        eps = {s: {"series": mapseries.SERIES} for s in ("a", "parked", "replaced", "b")}
        ms = mapseries.members(q, {"vA": {"slug": "a"}}, lambda s: eps[s], "en")
        self.assertEqual([(m["slug"], m["n"]) for m in ms], [("a", 1), ("b", 2)])

    def test_early_uploaded_then_held_short_releases_its_number(self):
        # uploaded early at 3:45 AM, then held before its slot (private, no publish time): its own private video must
        # not keep the number alive; the next Short that airs takes it
        q = [{"slug": "a", "en": ["2026-12-01", "8:00 AM"]},
             {"slug": "early", "en_held": {"slot": ["2026-12-02", "8:00 AM"], "why": "held after early upload"}},
             {"slug": "b", "en": ["2026-12-03", "8:00 AM"]}]
        eps = {s: {"series": mapseries.SERIES} for s in ("a", "early", "b")}
        ms = mapseries.members(q, {"vA": {"slug": "a"}, "vE": {"slug": "early"}}, lambda s: eps[s], "en")
        self.assertEqual([(m["slug"], m["n"]) for m in ms], [("a", 1), ("b", 2)])

    def test_early_uploaded_scheduled_short_keeps_its_place(self):
        # uploaded early and still booked (scheduled, not yet public): it airs at its slot, so it keeps its number
        q = [{"slug": "a", "en": ["2026-12-01", "8:00 AM"]}, {"slug": "early", "en": ["2026-12-09", "8:00 AM"]},
             {"slug": "b", "en": ["2026-12-10", "8:00 AM"]}]
        eps = {s: {"series": mapseries.SERIES} for s in ("a", "early", "b")}
        ms = mapseries.members(q, {"vA": {"slug": "a"}, "vE": {"slug": "early"}}, lambda s: eps[s], "en")
        self.assertEqual([(m["slug"], m["n"]) for m in ms], [("a", 1), ("early", 2), ("b", 3)])

    def test_spanish_held_private_upload_does_not_raise_the_next_number(self):
        # ES: a held private upload after the last aired Short must not make the next booked Short skip its number
        q = [{"slug": "a", "es": ["2026-12-01", "12:30 PM"]},
             {"slug": "held", "es_held": {"slot": ["2026-12-01", "7:00 PM"], "why": "semantic audit"}},
             {"slug": "b", "es": ["2026-12-03", "7:00 PM"]}]
        eps = {"a": {"series": mapseries.SERIES, "spot_es": 28}, "held": {"series": mapseries.SERIES, "spot_es": 29},
               "b": {"series": mapseries.SERIES}}
        ms = mapseries.members(q, {"vA": {"slug": "a"}, "vH": {"slug": "held"}}, lambda s: eps[s], "es")
        self.assertEqual([(m["slug"], m["n"]) for m in ms], [("a", 28), ("b", 29)])

    def test_spanish_held_upload_before_a_later_aired_short_keeps_the_baked_number(self):
        # ES tattoo case: #29 held private, #30.. already aired with their numbers baked in: nothing renumbers
        q = [{"slug": "a", "es": ["2026-12-01", "12:30 PM"]},
             {"slug": "held", "es_held": {"slot": ["2026-12-01", "7:00 PM"], "why": "semantic audit"}},
             {"slug": "c", "es": ["2026-12-02", "12:30 PM"]}, {"slug": "d", "es": ["2026-12-04", "7:00 PM"]}]
        eps = {"a": {"series": mapseries.SERIES, "spot_es": 28}, "held": {"series": mapseries.SERIES, "spot_es": 29},
               "c": {"series": mapseries.SERIES, "spot_es": 30}, "d": {"series": mapseries.SERIES}}
        up = {"vA": {"slug": "a"}, "vH": {"slug": "held"}, "vC": {"slug": "c"}}
        ms = mapseries.members(q, up, lambda s: eps[s], "es")
        self.assertEqual([(m["slug"], m["n"]) for m in ms], [("a", 28), ("held", 29), ("c", 30), ("d", 31)])

    def test_spanish_placeholder_after_the_last_upload_is_released_too(self):
        q = [{"slug": "a", "es": ["2026-12-01", "7:00 PM"]},
             {"slug": "held", "es_held": {"slot": ["2026-12-02", "7:00 PM"], "why": "gate hold"}},
             {"slug": "b", "es": ["2026-12-03", "7:00 PM"]}]
        eps = dict(self.eps, a={"series": mapseries.SERIES, "spot_es": 5})
        ms = mapseries.members(q, {"vidA": {"slug": "a"}}, lambda s: eps[s], "es")
        self.assertEqual([(m["slug"], m["n"]) for m in ms], [("a", 5), ("b", 6)])

    def test_spanish_held_short_with_no_video_before_later_uploads_leaves_no_gap(self):
        # Dec 22 (audit Q1): black panther (es_held Dec 13, never uploaded in Spanish) floated to max+1 after every
        # upload (42 -> 44 -> 46), so hunting #41, sell-cars #43, sell-jewelry #45 aired and the next booked one was #47
        q = [{"slug": "hunt", "es": ["2026-12-13", "7:00 PM"]},
             {"slug": "panther", "es_held": {"slot": ["2026-12-13", "12:30 PM"], "why": "gate hold"}},
             {"slug": "cars", "es": ["2026-12-15", "12:30 PM"]},
             {"slug": "jewel", "es": ["2026-12-16", "12:30 PM"]},
             {"slug": "ocelot", "es": ["2026-12-24", "7:00 PM"]},
             {"slug": "toros", "es": ["2026-12-25", "7:00 PM"]}]
        eps = {"hunt": {"series": mapseries.SERIES, "spot_es": 41}, "panther": {"series": mapseries.SERIES, "spot_es": 46},
               "cars": {"series": mapseries.SERIES, "spot_es": 42}, "jewel": {"series": mapseries.SERIES, "spot_es": 43},
               "ocelot": {"series": mapseries.SERIES}, "toros": {"series": mapseries.SERIES}}
        up = {"vH": {"slug": "hunt"}}
        for nxt in ("cars", "jewel"):  # each upload: the next booked one is always the highest aired + 1
            ms = mapseries.members(q, up, lambda s: eps[s], "es")
            self.assertNotIn("panther", [m["slug"] for m in ms])
            booked = [m["n"] for m in ms if not m["vid"]]
            self.assertEqual(booked[0], max(m["n"] for m in ms if m["vid"]) + 1)
            up["v" + nxt] = {"slug": nxt}
        ms = mapseries.members(q, up, lambda s: eps[s], "es")
        self.assertEqual([(m["slug"], m["n"]) for m in ms], [("hunt", 41), ("cars", 42), ("jewel", 43), ("ocelot", 44),
                                                              ("toros", 45)])
        # the episode's floated number is not "stale" (it gets one only when it is booked again)
        self.assertEqual([m["slug"] for m in mapseries.stale(ms)], ["ocelot", "toros"])

    def test_spanish_held_short_rebooked_gets_the_next_number_where_it_airs(self):
        q = [{"slug": "a", "es": ["2026-12-01", "7:00 PM"]},
             {"slug": "held", "es": ["2026-12-20", "7:00 PM"]},
             {"slug": "b", "es": ["2026-12-03", "7:00 PM"]}]
        eps = {"a": {"series": mapseries.SERIES, "spot_es": 5}, "held": {"series": mapseries.SERIES, "spot_es": 9},
               "b": {"series": mapseries.SERIES, "spot_es": 6}}
        ms = mapseries.members(q, {"vA": {"slug": "a"}, "vB": {"slug": "b"}}, lambda s: eps[s], "es")
        self.assertEqual([(m["slug"], m["n"]) for m in ms], [("a", 5), ("b", 6), ("held", 7)])


if __name__ == "__main__":
    unittest.main()
