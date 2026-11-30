"""Nov 30 lesson L-site-release-uncommitted: `release site` must refuse while built pages sit uncommitted."""
import subprocess
import tempfile
import unittest
from pathlib import Path

from studio import release

ROOT = Path(__file__).resolve().parent.parent


def _git(d, *a):
    subprocess.run(["git", *a], cwd=d, check=True, capture_output=True)


class SiteCommitted(unittest.TestCase):
    def test_uncommitted_built_file_blocks_and_clean_tree_passes(self):
        with tempfile.TemporaryDirectory() as d:
            _git(d, "init", "-q")
            _git(d, "config", "user.email", "test@example.invalid")
            _git(d, "config", "user.name", "test")
            Path(d, "index.html").write_text("<p>v1</p>")
            _git(d, "add", "-A")
            _git(d, "commit", "-qm", "v1")
            ok, why = release.site_built_committed(d)
            self.assertTrue(ok, why)
            Path(d, "index.html").write_text("<p>v2</p>")
            Path(d, "es").mkdir()
            Path(d, "es", "nuevo.html").write_text("<p>nuevo</p>")
            ok, why = release.site_built_committed(d)
            self.assertFalse(ok)
            self.assertIn("not committed", why)

    def test_site_release_runs_the_step_before_pushing(self):
        src = (ROOT / "studio/release.py").read_text()
        self.assertIn('("site-committed", site_built_committed)', src)


if __name__ == "__main__":
    unittest.main()
