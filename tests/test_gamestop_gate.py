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
        self.assertTrue(any("not APPROVED" in w for w in why))

    def test_complete_configuration_passes_and_each_gap_closes_it(self):
        self.assertEqual(affiliate.gamestop_gate(GOOD), (True, []))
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
