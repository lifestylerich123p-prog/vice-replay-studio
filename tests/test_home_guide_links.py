"""Impl 002.2 (owner Dec 6: "Add the relevant homepage link to the PS5 Pro guide"): the homepage's guide list gets one
internal text link to the PS5 Pro guide, right after the storage guide, exactly once on every build, and never an
outbound or affiliate link."""
import ast
import html
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = (ROOT / "tools" / "site_guides.py").read_text()


def _load():
    """HOME_GUIDE_LINKS + home_guide_links from tools/site_guides.py WITHOUT running it (importing it builds the site)."""
    want = {"HOME_GUIDE_LINKS", "home_guide_links"}
    body = [n for n in ast.parse(SRC).body
            if (isinstance(n, ast.Assign) and getattr(n.targets[0], "id", None) in want)
            or (isinstance(n, ast.FunctionDef) and n.name in want)]
    ns = {"_re": re, "html": html}
    exec(compile(ast.Module(body=body, type_ignores=[]), "site_guides.py", "exec"), ns)
    return ns


HOME = """<main><h1>x</h1><section class="group"><h2>GTA 6 guides</h2><p>Quick, sourced guides.</p><ul class="links">
    <li><a class="item" href="/guides/gta-6-cheats/">GTA 6 cheat codes: what's real?<span aria-hidden="true">→</span></a></li>
    <li><a class="item" href="/guides/gta-6-storage/">GTA 6 storage full? Free fixes first<span aria-hidden="true">→</span></a></li>
    <li><a class="item" href="/guides/gta-6-patch-notes/">GTA 6 patch notes<span aria-hidden="true">→</span></a></li>
    <li><a class="item" href="/guides/">All guides<span aria-hidden="true">→</span></a></li>
  </ul></section><section class="group" id="deals"><h2>🎮 GTA 6 gear on Amazon</h2></section></main>"""


class HomeGuideLinks(unittest.TestCase):
    ns = _load()

    def test_links_are_internal_only(self):
        for href, label, after in self.ns["HOME_GUIDE_LINKS"]:
            # internal pages only (Dec 21: /answers/ joined the guide pages); never another site
            self.assertTrue(re.match(r"/[a-z]", href) and after.startswith("/guides/"), href)
            self.assertNotIn("amazon", href + label)
        self.assertIn("/guides/gta-6-ps5-pro-worth-it/", [h for h, *_ in self.ns["HOME_GUIDE_LINKS"]])

    def test_pro_link_goes_right_after_storage_once(self):
        out = self.ns["home_guide_links"](HOME)
        self.assertEqual(out.count('href="/guides/gta-6-ps5-pro-worth-it/"'), 1)
        hrefs = re.findall(r'<li><a class="item" href="([^"]+)"', out)
        self.assertEqual(hrefs[hrefs.index("/guides/gta-6-storage/") + 1], "/guides/gta-6-ps5-pro-worth-it/")
        self.assertEqual(self.ns["home_guide_links"](out), out)  # idempotent across daily builds
        # nothing outside the guide list changes, and no outbound / sponsored link is added
        ask = re.compile(r'<li><a class="item" href="/answers/">[^<]*<span aria-hidden="true">→</span></a></li>\n    ')
        self.assertEqual(ask.sub("", out, count=1).replace(
            '\n    <li><a class="item" href="/guides/gta-6-ps5-pro-worth-it/">Is the PS5 Pro worth it '
            'for GTA 6?<span aria-hidden="true">→</span></a></li>', ""), HOME)
        self.assertEqual(out.count("http"), HOME.count("http"))
        self.assertEqual(out.count("sponsored"), HOME.count("sponsored"))

    def test_without_storage_it_goes_before_all_guides(self):
        home = HOME.replace('    <li><a class="item" href="/guides/gta-6-storage/">GTA 6 storage full? Free fixes first'
                            '<span aria-hidden="true">→</span></a></li>\n', "")
        hrefs = re.findall(r'<li><a class="item" href="([^"]+)"', self.ns["home_guide_links"](home))
        self.assertEqual(hrefs[-3:], ["/guides/gta-6-ps5-pro-worth-it/", "/answers/", "/guides/"])

    def test_answers_link_goes_after_characters(self):
        home = HOME.replace('    <li><a class="item" href="/guides/">', '    <li><a class="item" href="/guides/gta-6-characters/">'
                            'GTA 6 characters<span aria-hidden="true">→</span></a></li>\n    <li><a class="item" href="/guides/">')
        hrefs = re.findall(r'<li><a class="item" href="([^"]+)"', self.ns["home_guide_links"](home))
        self.assertEqual(hrefs[hrefs.index("/guides/gta-6-characters/") + 1], "/answers/")
        self.assertEqual(hrefs.count("/answers/"), 1)

    def test_no_guide_section_no_change(self):
        doc = "<main><h1>x</h1></main>"
        self.assertEqual(self.ns["home_guide_links"](doc), doc)

    def test_refresh_home_calls_it(self):
        fn = next(n for n in ast.parse(SRC).body if isinstance(n, ast.FunctionDef) and n.name == "refresh_home")
        self.assertIn("home_guide_links(doc2)", ast.get_source_segment(SRC, fn))


if __name__ == "__main__":
    unittest.main()
