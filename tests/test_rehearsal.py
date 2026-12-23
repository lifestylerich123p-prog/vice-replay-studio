"""Dec 23 (upgrade scan GHA-1 / FALLBACK-1): the backup publisher's no-keys rehearsal (studio/rehearsal.py,
.github/workflows/fallback-rehearsal.yml). It runs only the publish job's render + QA commands, a reserve re-render and
the read-only outage dry-run, times them, reports problems (never a pass on missing data), and lets the model cache be
saved only when every download is complete."""
import contextlib
import datetime as dt
import io
import json
import re
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from studio import fallback as F
from studio import rehearsal as R

ROOT = Path(__file__).resolve().parent.parent
NOW = dt.datetime(2026, 12, 23, 11, 20, tzinfo=F.ET)


class PickTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        (self.root / "episodes").mkdir()
        for slug in ("past", "up", "next-en", "later", "es-a", "es-b", "both", "long"):
            (self.root / "episodes" / f"{slug}.json").write_text("{}")

    def tearDown(self):
        self.tmp.cleanup()

    def read(self, data):
        return lambda name: data.get(name, {})

    def test_next_booked_not_uploaded_short_per_language(self):
        data = {"queue": {"items": [
            {"slug": "past", "item": "short", "en": ["2026-12-23", "8:00 AM"]},
            {"slug": "up", "item": "short", "en": ["2026-12-23", "6:00 PM"]},
            {"slug": "later", "item": "short", "en": ["2026-12-25", "8:00 AM"]},
            {"slug": "next-en", "item": "short", "en": ["2026-12-24", "8:00 AM"]},
            {"slug": "long", "item": "main", "en": ["2026-12-23", "7:00 PM"]},
            {"slug": "missing-file", "item": "short", "en": ["2026-12-23", "9:00 PM"]},
            {"slug": "es-b", "item": "short", "es": ["2026-12-24", "7:00 PM"], "es_only": True},
            {"slug": "es-a", "item": "short", "es": ["2026-12-24", "12:30 PM"]}]},
            "en": {"v1": {"slug": "up", "item": "short"}}, "es": {}}
        self.assertEqual(R.pick(NOW, self.root, self.read(data)), {"en": "next-en", "es": "es-a"})

    def test_all_uploaded_still_renders_the_next_booked_one_and_nothing_booked_is_none(self):
        data = {"queue": {"items": [{"slug": "up", "item": "short", "en": ["2026-12-23", "6:00 PM"]},
                                    {"slug": "both", "item": "short", "en": ["2026-12-24", "6:00 PM"]}]},
                "en": {"a": {"slug": "up", "item": "short"}, "b": {"slug": "both", "item": "short"}}}
        self.assertEqual(R.pick(NOW, self.root, self.read(data)), {"en": "up", "es": None})

    def test_first_reserve_is_the_oldest_eligible_unbooked_one(self):
        data = {"queue": {"items": [{"slug": "booked", "item": "short", "es": ["2026-12-24", "7:00 PM"]}]},
                "reserves": {"reserves": {"new:es": {"registered": "2026-12-10"}, "old:es": {"registered": "2026-12-01"},
                                          "booked:es": {"registered": "2026-11-01"},
                                          "bad:es": {"registered": "2026-11-02"},
                                          "used:en": {"registered": "2026-11-03", "placed": "2026-12-01"}}},
                "en": {}, "es": {}}
        got = R.first_reserves(self.root, {"en": {"used"}, "es": {"new", "old", "booked"}}, self.read(data))
        self.assertEqual(got, {"en": None, "es": "old"})


class CommandTest(unittest.TestCase):
    """The rehearsal runs the publish chain's own commands, and nothing that uploads, books or pushes."""

    def test_render_is_the_publish_jobs_own_command(self):
        from studio import spend
        slug = "rehearsal-test-no-such-render"
        for lang, ne, ns in (("en", True, False), ("es", False, True)):
            with mock.patch.object(spend, "ROOT", Path(tempfile.mkdtemp())):
                need = spend.renders_needed({"slug": slug, "item": "short"}, ne, ns)
            self.assertEqual([c[2:] for c in need], [R.render_cmd(slug, lang)], lang)
            self.assertEqual(need[0][:2], ["python", "-m"])

    def test_qa_is_the_gates_own_command(self):
        from studio import approvals
        seen = []

        def fake(cmd, **kw):
            seen.append(cmd[2:])
            return mock.Mock(stdout='{"blockers": [], "advice": []}', stderr="", returncode=0)
        with mock.patch.object(approvals.subprocess, "run", fake):
            approvals.gate("episodes/x.json", "youtube-en")
            approvals.gate("episodes/x.json", "youtube-es")
        self.assertEqual(seen, [R.qa_cmd("x", "en"), R.qa_cmd("x", "es")])

    def test_only_render_qa_restore_and_dryrun_commands(self):
        cmds = [R.render_cmd("s", "en"), R.render_cmd("s", "es"), R.qa_cmd("s", "en"), R.qa_cmd("s", "es"),
                R.restore_cmd("s", "es"), R.DRYRUN, R.TESTS]
        heads = {" ".join(c[:2]) if c[0] != "studio.make_video" else c[0] for c in cmds}
        self.assertEqual(heads, {"studio.make_video", "studio.vice publish", "studio.reserve restore",
                                 "studio.fallback dryrun", "studio.approvals tests"})
        # the code (strings it runs, modules it imports), not the docstrings that explain what it mirrors
        import ast
        tree = ast.parse((ROOT / "studio" / "rehearsal.py").read_text())
        docs = {id(n.body[0].value) for n in ast.walk(tree) if isinstance(n, (ast.Module, ast.FunctionDef))
                and n.body and isinstance(n.body[0], ast.Expr) and isinstance(n.body[0].value, ast.Constant)}
        strings = [n.value for n in ast.walk(tree) if isinstance(n, ast.Constant) and isinstance(n.value, str)
                   and id(n) not in docs]
        imports = [a.name for n in ast.walk(tree) if isinstance(n, (ast.Import, ast.ImportFrom)) for a in n.names]
        self.assertFalse({"spend", "ship", "youtube_es", "youtube_upload", "release", "publock", "approvals",
                          "reserve", "comments", "instagram_upload"} & set(imports), imports)
        self.assertFalse([x for x in strings if x in ("place", "upload", "evaluate", "push", "commit", "--force",
                                                      "--upload", "--apply", "register")])
        self.assertFalse([x for x in strings for b in ("studio.spend", "studio.ship", "youtube_es", "youtube_upload",
                                                       "studio.release", "studio.publock", "REFRESH_TOKEN", "git push")
                          if b in x])
        self.assertIn("--recheck", R.DRYRUN)  # reads every quoted page from GitHub's network; writes nothing kept


class FakeRunner:
    """Pretends to be the commands: writes the render / draft files they would write, returns canned results."""

    def __init__(self, root, render_rc=0, blockers=(), restore_out="restored: identical artifact", dry=None, tests_rc=0):
        self.root, self.cmds, self.tests_rc = root, [], tests_rc
        self.render_rc, self.blockers, self.restore_out = render_rc, list(blockers), restore_out
        self.dry = dry if dry is not None else json.dumps({"langs": {
            "en": {"rows": [{"slot": ["2026-12-24", "8:00 AM"], "slug": "a", "kind": "booked", "steps": [], "holds": [],
                             "recheck": {"quotes": 3, "not_found": []}}], "covered_slots": 1, "days_of_cover": 0.5},
            "es": {"rows": [], "covered_slots": 0, "days_of_cover": 0}}}, indent=1)

    def __call__(self, cmd, cwd=None, capture_output=True, text=True, timeout=None):
        mod = cmd[2:]
        self.cmds.append(" ".join(mod))
        self.timeouts = getattr(self, "timeouts", []) + [timeout]
        if mod[0] == "studio.make_video":
            slug = Path(mod[1]).stem
            if not self.render_rc:
                R.video_path(slug, "es" if "--es" in mod else "en", self.root).parent.mkdir(parents=True, exist_ok=True)
                R.video_path(slug, "es" if "--es" in mod else "en", self.root).write_bytes(b"mp4")
            return mock.Mock(returncode=self.render_rc, stdout="render log\nboom" if self.render_rc else "ok", stderr="")
        if mod[:2] == ["studio.vice", "publish"]:
            slug = Path(mod[2]).stem
            d = self.root / "output" / slug
            d.mkdir(parents=True, exist_ok=True)
            draft = {"blockers": ["upload token unavailable or expired: reconnect YouTube (tools/youtube_auth.py)"]
                     + self.blockers}
            (d / ("draft-es.json" if "--lang" in mod else "draft.json")).write_text(json.dumps(draft))
            return mock.Mock(returncode=0, stdout=json.dumps(draft), stderr="")
        if mod[:2] == ["studio.reserve", "restore"]:
            return mock.Mock(returncode=0, stdout=self.restore_out, stderr="")
        if mod[:2] == ["studio.fallback", "dryrun"]:
            return mock.Mock(returncode=0, stdout=self.dry, stderr="")
        if mod[:2] == ["studio.approvals", "tests"]:
            return mock.Mock(returncode=self.tests_rc, stdout="1 failed" if self.tests_rc else "ok", stderr="")
        raise AssertionError(f"unexpected command {mod}")


class RunTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.ticks = iter(range(0, 10_000, 90))  # 1.5 min per clock read pair

    def tearDown(self):
        self.tmp.cleanup()

    def _run(self, runner, picks=None, reserves=None):
        picks = picks if picks is not None else {"en": "a", "es": "b"}
        reserves = reserves if reserves is not None else {"en": "ra", "es": "rb"}
        with contextlib.redirect_stdout(io.StringIO()):
            return R.run(runner, NOW, picks, reserves, self.root, wall=lambda: 0.0, clock=lambda: next(self.ticks))

    def test_clean_run_order_timings_and_lines(self):
        fr = FakeRunner(self.root)
        res = self._run(fr)
        self.assertEqual(fr.cmds, ["studio.make_video episodes/a.json --short", "studio.vice publish episodes/a.json",
                                   "studio.make_video episodes/b.json --short --es",
                                   "studio.vice publish episodes/b.json --lang es",
                                   "studio.approvals tests",
                                   "studio.fallback dryrun --days 4 --recheck --json",
                                   "studio.reserve restore ra --lang en", "studio.vice publish episodes/ra.json",
                                   "studio.reserve restore rb --lang es", "studio.vice publish episodes/rb.json --lang es"])
        self.assertTrue(all(t and t > 0 for t in fr.timeouts))  # every step has a time limit
        self.assertTrue(res["ok"], res["problems"])
        self.assertEqual([s["min"] for s in res["steps"]], [1.5] * 10)
        lines = R.lines_of(res)
        self.assertEqual(lines[-1], "RESULT: OK")
        self.assertIn("step: render EN a: 1.5 min (exit 0)", lines)
        self.assertIn("total: 15.0 min", lines)
        self.assertIn("machine re-check from GitHub's network: 3 of 3 quotes found", lines)
        self.assertFalse([ln for ln in lines if ln.startswith("PROBLEM")])
        md = R._summary_md(lines)
        self.assertIn("| render EN a | 1.5 | 0 |", md)

    def test_a_failing_test_suite_is_a_problem_and_reserves_json_is_kept(self):
        """Review Dec 23: the outage run's test step runs with the models present; and the restores must not change
        the registered records (the dry-run reads them, and the rehearsal keeps nothing)."""
        store = self.root / "content" / "learn" / "reserves.json"
        store.parent.mkdir(parents=True, exist_ok=True)
        store.write_text('{"reserves": {"ra:en": {"artifact": {"sha256": "registered"}}}}\n')
        before = store.read_bytes()
        fr = FakeRunner(self.root, tests_rc=1)
        real = fr.__call__

        def restoring(cmd, **kw):
            if cmd[2:4] == ["studio.reserve", "restore"]:
                store.write_text('{"reserves": {"ra:en": {"artifact": {"sha256": "runner"}}}}\n')
            return real(cmd, **kw)
        res = self._run(restoring)
        self.assertTrue(any(p.startswith("the test suite failed on the runner") for p in res["problems"]), res["problems"])
        self.assertEqual(store.read_bytes(), before)

    def test_a_failed_render_is_a_problem_and_skips_its_qa(self):
        fr = FakeRunner(self.root, render_rc=1)
        res = self._run(fr)
        self.assertFalse(res["ok"])
        self.assertTrue(res["problems"][0].startswith("render failed on the runner: a (EN, exit 1)"))
        self.assertNotIn("studio.vice publish episodes/a.json", fr.cmds)
        self.assertIn("RESULT: FAIL", R.lines_of(res))

    def test_a_render_that_leaves_no_new_file_is_a_failure(self):
        fr = FakeRunner(self.root)
        with mock.patch.object(R, "_fresh", lambda path, since: False):
            res = self._run(fr, reserves={})
        self.assertTrue(any(p.startswith("render failed") for p in res["problems"]))

    def test_qa_blockers_are_problems_but_the_no_keys_line_is_not(self):
        fr = FakeRunner(self.root, blockers=["QC loudness: -9 LUFS (too loud)"])
        res = self._run(fr)
        qa = [p for p in res["problems"] if p.startswith("QA of the runner's render")]
        self.assertEqual(len(qa), 2)
        self.assertIn("QC loudness", qa[0])
        self.assertNotIn("upload token", " ".join(res["problems"]))

    def test_qa_without_a_fresh_draft_is_a_problem_never_a_pass(self):
        self.assertIsNone(R.qa_blockers("x", "en", "", self.root, since=0))
        (self.root / "output" / "x").mkdir(parents=True)
        (self.root / "output" / "x" / "draft.json").write_text(json.dumps({"blockers": []}))
        self.assertIsNone(R.qa_blockers("x", "en", "", self.root, since=9e12))  # an old draft from another run
        self.assertEqual(R.qa_blockers("x", "en", "", self.root, since=0), [])
        out = 'log\n{"blockers": ["short: upload token unavailable or expired: x", "QC black frames"]}'
        self.assertEqual(R.qa_blockers("y", "es", out, self.root, since=0), ["QC black frames"])

    def test_reserve_rerender_failure_is_a_problem_a_different_file_is_only_noted(self):
        res = self._run(FakeRunner(self.root, restore_out="restored: hash differs (re-evaluate before placing)"))
        self.assertTrue(res["ok"])
        self.assertTrue(any("differs from the registered one" in i for i in res["info"]))

        class Boom(FakeRunner):
            def __call__(self, cmd, **kw):
                if cmd[2:4] == ["studio.reserve", "restore"]:
                    self.cmds.append(" ".join(cmd[2:]))
                    return mock.Mock(returncode=1, stdout="render failed: piper failed", stderr="")
                return super().__call__(cmd, **kw)
        res = self._run(Boom(self.root))
        self.assertEqual(len([p for p in res["problems"] if p.startswith("reserve re-render failed")]), 2)

    def test_nothing_to_render_in_a_language_is_a_problem(self):
        res = self._run(FakeRunner(self.root), picks={"en": "a", "es": None}, reserves={"en": None, "es": None})
        self.assertEqual([p for p in res["problems"] if "nothing to render" in p],
                         ["ES: nothing to render (no booked Short ahead, no eligible reserve): the runner's render was "
                          "not tested for this language"])

    def test_dryrun_summary(self):
        out = "warning first\n" + json.dumps({"langs": {"en": {"covered_slots": 2, "days_of_cover": 1, "rows": [
            {"slot": ["2026-12-24", "8:00 AM"], "slug": "a", "holds": ["check failed: OSError: x"],
             "recheck": {"quotes": 2, "not_found": ["u1", "u2"]}},
            {"slot": ["2026-12-24", "6:00 PM"], "slug": "b", "holds": ["machine re-check would fail today: 1 of 1"],
             "recheck": {"quotes": 1, "not_found": ["u3"]}}]}}}, indent=1)
        info, probs = R.dryrun_summary(out)
        self.assertIn("dry-run EN: 2 slot(s) covered before the first gap/hold (~1 days)", info)
        self.assertTrue(any(p.startswith("the gate's checks crashed on the runner for a") for p in probs))
        self.assertTrue(any(p.startswith("machine re-check: none of 3 quotes") for p in probs))
        # some quotes missing = HELD Shorts on an outage day (the designed behaviour): reported, not a problem
        part = json.dumps({"langs": {"es": {"covered_slots": 1, "days_of_cover": 0.5, "rows": [
            {"slot": ["2026-12-24", "7:00 PM"], "slug": "c", "holds": ["machine re-check would fail today"],
             "recheck": {"quotes": 4, "not_found": ["u"]}}]}}}, indent=1)
        info, probs = R.dryrun_summary(part)
        self.assertEqual(probs, [])
        self.assertIn("machine re-check from GitHub's network: 3 of 4 quotes found", info)
        # Dec 23: blocked pages and changed pages are told apart
        both = json.dumps({"langs": {"en": {"covered_slots": 0, "days_of_cover": 0, "rows": [
            {"slot": ["2026-12-24", "8:00 AM"], "slug": "d", "holds": ["machine re-check would fail today"],
             "recheck": {"quotes": 5, "not_found": ["https://game8.co/a", "https://game8.co/b", "https://vgc.example/c"],
                         "unreadable": {"https://game8.co/a": "blocked", "https://game8.co/b": "blocked"}}}]}}})
        info, probs = R.dryrun_summary(both)
        self.assertIn("  pages GitHub's runner could not read: game8.co (blocked)", info)
        self.assertIn("  pages read without the quote (changed since it was recorded? re-check them): vgc.example x1", info)
        self.assertTrue(R.dryrun_summary("Traceback: boom")[1])

    def test_unreadable_queue_is_reported(self):
        with mock.patch.object(R, "pick", side_effect=OSError("gone")), \
             mock.patch.object(R, "first_reserves", return_value={}), contextlib.redirect_stdout(io.StringIO()):
            res = R.run(FakeRunner(self.root), NOW, None, None, self.root, wall=lambda: 0.0,
                        clock=lambda: next(self.ticks))
        self.assertTrue(any("could not read the booked queue" in p for p in res["problems"]))


class ReportTest(unittest.TestCase):
    T = dt.datetime(2026, 12, 23, 16, 50, tzinfo=dt.timezone.utc)
    GOOD = "step: render EN a: 2 min (exit 0)\ntotal: 2.0 min\nRESULT: OK"

    def test_a_clean_run_is_ok(self):
        res = R.summary("success", "true", self.GOOD, "yes", "", "https://x/run", self.T)
        self.assertEqual((res["ok"], res["problems"]), (True, []))

    def test_missing_data_is_never_a_pass(self):
        for result, ok, lines, models in (("failure", "", "", ""), ("success", "true", "step: x\n", "yes"),
                                          ("cancelled", "", "", ""), ("success", "false", self.GOOD, "yes")):
            res = R.summary(result, ok, lines, models, now=self.T)
            self.assertFalse(res["ok"], (result, ok, lines))

    def test_problems_carry_over_and_incomplete_models_are_a_problem(self):
        res = R.summary("success", "false", "PROBLEM: render failed on the runner: a\nRESULT: FAIL", "yes", now=self.T)
        self.assertEqual([p["what"] for p in res["problems"]], ["render failed on the runner: a"])
        res = R.summary("success", "true", self.GOOD, "no", "speech model faster-whisper-small", "https://x/run", self.T)
        self.assertIn("faster-whisper-small", res["problems"][0]["what"])
        self.assertEqual(res["problems"][-1], {"level": "info", "what": "run: https://x/run"})

    def test_step_minutes_from_githubs_jobs_api(self):
        api = lambda method, path, token: {"jobs": [  # noqa: E731
            {"name": "report", "steps": []},
            {"name": "rehearse", "steps": [
                {"name": "Install ffmpeg", "started_at": "2026-12-23T16:20:00Z", "completed_at": "2026-12-23T16:21:30Z",
                 "conclusion": "success"},
                {"name": "broken", "started_at": None}]}]}
        self.assertEqual(R.step_minutes("o/r", "1", "t", api), [("Install ffmpeg", 1.5, "success")])
        self.assertIsNone(R.step_minutes("o/r", "1", "t", lambda *a: 1 / 0))

    def test_issue_mode_syncs_one_issue_and_is_red_on_a_problem(self):
        calls = []
        env = {"RESULT": "success", "OK": "false", "LINES": "PROBLEM: QA of x found 1 blocker(s)\nRESULT: FAIL",
               "MODELS": "yes", "GITHUB_TOKEN": "t", "GITHUB_REPOSITORY": "o/r", "RUN_ID": "5"}
        from studio import monitor
        buf = io.StringIO()
        with mock.patch.dict("os.environ", env, clear=True), contextlib.redirect_stdout(buf), \
             mock.patch.object(monitor, "sync_issue", lambda res, label, repo, token, prefix: calls.append(
                 (res["ok"], label, repo, prefix)) or "opened"), \
             mock.patch.object(R, "step_minutes", return_value=[("Install ffmpeg", 1.5, "success")]):
            self.assertEqual(R.main(["issue"]), 1)
        self.assertEqual(calls, [(False, "backup-rehearsal", "o/r", "Vice Replay backup publisher rehearsal")])
        self.assertIn("::error::QA of x found 1 blocker(s)", buf.getvalue())
        self.assertIn("| Install ffmpeg | 1.5 | success |", buf.getvalue())
        env.update(OK="true", LINES="RESULT: OK")
        calls.clear()
        with mock.patch.dict("os.environ", env, clear=True), contextlib.redirect_stdout(io.StringIO()), \
             mock.patch.object(monitor, "sync_issue", lambda res, *a, **k: calls.append(res["ok"]) or "closed"), \
             mock.patch.object(R, "step_minutes", return_value=None):
            self.assertEqual(R.main(["issue"]), 0)
        self.assertEqual(calls, [True])
        # no token: still red on a problem, issue step skipped
        with mock.patch.dict("os.environ", {"RESULT": "failure"}, clear=True), contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(R.main(["issue"]), 1)

    def test_github_output_hands_over_ok_and_lines_and_stays_green(self):
        res = {"ok": False, "problems": ["a"], "info": ["i"], "steps": [], "picks": {}, "reserves": {}}
        with tempfile.TemporaryDirectory() as d:
            out = Path(d) / "out"
            with mock.patch.object(R, "run", return_value=res), contextlib.redirect_stdout(io.StringIO()), \
                 mock.patch.dict("os.environ", {}, clear=True):
                self.assertEqual(R.main(["run", "--github-output", str(out)]), 0)
            text = out.read_text()
        self.assertIn("ok=false\n", text)
        self.assertIn(f"lines<<{R.EOF_MARK}\nPROBLEM: a\n", text)
        self.assertTrue(text.endswith(f"\n{R.EOF_MARK}\n"))

    def test_the_report_job_runs_on_the_standard_library_alone(self):
        """The report job checks out only studio/ and installs nothing (python -S: no site-packages)."""
        import shutil
        import subprocess
        import sys
        with tempfile.TemporaryDirectory() as d:
            shutil.copytree(ROOT / "studio", Path(d) / "studio", ignore=shutil.ignore_patterns("__pycache__"))
            code = ("import sys; sys.path.insert(0, '.'); import studio.rehearsal as R, studio.monitor; "
                    "r = R.summary('success', 'true', 'RESULT: OK', 'yes'); assert r['ok']; "
                    "assert R.missing(hub=__import__('pathlib').Path('/nonexistent'))")
            r = subprocess.run([sys.executable, "-S", "-c", code], cwd=d, capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stderr[-500:])


class ModelsTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        for sub in ("studio", "config", "media/official-hd", "assets/voice"):
            (self.root / sub).mkdir(parents=True)
        (self.root / "studio" / "make_video.py").write_text('KOKORO_FILES = ["k.onnx", "v.bin"]\n')
        (self.root / "config" / "channel.json").write_text(json.dumps({"voice": "af_heart",
                                                                       "voice_es": "piper:es_MX-claude-high"}))
        (self.root / "media" / "official-hd.json").write_text(json.dumps({"a.jpg": ["z", "A.jpg"], "b.jpg": ["z", "B.jpg"]}))
        self.hub = self.root / "hub"

    def tearDown(self):
        self.tmp.cleanup()

    def test_everything_missing_then_complete(self):
        gaps = R.missing(self.root, self.hub)
        self.assertEqual(gaps, ["voice model assets/voice/k.onnx", "voice model assets/voice/v.bin",
                                "voice model assets/voice/es_MX-claude-high.onnx",
                                "voice model assets/voice/es_MX-claude-high.onnx.json",
                                "2 of 2 official HD pictures in media/official-hd (first: a.jpg)",
                                "speech model faster-whisper-base", "speech model faster-whisper-small"])
        for f in ("k.onnx", "v.bin", "es_MX-claude-high.onnx", "es_MX-claude-high.onnx.json"):
            (self.root / "assets" / "voice" / f).write_bytes(b"x")
        for f in ("a.jpg", "b.jpg"):
            (self.root / "media" / "official-hd" / f).write_bytes(b"x")
        for m in R.WHISPER_MODELS:
            snap = self.hub / f"models--Systran--faster-whisper-{m}" / "snapshots" / "rev"
            snap.mkdir(parents=True)
            (snap / "model.bin").write_bytes(b"x")
        self.assertEqual(R.missing(self.root, self.hub), [])
        (self.root / "media" / "official-hd" / "b.jpg").unlink()  # one picture short = not complete (never saved)
        self.assertEqual(R.missing(self.root, self.hub), ["1 of 2 official HD pictures in media/official-hd (first: b.jpg)"])

    def test_unreadable_lists_are_gaps_not_passes(self):
        (self.root / "studio" / "make_video.py").write_text("x = 1\n")
        (self.root / "config" / "channel.json").write_text("{")
        gaps = R.missing(self.root, self.hub)
        self.assertIn("the Kokoro file list (KOKORO_FILES) was not found in studio/make_video.py", gaps)
        self.assertIn("config/channel.json unreadable (which voices?)", gaps)

    def test_models_ready_output(self):
        with tempfile.TemporaryDirectory() as d:
            out = Path(d) / "o"
            with mock.patch.object(R, "missing", return_value=["speech model faster-whisper-small"]), \
                 contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(R.main(["models-ready", "--github-output", str(out)]), 0)
            self.assertEqual(out.read_text(), "complete=no\nmissing=speech model faster-whisper-small\n")

    def test_the_lists_match_the_renderer_and_qa(self):
        """Every Whisper size the render + QA path loads is in the completeness list; the Kokoro files are the
        renderer's own."""
        sizes = set()
        for rel in ("studio/make_video.py", "studio/vice/qc.py"):
            for m in re.findall(r"WhisperModel\(([^,]+),", (ROOT / rel).read_text()):
                sizes |= {x for x in re.findall(r'"([\w.-]+)"', m) if re.match(r"(tiny|base|small|medium|large|distil)", x)}
        self.assertTrue(sizes)
        self.assertLessEqual(sizes, set(R.WHISPER_MODELS))
        try:
            from studio import make_video
        except ImportError:
            self.skipTest("renderer dependencies not installed")
        self.assertEqual(R._kokoro_files(), list(make_video.KOKORO_FILES))

    def test_cache_key_hashes_the_files_that_decide_the_downloads(self):
        try:
            import yaml
        except ImportError:
            self.skipTest("PyYAML not installed")
        wf = yaml.safe_load((ROOT / ".github" / "workflows" / "fallback-rehearsal.yml").read_text())
        key = next(st for st in wf["jobs"]["rehearse"]["steps"] if st.get("id") == "cache")["with"]["key"]
        for f in ("media/official-hd.json", "studio/make_video.py", "studio/vice/qc.py", "config/channel.json",
                  "studio/officialhd.py"):
            self.assertIn(f"'{f}'", key)
            self.assertTrue((ROOT / f).exists(), f)


if __name__ == "__main__":
    unittest.main()
