"""Dec 1: the PS5 SSD label in tools/site_guides.py STORAGE changed (SN850P -> 990 PRO) without its Spanish pair, so
every Spanish gear box showed the English product name. Every label the gear boxes print must have a Spanish version."""
import ast
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def literals(names):
    """Read list literals from tools/site_guides.py WITHOUT running it (importing it builds the whole site)."""
    tree = ast.parse((ROOT / "tools" / "site_guides.py").read_text())
    out = {}
    for node in tree.body:
        if isinstance(node, ast.Assign) and len(node.targets) == 1 and getattr(node.targets[0], "id", None) in names:
            out[node.targets[0].id] = ast.literal_eval(node.value)
    return out


class SpanishGearLabels(unittest.TestCase):
    def test_every_gearbox_label_has_a_spanish_pair(self):
        lit = literals({"STORAGE", "GAME", "GEAR", "ES_GEAR"})
        self.assertEqual(set(lit), {"STORAGE", "GAME", "GEAR", "ES_GEAR"}, "a label list is no longer a plain literal")
        es = {en for en, _ in lit["ES_GEAR"]}
        labels = [label for k in ("STORAGE", "GAME", "GEAR") for label, _ in lit[k]]
        missing = [label for label in labels if label not in es]
        self.assertEqual(missing, [], f"add these to ES_GEAR in tools/site_guides.py: {missing}")


class FeedPerLanguage(unittest.TestCase):
    """Dec 23 (upgrade scan round 2 SEO-2): all 42 Spanish pages advertised the English /feed.xml. page() (run from its
    source with stubbed helpers, into a temp dir) now gives each language its own feed and title."""
    def render(self, path, lang):
        import html
        import json
        import os
        import re
        import shutil
        import tempfile
        src = (ROOT / "tools" / "site_guides.py").read_text()
        tree = ast.parse(src)
        code = [ast.get_source_segment(src, n) for n in tree.body
                if (isinstance(n, ast.FunctionDef) and n.name in ("page", "menu_es"))
                or (isinstance(n, ast.Assign) and getattr(n.targets[0], "id", None) in ("FEEDS", "FOOT_ES"))]
        site = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, site, True)  # Dec 23 (round 2 review): the temp site was left in /tmp on every run
        ns = {"html": html, "json": json, "os": os, "_re": re, "SITE": site, "DOMAIN": "https://vicereplay.com",
              "ALT": {}, "SEASON_NAV": {"en": "", "es": ""}, "YT": "https://yt.test/en", "YT_ES": "https://yt.test/es",
              "CSS": "", "CF_LOADER": "", "SOURCES_EN": "<h2>Sources</h2>", "SOURCES_ES": "<h2>Fuentes</h2>", "light_maps": lambda b: b, "disclose_first": lambda b, lang="en": b,
              "today_et": lambda: "2026-12-23", "tag_title": lambda t: t, "tag_desc": lambda d, n=158: d,
              "tag_amazon": lambda d: d}
        exec("\n\n".join(code), ns)
        ns["page"](path, "T", "D", "<h1>x</h1>", lang=lang)
        return Path(site, path, "index.html").read_text()

    def test_spanish_pages_point_to_the_spanish_feed(self):
        es = self.render("es/guias/x/", "es")
        self.assertIn('<link rel="alternate" type="application/rss+xml" title="Vice Replay en español: guías de GTA 6" '
                      'href="/es/feed.xml">', es)
        self.assertNotIn('href="/feed.xml"', es)
        en = self.render("guides/x/", "en")
        self.assertIn('<link rel="alternate" type="application/rss+xml" title="Vice Replay: GTA 6 news and guides" '
                      'href="/feed.xml">', en)
        self.assertNotIn("/es/feed.xml", en)

    def test_feeds_are_written_with_the_same_titles(self):
        src = (ROOT / "tools" / "site_guides.py").read_text()
        self.assertIn('"feed.xml", FEEDS["en"][1]', src)
        self.assertIn('"es/feed.xml", FEEDS["es"][1]', src)


if __name__ == "__main__":
    unittest.main()
