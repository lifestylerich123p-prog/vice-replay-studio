"""The continuity record (owner Nov 30) must keep its sections and may only point at files that exist, so a new chat
never follows a dead reference."""
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DOC = ROOT / "docs" / "CONTINUITY.md"


class Continuity(unittest.TestCase):
    def test_sections(self):
        t = DOC.read_text()
        for h in ("Answered: don't ask these again", "Publishing permissions", "pronunciation lessons",
                  "Financial and legal restrictions", "Pending owner tasks", "Production checkpoints"):
            self.assertIn(h, t)

    def test_referenced_paths_exist(self):
        t = DOC.read_text()
        paths = {p for p in re.findall(r"`([\w./-]+\.(?:json|md|py))`", t) if "/" in p and "<" not in p}
        self.assertTrue(paths)
        missing = sorted(p for p in paths if not (ROOT / p).exists())
        self.assertEqual(missing, [])

    def test_linked_from_claude_md(self):
        self.assertIn("docs/CONTINUITY.md", (ROOT / "CLAUDE.md").read_text())


if __name__ == "__main__":
    unittest.main()
