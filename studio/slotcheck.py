"""One command for the check after each publishing slot (owner Dec 28: run on fewer credits, work better).

    python -m studio.slotcheck                     # pull, check every Short whose slot just passed + the website, log, release
    python -m studio.slotcheck --footage           # the same + the daily footage intake (12:40 PM run)
    python -m studio.slotcheck --plan              # only list what is due (no API call, nothing written)

Before, every Short had its own one-shot wake-up that Claude booked at night, and each took about five calls in a long
session: read the job, run studio.wakeup, write the log line, commit, release. Six fixed runs a day now call this one
command. It finds the due Shorts itself, so nothing has to be booked and a missed run is caught by the next one.

Due = a Short (or an English long video) uploaded through the gate (approvals.json SCHEDULED or PUBLISHED), slot 8 minutes to
30 hours ago, not yet seen public or without our first comment. Held on purpose for exactly that slot
(approved_queue.json *_held) = never due. A run is only calm when every due video ends up public AND commented, and when
nothing it saved is left unpushed.
Every step is studio.wakeup unchanged (task ledger, emergency stop, duplicate guards); it never uploads or re-uploads.
Exit 0 = nothing wrong, 1 = something needs a look (printed), 2 = stopped or refused.
"""
import argparse
import datetime as dt
import json
import subprocess
import sys
from pathlib import Path

from . import release, safety, wakeup

ROOT = Path(__file__).resolve().parent.parent
LEARN = ROOT / "content" / "learn"
ET = wakeup.ET
LANG = {"youtube-en": "en", "youtube-es": "es"}
# the only files a run writes: it commits these and never anything else (other changes are someone's work)
OWN = tuple(f"content/learn/{n}" for n in (
    "approvals.json", "publish-verify.jsonl", "our-comments.json", "task-ledger.json", "history.jsonl", "ops-alerts.jsonl",
    "owner-actions.json", "quota.json", "tests_status.json", "footage-intake.json")) + ("rights/gameplay-clips.json",)
AFTER, BACK = dt.timedelta(minutes=8), dt.timedelta(hours=30)


def _slot(r):
    try:
        return dt.datetime.strptime(" ".join(r["publish"]), "%Y-%m-%d %I:%M %p").replace(tzinfo=ET)
    except (KeyError, TypeError, ValueError):
        return None


def due(records, holds, now, seen):
    from .approvals import held_on_purpose as held  # an old hold never hides a video booked again for another slot
    """[(video, slug, lang, slot)] oldest first. seen(video) = already public AND commented."""
    out = []
    for r in records.values():
        lang, at = LANG.get(r.get("platform")), _slot(r)
        if not lang or not at or not r.get("video_id") or (r.get("item"), lang) == ("main", "es"):
            continue
        if r.get("state") not in ("SCHEDULED", "PUBLISHED") or not AFTER <= now - at <= BACK:
            continue
        if held(r, "unscheduled", holds) or seen(r["video_id"]):
            continue
        out.append((at, r["video_id"], r["slug"], lang))
    return [(v, s, lg, at) for at, v, s, lg in sorted(out)]


def _done(vid):
    return wakeup.verified_public(vid) and wakeup.commented(vid)


def check(items, run=wakeup.run, done=_done):
    """One line per Short; the views snapshot runs once, with the last one."""
    lines, bad = [], False
    for n, (vid, slug, lang, _at) in enumerate(items, 1):
        try:
            line, failed = run(vid, slug, lang, snapshot=n == len(items))
        except safety.Stopped:
            raise
        except Exception as e:  # noqa: BLE001 - one broken Short never hides the others
            line, failed = f"ERROR {type(e).__name__}: {str(e)[:120]}", True
        if not done(vid):  # a step that was skipped ("gave up", "running elsewhere") is not a success
            line, failed = line + " [NOT FINISHED]", True
        lines.append(f"{slug} {lang} ({vid}): {line}")
        bad = bad or failed
    return lines, bad


def _git(*a):
    r = subprocess.run(["git", *a], cwd=ROOT, capture_output=True, text=True)
    return r.returncode, (r.stdout + r.stderr).rstrip()


def tidy_tree(git=None):
    """None when the checkout is ready to pull. The test suite rewrites rights/provenance.json (restored); a run's own
    state files are committed and go out with it; any other uncommitted change is someone's work: refuse, touch nothing."""
    git = git or _git
    git("checkout", "--", "rights/provenance.json")
    left = [ln[3:] for ln in git("status", "--porcelain", "--untracked-files=no")[1].splitlines() if ln.strip()]
    other = [x for x in left if x not in OWN]
    if other:
        return f"REFUSED: uncommitted changes in {', '.join(other[:4])}: commit or restore them first"
    if left:
        code, out = git("commit", "-q", "-m", "ops: state files", "--", *left)
        if code:
            return "REFUSED: state files could not be committed: " + out[-160:]
    return None


def _module(*a, timeout=1500):
    try:
        r = subprocess.run([sys.executable, "-m", *a], cwd=ROOT, capture_output=True, text=True, timeout=timeout)
    except subprocess.TimeoutExpired:
        return 124, [f"no answer after {timeout} s"]
    return r.returncode, [x for x in (r.stdout + r.stderr).splitlines() if x.strip()]


def footage():
    """(line, new): the daily intake; new recordings still need a person's review (docs/OPS-JOBS.md footage-mail)."""
    code, out = _module("studio.gameplay")
    code2, out2 = _module("studio.footage_intake")
    if code or code2:
        return "footage: FAILED: " + ((out if code else out2) or ["no output"])[-1][:140], None
    fresh = [x for x in out2 if "already taken in" not in x and "no recordings" not in x.lower()]
    return ("footage: NEW, review it: " + "; ".join(fresh[:3])[:200], True) if fresh else ("footage: nothing new", False)


def website(run=None):
    """(line, down): are the key pages up? Dec 29: GitHub starts its 15-minute check only 3-4 times a day, so an outage
    could last most of a day unseen; these fixed runs look too. Only a page counted as critical is "down"."""
    try:
        if run is None:
            from .monitor import run
        res = run("quick")
    except Exception as e:  # noqa: BLE001 - a check that can't run never hides the Shorts
        return f"site: check failed ({type(e).__name__}: {str(e)[:80]})", True
    bad = [p["what"] for p in res["problems"] if p["level"] == "critical"]
    if bad:
        return "SITE DOWN: " + "; ".join(bad[:3]) + (f" and {len(bad) - 3} more" if len(bad) > 3 else ""), True
    return f"site: {len(res['pages'])} pages up", False


def log(what, by, needs_look, learn=LEARN):
    row = {"at": dt.datetime.now(ET).isoformat(timespec="seconds"), "job": "slot-check",
           "by": by, "what": what, "needs_owner": False}
    if needs_look:
        row["needs_look"] = True
    with open(learn / "ops-alerts.jsonl", "a") as fh:
        fh.write(json.dumps(row, ensure_ascii=False) + "\n")


def unpushed(git=None):
    code, out = (git or _git)("rev-list", "--count", "origin/main..HEAD")
    return code != 0 or out.strip() != "0"


def save(trailers=(), git=None, module=None):
    """Commit a run's own files and push through the gated release; one more try when another chat pushed meanwhile.
    Also pushes what an earlier run committed and could not push. Never leaves the checkout in the middle of a rebase."""
    git, module = git or _git, module or _module
    git("add", "--", *[f for f in OWN if (ROOT / f).exists()])
    if git("diff", "--cached", "--quiet")[0]:
        code, out = git("commit", "-q", "-m", "ops: slot check", *(["-m", "\n".join(trailers)] if trailers else []))
        if code:
            return False, "commit refused: " + out[-200:]
    if not unpushed(git):
        return True, "nothing to save"
    out = []
    for _ in range(2):
        code, out = module("studio.release", "studio", timeout=1700)
        if code == 0:
            return True, "saved and pushed"
        git("rebase", "--abort")
    return False, "release stopped: " + " | ".join(out[-2:])[-260:]


def main(argv=None):
    ap = argparse.ArgumentParser(prog="python -m studio.slotcheck")
    ap.add_argument("--plan", action="store_true")
    ap.add_argument("--footage", action="store_true")
    ap.add_argument("--by", default="worker", choices=["worker", "main"])
    ap.add_argument("--trailer", action="append", default=[], help="commit trailer line (repeat for more)")
    a = ap.parse_args(argv)
    from . import approvals
    if not a.plan:
        try:
            safety.check("slot check")
        except safety.Stopped as e:
            print(e)
            return 2
        why = tidy_tree()
        if why:
            print(why)
            return 2
        release.json_driver(ROOT)
        code, out = _git("pull", "-q", "--rebase", "origin", "main")
        if code:
            _git("rebase", "--abort")
            print("REFUSED: pull failed (nothing checked): " + out[-200:])
            return 2
    items = due(approvals._load_store(), approvals.queue_holds(), dt.datetime.now(ET),
                _done)
    if a.plan:
        print("\n".join(f"{at:%b %d %H:%M} {lg} {s} {v}" for v, s, lg, at in items) or "nothing due")
        return 0
    try:
        lines, bad = check(items)
    except safety.Stopped as e:
        print(e)
        return 2
    if a.footage:
        line, new = footage()
        lines += [line] if new is not False else []
        bad = bad or new is None
    site, down = website()
    bad = bad or down
    if not lines and not down:
        ok, msg = save(a.trailer)  # an earlier run's commit may still wait for its push
        print(f"nothing due; {site}" + ("" if msg == "nothing to save" else "; " + msg))
        return 0 if ok else 1
    lines.append(site)
    log("; ".join(lines), a.by, bad)
    ok, msg = save(a.trailer)
    print("\n".join(lines + [msg]))
    return 0 if ok and not bad else 1


if __name__ == "__main__":
    raise SystemExit(main())
