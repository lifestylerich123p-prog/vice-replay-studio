"""Owner Nov 30: public location counts come from site/map-pins.json, keep the evidence classes apart (52 pins =
spots to find + official place names) and never call guide-listed spots "verified"."""
import json
import os
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE = Path(os.environ.get("VICEREPLAY_SITE") or ROOT.parent / "vicereplay-site")


def classes():
    pins = json.loads((ROOT / "site/map-pins.json").read_text())["pins"]
    out = {"first": 0, "official": 0, "reported": 0, "unconfirmed": 0}
    for p in pins:
        k = ("first" if p.get("first_hand") else "official" if p["cat"] == "places"
             else "reported" if len(p.get("src") or []) >= 2 else "unconfirmed")
        out[k] += 1
    return pins, out


class PublicCounts(unittest.TestCase):
    def test_the_builder_has_one_classification(self):
        src = (ROOT / "tools/site_guides.py").read_text()
        self.assertEqual(src.count("def pin_class("), 1)
        self.assertIn('m["vs"] = pin_class(p)', src)
        self.assertNotRegex(src, r"\{SPOTS_N\} (verified|cross-checked)")

    @unittest.skipUnless((SITE / "index.html").exists(), "site checkout not present")
    def test_homepage_numbers_match_the_data(self):
        pins, n = classes()
        html = (SITE / "index.html").read_text()
        self.assertIn(f"{n['reported']} spots listed by 2+ guides", html)
        self.assertIn(f"{n['official']} official place names", html)
        self.assertEqual(n["reported"] + n["official"] + n["first"] + n["unconfirmed"], len(pins))
        self.assertNotRegex(html, r"\d+ verified spots")


if __name__ == "__main__":
    unittest.main()
