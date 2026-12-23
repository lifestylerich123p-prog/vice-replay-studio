"""Dec 23 (upgrade scan round 2 TB-3): the clock shifter (tools/clockshift/sitecustomize.py) used by the pytest-clockshift
CI job. Proves the shift is active only when FAKE_NOW is set, that it chains to the next sitecustomize, and (inside the
shifted CI run itself) that this very process runs at FAKE_NOW. Hermetic: child Pythons with a built environment."""
import datetime as dt
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SHIM = Path(__file__).resolve().parent.parent / "tools" / "clockshift"
PROBE = ("import datetime, json, sys, time, sitecustomize, builtins; print(json.dumps({"
         "'shim': sitecustomize.__file__, 'delta': sitecustomize.CLOCKSHIFT_DELTA, "
         "'now': datetime.datetime.now(datetime.timezone.utc).isoformat(), 'today': datetime.date.today().isoformat(), "
         "'year': time.strftime('%Y'), 'time': time.time(), 'real_cls': type(datetime.datetime).__name__, "
         "'time_fn': type(time.time).__name__, 'isinstance': isinstance(datetime.datetime(2020, 1, 1), datetime.date), "
         "'chained': getattr(builtins, '_clockshift_test_marker', None)}))")


def run_probe(fake_now=None, extra_path=()):
    env = {k: v for k, v in os.environ.items() if k not in ("FAKE_NOW", "PYTHONPATH")}
    env["PYTHONPATH"] = os.pathsep.join([str(SHIM), *map(str, extra_path)])
    if fake_now:
        env["FAKE_NOW"] = fake_now
    r = subprocess.run([sys.executable, "-c", PROBE], env=env, capture_output=True, text=True, timeout=60,
                       cwd=tempfile.gettempdir())
    assert r.returncode == 0, r.stderr
    return json.loads(r.stdout)


class ShimOnlyWhenAsked(unittest.TestCase):
    def test_without_fake_now_nothing_is_replaced(self):
        out = run_probe()
        self.assertEqual(Path(out["shim"]).resolve(), (SHIM / "sitecustomize.py").resolve())   # the shim did load
        self.assertIsNone(out["delta"])
        self.assertEqual((out["real_cls"], out["time_fn"]), ("type", "builtin_function_or_method"))
        self.assertNotEqual(out["year"], "2031")

    def test_with_fake_now_every_clock_reads_it(self):
        fake = "2031-05-05T09:00:00-04:00"
        out = run_probe(fake)
        start = dt.datetime.fromisoformat(fake)
        now = dt.datetime.fromisoformat(out["now"])
        self.assertTrue(start <= now < start + dt.timedelta(minutes=5), now)
        self.assertEqual((out["today"], out["year"]), ("2031-05-05", "2031"))
        self.assertAlmostEqual(out["time"], now.timestamp(), delta=60)
        self.assertTrue(out["isinstance"])          # code checking isinstance(x, date) keeps working
        self.assertIsNotNone(out["delta"])

    def test_chains_to_the_next_sitecustomize(self):
        with tempfile.TemporaryDirectory() as d:
            (Path(d) / "sitecustomize.py").write_text("import builtins\nbuiltins._clockshift_test_marker = 'ran'\n")
            self.assertEqual(run_probe(extra_path=[d])["chained"], "ran")
            out = run_probe("2031-05-05T09:00:00-04:00", extra_path=[d])
            self.assertEqual((out["chained"], out["today"]), ("ran", "2031-05-05"))


class CiJobShape(unittest.TestCase):
    """Dec 23 (round 2 review, TB-3a): the CI job runs at two offsets, +10 days (a bomb inside the next few weeks that
    is gone again by +40) and +40 days, each leg on its own (fail-fast off), with FAKE_NOW built from the leg's offset."""

    def test_matrix_of_ten_and_forty_days(self):
        try:
            import yaml
        except ImportError:
            self.skipTest("PyYAML not installed")
        wf = yaml.safe_load((SHIM.parent.parent / ".github" / "workflows" / "tests.yml").read_text())
        job = wf["jobs"]["pytest-clockshift"]
        self.assertEqual(job["strategy"]["matrix"]["offset"], ["+10 days", "+40 days"])
        self.assertIs(job["strategy"]["fail-fast"], False)
        shift = next(st for st in job["steps"] if "FAKE_NOW=" in st.get("run", ""))
        self.assertEqual(shift["env"]["OFFSET"], "${{ matrix.offset }}")
        self.assertIn('date -d "$OFFSET"', shift["run"])
        self.assertIn("$GITHUB_WORKSPACE/tools/clockshift", shift["run"])        # absolute: subprocesses keep the shim
        for offset in job["strategy"]["matrix"]["offset"]:                       # GNU date reads both offsets
            r = subprocess.run(["date", "-d", offset, "--iso-8601=seconds"], capture_output=True, text=True, timeout=10,
                               env={"TZ": "America/New_York", "PATH": os.environ.get("PATH", "")})
            if r.returncode == 0:
                dt.datetime.fromisoformat(r.stdout.strip())


@unittest.skipUnless(os.environ.get("FAKE_NOW"), "FAKE_NOW not set: only the pytest-clockshift CI job runs this probe")
class ThisRunIsShifted(unittest.TestCase):
    """Runs inside the shifted CI job: this process really runs at FAKE_NOW (the job fails if this is skipped)."""

    def test_this_process_runs_at_fake_now(self):
        import sitecustomize
        self.assertIsNotNone(getattr(sitecustomize, "CLOCKSHIFT_DELTA", None), "the shim is not loaded in this run")
        start = dt.datetime.fromisoformat(os.environ["FAKE_NOW"])
        now = dt.datetime.now(dt.timezone.utc)
        # the clock ticks on from the process start, so compare with the job's 30-minute timeout, not "within a minute"
        self.assertTrue(start <= now < start + dt.timedelta(minutes=45), (start, now))
        self.assertGreaterEqual(dt.date.today(), (start - dt.timedelta(days=1)).date())


if __name__ == "__main__":
    unittest.main()
