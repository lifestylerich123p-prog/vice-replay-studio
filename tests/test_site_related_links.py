"""Dec 23 (upgrade scan round 2 SEO-1): /answers/, /es/respuestas/ and the /map/<category>/ pages had no link from any
guide (only the hubs and their own language pair). add_related() now puts a text row in every guide's related box:
the quick-answers page (only when the build made it) and, on map-topic guides, the map category pages (only in a
VR_MAP_V2 build). add_related() and topic() run from the source of tools/site_guides.py (importing it builds the site)
on a temporary directory."""
import ast
import html
import json
import os
import re
import shutil
import tempfile
import unittest
from pathlib import Path

from studio import mapv2

ROOT = Path(__file__).resolve().parent.parent
SRC = (ROOT / "tools" / "site_guides.py").read_text()

GUIDES = [("gta-6-map-size", "Map size", "How big", "2026-12-01"), ("gta-6-money", "Money", "Cash", "2026-12-02"),
          ("gta-6-map-leonida-places", "The map", "Pins", "2026-12-03")]
GUIDES_ES = [("secretos-gta-6", "Secretos", "Huevos", "2026-12-01"), ("dinero-gta-6", "Dinero", "Plata", "2026-12-02"),
             ("mapa-gta-6", "El mapa", "Pines", "2026-12-03")]
QUAL = [{"cat": "places", "name": {"en": "Places to know", "es": "Lugares clave"}, "reliable": 12, "total": 12}]


def run_related(tc, answers="2026-12-21", map_v2=True, times=1):
    tree = ast.parse(SRC)
    code = [ast.get_source_segment(SRC, n) for n in tree.body
            if (isinstance(n, ast.FunctionDef) and n.name in ("add_related", "topic"))
            or (isinstance(n, ast.Assign) and getattr(n.targets[0], "id", None) in ("TOPIC_RULES", "ASK_PAGES"))]
    site = tempfile.mkdtemp()
    tc.addCleanup(shutil.rmtree, site, True)  # Dec 23 (round 2 review): the temp site was left in /tmp on every run
    for base, items in (("guides", GUIDES), ("es/guias", GUIDES_ES)):
        for slug, *_ in items:
            os.makedirs(os.path.join(site, base, slug))
            Path(site, base, slug, "index.html").write_text("<main><p>x</p></main>")
    ns = {"html": html, "os": os, "_re": re, "SITE": site, "GUIDES": GUIDES, "GUIDES_ES": GUIDES_ES, "ARCHIVE": set(),
          "CANONICAL": {}, "UNPROMOTED": set(), "CLUSTERS": {}, "ANSWERS_LASTMOD": answers, "MAP_V2": map_v2,
          "_mapv2": mapv2, "_map_v2_categories": lambda: QUAL}
    exec("\n\n".join(code), ns)
    for _ in range(times):
        ns["add_related"]()
    return lambda base, slug: Path(site, base, slug, "index.html").read_text()


class RelatedRows(unittest.TestCase):
    def test_every_guide_links_the_answers_page_in_its_language(self):
        doc = run_related(self)
        for slug, *_ in GUIDES:
            d = doc("guides", slug)
            self.assertIn('<a href="/answers/">Quick answers</a>', d, slug)
            self.assertNotIn("/es/respuestas/", d)
        for slug, *_ in GUIDES_ES:
            d = doc("es/guias", slug)
            self.assertIn('<a href="/es/respuestas/">Respuestas rápidas</a>', d, slug)
            self.assertNotIn('href="/answers/"', d)
            self.assertNotIn("Quick answers", d)  # sitecheck: no English label on a Spanish page

    def test_map_topic_guides_link_the_category_pages(self):
        doc = run_related(self)
        self.assertIn('href="/map/places/"', doc("guides", "gta-6-map-size"))
        self.assertIn('href="/es/mapa/lugares/"', doc("es/guias", "secretos-gta-6"))
        for base, slug in (("guides", "gta-6-money"), ("es/guias", "dinero-gta-6"),        # not map-topic
                           ("guides", "gta-6-map-leonida-places"), ("es/guias", "mapa-gta-6")):  # list them already
            self.assertNotIn("vrcats", doc(base, slug), slug)

    def test_only_pages_the_build_makes(self):
        doc = run_related(self, answers=None, map_v2=False)
        for base, items in (("guides", GUIDES), ("es/guias", GUIDES_ES)):
            for slug, *_ in items:
                d = doc(base, slug)
                self.assertNotIn("/answers/", d)
                self.assertNotIn("respuestas", d)
                self.assertNotIn("/map/", d)
                self.assertNotIn("/es/mapa/", d)

    def test_rebuild_keeps_one_box(self):
        # the rows sit before the cards, so the strip regex (<div class="related">.*?</div></div>) still removes the box
        d = run_related(self, times=2)("guides", "gta-6-map-size")
        self.assertEqual(d.count('<div class="related">'), 1)
        self.assertEqual(d.count('href="/answers/"'), 1)
        self.assertTrue(re.search(r'<div class="related"><h2>Related guides</h2><p class="arch">.*?<div class="cards">', d))


class TopicRules(unittest.TestCase):
    """Dec 23 (PC review): the platform pair matched "where" first and was filed under "Map & locations"."""

    def _topic(self):
        tree = ast.parse(SRC)
        code = [ast.get_source_segment(SRC, n) for n in tree.body
                if (isinstance(n, ast.FunctionDef) and n.name == "topic")
                or (isinstance(n, ast.Assign) and getattr(n.targets[0], "id", None) == "TOPIC_RULES")]
        ns = {"_re": re, "re": re, "ARCHIVE": set()}
        exec("\n\n".join(code), ns)
        return ns["topic"]

    def test_platform_pair_is_tech_and_map_slugs_stay_map(self):
        topic = self._topic()
        self.assertEqual(topic("where-can-you-play-gta-6"), "tech")
        self.assertEqual(topic("donde-se-puede-jugar-gta-6"), "tech")
        self.assertEqual(topic("gta-6-where-is-the-shoe-store"), "map")  # control

    def test_rare_car_pair_is_map(self):
        # Dec 23: the rare-car locations pair matched no rule and was filed under "News & numbers"
        topic = self._topic()
        self.assertEqual(topic("gta-6-rare-car-locations"), "map")
        self.assertEqual(topic("carros-raros-gta-6"), "map")
        self.assertEqual(topic("gta-6-patch-notes"), "news")  # control

    def test_no_player_guide_is_news(self):
        """Dec 30: 24 guides on masks, tattoos, clothes, missable missions... sat under "News & numbers" because no rule
        matched. A new guide that lands there must be real news: add it here, or give its slug a rule."""
        news = {"gta-6-cifras-semana-lanzamiento", "gta-6-launch-week-numbers", "gta-6-game-awards", "gta-6-premios-game-awards",
                "gta-6-hacker-sentence", "gta-6-notas-del-parche", "gta-6-patch-notes", "gta-6-records-streaming",
                "gta-6-streaming-records", "gta-6-reviews", "gta-6-launch-live", "gta-6-lanzamiento-en-vivo",
                # a tech page: moving it changes the related cards of a page in the hardware-bridge test (read Jan 6), then move it
                "gta-6-xbox-almacenamiento"}
        topic, folder = self._topic(), os.path.join(ROOT, "site", "guides")
        slugs = [json.load(open(os.path.join(folder, f)))["slug"] for f in os.listdir(folder) if f.endswith(".json")]
        self.assertGreater(len(slugs), 90)
        self.assertEqual(sorted(s for s in slugs if topic(s) == "news" and s not in news), [])


if __name__ == "__main__":
    unittest.main()

