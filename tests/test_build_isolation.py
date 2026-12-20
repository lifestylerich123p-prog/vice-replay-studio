"""Dec 7 build isolation (lesson L-test-imported-site-builder: a test import rebuilt 141 files of the live site's
checkout). Four guards, each tested here on temporary repos, never on the real checkout:
  1. the full test run fails when it changed the website checkout (studio.approvals.run_tests), and says how to keep
     the changes (stash, never checkout) so legitimate uncommitted work survives;
  2. the site builder refuses to run as an import inside a test process aimed at a git checkout;
  3. one release at a time on this machine (studio.release.one_at_a_time);
  4. (tests/test_no_site_build_in_tests.py) no test imports the builder at all."""
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from studio import approvals, release  # noqa: E402


def _repo(d):
    run = lambda *a: subprocess.run(["git", *a], cwd=d, capture_output=True, check=True)  # noqa: E731
    run("init", "-q")
    run("config", "user.email", "t@example.invalid")
    run("config", "user.name", "t")
    Path(d, "index.html").write_text("live\n")
    Path(d, "keep.html").write_text("owner work\n")
    run("add", ".")
    run("commit", "-qm", "init")
    return Path(d)


class CheckoutSnapshot(unittest.TestCase):
    def test_a_clean_run_changes_nothing(self):
        with tempfile.TemporaryDirectory() as d:
            site = _repo(d)
            s = approvals.site_checkout_state(site)
            self.assertEqual(approvals.checkout_change(s, approvals.site_checkout_state(site), site), "")

    def test_modified_untracked_and_already_dirty_files_are_caught(self):
        with tempfile.TemporaryDirectory() as d:
            site = _repo(d)
            Path(site, "keep.html").write_text("owner work, not committed yet\n")   # legitimate uncommitted work
            before = approvals.site_checkout_state(site)
            Path(site, "index.html").write_text("rebuilt by a test\n")
            msg = approvals.checkout_change(before, approvals.site_checkout_state(site), site)
            self.assertIn("index.html", msg)
            self.assertIn("stash push --include-untracked", msg)
            self.assertNotIn("checkout --", msg)
            before = approvals.site_checkout_state(site)
            Path(site, "new.html").write_text("x")
            self.assertIn("new.html", approvals.checkout_change(before, approvals.site_checkout_state(site), site))
            before = approvals.site_checkout_state(site)
            Path(site, "keep.html").write_text("owner work, overwritten by a test\n")
            self.assertIn("changed again", approvals.checkout_change(before, approvals.site_checkout_state(site), site))

    def test_instagram_temp_hosting_commits_during_a_run_are_not_a_test_change(self):
        """Lesson L-ig-drain-during-tests: the drain's add/remove commits under r/ move HEAD; nothing else may."""
        run = lambda site, *a: subprocess.run(["git", *a], cwd=site, capture_output=True, check=True)  # noqa: E731
        with tempfile.TemporaryDirectory() as d:
            site = _repo(d)
            before = approvals.site_checkout_state(site)
            Path(site, "r").mkdir()
            Path(site, "r", "abc.mp4").write_bytes(b"reel")
            run(site, "add", "r/abc.mp4")
            run(site, "commit", "-qm", "Temporary Reel upload")
            mid = approvals.site_checkout_state(site)
            self.assertEqual(approvals.checkout_change(before, mid, site), "")
            run(site, "rm", "-q", "r/abc.mp4")
            run(site, "commit", "-qm", "Remove temporary Reel upload")
            self.assertEqual(approvals.checkout_change(before, approvals.site_checkout_state(site), site), "")
            # any other commit (message or path) still stops the release
            before = approvals.site_checkout_state(site)
            Path(site, "index.html").write_text("rebuilt\n")
            run(site, "commit", "-qam", "Temporary Reel upload")
            self.assertIn("HEAD moved", approvals.checkout_change(before, approvals.site_checkout_state(site), site))
            before = approvals.site_checkout_state(site)
            Path(site, "r").mkdir(exist_ok=True)
            Path(site, "r", "x.mp4").write_bytes(b"x")
            run(site, "add", "r/x.mp4")
            run(site, "commit", "-qm", "site build")
            self.assertIn("HEAD moved", approvals.checkout_change(before, approvals.site_checkout_state(site), site))
            # a temp commit plus an uncommitted change in the working tree is still a change
            before = approvals.site_checkout_state(site)
            Path(site, "r", "y.mp4").write_bytes(b"y")
            run(site, "add", "r/y.mp4")
            run(site, "commit", "-qm", "Temporary Reel upload")
            Path(site, "keep.html").write_text("touched\n")
            self.assertNotEqual(approvals.checkout_change(before, approvals.site_checkout_state(site), site), "")

    def test_no_checkout_means_nothing_to_compare(self):
        with tempfile.TemporaryDirectory() as d:
            self.assertIsNone(approvals.site_checkout_state(d))

    def test_the_test_run_fails_when_it_wrote_into_the_checkout(self):
        with tempfile.TemporaryDirectory() as d:
            site = _repo(d)
            write = [sys.executable, "-c", f"open({str(site / 'index.html')!r}, 'w').write('rebuilt')"]
            ok, tail = approvals.run_tests(cmd=write, site=site, save=False)
            self.assertFalse(ok)
            self.assertIn("changed the website checkout", tail)
            ok, tail = approvals.run_tests(cmd=[sys.executable, "-c", "print('1 passed')"], site=site, save=False)
            self.assertTrue(ok, tail)
            self.assertEqual(tail, "1 passed")
            ok, _ = approvals.run_tests(cmd=[sys.executable, "-c", "raise SystemExit(1)"], site=site, save=False)
            self.assertFalse(ok)


class BuilderNeverBuildsOnImportInTests(unittest.TestCase):
    def test_import_inside_a_test_process_is_refused_before_anything_is_written(self):
        with tempfile.TemporaryDirectory() as d:
            site = _repo(d)
            files = sorted(p.name for p in site.iterdir())
            code = (f"import sys, _pytest; sys.path.insert(0, {str(ROOT / 'tools')!r})\n"
                    "try:\n    import site_guides\nexcept ImportError as e:\n    print('REFUSED', e)\n")
            r = subprocess.run([sys.executable, "-c", code], cwd=ROOT, capture_output=True, text=True, timeout=120,
                               env=dict(os.environ, VICEREPLAY_SITE=str(site)))
            self.assertIn("REFUSED", r.stdout, r.stderr[-500:])
            self.assertEqual(sorted(p.name for p in site.iterdir()), files)
            self.assertEqual(subprocess.run(["git", "status", "--porcelain"], cwd=site, capture_output=True,
                                            text=True).stdout, "")


class OneReleaseAtATime(unittest.TestCase):
    def test_a_second_release_stops_while_one_runs_and_the_lock_frees_after(self):
        with tempfile.TemporaryDirectory() as d:
            lock = Path(d, "release.lock")
            with release.one_at_a_time(lock):
                with self.assertRaises(release.Busy) as e:
                    with release.one_at_a_time(lock):
                        pass
                self.assertIn("another release is running", str(e.exception))
                with mock.patch.dict(os.environ, {"VR_RELEASE_LOCK": str(lock)}):
                    self.assertEqual(release.main(["studio"]), 1)
            with release.one_at_a_time(lock):   # freed: the next release may run
                pass


if __name__ == "__main__":
    unittest.main()
