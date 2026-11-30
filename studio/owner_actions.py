"""One persistent queue of things only the owner can do in YouTube Studio or an account (owner Nov 30: "Create a
persistent owner-action queue for operations that have no documented public API ... Each task must have a direct
Studio or video link, channel identity, exact instructions, priority and completion status ... Do not repeat
completed requests or pending requests unnecessarily").

    python -m studio.owner_actions                 # pending actions, highest priority first (what the report shows)
    python -m studio.owner_actions done <key> [--note "..."]   # owner said it's done (or a read-back proved it)
    python -m studio.owner_actions add <key> --channel en --title ... --link ... --steps ... [--priority 1-3]

Keys are stable (e.g. pin:<video>, related:<short>, verify:<channel>), so adding the same action twice changes
nothing, and a done action is never asked again. Only things with no documented public API belong here (pinning,
Related video on Shorts, Test & Compare, account verification); everything the API can do is done by the system.
Store: content/learn/owner-actions.json.
"""
import argparse
import datetime as dt
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
STORE = ROOT / "content" / "learn" / "owner-actions.json"
CHANNELS = {"en": "Vice Replay (@ViceReplayTV-q8s)", "es": "Vice Replay en Español"}


def _load(path=None):
    p = Path(path or STORE)
    return json.loads(p.read_text()) if p.exists() else {"_note": "see studio/owner_actions.py", "actions": {}}


def _save(d, path=None):
    Path(path or STORE).write_text(json.dumps(d, indent=1, ensure_ascii=False) + "\n")


def add(key, channel, title, link, steps, priority=2, why="", path=None):
    """Adds once; an existing key (pending or done) is left as it is. Returns True when newly added."""
    d = _load(path)
    if key in d["actions"]:
        return False
    d["actions"][key] = {"channel": channel, "channel_name": CHANNELS.get(channel, channel), "title": title,
                         "link": link, "steps": steps, "priority": int(priority), "why": why, "status": "pending",
                         "added": dt.date.today().isoformat()}
    _save(d, path)
    return True


def done(key, note="", path=None):
    d = _load(path)
    if key not in d["actions"]:
        raise KeyError(key)
    d["actions"][key].update(status="done", done=dt.date.today().isoformat(), **({"note": note} if note else {}))
    _save(d, path)


def pending(path=None):
    acts = _load(path)["actions"]
    return sorted(((k, v) for k, v in acts.items() if v["status"] == "pending"),
                  key=lambda kv: (kv[1]["priority"], kv[1]["channel"], kv[0]))


def report_lines(path=None):
    out = []
    for k, v in pending(path):
        out.append(f"[P{v['priority']}] {v['channel_name']}: {v['title']} -> {v['link']} ({v['steps']}) [{k}]")
    return out


def report_new(path=None, today=None):
    """Owner Nov 30 ("Do not repeatedly report the same pending requests"): the pending actions never put in a report
    yet (each is then stamped "reported"), plus one count line for the older ones that are unchanged."""
    d = _load(path)
    today = today or dt.date.today().isoformat()
    new, old = [], 0
    for k, v in pending(path):
        if v.get("reported"):
            old += 1
            continue
        new.append(f"[P{v['priority']}] {v['channel_name']}: {v['title']} -> {v['link']} ({v['steps']}) [{k}]")
        d["actions"][k]["reported"] = today
    if new:
        _save(d, path)
    if old:
        new.append(f"{old} earlier owner action(s) still pending, unchanged (not repeated; full list: python -m studio.owner_actions)")
    return new


def main(argv=None):
    ap = argparse.ArgumentParser(prog="python -m studio.owner_actions", description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", nargs="?", choices=["list", "done", "add", "report"], default="list")
    ap.add_argument("key", nargs="?")
    ap.add_argument("--note", default="")
    ap.add_argument("--channel", default="en")
    ap.add_argument("--title")
    ap.add_argument("--link")
    ap.add_argument("--steps")
    ap.add_argument("--priority", type=int, default=2)
    a = ap.parse_args(argv)
    if a.cmd == "done":
        done(a.key, a.note)
        print(f"done: {a.key}")
    elif a.cmd == "add":
        print("added" if add(a.key, a.channel, a.title, a.link, a.steps, a.priority) else "already in the queue")
    elif a.cmd == "report":
        rows = report_new()
        print("\n".join(rows) if rows else "no new owner actions")
    else:
        rows = report_lines()
        print("\n".join(rows) if rows else "no pending owner actions")
    return 0


if __name__ == "__main__":
    sys.exit(main())
