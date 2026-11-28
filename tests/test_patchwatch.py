import unittest
from pathlib import Path

from studio import patchwatch


class PatchWatch(unittest.TestCase):
    def test_patch_headlines_and_versions(self):
        self.assertTrue(patchwatch.PATCHY.search("GTA 6 title update 1.003.000 fixes fishing payouts"))
        self.assertFalse(patchwatch.PATCHY.search("GTA 6 sold 40 million copies"))
        self.assertFalse(patchwatch.GAME.search("Apex Legends Dec 5 update nerfs Peacekeeper"))
        self.assertTrue(patchwatch.GAME.search("GTA VI hotfix is live"))
        self.assertEqual(patchwatch.VERSION.findall("GTA 6 patch 1.003.000 is live"), ["1.003.000"])
        self.assertEqual(patchwatch.VERSION.findall("GTA 6 Update 01.002.002 Out Now"), ["01.002.002"])

    def test_affected_matches_topic_words(self):
        hits = patchwatch.affected("GTA 6 hotfix changes fishing rewards", [], [Path("gta-6-fishing-guide.json"),
                                                                              Path("gta-6-ps5-pro-worth-it.json")])
        self.assertEqual(hits, ["guide gta-6-fishing-guide"])


if __name__ == "__main__":
    unittest.main()
