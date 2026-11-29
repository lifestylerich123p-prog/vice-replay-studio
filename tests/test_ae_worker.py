"""The Analytics Engine Worker draft (tools/ae-worker, NOT deployed) keeps its promises in a local simulation:
fixed events only, nothing personal can be added, only our origin, flood cap, and day totals that match the counter."""
import json
import shutil
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SIM = ROOT / "tools" / "ae-worker" / "sim.mjs"


@unittest.skipUnless(shutil.which("node"), "node not installed")
class AnalyticsEngineSimulation(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        r = subprocess.run(["node", str(SIM)], capture_output=True, text=True, timeout=60, cwd=SIM.parent)
        assert r.returncode == 0, r.stderr
        cls.r = json.loads(r.stdout)

    def test_only_valid_events_from_our_site_are_written(self):
        c = self.r["cases"]
        self.assertEqual((c["valid"], c["valid_es"]), (204, 204))
        for k in ("unknown_event", "extra_key_rejected", "spot_id_rejected", "not_json"):
            self.assertEqual(c[k], 400, k)
        self.assertEqual((c["wrong_origin"], c["no_origin"], c["get_refused"], c["oversized"]), (403, 403, 405, 413))
        self.assertEqual(self.r["written_by_cases"], 2)

    def test_data_point_is_aggregate_only(self):
        p = self.r["point_shape"]
        self.assertEqual(p, {"blobs": ["location_completed", "en", "map"], "doubles": [1], "indexes": ["location_completed"]})
        self.assertLessEqual(self.r["max_fields_in_any_point"], 5)

    def test_flood_is_capped_and_recovers(self):
        f = self.r["flood"]
        self.assertEqual(f["written"], f["cap"])
        self.assertEqual(f["refused"], f["sent"] - f["cap"])
        self.assertEqual(f["next_window"], 204)

    def test_replayed_counter_day_matches(self):
        rp = self.r["replay"]
        names = {"mark": "location_completed", "filter": "filter_selected", "route": "route_requested", "guide": "guide_opened"}
        for k, e in names.items():
            self.assertEqual(rp["worker"].get(e), rp["counter"][k], k)
        self.assertNotIn("tracker_open", rp["worker"])          # not a counter twin: compared with /progress/ page views

    def test_never_deployed_from_here(self):
        txt = (ROOT / "tools" / "ae-worker" / "worker.mjs").read_text()
        self.assertIn("NOT DEPLOYED", txt)
        self.assertFalse(list((ROOT / "tools" / "ae-worker").glob("wrangler*")))   # no deploy config in the repo


if __name__ == "__main__":
    unittest.main()
