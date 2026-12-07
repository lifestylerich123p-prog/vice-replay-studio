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


if __name__ == "__main__":
    unittest.main()
