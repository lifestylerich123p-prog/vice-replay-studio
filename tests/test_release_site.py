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


class SiteCurrent(unittest.TestCase):
    """Dec 7 lesson L-stale-site-checkout: the ops worker's site checkout stayed at an old build, so `release studio`
    stopped at a built-site test. A clean checkout behind origin is fast-forwarded before the tests; a dirty one is
    left alone; none of these outcomes fails the release."""

    def _repo(self, d, name):
        p = Path(d, name)
        p.mkdir()
        _git(p, "init", "-q", "-b", "main")
        _git(p, "config", "user.email", "test@example.invalid")
        _git(p, "config", "user.name", "test")
        return p

    def test_behind_clean_checkout_is_fast_forwarded_and_dirty_one_left_alone(self):
        with tempfile.TemporaryDirectory() as d:
            origin = self._repo(d, "origin")
            Path(origin, "search.json").write_text('{"answers": 0}')
            _git(origin, "add", "-A")
            _git(origin, "commit", "-qm", "v1")
            subprocess.run(["git", "clone", "-q", str(origin), str(Path(d, "site"))], check=True, capture_output=True)
            site = Path(d, "site")
            Path(origin, "search.json").write_text('{"answers": 153}')
            _git(origin, "commit", "-qam", "v2")
            ok, why = release.site_current(site)
            self.assertTrue(ok)
            self.assertIn("fast-forwarded", why)
            self.assertIn("153", Path(site, "search.json").read_text())
            ok, why = release.site_current(site)
            self.assertEqual((ok, why), (True, "site checkout current"))
            Path(origin, "search.json").write_text('{"answers": 160}')
            _git(origin, "commit", "-qam", "v3")
            Path(site, "local.html").write_text("built, not committed")
            ok, why = release.site_current(site)
            self.assertTrue(ok)
            self.assertIn("left untouched", why)
            self.assertIn("153", Path(site, "search.json").read_text())

    def test_missing_checkout_passes_and_studio_release_runs_it_before_the_tests(self):
        with tempfile.TemporaryDirectory() as d:
            self.assertEqual(release.site_current(Path(d, "nothing"))[0], True)
        src = (ROOT / "studio/release.py").read_text()
        self.assertLess(src.index('("site-current", site_current)'), src.index('("tests", lambda: tests_for_push(ROOT))'))


if __name__ == "__main__":
    unittest.main()
