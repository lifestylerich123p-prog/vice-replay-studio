"""Nov 30 (owner: "An English page must not satisfy a Spanish requirement ... natural Spanish terms (carros, coches,
autos, garajes, cocheras)"): coverage is decided per language, on whole words, with accents/plurals/synonyms folded."""
import tempfile
import unittest
from pathlib import Path

from studio import search_demand as sd


def page(path, lang, title, desc=""):
    slug = sd.tokens(path.replace("-", " ").replace("/", " "), lang)
    return (path, lang, (slug, slug | sd.tokens(title, lang), sd.tokens(desc, lang)))


PAGES = [
    page("/guides/gta-6-stolen-cars-guide/", "en", "GTA 6 stolen cars: where to sell them", "garages and fences"),
    page("/es/guias/carros-robados-gta-6/", "es", "Carros robados en GTA 6: dónde venderlos"),
    page("/guides/gta-6-cheats/", "en", "GTA 6 cheats", "every cheat code for PS5"),
]


class SearchCoverage(unittest.TestCase):
    def test_english_page_never_covers_a_spanish_search(self):
        c = sd.classify("gta 6 cheats", PAGES, "es")
        self.assertEqual(c["verdict"], "GAP")
        self.assertEqual(c["other_lang_page"], "/guides/gta-6-cheats/")   # shown as a hint, not as coverage

    def test_spanish_synonyms_and_accents(self):
        for q in ("dónde vender coches robados gta 6", "gta 6 autos robados", "donde vender carros robados gta 6",
                  "gta 6 vehículos robados"):
            c = sd.classify(q, PAGES, "es")
            self.assertEqual((c["verdict"], c["page"]), ("COVERED", "/es/guias/carros-robados-gta-6/"), q)
        self.assertEqual(sd.tokens("garajes cocheras Garaje", "es"), {"garage"})

    def test_whole_words_not_substrings(self):
        pages = [page("/guides/gta-6-career-mode/", "en", "GTA 6 career mode")]
        self.assertEqual(sd.classify("gta 6 car", pages, "en")["verdict"], "GAP")   # "car" is not in "career"

    def test_description_only_counts_half(self):
        c = sd.classify("gta 6 garage", PAGES, "en")
        self.assertEqual(c["verdict"], "PARTLY")

    def test_hubs_never_count_as_answers(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            (root / "sitemap.xml").write_text("<loc>https://vicereplay.com/</loc><loc>https://vicereplay.com/es/</loc>"
                                              "<loc>https://vicereplay.com/es/guias/mapa-gta-6/</loc>")
            for sub, t in (("", "GTA 6 trucos mapa dinero"), ("es", "Guías: trucos, mapa, dinero"),
                           ("es/guias/mapa-gta-6", "Mapa de GTA 6")):
                (root / sub).mkdir(parents=True, exist_ok=True)
                (root / sub / "index.html").write_text(f"<title>{t}</title><h1>{t}</h1>")
            pages = sd.our_pages(root)
            self.assertEqual([p[0] for p in pages], ["/es/guias/mapa-gta-6/"])
            self.assertEqual(sd.classify("gta 6 trucos", pages, "es")["verdict"], "GAP")

    def test_english_phrases_from_the_spanish_market_are_english_needs(self):
        self.assertEqual(sd.query_lang("gta 6 online release date", "es"), "en")
        self.assertEqual(sd.query_lang("gta 6 price", "es"), "en")
        self.assertEqual(sd.query_lang("gta 6 donde se podra jugar", "es"), "es")
        self.assertEqual(sd.query_lang("gta 6 cuándo sale", "en"), "es")

    def test_pc_seeds_and_computadora_means_pc(self):
        # Dec 23 (owner: track GTA 6 on PC, decision pc-coverage-dec23)
        self.assertIn("gta 6 pc", sd.SEEDS["en"])
        self.assertIn("gta 6 para pc", sd.SEEDS["es"])
        self.assertEqual(sd.tokens("computadora computadoras PC", "es"), {"pc"})
        pages = [page("/es/guias/gta-6-pc/", "es", "GTA 6 en PC: ¿cuándo sale?"),
                 page("/guides/gta-6-pc-release-date/", "en", "GTA 6 PC release date")]
        for q in ("gta 6 computadora", "gta 6 para computadora", "gta 6 en pc"):
            c = sd.classify(q, pages, "es")
            self.assertEqual((c["verdict"], c["page"]), ("COVERED", "/es/guias/gta-6-pc/"), q)
        self.assertEqual(sd.classify("gta 6 computer", pages, "en")["verdict"], "GAP")   # Spanish synonym only
        # a password search is the IN-GAME laptop, never GTA 6 on PC: it stays a GAP (map-candidate route)
        for q in ("gta 6 contraseña computadora", "gta 6 contrasena de la computadora", "gta 6 clave computadora"):
            self.assertEqual(sd.classify(q, pages, "es")["verdict"], "GAP", q)
        self.assertEqual(sd.tokens("contraseña computadora", "es"), {"contrasena", "computadora"})


if __name__ == "__main__":
    unittest.main()
