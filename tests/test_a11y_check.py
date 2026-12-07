"""Dec 7 growth phase, G1e (docs/proposals/a11y-check-RECEIPT.md): tools/a11y_check.js, the free local axe-core scan.

Fast checks: the scan can never count as a visit or request a /v/ path, it covers the WCAG 2.2 AA tags, and a missing
axe-core is reported as "not run" (exit 2), never as a pass. The real scan needs axe-core installed outside the repo
(npm install --no-save --prefix ~/.cache/vice-replay/a11y axe-core@4.14.1) and is run by hand on a local build."""
import json
import os
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TOOL = ROOT / "tools" / "a11y_check.js"
SRC = TOOL.read_text()


class A11yCheckSafety(unittest.TestCase):
    def test_test_runs_never_count(self):
        self.assertIn("localStorage.setItem('vr-no-count', '1')", SRC)
        self.assertIn("ctx.route(/cloudflareinsights|\\/e\\/[a-z-]+\\//, r => r.abort())", SRC)
        self.assertIn("ctx.route(u => u.pathname.startsWith('/v/'), r => { problems.push(", SRC)

    def test_wcag22_aa_rules(self):
        for tag in ("wcag2a", "wcag2aa", "wcag21a", "wcag21aa", "wcag22aa"):
            self.assertIn(f"'{tag}'", SRC)

    def test_map_states_and_both_languages(self):
        for page in ("'/es/'", "MAP.es", "'/es/progreso/'", "'/es/equipo/'", "'layers-open'", "'popup-open'"):
            self.assertIn(page, SRC)

    def test_nothing_installed_in_the_repo(self):
        self.assertFalse((ROOT / "node_modules" / "axe-core").exists())
        self.assertNotIn("axe-core", (ROOT / "package.json").read_text() if (ROOT / "package.json").exists() else "")

    @unittest.skipUnless(shutil.which("node"), "node is not installed")
    def test_missing_axe_is_not_a_pass(self):
        with tempfile.TemporaryDirectory() as home, tempfile.TemporaryDirectory() as out:
            env = {k: v for k, v in os.environ.items() if k not in ("AXE_CORE", "NODE_PATH")}
            env["HOME"] = home
            r = subprocess.run(["node", str(TOOL), "--base", "http://127.0.0.1:9", "--out", out, "--axe", home + "/none"],
                               capture_output=True, text=True, timeout=60, env=env, cwd=home)
            self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
            self.assertIn("NOT run", r.stderr)
            self.assertEqual(json.loads(Path(out, "result.json").read_text())["ran"], False)


if __name__ == "__main__":
    unittest.main()
