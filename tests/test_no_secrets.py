"""Nov 29 (owner: both GitHub repos are public): no credentials or private account details in tracked files.
Runs with the test suite, which the publishing gate requires before anything goes out."""
import hashlib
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
        # Newegg/Rakuten offer and Impact account identifiers live only in the owner's private Drive record. The test
        # holds only their SHA-256 hashes (Nov 29 incident: an earlier version of this test contained the IDs).
        private = {"20e62691e05900c5aebd90a19856a1dc6fe2041115dd372468f2967ff49f41ba", "5aab8e3d6fbc193c0fdd08db3402ed1498cdfba639fbbe24899986a3198f8052", "e64a0c7195dd9a1133da48490142a4e3d1a4048e3122147f9cbd7b1d22da9777"}
        out = subprocess.run(["git", "grep", "-h", "-o", "-E", r"\b[0-9]{7}\b"], cwd=ROOT, capture_output=True, text=True).stdout
        found = {n for n in set(out.split()) if hashlib.sha256(n.encode()).hexdigest() in private}
        self.assertEqual(found, set(), "private affiliate/account identifiers in tracked files")

if __name__ == "__main__":
    unittest.main()
