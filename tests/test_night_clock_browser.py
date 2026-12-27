"""The night clock in a real browser (Dec 27, 2026): runs tools/night_clock_check.js against the built site, in parts so
each run stays short. Skips without node, Playwright's Chromium or a built site that has /night/."""
import json
import os
import subprocess
import unittest
from pathlib import Path

from studio import nightclock as night
from tests.test_map_v2_browser import chromium_ready, serve

ROOT = Path(__file__).resolve().parent.parent
SITE = Path(os.environ.get("VICEREPLAY_SITE") or ROOT.parent / "vicereplay-site")
PARTS = ("layout en", "layout es", "states,clock,count,peek,found,chapter,storage,elsewhere,tab", "keyboard,readers,motion,hidden,without,offline",
         "picture,links,dots,fast", "bar")


class NightClockInTheBrowser(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if not (SITE / "night" / "index.html").exists():
            raise unittest.SkipTest("no built site with the night clock")
        if not night.enabled():
            raise unittest.SkipTest("the night clock is switched off")
        why = chromium_ready()
        if why:
            raise unittest.SkipTest(why)
        cls.server, cls.base = serve(SITE)

    @classmethod
    def tearDownClass(cls):
        cls.server.kill()

    def test_all_parts(self):
        for part in PARTS:
            with self.subTest(part=part):
                run = subprocess.run(["node", str(ROOT / "tools/night_clock_check.js"), "--base", self.base, "--only", part],
                                     capture_output=True, text=True, timeout=240)
                self.assertTrue(run.stdout, run.stderr[-800:])
                r = json.loads(run.stdout)
                self.assertTrue(r["checks"], "no check ran")
                self.assertEqual([(c["name"], c["error"]) for c in r["checks"] if not c["ok"]], [])


if __name__ == "__main__":
    unittest.main()
