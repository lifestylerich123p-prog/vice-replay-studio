"""Context recovery for sessions rooted in the folder that holds the repo checkouts (owner Dec 5: "Automatically
recover project context after every compaction").

The repo's own .claude/settings.json SessionStart hook only runs when a session's project folder IS this repo. The main
control chat and other cloud sessions start in the parent folder (e.g. /home/user), so their compactions and restarts
never printed the brief. This writes <parent>/.claude/settings.json with the same SessionStart hook (no matcher, so it
runs on startup, resume, clear AND compact). Idempotent; keeps any other settings already there. Run by the cloud
environment's setup script at every fresh container, and by tools/install_hooks.sh.

Dec 22 (audit OPS-1): the Everygen claim check (PreToolUse, studio/everygen_claim.py) had the same gap: the session
that holds the Everygen tools is rooted in the parent folder, so no paid call was ever blocked there. The same file now
also gets that hook, with the module's own matcher and an absolute path to this checkout ($CLAUDE_PROJECT_DIR is the
parent folder there). Other hooks and settings are kept; only this installer's own earlier entries are replaced.

Dec 28 (fewer-credits-dec28): two settings that keep every call smaller. A session rooted in the parent folder reads
them only from this file, not from the repo's own settings. A value someone already chose is never changed.

    python3 tools/install_session_hooks.py [parent_dir]
"""
import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
MARK = "studio.brief"
CLAIM_MARK = "everygen_claim"
LEAN = {"skillListingBudgetFraction": 0.003,  # every skill keeps its name; the least-used lose their description
        "workflowSizeGuideline": "small"}     # advice for workflows written on the fly: fewer than 5 agents


def hook_command(repo=REPO):
    # state brief first: if a long output is ever cut to a preview, the current state is what survives
    return (f'cd "{repo}" && (sh tools/install_hooks.sh >/dev/null 2>&1; python3 -m studio.brief; '
            f'python3 -m studio.decisions --brief)')


CLAIM_MATCHER = "^mcp__.*[Ee]verygen__"  # fallback only; a test keeps it equal to studio.everygen_claim.HOOK_MATCHER


def claim_matcher(repo=REPO):
    """The matcher studio/everygen_claim.py declares (one source; tests keep the repo's settings equal to it). If the
    module can't be imported the hook is still installed with the same broad matcher: it then blocks (fails closed)."""
    sys.path.insert(0, str(repo))
    try:
        from studio.everygen_claim import HOOK_MATCHER
        return HOOK_MATCHER
    except Exception:  # noqa: BLE001 - never skip the hook because of an import problem
        return CLAIM_MATCHER
    finally:
        sys.path.remove(str(repo))


def claim_entry(repo=REPO):
    return {"matcher": claim_matcher(repo),
            "hooks": [{"type": "command", "command": f'python3 "{repo}/studio/everygen_claim.py" hook', "timeout": 20,
                       "onFailure": "block", "statusMessage": "Checking this chat's Everygen claim"}]}


def _without(entries, mark):
    """Entries with this installer's own hooks (command contains mark) taken out; anything else stays as it was."""
    kept = []
    for e in entries if isinstance(entries, list) else []:
        hooks = e.get("hooks", []) if isinstance(e, dict) else []
        mine = [h for h in hooks if isinstance(h, dict) and mark in str(h.get("command", ""))]
        if not mine:
            kept.append(e)
        elif len(mine) < len(hooks):  # a shared entry: keep the other hooks in it
            kept.append(dict(e, hooks=[h for h in hooks if h not in mine]))
    return kept


def install(parent=None, repo=REPO):
    parent = Path(parent or repo.parent)
    path = parent / ".claude" / "settings.json"
    try:
        cfg = json.loads(path.read_text()) if path.exists() else {}
    except ValueError:
        cfg = {}
    for key, value in LEAN.items():
        cfg.setdefault(key, value)
    hooks = cfg.setdefault("hooks", {})
    entry = {"hooks": [{"type": "command", "command": hook_command(repo), "timeout": 40}]}
    hooks["SessionStart"] = _without(hooks.get("SessionStart", []), MARK) + [entry]
    hooks["PreToolUse"] = _without(hooks.get("PreToolUse", []), CLAIM_MARK) + [claim_entry(repo)]
    path.parent.mkdir(parents=True, exist_ok=True)
    new = json.dumps(cfg, indent=1) + "\n"
    changed = not path.exists() or path.read_text() != new
    path.write_text(new)
    return path, changed


def installed(parent=None, repo=REPO):
    """Problems with the parent folder's hooks ([] = both present and current), for studio.brief."""
    path = Path(parent or repo.parent) / ".claude" / "settings.json"
    try:
        hooks = json.loads(path.read_text()).get("hooks", {})
    except (OSError, ValueError, AttributeError):
        return ["file missing or unreadable"]
    out = []
    if not any(MARK in str(h.get("command", "")) for e in hooks.get("SessionStart", []) for h in e.get("hooks", [])):
        out.append("session recovery hook missing")
    want = claim_entry(repo)
    if not any(e.get("matcher") == want["matcher"] and any(h.get("command") == want["hooks"][0]["command"]
                                                           for h in e.get("hooks", []))
               for e in hooks.get("PreToolUse", [])):
        out.append("Everygen claim hook missing or out of date")
    return out


if __name__ == "__main__":
    p, changed = install(sys.argv[1] if len(sys.argv) > 1 else None)
    print(f"session recovery + Everygen claim hooks: {p} ({'written' if changed else 'already current'})")
