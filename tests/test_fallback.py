"""Outage dry-run (Dec 21, docs/OUTAGE-RESILIENCE-2026-12-20.md item 3): it only reads and reports. Slots come from the
gate's config, booked + uploaded items come first, free slots take reserves oldest first, an empty pool is a GAP, and
anything the gate says that the fallback can't fix itself is a HOLD (never a looser rule)."""
import datetime as dt
import re
import unittest
from pathlib import Path

from studio import fallback as F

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
        self._alerts()
        self.assertEqual(F.should_run(now, lock_reader=free, alerts=self.alerts, stop={})[0], True)
        self.assertFalse(F.should_run(now, lock_reader=free, alerts=self.alerts, stop={"stopped": True})[0])
        self._alerts({"at": "2026-12-22T04:00:00-05:00", "job": "publish-run", "by": "worker"})
        self.assertFalse(F.should_run(now, lock_reader=free, alerts=self.alerts, stop={})[0])
        self.assertTrue(F.should_run(now, force=True, lock_reader=free, alerts=self.alerts, stop={})[0])
        held = lambda root: ("abc", {"act": "hold", "holder": "otherhost:1", "what": "upload",
                                     "t": "2026-12-22T10:40:00Z", "expires": "2026-12-22T11:40:00Z"})
        ok, why = F.should_run(now, force=True, lock_reader=held, alerts=self.alerts, stop={})
        self.assertFalse(ok)
        self.assertIn("publish lock", why)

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

    def test_run_order_holds_and_log_line(self):
        import json
        from unittest import mock
        now = dt.datetime(2026, 12, 22, 5, 50, tzinfo=F.ET)
        data = {"queue": {"items": [{"slug": "due", "item": "short", "en": ["2026-12-22", "8:00 AM"]},
                                    {"slug": "bad", "item": "short", "es": ["2026-12-22", "12:30 PM"]},
                                    {"slug": "fresh", "item": "short", "en": ["2026-12-22", "6:00 PM"]}]},
                "reserves": {"reserves": {"res:es": {"registered": "2026-12-01"}}},
                "en": {}, "es": {}, "channel": {}}
        cmds, stamped = [], []
        uploads = iter(["TIME BUDGET: stopped before x", "done"])

        def runner(cmd, **kw):
            cmds.append(" ".join(cmd[2:]))
            out = next(uploads) if cmd[3:5] == ["spend", "upload"] or cmd[2] == "studio.spend" else "ok"
            return mock.Mock(returncode=0, stdout=out, stderr="")

        def checks(ep, lang, slot):
            return [], (["facts last re-checked 2026-12-19: re-check within 2 days of the slot"]
                        if ep.stem != "fresh" else []), {}
        with mock.patch.object(F, "_read", lambda name, rev=None, root=None: data[name]), \
             mock.patch.object(F, "ALERTS", self.alerts), \
             mock.patch.object(F, "should_run", lambda now, force: (True, "Claude's publish run left no log line today")):
            code, s = F.run(now, runner=runner, checks=checks, eligible={"en": set(), "es": {"res"}}, horizon_h=48,
                            recheck=lambda slug: (slug != "bad", "fallback machine re-check" if slug != "bad" else "1 of 3 quotes not found"),
                            stamp=lambda ep, note: stamped.append(ep.stem), tests_ok=lambda: (True, ""))
        self.assertEqual(code, 0)
        self.assertEqual(cmds[0], "studio.approvals verify --fix")
        self.assertTrue(cmds[1].startswith("studio.reserve place res --lang es --slot 2026-12-22 7:00 PM"))
        self.assertEqual([c for c in cmds if c.startswith("studio.spend upload")], ["studio.spend upload --budget-min 40"] * 2)
        self.assertEqual(cmds[-1], "studio.mapseries sync")
        self.assertEqual(stamped, ["due"])
        self.assertEqual([h["slug"] for h in s["held"]], ["bad"])
        line = json.loads(self.alerts.read_text().splitlines()[-1])
        self.assertEqual((line["job"], line["by"], line["needs_owner"]), (F.FALLBACK_JOB, F.FALLBACK_BY, True))
        self.assertIn("HELD: bad", line["what"])
        self.assertIsNone(F.claude_ran(dt.date(2026, 12, 22), self.alerts))  # its own line never stops tomorrow's run

    def test_skip_writes_nothing(self):
        from unittest import mock
        with mock.patch.object(F, "should_run", lambda now, force: (False, "Claude's publish run logged today")), \
             mock.patch.object(F, "ALERTS", self.alerts):
            code, s = F.run(dt.datetime(2026, 12, 22, 5, 50, tzinfo=F.ET), runner=lambda *a, **k: 1 / 0)
        self.assertEqual((code, s["ran"]), (0, False))
        self.assertFalse(self.alerts.exists())
