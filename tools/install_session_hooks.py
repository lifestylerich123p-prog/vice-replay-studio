"""Context recovery for sessions rooted in the folder that holds the repo checkouts (owner Dec 5: "Automatically
recover project context after every compaction").

The repo's own .claude/settings.json SessionStart hook only runs when a session's project folder IS this repo. The main
control chat and other cloud sessions start in the parent folder (e.g. /home/user), so their compactions and restarts
never printed the brief. This writes <parent>/.claude/settings.json with the same SessionStart hook (no matcher, so it
runs on startup, resume, clear AND compact). Idempotent; keeps any other settings already there. Run by the cloud
environment's setup script at every fresh container, and by tools/install_hooks.sh.

    python3 tools/install_session_hooks.py [parent_dir]
"""
import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
MARK = "studio.brief"


def hook_command(repo=REPO):
    # state brief first: if a long output is ever cut to a preview, the current state is what survives
    return (f'cd "{repo}" && (sh tools/install_hooks.sh >/dev/null 2>&1; python3 -m studio.brief; '
            f'python3 -m studio.decisions --brief)')


def install(parent=None, repo=REPO):
    parent = Path(parent or repo.parent)
    path = parent / ".claude" / "settings.json"
    try:
        cfg = json.loads(path.read_text()) if path.exists() else {}
    except ValueError:
        cfg = {}
    starts = cfg.setdefault("hooks", {}).setdefault("SessionStart", [])
    entry = {"hooks": [{"type": "command", "command": hook_command(repo), "timeout": 40}]}
    kept = [e for e in starts if not any(MARK in h.get("command", "") for h in e.get("hooks", []))]
    cfg["hooks"]["SessionStart"] = kept + [entry]
    path.parent.mkdir(parents=True, exist_ok=True)
    new = json.dumps(cfg, indent=1) + "\n"
    changed = not path.exists() or path.read_text() != new
    path.write_text(new)
    return path, changed


if __name__ == "__main__":
    p, changed = install(sys.argv[1] if len(sys.argv) > 1 else None)
    print(f"session recovery hook: {p} ({'written' if changed else 'already current'})")
