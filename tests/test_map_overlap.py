"""Dec 23 (owner approval; docs/proposals/map-overlap-INVESTIGATION.md options B + C): overlapping map pins.

The build test the investigation proposed: list the pins that still overlap at the map's closest zoom (6). Pins on the
same spot never separate, so the "pins here" chooser is the only way to tap them: the known pairs are listed in
studio/mapoverlap.py KNOWN, and a NEW pair fails here (give one pin a sourced position, or add the pair knowingly).
No pin is ever moved to make room. Fast: no site build (tools/site_guides.py is read as text, never imported); the
browser checks (every pin opens by tapping, the chooser, the zoom past 4) are tools/map_v2_check.js."""
import re
import unittest
from pathlib import Path

from studio import mapoverlap, mappins

ROOT = Path(__file__).resolve().parent.parent
JS = (ROOT / "site/assets/vr-map-v2.js").read_text()
BUILD = (ROOT / "tools/site_guides.py").read_text()


def fmt(pairs):
    return "; ".join(f"#{a['n']} {a['id']} / #{b['n']} {b['id']} ({d} px)" for a, b, d in pairs)


class OverlapAtMaxZoom(unittest.TestCase):
    def test_no_new_pins_overlap_at_the_closest_zoom(self):
        r = mapoverlap.report()
        self.assertEqual(r["new"], [], "pins still closer than 24 px at zoom 6 (only the chooser can open them): "
                         + fmt(r["new"]) + ". Give one a SOURCED position in site/map-pins.json, or add the pair to "
                         "studio/mapoverlap.py KNOWN if they really share the spot. Never a made-up display offset.")

    def test_known_list_has_no_stale_pairs(self):
        self.assertEqual(mapoverlap.report()["stale"], [], "these KNOWN pairs no longer overlap: remove them")

    def test_the_crosstown_pair_from_the_investigation_is_a_known_case(self):
        known = {frozenset({a["id"], b["id"]}) for a, b, _ in mapoverlap.report()["known"]}
        self.assertIn(frozenset({"rideout-customs", "silent-hill-hotel-marbelle-hotel"}), known)


class SharedPositionRule(unittest.TestCase):
    def test_the_site_build_uses_the_same_position_rule(self):
        # one rule for the map and this test, so the test checks exactly what the map shows
        self.assertIn("x, y = mapoverlap.display_xy(p)", BUILD)
        fn = BUILD[BUILD.index("def interactive_map("):BUILD.index("def vehicle_table(")]
        self.assertNotIn("y -= 0.009", fn)
        self.assertIn('"x": x, "y": y,', fn)

    def test_display_xy(self):
        place = next(iter(mappins.PLACES))
        x, y = mappins.where(place)
        self.assertEqual(mapoverlap.display_xy({"at": place}), (round(x, 4), round(y - 0.009, 4)))   # above the label
        self.assertEqual(mapoverlap.display_xy({"at": place, "dx": 0.01}), (round(x + 0.01, 4), round(y, 4)))
        gx, gy = mappins.where("G7")
        self.assertEqual(mapoverlap.display_xy({"at": "G7"}), (round(gx, 4), round(gy, 4)))           # grid cell: as is

    def test_a_new_shared_spot_is_reported(self):
        place = next(iter(mappins.PLACES))
        src = {"pins": [{"id": "a-spot", "at": place, "en": {"t": "A"}}, {"id": "b-spot", "at": place, "en": {"t": "B"}},
                        {"id": "far", "at": "A1", "en": {"t": "Far"}}]}
        r = mapoverlap.report(mapoverlap.points(src))
        self.assertEqual([(a["id"], b["id"]) for a, b, _ in r["new"]], [("a-spot", "b-spot")])
        self.assertIn("NEW", mapoverlap.summary(mapoverlap.points(src)))

    def test_constants_match_the_map(self):
        self.assertIn("maxZoom: 6", JS)
        self.assertEqual(mapoverlap.MAX_ZOOM, 6)
        self.assertRegex(JS, r"\bZ = 5\b")
        self.assertEqual(mapoverlap.NATIVE_ZOOM, 5)
        self.assertIn("var CROWD = 24, CHOOSE_FROM = 4;", JS)
        self.assertEqual(mapoverlap.CROWD_PX, 24)
        self.assertIn('"w": 5775, "h": 7900', BUILD)
        self.assertEqual((mapoverlap.W, mapoverlap.H), (5775, 7900))


class TapRules(unittest.TestCase):
    """The source contract of options B + C (the behaviour itself is checked in a browser)."""

    def test_b_zoom_goes_past_4_but_never_less_than_before(self):
        self.assertIn("Math.min(top, Math.max(Math.min(z + 2, CHOOSE_FROM), to))", JS)   # old floor: +2, up to 4
        self.assertIn("top = map.getMaxZoom()", JS)
        self.assertIn("Math.ceil(room * 4 + 0.01) / 4", JS)                               # whole zoomSnap steps

    def test_c_chooser_from_zoom_4_with_44px_rows_that_open_the_normal_popup(self):
        self.assertIn("if (z >= CHOOSE_FROM) { chooser(m, c.near, e); return true; }", JS)
        self.assertIn('class="vrpickrow" data-pick="', JS)
        self.assertIn("if (pm) pm.openPopup();", JS)
        self.assertRegex(BUILD, r"\.vrpickrow\{[^}]*min-height:44px")
        self.assertIn('here: "pins here: choose one"', JS)
        self.assertIn('here: "pines aquí: elige uno"', JS)

    def test_no_pin_is_ever_moved(self):
        # the only setLatLng is the chooser popup's; markers keep the position the build gave them
        self.assertEqual(len(re.findall(r"setLatLng\(", JS)), 1)
        self.assertIn("L.popup({maxWidth: 260, className: \"vrpickpop\"", JS)
        self.assertRegex(JS, r"L\.popup\(\{[^;]*\}\)\s*\.setLatLng\(m\.getLatLng\(\)\)")

    def test_pin_titles_in_the_chooser_are_escaped(self):
        self.assertIn("esc(p.t)", JS)
        self.assertIn("esc(cat[p.cat].name)", JS)


if __name__ == "__main__":
    unittest.main()
