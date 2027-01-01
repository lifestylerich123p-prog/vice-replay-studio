"""The full test suite in independent parts, side by side (Dec 26).

As one process the suite took over 9 minutes, and every code release waits for it. The same tests now run as several
pytest processes at once, one per processor core. Nothing is left out: every test file is in exactly one part, each
part must pass on its own, and one failing part fails the whole run.

    python -m studio.testrun            # run everything, print one summary line (saves nothing)
    python -m studio.testrun --plan     # which files run together
"""
import argparse
import collections
import os
import re
import subprocess
import sys
import tempfile
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PART = 12  # test files per part (the parts are the same on every machine; only how many run at once differs)
# The slowest files, slowest first: each is a part of its own and starts early. Only the speed depends on this list; a
# file that isn't in it simply runs with its neighbours, and a name that no longer exists is ignored.
SLOW = ("test_next_stage.py", "test_map_v2_browser.py", "test_publish_shorts.py", "test_map_v2_build.py",
        "test_usage.py", "test_vice.py", "test_facts.py", "test_rendercheck.py", "test_everygen_claim.py",
        "test_fun_engine.py", "test_no_secrets.py", "test_handoff.py", "test_stemcheck.py")
_COUNT = re.compile(r"(\d+) (subtests passed|passed|failed|skipped|errors?|xfailed|xpassed|deselected|warnings?)\b")


def test_files(tests):
    """Every file pytest would collect in `tests` (its default names), as sorted paths."""
    return sorted({p for pat in ("test_*.py", "*_test.py") for p in Path(tests).rglob(pat)})


def plan(files, slow=SLOW, size=PART):
    """[[file, ...], ...]: each slow file alone (slowest first), then the rest in order, `size` at a time."""
    order = {name: i for i, name in enumerate(slow)}
    alone = sorted((f for f in files if f.name in order), key=lambda f: order[f.name])
    rest = [f for f in files if f.name not in order]
    return [[f] for f in alone] + [rest[i:i + size] for i in range(0, len(rest), size)]


def counts(tail):
    """{"passed": 12, ...} from pytest's last line."""
    return collections.Counter({k.rstrip("s") if k in ("errors", "warnings") else k: int(n)
                                for n, k in _COUNT.findall(tail or "")})


def _part(files, env, root, base, timeout):
    base.mkdir(parents=True)
    (base / "tmp").mkdir()
    cmd = [sys.executable, "-m", "pytest", "-q", "-x", "-rfEs", "-p", "no:cacheprovider", f"--basetemp={base / 'pytest'}",
           *map(str, files)]
    try:
        r = subprocess.run(cmd, cwd=root, capture_output=True, text=True, env=dict(env, TMPDIR=str(base / "tmp")),
                           timeout=timeout)
    except subprocess.TimeoutExpired:
        return 1, f"stopped after {timeout} s: {files[0].name} and {len(files) - 1} more", "", []
    lines = r.stdout.strip().splitlines() or [(r.stderr.strip().splitlines() or ["no output"])[-1]]
    return (r.returncode, lines[-1], next((ln for ln in lines if ln.startswith(("FAILED", "ERROR", "SUBFAILED"))), ""),
            [ln for ln in lines if ln.startswith("SKIPPED")])


def run(root=ROOT, env=None, workers=None, tests=None, slow=SLOW, timeout=1800):
    """(ok, summary). After a failure no new part starts; the parts already running finish, so no test is cut off in
    the middle of something it still has to put back."""
    files = test_files(tests or Path(root) / "tests")
    parts = plan(files, slow)
    if not files or sorted(f for p in parts for f in p) != files:
        return False, "the parts don't cover every test file exactly once"
    env, t0, bad, skipped = dict(env or os.environ), time.time(), [], []
    with tempfile.TemporaryDirectory(prefix="vrt-", ignore_cleanup_errors=True) as tmp:
        def one(job):
            if bad:
                return None
            code, tail, why, skips = _part(job[1], env, root, Path(tmp) / str(job[0]), timeout)
            skipped.extend(skips)
            if code:
                bad.append(f"{why or job[1][0].name}: {tail}")
            return tail
        with ThreadPoolExecutor(max(1, min(workers or os.cpu_count() or 1, len(parts)))) as pool:
            tails = list(pool.map(one, enumerate(parts)))
    total = sum((counts(t) for t in tails if t), collections.Counter())
    done = sum(t is not None for t in tails)
    said = ", ".join(f"{total[k]} {k}" for k in ("failed", "error", "passed", "skipped", "subtests passed") if total[k])
    text = f"{said or 'no tests'} in {time.time() - t0:.0f}s ({done} of {len(parts)} parts, {len(files)} files)"
    if skipped:  # named, so a check that quietly stops running is seen (Dec 26: one had lost its pair of map pins)
        text += "; skipped: " + "; ".join(sorted(re.sub(r"^SKIPPED \[\d+\] (?:tests/)?", "", s)[:90] for s in skipped))
    ok = not bad and done == len(parts) and total["passed"] > 0
    return ok, text if ok else f"{text} | FAIL: {bad[0] if bad else 'not every part ran'}"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--plan", action="store_true")
    a = ap.parse_args()
    if a.plan:
        for i, p in enumerate(plan(test_files(ROOT / "tests"))):
            print(i, " ".join(f.name for f in p))
        return
    ok, text = run()
    print(("PASS " if ok else "FAIL ") + text)
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
