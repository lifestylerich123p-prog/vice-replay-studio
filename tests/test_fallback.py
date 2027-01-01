"""Outage dry-run (Dec 21, docs/OUTAGE-RESILIENCE-2026-12-20.md item 3): it only reads and reports. Slots come from the
gate's config, booked + uploaded items come first, free slots take reserves oldest first, an empty pool is a GAP, and
anything the gate says that the fallback can't fix itself is a HOLD (never a looser rule)."""
import datetime as dt
import re
import unittest
from pathlib import Path

from studio import fallback as F
from studio import keycheck as K

ROOT = Path(__file__).resolve().parent.parent
NOW = dt.datetime(2026, 12, 21, 3, 0, tzinfo=F.ET)
TIMES = {"en": ["6:00 PM", "8:00 AM"], "es": ["12:30 PM", "7:00 PM"]}


def queue(*items):
    return {"items": list(items), "paused": [{"slug": "paused-one", "en": ["2026-12-22", "8:00 AM"]}]}


class TimelineTest(unittest.TestCase):
    def test_slots_are_in_time_order_per_day(self):
        s = F.slots(dt.date(2026, 12, 21), 2, TIMES["en"])
        self.assertEqual(s, [("2026-12-21", "8:00 AM"), ("2026-12-21", "6:00 PM"),
                             ("2026-12-22", "8:00 AM"), ("2026-12-22", "6:00 PM")])

    def test_uploaded_booked_reserve_then_gap(self):
        q = queue({"slug": "a", "item": "short", "en": ["2026-12-21", "8:00 AM"]},
                  {"slug": "b", "item": "short", "en": ["2026-12-21", "6:00 PM"]})
        regs = {"en": {"vid1": {"slug": "a", "item": "short"}}, "es": {}}
        res = {"reserves": {"r2:en": {"registered": "2026-12-10"}, "r1:en": {"registered": "2026-12-01"},
                            "used:en": {"registered": "2026-11-01", "placed": "2026-12-01"},
                            "b:en": {"registered": "2026-11-02"}}}  # b is booked: never counted twice
        tl = F.timeline(q, regs, res, dt.date(2026, 12, 21), 2, NOW, TIMES)["en"]
        self.assertEqual([(r["kind"], r["slug"]) for r in tl],
                         [("uploaded", "a"), ("booked", "b"), ("reserve", "r1"), ("reserve", "r2")])
        tl3 = F.timeline(q, regs, res, dt.date(2026, 12, 21), 3, NOW, TIMES)["en"]
        self.assertEqual(tl3[-1]["kind"], "gap")
        self.assertEqual(F.cover(tl3), (4, 2.0))

    def test_paused_items_and_past_slots_are_not_coverage(self):
        q = queue({"slug": "a", "item": "short", "es": ["2026-12-21", "12:30 PM"]})
        late = dt.datetime(2026, 12, 21, 13, 0, tzinfo=F.ET)
        tl = F.timeline(q, {"en": {}, "es": {}}, {}, dt.date(2026, 12, 21), 2, late, TIMES)
        self.assertEqual(tl["es"][0]["kind"], "passed")
        self.assertNotIn("paused-one", [r["slug"] for r in tl["en"]])
        self.assertEqual(F.cover(tl["es"])[0], 0)  # a passed slot is skipped, then the first gap ends the run

    def test_eligible_set_narrows_the_pool(self):
        res = {"reserves": {"ok:es": {"registered": "1"}, "bad:es": {"registered": "0"}}}
        tl = F.timeline(queue(), {"en": {}, "es": {}}, res, dt.date(2026, 12, 22), 1, NOW, TIMES,
                        eligible={"en": set(), "es": {"ok"}})
        self.assertEqual([r["slug"] for r in tl["es"]], ["ok", None])

    def test_a_hold_ends_the_cover(self):
        rows = [{"kind": "booked", "holds": []}, {"kind": "booked", "holds": ["QA"]}, {"kind": "reserve"}]
        self.assertEqual(F.cover(rows), (1, 0.5))


class RecheckReportTest(unittest.TestCase):
    def setUp(self):
        """Dec 23 (round 2 review, tests-depend-on-real-episode): live_checks needs ROOT/episodes/<slug>.json; a stub in
        a temp ROOT, so an archived real episode never turns these into 'episode file missing' failures."""
        import json
        import tempfile
        from unittest import mock
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        (Path(tmp.name) / "episodes").mkdir()
        (Path(tmp.name) / "episodes" / "gta6-ocelot-jugular-where.json").write_text(json.dumps({"slug": "stub"}))
        patcher = mock.patch.object(F, "ROOT", Path(tmp.name))
        patcher.start()
        self.addCleanup(patcher.stop)

    def test_blocked_pages_are_told_apart_from_changed_pages(self):
        """Dec 23 first GitHub rehearsal: 95 of 120 quotes found from GitHub's runner (109 here). The dry-run now says
        which pages could not be read there, so a blocked site isn't mistaken for a page that changed."""
        from unittest import mock
        from studio import approvals, sourcecheck
        rows = [{"url": "https://game8.co/a", "status": "blocked", "found": False},
                {"url": "https://vgc.example/b", "status": "readable", "found": False},
                {"url": "https://ok.example/c", "status": "readable", "found": True}]
        tl = {"en": [{"kind": "booked", "slug": "gta6-ocelot-jugular-where", "slot": ["2026-12-24", "8:00 AM"]}]}
        due = ["facts last re-checked 2026-12-21: re-check within 2 days of the slot"]  # Dec 23 (round 2 F2): due
        with mock.patch.object(approvals, "checks", return_value=([], due, {})), \
             mock.patch.object(sourcecheck, "verify_episode", return_value=rows):
            out = F.live_checks(tl, NOW, recheck=True)
        rc = out["en"][0]["recheck"]
        self.assertEqual(rc["not_found"], ["https://game8.co/a", "https://vgc.example/b"])
        self.assertEqual(rc["unreadable"], {"https://game8.co/a": "blocked"})
        self.assertTrue(out["en"][0]["holds"][-1].startswith("machine re-check would fail today: 2 of 3"))

    ROWS = [{"url": "https://game8.co/a", "status": "error-202", "found": False},
            {"url": "https://game8.co/a", "status": "error-202", "found": False},
            {"url": "https://ok.example/c", "status": "readable", "found": True}]

    def _live(self, kind, review):
        from unittest import mock
        from studio import approvals, sourcecheck
        tl = {"es": [{"kind": kind, "slug": "gta6-ocelot-jugular-where", "slot": ["2026-12-24", "7:00 PM"]}]}
        with mock.patch.object(approvals, "checks", return_value=([], review, {})), \
             mock.patch.object(sourcecheck, "verify_episode", return_value=self.ROWS):
            return F.live_checks(tl, NOW, recheck=True)["es"][0]

    def test_the_recheck_hold_only_where_the_run_does_the_recheck(self):
        """Dec 23 (upgrade scan round 2 F2): run() machine re-checks a booked Short only when its 2-day fact re-check is
        due (else the gate decides), and always before placing a reserve. The dry-run says the same: a miss on a booked
        Short with fresh facts is information, not a HOLD."""
        r = self._live("booked", [])
        self.assertEqual(r["holds"], [])
        self.assertFalse(r["recheck"]["due"])
        self.assertEqual(r["recheck"]["not_found"], ["https://game8.co/a", "https://game8.co/a"])
        self.assertEqual(F.cover([r]), (1, 0.5))
        rep = F.report({"start": "2026-12-24", "days": 1, "rev": None,
                        "langs": {"es": {"rows": [r], "covered_slots": 1, "days_of_cover": 0.5}}})
        self.assertIn("info: 2 of 3 quotes not found today; no machine re-check is due for it, so the gate decides", rep)
        r = self._live("booked", ["facts last re-checked 2026-12-29 without reading the pages again: 1 claim(s) (x)"])
        self.assertTrue(r["recheck"]["due"])
        self.assertTrue(r["holds"][-1].startswith("machine re-check would fail today: 2 of 3"))
        r = self._live("reserve", [])  # a reserve is always re-checked before studio.reserve place
        self.assertTrue(r["holds"][-1].startswith("machine re-check would fail today: 2 of 3"))

    def test_a_failed_recheck_holds_the_other_channels_booked_twin_too(self):
        """Dec 23 (round 2 review, F2-dryrun-twin-mismatch): run() holds BOTH channels of an episode when one channel's
        machine re-check fails (shared evidence). The dry-run holds the twin's booked row too, within the upload horizon
        of each other, instead of counting it as covered."""
        from unittest import mock
        from studio import approvals, sourcecheck
        slug = "gta6-ocelot-jugular-where"
        due = ["facts last re-checked 2026-12-21: re-check within 2 days of the slot"]

        def checks(ep, item, platform, slot, now, run_gate=False):
            return [], (due if platform == "youtube-es" else []), {}   # only the ES row's re-check is due
        tl = {"en": [{"kind": "booked", "slug": slug, "slot": ["2026-12-24", "8:00 AM"]},
                     {"kind": "booked", "slug": slug, "slot": ["2026-12-27", "8:00 AM"]}],   # 3 days apart: not held
              "es": [{"kind": "booked", "slug": slug, "slot": ["2026-12-24", "7:00 PM"]}]}
        with mock.patch.object(approvals, "checks", side_effect=checks), \
             mock.patch.object(sourcecheck, "verify_episode", return_value=self.ROWS):
            out = F.live_checks(tl, NOW, recheck=True)
        es, en, far = out["es"][0], out["en"][0], out["en"][1]
        self.assertTrue(es["holds"][-1].startswith("machine re-check would fail today: 2 of 3"))
        self.assertFalse(en["recheck"]["due"])
        self.assertEqual(en["holds"], ["held with its twin: machine re-check would fail today on its ES booked row "
                                       "2026-12-24 7:00 PM (2 of 3 quotes not found)"])
        self.assertEqual(far["holds"], [])
        self.assertEqual(F.cover(out["en"]), (0, 0))
        rep = F.report({"start": "2026-12-24", "days": 1, "rev": None,
                        "langs": {"en": {"rows": [en], "covered_slots": 0, "days_of_cover": 0}}})
        self.assertIn("HOLD: held with its twin", rep)
        self.assertNotIn("so the gate decides", rep)  # never "the gate decides" for a row the run holds
        # without --recheck nothing is known about the pages: no twin hold is invented
        tl2 = {"en": [{"kind": "booked", "slug": slug, "slot": ["2026-12-24", "8:00 AM"]}],
               "es": [{"kind": "booked", "slug": slug, "slot": ["2026-12-24", "7:00 PM"]}]}
        with mock.patch.object(approvals, "checks", side_effect=checks):
            out2 = F.live_checks(tl2, NOW, recheck=False)
        self.assertEqual(out2["en"][0]["holds"], [])

    def test_the_recheck_records_every_pages_status_and_quotes(self):
        """Dec 23 (upgrade scan round 2 F4): successes too, per page, for the rehearsal's per-host readability line."""
        r = self._live("booked", [])
        self.assertEqual(r["recheck"]["read"], {"https://game8.co/a": {"status": "error-202", "quotes": 2, "found": 0},
                                                "https://ok.example/c": {"status": "readable", "quotes": 1, "found": 1}})


class ClassifyTest(unittest.TestCase):
    def test_routine_steps_vs_holds(self):
        steps, holds = F.classify(["no rendered video x-short.mp4", "sources: a claim is reported, not confirmed"],
                                  ["facts last re-checked 2026-12-18: re-check within 2 days of the slot",
                                   "the test suite hasn't passed on the current code (python -m studio.approvals tests)"])
        self.assertEqual(len(steps), 3)
        self.assertEqual(holds, ["sources: a claim is reported, not confirmed"])

    def test_title_mismatch_is_a_hold_unless_the_render_is_stale(self):
        msg = "rendered title 'A' differs from the episode's 'B': re-render"
        self.assertEqual(F.classify([msg], [])[1], [msg])
        self.assertEqual(F.classify([msg], [], "stale-package")[1], [])

    def test_never_looser_than_the_gate(self):
        for msg in ("already uploaded (registry)", "the slot 2026-12-21 8:00 AM has passed: never post a missed slot "
                    "automatically", "auto-publishing is paused (owner)", "QA: black frames"):
            self.assertEqual(F.classify([msg], [])[1], [msg], msg)


class ReadOnlyTest(unittest.TestCase):
    SRC = (ROOT / "studio" / "fallback.py").read_text()
    # Dec 22: the dry-run part stays read-only; the real run (owner decision backup-publisher-dec22) lives after this marker
    DRY = SRC.split("# ---------------------------------------------------------------- Dec 22: the real fallback run")[0]
    RUN = SRC[len(DRY):]

    def test_dryrun_part_never_writes_uploads_or_uses_keys(self):
        self.assertTrue(self.RUN)
        bad = re.findall(r"write_text|\.write\(|\b_save\(|\bevaluate\(|apply=True|youtube_es|studio\.ship|"
                         r"\bupload\(|publock|\bplace\(|\brestore\(", self.DRY)
        self.assertEqual(bad, [])
        self.assertIn("apply=False", self.DRY)

    def test_run_part_uploads_only_through_the_same_gated_commands(self):
        """No direct uploader, no YouTube call, no key handling: only the Claude run's own commands (gate, lock,
        duplicate guard live inside them)."""
        bad = re.findall(r"youtube_es|youtube_upload|studio\.ship|\bupload\(|os\.environ|REFRESH_TOKEN|\bevaluate\(|"
                         r"--no-verify|\bforce\s*=\s*True", self.RUN)
        self.assertEqual(bad, [])
        for cmd in ('"studio.spend", "upload"', '"studio.approvals", "verify", "--fix"', '"studio.reserve", "place"',
                    '"studio.mapseries", "sync"'):
            self.assertIn(cmd, self.RUN)

    def test_replay_reads_git_without_checkout(self):
        self.assertRegex(self.SRC, r'"git", "-C", str\(root\), "show"')
        self.assertNotRegex(self.SRC, r'"checkout"|"reset"|"stash"')


if __name__ == "__main__":
    unittest.main()


class FallbackRunTest(unittest.TestCase):
    """Dec 22 (owner "Do what you think best", decision backup-publisher-dec22): the GitHub Actions fallback runs only
    when Claude's publish run left no log line today, honours the emergency stop and the publish lock, re-checks facts
    by machine (a full pass or a HOLD, never a downgrade), then runs the same upload command as the Claude run."""

    def setUp(self):
        import tempfile
        self.tmp = tempfile.TemporaryDirectory()
        self.alerts = Path(self.tmp.name) / "ops-alerts.jsonl"

    def tearDown(self):
        self.tmp.cleanup()

    def _alerts(self, *lines):
        import json
        self.alerts.write_text("".join(json.dumps(x) + "\n" for x in lines) + "not json\n")

    def test_claude_ran_counts_only_todays_claude_line(self):
        self._alerts({"at": "2026-12-21T04:00:00-05:00", "job": "publish-run", "by": "worker"},
                     {"at": "2026-12-22T05:55:00-05:00", "job": "publish-run", "by": F.FALLBACK_BY},
                     {"at": "2026-12-22T04:02:00-05:00", "job": "nightly-prep", "by": "worker"})
        self.assertIsNone(F.claude_ran(dt.date(2026, 12, 22), self.alerts))
        self._alerts({"at": "2026-12-22T04:00:00-05:00", "job": "publish-run", "by": "worker"})
        self.assertEqual(F.claude_ran(dt.date(2026, 12, 22), self.alerts)["by"], "worker")
        # a UTC timestamp after midnight UTC but still the previous ET day is the previous day
        self._alerts({"at": "2026-12-22T03:00:00+00:00", "job": "publish-run", "by": "worker"})
        self.assertIsNone(F.claude_ran(dt.date(2026, 12, 22), self.alerts))

    def test_should_run_rules(self):
        now = dt.datetime(2026, 12, 22, 5, 50, tzinfo=F.ET)
        free = lambda root: ("", {})
        none = lambda: []
        self._alerts()
        self.assertEqual(F.should_run(now, lock_reader=free, alerts=self.alerts, stop={}, holds_reader=none)[:2],
                         (True, "Claude's publish run left no log line and took no lock today"))
        self.assertFalse(F.should_run(now, lock_reader=free, alerts=self.alerts, stop={"stopped": True},
                                      holds_reader=none)[0])
        self._alerts({"at": "2026-12-22T04:00:00-05:00", "job": "publish-run", "by": "worker"})
        self.assertFalse(F.should_run(now, lock_reader=free, alerts=self.alerts, stop={}, holds_reader=none)[0])
        self.assertTrue(F.should_run(now, force=True, lock_reader=free, alerts=self.alerts, stop={}, holds_reader=none)[0])
        held = lambda root: ("abc", {"act": "hold", "holder": "otherhost:1", "what": "upload",
                                     "t": "2026-12-22T10:40:00Z", "expires": "2026-12-22T11:40:00Z"})
        ok, why, alarm = F.should_run(now, force=True, lock_reader=held, alerts=self.alerts, stop={}, holds_reader=none)
        self.assertFalse(ok)
        self.assertFalse(alarm)
        self.assertIn("publish lock", why)

    def test_a_claude_run_that_uploaded_but_never_logged_keeps_the_fallback_out(self):
        """Dec 22 review: Claude's log line comes at the END of its run; its lock hold is pushed BEFORE the first
        upload. A hold today (ET) = Claude uploaded (or is uploading): never a second publisher."""
        now = dt.datetime(2026, 12, 22, 5, 50, tzinfo=F.ET)
        free = lambda root: ("", {})
        self._alerts()
        hist = lambda: ["2026-12-22T08:56:08+00:00\tpublish lock: free (spend upload)",
                        "2026-12-22T08:46:23+00:00\tpublish lock: hold (spend upload)",
                        "2026-12-21T08:46:22+00:00\tpublish lock: hold (spend upload)"]
        ok, why, alarm = F.should_run(now, lock_reader=free, alerts=self.alerts, stop={}, holds_reader=hist)
        self.assertEqual((ok, alarm), (False, False))
        self.assertIn("03:46 ET", why)
        # yesterday's hold, or a hold just after midnight UTC that is still yesterday in ET, doesn't count
        old = lambda: ["2026-12-22T03:00:00+00:00\tpublish lock: hold (spend upload)"]
        self.assertTrue(F.should_run(now, lock_reader=free, alerts=self.alerts, stop={}, holds_reader=old)[0])
        # history unreadable: don't run, and say so loudly
        ok, why, alarm = F.should_run(now, lock_reader=free, alerts=self.alerts, stop={}, holds_reader=lambda: None)
        self.assertEqual((ok, alarm), (False, True))
        # an unreadable lock is an alarm too
        from studio import publock

        def boom(root):
            raise publock.Refused("network")
        self.assertEqual(F.should_run(now, lock_reader=boom, alerts=self.alerts, stop={}, holds_reader=lambda: [])[::2],
                         (False, True))

    def test_should_run_refuses_before_claudes_deadline_unless_forced(self):
        """Dec 23 (upgrade scan CAL-2/GHA-2): a retry GitHub starts after midnight ET, yesterday's late run, or a manual
        dispatch before 05:30 ET would race Claude's own 3:45 AM run (not logged or locked yet): never, unless forced."""
        free = lambda root: ("", {})
        none = lambda: []
        self._alerts()
        h, m = F.claude_deadline()
        for hh, mm in ((0, 40), (3, 50), (4, 0), (h, m - 1) if m else (h - 1, 59)):
            ok, why, alarm = F.should_run(dt.datetime(2026, 12, 22, hh, mm, tzinfo=F.ET), lock_reader=free,
                                          alerts=self.alerts, stop={}, holds_reader=none)
            self.assertEqual((ok, alarm), (False, False), (hh, mm))
            self.assertIn(f"before Claude's publish-run deadline ({h:02d}:{m:02d} ET)", why)
        at = dt.datetime(2026, 12, 22, h, m, tzinfo=F.ET)
        self.assertTrue(F.should_run(at, lock_reader=free, alerts=self.alerts, stop={}, holds_reader=none)[0])
        early = dt.datetime(2026, 12, 22, 4, 0, tzinfo=F.ET)
        self.assertTrue(F.should_run(early, force=True, lock_reader=free, alerts=self.alerts, stop={}, holds_reader=none)[0])
        # a UTC time is judged in ET: 09:20 UTC in winter is 4:20 AM EST, before the deadline
        utc = dt.datetime(2026, 12, 22, 9, 20, tzinfo=dt.timezone.utc)
        self.assertFalse(F.should_run(utc, lock_reader=free, alerts=self.alerts, stop={}, holds_reader=none)[0])
        # the emergency stop is still reported first
        self.assertIn("emergency stop", F.should_run(early, lock_reader=free, alerts=self.alerts, stop={"stopped": True},
                                                     holds_reader=none)[1])

    def test_the_deadline_is_the_heartbeats_own(self):
        import json
        import tempfile
        ops = json.loads((ROOT / "config" / "operators.json").read_text())
        by = next(j["by"] for j in ops["expected_jobs"] if j["job"] == "publish-run")
        self.assertEqual(F.claude_deadline(), tuple(int(x) for x in by.split(":")))
        with tempfile.TemporaryDirectory() as d:
            (Path(d) / "config").mkdir()
            self.assertEqual(F.claude_deadline(Path(d)), (5, 30))  # file missing: the constant
            for body in ("not json", '{"expected_jobs": [{"job": "publish-run", "by": "25:99"}]}',
                         '{"expected_jobs": [{"job": "nightly-prep", "by": "04:30"}]}'):
                (Path(d) / "config" / "operators.json").write_text(body)
                self.assertEqual(F.claude_deadline(Path(d)), (5, 30), body)
            (Path(d) / "config" / "operators.json").write_text('{"expected_jobs": [{"job": "publish-run", "by": "06:15"}]}')
            self.assertEqual(F.claude_deadline(Path(d)), (6, 15))

    def test_a_second_run_the_same_day_after_a_fallback_upload_is_a_no_op(self):
        """Dec 23 (retry crons): the fallback's own log line never counts as Claude's, but its upload step pushed a
        lock hold, so every later start that day (a retry, a late duplicate) stays out."""
        free = lambda root: ("", {})
        self._alerts({"at": "2026-12-22T06:12:00-05:00", "job": F.FALLBACK_JOB, "by": F.FALLBACK_BY, "what": "ran"})
        hist = lambda: ["2026-12-22T11:20:41+00:00\tpublish lock: free (spend upload)",
                        "2026-12-22T11:05:02+00:00\tpublish lock: hold (spend upload)"]
        for t in (dt.time(8, 25), dt.time(11, 30), dt.time(14, 40), dt.time(23, 50)):
            ok, why, alarm = F.should_run(dt.datetime.combine(dt.date(2026, 12, 22), t, tzinfo=F.ET), lock_reader=free,
                                          alerts=self.alerts, stop={}, holds_reader=hist)
            self.assertEqual((ok, alarm), (False, False), t)
            self.assertIn("06:05 ET", why)
        # and the run itself then writes nothing (no second log line, no command)
        from unittest import mock
        before = self.alerts.read_text()
        with mock.patch.object(F, "ALERTS", self.alerts):
            code, s = F.run(dt.datetime(2026, 12, 22, 11, 30, tzinfo=F.ET), runner=lambda *a, **k: 1 / 0,
                            gate=lambda now, force: F.should_run(now, force, lock_reader=free, alerts=self.alerts,
                                                                 stop={}, holds_reader=hist))
        self.assertEqual((code, s["ran"]), (0, False))
        self.assertEqual(self.alerts.read_text(), before)

    def _episode(self, claims):
        import json
        root = Path(self.tmp.name)
        (root / "episodes").mkdir(exist_ok=True)
        (root / "episodes" / "x.json").write_text(json.dumps({"slug": "x", "claims": claims}))
        return root

    def test_machine_recheck_holds_unquoted_claims_and_missing_quotes_without_writing(self):
        calls = []

        def verify(found):
            def f(slug, apply=False, refresh=False):
                calls.append((apply, refresh))
                return [{"url": "u1", "found": True}, {"url": "u2", "found": found}]
            return f
        root = self._episode([{"claim": "a", "evidence": [{"url": "u1"}]}])
        ok, why = F.machine_recheck("x", verify(True), root)
        self.assertFalse(ok)
        self.assertIn("no quoted source", why)
        self.assertEqual(calls, [])
        root = self._episode([{"claim": "a", "evidence": [{"url": "u1", "quote": "q"}]},
                              {"claim": "b", "evidence": [{"url": "u2", "quote": "r"}]}])
        ok, why = F.machine_recheck("x", verify(False), root)
        self.assertFalse(ok)
        self.assertIn("1 of 2 quotes not found", why)
        self.assertEqual(calls, [(False, True)])  # read-only: a blocked site never downgrades our evidence
        calls.clear()
        ok, note = F.machine_recheck("x", verify(True), root)
        self.assertTrue(ok)
        self.assertIn("2/2 quotes", note)
        self.assertEqual(calls, [(False, True), (True, False)])
        calls.clear()
        self.assertTrue(F.machine_recheck("x", verify(True), root, apply=False)[0])
        self.assertEqual(calls, [(False, True)])  # the reserve pre-check writes nothing

    def _run(self, data, recheck, spend_runs, checks, **kw):
        import json
        from unittest import mock
        now = kw.get("now", dt.datetime(2026, 12, 22, 5, 50, tzinfo=F.ET))  # Dec 23 (round 2 review): settable
        cmds, stamped = [], []
        prog = Path(self.tmp.name) / "spend-run.json"
        res = Path(self.tmp.name) / "reserves.json"  # never the real file
        res.write_text(json.dumps({"reserves": {"res:es": {"registered": "2026-12-01", "artifact": {"sha": "runner"}}}}))
        self.res = res
        runs = None if callable(spend_runs) else iter(spend_runs)  # a callable gets the spend command (Dec 23, F2)

        def runner(cmd, **k):
            cmds.append(" ".join(cmd[2:]))
            if cmd[2] == "studio.spend":
                rec, out = spend_runs(cmd) if runs is None else next(runs)
                d = json.loads(prog.read_text()) if prog.exists() else {"day": "2026-12-22", "runs": []}
                d["runs"].append(rec)
                prog.write_text(json.dumps(d))
                return mock.Mock(returncode=0, stdout=out, stderr="")
            if cmd[2] == "studio.reserve" and kw.get("refuse_place"):
                return mock.Mock(returncode=1, stdout="REFUSED: gate says NEEDS_REVIEW", stderr="")
            return mock.Mock(returncode=0, stdout="ok", stderr="")
        with mock.patch.object(F, "_read", lambda name, rev=None, root=None: data.get(name, {})), \
             mock.patch.object(F, "ALERTS", self.alerts):
            code, s = F.run(now, runner=runner, checks=checks, eligible={"en": set(), "es": {"res"}}, horizon_h=48,
                            recheck=recheck, stamp=lambda ep, note: stamped.append(ep.stem), tests_ok=lambda: (True, ""),
                            gate=lambda now, force: (True, "Claude's publish run left no log line today", False),
                            fresh=kw.get("fresh", lambda: (True, "")), progress=prog, reserves_path=res)
        return code, s, cmds, stamped

    DATA = {"queue": {"items": [{"slug": "due", "item": "short", "en": ["2026-12-22", "8:00 AM"]},
                                {"slug": "bad", "item": "short", "es": ["2026-12-22", "12:30 PM"]},
                                {"slug": "fresh", "item": "short", "en": ["2026-12-22", "6:00 PM"]}]},
            "reserves": {"reserves": {"res:es": {"registered": "2026-12-01"}}}, "en": {}, "es": {}, "channel": {}}

    @staticmethod
    def _checks(ep, lang, slot):
        return [], (["facts last re-checked 2026-12-19: re-check within 2 days of the slot"]
                    if ep.stem != "fresh" else []), {}

    def test_run_order_holds_and_log_line(self):
        import json
        recheck = lambda slug, apply=True: (slug != "bad", "fallback machine re-check" if slug != "bad" else "1 of 3 quotes not found")
        code, s, cmds, stamped = self._run(
            self.DATA, recheck,
            [({"uploaded": ["due:youtube-en"], "held": [], "stopped_before": "fresh"}, "TIME BUDGET: stopped before fresh"),
             ({"uploaded": ["fresh:youtube-en"], "held": [], "stopped_before": None}, "done")], self._checks)
        self.assertEqual(code, 0)
        self.assertEqual(cmds[0], "studio.approvals verify --fix")
        self.assertTrue(cmds[1].startswith("studio.reserve place res --lang es --slot 2026-12-22 7:00 PM"))
        # Dec 23 (upgrade scan round 2 F2): what the machine re-check held goes to spend as --skip, on both attempts,
        # and on both channels (the episode's evidence is shared)
        # Dec 23 (round 2 review, F2-horizon-edge-window): --until = run start (5:50 AM) + 48 h, on both attempts
        self.assertEqual([c for c in cmds if c.startswith("studio.spend upload")],
                         ["studio.spend upload --budget-min 20 --until 2026-12-24T05:50:00-05:00 --skip bad:youtube-en "
                          "--skip bad:youtube-es"] * 2)
        self.assertEqual(s["skip"], ["bad:youtube-en", "bad:youtube-es"])
        self.assertEqual(s["until"], "2026-12-24T05:50:00-05:00")
        self.assertEqual(cmds[-1], "studio.mapseries sync")
        self.assertEqual(stamped, ["due"])
        self.assertEqual([h["slug"] for h in s["held"]], ["bad"])
        self.assertEqual(s["uploaded"], ["due:youtube-en", "fresh:youtube-en"])
        line = json.loads(self.alerts.read_text().splitlines()[-1])
        self.assertEqual((line["job"], line["by"], line["needs_owner"]), (F.FALLBACK_JOB, F.FALLBACK_BY, True))
        self.assertIn("HELD: bad", line["what"])
        self.assertIn("due:youtube-en", line["what"])
        self.assertIsNone(F.claude_ran(dt.date(2026, 12, 22), self.alerts))  # its own line never stops tomorrow's run

    def test_spend_never_uploads_what_the_machine_recheck_held(self):
        """Dec 23 (upgrade scan round 2 F2-rule-not-binding-from-dec29): from Dec 29 the gate's message for a fresh
        typed stamp ('... without reading the pages again') sends a booked Short to the machine re-check; when that
        re-check holds it, spend must not upload it under the gate's per-claim rule. Both channels of the episode are
        skipped (shared evidence), its twin is never read again, and a crashed check skips its own channel."""
        import json
        from studio import spend
        data = {"queue": {"items": [
            {"slug": "late", "item": "short", "en": ["2026-12-22", "8:00 AM"], "es": ["2026-12-22", "12:30 PM"]},
            {"slug": "ok", "item": "short", "en": ["2026-12-22", "6:00 PM"]},
            {"slug": "boom", "item": "short", "es": ["2026-12-22", "7:00 PM"]}]},
            "reserves": {"reserves": {}}, "en": {}, "es": {}, "channel": {}}

        def checks(ep, lang, slot):
            if ep.stem == "boom":
                raise OSError("render status unreadable")
            if ep.stem == "late":
                return [], ["facts last re-checked 2026-12-29 without reading the pages again: 1 claim(s) (claim 1: 2 "
                            "of 3 quoted pages read again within 2 days of the slot)"], {}
            return [], [], {}
        rechecked = []

        def recheck(slug, apply=True):
            rechecked.append(slug)
            return (False, "1 of 3 quotes not found on the live page (https://game8.co/x): held for Claude's next run")

        def fake_spend(cmd):  # what studio.spend upload does with the flags it is given (spend's own test checks it)
            skips = spend._skips(cmd)
            due = ["late:youtube-en", "late:youtube-es", "ok:youtube-en", "boom:youtube-es"]
            return ({"uploaded": [k for k in due if k not in skips], "held": sorted(skips), "stopped_before": None},
                    "done")
        code, s, cmds, stamped = self._run(data, recheck, fake_spend, checks)
        self.assertEqual(code, 0)
        self.assertEqual(rechecked, ["late"])  # the Spanish twin reuses the English row's result
        self.assertEqual(s["skip"], ["boom:youtube-es", "late:youtube-en", "late:youtube-es"])
        self.assertEqual(s["uploaded"], ["ok:youtube-en"])
        held_slugs = {h["slug"] for h in s["held"]}
        self.assertEqual(held_slugs, {"late", "boom"})
        self.assertFalse(held_slugs & {u.split(":")[0] for u in s["uploaded"]})
        self.assertEqual(stamped, [])
        sp = [c for c in cmds if c.startswith("studio.spend upload")]
        self.assertEqual(sp, ["studio.spend upload --budget-min 20 --until 2026-12-24T05:50:00-05:00 --skip "
                              "boom:youtube-es --skip late:youtube-en --skip late:youtube-es"])
        # Dec 23 (round 2 review, F2-twin-hold-reason-missing-in-alert): the Spanish twin is HELD with the reason, once,
        # and the alert never lists a --skip channel under the gate's label
        late = [(h["lang"], h["why"]) for h in s["held"] if h["slug"] == "late"]
        self.assertEqual(late, [("en", "1 of 3 quotes not found on the live page (https://game8.co/x): held for "
                                       "Claude's next run"),
                                ("es", "held with its twin: 1 of 3 quotes not found on the live page "
                                       "(https://game8.co/x): held for Claude's next run")])
        what = json.loads(self.alerts.read_text().splitlines()[-1])["what"]
        self.assertIn("late 2026-12-22 12:30 PM: held with its twin: ", what)
        self.assertNotIn("gate held at upload", what)  # spend held only the --skip channels

    def test_spend_is_bounded_by_the_window_the_recheck_covered(self):
        """Dec 23 (round 2 review, F2-horizon-edge-window): step 2 re-checks booked slots up to run start + 48 h, but
        spend starts later (verify, tests, placements, a first attempt) and counted its own 48 h from then. Run at
        12:00 PM, spend at 12:35 PM: the 12:30 PM slot two days later was inside spend's horizon but never re-checked.
        --until (the end of step 2's window, on both attempts) makes it `later` in spend."""
        from studio import spend
        run_at = dt.datetime(2026, 12, 22, 12, 0, tzinfo=F.ET)
        spend_at = dt.datetime(2026, 12, 22, 12, 35, tzinfo=F.ET)
        data = {"queue": {"items": [{"slug": "inside", "item": "short", "en": ["2026-12-24", "8:00 AM"]},
                                    {"slug": "edge", "item": "short", "es": ["2026-12-24", "12:30 PM"]}]},
                "reserves": {"reserves": {}}, "en": {}, "es": {}, "channel": {}}
        checked, seen = [], []

        def checks(ep, lang, slot):
            checked.append(ep.stem)
            return [], [], {}

        def fake_spend(cmd):  # spend's own clock is 35 min later; its horizon is what due() says with --until
            until = spend._until(cmd)
            seen.append(until)
            up = []
            for it in data["queue"]["items"]:
                ne, ns = spend.due(it, bool(it.get("en")), bool(it.get("es")), spend_at, 48, until)
                up += [f"{it['slug']}:youtube-en"] * ne + [f"{it['slug']}:youtube-es"] * ns
            return {"uploaded": up, "held": [], "stopped_before": "edge" if len(seen) == 1 else None}, "done"
        code, s, cmds, _ = self._run(data, lambda slug, apply=True: (True, "ok"), fake_spend, checks, now=run_at)
        self.assertEqual(code, 0)
        self.assertEqual(checked, ["inside"])  # step 2 never looked at the 12:30 PM slot two days later
        self.assertEqual(s["uploaded"], ["inside:youtube-en"])
        edge = data["queue"]["items"][1]
        self.assertEqual(spend.due(edge, False, True, spend_at, 48), (False, True))  # without --until spend took it
        sp = [c for c in cmds if c.startswith("studio.spend upload")]
        self.assertEqual(len(sp), 2)
        self.assertTrue(all(" --until 2026-12-24T12:00:00-05:00" in c for c in sp), sp)
        self.assertEqual(seen, [run_at + dt.timedelta(hours=48)] * 2)

    def test_a_reserve_that_fails_its_recheck_holds_its_booked_twin(self):
        """Dec 23 (round 2 review, F2-twin-hold-reason-missing-in-alert): a failed machine re-check holds the episode's
        other channel too (shared evidence), from step 1 (a reserve) as from step 2: the booked twin is skipped in
        spend, never checked or read again, listed under HELD with the reason; "gate held at upload" names only what
        the gate itself held."""
        import json
        from studio import spend
        data = {"queue": {"items": [{"slug": "res", "item": "short", "en": ["2026-12-22", "6:00 PM"]},
                                    {"slug": "other", "item": "short", "es": ["2026-12-22", "7:00 PM"]}]},
                "reserves": {"reserves": {"res:es": {"registered": "2026-12-01"}}}, "en": {}, "es": {}, "channel": {}}
        checked, rechecked = [], []

        def checks(ep, lang, slot):
            checked.append((ep.stem, lang))
            return [], [], {}  # facts fresh: without the twin rule the gate alone would decide the English Short

        def recheck(slug, apply=True):
            rechecked.append((slug, apply))
            return False, "2 of 4 quotes not found on the live page (https://game8.co/x): held for Claude's next run"

        def fake_spend(cmd):
            skips = spend._skips(cmd)
            return {"uploaded": [], "held": sorted(skips) + ["other:youtube-es"], "stopped_before": None}, "done"
        code, s, cmds, _ = self._run(data, recheck, fake_spend, checks)
        self.assertEqual(code, 0)
        self.assertEqual(rechecked, [("res", False)])
        self.assertEqual(checked, [("other", "es")])  # the held English twin is never checked
        self.assertFalse([c for c in cmds if c.startswith("studio.reserve")])
        why = "2 of 4 quotes not found on the live page (https://game8.co/x): held for Claude's next run"
        self.assertEqual([(h["lang"], h["slot"], h["why"]) for h in s["held"]],
                         [("es", ["2026-12-22", "12:30 PM"], "reserve not placed: " + why),
                          ("en", ["2026-12-22", "6:00 PM"], "held with its twin: " + why)])
        self.assertEqual(s["skip"], ["res:youtube-en"])
        self.assertIn("--skip res:youtube-en", [c for c in cmds if c.startswith("studio.spend upload")][0])
        what = json.loads(self.alerts.read_text().splitlines()[-1])["what"]
        self.assertIn("res 2026-12-22 6:00 PM: held with its twin: 2 of 4", what)
        self.assertIn("; gate held at upload: other:youtube-es.", what)
        self.assertNotIn("gate held at upload: res", what)

    def test_a_full_channel_is_named_as_waiting_not_as_held_by_the_gate(self):
        """Jan 1, 2027: a Short that only waits for YouTube's daily upload limit was reported as held by the gate."""
        import json
        data = {"queue": {"items": [{"slug": "other", "item": "short", "es": ["2026-12-22", "7:00 PM"]}]},
                "reserves": {"reserves": {}}, "en": {}, "es": {}, "channel": {}}

        def fake_spend(cmd):
            return {"uploaded": [], "held": ["other:youtube-es", "b:youtube-en"], "daily_limit": ["other:youtube-es"],
                    "stopped_before": None}, "done"
        self.assertEqual(self._run(data, lambda slug, apply=True: (True, ""), fake_spend, lambda *a: ([], [], {}))[0], 0)
        what = json.loads(self.alerts.read_text().splitlines()[-1])["what"]
        self.assertIn("; gate held at upload: b:youtube-en; waiting for YouTube's daily upload limit: other:youtube-es.", what)

    def test_machine_recheck_retries_once_only_for_transient_read_errors(self):
        """Dec 23 (upgrade scan round 2 F7-transient-retry): a timeout / no answer / 5xx gets one more full pass after
        30 s (as studio.reserve place recovers once); a block, a 202, a redirect, an empty page or a page read without
        the quote never does, and the second pass must find every quote."""
        root = self._episode([{"claim": "a", "evidence": [{"url": "u1", "quote": "q"}, {"url": "u2", "quote": "r"}]}])

        def verify_seq(*passes):
            calls, it = [], iter(passes)

            def f(slug, apply=False, refresh=False):
                calls.append((apply, refresh))
                if apply:
                    return []
                st2 = next(it)  # "readable-no-quote": the page was read, the quote isn't on it
                return [{"url": "u1", "status": "readable", "found": True},
                        {"url": "u2", "status": st2.replace("-no-quote", ""), "found": st2 == "readable"}]
            return f, calls
        for first in ("error-28", "error-0", "error-503", "error-6", "error-52"):
            v, calls = verify_seq(first, "readable")
            sleeps = []
            ok, note = F.machine_recheck("x", v, root, sleep=sleeps.append)
            self.assertTrue(ok, first)
            self.assertEqual(sleeps, [F.RETRY_S], first)
            self.assertEqual(calls, [(False, True), (False, True), (True, False)], first)  # records the second read
        v, calls = verify_seq("error-28", "error-28")
        sleeps = []
        ok, why = F.machine_recheck("x", v, root, sleep=sleeps.append)
        self.assertFalse(ok)
        self.assertIn("1 of 2 quotes not found on the live page (u2, 30 s retry included)", why)
        self.assertEqual((sleeps, calls), ([30], [(False, True), (False, True)]))  # nothing recorded
        for first in ("bot-protected", "error-202", "error-301", "empty-page", "proxy-refused", "login-required",
                      "not-found", "readable-no-quote"):
            v, calls = verify_seq(first)
            sleeps = []
            ok, why = F.machine_recheck("x", v, root, sleep=sleeps.append)
            self.assertFalse(ok, first)
            self.assertEqual((sleeps, calls), ([], [(False, True)]), first)
            self.assertNotIn("retry", why)
        # one transient miss next to a block: the block holds it anyway, so no retry
        calls, sleeps = [], []

        def mixed(slug, apply=False, refresh=False):
            calls.append(1)
            return [{"url": "u1", "status": "error-28", "found": False}, {"url": "u2", "status": "bot-protected",
                                                                         "found": False}]
        self.assertFalse(F.machine_recheck("x", mixed, root, sleep=sleeps.append)[0])
        self.assertEqual((calls, sleeps), ([1], []))

    def test_an_upload_failure_inside_spend_is_a_failure_even_with_exit_0(self):
        code, s, cmds, _ = self._run(self.DATA, lambda slug, apply=True: (True, "ok"),
                                     [({"uploaded": [], "held": [], "failed": "due", "stopped_before": None}, "upload step failed")],
                                     self._checks)
        self.assertEqual(code, 1)
        self.assertIn("upload failed: due", s["failed_steps"])
        self.assertEqual(len([c for c in cmds if c.startswith("studio.spend")]), 1)  # never retried blindly

    def test_a_reserve_needs_the_strict_recheck_and_a_refusal_is_a_hold_not_a_failure(self):
        import json
        # strict pre-check fails -> studio.reserve place never runs
        rc = lambda slug, apply=True: (slug != "res", "1 claim(s) have no quoted source")
        code, s, cmds, _ = self._run(self.DATA, rc, [({"uploaded": [], "held": [], "stopped_before": None}, "done")],
                                     self._checks)
        self.assertFalse([c for c in cmds if c.startswith("studio.reserve")])
        self.assertIn("reserve not placed", s["held"][0]["why"])
        self.assertEqual(code, 0)
        # the gate refuses the placement -> HOLD, exit 0 (a hold is not a failure)
        code, s, cmds, _ = self._run(self.DATA, lambda slug, apply=True: (True, "ok"),
                                     [({"uploaded": [], "held": [], "stopped_before": None}, "done")], self._checks,
                                     refuse_place=True)
        self.assertEqual(code, 0)
        self.assertIn("reserve place refused", s["held"][0]["why"])
        # the refused placement put the record back as it was before (no runner render hash left behind)
        self.assertEqual(json.loads(self.res.read_text())["reserves"]["res:es"], {"registered": "2026-12-01"})

    def test_main_moved_stops_before_touching_youtube(self):
        code, s, cmds, _ = self._run(self.DATA, lambda slug, apply=True: (True, "ok"), [], self._checks,
                                     fresh=lambda: (False, "1 commit behind GitHub main"))
        self.assertEqual(cmds, [])
        self.assertIn("stopped before approvals verify --fix", " ".join(s["notes"]))
        self.assertTrue(self.alerts.exists())

    def test_a_crash_still_writes_the_log_line(self):
        def checks(ep, lang, slot):
            raise KeyboardInterrupt  # not an Exception: must still log (finally)
        with self.assertRaises(KeyboardInterrupt):
            self._run(self.DATA, lambda slug, apply=True: (True, "ok"), [], checks)
        self.assertIn(F.FALLBACK_JOB, self.alerts.read_text())

    def test_timeout_sends_sigint_to_the_whole_group_and_returns_124(self):
        import sys as _s
        code = "import time, sys\ntry:\n    time.sleep(30)\nfinally:\n    print('released', flush=True)"
        r = F._group_run([_s.executable, "-c", code], timeout=1)
        self.assertEqual(r.returncode, 124)
        self.assertIn("released", r.stdout)  # the child's finally ran (SIGINT, not SIGKILL)

    def test_skip_writes_nothing(self):
        from unittest import mock
        with mock.patch.object(F, "ALERTS", self.alerts):
            code, s = F.run(dt.datetime(2026, 12, 22, 5, 50, tzinfo=F.ET), runner=lambda *a, **k: 1 / 0,
                            gate=lambda now, force: (False, "Claude's publish run logged today", False))
            self.assertEqual((code, s["ran"]), (0, False))
            code, s = F.run(dt.datetime(2026, 12, 22, 5, 50, tzinfo=F.ET), runner=lambda *a, **k: 1 / 0,
                            gate=lambda now, force: (False, "publish lock unreadable", True))
            self.assertEqual((code, s["ran"]), (1, False))  # an alarm skip fails the job so GitHub emails
        self.assertFalse(self.alerts.exists())


class KeyCheckTest(unittest.TestCase):
    """Dec 22 (owner step #26): the owner copied the YouTube keys into GitHub by hand; `keycheck` proves they work and
    which channel each opens, uploads nothing and never prints a key, a channel id or Google's error text."""
    IDS = {"en": "UC-EN-test", "es": "UC-ES-test"}
    ENV = {"YT_CLIENT_ID": "cid-SECRETVALUE", "YT_CLIENT_SECRET": "csec-SECRETVALUE",
           "YT_REFRESH_TOKEN": "rt-en-SECRETVALUE", "YT_SPANISH_REFRESH_TOKEN": "rt-es-SECRETVALUE"}

    def check(self, owners, env=None, access=None, scopes=None):
        acc = access or (lambda n: "acc-" + n)
        return K.keycheck(env=env or self.ENV, ids=self.IDS, access=acc, owner=lambda a: owners[a[len("acc-"):]],
                          scopes=scopes or (lambda a: {"youtube.upload", "youtube.force-ssl", "yt-analytics.readonly"}))

    def assertClean(self, lines):
        out = "\n".join(lines)
        for bad in ("SECRETVALUE", "UC-EN-test", "UC-ES-test", "acc-"):
            self.assertNotIn(bad, out)

    def test_both_channels_open(self):
        ok, lines = self.check({"YT_REFRESH_TOKEN": "UC-EN-test", "YT_SPANISH_REFRESH_TOKEN": "UC-ES-test"})
        self.assertTrue(ok)
        self.assertIn("YT_REFRESH_TOKEN: OK, opens the English channel", lines)
        self.assertIn("YT_SPANISH_REFRESH_TOKEN: OK, opens the Spanish channel", lines)
        self.assertTrue(lines[-1].startswith("RESULT: OK"))
        self.assertClean(lines)

    def test_swapped_names_still_work_and_are_noted(self):
        ok, lines = self.check({"YT_REFRESH_TOKEN": "UC-ES-test", "YT_SPANISH_REFRESH_TOKEN": "UC-EN-test"})
        self.assertTrue(ok)
        self.assertTrue(all("swapped" in l for l in lines[:2]))

    def test_same_channel_twice_fails_naming_the_missing_one(self):
        ok, lines = self.check({"YT_REFRESH_TOKEN": "UC-EN-test", "YT_SPANISH_REFRESH_TOKEN": "UC-EN-test"})
        self.assertFalse(ok)
        self.assertEqual(lines[-1], "RESULT: FAIL, no working key for the Spanish channel")
        self.assertIn("same channel as the other key", lines[1])
        self.assertNotIn("swapped", "\n".join(lines))

    def test_a_foreign_channel_fails(self):
        ok, lines = self.check({"YT_REFRESH_TOKEN": "UC-EN-test", "YT_SPANISH_REFRESH_TOKEN": "UC-someone-else"})
        self.assertFalse(ok)
        self.assertIn("not Vice Replay", lines[1])
        self.assertNotIn("UC-someone-else", "\n".join(lines))

    def test_refused_keys_never_echo_googles_text(self):
        def access(n):
            if n == "YT_SPANISH_REFRESH_TOKEN":
                raise SystemExit("YOUTUBE CONNECTION EXPIRED: rt-es-SECRETVALUE")
            raise SystemExit('YouTube sign-in failed (401): {"error": "invalid_client", "hint": "cid-SECRETVALUE"}')
        ok, lines = self.check({}, access=access)
        self.assertFalse(ok)
        self.assertIn("copied whole", lines[0])
        self.assertIn("not copied whole (invalid_grant)", lines[1])
        self.assertEqual(lines[-1], "RESULT: FAIL, no working key for the English channel and the Spanish channel")
        self.assertClean(lines)

    def test_network_errors_name_only_the_kind(self):
        def owner(a):
            raise OSError("connection reset while sending rt-en-SECRETVALUE")
        ok, lines = K.keycheck(env=self.ENV, ids=self.IDS, access=lambda n: "acc-" + n, owner=owner, scopes=lambda a: set())
        self.assertFalse(ok)
        self.assertIn("network error", lines[0])
        self.assertClean(lines)

    def test_missing_settings_are_named_before_any_call(self):
        calls = []
        env = {k: v for k, v in self.ENV.items() if k != "YT_SPANISH_REFRESH_TOKEN"}
        ok, lines = K.keycheck(env=env, ids=self.IDS, access=lambda n: calls.append(n), owner=lambda a: None,
                               scopes=lambda a: set())
        self.assertFalse(ok)
        self.assertEqual(calls, [])
        self.assertIn("YT_SPANISH_REFRESH_TOKEN", lines[0])

    def test_a_key_without_upload_permission_fails(self):
        owners = {"YT_REFRESH_TOKEN": "UC-EN-test", "YT_SPANISH_REFRESH_TOKEN": "UC-ES-test"}
        ok, lines = self.check(owners, scopes=lambda a: {"youtube.readonly"} if "SPANISH" in a else
                               {"youtube.upload", "youtube.force-ssl"})
        self.assertFalse(ok)
        self.assertIn("opens the Spanish channel but may not upload videos or manage playlists and comments", lines[1])
        ok, _ = self.check(owners, scopes=lambda a: {"youtube"})  # the full scope covers both
        self.assertTrue(ok)

    def test_http_errors_give_the_code_and_what_to_do_never_the_body(self):
        import io, urllib.error

        def err(code, body):
            return urllib.error.HTTPError("https://x.invalid/?key=SECRETVALUE", code, "msg", {}, io.BytesIO(body))
        cases = {403: (b'{"reason": "quotaExceeded", "k": "SECRETVALUE"}', "daily quota"),
                 401: (b'{"error": "SECRETVALUE"}', "HTTP 401: Google won't let this key read the channel"),
                 503: (b"SECRETVALUE", "HTTP 503 from Google (try again later)")}
        for code, (body, want) in cases.items():
            def owner(a, code=code, body=body):
                raise err(code, body)
            ok, lines = K.keycheck(env=self.ENV, ids=self.IDS, access=lambda n: "acc-" + n, owner=owner,
                                   scopes=lambda a: set())
            self.assertFalse(ok)
            self.assertIn(want, lines[0])
            self.assertClean(lines)

    def test_failures_are_annotated_for_the_run_summary(self):
        import contextlib, io
        from unittest import mock
        buf = io.StringIO()
        with mock.patch.object(K, "keycheck", return_value=(False, ["YT_REFRESH_TOKEN: FAIL, x", "RESULT: FAIL, y"])), \
                contextlib.redirect_stdout(buf):
            self.assertEqual(K.main([]), 1)
        self.assertIn("::error::YT_REFRESH_TOKEN: FAIL, x", buf.getvalue())
        buf = io.StringIO()
        with mock.patch.object(K, "keycheck", return_value=(True, ["RESULT: OK"])), contextlib.redirect_stdout(buf):
            self.assertEqual(K.main([]), 0)
        self.assertNotIn("::error::", buf.getvalue())

    def test_the_check_runs_on_the_standard_library_alone(self):
        # the workflow's keycheck job installs nothing (python -S: no site-packages)
        # ... from a copy holding only studio/ + config/ (the job's sparse checkout), through everything keycheck() loads
        import shutil, subprocess, sys, tempfile
        with tempfile.TemporaryDirectory() as d:
            for part in ("studio", "config"):
                shutil.copytree(ROOT / part, Path(d) / part, ignore=shutil.ignore_patterns("__pycache__"))
            code = ("import sys; sys.path.insert(0, '.'); import studio.keycheck as K, studio.youtube_upload as yu, "
                    "studio.quota as q, studio.monitor; ids = yu.channel_ids(); assert ids['en'] and ids['es']; "
                    "q.spend('GET', 'https://youtube.googleapis.com/youtube/v3/channels')")
            r = subprocess.run([sys.executable, "-S", "-c", code], cwd=d, capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stderr[-500:])


class KeyCheckReportTest(unittest.TestCase):
    """The report job (no keys) turns the switch + the key job's result into ONE backup-keys issue; missing data is a
    problem, never a pass."""
    NOW = dt.datetime(2026, 12, 23, 15, 17, tzinfo=dt.timezone.utc)
    GOOD = "YT_REFRESH_TOKEN: OK, opens the English channel\nYT_SPANISH_REFRESH_TOKEN: OK, opens the Spanish channel\n" \
           "RESULT: OK, the backup publisher can reach both channels (nothing was uploaded)"

    def test_all_good_is_ok(self):
        r = K.summary("on", "success", "true", self.GOOD, "https://run", now=self.NOW)
        self.assertTrue(r["ok"])
        self.assertEqual(r["problems"], [])

    def test_switch_off_is_a_problem_even_with_good_keys(self):
        for sw in ("off", "", None):
            r = K.summary(sw, "success", "true", self.GOOD, "https://run", now=self.NOW)
            self.assertFalse(r["ok"])
            self.assertIn("Repository variables", r["problems"][0]["what"])
            self.assertEqual(r["problems"][-1], {"level": "info", "what": "run: https://run"})
        self.assertTrue(K.summary("On", "success", "true", self.GOOD, now=self.NOW)["ok"])  # GitHub ignores case too

    def test_the_switch_problem_says_where_it_is(self):
        cases = {("yes", "on"): "isn't exactly 'on'", ("yes", "empty"): "isn't exactly 'on'",
                 ("no", "on"): "only as an Environment variable", ("no", "other"): "only as an Environment variable",
                 ("no", "empty"): "no variable named exactly PUBLISH_FALLBACK", (None, None): "is not 'on'",
                 ("no", None): "is not 'on'", ("?", "?"): "is not 'on'"}
        for (repo_set, env_view), want in cases.items():
            r = K.summary("off", "success", "true", self.GOOD, now=self.NOW, repo_set=repo_set, env_view=env_view)
            self.assertIn(want, r["problems"][0]["what"], (repo_set, env_view))
            self.assertIn("OWNER-TODO.md #26", r["problems"][0]["what"])
        self.assertTrue(K.summary("on", "success", "true", self.GOOD, now=self.NOW, repo_set="yes", env_view="empty")["ok"])
        for env_view in ("empty", "on", None):  # saved on the Secrets tab: said first, whatever else is there
            r = K.summary("off", "success", "true", self.GOOD, now=self.NOW, repo_set="no", env_view=env_view,
                          secret_set="yes")
            self.assertIn("saved as a SECRET", r["problems"][0]["what"])
        r = K.summary("off", "success", "true", self.GOOD, now=self.NOW, repo_set="yes", env_view="on", secret_set="yes")
        self.assertIn("isn't exactly 'on'", r["problems"][0]["what"])  # a repository variable exists: its value is wrong

    def test_failed_keys_are_listed_one_by_one(self):
        lines = "YT_REFRESH_TOKEN: OK, opens the English channel\nYT_SPANISH_REFRESH_TOKEN: FAIL, expired\n" \
                "RESULT: FAIL, no working key for the Spanish channel"
        r = K.summary("on", "success", "false", lines, now=self.NOW)
        whats = [p["what"] for p in r["problems"]]
        self.assertEqual(whats, ["YouTube keys: YT_SPANISH_REFRESH_TOKEN: FAIL, expired",
                                 "YouTube keys: RESULT: FAIL, no working key for the Spanish channel"])

    def test_a_key_job_that_did_not_finish_is_never_a_pass(self):
        for result, ok, lines in (("failure", "", ""), ("cancelled", "", ""), ("success", "", ""),
                                  ("success", "true", ""), ("skipped", "", "")):
            r = K.summary("on", result, ok, lines, now=self.NOW)
            self.assertFalse(r["ok"], (result, ok, lines))
        self.assertIn("did not finish (job result 'failure')", K.summary("on", "failure", "", "", now=self.NOW)
                      ["problems"][0]["what"])

    def test_issue_opens_once_and_closes_on_recovery(self):
        from studio import monitor
        calls, open_issue = [], []

        def api(method, path, token, body=None):
            calls.append((method, path, body))
            if method == "GET":
                return list(open_issue)
            return {}
        bad = K.summary("off", "success", "true", self.GOOD, "https://run", now=self.NOW)
        self.assertEqual(monitor.sync_issue(bad, K.LABEL, "o/r", "t", api=api, prefix="Vice Replay backup publisher"),
                         "opened")
        post = [c for c in calls if c[0] == "POST"][0]
        self.assertEqual(post[2]["labels"], ["backup-keys"])
        self.assertTrue(post[2]["title"].startswith("Vice Replay backup publisher: it could not start"))
        self.assertIn("PUBLISH_FALLBACK", post[2]["body"])
        open_issue.append({"number": 12})
        open_issue[0]["body"] = post[2]["body"]
        self.assertEqual(monitor.sync_issue(bad, K.LABEL, "o/r", "t", api=api), "unchanged")  # same problem, new run link
        worse = K.summary("on", "success", "false", "YT_SPANISH_REFRESH_TOKEN: FAIL, expired\nRESULT: FAIL, x",
                          "https://run2", now=self.NOW)
        self.assertEqual(monitor.sync_issue(worse, K.LABEL, "o/r", "t", api=api), "updated")
        comment = [c for c in calls if c[0] == "POST" and c[1].endswith("/comments")][-1][2]["body"]
        self.assertIn("YT_SPANISH_REFRESH_TOKEN: FAIL, expired", comment)
        good = K.summary("on", "success", "true", self.GOOD, now=self.NOW)
        self.assertEqual(monitor.sync_issue(good, K.LABEL, "o/r", "t", api=api), "closed")
        site = {"t": "2026-12-23T00:00:00+00:00", "mode": "daily", "ok": False, "problems": [{"level": "warn", "what": "x"}]}
        self.assertEqual(monitor.sync_issue(site, "site-check", "o/r", "t", api=api), "unchanged")  # site labels as before

    def test_github_output_hands_over_ok_and_lines_and_stays_green(self):
        import contextlib, io, tempfile
        from unittest import mock
        with tempfile.TemporaryDirectory() as d:
            out = Path(d) / "o"
            with mock.patch.object(K, "keycheck", return_value=(False, ["YT_REFRESH_TOKEN: FAIL, x", "RESULT: FAIL, y"])), \
                    contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(K.main(["--github-output", str(out)]), 0)
            text = out.read_text()
        self.assertIn("ok=false\n", text)
        self.assertIn("lines<<KEYCHECK_EOF\nYT_REFRESH_TOKEN: FAIL, x\nRESULT: FAIL, y\nKEYCHECK_EOF\n", text)

    def test_issue_mode_is_red_on_a_problem_and_needs_no_keys(self):
        import contextlib, io
        from unittest import mock
        env = {"SWITCH": "off", "KEYS_RESULT": "success", "KEYS_OK": "true", "KEYS_LINES": self.GOOD}
        buf = io.StringIO()
        with mock.patch.dict("os.environ", env, clear=True), contextlib.redirect_stdout(buf):
            self.assertEqual(K.main(["--issue"]), 1)
        self.assertIn("::error::the repository variable PUBLISH_FALLBACK is not 'on'", buf.getvalue())
        self.assertIn("issue step skipped", buf.getvalue())
        env["SWITCH"] = "on"
        with mock.patch.dict("os.environ", env, clear=True), contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(K.main(["--issue"]), 0)


class FallbackWorkflowTest(unittest.TestCase):
    """The daily key check (backup-keycheck.yml) can never publish; publish-fallback.yml has no check mode."""

    def load(self, name):
        try:
            import yaml
        except ImportError:
            self.skipTest("PyYAML not installed")
        text = (ROOT / ".github" / "workflows" / name).read_text()
        return text, yaml.safe_load(text)

    def test_the_check_workflow_never_publishes_or_pushes(self):
        text, wf = self.load("backup-keycheck.yml")
        text = "\n".join(l for l in text.splitlines() if not l.lstrip().startswith("#"))  # the code, not the comments
        for bad in ("studio.fallback", "studio.spend", "studio.release", "git push", "contents: write", "youtube_es",
                    "studio.ship", "approvals"):
            self.assertNotIn(bad, text)
        self.assertEqual(wf["permissions"], {"contents": "read"})
        self.assertEqual(set(wf["jobs"]), {"keys", "report"})
        self.assertIn("cron", wf[True]["schedule"][0])

    def test_keys_job_holds_the_secrets_and_nothing_else(self):
        _, wf = self.load("backup-keycheck.yml")
        k = wf["jobs"]["keys"]
        self.assertEqual(k["environment"], "publishing")
        self.assertNotIn("permissions", k)  # the workflow's read-only token
        runs = [st["run"] for st in k["steps"] if "run" in st]
        self.assertEqual(runs, ['echo "env_switch=$SEEN" >> "$GITHUB_OUTPUT"\n'
                                'echo "secret_seen=$AS_SECRET" >> "$GITHUB_OUTPUT"\n',
                                'python -m studio.keycheck --github-output "$GITHUB_OUTPUT"'])
        view = next(st for st in k["steps"] if st.get("id") == "view")  # only on/other/empty + yes/no reach the log
        self.assertEqual(view["env"], {"SEEN": "${{ vars.PUBLISH_FALLBACK == 'on' && 'on' || "
                                               "(vars.PUBLISH_FALLBACK != '' && 'other' || 'empty') }}",
                                       "AS_SECRET": "${{ secrets.PUBLISH_FALLBACK != '' && 'yes' || 'no' }}"})

    def test_report_job_has_no_environment_and_no_secrets(self):
        _, wf = self.load("backup-keycheck.yml")
        r = wf["jobs"]["report"]
        self.assertNotIn("environment", r)
        self.assertNotIn("secrets.", str(r))
        self.assertEqual(r["permissions"], {"contents": "read", "issues": "write"})
        self.assertTrue(r["if"].startswith("always()"))
        self.assertEqual(r["env"]["SWITCH"], "${{ vars.PUBLISH_FALLBACK == 'on' && 'on' || 'off' }}")
        self.assertEqual(r["env"]["SWITCH_SET"], "${{ vars.PUBLISH_FALLBACK != '' && 'yes' || 'no' }}")
        self.assertEqual(r["env"]["ENV_SWITCH"], "${{ needs.keys.outputs.env_switch }}")
        self.assertEqual(r["env"]["SECRET_SET"], "${{ needs.keys.outputs.secret_seen }}")
        runs = " ".join(st.get("run", "") for st in r["steps"])
        self.assertNotIn("${{", runs)  # values reach the script only through env (no expression injection)
        self.assertEqual(runs.strip(), "python3 -m studio.keycheck --issue")

    def test_retry_crons_are_daily_and_all_after_claudes_deadline(self):
        """Dec 23 (upgrade scan CAL-2/GHA-2): GitHub starts scheduled runs hours late or drops them, so the fallback has
        retries; every one is a daily start after Claude's 05:30 ET deadline in winter AND summer time, on the same ET
        day (should-run refuses anything earlier anyway)."""
        _, wf = self.load("publish-fallback.yml")
        crons = [c["cron"] for c in wf[True]["schedule"]]
        self.assertEqual(crons[0], "50 10 * * *")
        self.assertTrue(3 <= len(crons) <= 4, crons)
        from zoneinfo import ZoneInfo
        h, m = F.claude_deadline()
        for c in crons:
            minute, hour, dom, mon, dow = c.split()
            self.assertEqual((dom, mon, dow), ("*", "*", "*"), c)
            self.assertNotEqual(minute, "0", c)  # the top of the hour is the most delayed
            for day in (dt.date(2027, 1, 15), dt.date(2027, 7, 15)):  # EST and EDT
                local = dt.datetime.combine(day, dt.time(int(hour), int(minute)), tzinfo=dt.timezone.utc).astimezone(
                    ZoneInfo("America/New_York"))
                self.assertEqual(local.date(), day, c)
                self.assertGreaterEqual((local.hour, local.minute), (h, m), (c, day))
        self.assertEqual(len(set(crons)), len(crons))

    @staticmethod
    def _code(text):
        return "\n".join(l for l in text.splitlines() if not l.lstrip().startswith("#"))

    def test_rehearsal_holds_no_keys_and_never_publishes(self):
        """Dec 23 (upgrade scan GHA-1/FALLBACK-1): the rehearsal names no environment, reads no secret, can't write code,
        and runs no upload, booking, commit or push command."""
        text, wf = self.load("fallback-rehearsal.yml")
        code = self._code(text)
        self.assertNotIn("secrets.", code)
        self.assertNotIn("environment:", code)
        for job in wf["jobs"].values():
            self.assertNotIn("environment", job)
        for bad in ("studio.fallback run", "studio.spend", "studio.release", "studio.ship", "youtube_es", "youtube_upload",
                    "reserve place", "approvals evaluate", "studio.comments", "instagram", "git push", "git commit",
                    "contents: write", "PUBLISH_FALLBACK", "--force"):
            self.assertNotIn(bad, code)
        self.assertEqual(wf["permissions"], {"contents": "read"})
        self.assertEqual(set(wf["jobs"]), {"rehearse", "report"})
        self.assertNotIn("permissions", wf["jobs"]["rehearse"])  # the workflow's read-only token
        self.assertEqual(wf["jobs"]["report"]["permissions"], {"contents": "read", "issues": "write", "actions": "read"})
        for job in wf["jobs"].values():
            for st in job["steps"]:
                if str(st.get("uses", "")).startswith("actions/checkout@"):
                    self.assertIs(st["with"]["persist-credentials"], False)
        runs = [st["run"] for st in wf["jobs"]["rehearse"]["steps"] if "run" in st]
        self.assertIn('python -m studio.rehearsal run --github-output "$GITHUB_OUTPUT"', runs)
        self.assertIn('python -m studio.rehearsal models-ready --fetch --github-output "$GITHUB_OUTPUT"', runs)
        # at least twice a week (a cache unused for 7 days is deleted), outside the 10-13 UTC window, plus by hand
        self.assertIn("workflow_dispatch", wf[True])
        for c in [x["cron"] for x in wf[True]["schedule"]]:
            minute, hour, _, _, dow = c.split()
            self.assertFalse(10 <= int(hour) <= 13, c)
            self.assertGreaterEqual(len(dow.split(",")), 2, c)

    def test_rehearsal_report_job_takes_values_only_through_env(self):
        _, wf = self.load("fallback-rehearsal.yml")
        r = wf["jobs"]["report"]
        self.assertTrue(r["if"].startswith("always()"))
        runs = " ".join(st.get("run", "") for st in r["steps"])
        self.assertNotIn("${{", runs)  # no expression injection: outputs reach the script only through env
        self.assertEqual(runs.strip(), "python3 -m studio.rehearsal issue")
        self.assertEqual(r["env"]["LINES"], "${{ needs.rehearse.outputs.lines }}")
        self.assertEqual(r["env"]["RESULT"], "${{ needs.rehearse.result }}")
        for st in wf["jobs"]["rehearse"]["steps"]:
            self.assertNotIn("${{", st.get("run", ""), st.get("name"))

    def test_rehearsal_repeats_the_publish_jobs_setup_and_feeds_its_cache(self):
        """Same Python, ffmpeg and hash-locked install as the publish job; the same cache paths (the cache version is
        a hash of them) and key; the publish job restores the rehearsal's copy by prefix; both save only a complete
        set under the key computed at restore."""
        _, pub = self.load("publish-fallback.yml")
        _, reh = self.load("fallback-rehearsal.yml")
        p, r = pub["jobs"]["publish"]["steps"], reh["jobs"]["rehearse"]["steps"]

        def uses(steps, name):
            return [st for st in steps if str(st.get("uses", "")).startswith(name)]

        def run_with(steps, word):
            return [st["run"] for st in steps if word in st.get("run", "")]
        self.assertEqual(uses(p, "actions/setup-python@")[0], uses(r, "actions/setup-python@")[0])
        self.assertEqual(run_with(p, "ffmpeg"), run_with(r, "ffmpeg"))
        self.assertEqual(run_with(p, "pip install"), run_with(r, "pip install"))
        (pr,), (rr,) = uses(p, "actions/cache/restore@"), uses(r, "actions/cache/restore@")
        self.assertEqual(pr["uses"], rr["uses"])
        self.assertEqual(pr["with"], rr["with"])
        self.assertTrue(pr["with"]["key"].startswith(pr["with"]["restore-keys"]))
        self.assertIn("hashFiles(", pr["with"]["key"])
        (ps,), (rs,) = uses(p, "actions/cache/save@"), uses(r, "actions/cache/save@")
        for save, restore in ((ps, pr), (rs, rr)):
            self.assertEqual(save["with"]["path"], restore["with"]["path"])
            self.assertEqual(save["with"]["key"], "${{ steps.cache.outputs.cache-primary-key }}")
            self.assertIn("steps.ready.outputs.complete == 'yes'", save["if"])
            self.assertIn("steps.cache.outputs.cache-hit != 'true'", save["if"])
            self.assertIs(save["continue-on-error"], True)
        for steps in (p, r):
            self.assertEqual(next(st for st in steps if st.get("uses", "").startswith("actions/cache/restore@"))["id"], "cache")
            ready = next(st for st in steps if st.get("id") == "ready")
            self.assertTrue(ready["if"].startswith("always()"))
            self.assertLess(steps.index(ready), steps.index(next(st for st in steps if st.get("uses", "").startswith(
                "actions/cache/save@"))))

    def test_secrets_appear_only_in_the_keys_and_publish_jobs(self):
        import glob
        for path in sorted(glob.glob(str(ROOT / ".github" / "workflows" / "*.yml"))):
            name = Path(path).name
            _, wf = self.load(name)
            for job_id, job in wf["jobs"].items():
                has = "secrets." in str(job)
                allowed = (name, job_id) in {("backup-keycheck.yml", "keys"), ("publish-fallback.yml", "publish")}
                self.assertTrue(allowed or not has, (name, job_id))
            self.assertNotIn("secrets.", str({k: v for k, v in wf.items() if k != "jobs"}), name)

    def test_actions_beside_the_keys_are_pinned_by_commit(self):
        """Dec 27 (security review GH-7): a tag can be moved, a commit can't. Every action in the three backup-publisher
        workflows (the two with keys + the rehearsal that repeats them) is pinned by full commit with its version next
        to it, the same commit everywhere; any other job that gets a secret must be pinned too. The key check never
        pushes, so its checkouts keep no token; the publish job's release step pushes with its own."""
        import glob
        pins = {}
        for name in ("publish-fallback.yml", "backup-keycheck.yml", "fallback-rehearsal.yml"):
            text, _ = self.load(name)
            lines = [ln.strip() for ln in text.splitlines() if re.match(r"\s*(- )?uses:", ln)]
            self.assertGreaterEqual(len(lines), 3, name)
            for ln in lines:
                m = re.fullmatch(r"(?:- )?uses: (actions/[a-z-]+)(?:/[a-z]+)?@([0-9a-f]{40})  # (v\d+\.\d+\.\d+)", ln)
                self.assertTrue(m, (name, ln))
                pins.setdefault(m[1], set()).add((m[2], m[3]))
        self.assertEqual(set(pins), {"actions/checkout", "actions/setup-python", "actions/cache"})
        for action, seen in pins.items():
            self.assertEqual(len(seen), 1, action)
        for path in glob.glob(str(ROOT / ".github" / "workflows" / "*.yml")):
            for job_id, job in self.load(Path(path).name)[1]["jobs"].items():
                for st in job["steps"] if "secrets." in str(job) else []:
                    self.assertRegex(st.get("uses", "@" + "0" * 40), r"@[0-9a-f]{40}$", (Path(path).name, job_id))
        _, wf = self.load("backup-keycheck.yml")
        for job in wf["jobs"].values():
            (co,) = [st for st in job["steps"] if str(st.get("uses", "")).startswith("actions/checkout@")]
            self.assertIs(co["with"].get("persist-credentials"), False)
        _, wf = self.load("publish-fallback.yml")
        co = next(st for st in wf["jobs"]["publish"]["steps"] if str(st.get("uses", "")).startswith("actions/checkout@"))
        self.assertNotIn("persist-credentials", co["with"])

    def test_installs_are_hash_locked_and_the_lock_covers_requirements(self):
        """Dec 23 (upgrade scan GHA-3): the job holding the YouTube keys, its rehearsal and CI install exactly the
        pinned, hashed set; requirements-lock.txt pins every requirement (regenerate it when requirements.txt
        changes: the pip-compile command is in its header)."""
        for name, job in (("publish-fallback.yml", "publish"), ("fallback-rehearsal.yml", "rehearse"), ("tests.yml", "pytest"),
                          ("tests.yml", "site")):
            _, wf = self.load(name)
            pips = [st["run"] for st in wf["jobs"][job]["steps"] if "pip install" in st.get("run", "")]
            self.assertEqual(len(pips), 1, name)
            self.assertIn("--require-hashes -r requirements-lock.txt", pips[0], name)
            self.assertNotIn("requirements.txt", pips[0], name)
            py = next(st for st in wf["jobs"][job]["steps"] if str(st.get("uses", "")).startswith("actions/setup-python@"))
            want = "vice-replay-studio/requirements-lock.txt" if job == "site" else "requirements-lock.txt"
            self.assertEqual(py["with"].get("cache-dependency-path"), want, name)
        lock = (ROOT / "requirements-lock.txt").read_text()
        pins = dict(re.findall(r"^([A-Za-z0-9_.-]+)==([^ \\\n]+)", lock, re.M))
        norm = lambda n: re.sub(r"[-_.]+", "-", n).lower()  # noqa: E731
        pins = {norm(k): v for k, v in pins.items()}
        blocks = re.split(r"\n(?=[A-Za-z0-9])", lock.split("\n", 6)[-1])
        for b in blocks:
            if re.match(r"[A-Za-z0-9]", b):
                self.assertIn("--hash=sha256:", b, b[:60])
        for line in (ROOT / "requirements.txt").read_text().splitlines():
            line = line.split("#")[0].strip()
            if not line:
                continue
            name = norm(re.split(r"[<>=!~ \[]", line)[0])
            self.assertIn(name, pins, f"{name} is in requirements.txt but not pinned in requirements-lock.txt")
            low = re.search(r">=\s*([0-9][0-9.]*)", line)
            if low:
                have = [int(x) for x in re.findall(r"\d+", pins[name])[:3]]
                want = [int(x) for x in low.group(1).split(".") if x]
                self.assertGreaterEqual(have[:len(want)], want, (name, pins[name], low.group(1)))

    def test_ci_keeps_the_publish_jobs_layout_and_runs_the_site_tests_apart(self):
        """Dec 23 (upgrade scan GHA-5): the pytest job stays what the publish job runs before uploading (the studio
        alone, nothing else installed), so its green check still vouches for that step; the site job adds the public
        website checkout (read-only, no credentials kept), builds it from the commit (never pushes) and runs the tests
        that skip without it."""
        _, wf = self.load("tests.yml")
        self.assertEqual(wf["permissions"], {"contents": "read"})
        py = wf["jobs"]["pytest"]
        cos = [st for st in py["steps"] if str(st.get("uses", "")).startswith("actions/checkout@")]
        self.assertEqual(len(cos), 1)
        self.assertFalse({"repository", "path"} & set(cos[0].get("with") or {}))
        self.assertFalse([st for st in py["steps"] if "setup-node" in str(st.get("uses", "")) or "playwright" in
                          st.get("run", "")])
        self.assertIn("python -m pytest tests -q", [st.get("run") for st in py["steps"]])
        site = wf["jobs"]["site"]
        self.assertEqual(site["defaults"]["run"]["working-directory"], "vice-replay-studio")
        cos = [st["with"] for st in site["steps"] if str(st.get("uses", "")).startswith("actions/checkout@")]
        self.assertEqual([(c.get("repository"), c["path"]) for c in cos],
                         [(None, "vice-replay-studio"), ("lifestylerich123p-prog/vicereplay-site", "vicereplay-site")])
        self.assertTrue(all(c["persist-credentials"] is False for c in cos))
        runs = [st.get("run", "") for st in site["steps"]]
        self.assertIn("python tools/site_guides.py", runs)
        for bad in ("git push", "git commit", "studio.release", "gh ", "curl "):
            self.assertFalse([r for r in runs if bad in r], bad)
        pw = next(st for st in site["steps"] if "playwright@" in st.get("run", ""))
        _, fn = self.load("site-functional.yml")
        pinned = re.search(r"playwright@[\d.]+", " ".join(st.get("run", "") for st in fn["jobs"]["browser"]["steps"]))
        self.assertIn(pinned.group(0), pw["run"])  # the same pinned browser stack as the live-site checks
        self.assertEqual(pw["working-directory"], "${{ runner.temp }}")  # node_modules outside both checkouts
        files = re.findall(r"tests/\S+\.py", next(r for r in runs if "pytest" in r))
        self.assertGreaterEqual(len(files), 10)
        for f in files:
            self.assertTrue((ROOT / f).exists(), f)

    def test_publish_workflow_is_unchanged_apart_from_the_menu(self):
        text, wf = self.load("publish-fallback.yml")
        self.assertNotIn("check_keys", text)
        self.assertNotIn("studio.keycheck", text)
        self.assertEqual(wf["jobs"]["decide"]["if"], "github.ref == 'refs/heads/main'")
        self.assertEqual(wf["jobs"]["publish"]["if"], "needs.decide.outputs.run == 'yes' && vars.PUBLISH_FALLBACK == 'on'")
        self.assertEqual(wf["concurrency"]["group"], "publish-fallback")
        ins = wf[True]["workflow_dispatch"]["inputs"]
        self.assertEqual(list(ins), ["force"])
        self.assertEqual((ins["force"]["type"], ins["force"]["options"], ins["force"]["default"]), ("choice", ["no", "yes"], "no"))
        self.assertEqual(wf["permissions"], {"contents": "read"})
