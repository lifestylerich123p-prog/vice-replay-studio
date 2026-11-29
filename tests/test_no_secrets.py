"""Nov 29 (owner: both GitHub repos are public): no credentials or private account details in tracked files.
Runs with the test suite, which the publishing gate requires before anything goes out."""
import re
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PATTERNS = {
    "Google API key": r"AIza[0-9A-Za-z_-]{35}",
    "OpenAI-style key": r"\bsk-[A-Za-z0-9]{32,}",
    "GitHub token": r"\bgh[pousr]_[A-Za-z0-9]{36}|github_pat_[A-Za-z0-9_]{30,}",
    "Slack token": r"\bxox[baprs]-[A-Za-z0-9-]{10,}",
    "private key": r"-----BEGIN [A-Z ]*PRIVATE KEY-----",
    "OAuth token value": r"\"(refresh_token|access_token|client_secret)\"\s*:\s*\"[^\"]{12,}\"",
    "Google OAuth access token": r"\bya29\.[A-Za-z0-9_-]{20,}",
    "Facebook token": r"\bEAA[A-Za-z0-9]{40,}",
    "US SSN": r"\b\d{3}-\d{2}-\d{4}\b(?=.*\b(SSN|social security)\b)",
}
SKIP = (".wav", ".mp3", ".mp4", ".png", ".jpg", ".jpeg", ".webp", ".gif", ".woff2", ".ttf", ".db", ".onnx", ".pdf", ".zip")


class NoSecretsInRepo(unittest.TestCase):
    def test_tracked_files_have_no_credentials(self):
        files = subprocess.run(["git", "ls-files"], cwd=ROOT, capture_output=True, text=True).stdout.split()
        hits = []
        for f in files:
            if f.endswith(SKIP) or f == "tests/test_no_secrets.py":
                continue
            try:
                text = (ROOT / f).read_text(errors="ignore")
            except (OSError, IsADirectoryError):
                continue
            for name, pat in PATTERNS.items():
                if re.search(pat, text, re.I if name == "US SSN" else 0):
                    hits.append(f"{f}: {name}")
        self.assertEqual(hits, [], "credentials in tracked files (public repo): " + "; ".join(hits))

    def test_private_affiliate_identifiers_stay_out(self):
        # Newegg/Rakuten offer identifiers and Impact account IDs live only in the owner's private Drive record
        out = subprocess.run(["git", "grep", "-n", "-E", r"\b(2142385|8257449|8349608)\b"], cwd=ROOT,
                             capture_output=True, text=True).stdout
        self.assertEqual(out.strip(), "")


if __name__ == "__main__":
    unittest.main()
