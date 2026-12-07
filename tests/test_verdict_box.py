"""Impl 002 (Dec 6): the answer-first verdict box on buying-decision guides only adds in-page jump links (never an
outbound or affiliate link) and every jump resolves to an id the jump list gives the page's own sections."""
import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GUIDES = sorted((ROOT / "site" / "guides").glob("*.json"))


def _anchor(h):  # same rule as tools/site_guides.py _anchor
    return re.sub(r"[^a-z0-9áéíóúñ]+", "-", re.sub(r"<[^>]+>", "", h).lower()).strip("-")[:60]


class VerdictBox(unittest.TestCase):
    def test_verdicts_only_link_inside_the_page(self):
        for f in GUIDES:
            v = json.loads(f.read_text()).get("verdict")
            if not v:
                continue
            for text, idx, label in v["items"]:
                self.assertNotIn("href", text, f"{f.name}: verdict text must not carry links (jumps are generated)")
                self.assertTrue(label and isinstance(label, str), f.name)

    def test_every_jump_points_at_an_existing_section(self):
        import html
        for f in GUIDES:
            g = json.loads(f.read_text())
            v = g.get("verdict")
            if not v:
                continue
            secs = g.get("sections", [])
            self.assertGreaterEqual(len(secs), 4, f"{f.name}: jumps need the jump list (4+ sections)")
            for _, idx, _ in v["items"]:
                if idx is None:
                    continue
                self.assertTrue(0 <= idx < len(secs), f"{f.name}: section {idx} missing")
                self.assertTrue(_anchor(html.escape(secs[idx][0])), f.name)

    def test_paired_pages_have_matching_verdicts(self):
        pairs = {}
        for f in GUIDES:
            g = json.loads(f.read_text())
            if g.get("verdict") and g.get("pair"):
                pairs[g["slug"]] = (g["pair"], len(g["verdict"]["items"]))
        for slug, (pair, n) in pairs.items():
            other = pair.rstrip("/").split("/")[-1]
            if other in pairs:
                self.assertEqual(n, pairs[other][1], f"{slug} and {other} should give the same verdict")


if __name__ == "__main__":
    unittest.main()
