"""Dec 8: the health check said today's daily run was 'not merged' although main already contained it (the merge
commit was titled 'Merge daily run Dec 8'). _branch_in_main must answer from git ancestry, not from commit titles."""
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from studio import doctor


def git(cwd, *args):
    return subprocess.run(["git", *args], cwd=cwd, check=True, capture_output=True, text=True).stdout.strip()


class BranchInMainTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        d = Path(self.tmp.name)
        git(d, "init", "-q", "-b", "main")
        git(d, "config", "user.email", "test@example.invalid")
        git(d, "config", "user.name", "test")
        (d / "a.txt").write_text("a")
        git(d, "add", "a.txt")
        git(d, "commit", "-qm", "base", "--no-verify")
        git(d, "checkout", "-qb", "claude/daily-test")
        (d / "b.txt").write_text("b")
        git(d, "add", "b.txt")
        git(d, "commit", "-qm", "daily run work", "--no-verify")
        self.branch_sha = git(d, "rev-parse", "HEAD")
        git(d, "checkout", "-q", "main")
        self.d = d

    def tearDown(self):
        self.tmp.cleanup()

    def test_unmerged_branch_is_not_in_main(self):
        with mock.patch.object(doctor, "ROOT", self.d):
            self.assertFalse(doctor._branch_in_main(self.branch_sha, "claude/daily-test", main="main"))

    def test_merged_branch_counts_whatever_the_merge_title(self):
        git(self.d, "merge", "-q", "--no-ff", "-m", "Merge daily run Dec 8; hold something", "claude/daily-test",
            "--no-verify")
        with mock.patch.object(doctor, "ROOT", self.d):
            self.assertTrue(doctor._branch_in_main(self.branch_sha, "claude/daily-test", main="main"))

    def test_unknown_sha_stays_not_merged(self):
        with mock.patch.object(doctor, "ROOT", self.d):
            self.assertFalse(doctor._branch_in_main("0" * 40, "claude/daily-test", main="main"))


if __name__ == "__main__":
    unittest.main()
