"""Context-compaction protection (owner Dec 5, decision context-compaction-dec5): every session start, resume and
compaction recovers the state from files; nothing about permissions, spending, security or gates depends on history."""
import importlib.util
import json
import tempfile
import unittest
from pathlib import Path

from studio import brief

ROOT = Path(__file__).resolve().parent.parent
spec = importlib.util.spec_from_file_location("ish", ROOT / "tools" / "install_session_hooks.py")
ish = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ish)


def _session_start_commands(cfg):
    out = []
    for e in cfg.get("hooks", {}).get("SessionStart", []):
        # no matcher (or one that includes "compact") = it also runs after a compaction
        if e.get("matcher") in (None, "", "*") or "compact" in str(e.get("matcher")):
            out += [h.get("command", "") for h in e.get("hooks", [])]
    return " ".join(out)


class Recovery(unittest.TestCase):
    def test_repo_hook_recovers_after_compaction(self):
        cmds = _session_start_commands(json.loads((ROOT / ".claude" / "settings.json").read_text()))
        self.assertIn("studio.decisions --brief", cmds)
        self.assertIn("studio.brief", cmds)
        self.assertIn("install_hooks.sh", cmds)

    def test_parent_folder_hook_is_installed_idempotently(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / ".claude" / "settings.json"
            p.parent.mkdir()
            p.write_text(json.dumps({"model": "x", "hooks": {"SessionStart": [
                {"hooks": [{"type": "command", "command": "python3 -m studio.brief  # old"}]},
                {"hooks": [{"type": "command", "command": "echo other"}]}]}}))
            ish.install(d)
            path, changed = ish.install(d)
            cfg = json.loads(p.read_text())
            self.assertFalse(changed)
            self.assertEqual(cfg["model"], "x")                     # other settings kept
            cmds = _session_start_commands(cfg)
            self.assertIn("echo other", cmds)
            self.assertEqual(cmds.count("studio.brief"), 1)          # replaced, never duplicated
            self.assertIn("studio.decisions --brief", cmds)

    def test_install_hooks_installs_the_parent_hook(self):
        self.assertIn("install_session_hooks.py", (ROOT / "tools" / "install_hooks.sh").read_text())

    def test_state_file_has_the_required_sections_and_sources_of_truth(self):
        md = brief.state_md()
        for h in ("## Now", "## Completed recently", "## Blockers and holds", "## Pending", "## Next actions"):
            self.assertIn(h, md)
        for f in ("config/decisions.json", "studio/approvals.py", "studio/postguard.py", "studio/everygen_claim.py",
                  "studio.release", "config/budgets.json", "source-policy.json"):
            self.assertIn(f, md)
        self.assertIn("never in conversation history", md)

    def test_claude_md_tells_every_chat_how_to_recover(self):
        txt = (ROOT / "CLAUDE.md").read_text()
        self.assertIn("python -m studio.brief", txt)
        self.assertIn("compaction", txt)


if __name__ == "__main__":
    unittest.main()
