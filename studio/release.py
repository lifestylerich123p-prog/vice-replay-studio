"""Gated push (owner Nov 29, after a failed test was followed by a push): the ONLY way the main chat pushes.

    python -m studio.release studio      # vice-replay-studio -> origin main
    python -m studio.release site        # vicereplay-site    -> origin main (the live website)

Order, and any failure stops everything after it (exit code 1, nothing pushed):
  0. committed  no uncommitted code in vice-replay-studio (the tests must check what is pushed; Nov 29 lesson);
               site: every built file in the site checkout is committed (Nov 30 lesson)
  1. sync      git pull --rebase (so the checks run on exactly what will be pushed)
  2. tests     the full test suite passes on the current code (studio.approvals; the site reuses a passing run
               on the same code from the last 36 h)
  3. security  studio.guard on every tracked file AND every unpushed commit (credentials, personal emails, account
               IDs, private files, the private denylist)
  4. verify    artifacts: studio = every tracked JSON parses + Python compiles; site = studio.sitecheck 0 problems
  5. push      git push origin HEAD:main, then confirm the remote points at the pushed commit
One release at a time on this machine (Dec 7): a second one, studio or site, from any checkout, stops at once
(the lock is the kernel's, so a crashed release never leaves it stuck). Another machine's release cannot overwrite
ours either: pushes are never forced, so the later one is refused and stops.
"""
import contextlib
import datetime as dt
import fcntl
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE = ROOT.parent / "vicereplay-site"


def _run(cmd, cwd):
    r = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, errors="replace")
    return r.returncode, (r.stdout + r.stderr).strip()


def gate(steps, push):
    """Run (name, fn) steps in order; fn() -> (ok, message). Stops at the first failure; push only if all passed."""
    for name, fn in steps:
        try:
            ok, msg = fn()
        except Exception as e:  # a crashing check is a failed check
            ok, msg = False, f"{type(e).__name__}: {e}"
        print(f"[{'PASS' if ok else 'FAIL'}] {name}: {msg}".rstrip())
        if not ok:
            print(f"STOPPED at '{name}': nothing was pushed.")
            return False
    ok, msg = push()
    print(f"[{'PASS' if ok else 'FAIL'}] push: {msg}")
    return ok


def json_driver(repo):
    """Dec 28: two sessions counting YouTube units in quota.json stopped the rebase each time; tools/json_merge.py joins
    the shared state files by key. Harmless where the script or .gitattributes line is missing (the website repo)."""
    if (Path(repo) / "tools" / "json_merge.py").exists():
        _run(["git", "config", "merge.vrjson.driver", "python3 tools/json_merge.py %O %A %B %P"], repo)


def sync(repo):
    json_driver(repo)
    code, out = _run(["git", "fetch", "-q", "origin", "main"], repo)
    if code:
        return False, "fetch failed: " + out[-200:]
    if _run(["git", "merge-base", "--is-ancestor", "origin/main", "HEAD"], repo)[0] == 0:
        return True, "remote has nothing new (no rebase needed)"
    code, out = _run(["git", "pull", "--rebase", "--autostash", "origin", "main"], repo)
    if code:  # never leave the checkout in the middle of a rebase: the next command would commit or test half a merge
        clash = _run(["git", "diff", "--name-only", "--diff-filter=U"], repo)[1].split()
        _run(["git", "rebase", "--abort"], repo)
        return False, "rebase stopped" + (f" (changed on both sides: {', '.join(clash[:4])})" if clash else ": " + out[-160:]) + "; undone"
    return True, out.splitlines()[-1] if out else "rebased"


def site_current(repo=None):
    """Dec 7 (lesson L-stale-site-checkout): some studio tests read the BUILT website in the sibling site checkout. The
    ops worker never pushes the site, so its checkout stayed at an old build and `release studio` stopped at a test the
    live site passes. Before the tests, a clean site checkout is fast-forwarded to origin/main. Never fails the release:
    a missing checkout means those tests skip; a dirty or diverged one is left untouched and reported (the tests decide)."""
    repo = Path(repo or SITE)
    if not (repo / ".git").exists():
        return True, "no site checkout (built-site tests skip)"
    code, out = _run(["git", "fetch", "-q", "origin", "main"], repo)
    if code:
        return True, "site fetch failed, checkout left as is: " + out[-120:]
    # FETCH_HEAD, not origin/main: a checkout cloned without a fetch refspec never gets an origin/main ref
    if _run(["git", "merge-base", "--is-ancestor", "FETCH_HEAD", "HEAD"], repo)[0] == 0:
        return True, "site checkout current"
    if _run(["git", "status", "--porcelain"], repo)[1].strip():
        return True, "site checkout is behind origin/main but has local changes: left untouched"
    code, out = _run(["git", "merge", "--ff-only", "-q", "FETCH_HEAD"], repo)
    if code:
        return True, "site checkout diverged from origin/main: left untouched"
    return True, "site checkout fast-forwarded to origin/main"


CODE_DIRS = ("studio/", "tools/", "tests/", "site/assets/", ".githooks/", "config/")


def committed(repo=ROOT):
    """Nov 29 lesson (content/learn/lessons.json L-release-untested-commit): a test was pushed while the fix it tests
    sat uncommitted in the working tree, so the suite passed on files that were never pushed. Code changes must be
    committed before the tests run."""
    code, out = _run(["git", "status", "--porcelain"], repo)
    if code:
        return False, "git status failed"
    dirty = [ln[3:] for ln in out.splitlines() if ln[3:].startswith(CODE_DIRS) or ln[3:].endswith((".py", ".js"))]
    if dirty:
        return False, f"uncommitted code changes ({', '.join(dirty[:4])}{'...' if len(dirty) > 4 else ''}): commit them first, so the tests check what is pushed"
    return True, "no uncommitted code changes"


def site_built_committed(repo=None):
    """Nov 30 lesson (L-site-release-uncommitted): `release site` reported PASS + "push" while the freshly built pages
    sat uncommitted in the site checkout, so nothing new went live. Every built file must be committed first."""
    code, out = _run(["git", "status", "--porcelain"], repo or SITE)
    if code:
        return False, "git status failed in the site checkout"
    dirty = [ln[3:] for ln in out.splitlines() if ln.strip()]
    if dirty:
        return False, (f"{len(dirty)} built file(s) not committed in the site checkout ({', '.join(dirty[:3])}"
                       f"{'...' if len(dirty) > 3 else ''}): commit them ('Website: ...') first, or nothing new goes live")
    return True, "every built file is committed"


def tests(reuse=False):
    from studio import approvals
    if reuse:
        ok, why = approvals.tests_ok()
        if ok:
            return True, "passing run on this exact code (last 36 h)"
    ok, tail = approvals.run_tests()
    return ok, tail


CODE_PATHS = ("studio/", "tools/", "tests/", ".githooks/", "config/", ".claude/")


def tests_for_push(repo=ROOT):
    """Full suite whenever the commits being pushed touch code, tests, hooks or config. A push of data/docs/state only
    may reuse a passing run on byte-identical code from the last 36 h (otherwise every release would re-dirty the
    state files the suite writes)."""
    code, out = _run(["git", "diff", "--name-only", "origin/main..HEAD"], repo)
    files = out.split() if code == 0 else ["?"]
    touches_code = any(f.startswith(CODE_PATHS) or f.endswith(".py") or f == "?" for f in files)
    return tests(reuse=not touches_code)


def security(repo):
    from studio import guard
    found = guard.tree(repo)
    code, upstream = _run(["git", "rev-parse", "--verify", "origin/main"], repo)
    if code == 0:
        found += guard.commit_range("origin/main..HEAD", repo)
    if found:
        return False, f"{len(found)} finding(s): " + "; ".join(found[:5])
    if not guard._denylist():  # Dec 22 (audit OPS-4): passes (doesn't block), but is never reported as clean
        return True, "no pattern findings; " + guard.denylist_status()
    return True, "clean (" + guard.denylist_status() + ")"


def verify_studio(repo=ROOT):
    bad = []
    code, files = _run(["git", "ls-files", "*.json"], repo)
    for f in files.splitlines():
        try:
            json.loads((repo / f).read_text())
        except (ValueError, OSError) as e:
            bad.append(f"{f}: {e}")
    code, out = _run([sys.executable, "-m", "compileall", "-q", "studio", "tools"], repo)
    if code:
        bad.append("python compile: " + out[-300:])
    return (not bad), ("all tracked JSON parses, Python compiles" if not bad else "; ".join(bad[:5]))


def verify_site():
    code, out = _run([sys.executable, "-m", "studio.sitecheck"], ROOT)
    last = out.splitlines()[-1] if out else ""
    return (code == 0 and last.startswith("0 problem")), last


def push(repo):
    def _p():
        code, out = _run(["git", "push", "origin", "HEAD:main"], repo)
        if code:
            return False, out[-400:]
        _, local = _run(["git", "rev-parse", "HEAD"], repo)
        _, remote = _run(["git", "ls-remote", "origin", "refs/heads/main"], repo)
        same = remote.split()[0] == local.strip() if remote else False
        return same, f"origin/main = {local.strip()[:8]}" + ("" if same else " (remote differs!)")
    return _p


def decisions_ok():
    """Owner Nov 30: decisions are versioned and loaded by every job; a push never carries an unversioned change."""
    from . import decisions
    probs = decisions.problems()
    if not decisions.in_sync():
        probs.append("docs/CONTINUITY.md section 1 is out of step (python -m studio.decisions render)")
    d = decisions.load()
    return (not probs, f"v{d.get('version')} sha {d.get('sha')}" if not probs else "; ".join(probs)[:300])


class Busy(RuntimeError):
    pass


@contextlib.contextmanager
def one_at_a_time(path=None):
    """Machine-wide release lock (all checkouts here share one site checkout and one tests_status.json)."""
    path = Path(path or os.environ.get("VR_RELEASE_LOCK") or Path(tempfile.gettempdir()) / "vice-replay-release.lock")
    f = open(path, "a+")
    try:
        fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except BlockingIOError:
        f.seek(0)
        who = f.read().strip() or "another process"
        f.close()
        raise Busy(f"another release is running ({who}): wait for it to finish, then run this one again")
    f.seek(0)
    f.truncate()
    f.write(f"pid {os.getpid()}, started {dt.datetime.now().astimezone().isoformat(timespec='seconds')}, {' '.join(sys.argv[1:])}")
    f.flush()
    try:
        yield
    finally:
        fcntl.flock(f, fcntl.LOCK_UN)
        f.close()


def main(argv=None):
    a = sys.argv[1:] if argv is None else argv
    try:
        with one_at_a_time():
            return _main(a)
    except Busy as e:
        print(f"[FAIL] lock: {e}\nSTOPPED: nothing was pushed.")
        return 1


def _main(a):
    target = a[0] if a else "studio"
    if target == "studio":
        steps = [("decisions", decisions_ok), ("committed", lambda: committed(ROOT)), ("sync", lambda: sync(ROOT)),
                 ("site-current", site_current), ("tests", lambda: tests_for_push(ROOT)),
                 ("security", lambda: security(ROOT)), ("verify", lambda: verify_studio(ROOT))]
        ok = gate(steps, push(ROOT))
    elif target == "site":
        steps = [("decisions", decisions_ok), ("committed", lambda: committed(ROOT)), ("site-committed", site_built_committed),
                 ("sync", lambda: sync(SITE)), ("tests", lambda: tests(True)),
                 ("security", lambda: security(SITE)), ("verify", verify_site)]
        ok = gate(steps, push(SITE))
    else:
        print(__doc__)
        return 2
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
