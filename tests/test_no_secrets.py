"""Repository guard (owner Nov 29: both GitHub repos are public). Every example below is SYNTHETIC: no real account
number, email or key is stored here, not even as a hash (short numeric IDs can be recovered from a hash). Real
private values belong only in the private denylist outside git (studio/guard.py)."""
import os
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from studio import guard, release

ROOT = Path(__file__).resolve().parent.parent

# Synthetic fixtures, assembled at run time so the strings don't sit in this file verbatim.
FAKE_ID = "9" + "0" * 5 + "1"                               # a made-up 7-digit number
FAKE_GMAIL = "someone.example" + "@" + "gmail.com"
FAKE_KEY = "AIza" + "S" * 35
FAKE_GHP = "ghp_" + "a1" * 18


class GuardPatterns(unittest.TestCase):
    def found(self, text):
        return guard.scan_text(text, "x", deny=[])

    def test_labelled_account_identifiers(self):
        for line in (f"Partner ID: {FAKE_ID}", f"Group Offer ID {FAKE_ID}", f"account {FAKE_ID}",
                     f"Impact partner IDs {FAKE_ID}", f"Merchant ID 4{FAKE_ID[:4]}"):
            self.assertTrue(self.found(line), line)

    def test_credentials_emails_and_finance(self):
        self.assertTrue(self.found(f"key = '{FAKE_KEY}'"))
        self.assertTrue(self.found(FAKE_GHP))
        self.assertTrue(self.found(f"write to {FAKE_GMAIL}"))
        self.assertTrue(self.found("routing number: 0" + "21000021"))
        self.assertTrue(self.found("SSN: 0" + "00-00-0000"))

    def test_allowed_and_ordinary_text_pass(self):
        for line in ("Co-Authored-By: Claude <noreply@anthropic.com>", "contact@vicereplay.com", "account_status: active",
                     "40 clicks, 1 ordered item", "pin #12 of 52", f"example {FAKE_ID} guard:allow"):
            self.assertEqual(self.found(line), [], line)

    def test_private_files_by_name(self):
        for name in (".env", "secrets/x.txt", "content/revenue/ledger.json", "Associates-Earnings-Report.csv",
                     "newegg-agreement.pdf", "w9.pdf", "mail.eml", "yt-token.json", "client_secret_123.json"):
            self.assertTrue(guard.scan_name(name), name)
        self.assertEqual(guard.scan_name("site/affiliates.json"), [])

    def test_private_denylist_from_environment(self):
        with mock.patch.dict(os.environ, {"VR_PRIVATE_DENYLIST_VALUES": f"{FAKE_ID},other", "VR_PRIVATE_DENYLIST": "/nonexistent"}):
            hits = guard.scan_text(f"bare number {FAKE_ID} here", "x")
        self.assertTrue(any("denylist" in h for h in hits))
        self.assertNotIn(FAKE_ID, " ".join(hits))  # findings are printed masked

    def test_tracked_files_are_clean(self):
        with mock.patch.dict(os.environ, {"VR_PRIVATE_DENYLIST": "/nonexistent", "VR_PRIVATE_DENYLIST_VALUES": ""}):
            self.assertEqual(guard.tree(ROOT), [])


def _git(args, cwd, **kw):
    return subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True, **kw)


class HooksBlockForReal(unittest.TestCase):
    """End to end in a throwaway repo: the installed hooks really stop a bad commit and a bad push."""

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.remote = self.tmp / "remote.git"
        _git(["init", "-q", "--bare", str(self.remote)], self.tmp)
        self.repo = self.tmp / "work"
        _git(["clone", "-q", str(self.remote), str(self.repo)], self.tmp)
        _git(["config", "core.hooksPath", str(ROOT / ".githooks")], self.repo)
        _git(["config", "user.name", "Test"], self.repo)
        _git(["config", "user.email", "noreply@anthropic.com"], self.repo)
        self.env = dict(os.environ, VR_PRIVATE_DENYLIST="/nonexistent", VR_PRIVATE_DENYLIST_VALUES="")

    def commit(self, name, text, **extra):
        (self.repo / name).write_text(text)
        _git(["add", name], self.repo)
        return _git(["commit", "-qm", "t"], self.repo, env=dict(self.env, **extra))

    def test_pre_commit_blocks_account_id_and_allows_clean(self):
        bad = self.commit("a.md", f"Partner ID: {FAKE_ID}\n")
        self.assertNotEqual(bad.returncode, 0)
        self.assertIn("BLOCKED", bad.stdout + bad.stderr)
        _git(["reset", "-q"], self.repo)
        ok = self.commit("b.md", "a map spot\n")
        self.assertEqual(ok.returncode, 0, ok.stdout + ok.stderr)

    def test_pre_push_blocks_personal_author_email(self):
        r = self.commit("c.md", "fine text\n", GIT_AUTHOR_EMAIL=FAKE_GMAIL)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        p = _git(["push", "-q", "origin", "HEAD:main"], self.repo, env=self.env)
        self.assertNotEqual(p.returncode, 0)
        self.assertEqual(_git(["ls-remote", str(self.remote)], self.tmp).stdout.strip(), "")  # nothing reached the remote


class ReleaseOrder(unittest.TestCase):
    """Tests -> security -> verify -> push; any failure stops everything after it."""

    def run_gate(self, fail_at):
        calls = []
        def step(name):
            def f():
                calls.append(name)
                return (name != fail_at), name
            return f
        pushed = []
        ok = release.gate([(n, step(n)) for n in ("sync", "tests", "security", "verify")],
                          lambda: (pushed.append(1) or True, "pushed"))
        return ok, calls, pushed

    def test_each_failure_stops_the_rest_and_never_pushes(self):
        order = ["sync", "tests", "security", "verify"]
        for i, name in enumerate(order):
            ok, calls, pushed = self.run_gate(name)
            self.assertFalse(ok)
            self.assertEqual(calls, order[:i + 1], name)
            self.assertEqual(pushed, [], name)

    def test_all_pass_pushes_once(self):
        ok, calls, pushed = self.run_gate(None)
        self.assertTrue(ok)
        self.assertEqual(pushed, [1])

    def test_crashing_check_counts_as_failure(self):
        pushed = []
        ok = release.gate([("tests", lambda: 1 / 0)], lambda: (pushed.append(1) or True, ""))
        self.assertFalse(ok)
        self.assertEqual(pushed, [])

    def test_real_failing_suite_leaves_remote_untouched(self):
        tmp = Path(tempfile.mkdtemp())
        _git(["init", "-q", "--bare", str(tmp / "r.git")], tmp)
        _git(["clone", "-q", str(tmp / "r.git"), str(tmp / "w")], tmp)
        w = tmp / "w"
        _git(["config", "user.email", "noreply@anthropic.com"], w)
        _git(["config", "user.name", "T"], w)
        (w / "x.txt").write_text("x")
        _git(["add", "x.txt"], w)
        _git(["commit", "-qm", "x"], w)
        failing = lambda: (subprocess.run([os.sys.executable, "-c", "import sys; sys.exit(1)"]).returncode == 0, "suite failed")
        ok = release.gate([("tests", failing)], release.push(w))
        self.assertFalse(ok)
        self.assertEqual(_git(["ls-remote", str(tmp / "r.git")], tmp).stdout.strip(), "")


class ReleaseTestReuse(unittest.TestCase):
    def test_code_changes_force_a_full_run_data_only_may_reuse(self):
        calls = []
        with mock.patch.object(release, "tests", side_effect=lambda reuse: calls.append(reuse) or (True, "")), \
                mock.patch.object(release, "_run", return_value=(0, "studio/guard.py\ncontent/x.json")):
            release.tests_for_push()
        with mock.patch.object(release, "tests", side_effect=lambda reuse: calls.append(reuse) or (True, "")), \
                mock.patch.object(release, "_run", return_value=(0, "content/learn/tests_status.json\ndatabase/vice.db")):
            release.tests_for_push()
        with mock.patch.object(release, "tests", side_effect=lambda reuse: calls.append(reuse) or (True, "")), \
                mock.patch.object(release, "_run", return_value=(1, "")):
            release.tests_for_push()   # can't tell what changed: run everything
        self.assertEqual(calls, [False, True, False])


if __name__ == "__main__":
    unittest.main()
