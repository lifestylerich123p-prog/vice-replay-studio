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


class ByDay(unittest.TestCase):
    def test_only_date_keyed_experiments_of_one_channel(self):
        # Dec 31: the test week (slots per Short, both languages) stopped the whole readout with a KeyError
        self.assertTrue(ex.by_day({"lang": "en", "experiment_slots": {"2026-12-01": "8:00 AM"}}))
        self.assertFalse(ex.by_day({"lang": "en+es (evaluated separately)", "experiment_slots": {"gta6-x": {"en": "2026-12-30 3:00 PM"}}}))
        self.assertFalse(ex.by_day({"lang": "en", "experiment_slots": {"gta6-x": {"en": "2026-12-30 3:00 PM"}}}))
        self.assertFalse(ex.by_day({"lang": "en"}))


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


class SnapshotGap(unittest.TestCase):
    """Dec 21 (lesson L-snapshot-gap, repeat): no snapshots Dec 17-19 (Claude usage outage) left the 7 d cells of the
    Dec 10-12 pairs and the 24 h cells of the Dec 18 ES pair empty. A missed snapshot day must fill from data we have
    (an unchanged count, YouTube Analytics daily totals per channel), labelled by source, or say "pending" /
    "unavailable" with the reason; never 0, never a guess. No network: Analytics is mocked."""
    U = dt.timezone.utc
    NOW = dt.datetime(2026, 12, 21, 19, 10, tzinfo=ET)
    BEFORE, AFTER = dt.datetime(2026, 12, 16, 17, 40, tzinfo=U), dt.datetime(2026, 12, 20, 11, 24, tzinfo=U)

    def test_unchanged_count_across_a_gap_is_exact_and_labelled(self):
        snaps = [(self.BEFORE, {"A": 100}), (self.AFTER, {"A": 100})]
        r = ex.measure("A", dt.datetime(2026, 12, 12, 8, 0, tzinfo=ET), self.NOW, snaps=snaps, analytics=None)
        self.assertEqual((r[168]["views"], r[168]["views_src"]), (100, ex.SRC_FLAT))
        self.assertNotIn("views_status", r[168])

    def test_changed_count_across_a_gap_stays_empty_with_its_bounds(self):
        snaps = [(self.BEFORE, {"A": 1134}), (self.AFTER, {"A": 1140})]
        r = ex.measure("A", dt.datetime(2026, 12, 12, 18, 0, tzinfo=ET), self.NOW, snaps=snaps, analytics=None)
        self.assertIsNone(r[168]["views"])
        self.assertNotIn("views_src", r[168])
        self.assertTrue(r[168]["views_status"].startswith(ex.NO_ANALYTICS))
        self.assertIn("1134-1140", r[168]["views_status"])

    def test_still_zero_at_a_later_snapshot_means_zero_not_missing(self):
        pub = dt.datetime(2026, 12, 18, 19, 0, tzinfo=ET)
        r = ex.measure("B", pub, self.NOW, snaps=[(self.AFTER, {"B": 0})], analytics=None)
        self.assertEqual((r[24]["views"], r[24]["views_src"]), (0, ex.SRC_FLAT))
        r = ex.measure("B", pub, self.NOW, snaps=[(self.AFTER, {"B": 2})], analytics=None)
        self.assertIsNone(r[24]["views"])
        self.assertIn("0-2", r[24]["views_status"])

    def _fake_report(self, per_video):
        def report(tok, **p):
            assert tok == "tok-es"  # the Spanish channel's own key
            if "filters" not in p:  # channel days: newest returned = Dec 19 (partial), so finished through Dec 18
                return [{"day": f"2026-12-{d}", "views": 100} for d in range(14, 20)]
            vid = p["filters"].split("==")[1]
            return per_video.get(vid, []) if p.get("dimensions") == "day" else []
        return report

    def test_missed_snapshot_days_fill_from_analytics_or_say_pending(self):
        from unittest import mock
        days = {10: 3, 11: 2, 12: 1, 13: 1, 14: 1, 15: 1, 16: 1, 17: 0, 18: 0, 19: 0}
        per_video = {"V10": [{"day": f"2026-12-{d}", "views": v} for d, v in days.items()],
                     "V12": [{"day": f"2026-12-{d}", "views": v} for d, v in days.items() if d >= 12]}
        snaps = [(self.BEFORE, {"V10": 9, "V12": 111}), (self.AFTER, {"V10": 10, "V12": 140})]
        with mock.patch("studio.youtube_upload.channel_ids", return_value={"en": "UC-EN", "es": "UC-ES"}), \
                mock.patch("studio.youtube_upload.token_for", lambda cid, prefer: {"UC-ES": "tok-es"}[cid]), \
                mock.patch("studio.retention.report", self._fake_report(per_video)):
            fn = ex._analytics_fn("es")
            # Dec 10 7 PM ET: 7 d = PT Dec 17 4 PM, inside the finished days: exact cumulative 10 from Analytics
            r10 = ex.measure("V10", dt.datetime(2026, 12, 10, 19, 0, tzinfo=ET), self.NOW, snaps=snaps, analytics=fn)
            # Dec 12 7 PM ET: 7 d = PT Dec 19, which Analytics hasn't finished: pending with the snapshot bounds
            r12 = ex.measure("V12", dt.datetime(2026, 12, 12, 19, 0, tzinfo=ET), self.NOW, snaps=snaps, analytics=fn)
        self.assertEqual((r10[168]["views"], r10[168]["views_src"]), (10, ex.SRC_DAILY))
        self.assertIsNone(r12[168]["views"])
        self.assertEqual(r12[168]["views_status"], "pending: Analytics has finished PT days through 2026-12-18; "
                                                   "this age needs PT 2026-12-19 (snapshots bound it to 111-140)")

    def test_a_channel_without_a_key_does_not_stop_the_readout(self):
        from unittest import mock

        def no_key(cid, prefer):
            raise SystemExit(f"No saved YouTube key (YT_*REFRESH_TOKEN) belongs to channel {cid}.")
        with mock.patch("studio.youtube_upload.channel_ids", return_value={"en": "UC-EN", "es": "UC-ES"}), \
                mock.patch("studio.youtube_upload.token_for", no_key):
            fn = ex._analytics_fn("es")  # used to raise SystemExit and end the whole readout (both channels)
        self.assertIn("ES channel", fn.unavailable)
        r = ex.measure("V", dt.datetime(2026, 12, 12, 19, 0, tzinfo=ET), self.NOW, snaps=[], analytics=fn)
        self.assertIsNone(r[168]["views"])
        self.assertTrue(r[168]["views_status"].startswith("unavailable"))
        self.assertTrue(r[168]["analytics"].startswith("unavailable"))
        self.assertNotIn("pct_viewed", r[168])  # never "<10 views" or 0 for a read that didn't happen

    def test_medians_use_same_day_pairs_only(self):
        rows = [{"date": "d1", "arm": "variant", "video": "a", "pair": "valid", "ages": {168: {"views": 10}}},
                {"date": "d1", "arm": "control", "video": "b", "pair": "valid", "ages": {168: {"views": 20}}},
                {"date": "d2", "arm": "variant", "video": "c", "pair": "valid", "ages": {168: {"views": None}}},
                {"date": "d2", "arm": "control", "video": "d", "pair": "valid", "ages": {168: {"views": 100}}}]
        s = ex.summarize(rows)
        self.assertEqual((s["variant"]["views_168h"], s["control"]["views_168h"], s["pairs_168h"]), (10, 20, 1))
        self.assertEqual((s["variant"]["n"], s["control"]["n"]), (2, 2))

    def test_saved_empty_cell_keeps_its_reason_until_filled(self):
        def out(x):
            return {"rows": [{"date": "2026-12-12", "arm": "variant", "slug": "s", "video": "A", "ages": {168: x}}]}
        exp = {}
        ex.save_readouts(exp, out({"views": None, "views_status": "pending: needs PT 2026-12-19"}))
        self.assertEqual(exp["readouts"][0]["views_status"], "pending: needs PT 2026-12-19")
        ex.save_readouts(exp, out({"views": 1137, "views_src": ex.SRC_DAILY}))
        self.assertEqual((exp["readouts"][0]["views"], exp["readouts"][0]["views_src"]), (1137, ex.SRC_DAILY))
        self.assertNotIn("views_status", exp["readouts"][0])
        ex.save_readouts(exp, out({"views": 5, "views_src": ex.SRC_SNAP, "analytics": "unavailable: no key"}))
        self.assertEqual(exp["readouts"][0]["views"], 1137)


class CheckerDec21(unittest.TestCase):
    """Dec 21 checker on the snapshot-gap backfill: unavailable data never overwrites or stands in for measured data.
    (1) --baseline --save without a key (or --offline) leaves pilot-baselines.json unchanged; (2) an --offline --save
    stores no checkpoint without its Analytics fields; (3) a keyless run still completes stored empty view cells from
    our snapshots; (4) an Analytics daily total outside our snapshot bounds is a contradiction, never a number."""
    U = dt.timezone.utc
    NOW = dt.datetime(2026, 12, 21, 19, 10, tzinfo=ET)
    BEFORE, AFTER = dt.datetime(2026, 12, 16, 17, 40, tzinfo=U), dt.datetime(2026, 12, 20, 11, 24, tzinfo=U)
    STORED = {"gta6-sell-cars-where": {"en": {"n": 5, "medians": {"engaged_24h": {"median": 51, "n": 5},
                                                                  "pct_viewed_24h": {"median": 81.0, "n": 5}}}}}

    def _main(self, argv, token_for, report=None):
        import contextlib
        import io
        import json
        import tempfile
        from pathlib import Path
        from unittest import mock
        tmp = Path(tempfile.mkdtemp())
        learn = tmp / "content" / "learn"
        learn.mkdir(parents=True)
        (learn / "pilot-baselines.json").write_text(json.dumps(self.STORED))
        pub = dt.datetime.now(ET) - dt.timedelta(days=12)  # every baseline checkpoint is past Analytics' lag
        comp = lambda slug, lang, now, n=5, length=None, **kw: (
            [{"slug": "s1", "video": "V1", "title": "t", "published": pub, "length_s": 17.0}], 17.0)
        buf = io.StringIO()
        with mock.patch.object(ex, "ROOT", tmp), mock.patch.object(ex, "LEARN", learn), \
                mock.patch.object(ex, "comparables", comp), mock.patch("studio.growth.snapshots", return_value=[]), \
                mock.patch("studio.youtube_upload.channel_ids", return_value={"en": "UC-EN", "es": "UC-ES"}), \
                mock.patch("studio.youtube_upload.token_for", token_for), \
                mock.patch("studio.retention.report", report or (lambda *a, **k: [])), contextlib.redirect_stdout(buf):
            rc = ex.main(argv)
        return rc, json.loads((learn / "pilot-baselines.json").read_text()), buf.getvalue()

    @staticmethod
    def _no_key(cid, prefer):
        raise SystemExit(f"No saved YouTube key (YT_*REFRESH_TOKEN) belongs to channel {cid}.")

    def test_baseline_save_without_a_key_leaves_the_stored_baseline_unchanged(self):
        rc, data, printed = self._main(["--baseline", "gta6-sell-cars-where", "--lang", "en", "--save"], self._no_key)
        self.assertEqual(rc, 1)
        self.assertEqual(data, self.STORED)
        self.assertIn("NOT saved", printed)
        self.assertIn("no YouTube Analytics for the EN channel", printed)

    def test_offline_baseline_save_is_refused_too(self):
        rc, data, printed = self._main(["--baseline", "gta6-sell-cars-where", "--lang", "en", "--save", "--offline"],
                                       lambda cid, prefer: "tok")
        self.assertEqual(rc, 1)
        self.assertEqual(data, self.STORED)
        self.assertIn("--offline", printed)

    def test_baseline_save_with_analytics_still_saves(self):
        def report(tok, **p):
            if p.get("dimensions") == "insightTrafficSourceType":
                return [{"views": 60, "insightTrafficSourceType": "YT_SEARCH"}]
            if p.get("dimensions") == "day":
                return []
            return [{"views": 60, "engagedViews": 45, "averageViewPercentage": 82.0, "averageViewDuration": 14,
                     "subscribersGained": 1, "likes": 3, "comments": 0, "shares": 0}]
        rc, data, printed = self._main(["--baseline", "gta6-sell-cars-where", "--lang", "en", "--save"],
                                       lambda cid, prefer: "tok", report)
        self.assertEqual(rc, 0)
        self.assertEqual(data["gta6-sell-cars-where"]["en"]["medians"]["engaged_24h"], {"median": 45, "n": 1})
        self.assertIn("saved:", printed)

    def test_offline_save_stores_no_checkpoint_without_its_analytics(self):
        pub = dt.datetime(2026, 12, 10, 8, 0, tzinfo=ET)
        snaps = [(dt.datetime(2026, 12, 11, 12, tzinfo=self.U), {"A": 50}), (dt.datetime(2026, 12, 11, 14, tzinfo=self.U), {"A": 60})]
        ages = ex.measure("A", pub, self.NOW, snaps=snaps, analytics=None)
        self.assertEqual(ages[24]["analytics"], ex.OFFLINE)
        self.assertEqual(ages[24]["views_src"], ex.SRC_SNAP)

        def out(ages):
            return {"rows": [{"date": "2026-12-10", "arm": "variant", "slug": "s", "video": "A", "ages": ages}]}
        exp = {}
        ex.save_readouts(exp, out(ages))
        self.assertEqual(exp["readouts"], [])  # used to store {views, views_src} that no later run completes
        online = {24: {"views": ages[24]["views"], "views_src": ex.SRC_SNAP, "engaged": 40, "pct_viewed": 80.0, "subs": 1}}
        ex.save_readouts(exp, out(online))
        self.assertEqual((exp["readouts"][0]["engaged"], exp["readouts"][0]["pct_viewed"], exp["readouts"][0]["subs"]),
                         (40, 80.0, 1))

    def test_keyless_run_still_fills_stored_empty_views_from_snapshots(self):
        def out(x, h=168):
            return {"rows": [{"date": "2026-12-12", "arm": "control", "slug": "s", "video": "A", "ages": {h: x}}]}
        pending = "pending: Analytics has finished PT days through 2026-12-18; this age needs PT 2026-12-19"
        exp = {"readouts": [{"date": "2026-12-12", "arm": "control", "slug": "s", "video": "A", "age": 168,
                             "views": None, "views_status": pending, "engaged": 30}]}
        keyless = "unavailable: no YouTube Analytics for the ES channel this run (no key)"
        ex.save_readouts(exp, out({"views": None, "analytics": keyless,
                                   "views_status": "unavailable: our snapshots don't bracket this age; no key"}))
        self.assertEqual(exp["readouts"][0]["views_status"], pending)  # a keyless run's reason is about the run
        ex.save_readouts(exp, out({"views": 100, "views_src": ex.SRC_FLAT, "analytics": keyless}))
        self.assertEqual((exp["readouts"][0]["views"], exp["readouts"][0]["views_src"]), (100, ex.SRC_FLAT))
        self.assertNotIn("views_status", exp["readouts"][0])
        ex.save_readouts(exp, out({"views": 7, "views_src": ex.SRC_SNAP, "analytics": keyless}, h=72))
        self.assertEqual(len(exp["readouts"]), 1)  # no new checkpoint from a run without Analytics

    def test_daily_total_outside_the_snapshot_bounds_is_a_contradiction_not_a_number(self):
        pub = dt.datetime(2026, 12, 12, 18, 0, tzinfo=ET)  # 7 d = Dec 19 11 PM UTC, inside the Dec 16 -> Dec 20 gap
        snaps = [(self.BEFORE, {"A": 1134}), (self.AFTER, {"A": 1140})]
        fn = lambda *a: {}
        for daily, ok in ((1100, False), (1141, False), (1134, True), (1137, True), (1140, True)):
            fn.daily = lambda vid, p, h, d=daily: d
            r = ex.measure("A", pub, self.NOW, snaps=snaps, analytics=fn)[168]
            if ok:
                self.assertEqual((r["views"], r["views_src"]), (daily, ex.SRC_DAILY))
            else:
                self.assertIsNone(r["views"])
                self.assertNotIn("views_src", r)
                self.assertEqual(r["views_status"], f"unavailable: Analytics daily total {daily} contradicts our "
                                                    f"snapshots (snapshots bound it to 1134-1140)")
        fn.daily = lambda vid, p, h: 1100  # no later snapshot: the earlier one is still a floor
        r = ex.measure("A", pub, self.NOW, snaps=snaps[:1], analytics=fn)[168]
        self.assertIsNone(r["views"])
        self.assertIn("contradicts our snapshots (snapshots: at least 1134)", r["views_status"])
        fn.daily = lambda vid, p, h: 1500
        self.assertEqual(ex.measure("A", pub, self.NOW, snaps=snaps[:1], analytics=fn)[168]["views"], 1500)
        s = ex.summarize([{"date": "d", "arm": "variant", "video": "A", "pair": "valid",
                           "ages": {168: ex.measure("A", pub, self.NOW, snaps=snaps, analytics=type(
                               "F", (), {"__call__": lambda self, *a: {}, "daily": lambda self, *a: 1100})())}},
                          {"date": "d", "arm": "control", "video": "B", "pair": "valid", "ages": {168: {"views": 100}}}])
        self.assertEqual(s["pairs_168h"], 0)  # the contradicted cell never enters a matched pair


class PilotBaselineAuditAge(unittest.TestCase):
    """Dec 23 (round 2 review, DH-4): comparables come from growth-audit.json, which stayed at Dec 9 for two weeks; the
    baseline now names the audit's date and age and says STALE past 48 h. Temp LEARN folder: no live files."""
    NOW = dt.datetime(2026, 12, 23, 10, 0, tzinfo=ET)

    def run_baseline(self, audit_file=None, **kw):
        import json
        import tempfile
        from pathlib import Path
        from unittest import mock
        with tempfile.TemporaryDirectory() as d, mock.patch.object(ex, "LEARN", Path(d)):
            if audit_file is not None:
                (Path(d) / "growth-audit.json").write_text(json.dumps(audit_file))
            return ex.baseline("pilot", "en", now=self.NOW, snaps=[], length=17.0, reg={},
                               lengths=lambda s, l: None, loc=lambda s, l: True, **kw)

    def test_stale_audit_is_named_with_its_age(self):
        b = self.run_baseline({"en": {"at": "2026-12-09T18:14+00:00", "shorts": []}})
        self.assertTrue(b["audit_stale"])
        self.assertIn("growth-audit.json (growth audit 2026-12-09 18:14 UTC, 13.9 d old: STALE", b["comparables_from"])
        self.assertIn("python -m studio.growth", b["comparables_from"])
        self.assertIn("Shorts published after it can't be picked", b["comparables_from"])

    def test_fresh_audit_passed_in_is_dated_not_stale(self):
        b = self.run_baseline(audit={"at": "2026-12-23T13:05+00:00", "shorts": []})
        self.assertFalse(b["audit_stale"])
        self.assertIn("2 h old", b["comparables_from"])
        self.assertNotIn("STALE", b["comparables_from"])

    def test_missing_audit_is_unknown_and_stale(self):
        b = self.run_baseline()
        self.assertTrue(b["audit_stale"])
        self.assertIn("date unknown", b["comparables_from"])


# Dec 23 (round 2 review, TEST-a): the guard comes last, so running this file directly runs every class
if __name__ == "__main__":
    unittest.main()
