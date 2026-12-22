"""studio/guard.py, Dec 22 audit fixes. Every secret-like value here is SYNTHETIC and assembled at run time.

OPS-5: files whose names git quotes (accents, quotes, backslashes) were never scanned by staged/range/tree.
OPS-4: an empty private denylist was reported as "clean"; now it is a WARNING (it still doesn't block)."""
import io
import os
import subprocess
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest import mock

from studio import guard

FAKE_KEY = "AIza" + "Q" * 35                                   # matches the Google API key pattern; not a real key
NAMES = ["site/guías/a.json", "content/learn/categorías.json", 'we"ird b.json', "back\\slash.json", "sp ace.json",
         "plain.json"]
NO_DENY = {"VR_PRIVATE_DENYLIST": "/nonexistent", "VR_PRIVATE_DENYLIST_VALUES": ""}


def _git(args, cwd):
    return subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True, check=True)


class QuotedNames(unittest.TestCase):
    def setUp(self):
        self.repo = Path(tempfile.mkdtemp())
        _git(["init", "-q", "-b", "main"], self.repo)
        _git(["config", "user.name", "Test"], self.repo)
        _git(["config", "user.email", "noreply@anthropic.com"], self.repo)
        _git(["config", "core.hooksPath", "/dev/null"], self.repo)
        for n in NAMES:
            (self.repo / n).parent.mkdir(parents=True, exist_ok=True)
            (self.repo / n).write_text(f'{{"k": "{FAKE_KEY}"}}\n++ an added line that looks like a header\n'
                                       f"key2 {FAKE_KEY}\n")
        _git(["add", "-A"], self.repo)

    def _where(self, found):
        out = set()
        for x in found:
            for n in NAMES:
                if n in x:
                    out.add(n)
        return out

    def test_staged_scans_every_name(self):
        with mock.patch.dict(os.environ, NO_DENY):
            found = guard.staged(self.repo)
        self.assertEqual(self._where(found), set(NAMES))
        for n in NAMES:  # both lines of each file: an added '++ ' line doesn't end the file
            self.assertEqual(sum(1 for x in found if x.startswith(n + ":")), 2, (n, found))

    def test_commit_range_and_tree_scan_every_name(self):
        _git(["commit", "-qm", "t"], self.repo)
        with mock.patch.dict(os.environ, NO_DENY):
            self.assertEqual(self._where(guard.commit_range("HEAD", self.repo)), set(NAMES))
            self.assertEqual(self._where(guard.tree(self.repo)), set(NAMES))

    def test_quotepath_config_doesnt_matter(self):
        _git(["config", "core.quotePath", "true"], self.repo)
        _git(["config", "diff.noprefix", "true"], self.repo)
        with mock.patch.dict(os.environ, NO_DENY):
            self.assertEqual(self._where(guard.staged(self.repo)), set(NAMES))

    def test_tree_never_skips_a_tracked_file_silently(self):
        _git(["commit", "-qm", "t"], self.repo)
        (self.repo / "site/guías/a.json").unlink()                 # deleted here, still tracked: git's copy is scanned
        with mock.patch.dict(os.environ, NO_DENY):
            found = guard.tree(self.repo)
        self.assertIn("site/guías/a.json", self._where(found))
        if os.geteuid() != 0:                                       # root can read anything
            p = self.repo / "plain.json"
            p.chmod(0)
            try:
                with mock.patch.dict(os.environ, NO_DENY):
                    self.assertTrue([x for x in guard.tree(self.repo) if "plain.json" in x and "NOT scanned" in x])
            finally:
                p.chmod(0o644)

    def test_unquote(self):
        self.assertEqual(guard._unquote('"b/gu\\303\\255as/we\\"ird\\\\x.json"'), 'b/guías/we"ird\\x.json')
        self.assertEqual(guard._unquote("b/plain.json"), "b/plain.json")


class EmptyDenylist(unittest.TestCase):
    def test_empty_denylist_is_a_warning_never_clean(self):
        with mock.patch.dict(os.environ, NO_DENY):
            status = guard.denylist_status()
            repo = Path(tempfile.mkdtemp())
            _git(["init", "-q"], repo)
            buf = io.StringIO()
            with redirect_stdout(buf):
                cwd = os.getcwd()
                os.chdir(repo)
                try:
                    code = guard.main(["staged"])
                finally:
                    os.chdir(cwd)
        self.assertIn("WARNING", status)
        self.assertIn("UNCHECKED", status)
        self.assertEqual(code, 0)                                   # a warning, not a block
        self.assertNotIn("clean", buf.getvalue().lower())
        self.assertIn("UNCHECKED", buf.getvalue())

    def test_configured_denylist_reports_its_count(self):
        with mock.patch.dict(os.environ, {"VR_PRIVATE_DENYLIST": "/nonexistent", "VR_PRIVATE_DENYLIST_VALUES": "a1b2c3,d4e5f6"}):
            self.assertEqual(guard.denylist_status(), "private denylist: 2 entries")


if __name__ == "__main__":
    unittest.main()
