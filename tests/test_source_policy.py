"""One source policy (owner Dec 2): competitor/lead sites never count as a confirmation; editorial sources do."""
import unittest

from studio import sources as S


def ev(url, quote="q", checked="direct", support="explicit"):
    return {"url": url, "type": "guide", "checked": checked, "supports": "x", "quote": quote, "accessed": "2026-12-02",
            "quote_verified": {"at": "2026-12-02", "sha": "x"}, "support": support, "published": "2026-11-20"}


class SourcePolicyTest(unittest.TestCase):
    def test_gtabase_is_a_lead(self):
        self.assertTrue(S.is_lead("https://www.gtabase.com/gta-6/map/?feature=tattoo"))
        self.assertFalse(S.is_lead("https://www.dexerto.com/wikis/gta-6/tattoo-parlor-locations/"))

    def test_two_gtabase_pages_plus_one_editorial_is_not_two_sources(self):
        c = {"claim": "x", "material": True, "kind": "instruction", "wording": "fact", "keywords": ["x"],
             "evidence": [ev("https://www.dexerto.com/a"), ev("https://www.gtabase.com/a"), ev("https://www.gtabase.com/b")]}
        self.assertEqual(len(S.independent(c["evidence"])), 1)
        self.assertNotEqual(S.verdict(c)[0], "confirmed")

    def test_two_editorial_sources_confirm(self):
        c = {"claim": "x", "material": True, "kind": "instruction", "wording": "fact", "keywords": ["x"],
             "evidence": [ev("https://www.dexerto.com/a"), ev("https://game8.co/b"), ev("https://www.gtabase.com/a")]}
        self.assertEqual(S.verdict(c)[0], "confirmed")

    def test_policy_file_loads_and_names_lead_class(self):
        p = S.source_policy()
        self.assertIn("lead", p["classes"])
        self.assertTrue(any("competitor-leads-only" in d for d in p["decisions"]))


if __name__ == "__main__":
    unittest.main()
