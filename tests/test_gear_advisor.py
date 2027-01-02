"""Nov 29 storage + accessory advisor (owner: free finder in the gear section; facts from the console makers only)."""
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
D = json.loads((ROOT / "site" / "gear-advisor.json").read_text())
M = json.loads((ROOT / "site" / "affiliates.json").read_text())["merchants"]


class GearAdvisorData(unittest.TestCase):
    def test_every_console_fact_has_an_official_source(self):
        for p in D["platforms"]:
            if p["id"] == "pc":
                continue
            self.assertTrue(p["src"], p["id"])
            for k in p["src"]:
                name, url = D["sources"][k]
                self.assertRegex(url, r"^https://(www\.playstation\.com|support\.xbox\.com|news\.xbox\.com)/", k)

    def test_size_limit_only_where_published(self):
        lim = {p["id"]: p["max_tb"] for p in D["platforms"]}
        self.assertEqual(lim["ps5"], 8)
        self.assertIsNone(lim["xsx"])  # no maximum on the cited Xbox pages: the calculator names no drive size
        self.assertIsNone(lim["pc"])

    def test_nothing_claims_first_hand_testing(self):
        for c in D["categories"]:
            self.assertFalse(c.get("tested"), c["id"])

    def test_merchants_are_known_and_razer_stays_off(self):
        for c in D["categories"]:
            for m in c["merchants"]:
                self.assertIn(m["merchant"], M)
                if m["merchant"] == "amazon":
                    self.assertTrue(m.get("query"))
        for c in D["categories"]:  # Razer policy: never "official" in Razer link text
            for m in c["merchants"]:
                if m["merchant"] == "razer":
                    self.assertNotRegex(m["label_en"] + m["label_es"], r"(?i)oficial|official")

    def test_no_invented_prices_or_gta6_size(self):
        text = json.dumps(D, ensure_ascii=False)
        self.assertNotRegex(text, r"\$\d")
        self.assertNotRegex(text.lower(), r"gta 6 (is|needs|requires) \d+ ?gb")


class GearMenuTapTargets(unittest.TestCase):
    """Dec 7 live audit: the hand-made /gear/ menu links were 23 px tall on phones. The advisor block the builder
    injects carries the rule that lifts them to 32 px (measured in a phone-size browser on the staging build)."""

    def test_advisor_block_lifts_the_menu_links(self):
        # Read the builder's source, never import it: importing tools/site_guides.py builds the whole site into the
        # sibling site checkout (Dec 7: an import here rebuilt 141 files there during a test run).
        import ast
        src = (ROOT / "tools" / "site_guides.py").read_text()
        fn = next(n for n in ast.parse(src).body if isinstance(n, ast.FunctionDef) and n.name == "advisor_html")
        body = ast.get_source_segment(src, fn)
        self.assertIn("nav[aria-label=Menu]>a{display:inline-flex;align-items:center;min-height:32px}", body)
        self.assertIn("<!--ADVISOR-->\" + style", body)


class StorageCalculator(unittest.TestCase):
    """Jan 1 2027: installed games were counted twice and people with enough room were told to buy a 1 TB drive."""

    CASES = [
        ("two installed games left out: it fits", dict(free=250, game=200), dict(state="enough", left=50)),
        ("two more downloads of 50 GB: 50 GB short", dict(free=250, game=200, n=2, avg=50), dict(state="free", need=50, covered=False)),
        ("exact fit", dict(free=200, game=200), dict(state="enough", left=0)),
        ("reserve turns a fit into a shortage", dict(free=250, game=200, keep=60), dict(state="free", need=10)),
        ("freeing enough means no purchase", dict(free=100, game=200, freeable=100), dict(state="free", covered=True)),
        ("only what's still missing can lead to storage", dict(free=100, game=200, freeable=40), dict(state="buy", need=100, still=60)),
        ("decimals: freeing exactly enough sells nothing", dict(free=45.6, game=61.2, freeable=15.6), dict(state="free", covered=True)),
        ("decimals: 210.3 - 10.1 is 200.2", dict(free=10.1, game=210.3, freeable=200.2), dict(state="free", covered=True)),
        ("decimals: exact fit with a reserve", dict(free=100.6, game=100.2, keep=0.4), dict(state="enough", left=0)),
        ("nothing typed", {}, dict(state="fill")),
        ("no size", dict(free=100), dict(state="fill")),
        ("size 0", dict(free=100, game=0), dict(state="fill")),
        ("count without size", dict(free=10, game=200, n=2), dict(state="pair")),
        ("size without count", dict(free=10, game=200, avg=50), dict(state="pair")),
        ("negative", dict(free=-5, game=200), dict(state="bad")),
        ("negative count", dict(free=10, game=200, n=-2, avg=50), dict(state="bad")),
        ("half a game", dict(free=10, game=200, n=1.5, avg=50), dict(state="bad")),
        ("text", dict(free="x", game=200), dict(state="bad")),
        ("unreal size", dict(free=10, game=10 ** 9), dict(state="bad")),
    ]

    def test_cases(self):
        import shutil
        import subprocess
        if not shutil.which("node"):
            self.skipTest("node is not installed")
        js = "const f=require(process.argv[1]);console.log(JSON.stringify(JSON.parse(process.argv[2]).map(x=>f(x))))"
        out = subprocess.run(["node", "-e", js, str(ROOT / "site/assets/gear-advisor.js"), json.dumps([c[1] for c in self.CASES])],
                             capture_output=True, text=True, check=True, timeout=30)
        for (name, _i, want), got in zip(self.CASES, json.loads(out.stdout)):
            with self.subTest(name):
                self.assertEqual({k: got.get(k) for k in want}, want)


class InTheBrowser(unittest.TestCase):
    """tools/advisor_check.js on the built site. Skips when the site was built from other code (a release tests the code
    before it builds the site) or Playwright's Chromium is missing."""

    def test_calculator_console_choice_and_deals_pages(self):
        import os
        import shutil
        import subprocess
        site = Path(os.environ.get("VICEREPLAY_SITE") or ROOT.parent / "vicereplay-site")
        js = site / "js" / "gear-advisor.js"
        deals = site / "guides" / "gta-6-deals" / "index.html"
        if not shutil.which("node") or not js.exists() or js.read_text() != (ROOT / "site/assets/gear-advisor.js").read_text() \
                or not deals.exists() or "<!--GAMEBOX-->" not in deals.read_text():
            self.skipTest("no node or no site built from this code")
        try:
            subprocess.run(["node", "-e", "require('playwright').chromium.launch().then(b=>b.close()).catch(()=>process.exit(3))"],
                           check=True, capture_output=True, timeout=90)
        except (subprocess.SubprocessError, OSError):
            self.skipTest("Playwright's Chromium is not available")
        run = subprocess.run(["node", str(ROOT / "tools/advisor_check.js"), str(site)], capture_output=True, text=True, timeout=240)
        self.assertEqual(run.returncode, 0, run.stdout[-1500:])


if __name__ == "__main__":
    unittest.main()
