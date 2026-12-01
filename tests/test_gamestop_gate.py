"""Owner Nov 30: GameStop integration prepared but OFF until approval is confirmed and the offer's exclusions and
promotional rules are verified. Synthetic configuration only (no real IDs, links or terms)."""
import copy
import unittest

from studio import affiliate

GOOD = {"enabled": True, "status": "APPROVED (test)", "channels": ["website"],
        "verification": {k: {"ok": True, "date": "2026-12-05"} for k in affiliate.GAMESTOP_REQUIRED_CHECKS},
        "links": {"dualsense-refurb": {"url": "https://example-network.test/x", "made_in_network": True,
                                       "sku_eligible": True, "sku_checked": "2026-12-05"}}}


class GameStopGate(unittest.TestCase):
    def test_real_config_is_closed_while_pending(self):
        ok, why = affiliate.gamestop_gate()
        self.assertFalse(ok)
        self.assertTrue(any("DISCONTINUED" in w for w in why))

    def test_rakuten_is_discontinued_for_good(self):
        """Owner Dec 1, 2026 (decision rakuten-discontinued): even a complete configuration never opens the gate, and
        no Rakuten-network merchant or network may be enabled or allow links again."""
        ok, why = affiliate.gamestop_gate(GOOD)
        self.assertFalse(ok)
        self.assertIn("DISCONTINUED", why[0])
        import json
        from pathlib import Path
        root = Path(__file__).resolve().parents[1]
        cfg = json.loads((root / "site/affiliates.json").read_text())
        for key, m in list(cfg["merchants"].items()) + [("network:rakuten", cfg["networks"]["rakuten"])]:
            if affiliate.network_discontinued(m):
                self.assertFalse(m.get("enabled"), key)
                self.assertFalse(m.get("links_allowed"), key)
                self.assertEqual(m.get("status"), "DISCONTINUED_PERMANENTLY", key)
        self.assertIn("linksynergy.com", cfg["unapproved_link_hosts"])   # any Rakuten link fails the site check
        gear = (root / "site/gear-advisor.json").read_text()
        self.assertNotIn('"gamestop"', gear)
        agent = (root / ".claude/agents/vice-replay-monetization.md").read_text()
        self.assertIn("Rakuten", agent)   # the monetization agent is told never to recommend it

    def test_each_gap_still_reported(self):
        for change in ({"enabled": False}, {"status": "APPLICATION_PENDING"}, {"channels": ["website", "youtube"]}):
            self.assertFalse(affiliate.gamestop_gate({**copy.deepcopy(GOOD), **change})[0], change)
        v = copy.deepcopy(GOOD)
        v["verification"]["sku_exclusions_read"] = {"ok": None}
        self.assertFalse(affiliate.gamestop_gate(v)[0])
        hand = copy.deepcopy(GOOD)
        hand["links"]["dualsense-refurb"]["made_in_network"] = False  # never hand-built
        self.assertFalse(affiliate.gamestop_gate(hand)[0])


if __name__ == "__main__":
    unittest.main()
