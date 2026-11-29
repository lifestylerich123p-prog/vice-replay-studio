"""Owner Nov 29: first-hand verification only when an actual test occurred (complete record + our own footage)."""
import unittest

from studio import sources

CLIPS = {"B4-shoe-store.mp4": {"file": "B4-shoe-store.mp4", "source": "owner-capture"},
         "someone-else.mp4": {"file": "someone-else.mp4", "source": "youtube-download"}}
TEST = {"platform": "PS5", "version": "1.02", "date": "2026-11-28", "chapter": "Chapter 1", "timestamp": "0:04-0:11",
        "prerequisites": "Key Lento unlocked",
        "action": "walked into Flip Flop House and opened the shoe menu", "result": "the shoe menu opened",
        "footage": "B4-shoe-store.mp4", "limitations": "one console, one save; prices not checked"}


class FirstHand(unittest.TestCase):
    def setUp(self):
        self._orig = sources._clips
        sources._clips = lambda: CLIPS

    def tearDown(self):
        sources._clips = self._orig

    def test_complete_record_with_our_footage(self):
        self.assertEqual(sources.first_hand_problems(TEST), [])
        self.assertIn("Tested by Vice Replay on PS5 (version 1.02, 2026-11-28, Chapter 1)", sources.tested_line(TEST))
        self.assertIn("Probado por Vice Replay en PS5", sources.tested_line(TEST, "es"))

    def test_each_missing_field_means_no_test(self):
        for f in sources.TEST_FIELDS:
            t = dict(TEST, **{f: ""})
            self.assertTrue(sources.first_hand_problems(t), f)
            self.assertEqual(sources.tested_line(t), "")

    def test_footage_must_be_logged_and_ours(self):
        self.assertTrue(sources.first_hand_problems(dict(TEST, footage="not-logged.mp4")))
        self.assertTrue(sources.first_hand_problems(dict(TEST, footage="someone-else.mp4")))
        self.assertTrue(sources.first_hand_problems(dict(TEST, platform="PC")))
        self.assertTrue(sources.first_hand_problems(dict(TEST, date="2099-01-01")))
        self.assertTrue(sources.first_hand_problems(dict(TEST, timestamp="around the middle")))

    def test_valid_test_confirms_and_is_labelled(self):
        c = {"claim": "shoe store menu", "evidence": [{"url": "rights/gameplay-clips.json#B4", "type": "first-hand",
                                                     "checked": "direct", "supports": "menu opens", "test": TEST}]}
        st, conf, probs = sources.verdict(c)
        self.assertEqual((st, conf, probs), ("confirmed", "high", []))
        self.assertIn("first-hand test by Vice Replay", sources.basis(c, st))

    def test_incomplete_test_is_not_counted(self):
        c = {"claim": "x", "evidence": [{"url": "rights/gameplay-clips.json#B4", "type": "first-hand", "checked": "direct",
                                         "supports": "menu opens", "test": dict(TEST, version="")}]}
        st, _, probs = sources.verdict(c)
        self.assertEqual(st, "unsupported")
        self.assertTrue(any("incomplete" in p for p in probs))

    def test_guide_facts_cant_say_we_tested_it(self):
        guide = {"claim": "shoes", "material": False, "wording": "hedged", "keywords": ["shoes"],
                 "evidence": [{"url": "https://games.gg/a", "type": "guide", "checked": "search-summary", "supports": "x"},
                              {"url": "https://www.shacknews.com/b", "type": "news", "checked": "search-summary", "supports": "x"}]}
        ep = {"claims": [guide], "short": [{"text": "We tested it: guides say the shoes are in Key Lento."}]}
        self.assertTrue(any("says we tested it" in b for b in sources.evaluate(ep)["blockers"]))
        ep_es = {"claims": [guide], "short": [{"text_es": "Lo probamos: según las guías, los zapatos están en Key Lento."}]}
        self.assertTrue(any("says we tested it" in b for b in sources.evaluate(ep_es)["blockers"]))
        ok = {"claims": [guide], "short": [{"text": "Guides say the shoes are in Key Lento."}]}
        self.assertEqual(sources.evaluate(ok)["blockers"], [])


class CutClaimsEverywhere(unittest.TestCase):
    def test_cut_claim_in_a_description_blocks(self):
        orig = sources.cut_phrases
        sources.cut_phrases = lambda: ["tracker can't be removed"]
        try:
            ep = {"claims": [], "short": [{"text": "Register it at Moses' garage."}],
                  "short_description": "A red (advanced) tracker can't be removed, so sell it."}
            self.assertTrue(any("cut claim" in b for b in sources.evaluate(ep)["blockers"]))
            ep_es = {"claims": [], "short_es": {"description": "nada que ver"}, "short_description": "Register it."}
            self.assertEqual(sources.evaluate(ep_es)["blockers"], [])
        finally:
            sources.cut_phrases = orig


if __name__ == "__main__":
    unittest.main()


class Syndication(unittest.TestCase):
    def test_syndicated_copies_count_once_sister_outlets_only_with_shared_reporting(self):
        ev = [{"url": "https://www.msn.com/en-us/a", "type": "news"}, {"url": "https://www.yahoo.com/b", "type": "news"},
              {"url": "https://www.pcgamer.com/x", "type": "news"}, {"url": "https://www.gamesradar.com/y", "type": "news"}]
        self.assertEqual(len(sources.independent(ev)), 3)  # syndicators once; sister outlets stay separate by default
        self.assertTrue(sources.ownership_notes(ev))       # ...but the gate asks someone to check
        ev[2]["same_reporting"] = ev[3]["same_reporting"] = "nelson-interview"
        self.assertEqual(len(sources.independent(ev)), 2)  # shown to be one piece of reporting: once
