"""The press and focus look, the page cross-fade and the font stand-ins in a real browser (Dec 28, 2026):
tools/look_check.js and tools/speed_check.js on the built site, in parts so each run stays short. The cross-fade is
checked although it is switched off. Skips without node, Playwright's Chromium or a built site that has the look."""
import json
import os
import subprocess
import unittest
from pathlib import Path

from studio import look
from tests.test_map_v2_browser import chromium_ready, serve

ROOT = Path(__file__).resolve().parent.parent
SITE = Path(os.environ.get("VICEREPLAY_SITE") or ROOT.parent / "vicereplay-site")


@unittest.skipUnless((SITE / "index.html").exists() and "vr-look" in (SITE / "index.html").read_text(), "no built site with the look")
class LookInTheBrowser(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        why = chromium_ready()
        if why:
            raise unittest.SkipTest(why)
        cls.server, cls.base = serve(SITE)

    @classmethod
    def tearDownClass(cls):
        cls.server.kill()

    def check(self, part, style):
        run = subprocess.run(["node", str(ROOT / "tools/look_check.js"), "--base", self.base, "--only", part, "--style", style],
                             capture_output=True, text=True, timeout=240)
        self.assertTrue(run.stdout, run.stderr[-800:])
        checks = json.loads(run.stdout)["checks"]
        self.assertTrue(checks, "no check ran")
        self.assertEqual([(c["name"], c["error"]) for c in checks if not c["ok"]], [])

    def test_press(self):
        self.check("press", look.PRESS)

    def test_focus_and_tap(self):
        self.check("focus,tap", look.PRESS)

    def test_cross_fade(self):
        self.check("fade", look.PRESS + look.FADE)

    def speed(self, *args):
        run = subprocess.run(["node", str(ROOT / "tools/speed_check.js"), *args, "--site", str(SITE), "--json"], capture_output=True, text=True, timeout=240)
        self.assertEqual(run.returncode, 0, run.stderr[-800:])
        return json.loads(run.stdout)

    def test_the_stand_ins_are_as_wide_as_the_real_fonts(self):
        css = (ROOT / "site/assets/fonts/fonts.css").read_text()
        for row, face in zip(self.speed("faces"), ("Anton Fallback';font-style:normal;font-weight:400", *(f"Montserrat Fallback';font-style:normal;font-weight:{w}" for w in (500, 700, 800)))):
            has = float(css.split(face)[1].split("size-adjust:")[1].split("%")[0])
            self.assertAlmostEqual(has, float(row["size-adjust"][:-1]), delta=1.5, msg=f"{face}: run tools/speed_check.js faces again")

    def test_the_page_does_not_jump_while_it_loads(self):
        rows = self.speed("shift", "--runs", "1", "--only", "desktop")
        self.assertEqual(len(rows), 12)
        self.assertEqual([r for r in rows if r["shift"] >= .05], [])


if __name__ == "__main__":
    unittest.main()
