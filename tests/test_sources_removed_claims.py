"""Impl 002.2 (Dec 6), lesson L-removed-claim-on-es-card: a claim moved to claims_removed blocks the gate while any line
a viewer reads or hears still carries it, in English or Spanish (narration, card lettering, headlines, descriptions)."""
import unittest

from studio import sources


def ep(chart_es_text="3 veces el mapa de Red Dead 2, según reportes", desc_es="Sin spoilers."):
    return {"short": [{"text": "It's three times Red Dead 2's map, reportedly.", "text_es": "Sería tres veces Red Dead dos.",
                       "headline": "3x RED DEAD 2", "chart_es": {"type": "text", "text": chart_es_text}}],
            "short_es": {"description": desc_es}, "claims": [],
            "claims_removed": [{"claim": "Leonida is close to GTA 4, GTA 5 and RDR2 combined",
                                "keywords": ["combined", "juntos", "GTA 4", "GTA cuatro"]}]}


class RemovedClaims(unittest.TestCase):
    def test_clean_episode_has_no_removed_claim_blocker(self):
        self.assertEqual(sources.removed_claim_problems(ep()), [])
        self.assertFalse([b for b in sources.evaluate(ep())["blockers"] if "removed claim" in b])

    def test_spanish_card_with_the_cut_claim_blocks(self):
        # the real Dec 6 miss: narration fixed, the Spanish card still said "GTA 4 + GTA 5 + Red Dead 2"
        bad = ep(chart_es_text="GTA 4 + GTA 5 + Red Dead 2, según Rockstar")
        probs = sources.removed_claim_problems(bad)
        self.assertEqual(len(probs), 1)
        self.assertIn("short[0].chart_es", probs[0])
        self.assertTrue([b for b in sources.evaluate(bad)["blockers"] if "removed claim" in b])

    def test_description_with_the_cut_claim_blocks(self):
        probs = sources.removed_claim_problems(ep(desc_es="Leonida sería como GTA 4, GTA 5 y Red Dead 2 juntos."))
        self.assertTrue(probs and all("short_es.description" in p for p in probs))

    def test_real_map_size_episode_is_clean(self):
        import json
        from pathlib import Path
        e = json.loads((Path(__file__).resolve().parents[1] / "episodes" / "gta6-map-size-scale.json").read_text())
        self.assertTrue(e.get("claims_removed"))
        self.assertEqual(sources.removed_claim_problems(e), [])


if __name__ == "__main__":
    unittest.main()
