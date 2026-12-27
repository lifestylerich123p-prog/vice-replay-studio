"""Map pins (owner Nov 29 website directive): stable share links, evidence on every spot, no dangling references."""
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PINS = json.loads((ROOT / "site" / "map-pins.json").read_text())["pins"]


class MapPins(unittest.TestCase):
    def test_every_pin_has_a_unique_permanent_id(self):
        ids = [p.get("id") for p in PINS]
        self.assertTrue(all(ids), "a pin without an 'id'")
        self.assertEqual(len(ids), len(set(ids)), "duplicate pin ids")

    def test_every_published_id_still_opens_a_pin(self):
        published = json.loads((ROOT / "site" / "pin-ids.json").read_text())["ids"]
        live = {p["id"] for p in PINS} | {o for p in PINS for o in p.get("old_ids", [])}
        self.assertEqual([i for i in published if i not in live], [], "a shared #link would stop working")

    def test_new_pins_are_registered(self):
        published = set(json.loads((ROOT / "site" / "pin-ids.json").read_text())["ids"])
        self.assertEqual([p["id"] for p in PINS if p["id"] not in published], [], "add new ids to site/pin-ids.json")

    def test_non_place_pins_cite_two_sources(self):
        weak = [p["id"] for p in PINS if p["cat"] != "places" and len(p.get("src") or []) < 2 and not p.get("first_hand")]
        self.assertEqual(weak, [], "a spot needs 2+ guides (or our own test) before it goes on the map")

    def test_vehicle_and_video_references_point_at_real_pins(self):
        ids = {p["id"] for p in PINS}
        veh = json.loads((ROOT / "site" / "vehicles.json").read_text())["vehicles"]
        self.assertEqual([v["pin"] for v in veh if v.get("pin") and v["pin"] not in ids], [])
        pv = ROOT / "site" / "pin-videos.json"
        if pv.exists():
            self.assertEqual([k for k in json.loads(pv.read_text()).get("pins", {}) if k not in ids], [])

    def test_vehicle_records_never_guess(self):
        veh = json.loads((ROOT / "site" / "vehicles.json").read_text())["vehicles"]
        for v in veh:
            self.assertGreaterEqual(len(v.get("sources") or []), 2, v["id"])
            self.assertTrue(v.get("checked") and v.get("status"), v["id"])
            for k in ("speed", "top_speed", "price", "acceleration"):
                self.assertNotIn(k, v, f"{v['id']}: no invented stats")

    def test_the_ufo_hours_are_the_same_everywhere(self):
        """Dec 27: guides give two hours (after 10 PM / after 2 AM); the map, its FAQ and the easter egg guides said one."""
        for f in ("gta-6-easter-eggs", "secretos-gta-6", "gta-6-map-leonida-places", "mapa-gta-6", "gta-6-secret-missions",
                  "misiones-secretas-gta-6"):
            text = (ROOT / f"site/guides/{f}.json").read_text()
            self.assertGreaterEqual(text.count("2 AM"), 1, f)
            for part in text.split("2 AM")[:-1]:
                self.assertIn("10 PM", part[-90:], f)
        ufo = next(p for p in PINS if p["id"] == "ufo-abduction")
        for lang in ("en", "es"):
            for k in ("d", "when"):
                self.assertIn("10 PM", ufo[lang][k])
                self.assertIn("2 AM", ufo[lang][k])


if __name__ == "__main__":
    unittest.main()
