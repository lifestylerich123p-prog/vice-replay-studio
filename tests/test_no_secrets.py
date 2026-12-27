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
FAKE_LONG = "aB3_dE5gH7jK9mN1pQ" * 3                         # 54 made-up characters
FAKE_REFRESH = "1/" + "/0" + FAKE_LONG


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

    def test_the_key_formats_our_own_tools_use(self):
        """Dec 27 (security review GH-1): each of these passed the guard before."""
        hexa, plain = "0123456789abcdef" * 3, "aB3dE5gH7jK9mN1pQ" * 3
        jwt = ".".join(["eyJ" + plain, "eyJ" + plain, plain])
        fakes = {
            "client secret": "GOC" + "SPX-" + FAKE_LONG[:28],
            "refresh token": f"YT_REFRESH_TOKEN={FAKE_REFRESH}",
            "single quotes": "{'refresh_" + f"token': '{FAKE_LONG}'}}",
            "uppercase JSON": '"ACCESS_' + f'TOKEN": "{FAKE_LONG}"',
            "Instagram": "IG" + "AA" + FAKE_LONG,
            "Instagram basic": "IG" + "QV" + FAKE_LONG,
            "app secret": "FB_APP_" + f"SECRET={hexa[:32]}",
            "API token": "CLOUDFLARE_API_" + f"TOKEN={FAKE_LONG[:40]}",
            "API key": "PEXELS_API_" + f"KEY: {plain}",
            "long GitHub token": "gh" + "s_" + FAKE_LONG,
            "Hugging Face": "hf" + "_" + plain,
            "voice service": "sk" + "_" + hexa,
            "Stripe": "sk" + "_live_" + plain,
            "JWT": jwt,
            "URL login": "https" + "://someone:" + "pass-w0rd@example.com/x.git",
            "Slack webhook": "https://hooks." + "slack.com/services/" + f"T000/B000/{plain}",
            "Discord webhook": "https://discord" + ".com/api/webhooks/" + "1" * 18 + "/" + FAKE_LONG,
            "PGP": "-----BEGIN PGP " + "PRIVATE KEY BLOCK-----",
            "RSA": "-----BEGIN RSA " + "PRIVATE KEY-----",
        }
        for name, line in fakes.items():
            hits = self.found(line)
            self.assertTrue(any("credential" in h for h in hits), name)
            self.assertNotIn(line, " ".join(hits), name)  # printed masked

    def test_code_and_docs_about_keys_pass(self):
        """The unattended publishing run commits through this scan: naming a setting or reading it is not a finding."""
        for line in ("YT_REFRESH_TOKEN: ${{ secrets.YT_REFRESH_TOKEN }}", "client_secret = os.environ['YT_CLIENT_SECRET']",
                     "YT_REFRESH_TOKEN  = the refresh token this prints", '"access_token": tok, "api_key": None',
                     "password=... (typed by the owner)", "https://user:${TOKEN}@github.com/o/r.git",
                     "https://vicereplay.com/guides/?a=1:2#x", "http://127.0.0.1:8765/index.html",
                     "saved 1//0 of 3 files", "IGAA hf_ sk_live_ GOCSPX- eyJ"):
            self.assertEqual(self.found(line), [], line)

    def test_allowed_and_ordinary_text_pass(self):
        for line in ("Co-Authored-By: Claude <noreply@anthropic.com>", "contact@vicereplay.com", "account_status: active",
                     "40 clicks, 1 ordered item", "pin #12 of 52", f"example {FAKE_ID} guard:allow"):
            self.assertEqual(self.found(line), [], line)

    def test_private_files_by_name(self):
        for name in (".env", "secrets/x.txt", "content/revenue/ledger.json", "Associates-Earnings-Report.csv",
                     "newegg-agreement.pdf", "w9.pdf", "mail.eml", "yt-token.json", "client_secret_123.json"):
            self.assertTrue(guard.scan_name(name), name)
        self.assertEqual(guard.scan_name("site/affiliates.json"), [])

    STRAY = ("token.pickle", "oauth.json", "tools/yt_creds.json", "cookies.txt", "id_rsa", "id_ed25519.pub", ".netrc",
             ".npmrc", "prod.env", "service-account.json", "yt_token.txt", "youtube.token", "denylist.txt",
             "database/vice.db-journal", "database/vice.db-wal", "backup.sqlite", "database/copy.db")
    WANTED = ("database/vice.db", "content/learn/credits.json", "episodes/gta6-secrets.json", "studio/keycheck.py",
              "docs/cookies.md", "requirements-lock.txt", "robots.txt")

    def test_stray_login_files_by_name(self):
        """Dec 27 (GH-8): names that sign-in tools, editors and SQLite leave behind; binary ones skip the content scan."""
        for name in self.STRAY:
            self.assertTrue(guard.scan_name(name), name)
        for name in self.WANTED:
            self.assertEqual(guard.scan_name(name), [], name)

    def test_stray_login_files_are_git_ignored_and_nothing_tracked_is(self):
        for name in self.STRAY:
            self.assertEqual(_git(["check-ignore", "-q", "--no-index", name], ROOT).returncode, 0, name)
        self.assertEqual(_git(["check-ignore", "-q", "--no-index", "database/vice.db"], ROOT).returncode, 1)
        self.assertEqual(_git(["ls-files", "-ci", "--exclude-standard"], ROOT).stdout, "")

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

    def commit(self, name, text, msg="t", flags=(), **extra):
        (self.repo / name).write_text(text)
        _git(["add", name], self.repo)
        return _git(["commit", "-qm", msg, *flags], self.repo, env=dict(self.env, **extra))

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

    def test_commit_message_is_scanned_before_the_commit_exists(self):
        """Dec 27 (GH-2): messages were never read, so a key quoted in one went public."""
        for secret in (FAKE_GHP, f"YT_REFRESH_TOKEN={FAKE_REFRESH}", f"write to {FAKE_GMAIL}", f"Partner ID: {FAKE_ID}"):
            bad = self.commit("d.md", "fine text\n", msg=f"Fix the upload\n\nran with {secret}")
            self.assertNotEqual(bad.returncode, 0, secret)
            self.assertIn("BLOCKED", bad.stdout + bad.stderr)
            self.assertNotIn(secret, bad.stdout + bad.stderr)
        self.assertNotEqual(_git(["rev-parse", "-q", "--verify", "HEAD"], self.repo).returncode, 0)  # no commit was made
        ok = self.commit("d.md", "fine text\n", msg="ops: publish run 2026-12-27 (2 Shorts, all checks passed)\n\n"
                         "Co-Authored-By: Claude <noreply@anthropic.com>")
        self.assertEqual(ok.returncode, 0, ok.stdout + ok.stderr)

    def test_a_message_that_skipped_the_commit_hook_is_stopped_at_push_and_release(self):
        r = self.commit("e.md", "fine text\n", msg=f"Fix\n\n{FAKE_GHP}", flags=["--no-verify"])
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        p = _git(["push", "-q", "origin", "HEAD:main"], self.repo, env=self.env)
        self.assertNotEqual(p.returncode, 0)
        self.assertEqual(_git(["ls-remote", str(self.remote)], self.tmp).stdout.strip(), "")
        with mock.patch.dict(os.environ, self.env):
            found = guard.commit_range("HEAD", self.repo)  # what studio.release's security step calls
        self.assertEqual(len(found), 1, found)
        self.assertIn("message", found[0])

    def test_taking_a_secret_out_is_never_blocked_by_the_verbose_diff(self):
        f = self.tmp / "MSG"
        f.write_text("Remove the old key\n# ------------------------ >8 ------------------------\n"
                     f"diff --git a/x b/x\n-{FAKE_GHP}\n")
        self.assertEqual(guard.message(f), [])
        f.write_text(f"Remove {FAKE_GHP}\n")
        self.assertEqual(len(guard.message(f)), 1)

    def test_every_hook_is_executable(self):
        """git skips a hook file without the executable bit, silently apart from a hint."""
        listed = _git(["ls-files", "-s", ".githooks"], ROOT).stdout.splitlines()
        self.assertEqual({ln.split("\t")[1]: ln.split()[0] for ln in listed},
                         {f".githooks/{h}": "100755" for h in ("commit-msg", "pre-commit", "pre-push")})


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
