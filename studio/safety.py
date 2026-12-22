"""Operational safety helpers (owner Dec 1, Autopilot #11: "atomic database updates ... emergency stop controls").

1. write_json(path, obj): atomic JSON write (temp file in the same folder, fsync, os.replace), so a crash or a full
   disk mid-write can never leave approvals.json, the upload registries or the Instagram queue half-written.
2. Emergency stop: one committed switch, content/learn/emergency-stop.json, that every posting path checks before it
   posts (YouTube EN/ES uploads through the gate, Instagram, our comments). Per-channel pauses stay in the gate
   (python -m studio.approvals pause/resume --platform ...); this one stops EVERYTHING at once, in every chat after
   its next git pull. No file = off; a file that exists but can't be read or parsed = ON (fails closed, Dec 22).

    python -m studio.safety status
    python -m studio.safety stop "why"      # main chat; commit + push it so scheduled runs see it
    python -m studio.safety resume
"""
import datetime as dt
import json
import os
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
STOP = ROOT / "content" / "learn" / "emergency-stop.json"


def write_json(path, obj, indent=1, trailing_newline=True):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    text = json.dumps(obj, indent=indent, ensure_ascii=False) + ("\n" if trailing_newline else "")
    fd, tmp = tempfile.mkstemp(prefix=f".{path.name}.", suffix=".tmp", dir=str(path.parent))
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as fh:
            fh.write(text)
            fh.flush()
            os.fsync(fh.fileno())
        os.replace(tmp, path)
    except BaseException:
        try:
            os.unlink(tmp)
        except OSError:
            pass
        raise


def stop_state(path=None):
    p = Path(path or STOP)
    try:
        d = json.loads(p.read_text(encoding="utf-8"))
    except FileNotFoundError:
        return {"stopped": False}  # no switch file = never stopped
    except (OSError, ValueError):
        d = None
    if isinstance(d, dict):
        return d
    # Dec 22 (audit OPS-6): a switch file that exists but can't be read or parsed (conflict markers from an autostash
    # pull, a typo) or isn't an object fails CLOSED: stopped until it is fixed or resumed.
    return {"stopped": True, "why": f"{p.name} unreadable or malformed: fix it or run python -m studio.safety resume"}


class Stopped(RuntimeError):
    pass


def check(action="post", path=None):
    """Raise Stopped when the emergency stop is on. Call before any outward posting."""
    s = stop_state(path)
    if s.get("stopped"):
        since = f", since {s.get('at')}" if s.get("at") else ""
        raise Stopped(f"EMERGENCY STOP is on ({s.get('why') or 'no reason given'}{since}): "
                      f"{action} refused. Resume with python -m studio.safety resume")


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    cmd = argv[0] if argv else "status"
    if cmd == "status":
        s = stop_state()
        print("EMERGENCY STOP: ON (" + str(s.get("why")) + ")" if s.get("stopped") else "emergency stop: off")
    elif cmd == "stop":
        why = " ".join(argv[1:]) or "stopped by hand"
        write_json(STOP, {"stopped": True, "why": why, "at": dt.datetime.now(dt.timezone.utc).isoformat()[:19] + "Z"})
        print(f"EMERGENCY STOP ON: {why}. Commit + push content/learn/emergency-stop.json so every run sees it.")
    elif cmd == "resume":
        write_json(STOP, {"stopped": False, "resumed": dt.datetime.now(dt.timezone.utc).isoformat()[:19] + "Z"})
        print("emergency stop off")
    else:
        sys.exit("usage: python -m studio.safety status|stop \"why\"|resume")


if __name__ == "__main__":
    main()
