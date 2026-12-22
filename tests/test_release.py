"""studio/release.py security step, Dec 22 (audit OPS-4): with an empty private denylist the step still passes (it never
blocks on it) but says WARNING / UNCHECKED instead of 'clean'."""
import os
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from studio import release


def _repo():
    d = Path(tempfile.mkdtemp())
    for args in (["init", "-q"], ["config", "user.name", "Test"], ["config", "user.email", "noreply@anthropic.com"],
                 ["config", "core.hooksPath", "/dev/null"]):
        subprocess.run(["git", *args], cwd=d, check=True, capture_output=True)
    (d / "a.md").write_text("a map spot\n")
    subprocess.run(["git", "add", "a.md"], cwd=d, check=True, capture_output=True)
    subprocess.run(["git", "commit", "-qm", "t"], cwd=d, check=True, capture_output=True)
    return d


class SecurityStep(unittest.TestCase):
    def test_empty_denylist_passes_with_a_warning_not_clean(self):
        with mock.patch.dict(os.environ, {"VR_PRIVATE_DENYLIST": "/nonexistent", "VR_PRIVATE_DENYLIST_VALUES": ""}):
            ok, msg = release.security(_repo())
        self.assertTrue(ok)
        self.assertNotIn("clean", msg.lower())
        self.assertIn("WARNING", msg)
        self.assertIn("UNCHECKED", msg)

    def test_configured_denylist_is_clean(self):
        with mock.patch.dict(os.environ, {"VR_PRIVATE_DENYLIST": "/nonexistent", "VR_PRIVATE_DENYLIST_VALUES": "zz9yy8"}):
            ok, msg = release.security(_repo())
        self.assertTrue(ok)
        self.assertEqual(msg, "clean (private denylist: 1 entries)")


if __name__ == "__main__":
    unittest.main()
