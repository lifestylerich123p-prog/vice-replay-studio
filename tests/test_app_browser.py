"""Dec 27 app review (saved progress erased after Back or in a second tab, map links behind filters, saved copies, app bar,
update notice, Continue line): the checks are tools/app_check.js in a real Chromium against the built site, which the
script serves itself. Nothing outside is contacted and nothing is counted.

Skips when node, Playwright's Chromium or the site is missing, or when the site was built from other code (a release tests
the code before it builds the site)."""
import json
import os
import shutil
import subprocess
import unittest
from pathlib import Path

from studio import mapv2, siteapp

ROOT = Path(__file__).resolve().parent.parent
SITE = Path(os.environ.get("VICEREPLAY_SITE") or ROOT.parent / "vicereplay-site")
PARTS = 2


def why_not():
    if not shutil.which("node"):
        return "node is not installed"
    built = {"js/vr-app.js": siteapp.APP_JS, "sw.js": siteapp.sw_js(True)}
    built["js/vr-progress.js"] = (ROOT / "site/assets/vr-progress.js").read_text()
    built["js/vr-map-v2.js"] = mapv2.without_notes((ROOT / "site/assets/vr-map-v2.js").read_text())
    for rel, want in built.items():
        if not (SITE / rel).exists() or (SITE / rel).read_text() != want:
            return f"no site built from this code ({rel}): run tools/site_guides.py"
    try:
        subprocess.run(["node", "-e", "require('playwright').chromium.launch({channel:'chromium'}).then(b=>b.close())"
                        ".catch(()=>process.exit(3))"], check=True, capture_output=True, timeout=90)
    except (subprocess.SubprocessError, OSError):
        return "Playwright's Chromium is not available"
    return ""


class AppInTheBrowser(unittest.TestCase):
    def test_every_check_passes(self):
        why = why_not()
        if why:
            self.skipTest(why)
        runs = [subprocess.Popen(["node", str(ROOT / "tools/app_check.js"), str(SITE), "--part", f"{i}/{PARTS}"],
                                 stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True) for i in range(PARTS)]
        out = [p.communicate(timeout=400) for p in runs]
        res = [json.loads(line) for o, _e in out for line in o.splitlines() if line.startswith("{")]
        self.assertGreaterEqual(len(res), 30, out[0][1][-800:] + out[1][1][-800:])
        for r in res:
            with self.subTest(r["name"]):
                self.assertTrue(r["ok"], r.get("error"))


if __name__ == "__main__":
    unittest.main()
