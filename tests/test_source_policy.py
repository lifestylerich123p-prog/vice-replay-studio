"""One source policy, owner Dec 2 clarification: evidence is judged per claim, never by website category. A source
counts when it is read directly, states the exact claim, is original (not copied, not an unsupported database entry, not
speculation, clear provenance) and independent of the other counted sources. A hedge never makes a claim publishable."""
import unittest

from studio import sources as S


def ev(url, checked="direct", support="explicit", **kw):
    e = {"url": url, "type": "guide", "checked": checked, "supports": "x", "quote": "q", "accessed": "2026-12-02",
         "quote_verified": {"at": "2026-12-02", "sha": "x"}, "support": support, "published": "2026-11-20"}
    e.update(kw)
    return e


def claim(*evidence, wording="fact", material=True, kind="instruction"):
    return {"claim": "x", "material": material, "kind": kind, "wording": wording, "keywords": ["x"],
            "evidence": list(evidence)}


class ClaimLevelPolicy(unittest.TestCase):
    def test_no_site_is_excluded_by_category(self):
        self.assertFalse(S.is_lead("https://www.gtabase.com/gta-6/map/?feature=tattoo"))
        self.assertIsNone(S.lead_reason(ev("https://www.gtabase.com/gta-6/articles/x")))

    def test_gtabase_with_direct_explicit_evidence_plus_editorial_confirms(self):
        c = claim(ev("https://www.dexerto.com/a"), ev("https://www.gtabase.com/a"))
        self.assertEqual(S.verdict(c)[0], "confirmed")

    def test_one_site_or_one_lineage_is_one_source(self):
        c = claim(ev("https://www.gtabase.com/a"), ev("https://www.gtabase.com/b"))
        self.assertEqual(len(S.counted(c["evidence"])), 1)
        self.assertNotEqual(S.verdict(c)[0], "confirmed")
        pairs = {"importer.example": "gtabase.com"}   # a site importing GTABase's data counts as GTABase
        self.assertEqual(len(S.counted([ev("https://www.gtabase.com/a"), ev("https://importer.example/x")], pairs)), 1)

    def test_lead_only_evidence_never_counts_whatever_the_site(self):
        for bad in (ev("https://www.dexerto.com/a", checked="search-summary"),
                    ev("https://www.dexerto.com/a", provenance="copied"),
                    ev("https://www.gtabase.com/a", provenance="unsupported-entry"),
                    ev("https://www.ign.com/a", provenance="speculation"),
                    ev("https://game8.co/a", provenance="unclear"),
                    ev("https://game8.co/a", support="partial")):
            self.assertTrue(S.lead_reason(bad), bad)
            c = claim(ev("https://www.pcgamer.com/a"), bad)
            self.assertNotEqual(S.verdict(c)[0], "confirmed", bad)

    def test_news_sites_meet_the_same_standard(self):
        c = claim(ev("https://www.ign.com/a", checked="search-summary"), ev("https://www.gamesradar.com/b", checked="search-summary"))
        self.assertNotEqual(S.verdict(c)[0], "confirmed")

    def test_hedged_wording_never_makes_a_material_claim_publishable(self):
        one = claim(ev("https://www.dexerto.com/a"), wording="hedged", kind="reporting")
        st = S.verdict(one)[0]
        self.assertEqual(st, "reported")
        blockers = S.evaluate({"claims": [one]})["blockers"]
        self.assertTrue(any("even hedged" in b for b in blockers), blockers)
        summaries = claim(ev("https://www.ign.com/a", checked="search-summary"),
                          ev("https://www.pcgamer.com/b", checked="search-summary"), wording="hedged", kind="reporting")
        self.assertTrue(S.evaluate({"claims": [summaries]})["blockers"])

    def test_non_material_hedged_line_is_advice_not_a_blocker(self):
        one = claim(ev("https://www.dexerto.com/a"), wording="hedged", material=False, kind="reporting")
        self.assertFalse(S.evaluate({"claims": [one]})["blockers"])

    def test_official_alone_still_confirms(self):
        c = claim(ev("https://www.rockstargames.com/VI", type="official"))
        self.assertEqual(S.verdict(c)[0], "confirmed")

    def test_watched_gameplay_footage_confirms(self):
        c = claim(ev("https://example.com/clip", type="gameplay", checked="visual"))
        self.assertEqual(S.verdict(c)[0], "confirmed")
        title_only = claim(ev("https://example.com/clip", type="gameplay", checked="search-summary"))
        self.assertNotEqual(S.verdict(title_only)[0], "confirmed")   # a title/description is not footage review

    def test_policy_file_states_the_claim_level_rule(self):
        p = S.source_policy()
        text = str(p).lower()
        self.assertIn("claim", text)
        self.assertNotIn("never counted as a confirmation", text)
        self.assertEqual(p.get("lead_only_hosts"), [])


if __name__ == "__main__":
    unittest.main()
