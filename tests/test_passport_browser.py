"""Dec 28: the Leonida Passport in Chromium on the built site (tools/passport_check.js): together with the tracker, the map,
a backup, two tabs, damaged, full or blocked storage, keyboard, sizes and offline. Skips without node, Playwright or a
built site that has the stamps. In parts, so no single run is long."""
import json
import os
import shutil
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SITE = Path(os.environ.get("VICEREPLAY_SITE") or ROOT.parent / "vicereplay-site")


def built():
    """A site built from this version: an older published copy can't be judged by today's check."""
    try:
        return (SITE / "js/vr-passport.js").read_bytes() == (ROOT / "site/assets/vr-passport.js").read_bytes()
    except OSError:
        return False


@unittest.skipUnless(shutil.which("node"), "node not installed")
@unittest.skipUnless(built(), "no built site with these stamps")
class PassportInTheBrowser(unittest.TestCase):
    maxDiff = None  # Dec 28: GitHub cut the message, so its run could not say what was wrong

    def run_part(self, only, at_least):
        r = subprocess.run(["node", str(ROOT / "tools/passport_check.js"), str(SITE), "--only", only],
                           capture_output=True, text=True, timeout=180, cwd=str(ROOT))
        if r.returncode == 3 or "Cannot find module 'playwright'" in r.stderr:
            self.skipTest("playwright/chromium not available: " + r.stderr[:200])
        res = json.loads(r.stdout.strip().splitlines()[-1])
        self.assertGreaterEqual(len(res), at_least)
        bad = {k: v for k, v in res.items() if v is not True}
        self.assertFalse(bad, "\n" + "\n".join(f"{k}: {v}" for k, v in bad.items()))

    def test_sizes(self):
        self.run_part("^sizes", 5)

    def test_with_the_tracker_the_map_and_a_backup(self):
        self.run_part("^(first|a mark|backup|map|back|two|old|chapter|the other)", 9)

    def test_storage_keyboard_motion_and_offline(self):
        self.run_part("^(damaged|storage|keyboard|motion|without|offline)", 9)


if __name__ == "__main__":
    unittest.main()
