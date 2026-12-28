"""Git merge driver for the state files two sessions write at the same time (Dec 28: quota.json stopped rebases again).

    git config merge.vrjson.driver "python3 tools/json_merge.py %O %A %B %P"     (set by studio.release; files in .gitattributes)

Joins the JSON by key instead of by line. A value changed on one side only is taken from that side. Changed on both sides:
  quota.json          numbers: both sessions' use is added
  tests_status.json   the later test run, whole
  task-ledger.json    one task changed twice: the finished one wins
  approvals.json      one record changed twice: only SCHEDULED -> PUBLISHED may win (YouTube confirmed it)
Anything else changed on both sides is a real conflict: exit 1, git stops as before and nobody's change is dropped.
"""
import json
import sys
from pathlib import Path

GONE = object()


class Conflict(Exception):
    pass


def _pick(name, path, ours, theirs):
    if name == "quota.json" and all(isinstance(x, (int, float)) and not isinstance(x, bool) for x in (ours, theirs)):
        return "add"
    if isinstance(ours, dict) and isinstance(theirs, dict):
        if name == "task-ledger.json" and len(path) == 2:
            done = [x for x in (ours, theirs) if x.get("status") == "done"]
            return done[0] if done else ours
        if name == "approvals.json" and len(path) == 1:
            states = {ours.get("state"), theirs.get("state")}
            same = all(ours.get(k) == theirs.get(k) for k in ("video_id", "video_sha256", "publish"))
            if same and states <= {"SCHEDULED", "PUBLISHED"} and "PUBLISHED" in states:
                return ours if ours.get("state") == "PUBLISHED" else theirs
            raise Conflict(path[0])  # a gate record is never mixed from two evaluations
    return None


def merge(name, base, ours, theirs, path=()):
    if ours == theirs or theirs == base:
        return ours
    if ours == base:
        return theirs
    got = _pick(name, path, ours, theirs)
    if got == "add":
        return ours + theirs - (base if isinstance(base, (int, float)) else 0)
    if got is not None:
        return got
    if isinstance(ours, dict) and isinstance(theirs, dict):
        b = base if isinstance(base, dict) else {}
        out = {}
        for k in list(ours) + [k for k in theirs if k not in ours]:
            v = merge(name, b.get(k, GONE), ours.get(k, GONE), theirs.get(k, GONE), path + (k,))
            if v is not GONE:
                out[k] = v
        return out
    raise Conflict("/".join(map(str, path)) or name)


def run(base_f, ours_f, theirs_f, name):
    name = Path(name).name
    try:
        base = json.loads(Path(base_f).read_text() or "{}")
        raw = Path(ours_f).read_text()
        ours, theirs = json.loads(raw), json.loads(Path(theirs_f).read_text())
        if name == "tests_status.json":
            out = max((ours, theirs), key=lambda d: str(d.get("at")))
        else:
            out = merge(name, base, ours, theirs)
    except Conflict as e:
        print(f"json_merge: {name}: both sides changed {e}", file=sys.stderr)
        return 1
    except (OSError, ValueError) as e:
        print(f"json_merge: {name}: {e}", file=sys.stderr)
        return 1
    second = (raw.splitlines() + ["", ""])[1]
    Path(ours_f).write_text(json.dumps(out, indent=len(second) - len(second.lstrip()) or None, ensure_ascii="\\u" in raw)
                            + ("\n" if raw.endswith("\n") else ""))
    return 0


if __name__ == "__main__":
    sys.exit(run(*sys.argv[1:5]))
