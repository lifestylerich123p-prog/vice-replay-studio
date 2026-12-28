"""The post-publication wake-up, done once (owner Dec 1, Autonomy 2.0 #2: the 8:10 AM check repeated work finished at
8:02-8:05; "Do not repeatedly post comments, attempt uploads, regenerate reports or commit unchanged state. Retain
necessary independent post-publication verification").

    python -m studio.wakeup <video_id> --slug <slug> [--lang en|es] [--ig]

Each step is a durable task (studio.tasks) and is skipped, with no API call, when it already succeeded:
  1. verify:<video>   YouTube says public (studio.approvals verify --fix), unless publish-verify.jsonl already has it
                      PUBLISHED. This is the one independent verification after publication; it isn't repeated.
  2. comment:<video>  our one-tap comment (studio.comments post), unless the comment ledger already has it.
  3. ig:<slug>        only when an Instagram queue item is due now and not posted (checked locally first).
  4. snapshot         views of every public EN + ES upload into history.jsonl (studio.growth.snapshot; Dec 7, lesson
                      L-snapshot-gap: matched-age readouts need snapshots < 36 h apart). Read-only, never fails the run.
Prints one line. Exit 0 = nothing failed. The emergency stop (studio.safety) stops it before anything posts.
"""
import argparse
import datetime as dt
import json
import subprocess
import sys
from pathlib import Path
from zoneinfo import ZoneInfo

from . import safety, tasks

ROOT = Path(__file__).resolve().parent.parent
LEARN = ROOT / "content" / "learn"
ET = ZoneInfo("America/New_York")  # Dec 22 (audit OPS-8): was a fixed UTC-5, an hour wrong from Mar 8, 2027 (EDT)


def _jsonl(p):
    try:
        return [json.loads(x) for x in Path(p).read_text().splitlines() if x.strip()]
    except (OSError, ValueError):
        return []


def verified_public(vid, learn=LEARN):
    return any(r.get("video") == vid and str(r.get("result", "")).upper() in ("PUBLIC", "PUBLISHED", "PUBLIC AFTER FIX")
               for r in _jsonl(learn / "publish-verify.jsonl"))


def commented(vid, learn=LEARN):
    try:
        led = json.loads((learn / "our-comments.json").read_text())
    except (OSError, ValueError):
        return False
    posted = led.get("posted") or {}
    if isinstance(posted, dict) and vid in posted:  # the ledger keys posted comments by video id
        return True
    rows = (list(posted) if isinstance(posted, list) else []) + list(led.get("corrections") or [])
    return any(isinstance(r, dict) and r.get("video") == vid for r in rows)


def ig_due(now=None, learn=LEARN):
    """Queue items whose time has come and that aren't posted/skipped (no API call)."""
    now = now or dt.datetime.now(ET)
    try:
        q = json.loads((learn / "reels_queue.json").read_text())
    except (OSError, ValueError):
        return []
    items = q.get("items", q) if isinstance(q, dict) else q
    out = []
    for it in items:
        if not isinstance(it, dict) or it.get("posted"):
            continue
        try:
            at = dt.datetime.strptime(it["at"], "%Y-%m-%d %H:%M").replace(tzinfo=ET)
        except (KeyError, ValueError):
            continue
        if at <= now:
            out.append(it)
    return out


def run(vid, slug, lang="en", ig=False, now=None, do_verify=None, do_comment=None, do_ig=None, path=None,
        learn=LEARN, snapshot=False, do_snapshot=None):
    """Returns (summary, failed). The do_* callables are injected in tests."""
    safety.check("wake-up")
    done, failed = [], False
    key = tasks.fingerprint(vid, slug, lang)
    # 1 verify
    tid = f"verify:{vid}"
    if verified_public(vid, learn):
        tasks.done(tid, key, output="public (publish-verify.jsonl)", path=path)
        done.append("verified earlier")
    else:
        go, why = tasks.should_run(tid, key, path=path)
        if go:
            tasks.start(tid, key, path=path)
            ok = (do_verify or _verify)(vid)
            if ok:
                tasks.done(tid, key, output="public", verification="YouTube privacyStatus=public", path=path)
                done.append("verified public")
            else:
                tasks.fail(tid, "not public yet", path=path)
                done.append("NOT PUBLIC (see studio.approvals verify)")
                failed = True
        else:
            done.append(f"verify: {why}")
    # 2 comment (only once the video is public)
    tid = f"comment:{vid}"
    if failed:
        done.append("comment: waits for publication")
    elif commented(vid, learn):
        tasks.done(tid, key, output="already posted (our-comments.json)", path=path)
        done.append("comment already posted")
    else:
        go, why = tasks.should_run(tid, key, path=path)
        if go:
            tasks.start(tid, key, path=path)
            ok, msg = (do_comment or _comment)(vid, slug, lang)
            (tasks.done(tid, key, output=msg, path=path) if ok else tasks.fail(tid, msg, path=path))
            done.append("comment posted" if ok else f"comment FAILED: {msg[:80]}")
            failed = failed or not ok
        else:
            done.append(f"comment: {why}")
    # 3 instagram
    if ig:
        due = ig_due(now, learn)
        if not due:
            done.append("IG: nothing due")
        else:
            ok, msg = (do_ig or _ig)()
            done.append(("IG: " + msg) if ok else f"IG FAILED: {msg[:80]}")
            failed = failed or not ok
    # 4 view snapshot for matched-age readouts (both channels); a failure here never fails the wake-up
    if snapshot:
        try:
            done.append(f"snapshot {(do_snapshot or _snapshot)()} videos")
        except Exception as e:  # noqa: BLE001
            done.append(f"snapshot skipped: {str(e)[:60]}")
    return "; ".join(done), failed


def _snapshot():
    from . import growth
    return growth.snapshot()


def _verify(vid):
    from . import approvals
    try:
        approvals.verify(fix=True)
    except approvals.Blocked as e:  # Dec 27 (F4): approvals.json is damaged: say so; the step fails and can run again
        print(f"BLOCKED: {e}")
        return False
    return verified_public(vid)


def _comment(vid, slug, lang):
    r = subprocess.run([sys.executable, "-m", "studio.comments", "post", "--slug", slug, "--lang", lang, "--", vid],
                       cwd=ROOT, capture_output=True, text=True)
    out = (r.stdout + r.stderr).strip().splitlines()
    return r.returncode == 0 and any("COMMENT POSTED" in x for x in out), (out[-1] if out else "")


def _ig():
    import os
    env = dict(os.environ)
    r = subprocess.run([sys.executable, "-m", "studio.instagram_upload", "--queue"], cwd=ROOT, capture_output=True,
                       text=True, env=env)
    out = [x for x in (r.stdout + r.stderr).splitlines() if x.strip() and not x.startswith("GUARD")]
    return r.returncode == 0, (out[-2] if len(out) > 1 else (out[-1] if out else ""))


def main(argv=None):
    ap = argparse.ArgumentParser(prog="python -m studio.wakeup")
    ap.add_argument("video")
    ap.add_argument("--slug", required=True)
    ap.add_argument("--lang", choices=["en", "es"], default="en")
    ap.add_argument("--ig", action="store_true")
    from . import ytid
    a = ap.parse_args(ytid.argv(argv))
    try:
        line, failed = run(a.video, a.slug, a.lang, a.ig, snapshot=True)
    except safety.Stopped as e:
        print(str(e))
        return 2
    print(f"{a.video} ({a.lang}): {line}")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
