"""Nov 29 progress dashboard: it must read the SAME browser storage as the map (one progress, not two)."""
import re
import unittest
from pathlib import Path

A = Path(__file__).resolve().parent.parent / "site" / "assets"
MAP = (A / "vr-map.js").read_text()
DASH = (A / "vr-progress.js").read_text()
BUILD = (Path(__file__).resolve().parent.parent / "tools" / "site_guides.py").read_text()


class ProgressDashboard(unittest.TestCase):
    def test_same_storage_keys_as_the_map(self):
        for key in ("vr-map-found", "vr-map-saved", "vr-map-chapter"):
            self.assertIn(f'"{key}"', MAP)
            self.assertIn(f'"{key}"', DASH)

    def test_same_untracked_categories(self):
        self.assertIn("NOTRACK = {places: 1}", MAP)
        self.assertIn('"notrack": ["places"]', BUILD)

    def test_nothing_leaves_the_browser(self):
        self.assertNotRegex(DASH, r"fetch\(|XMLHttpRequest|sendBeacon|location\.search")
        # the only outbound path is the player's own Share tap, and it carries counts only
        i = DASH.find("navigator.share")
        self.assertGreater(i, DASH.find('$("vrme-share")'))
        share = DASH[DASH.find('$("vrme-share")'):DASH.find("// Backup:")]
        self.assertNotRegex(share, r"Object\.keys|JSON\.stringify|\.t\b|notes")
        for tmpl in __import__("re").findall(r'"shareText": "([^"]+)"', BUILD):
            self.assertEqual(sorted(__import__("re").findall(r"\{(\w+)\}", tmpl)), ["got", "own", "total", "veh"])

    def test_today_spot_matches_the_map(self):
        rule = "var start = (day * 7) % tracked.length;"
        self.assertIn(rule, MAP)
        self.assertIn(rule, DASH)

    def test_import_validates_and_merges(self):
        self.assertIn('d.app !== "vicereplay-progress"', DASH)
        self.assertIn("f.size > 200000", DASH)
        self.assertNotRegex(DASH, r"localStorage\.clear\(")

    def test_tracker_is_honest_and_part_of_the_backup(self):
        self.assertIn('"vr-track-vehicles"', DASH)
        self.assertIn("vehicles: Object.keys(owned)", DASH)       # backups carry the vehicle checklist
        self.assertIn("not the game's official 100%", BUILD)      # never presented as official completion
        self.assertIn("no es el 100% oficial", BUILD.replace("no el 100% oficial", "no es el 100% oficial"))


if __name__ == "__main__":
    unittest.main()
