"""Dec 1: a map pin and two scripts called Mile Zero Air Station "southeast of Key Lento"; Rockstar's official map has
it on Goose Key, WEST of Key Lento. "<direction> of <Place>" in pin texts is now checked against the label positions
read off the official map (studio.mappins.PLACES), so a wrong compass direction can't reach the site again."""
import json
import unittest
from pathlib import Path

from studio import mappins

ROOT = Path(__file__).resolve().parent.parent


class Directions(unittest.TestCase):
    def test_the_dec1_error_is_caught_in_both_languages(self):
        self.assertTrue(mappins.direction_problems("Mile Zero Air Station, southeast of Key Lento.", "Mile Zero Air Station"))
        self.assertTrue(mappins.direction_problems("al sureste de Key Lento", "Mile Zero Air Station"))
        self.assertEqual(mappins.direction_problems("on Goose Key, west of Key Lento", "Mile Zero Air Station"), [])
        self.assertEqual(mappins.direction_problems("al oeste de Key Lento", "Mile Zero Air Station"), [])

    def test_inside_an_area_is_not_a_direction_claim(self):
        txt = "starts in the far north of Lummox County by Mount Kalaga"
        self.assertEqual(mappins.direction_problems(txt, "Mount Kalaga"), [])
        self.assertEqual(mappins.direction_problems("en el extremo norte de Lummox County", "Mount Kalaga"), [])

    def test_unknown_places_are_not_judged(self):
        self.assertEqual(mappins.direction_problems("west of Somewhere Else", "Key Lento"), [])
        self.assertEqual(mappins.direction_problems("west of Key Lento", "Not A Printed Label"), [])

    def test_every_map_pin_points_the_right_way(self):
        data = json.loads((ROOT / "site" / "map-pins.json").read_text())
        pins = data.get("pins", data) if isinstance(data, dict) else data
        bad = []
        for p in pins:
            for lang in ("en", "es"):
                bad += [f"{p['id']} ({lang}): {x}" for x in
                        mappins.direction_problems((p.get(lang) or {}).get("d", ""), p.get("at", ""))]
        self.assertEqual(bad, [])


if __name__ == "__main__":
    unittest.main()
