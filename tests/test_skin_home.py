"""Dec 28: the home pages in the new look (studio/skin/home.py): nothing of the page without the look is lost, the hours of
Leonida After Dark are those of site/night.json, one high-priority picture, the markup the menu part needs is still there."""
import html
import json
import os
import re
import subprocess
import unittest
from collections import Counter
from pathlib import Path

from studio import skin
from studio.skin import home
from tests.test_skin import SITE, browser_check

ROOT = Path(__file__).resolve().parents[1]
NIGHT = json.loads((ROOT / "site/night.json").read_text())["secrets"]
ON = json.loads(skin.CONFIG.read_text())["parts"]
built = unittest.skipUnless((SITE / "skin").is_dir() and ON["home"], "no built site with the home part")
PAGES = (("index.html", "en"), ("es/index.html", "es"))


def plain(doc):
    """The words a visitor reads in <main>, in small letters without signs, counted."""
    doc = re.sub(r"(?s)<script.*?</script>|<style.*?</style>|<svg.*?</svg>|<noscript>|</noscript>", " ", doc[doc.index("<main"):doc.index("</main>")])
    return Counter(re.sub(r"[^\w]+", " ", html.unescape(re.sub(r"<[^>]+>", " ", doc))).lower().split())


def top(doc):
    """The words of the header: the menu part moves the logo and the old menu there."""
    return plain("<main" + doc[doc.index("<body"):doc.index("<main")] + "</main>")


def links(doc):
    return {html.unescape(a) for a in re.findall(r'<a [^>]*?href="([^"]+)"', doc)}


class Hours(unittest.TestCase):
    def test_plate_and_line_beside_it_are_the_words_of_the_list(self):
        for s in NIGHT:
            for lang in ("en", "es"):
                plate, note = home.hours(s[lang]["hours"], lang)
                self.assertTrue(plate)
                self.assertEqual(sorted(re.findall(r"\w+", f"{plate} {note}")), sorted(re.findall(r"\w+", s[lang]["hours"])))
                self.assertRegex(plate, r"\d|noon|night|medianoche|atardecer", "the plate shows the time")

    def test_every_secret_is_listed_once_with_its_place(self):
        for lang in ("en", "es"):
            got = home.tonight(lang)
            self.assertEqual(got.count("<li>"), len(NIGHT))
            for s in NIGHT:
                self.assertIn(f'<b>{html.escape(s[lang]["t"], quote=False)}</b><small>{html.escape(s[lang]["at"], quote=False)}', got)

    def rows(self, doc, lang):
        """Each secret of the list with ITS hours, place and page: a list shifted by one row has every word, too."""
        words = lambda s: sorted(re.findall(r"\w+", re.sub(r"<[^>]+>", " ", html.unescape(s)).lower()))
        got = re.findall(r'(?s)<li><a href="([^"]+)"><span class="pl">(.*?)</span><b>(.*?)</b><small>(.*?)</small></a></li>', re.search(r'(?s)<ul class="hrs">.*?</ul>', doc)[0])
        self.assertEqual([html.unescape(name) for _, _, name, _ in got], [s[lang]["t"] for s in NIGHT])
        for s, (href, plate, name, small) in zip(NIGHT, got):
            w = s[lang]
            place, _, note = small.partition("<span>")
            self.assertEqual((html.unescape(place), html.unescape(plate)), (w["at"], home.hours(w["hours"], lang)[0]), name)
            self.assertEqual(words(plate + " " + note), words(f'{w["hours"]} {home.CHAPTER[lang] if s["ch"] else ""} {s["ch"] or ""}'), name)
            self.assertIn(href, [w["guide"] or w["map"] or {"en": "/night/", "es": "/es/noche/"}[lang]], name)

    def test_every_row_has_its_own_hours_place_and_page(self):
        for lang in ("en", "es"):
            self.rows(home.tonight(lang), lang)

    @built
    def test_every_row_on_the_built_pages_too(self):
        for rel, lang in PAGES:
            self.rows((SITE / rel).read_text(), lang)

    def test_a_page_of_another_shape_stops_the_build(self):
        ctx = type("C", (), {"on": ["cards"], "note": lambda *a: None})()
        with self.assertRaisesRegex(ValueError, "index.html: no "):
            home.apply('<body><main class="wrap"><h1>x</h1></main></body>', "index.html", "en", ctx)
        self.assertEqual(home.apply("<body>", "guides/index.html", "en", ctx), "<body>")


@built
class BuiltHome(unittest.TestCase):
    def test_every_word_and_link_of_the_page_without_the_look_is_there(self):
        was = skin.before(SITE, "index.html") or self.skipTest("the site was built somewhere else")
        now = (SITE / "index.html").read_text()
        self.assertFalse(links(was) - links(now))
        self.assertFalse(plain(was) - plain(now) - top(now))

    def test_every_word_and_link_of_the_live_page_is_there(self):
        """The committed site: before the first release with the look this is the old page, afterwards the last release."""
        for rel, _ in PAGES:
            r = subprocess.run(["git", "-C", str(SITE), "show", f"HEAD:{rel}"], capture_output=True, text=True)
            if r.returncode or "<!--SKIN-->" in r.stdout:
                continue
            now = (SITE / rel).read_text()
            for what in (r"<title>.*?</title>", r'<meta name="description" content="[^"]*"', r"(?s)<script type=\"application/ld\+json\">.*?</script>"):
                self.assertEqual(re.findall(what, now), re.findall(what, r.stdout), rel)
            self.assertFalse({a for a in links(r.stdout) - links(now) if not a.startswith("/js/")}, rel)
            self.assertFalse(plain(r.stdout) - plain(now) - top(now), rel)

    def test_one_high_priority_picture_and_the_hooks_for_the_menu(self):
        for rel, lang in PAGES:
            doc = (SITE / rel).read_text()
            self.assertEqual(doc.count('fetchpriority="high"'), 1, rel)
            self.assertEqual(len(re.findall(r"<h1[ >]", doc)), 1, rel)
            self.assertEqual(doc.count('class="hrs"'), 1, rel)
            self.assertIn("Illustration" if lang == "en" else "Ilustración", doc)
            for tag in re.findall(r'<img [^>]*src="/img/g/[^>]*>', doc):
                self.assertIn('alt=""', tag)
        if not ON["menu"]:
            en = (SITE / "index.html").read_text()
            self.assertIn('<nav class="hmenu"', en)
            self.assertIn('<div class="brand">VICE <b>REPLAY</b></div>', en)

    def test_the_spanish_gift_box_stands_right_after_the_first_links(self):
        doc = (SITE / "es/index.html").read_text()
        if "<!--XMAS-->" not in doc:
            self.skipTest("no gift line this season")
        at = [doc.index(x) for x in ("<main", 'id="vs"', 'class="hact"', 'class="hmore"', "<!--XMAS-->", '<p class="lede">', "Lo más buscado")]
        self.assertEqual(at, sorted(at))
        self.assertRegex(doc, r'(?s)<ul class="hmore">(?:(?!</ul>).)*</ul><!--XMAS--><p class="box"')

    def test_the_affiliate_line_stands_above_the_first_affiliate_link(self):
        doc = (SITE / "index.html").read_text()
        self.assertLess(doc.index("Amazon Associate"), doc.index("amazon.com/"))


@unittest.skipUnless(ON["home"], "the home part is off")
class InTheBrowser(unittest.TestCase):
    def test_both_languages_at_every_width(self):
        bad = {k: v for k, v in browser_check("home").items() if v is not True}
        self.assertFalse(bad, json.dumps(bad, indent=1))


if __name__ == "__main__":
    unittest.main()
