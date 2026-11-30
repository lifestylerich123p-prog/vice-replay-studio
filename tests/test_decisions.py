"""Owner decisions are versioned, project-specific and loaded by the scheduled jobs' commands (owner Nov 30)."""
import json
import tempfile
import unittest
from pathlib import Path

from studio import decisions, release

ROOT = Path(__file__).resolve().parent.parent


class Decisions(unittest.TestCase):
    def test_committed_file_is_clean_and_doc_in_step(self):
        self.assertEqual(decisions.problems(), [])
        self.assertTrue(decisions.in_sync(), "python -m studio.decisions render")

    def test_edit_without_bump_is_caught_and_blocks_release(self):
        d = decisions.load()
        d["decisions"][0]["rule"] += " (edited)"
        self.assertTrue(any("version bump" in p for p in decisions.problems(d)))
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "decisions.json"
            p.write_text(json.dumps(d))
            orig = decisions.FILE
            decisions.FILE = p
            try:
                ok, msg = release.decisions_ok()
            finally:
                decisions.FILE = orig
        self.assertFalse(ok)
        self.assertIn("version bump", msg)

    def test_bump_versions_and_logs(self):
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "d.json"
            d = decisions.load()
            p.write_text(json.dumps(d))
            n = decisions.bump("test", p)
            self.assertEqual(n["version"], d["version"] + 1)
            self.assertEqual(n["sha"], decisions.sha(n))
            self.assertEqual(n["changelog"][-1]["why"], "test")

    def test_project_specific(self):
        es = {x["id"] for x in decisions.for_project("vice-replay-es")}
        en = {x["id"] for x in decisions.for_project("vice-replay-en")}
        self.assertIn("es-slots", es)
        self.assertNotIn("es-slots", en)
        self.assertIn("attribute-every-generation", es & en)  # all-projects rules apply everywhere

    def test_enforcement_paths_must_exist(self):
        d = decisions.load()
        d["decisions"][0]["enforced_by"] = ["studio/does_not_exist.py"]
        d["sha"] = decisions.sha(d)
        self.assertTrue(any("missing" in p for p in decisions.problems(d)))

    def test_loaded_by_the_scheduled_commands(self):
        for f in ("studio/approvals.py", "studio/comments.py", "studio/everygen_claim.py"):
            self.assertIn("decisions.loaded()", (ROOT / f).read_text(), f)
        self.assertIn('("decisions", decisions_ok)', (ROOT / "studio/release.py").read_text())
        hooks = json.loads((ROOT / ".claude/settings.json").read_text())["hooks"]["SessionStart"]
        self.assertTrue(any("studio.decisions --brief" in h["command"] for b in hooks for h in b["hooks"]))


if __name__ == "__main__":
    unittest.main()
