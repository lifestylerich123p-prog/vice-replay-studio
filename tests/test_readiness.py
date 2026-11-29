"""Owner Nov 29: score and production eligibility are separate; fan wikis never make a topic READY (La Perle 0.838)."""
import unittest

from studio.sources import candidate_evidence, topic_readiness

LA_PERLE = {"key": "miami-la-perle", "status": "verified",
            "sources": ["Rockstar official map (label 'La Perle', studio/mappins.py)",
                        "https://meowdb.com/gta6/map/la-perle", "https://thegameswiki.com/gta6/wiki/la-perle"]}


class Readiness(unittest.TestCase):
    def test_fan_wikis_only_is_research_required(self):
        state, why = topic_readiness(LA_PERLE)
        self.assertEqual(state, "RESEARCH_REQUIRED")
        self.assertIn("fan wikis", why)

    def test_two_independent_outlets_or_official_page_is_ready(self):
        two = {"status": "verified", "sources": ["https://www.pcgamer.com/a", "https://games.gg/b", "https://meowdb.com/c"]}
        off = {"status": "verified", "sources": ["Rockstar: https://www.rockstargames.com/VI"]}
        self.assertEqual(topic_readiness(two)[0], "READY")
        self.assertEqual(topic_readiness(off)[0], "READY")

    def test_same_site_twice_and_text_without_url_dont_count(self):
        c = {"status": "verified", "sources": ["https://www.pcgamer.com/a", "https://pcgamer.com/b", "GTABase guide (no link)"]}
        self.assertEqual(topic_readiness(c)[0], "RESEARCH_REQUIRED")
        self.assertEqual(candidate_evidence(c["sources"])["independent"], ["pcgamer.com"])

    def test_unverified_status_is_never_ready(self):
        c = {"status": "idea", "sources": ["https://www.pcgamer.com/a", "https://games.gg/b"]}
        self.assertEqual(topic_readiness(c)[0], "RESEARCH_REQUIRED")

    def test_opportunities_keeps_high_score_out_of_ready(self):
        from studio import opportunities as op
        winner = {"sufficient": True, "baseline": 10, "ratio": 5, "family": "map"}
        ready, research = op.evaluate_follow_up(winner, [dict(LA_PERLE, family="map", langs=["en"])], [], lang="en")
        self.assertEqual([c["key"] for c in ready], [])
        self.assertEqual([c["key"] for c in research], ["miami-la-perle"])

    def test_oppscore_gate_uses_the_same_rule(self):
        from studio import oppscore as o
        self.assertTrue(o.gate(dict(LA_PERLE, claim_status="community-found"), []).startswith("RESEARCH_REQUIRED"))


if __name__ == "__main__":
    unittest.main()


class TikTokShapes(unittest.TestCase):
    def test_windsor_and_our_export_shapes_both_read(self):
        from studio.opportunities import _tiktok_norm
        w = _tiktok_norm({"video_create_datetime": "2026-11-27 14:05:00", "video_views_count": 17445,
                          "video_caption": "GTA 6: dónde está la tienda de zapatos"})
        self.assertEqual((w["posted_at_utc"], w["views"], w["lang"]), ("2026-11-27 14:05:00", 17445, "es"))
        o = _tiktok_norm({"posted_at_utc": "2026-11-27T14:05:00", "views": 3, "caption": "GTA 6 shoe store", "lang": "en"})
        self.assertEqual((o["views"], o["lang"]), (3, "en"))
