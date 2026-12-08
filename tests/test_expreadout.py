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

    def test_dict_slot_record_does_not_crash(self):  # Dec 8: a {variant, control, slot} record crashed the readout
        exp = dict(EXP, experiment_slots={"2026-12-01": {"variant": "x", "control": "y", "slot": "8:00 AM"}})
        rows = ex.arms(exp, QUEUE, UPLOADS)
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


class DailyFallback(unittest.TestCase):
    """Owner Dec 7 (pedro-handoff-dec7): missing matched-age snapshots are filled from the existing YouTube Analytics
    daily totals (PT days), labelled, and never turned into zeros."""
    PUB = dt.datetime(2026, 12, 1, 8, 0, tzinfo=ET)  # 5:00 AM PT; the PT day ends 19 h later

    def rows(self):
        return [{"day": "2026-12-01", "views": 190}, {"day": "2026-12-02", "views": 240}, {"day": "2026-12-04", "views": 30}]

    def test_interpolates_between_pt_day_ends(self):
        d = dt.date(2026, 12, 6)
        self.assertEqual(ex.views_from_daily(self.rows(), self.PUB, 19, d), 190)        # exactly the end of PT Dec 1
        self.assertEqual(ex.views_from_daily(self.rows(), self.PUB, 24, d), 240)        # 5 h into PT Dec 2: 190 + 240*5/24
        self.assertEqual(ex.views_from_daily(self.rows(), self.PUB, 72, d), 436)        # Dec 3 no row = 0; 5 h into Dec 4
        self.assertIsNone(ex.views_from_daily(self.rows(), self.PUB, 168, d))           # PT Dec 8 not finished yet
        self.assertEqual(ex.views_from_daily(self.rows(), self.PUB, 168, dt.date(2026, 12, 9)), 460)

    def test_unfinished_days_are_pending_not_zero(self):
        self.assertIsNone(ex.views_from_daily(self.rows(), self.PUB, 72, dt.date(2026, 12, 2)))
        self.assertIsNone(ex.views_from_daily(self.rows(), self.PUB, 24, None))
        self.assertIsNone(ex.views_from_daily([{"day": "bad"}], self.PUB, 24, dt.date(2026, 12, 6)))

    def test_measure_prefers_snapshots_and_labels_the_source(self):
        fn = lambda *a: {}
        fn.daily = lambda vid, pub, h: 999
        snaps = [(dt.datetime(2026, 12, 1, 12, tzinfo=dt.timezone.utc), {"A": 50}),
                 (dt.datetime(2026, 12, 2, 14, tzinfo=dt.timezone.utc), {"A": 150})]
        r = ex.measure("A", self.PUB, self.PUB + dt.timedelta(days=8), snaps=snaps, analytics=fn)
        self.assertEqual(r[24]["views_src"], ex.SRC_SNAP)
        self.assertEqual((r[72]["views"], r[72]["views_src"]), (999, ex.SRC_DAILY))
        fn.daily = lambda vid, pub, h: None
        r = ex.measure("A", self.PUB, self.PUB + dt.timedelta(days=8), snaps=[], analytics=fn)
        self.assertIsNone(r[72]["views"])
        self.assertNotIn("views_src", r[72])


class SaveReadouts(unittest.TestCase):
    def out(self, views, src=None):
        x = {"views": views, "pct_viewed": 70.0}
        if src:
            x["views_src"] = src
        return {"rows": [{"date": "2026-12-01", "arm": "variant", "slug": "s", "video": "A", "ages": {72: x, 168: {"status": "not reached"}}}]}

    def test_unknown_views_are_completed_later_but_numbers_never_overwritten(self):
        exp = {}
        ex.save_readouts(exp, self.out(None))
        self.assertEqual(len(exp["readouts"]), 1)
        self.assertIsNone(exp["readouts"][0]["views"])
        ex.save_readouts(exp, self.out(340, ex.SRC_DAILY))
        self.assertEqual((exp["readouts"][0]["views"], exp["readouts"][0]["views_src"]), (340, ex.SRC_DAILY))
        ex.save_readouts(exp, self.out(999, ex.SRC_SNAP))
        self.assertEqual(exp["readouts"][0]["views"], 340)
        self.assertEqual(len(exp["readouts"]), 1)


class TitlePairs(unittest.TestCase):
    EXP = {"id": "es-title-natural", "lang": "es", "variable": "title",
           "applied": [{"date": "2026-12-03", "slot": "7:00 PM", "slug": "gta6-sell-jewelry-where", "change": "jewelry title"},
                       {"date": "2026-12-03", "slot": "07:00 PM", "slug": "gta6-remote-play-phone", "change": "already natural"}]}

    def test_note_for_the_short_that_aired_wins(self):
        self.assertEqual(ex.applied_change(self.EXP, "2026-12-03", "7:00 PM", "gta6-remote-play-phone"), "already natural")
        self.assertEqual(ex.applied_change(self.EXP, "2026-12-03", "7:00 PM"), "jewelry title")

    def test_control_with_a_natural_title_is_not_a_control(self):
        v = {"slug": "a", "title": "Dónde encontrar el ovni en GTA 6 #GTA6", "applied": "title changed"}
        self.assertEqual(ex.pair_status(self.EXP, v, {"slug": "b", "title": "GTA 6: ¿está HIALEAH en el mapa? 🇨🇺 #GTA6 #Shorts"}), "valid")
        self.assertTrue(ex.pair_status(self.EXP, v, {"slug": "b", "title": "Lugares para meditar en GTA 6 #GTA6"}).startswith("excluded"))
        self.assertTrue(ex.pair_status(self.EXP, dict(v, title="GTA 6: el OVNI 👽 #GTA6 #Shorts"),
                                       {"slug": "b", "title": "X #GTA6 #Shorts"}).startswith("excluded"))


class AppliedRecord(unittest.TestCase):
    def test_variant_without_an_applied_record_is_not_a_fair_pair(self):
        exp = {"id": "en-pinned-guide-link", "variable": "our first comment"}
        self.assertTrue(ex.pair_status(exp, {"slug": "a", "applied": None}, {"slug": "b"}).startswith("excluded (no record"))
        self.assertEqual(ex.pair_status(exp, {"slug": "a", "applied": "comment with the map line posted"}, {"slug": "b"}), "valid")


class ClosedCount(unittest.TestCase):
    def test_learning_metric_counts_closed_and_held_experiments(self):
        from studio import lessons
        reg = {"experiments": [{"id": "a", "status": "closed 2026-12-07: inconclusive"}, {"id": "b", "status": "on hold since"},
                               {"id": "c", "status": "running"}],
               "results": [{"id": "a", "closed": "2026-12-07", "verdict": "inconclusive"}]}
        self.assertEqual(lessons.experiments(reg), "3 experiments registered, 1 closed with a recorded verdict (0 winner), "
                                                   "1 on hold, 1 open (n >= 5 per arm before any winner)")


class PilotBaseline(unittest.TestCase):
    """Owner Dec 7 (pedro-handoff-dec7 #3): a pilot is compared with the channel's own 5 similar-length location Shorts
    at the same ages, never with other kinds of Shorts or ones too young for the 7-day checkpoint."""
    NOW = dt.datetime(2026, 12, 7, 15, tzinfo=ET)

    def pick(self, **kw):
        reg = {f"v{i}": {"slug": f"s{i}", "item": "short"} for i in range(9)}
        reg["pilot"] = {"slug": "pilot", "item": "short"}
        pub = ["2026-11-20", "2026-11-21", "2026-11-22", "2026-11-23", "2026-11-24", "2026-11-25", "2026-11-26",
               "2026-12-03", "2026-11-27"]
        audit = {"shorts": [{"id": f"v{i}", "published": f"{d}T13:00:00+00:00", "visibility": "public"} for i, d in enumerate(pub)]}
        audit["shorts"][6]["visibility"] = "private"
        lengths = {"pilot": 17.0, "s0": 18, "s1": 16, "s2": 17, "s3": 30, "s4": 17.5, "s5": 19, "s6": 17, "s7": 17, "s8": 22}
        return ex.comparables("pilot", "en", self.NOW, reg=reg, audit=audit, lengths=lambda s, l: lengths.get(s),
                              loc=lambda s, l: s != "s5", **kw)

    def test_similar_length_public_location_shorts_old_enough(self):
        rows, length = self.pick()
        self.assertEqual(length, 17.0)
        # s3 too long, s5 not a location Short, s6 private, s8 22 s > +25%; s7 (Dec 3) is old enough for 24 h
        self.assertEqual([r["slug"] for r in rows], ["s7", "s4", "s2", "s1", "s0"])

    def test_length_from_youtube_numbers_when_the_render_is_gone(self):
        reg = {"v1": {"slug": "s1", "item": "short"}}
        audit = {"shorts": [{"id": "v1", "published": "2026-11-30T13:00:00+00:00", "visibility": "public",
                             "avg_sec": 15, "avg_pct": 88.2}]}
        rows, _ = ex.comparables("pilot", "en", self.NOW, reg=reg, audit=audit, length=17.0,
                                 lengths=lambda s, l: None, loc=lambda s, l: True)
        self.assertEqual(rows[0]["length_s"], 17.0)

    def test_at_most_n_most_recent(self):
        rows, _ = self.pick(n=2)
        self.assertEqual([r["slug"] for r in rows], ["s7", "s4"])
