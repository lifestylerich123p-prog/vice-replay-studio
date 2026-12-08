import unittest

from studio import oppscore as o

C = {"key": "fishing-spots", "family": "money", "status": "verified", "claim_status": "community-found",
     "sources": ["https://www.pcgamer.com/fishing", "https://games.gg/fishing"], "search": ["gta 6 fishing", "gta 6 pescar"], "keywords": ["fishing"]}


class OppScore(unittest.TestCase):
    def test_missing_data_is_left_out_not_zero(self):
        s, cov = o.score({"search": None, "freshness": 1.0, "history": None, "usefulness": 1.0, "competition": None,
                          "website": None, "monetization": 0.0}, o.DEFAULT_W)
        self.assertEqual(cov, 40)
        self.assertEqual(s, 88)

    def test_search_match_needs_the_topic_word(self):
        yt = {"en": [{"insightTrafficSourceDetail": "gta 6", "views": 5000},
                     {"insightTrafficSourceDetail": "gta 6 fishing spots", "views": 300}], "es": []}
        f = o.search_factor(C, "en", yt, {"en": [], "es": []})
        self.assertAlmostEqual(f, round(min(1.0, __import__("math").log10(301) / 3.5), 2))
        self.assertIsNone(o.search_factor(C, "es", yt, {"en": [], "es": []}))
        bl = {"fishing spots": {"langs": ["es"], "examples": ["gta 6 donde pescar fishing"], "days": ["d1", "d2"],
                                "hits": {"d1": 2}}}
        self.assertEqual(o.search_factor(C, "es", yt, {"en": [], "es": []}, bl), 0.6)

    def test_gates_and_duplicates(self):
        self.assertTrue(o.gate(C, ["gta6-fishing-pays"]).startswith("COVERED by gta6-fishing-pays"))
        self.assertEqual(o.gate(C, ["gta6-shoe-store-where"]), "READY")
        self.assertTrue(o.gate(dict(C, status="idea", sources=[]), []).startswith("RESEARCH_REQUIRED"))

    def test_capture_leads_are_never_research_targets_or_ready(self):
        # owner Dec 6: the Spanish settings Shorts wait for the owner's capture and never hold up regular production
        g = o.gate(dict(C, needs_capture=True, status="pending_capture"), [])
        self.assertTrue(g.startswith("WAITS_FOR_CAPTURE"))
        self.assertFalse(g.startswith("RESEARCH_REQUIRED"))   # scouts research RESEARCH_REQUIRED topics: not these
        self.assertEqual(o.gate(C, []), "READY")             # the same topic without the flag is unaffected


class Predictions(unittest.TestCase):
    def test_evaluate_needs_enough_data_and_keeps_languages_apart(self):
        import tempfile
        from pathlib import Path
        o.ACC = Path(tempfile.mkdtemp()) / "acc.json"
        preds = [{"lang": "en", "slug": f"s{i}", "score": i * 10, "factors": {"search": i / 10}} for i in range(10)]
        audit = {"en": {"shorts": [{"id": f"v{i}", "at_72h": i * 100} for i in range(10)]}, "es": {"shorts": []}}
        regs = {"en": {f"v{i}": {"slug": f"s{i}"} for i in range(10)}, "es": {}}
        r = o.evaluate(preds, audit, regs)
        self.assertEqual(r["en"]["n"], 10)
        self.assertEqual(r["en"]["score_vs_views_72h"], 1.0)
        self.assertTrue(r["en"]["verdict"].startswith("exploratory"))
        self.assertTrue(r["es"]["verdict"].startswith("insufficient"))
        r2 = o.evaluate(preds[:3], audit, regs)
        self.assertTrue(r2["en"]["verdict"].startswith("insufficient"))


if __name__ == "__main__":
    unittest.main()


class CoveredByDec8(unittest.TestCase):
    """Dec 8: covered topics were offered as READY ('garages' vs gta6-garage-locations, 'vehicle-ownership' vs
    gta6-keep-stolen-car); singular stems and an explicit per-language covered_by now catch them."""

    def test_plural_key_matches_singular_slug(self):
        self.assertEqual(o.covered_by({"key": "garages"}, ["gta6-garage-locations"]), "gta6-garage-locations")

    def test_explicit_covered_by_is_per_language(self):
        c = {"key": "safehouses", "covered_by": {"es": "gta6-comprar-casas-es"}}
        slugs = ["gta6-comprar-casas-es"]
        self.assertEqual(o.covered_by(c, slugs, "es"), "gta6-comprar-casas-es")
        self.assertIsNone(o.covered_by(c, slugs, "en"))

    def test_explicit_slug_must_exist(self):
        self.assertIsNone(o.covered_by({"key": "zzzz", "covered_by": "gta6-missing"}, ["gta6-other"]))

    def test_gate_reports_covered_for_the_language(self):
        c = {"key": "vehicle-ownership", "covered_by": {"en": "gta6-keep-stolen-car"}}
        self.assertTrue(o.gate(c, ["gta6-keep-stolen-car"], "en").startswith("COVERED by gta6-keep-stolen-car"))
