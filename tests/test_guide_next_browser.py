"""Dec 27: the "Found it? Next one" block in Chromium on the built site (tools/guide_next_check.js): shared progress with
the map and tracker, unreadable or blocked storage, two tabs, no script, keyboard, sizes and offline. Skips without node,
Playwright or a built site that has the block. In parts, so no single run is long."""
import json
import os
import shutil
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SITE = Path(os.environ.get("VICEREPLAY_SITE") or ROOT.parent / "vicereplay-site")


@unittest.skipUnless(shutil.which("node"), "node not installed")
@unittest.skipUnless((SITE / "js/vr-next.js").exists(), "no built site with the block")
class GuideNextInTheBrowser(unittest.TestCase):
    def run_part(self, only, at_least):
        r = subprocess.run(["node", str(ROOT / "tools/guide_next_check.js"), str(SITE), "--only", only],
                           capture_output=True, text=True, timeout=180, cwd=str(ROOT))
        if r.returncode == 3 or "Cannot find module 'playwright'" in r.stderr:
            self.skipTest("playwright/chromium not available: " + r.stderr[:200])
        res = json.loads(r.stdout.strip().splitlines()[-1])
        self.assertGreaterEqual(len(res), at_least)
        self.assertEqual({k: v for k, v in res.items() if v is not True}, {})

    def test_saved_progress(self):
        self.run_part("one progress|unreadable|breaks|storage|two tabs|two tools|chapter|one spot", 17)

    def test_without_script_list_or_network_and_by_keyboard(self):
        self.run_part("spot list|JavaScript|script missing|keyboard|count my|offline", 7)

    def test_sizes(self):
        self.run_part("^sizes", 3)


if __name__ == "__main__":
    unittest.main()
