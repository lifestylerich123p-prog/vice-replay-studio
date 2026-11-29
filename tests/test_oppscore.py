import unittest

from studio import oppscore as o

C = {"key": "fishing-spots", "family": "money", "status": "verified", "claim_status": "community-found",
     "sources": ["a", "b"], "search": ["gta 6 fishing", "gta 6 pescar"], "keywords": ["fishing"]}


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

    def test_gates_and_duplicates(self):
        self.assertTrue(o.gate(C, ["gta6-fishing-pays"]).startswith("COVERED by gta6-fishing-pays"))
        self.assertEqual(o.gate(C, ["gta6-shoe-store-where"]), "READY")
        self.assertTrue(o.gate(dict(C, status="idea", sources=[]), []).startswith("NEEDS VERIFICATION"))


if __name__ == "__main__":
    unittest.main()
