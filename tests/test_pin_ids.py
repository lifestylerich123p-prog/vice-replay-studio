"""Players' saved progress is keyed by pin id (localStorage). An update may move or rename a pin, never drop its id
(owner Nov 29: "use stable location IDs to protect existing progress during updates")."""
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def live_ids(pins):
    return {p["id"] for p in pins} | {o for p in pins for o in (p.get("old_ids") or []) + (p.get("old") or [])}


class PinIds(unittest.TestCase):
    def test_every_saved_id_still_resolves(self):
        snap = json.loads((ROOT / "content" / "learn" / "pin-ids-snapshot.json").read_text())["ids"]
        pins = json.loads((ROOT / "site" / "map-pins.json").read_text())["pins"]
        self.assertEqual(sorted(set(snap) - live_ids(pins)), [],
                         "a pin id players may have saved disappeared: keep it or list it in the pin's 'old_ids'")

    def test_a_renamed_pin_keeps_its_old_id(self):
        # Nov 30 audit: the source data uses 'old_ids' (tools/site_guides.py maps it to 'old' on the site); the test
        # read only 'old', so the first correct rename would have failed here
        self.assertEqual(live_ids([{"id": "new-name", "old_ids": ["old-name"]}]), {"new-name", "old-name"})

    def test_ids_are_unique(self):
        pins = json.loads((ROOT / "site" / "map-pins.json").read_text())["pins"]
        ids = [p["id"] for p in pins]
        self.assertEqual(len(ids), len(set(ids)))


class OpenDataStaysALead(unittest.TestCase):
    def test_upstream_data_never_reaches_the_site_build(self):
        m = json.loads((ROOT / "content" / "learn" / "opendata-open-gta6-map.json").read_text())
        self.assertIn("LEAD SOURCE ONLY", m["licence"]["use"])
        self.assertEqual(len(m["commit"]), 40)
        self.assertTrue(all(len(f["sha256"]) == 64 for f in m["files"].values()))
        for f in [ROOT / "tools" / "site_guides.py", ROOT / "site" / "map-pins.json", ROOT / "site" / "assets" / "vr-map.js"]:
            self.assertNotIn("opendata", f.read_text().lower(), f)
            self.assertNotIn("fbritoferreira", f.read_text().lower(), f)
        from studio import opendata
        self.assertTrue(str(opendata.STAGING).startswith(str(ROOT / "output")))   # staging is local, never committed
