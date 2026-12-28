"""Dec 28: all parts of the look together (docs/SKIN.md): one design on every kind of page, every dressed page fits its window
and stands still, and the channel links keep their full address. Browser part: tools/skin_checks/joined.js."""
import json
import re
import unittest

from studio import skin
from studio.skin import menu
from tests.test_skin import SITE, browser_check


class Joined(unittest.TestCase):
    def test_every_part_is_on(self):
        cfg = json.loads(skin.CONFIG.read_text(encoding="utf-8"))
        self.assertTrue(cfg["enabled"])
        self.assertEqual([p for p in skin.PARTS if not cfg["parts"].get(p)], [], "a part is off: say why in config/skin.json and change this test")

    def test_the_menu_keeps_the_page_s_own_channel_address(self):
        class Ctx:
            gifts, page = False, staticmethod(lambda rel: "<html>")
        old = '<html><head></head><body><nav><a class="brand" href="/">VICE</a><a href="https://www.youtube.com/@x?sub_confirmation=1">YouTube</a></nav>\n<main><h1>A</h1></main></body></html>'
        self.assertEqual(re.findall(r'href="(https://www\.youtube[^"]*)"', menu.apply(old, "about/index.html", "en", Ctx())), ["https://www.youtube.com/@x?sub_confirmation=1"])

    @unittest.skipUnless((SITE / "skin").is_dir(), "no built site with the look")
    def test_lists_open_with_search_and_topics(self):
        for rel in ("guides/index.html", "es/guias/index.html"):
            doc = (SITE / rel).read_text(encoding="utf-8")
            at = [doc.index(x) for x in ("</h1>", '<div class="search">', 'id="vs-out"', 'id="qe"', '<nav class="chips"', '<p class="lede">', '<h2 class="cat"')]
            self.assertEqual(at, sorted(at), rel)

    def test_in_the_browser(self):
        bad = {k: v for k, v in browser_check("joined", 420).items() if v is not True}
        self.assertFalse(bad, json.dumps(bad, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    unittest.main()
