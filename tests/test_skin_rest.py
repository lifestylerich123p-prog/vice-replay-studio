"""Dec 28: the look of map categories, answers, help, night clock, about and legal pages, /links/ and 404 (studio/skin/rest.py)."""
import html
import json
import re
import unittest

from studio import skin
from studio.skin import rest
from tests.test_skin import ROOT, SITE, browser_check

SPOT = ('<li id="a" data-status="X"><b>14. UFO</b> <small class="vrcat-where">· Port</small><br>Go at night.<br><small class="vrst">Official</small><br>'
        '<a href="/m/#a">📍 Show on the map</a> · <a href="https://youtu.be/x">▶ Short</a> <small class="vrcat-src">Sources: A, B</small></li>')
CAT = f'<h1>Wild <span>on the map</span></h1><p class="lede">x</p><h2>All</h2><ul class="list vrcat-list">{SPOT}</ul>'


def text(s):
    return " ".join(html.unescape(re.sub(r"(?s)<style.*?</style>|<[^>]+>", " ", s)).split())


class Notes:
    def note(self, *a):
        raise AssertionError(a)

    def art(self, slug):
        return {}


class Markup(unittest.TestCase):
    def test_which_pages(self):
        for rel, g in {"map/places/index.html": "cat", "es/mapa/fauna/index.html": "cat", "map/index.html": "", "help/pc-games/index.html": "help", "es/ayuda/index.html": "help",
                       "404.html": "lost", "gear/index.html": "", "es/equipo/index.html": "", "index.html": "", "guides/index.html": "", "guides/gta-6-masks/index.html": "",
                       "guides/gta-6-launch-live/index.html": "news", "progress/index.html": ""}.items():
            with self.subTest(rel):
                self.assertEqual(rest.group(rel), g)

    def test_a_place_keeps_its_number_words_and_links(self):
        out = rest.cat(CAT, "map/wildlife/index.html", "en", Notes())
        self.assertIn('<span class="mpin">14<span class="em">.</span></span>', out)
        self.assertEqual(re.findall(r'href="([^"]+)"', out), re.findall(r'href="([^"]+)"', CAT))
        self.assertEqual(sorted(re.findall(r"\w+", text(out))), sorted(re.findall(r"\w+", text(CAT) + " Illustration")))
        self.assertEqual(out.count("<li"), out.count("</li>"))
        self.assertEqual(out.count("<span"), out.count("</span>"))

    def test_changed_markup_stops_the_build(self):
        for fn, rel in ((rest.cat, "map/places/index.html"), (rest.ask, "answers/index.html"), (rest.help_, "help/ps5-fixes/index.html")):
            with self.subTest(rel), self.assertRaisesRegex(ValueError, re.escape(rel)):
                fn("<p>Something else</p>", rel, "en", Notes())

    def test_the_drawings_exist(self):
        folder = ROOT / "site/assets/art-guides"
        for name in {a for a, _ in rest.CATS.values()} | set(rest.HELP.values()) | {"faq"}:
            for end in ("480.avif", "960.avif", "480.webp"):
                self.assertTrue((folder / f"{name}-{end}").exists(), f"{name}-{end}")


@unittest.skipUnless((SITE / "skin").is_dir(), "no built site with the look")
class BuiltSite(unittest.TestCase):
    def pages(self, *groups):
        for f in SITE.rglob("*.html"):
            rel = f.relative_to(SITE).as_posix()
            if rest.group(rel) in groups:
                yield rel, f.read_text()

    def test_every_page_has_its_class_and_at_most_one_picture_first(self):
        n = 0
        for rel, doc in self.pages(*(g for g, _ in rest.GROUPS)):
            if "<!--SKIN-->" not in doc:
                continue
            n += 1
            self.assertRegex(doc, rf'<body class="[^"]*\br-{rest.group(rel)}\b', rel)
            self.assertLessEqual(doc.count('fetchpriority="high"'), 1, rel)
        self.assertGreaterEqual(n, 40)

    def test_help_pages_show_no_console_look_alike_and_all_contents_links(self):
        for rel, doc in self.pages("help"):
            self.assertNotIn('class="lead"', doc, rel)
            for h in re.findall(r'<li><a href="#([^"]+)"', doc):
                self.assertIn(f'id="{h}"', doc, rel)

    def test_topic_links_and_places(self):
        for rel, doc in self.pages("ask"):
            chips = re.findall(r'<a href="#(t-[a-z-]+)">[^<]* <span>(\d+)</span>', doc)
            self.assertGreaterEqual(len(chips), 4)
            self.assertEqual(sum(int(n) for _, n in chips), doc.count("<article "), rel)
            self.assertTrue(all(f'id="{c}"' in doc for c, _ in chips))
        for rel, doc in self.pages("cat"):
            self.assertEqual(doc.count('class="mpin"'), len(re.findall(r'<li id="[^"]+" data-status', doc)), rel)


class InTheBrowser(unittest.TestCase):
    def test_rest(self):
        bad = {k: v for k, v in browser_check("rest", 480).items() if v is not True}
        self.assertFalse(bad, json.dumps(bad, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    unittest.main()
