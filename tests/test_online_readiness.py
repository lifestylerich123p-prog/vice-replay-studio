"""Impl 002.4 (Dec 6): the GTA VI Online readiness record may never turn a rumour, a GTA V Online feature or a
headline into a confirmed GTA VI fact, and nothing public may be built from it while an area is unconfirmed."""
import json
import unittest
from pathlib import Path

from studio import patchwatch, sources

ROOT = Path(__file__).resolve().parent.parent
REC = json.loads((ROOT / "content" / "learn" / "gta6-online-readiness.json").read_text())


class OnlineReadiness(unittest.TestCase):
    def test_confirmed_facts_are_official_direct_reads(self):
        self.assertTrue(REC["confirmed"])
        for c in REC["confirmed"]:
            self.assertEqual(c["class"], "official", c["claim"])
            self.assertTrue(c["read_directly"], c["claim"])
            self.assertTrue(sources.OFFICIAL_HOSTS.search(sources.host(c["url"])), c["url"])

    def test_areas_stay_unconfirmed_without_official_facts(self):
        keys = {"beginner-progression", "money", "vehicles", "properties-businesses", "missions", "weekly-updates",
                "maps", "troubleshooting", "accessories"}
        self.assertEqual({a["key"] for a in REC["areas"]}, keys)
        for a in REC["areas"]:
            self.assertIn(a["status"], {"unconfirmed", "confirmed"})
            if a["status"] == "confirmed":
                self.assertTrue([c for c in REC["confirmed"] if c.get("area") == a["key"]], a["key"])

    def test_rumours_and_gtav_features_are_labelled(self):
        for c in REC["not_confirmed"]:
            self.assertIn(c["claim_status"], {"reported", "theory", "community-found", "confirmed"})
            self.assertTrue(c["why"])
        self.assertTrue(REC["gta5_online_reference_only"]["gtav_only"])
        self.assertFalse(REC["item_template"]["public"])
        self.assertEqual(REC["item_template"]["claim_status"], "unconfirmed")

    def test_every_listed_video_exists(self):
        """Dec 24: the videos to read again (and correct with a comment) the day an online mode is announced."""
        self.assertIn("gta6-con-amigos-es", [e["slug"] for e in REC["episodes"]])
        for e in REC["episodes"]:
            self.assertTrue((ROOT / "episodes" / f"{e['slug']}.json").exists(), e["slug"])

    def test_no_site_file_uses_the_internal_record(self):
        for p in (ROOT / "site").rglob("*.json"):
            self.assertNotIn("gta6-online-readiness", p.read_text(errors="ignore"), p)

    def test_patchwatch_online_leads(self):
        self.assertTrue(patchwatch.online_lead("Rockstar announces GTA 6 Online release date"))
        self.assertTrue(patchwatch.online_lead("GTA VI multiplayer officially revealed"))
        self.assertFalse(patchwatch.online_lead("GTA 6 Online might be closer than we thought"))
        self.assertFalse(patchwatch.online_lead("GTA 6 patch 1.003 fixes online crash"))
        self.assertFalse(patchwatch.online_lead("Red Dead Online update announced"))


if __name__ == "__main__":
    unittest.main()
