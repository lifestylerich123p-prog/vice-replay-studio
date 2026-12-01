"""Durable task records (owner Dec 1, Autonomy 2.0 #2: "If a task has already succeeded and its relevant inputs have
not changed, skip it ... Retain necessary independent post-publication verification").

One committed ledger, content/learn/task-ledger.json, written atomically (studio.safety.write_json):

  {"tasks": {"<task id>": {"input": "<sha256 of the inputs>", "status": "done|running|failed",
     "output": "...", "verification": "...", "last_success": "UTC", "next_due": "UTC or null",
     "deps": [...], "attempts": n, "last_error": "...", "started": "UTC", "retry_after": "UTC or null"}}}

Rules (deterministic, no AI needed):
  - done + same input hash + not yet due again  -> SKIP ("already done")
  - running for longer than its timeout         -> interrupted: RUN again from the last checkpoint (resume)
  - failed                                      -> RUN only after retry_after (exponential backoff), max attempts
  - a dependency that isn't done                -> WAIT (the caller picks another task)

    python -m studio.tasks status            # every task, newest first
    python -m studio.tasks pending           # running / failed / due tasks (what a fresh session must continue)
"""
import argparse
import datetime as dt
import hashlib
import json
from pathlib import Path

from .safety import write_json

ROOT = Path(__file__).resolve().parent.parent
LEDGER = ROOT / "content" / "learn" / "task-ledger.json"
MAX_ATTEMPTS = 4
TIMEOUT_MIN = 90


def now_utc():
    return dt.datetime.now(dt.timezone.utc)


def iso(t):
    return t.astimezone(dt.timezone.utc).isoformat()[:19] + "Z" if t else None


def parse(s):
    if not s:
        return None
    return dt.datetime.fromisoformat(s.replace("Z", "+00:00"))


def fingerprint(*parts):
    return hashlib.sha256(json.dumps(parts, sort_keys=True, default=str, ensure_ascii=False).encode()).hexdigest()[:16]


def load(path=None):
    try:
        d = json.loads(Path(path or LEDGER).read_text())
    except (OSError, ValueError):
        d = {}
    d.setdefault("tasks", {})
    return d


def save(d, path=None):
    write_json(Path(path or LEDGER), d)


def should_run(task_id, input_hash, now=None, path=None, timeout_min=TIMEOUT_MIN):
    """(run?, reason)."""
    now = now or now_utc()
    d = load(path)
    t = d["tasks"].get(task_id)
    if not t:
        return True, "new"
    for dep in t.get("deps") or []:
        if d["tasks"].get(dep, {}).get("status") != "done":
            return False, f"waiting for {dep}"
    st = t.get("status")
    if st == "done":
        if t.get("input") != input_hash:
            return True, "inputs changed"
        due = parse(t.get("next_due"))
        if due and now >= due:
            return True, "due again"
        return False, "already done (same inputs)"
    if st == "running":
        started = parse(t.get("started"))
        if started and now - started > dt.timedelta(minutes=timeout_min):
            return True, "interrupted: resume"
        return False, "running elsewhere"
    if st == "failed":
        if t.get("attempts", 0) >= MAX_ATTEMPTS:
            return False, f"gave up after {t['attempts']} attempts: {t.get('last_error', '')[:80]}"
        ra = parse(t.get("retry_after"))
        if ra and now < ra:
            return False, f"retry after {t['retry_after']}"
        return True, "retry"
    return True, st or "unknown"


def start(task_id, input_hash, deps=None, now=None, path=None, checkpoint=None):
    d = load(path)
    t = d["tasks"].setdefault(task_id, {})
    t.update(input=input_hash, status="running", started=iso(now or now_utc()), deps=deps or t.get("deps") or [])
    if checkpoint is not None:
        t["checkpoint"] = checkpoint
    save(d, path)
    return t


def checkpoint(task_id, value, path=None):
    """Record progress inside a running task (resume point after an interruption)."""
    d = load(path)
    d["tasks"].setdefault(task_id, {})["checkpoint"] = value
    save(d, path)


def done(task_id, input_hash, output=None, verification=None, next_due=None, now=None, path=None):
    d = load(path)
    t = d["tasks"].setdefault(task_id, {})
    t.update(input=input_hash, status="done", output=output, verification=verification,
             last_success=iso(now or now_utc()), next_due=iso(next_due), attempts=0, last_error=None,
             retry_after=None)
    t.pop("checkpoint", None)
    save(d, path)
    return t


def fail(task_id, error, now=None, path=None):
    now = now or now_utc()
    d = load(path)
    t = d["tasks"].setdefault(task_id, {})
    n = int(t.get("attempts", 0)) + 1
    t.update(status="failed", attempts=n, last_error=str(error)[:300],
             retry_after=iso(now + dt.timedelta(minutes=5 * 2 ** (n - 1))))  # 5, 10, 20, 40 min
    save(d, path)
    return t


def next_runnable(candidates, now=None, path=None):
    """Owner Dec 1 #3: when one task is blocked (waiting for a slot, a dependency or a backoff), pick the next authorized
    one. `candidates` = [(task_id, input_hash)] in priority order; returns (task_id, reason) or (None, reasons)."""
    why = {}
    for tid, h in candidates:
        go, reason = should_run(tid, h, now=now, path=path)
        if go:
            return tid, reason
        why[tid] = reason
    return None, why


def pending(path=None, now=None):
    now = now or now_utc()
    out = []
    for k, t in load(path)["tasks"].items():
        if t.get("status") in ("running", "failed"):
            out.append((k, t))
        elif t.get("status") == "done" and parse(t.get("next_due")) and now >= parse(t["next_due"]):
            out.append((k, t))
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(prog="python -m studio.tasks")
    ap.add_argument("cmd", choices=["status", "pending"])
    a = ap.parse_args(argv)
    if a.cmd == "pending":
        rows = pending()
        print(f"{len(rows)} task(s) to continue")
        for k, t in rows:
            print(f"  {t.get('status'):8} {k}  {t.get('last_error') or t.get('checkpoint') or ''}")
        return
    ts = sorted(load()["tasks"].items(), key=lambda kv: kv[1].get("last_success") or kv[1].get("started") or "",
                reverse=True)
    for k, t in ts[:40]:
        print(f"{t.get('status', '?'):8} {k:48} {t.get('last_success') or t.get('started') or ''}  {t.get('output') or ''}")


if __name__ == "__main__":
    main()
