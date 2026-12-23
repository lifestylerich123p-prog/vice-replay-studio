"""Impl 002 (Dec 6): the answer-first verdict box on buying-decision guides only adds in-page jump links (never an
outbound or affiliate link) and every jump resolves to an id the jump list gives the page's own sections."""
import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GUIDES = sorted((ROOT / "site" / "guides").glob("*.json"))


def _site_def(name, **ns):
    """A function from tools/site_guides.py WITHOUT running the file (importing it builds the whole site)."""
    import ast
    src = (ROOT / "tools" / "site_guides.py").read_text()
    node = next(n for n in ast.parse(src).body if isinstance(n, ast.FunctionDef) and n.name == name)
    exec(ast.get_source_segment(src, node), ns)
    return ns[name]


# Dec 23 (upgrade scan round 2 SEO-3): the real rule, not a copy that could drift from it
_anchor = _site_def("_anchor", _re=re, html=__import__("html"))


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


class HeadingIds(unittest.TestCase):
    """Dec 23 (upgrade scan round 2 SEO-3): heading ids came from the escaped text ("dexter-x27-s-apartment",
    "...-quot-4k-quot"); they now come from the text, and the one hand-written jump link follows the new id."""
    def test_ids_from_text_not_entities(self):
        self.assertEqual(_anchor("Dexter&#x27;s apartment"), "dexter-s-apartment")
        self.assertEqual(_anchor("Native vs upscaled: what &quot;4K&quot; means here"), "native-vs-upscaled-what-4k-means-here")
        self.assertEqual(_anchor("Tips &amp; <b>tricks</b>"), "tips-tricks")
        self.assertEqual(_anchor("Resolución nativa o escalada: ¿qué significa &quot;4K&quot;?"),
                         "resolución-nativa-o-escalada-qué-significa-4k")
        self.assertEqual(_anchor("A &lt;b&gt; tag"), "a-b-tag")  # tags stripped before entities are decoded

    def test_no_hand_written_jump_link_uses_an_entity_slug(self):
        src = (ROOT / "tools" / "site_guides.py").read_text()
        self.assertEqual(re.findall(r'href="#[^"]*-(?:x27|quot|amp)(?:-[^"]*)?"', src), [])

    def test_ps5_pro_jump_link_matches_its_heading(self):
        import html
        g = json.loads((ROOT / "site" / "guides" / "gta-6-ps5-pro-worth-it.json").read_text())
        head = next(h for h, _ in g["sections"] if h.startswith("Keeping your PS5?"))
        src = (ROOT / "tools" / "site_guides.py").read_text()
        self.assertIn(f'href="#{_anchor(html.escape(head))}"', src)


if __name__ == "__main__":
    unittest.main()
