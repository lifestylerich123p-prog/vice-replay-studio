"""Owner Nov 29: hedging is not a bypass. Fan interpretations and conflicts can't carry a material claim; corroborated
reporting needs 2+ independent non-fan outlets; natural attribution counts as attribution."""
import unittest

from studio import sources

G = lambda u, t="guide", c="search-summary", **k: {"url": u, "type": t, "checked": c, "supports": "x", "copies": None, **k}


def ep(claim, text):
    return {"claims": [claim], "short": [{"text": text}]}


class ClaimBasis(unittest.TestCase):
    def test_fan_wikis_hedged_still_blocks_when_material(self):
        c = {"claim": "La Perle is Little Haiti", "wording": "hedged", "keywords": ["little haiti"],
             "evidence": [G("https://meowdb.com/a", "wiki"), G("https://thegameswiki.com/b", "wiki")]}
        r = sources.evaluate(ep(c, "Fans say La Perle is Little Haiti."))
        self.assertTrue(any("fan interpretation" in b for b in r["blockers"]))
        c["material"] = False  # a passing mention can be labelled as a fan reading, but never carries the video
        self.assertEqual(sources.evaluate(ep(c, "Fans say La Perle is Little Haiti."))["blockers"], [])

    def test_conflict_blocks_whatever_the_wording(self):
        c = {"claim": "35 fish species", "wording": "hedged", "keywords": ["species"],
             "evidence": [G("https://www.theclick.gg/a"), G("https://allthings.how/b", contradicts=True)]}
        r = sources.evaluate(ep(c, "Reportedly there are 35 species."))
        self.assertTrue(any("conflicting" in b for b in r["blockers"]))
        self.assertEqual(sources.evaluate(ep(c, "x"))["claims"][0]["basis"], "conflicting information")

    def test_one_guide_plus_a_wiki_is_not_corroboration(self):
        c = {"claim": "rods at the pier", "wording": "hedged", "keywords": ["rods"],
             "evidence": [G("https://games.gg/a"), G("https://gta.fandom.com/b", "wiki")]}
        self.assertEqual(sources.verdict(c)[0], "unsupported")
        self.assertTrue(sources.evaluate(ep(c, "Guides say the rods are at the pier."))["blockers"])

    def test_hedged_reporting_on_search_summaries_is_held(self):
        # owner Dec 2 clarification: search summaries are leads only and a hedge never makes a material claim
        # publishable (was: Nov 29 "corroborated reporting passes with natural attribution")
        c = {"claim": "outlets report the rods are at the pier", "wording": "hedged", "keywords": ["rods"],
             "kind": "reporting",
             "evidence": [G("https://games.gg/a"), G("https://www.shacknews.com/b", "news")]}
        r = sources.evaluate(ep(c, "Guides say the rods are on the pier by Jason's house."))
        self.assertTrue(any("even hedged" in b for b in r["blockers"]))
        game = dict(c, kind="game")
        self.assertTrue(sources.evaluate(ep(game, "Guides say the rods are on the pier."))["blockers"])

    def test_natural_attribution_is_still_recognised_as_a_hedge(self):
        self.assertTrue(sources.HEDGE.search("Las guías coinciden: las cañas están en el muelle."))
        self.assertTrue(sources.HEDGE.search("Guides say the rods are on the pier."))

    def test_official_and_direct_gameplay_bases(self):
        off = {"evidence": [G("https://www.rockstargames.com/VI", "official", "direct")]}
        self.assertEqual(sources.basis(off, sources.verdict(off)[0]), "official")
        gp = {"evidence": [G("https://example.com/clip", "gameplay", "visual"), G("https://games.gg/a")]}
        self.assertEqual(sources.basis(gp, sources.verdict(gp)[0]), "gameplay footage reviewed (not our own test)")


if __name__ == "__main__":
    unittest.main()
