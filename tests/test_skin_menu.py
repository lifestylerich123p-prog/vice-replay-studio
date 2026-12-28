"""Dec 28: one header and menu for every page (studio/skin/menu.py): tabs, search, language, popover menu with a link for old
browsers, icons instead of emoji. Markup from small pages, then the built site, then the browser (tools/skin_checks/menu.js)."""
import html
import json
import re
import unittest

from studio import sitecheck, skin
from studio.skin import icons, menu
from tests.test_skin import SITE, browser_check


class Markup(unittest.TestCase):
    def test_the_current_tab(self):
        for rel, tab in {"guides/index.html": "guides", "guides/gta-6-masks/index.html": "guides", "es/guias/x/index.html": "guides", "map/wildlife/index.html": "map",
                         "guides/gta-6-map-leonida-places/index.html": "map", "es/mapa/fauna/index.html": "map", "es/progreso/index.html": "track",
                         "guides/gta-6-launch-live/index.html": "news", "index.html": None, "about/index.html": None}.items():
            with self.subTest(rel):
                self.assertEqual(menu.current(rel) or None, tab)

    def test_an_emoji_in_front_of_a_heading_becomes_an_icon_and_stays_in_the_words(self):
        doc = menu.headings('<h2 class="cat">\U0001f3ae Tips</h2><h2>Score \U0001f3ae</h2><h2>\U0001f9ff Odd one</h2>')
        self.assertIn(icons.svg("gear"), doc)
        self.assertRegex(re.sub(r"<[^>]+>", "", doc), "\U0001f3ae Tips")
        self.assertIn("<h2>Score \U0001f3ae</h2>", doc)
        self.assertIn("<h2>\U0001f9ff Odd one</h2>", doc)   # no icon for it: left alone

    def test_every_icon_name_is_drawn(self):
        for name in set(menu.ICON.values()) | {x[1] for w in menu.W.values() for x in w["list"]}:
            self.assertIn(name, icons.PATHS)

    def test_the_label_check_knows_the_wrong_address_page_has_two_menus(self):
        label = '<a href="/es/respuestas/">Respuestas rápidas</a>'
        page = lambda body: f'<html lang="en"><body>{body}</body></html>'
        found = lambda body: [x for x in sitecheck.content_problems("/404.html", page(body)) if "Spanish label" in x]
        self.assertTrue(found(label))
        self.assertTrue(found(f'<header class="top">{label}</header>'))
        self.assertFalse(found(f'<header class="top es" lang="es">{label}</header>'))


@unittest.skipUnless((SITE / "skin").is_dir(), "no built site with the look")
class BuiltSite(unittest.TestCase):
    def pages(self):
        for f in SITE.rglob("*.html"):
            doc = f.read_text()
            if "<!--SKIN-->" in doc:
                yield f.relative_to(SITE).as_posix(), doc

    def test_every_page_has_the_header_once_and_no_old_menu(self):
        n = 0
        for rel, doc in self.pages():
            n += 1
            with self.subTest(rel):
                heads = 2 if rel == "404.html" else 1
                self.assertEqual(doc.count('<header class="top'), heads)
                self.assertEqual(len(re.findall(r'id="more(?:-[a-z]+)?"', doc)), heads)
                self.assertEqual(doc.count('id="content"'), 1)
                self.assertNotRegex(doc, r'class="hmenu"|class="nf-nav"')
                self.assertEqual(len(re.findall(r'<a class="brand"', doc)), heads)
                lang = re.search(r'<html lang="([a-z]+)', doc)[1]
                self.assertIn(f'href="/{"es/" if lang == "es" else ""}"', doc.split('class="brand"')[1][:40])
        self.assertGreater(n, 150)

    def test_menu_links_lead_somewhere_in_their_own_language(self):
        for rel, prefix in (("about/index.html", "/"), ("es/noche/index.html", "/es/")):
            head = re.search(r"(?s)<header .*?</header>", (SITE / rel).read_text())[0]
            twin = re.findall(r'<a [^>]*hreflang="[^"]*"[^>]*>', head)
            for tag in re.findall(r"<a [^>]*>", head):
                h = re.search(r'href="([^"]+)"', tag)[1].split("?")[0].split("#")[0]
                if not h or h.startswith("http"):
                    continue
                self.assertTrue((SITE / h.strip("/") / "index.html").exists(), h)
                if tag not in twin and "vrj" not in tag:
                    self.assertEqual(h.startswith("/es/"), prefix == "/es/", h)

    def test_the_pages_that_every_page_used_to_link_are_still_linked(self):
        head = re.search(r"(?s)<header .*?</header>", (SITE / "about/index.html").read_text())[0]
        for h in ("/", "/guides/", "/guides/gta-6-map-leonida-places/", "/progress/", "/night/", "/guides/gta-6-cheats/", "/answers/", "/guides/gta-6-launch-live/", "/gear/", "/guides/gta-6-deals/"):
            self.assertIn(f'href="{h}"', head)

    def test_no_emoji_left_in_front_of_a_heading_we_have_an_icon_for(self):
        for rel, doc in self.pages():
            for t in re.findall(r"<h[23][^>]*>([^<\s]+) ", doc):
                self.assertIsNone(menu.icon_of(html.unescape(t)), f"{rel}: {t}")


    def test_one_tab_is_current(self):
        for rel, now in (("guides/gta-6-gift-guide/index.html", "Gifts"), ("es/guias/regalos-gta-6/index.html", "Regalos"), ("gear/index.html", "Gear"), ("guides/gta-6-masks/index.html", "Guides")):
            tabs = re.search(r'<nav class="tabs".*?</nav>', (SITE / rel).read_text())[0]
            self.assertEqual(re.findall(r'aria-current="[a-z]+">([^<]+)', tabs), [now], rel)

    def test_the_footer_keeps_its_words_and_links_and_becomes_a_list(self):
        old = ('<footer>Press: <a href="mailto:a@b.c">a@b.c</a> · <a href="/contact/">Contact</a> · <a href="/terms/" hreflang="en">Terms</a><br>'
               "Not affiliated. Affiliate links.</footer>")
        new = menu.footer(old)
        self.assertEqual(new.count("<li>"), 2)
        plain = lambda d: re.sub(r"<[^>]+>|·", " ", d).split()
        self.assertEqual(plain(new), plain(old))
        self.assertEqual(re.findall(r"<a [^>]*>", new), re.findall(r"<a [^>]*>", old))
        self.assertEqual(menu.footer(new), new)
        for rel, doc in self.pages():
            for foot in re.findall(r"(?s)<footer.*?</footer>", doc):
                self.assertIn('<ul class="fl">', foot, rel)


class InTheBrowser(unittest.TestCase):
    def test_contrast_themes(self):
        bad = {k: v for k, v in browser_check("contrast", 300).items() if v is not True}
        self.assertFalse(bad, json.dumps(bad, indent=1, ensure_ascii=False))

    def test_menu(self):
        bad = {k: v for k, v in browser_check("menu", 420).items() if v is not True}
        self.assertFalse(bad, json.dumps(bad, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    unittest.main()
