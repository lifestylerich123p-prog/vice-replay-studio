"""Owner Nov 30 ("RAZER CONTRACT VERIFIED"): Razer links only while every activation check passes, only on the gear
pages, text links only, no coupon/discount-code or official-representation wording, automatic switch-off when the
contract expires, goes stale or gets a notice. Synthetic configuration only: no real tracking link or account data."""
import copy
import datetime as dt
import json
import os
import tempfile
import unittest

from studio import affiliate, sitecheck

TODAY = dt.date(2026, 12, 10)
URL = "https://example-track.test/abc"  # synthetic, never requested
GOOD = {
    "name": "Razer", "enabled": True, "tracking_url": URL, "link_domains": ["example-track.test"],
    "contract": {"status": "ACTIVE_CONTRACT_CONFIRMED", "effective": "2026-11-29", "last_checked": "2026-12-01",
                 "expires": None, "notices": []},
    "verification": {k: {"ok": True, "date": "2026-12-01"} for k in affiliate.RAZER_REQUIRED_CHECKS},
    "channels": ["website"], "links": {},
}


def gate(**change):
    info = copy.deepcopy(GOOD)
    for k, v in change.items():
        info[k] = v
    return affiliate.razer_gate(info, today=TODAY)


class Gate(unittest.TestCase):
    def test_complete_configuration_passes(self):
        self.assertEqual(gate(), (True, []))

    def test_real_config_has_evidence_for_every_check(self):
        info = affiliate.merchants()["razer"]
        for k in affiliate.RAZER_REQUIRED_CHECKS:  # Dec 1: each check records how it was verified
            e = info["verification"][k]
            if e.get("ok"):
                self.assertTrue(e.get("how") and e.get("date"), k)
        self.assertEqual(info["channels"], ["website"])

    def test_each_missing_condition_closes_it(self):
        c = copy.deepcopy(GOOD["contract"])
        self.assertFalse(gate(enabled=False)[0])
        self.assertFalse(gate(contract={**c, "status": "PENDING"})[0])
        self.assertFalse(gate(contract={**c, "expires": "2026-12-09"})[0])          # expired -> off
        self.assertFalse(gate(contract={**c, "last_checked": "2026-10-01"})[0])     # stale check -> off
        self.assertFalse(gate(contract={**c, "notices": [{"date": "2026-12-09", "what": "terms change"}]})[0])
        self.assertTrue(gate(contract={**c, "notices": [{"date": "2026-12-09", "what": "x", "resolved": True}]})[0])
        v = copy.deepcopy(GOOD["verification"])
        v["region_florida_verified"] = {"ok": None, "date": None}
        self.assertFalse(gate(verification=v)[0])
        self.assertFalse(gate(channels=["website", "youtube"])[0])                # website only
        self.assertFalse(gate(tracking_url="https://elsewhere.test/x")[0])

    def test_product_links_need_impact_link_and_sku_check(self):
        info = copy.deepcopy(GOOD)
        info["links"] = {"a": {"url": URL + "?p=1", "made_in_impact": True, "sku_eligible": True, "sku_checked": "2026-12-01"},
                         "b": {"url": URL + "?p=2", "made_in_impact": False, "sku_eligible": True, "sku_checked": "2026-12-01"},
                         "c": {"url": URL + "?p=3", "made_in_impact": True, "sku_eligible": None, "sku_checked": None}}
        self.assertTrue(affiliate.razer_link_ok("a", info))
        self.assertFalse(affiliate.razer_link_ok("b", info))
        self.assertFalse(affiliate.razer_link_ok("c", info))

    def test_inactivity_warning(self):
        info = copy.deepcopy(GOOD)
        self.assertEqual(affiliate.razer_inactivity_warning(info, today=TODAY), "")
        self.assertIn("six months", affiliate.razer_inactivity_warning(info, today=dt.date(2027, 4, 1)))


class SiteScan(unittest.TestCase):
    def setUp(self):
        self.cfg = tempfile.NamedTemporaryFile("w", suffix=".json", delete=False)
        json.dump({"merchants": {"razer": GOOD}}, self.cfg)
        self.cfg.close()
        self.old = os.environ.get("AFFILIATES_FILE")
        os.environ["AFFILIATES_FILE"] = self.cfg.name
        self.real_gate = affiliate.razer_gate
        affiliate.razer_gate = lambda info=None, today=None: self.real_gate(info, today=TODAY)

    def tearDown(self):
        affiliate.razer_gate = self.real_gate
        if self.old is None:
            os.environ.pop("AFFILIATES_FILE", None)
        else:
            os.environ["AFFILIATES_FILE"] = self.old
        os.unlink(self.cfg.name)

    link = f'<a href="{URL}" target="_blank" rel="sponsored noopener">Razer store</a>'

    def test_clean_gear_page_passes(self):
        self.assertEqual(sitecheck._razer_compliance("/gear/", f"<p>Headsets</p>{self.link}"), [])

    def test_assets_iframes_and_pixels_blocked_everywhere(self):
        for snippet in ('<img src="https://assets2.razerzone.com/x.png">', '<iframe src="https://www.razer.com/us-en"></iframe>',
                        '<img src="https://imp.pxf.io/pixel.gif" width="1">', '<script src="https://utt.impactradius-event.com/x.js"></script>'):
            self.assertTrue(sitecheck._razer_compliance("/guides/x/", snippet), snippet)

    def test_wrong_page_wording_and_unknown_url(self):
        self.assertTrue(any("only /gear/" in p for p in sitecheck._razer_compliance("/guides/x/", self.link)))
        for words in ("Use coupon RAZER10", "official Razer partner", "20% off today", "código de descuento"):
            self.assertTrue(sitecheck._razer_compliance("/gear/", f"<p>{words}</p>{self.link}"), words)
        other = '<a href="https://example-track.test/handmade?u=x" rel="sponsored">Razer</a>'
        self.assertTrue(any("Impact-generated" in p for p in sitecheck._razer_compliance("/gear/", other)))

    def test_closed_gate_flags_a_live_link(self):
        bad = copy.deepcopy(GOOD)
        bad["contract"]["expires"] = "2026-12-01"
        json.dump({"merchants": {"razer": bad}}, open(self.cfg.name, "w"))
        self.assertTrue(any("gate is closed" in p for p in sitecheck._razer_compliance("/gear/", self.link)))


class ImpactStates(unittest.TestCase):
    def test_pending_approved_locked_reversed_paid_apart(self):
        from studio import revenue
        csv = ("Action Date,Status,Sale Amount,Payout,Locking Date,Paid Date\n"
               "2026-12-01,Pending,50.00,2.50,,\n"
               "2026-12-01,Approved,100.00,5.00,2027-01-15,\n"
               "2026-12-02,Approved,40.00,2.00,2026-12-05,\n"
               "2026-12-02,Approved,60.00,3.00,2026-12-05,2026-12-08\n"
               "2026-12-03,Reversed,80.00,4.00,,\n")
        kind, days, probs = revenue.parse_impact(csv, today=TODAY)
        s = revenue.impact_summary({"imports": {}, "days": {kind: days}})
        self.assertEqual((s["pending"], s["approved"], s["locked"], s["paid"], s["reversed"]), (1, 3, 2, 1, 1))
        self.assertEqual(s["earnings_pending_usd"], 2.5)
        self.assertEqual(s["earnings_locked_usd"], 5.0)
        self.assertEqual(s["earnings_paid_usd"], 3.0)  # only paid is received money


if __name__ == "__main__":
    unittest.main()
