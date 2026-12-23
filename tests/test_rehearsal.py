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


class AccessTest(unittest.TestCase):
    """Dec 23 (upgrade scan round 2 F4/F5): the rehearsal prints one GITHUB_ACCESS line (per-host page reads from
    GitHub's network, successes too) that Claude imports from the public job log into sourcecheck.BACKUP_ACCESS; a host
    no rehearsal tested stays absent (untested), and the workflow itself writes nothing."""
    DRY = json.dumps({"langs": {
        "en": {"covered_slots": 1, "days_of_cover": 0.5, "rows": [
            {"slot": ["2026-12-24", "8:00 AM"], "slug": "a", "kind": "booked", "holds": [],
             "recheck": {"quotes": 4, "not_found": ["https://game8.co/x", "https://game8.co/x"],
                         "unreadable": {"https://game8.co/x": "bot-protected"},
                         "read": {"https://game8.co/x": {"status": "bot-protected", "quotes": 2, "found": 0},
                                  "https://www.gtabase.com/y": {"status": "readable", "quotes": 2, "found": 2}}}}]},
        "es": {"covered_slots": 0, "days_of_cover": 0, "rows": [
            {"slot": ["2026-12-24", "7:00 PM"], "slug": "a-es", "kind": "booked", "holds": [],
             "recheck": {"quotes": 2, "not_found": [],
                         "read": {"https://www.gtabase.com/y": {"status": "readable", "quotes": 1, "found": 1},
                                  "https://www.gtabase.com/z": {"status": "error-28", "quotes": 1, "found": 0}}}}]}}},
        indent=1)

    def test_host_access_counts_pages_and_quotes_per_host(self):
        acc = R.host_access("noise first\n" + self.DRY)
        self.assertEqual(acc["game8.co"], {"urls": 1, "readable": 0, "statuses": {"bot-protected": 1}, "quotes": 2,
                                           "found": 0})
        self.assertEqual(acc["www.gtabase.com"], {"urls": 2, "readable": 1, "statuses": {"readable": 2, "error-28": 1},
                                                  "quotes": 4, "found": 3})
        self.assertEqual(R.host_access("Traceback: boom"), {})

    def test_dead_pages_are_page_facts_never_host_blocks(self):
        """Dec 23 (round 2 review, F4F5-dead-pages-count-as-host-block): a 404 / unfollowed 3xx page is dead the same way
        from any network. It is counted apart (dead), never against its host: an xbox.com error-301 page next to a
        readable xbox.com page gives readable 1/1, and a host known only from dead pages stays untested."""
        dry = json.dumps({"langs": {"en": {"rows": [
            {"slot": ["2026-12-24", "8:00 AM"], "slug": "a", "kind": "booked", "holds": [], "recheck": {"read": {
                "https://www.xbox.com/en-US/old": {"status": "error-301", "quotes": 1, "found": 0},
                "https://www.xbox.com/en-US/games/gta-vi": {"status": "readable", "quotes": 2, "found": 2},
                "https://gone.example/x": {"status": "not-found", "quotes": 1, "found": 0},
                "https://mixed.example/y": {"status": "error-301", "quotes": 1, "found": 0}}}},
            {"slot": ["2026-12-24", "6:00 PM"], "slug": "b", "kind": "booked", "holds": [], "recheck": {"read": {
                "https://mixed.example/y": {"status": "bot-protected", "quotes": 1, "found": 0}}}}]}}})
        acc = R.host_access(dry)
        self.assertEqual(acc["www.xbox.com"], {"urls": 1, "readable": 1, "statuses": {"readable": 1}, "quotes": 2,
                                               "found": 2, "dead": 1, "dead_statuses": {"error-301": 1}})
        self.assertEqual(acc["gone.example"], {"urls": 0, "readable": 0, "statuses": {}, "quotes": 0, "found": 0,
                                               "dead": 1, "dead_statuses": {"not-found": 1}})
        # a page dead in one read and blocked in another is not dead everywhere: it counts against its host
        self.assertEqual((acc["mixed.example"]["urls"], acc["mixed.example"]["readable"]), (1, 0))
        parsed = R.parse_access(R.access_line(acc, "2026-12-27T14:52+00:00"))
        cur = R.merge_access(None, parsed, "9")
        self.assertEqual((cur["hosts"]["www.xbox.com"]["status"], cur["hosts"]["www.xbox.com"]["pages"]),
                         ("readable", "1/1"))
        self.assertNotIn("gone.example", cur["hosts"])    # untested, never "blocked"
        self.assertEqual(cur["hosts"]["mixed.example"]["status"], "blocked")
        md = R._access_md(acc)
        self.assertIn("| www.xbox.com | 1/1 | 2/2 | readable x1; dead pages x1 (error-301 x1) |", md)
        self.assertIn("| gone.example | 0/0 | 0/0 | dead pages x1 (not-found x1) |", md)

    def test_the_run_2_legacy_line_never_imports_a_dead_page_as_a_blocked_host(self):
        """Dec 23 (round 2 review): the second rehearsal's failures-only line (job log of Dec 23) imports game8.co,
        kotaku.com and www.videogameschronicle.com, but not www.xbox.com (error-301: a dead page from any network)."""
        log = ("2026-12-23T04:55:19.2155306Z   pages GitHub's runner could not read: game8.co (error-202), kotaku.com "
               "(bot-protected), www.videogameschronicle.com (bot-protected), www.xbox.com (error-301)\n")
        parsed = R.parse_access(log)
        self.assertEqual(sorted(parsed["hosts"]), ["game8.co", "kotaku.com", "www.videogameschronicle.com"])
        self.assertIsNone(R.parse_access("2026-12-23T04:55:19Z   pages GitHub's runner could not read: "
                                         "www.xbox.com (error-301), gone.example (not-found)\n"))  # nothing to import

    def test_a_failures_only_line_never_replaces_same_day_per_page_counts(self):
        """Dec 23 (round 2 review, F5-legacy-unreadable-overclaims): importing an older-format log after a complete one
        of the same day keeps the per-page counts; a newer failures-only line still replaces older counts."""
        old = {"hosts": {"kotaku.com": {"status": "partial", "pages": "2/3", "statuses": {"readable": 2},
                                        "tested": "2026-12-23", "run": "7"}}}
        legacy = R.parse_access("2026-12-23T04:55:19Z   pages GitHub's runner could not read: kotaku.com "
                                "(bot-protected)\n")
        self.assertEqual(R.merge_access(json.loads(json.dumps(old)), legacy, "8")["hosts"]["kotaku.com"]["pages"],
                         "2/3")
        newer = R.parse_access("2026-12-24T04:55:19Z   pages GitHub's runner could not read: kotaku.com "
                               "(bot-protected)\n")
        self.assertEqual(R.merge_access(json.loads(json.dumps(old)), newer, "9")["hosts"]["kotaku.com"]["status"],
                         "unreadable")

    def test_the_line_round_trips_through_a_github_log_and_merges(self):
        acc = R.host_access(self.DRY)
        line = R.access_line(acc, "2026-12-27T14:52+00:00")
        self.assertNotIn("\n", line)
        log = ("\ufeff2026-12-27T14:40:01.1Z Current runner version\n"
               f"2026-12-27T14:52:10.2Z {line}\n2026-12-27T14:52:10.3Z RESULT: OK\n")
        parsed = R.parse_access(log)
        self.assertEqual((parsed["at"], parsed["complete"], parsed["hosts"]), ("2026-12-27T14:52+00:00", True, acc))
        old = {"hosts": {"kotaku.com": {"status": "unreadable", "tested": "2026-12-23"},
                         "www.gtabase.com": {"status": "readable", "tested": "2026-12-30"}}}
        cur = R.merge_access(old, parsed, "123")
        self.assertEqual(cur["hosts"]["game8.co"], {"status": "blocked", "pages": "0/1",
                                                    "statuses": {"bot-protected": 1}, "quotes": 2, "found": 0,
                                                    "tested": "2026-12-27", "run": "123"})
        self.assertEqual(cur["hosts"]["kotaku.com"]["tested"], "2026-12-23")   # not tested this time: kept as it was
        self.assertEqual(cur["hosts"]["www.gtabase.com"]["tested"], "2026-12-30")  # newer data never overwritten
        fresh = R.merge_access(None, parsed, "123")
        self.assertEqual(fresh["hosts"]["www.gtabase.com"]["status"], "partial")
        self.assertEqual(fresh["hosts"]["www.gtabase.com"]["pages"], "1/2")
        self.assertEqual(set(fresh["hosts"]), {"game8.co", "www.gtabase.com"})  # nothing else: untested stays absent

    def test_the_older_failures_only_line_imports_as_unreadable(self):
        log = ("2026-12-23T04:55:19.2154555Z machine re-check from GitHub's network: 95 of 120 quotes found\n"
               "2026-12-23T04:55:19.2155306Z   pages GitHub's runner could not read: game8.co (error-202), kotaku.com "
               "(bot-protected), www.videogameschronicle.com (bot-protected)\n")
        parsed = R.parse_access(log)
        self.assertFalse(parsed["complete"])
        self.assertEqual(sorted(parsed["hosts"]), ["game8.co", "kotaku.com", "www.videogameschronicle.com"])
        cur = R.merge_access(None, parsed, "1001")
        self.assertEqual(cur["hosts"]["game8.co"], {"status": "unreadable", "pages": None,
                                                    "statuses": {"error-202": None}, "quotes": None, "found": None,
                                                    "tested": "2026-12-23", "run": "1001"})
        self.assertIsNone(R.parse_access("nothing here\n"))
        # a newer full line in the same log wins over the old line
        both = log + "2026-12-23T05:00:00.0Z " + R.access_line(R.host_access(self.DRY), "2026-12-23T05:00+00:00")
        self.assertTrue(R.parse_access(both)["complete"])

    def test_import_access_writes_only_the_access_file_and_feeds_preflight(self):
        from studio import sourcecheck
        with tempfile.TemporaryDirectory() as d:
            dest, log = Path(d) / "backup-access.json", Path(d) / "job.log"
            log.write_text("2026-12-27T14:52:10.2Z " + R.access_line(R.host_access(self.DRY), "2026-12-27T14:52+00:00"))
            buf = io.StringIO()
            with mock.patch.object(sourcecheck, "BACKUP_ACCESS", dest), contextlib.redirect_stdout(buf):
                self.assertEqual(R.main(["import-access", "--file", str(log)]), 0)
                ep = {"claims": [{"claim": "c", "evidence": [{"url": "https://game8.co/x", "quote": "q" * 20}]}]}
                line = sourcecheck.backup_line(ep)
            self.assertIn("game8.co", buf.getvalue())
            self.assertEqual(json.loads(dest.read_text())["hosts"]["game8.co"]["run"], "file:job.log")
            self.assertIn("HOLDS it: 1 of 1 quotes", line)
            log.write_text("no marker\n")
            with mock.patch.object(sourcecheck, "BACKUP_ACCESS", Path(d) / "other.json"), \
                 contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(R.main(["import-access", "--file", str(log)]), 1)
            self.assertFalse((Path(d) / "other.json").exists())
            with contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(R.main(["import-access"]), 2)

    def test_the_job_log_is_read_from_the_public_api_without_a_token(self):
        seen = []

        def get(url):
            seen.append(url)
            if url.endswith("/jobs?per_page=30"):
                return json.dumps({"jobs": [{"name": "report", "id": 1}, {"name": "rehearse", "id": 77}]})
            return "log text"
        self.assertEqual(R._job_log("5", "o/r", get), "log text")
        self.assertEqual(seen, ["https://api.github.com/repos/o/r/actions/runs/5/jobs?per_page=30",
                                "https://api.github.com/repos/o/r/actions/jobs/77/logs"])
        with self.assertRaises(LookupError):
            R._job_log("5", "o/r", lambda url: json.dumps({"jobs": []}))
        with self.assertRaises(ValueError):
            R._job_log("5; rm", "o/r", get)  # the run id is a number, never text put into a URL

    def test_the_dry_runs_own_rows_feed_the_marker_the_import_and_the_preflight_line(self):
        """The formats can't drift apart: fallback.live_checks' recheck rows -> host_access -> marker -> import ->
        sourcecheck.backup_line."""
        from studio import approvals, sourcecheck
        rows = [{"url": "https://game8.co/a", "status": "bot-protected", "found": False},
                {"url": "https://www.gtabase.com/b", "status": "readable", "found": True}]
        tl = {"en": [{"kind": "reserve", "slug": "stub-episode", "slot": ["2026-12-24", "8:00 AM"]}],
              "es": []}
        # Dec 23 (round 2 review, tests-depend-on-real-episode): a stub episode in a temp ROOT, never a real one
        with tempfile.TemporaryDirectory() as d:
            (Path(d) / "episodes").mkdir()
            (Path(d) / "episodes" / "stub-episode.json").write_text("{}")
            with mock.patch.object(F, "ROOT", Path(d)), \
                 mock.patch.object(approvals, "checks", return_value=([], [], {})), \
                 mock.patch.object(sourcecheck, "verify_episode", return_value=rows):
                tl = F.live_checks(tl, NOW, recheck=True)
        out = "log line\n" + json.dumps({"langs": {lang: {"rows": r, "covered_slots": 0, "days_of_cover": 0}
                                                   for lang, r in tl.items()}}, indent=1)
        acc = R.host_access(out)
        self.assertEqual({h: (x["readable"], x["urls"]) for h, x in acc.items()},
                         {"game8.co": (0, 1), "www.gtabase.com": (1, 1)})
        with tempfile.TemporaryDirectory() as d:
            dest = Path(d) / "backup-access.json"
            R.import_access("2026-12-27T14:52:10.2Z " + R.access_line(acc, "2026-12-27T14:52+00:00"), "9", dest)
            ep = {"claims": [{"claim": "c", "evidence": [{"url": "https://game8.co/z", "quote": "q" * 20},
                                                         {"url": "https://www.gtabase.com/y", "quote": "r" * 20}]}]}
            line = sourcecheck.backup_line(ep, path=dest)
        self.assertEqual(line, "backup: if the GitHub backup has to re-check this Short's facts on an outage day, it "
                               "HOLDS it: 1 of 2 quotes are on hosts its runner could not read in the rehearsals: "
                               "game8.co x1 (bot-protected, tested 2026-12-27)")

    def test_run_prints_the_marker_outside_the_step_tail_and_the_summary_table(self):
        root = Path(tempfile.mkdtemp())
        ticks = iter(range(0, 10_000, 90))
        with contextlib.redirect_stdout(io.StringIO()):
            res = R.run(FakeRunner(root, dry=self.DRY), NOW, {"en": "a", "es": "b"}, {"en": None, "es": None}, root,
                        wall=lambda: 0.0, clock=lambda: next(ticks))
        self.assertEqual(sorted(res["access"]), ["game8.co", "www.gtabase.com"])
        self.assertIn("  hosts whose every quoted page GitHub's runner read: 0 of 2 (GITHUB_ACCESS line in the job log: "
                      "python -m studio.rehearsal import-access --run <id>)", res["info"])
        with tempfile.TemporaryDirectory() as d:
            summ = Path(d) / "summary.md"
            buf = io.StringIO()
            with mock.patch.object(R, "run", return_value=res), contextlib.redirect_stdout(buf), \
                 mock.patch.dict("os.environ", {"GITHUB_STEP_SUMMARY": str(summ)}, clear=True):
                R.main(["run", "--github-output", str(Path(d) / "out")])
            marks = [ln for ln in buf.getvalue().splitlines() if ln.startswith(R.ACCESS_MARK + " ")]
            self.assertEqual(len(marks), 1)
            self.assertEqual(R.parse_access(marks[0])["hosts"], res["access"])
            self.assertNotIn(R.ACCESS_MARK + " {", (Path(d) / "out").read_text())  # not in the issue's lines
            self.assertIn("| www.gtabase.com | 1/2 | 3/4 | error-28 x1, readable x2 |", summ.read_text())
        # no per-page data (an older dry-run, or a failed one): no marker at all, never an empty import
        res2 = dict(res, access={})
        buf = io.StringIO()
        with mock.patch.object(R, "run", return_value=res2), contextlib.redirect_stdout(buf), \
             mock.patch.dict("os.environ", {}, clear=True):
            R.main(["run"])
        self.assertFalse([ln for ln in buf.getvalue().splitlines() if ln.startswith(R.ACCESS_MARK + " ")])


if __name__ == "__main__":
    unittest.main()
