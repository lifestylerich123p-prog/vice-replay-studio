"""Owner Nov 30 (universal search): one index per language, built only from existing structured data; an English page
never appears in the Spanish index; every map pin, every indexable guide and every vehicle is findable."""
import json
import os
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE = Path(os.environ.get("VICEREPLAY_SITE") or ROOT.parent / "vicereplay-site")


@unittest.skipUnless((SITE / "js/search-en.json").exists(), "built site not present")
class SearchIndex(unittest.TestCase):
    def load(self, lang):
        return json.loads((SITE / f"js/search-{lang}.json").read_text())

    def test_languages_are_separate(self):
        en, es = self.load("en"), self.load("es")
        self.assertTrue(all(not i[3].startswith("/es/") for i in en["items"]))
        self.assertTrue(all(i[3].startswith("/es/") for i in es["items"]))

    def test_every_pin_vehicle_and_sitemap_guide_is_indexed(self):
        pins = json.loads((ROOT / "site/map-pins.json").read_text())["pins"]
        vehicles = json.loads((ROOT / "site/vehicles.json").read_text())["vehicles"]
        for lang, sm, prefix in (("en", "sitemap.xml", "/guides/"), ("es", "sitemap-es.xml", "/es/guias/")):
            idx = self.load(lang)
            urls = {i[3] for i in idx["items"]}
            for p in pins:
                self.assertTrue(any(u.endswith("#" + p["id"]) for u in urls), f"{lang}: pin {p['id']}")
            self.assertEqual(sum(1 for i in idx["items"] if i[0] == "vehicle"), len(vehicles))
            guides = {u for u in re.findall(r"<loc>https://vicereplay\.com(/[^<]+)</loc>", (SITE / sm).read_text())
                      if u.startswith(prefix) and u.count("/") == (3 if lang == "en" else 4)}
            missing = sorted(g for g in guides if g not in urls and "mapa-gta-6" not in g and "map-leonida" not in g)
            self.assertFalse(missing, f"{lang}: guides missing from search: {missing[:5]}")

    def test_small_enough_to_load_on_demand(self):
        for lang in ("en", "es"):
            self.assertLess((SITE / f"js/search-{lang}.json").stat().st_size, 60 * 1024)


if __name__ == "__main__":
    unittest.main()
