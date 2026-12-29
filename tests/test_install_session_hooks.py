"""Dec 22 (audit OPS-1): sessions rooted in the folder above the repo (the main control chat, which holds the Everygen
tools) get the Everygen claim PreToolUse hook next to the SessionStart recovery hook, merged into existing settings."""
import importlib.util
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
spec = importlib.util.spec_from_file_location("ish_ops1", ROOT / "tools" / "install_session_hooks.py")
ish = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ish)
sys.path.insert(0, str(ROOT))
from studio import everygen_claim  # noqa: E402


def _cmds(entries):
    return [h["command"] for e in entries for h in e["hooks"]]


class ParentHooks(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.path = self.tmp / ".claude" / "settings.json"
        self.path.parent.mkdir()

    def test_claim_hook_written_next_to_session_start_and_others_kept(self):
        self.path.write_text(json.dumps({"model": "x", "permissions": {"allow": ["Bash(ls)"]}, "hooks": {
            "SessionStart": [{"hooks": [{"type": "command", "command": "echo hello"}]}],
            "PreToolUse": [{"matcher": "Bash", "hooks": [{"type": "command", "command": "echo bash-check"}]},
                           {"matcher": "^mcp__Everygen__(generate_.*)$", "hooks": [
                               {"type": "command", "command": 'python3 "$CLAUDE_PROJECT_DIR/studio/everygen_claim.py" hook'},
                               {"type": "command", "command": "echo shared-entry"}]}],
            "Stop": [{"hooks": [{"type": "command", "command": "echo stop"}]}]}}))
        ish.install(self.tmp)
        path, changed = ish.install(self.tmp)
        self.assertFalse(changed)                                   # idempotent
        cfg = json.loads(path.read_text())
        self.assertEqual(cfg["model"], "x")
        self.assertEqual(cfg["permissions"], {"allow": ["Bash(ls)"]})
        self.assertEqual(_cmds(cfg["hooks"]["Stop"]), ["echo stop"])
        self.assertIn("echo hello", _cmds(cfg["hooks"]["SessionStart"]))
        self.assertEqual(sum("studio.brief" in c for c in _cmds(cfg["hooks"]["SessionStart"])), 1)
        pre = cfg["hooks"]["PreToolUse"]
        self.assertIn("echo bash-check", _cmds(pre))
        self.assertIn("echo shared-entry", _cmds(pre))              # another hook in our old entry stays
        claim = [e for e in pre if any("everygen_claim" in h["command"] for h in e["hooks"])]
        self.assertEqual(len(claim), 1)                             # replaced, never duplicated
        self.assertEqual(claim[0]["matcher"], everygen_claim.HOOK_MATCHER)
        h = claim[0]["hooks"][0]
        self.assertEqual(h["command"], f'python3 "{ROOT}/studio/everygen_claim.py" hook')  # absolute, no $CLAUDE_PROJECT_DIR
        self.assertEqual(h["onFailure"], "block")
        self.assertEqual(ish.installed(self.tmp), [])

    def test_fresh_parent_gets_both_hooks(self):
        self.path.unlink(missing_ok=True)
        self.assertTrue(ish.installed(self.tmp))                    # nothing there yet: reported
        ish.install(self.tmp)
        self.assertEqual(ish.installed(self.tmp), [])
        cfg = json.loads(self.path.read_text())
        self.assertTrue(cfg["hooks"]["SessionStart"] and cfg["hooks"]["PreToolUse"])

    def test_session_start_only_settings_are_reported(self):
        # the state found on Dec 22: /home/user/.claude/settings.json held only the SessionStart brief hook
        self.path.write_text(json.dumps({"hooks": {"SessionStart": [
            {"hooks": [{"type": "command", "command": ish.hook_command(), "timeout": 40}]}]}}))
        self.assertEqual(ish.installed(self.tmp), ["Everygen claim hook missing or out of date"])

    def test_installed_hook_blocks_a_paid_call_from_the_parent_folder(self):
        ish.install(self.tmp)
        h = next(e for e in json.loads(self.path.read_text())["hooks"]["PreToolUse"]
                 if e["matcher"] == everygen_claim.HOOK_MATCHER)["hooks"][0]
        claims = self.tmp / "claims"                                # an empty checkout: no claim file
        claims.mkdir()
        env = dict(os.environ, EVERYGEN_CLAIM_REPO=str(claims), CLAUDE_PROJECT_DIR=str(self.tmp))
        r = subprocess.run(h["command"], shell=True, cwd=self.tmp, env=env, capture_output=True, text=True,
                           input=json.dumps({"tool_name": "mcp__Everygen__generate_voiceover", "tool_input": {}}))
        self.assertEqual(r.returncode, 2, r.stderr)
        self.assertIn("BLOCKED", r.stderr)

    def test_lean_settings_are_added_but_never_overwrite_a_choice(self):
        ish.install(self.tmp)
        cfg = json.loads(self.path.read_text())
        self.assertEqual({k: cfg[k] for k in ish.LEAN}, ish.LEAN)
        self.path.write_text(json.dumps(dict(cfg, workflowSizeGuideline="large")))
        ish.install(self.tmp)
        self.assertEqual(json.loads(self.path.read_text())["workflowSizeGuideline"], "large")

    def test_fallback_matcher_equals_the_module(self):
        self.assertEqual(ish.CLAIM_MATCHER, everygen_claim.HOOK_MATCHER)
        self.assertEqual(ish.claim_matcher(), everygen_claim.HOOK_MATCHER)


if __name__ == "__main__":
    unittest.main()
