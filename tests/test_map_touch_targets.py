"""Dec 7 growth phase, G1 (docs/proposals/map-touch-targets-RECEIPT.md): 44 px targets for the map controls people
tap again and again on a phone (zoom, popup x, Layers, popup buttons, the Layers panel rows), and the popup's action row stays in view when a long popup scrolls.

Fast checks on the source (no site build, and tools/site_guides.py is parsed, never imported). The browser checks
(sizes on iPhone 13 / Pixel 7 / iPhone SE / laptop, all 52 popups, map area under the controls) are in the receipt."""
import ast
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
V2 = (ROOT / "site/assets/vr-map-v2.js").read_text()


def map_v2_css():
    tree = ast.parse((ROOT / "tools/site_guides.py").read_text())
    for node in tree.body:
        if isinstance(node, ast.Assign) and any(getattr(t, "id", "") == "MAP_V2_CSS" for t in node.targets):
            return ast.literal_eval(node.value)
    raise AssertionError("MAP_V2_CSS not found")


CSS = map_v2_css()


def coarse_block():
    m = re.search(r"@media \(pointer:coarse\)\{(.*?\})\}", CSS)
    assert m, "no @media (pointer:coarse) block in MAP_V2_CSS"
    return m.group(1)


class TouchTargets(unittest.TestCase):
    def test_phone_controls_are_44px(self):
        block = coarse_block()
        self.assertIn("#vrmap.leaflet-touch .leaflet-bar a{width:44px;height:44px;line-height:44px}", block)   # zoom
        self.assertIn("#vrmap a.leaflet-popup-close-button{width:44px;height:44px;", block)                   # popup x
        self.assertIn("#vrmap .vrtoggle{min-height:44px}", block)                                             # Layers
        for sel in (".leaflet-popup-content .vrbtn", ".leaflet-popup-content .vrlink", ".leaflet-popup-content .vrfav",
                    ".vrlegend .vrtoday", ".vrlegend .vrsearch", ".vrprog .vrbtn"):
            self.assertIn(sel, block)
        self.assertRegex(block, r"\.vrprog \.vrbtn\{min-height:44px\}")

    def test_layer_rows_are_whole_row_44px_targets(self):
        # axe (WCAG 2.2 SC 2.5.8) flagged the layer checkboxes on phones: 13 px boxes in 20 px rows. Each row is a
        # <label>, so a 44 px row is the target; the box itself is 20 px and never squeezed (flex:none)
        block = coarse_block()
        self.assertIn("#vrmap .vrlegend label{min-height:44px}", block)
        self.assertIn("#vrmap .vrlegend input[type=checkbox]{flex:none;width:20px;height:20px;margin:0}", block)
        # two layer rows to a line, so the open panel barely grows and "Next unfound" stays where it was
        self.assertIn("#vrmap .vrbody>label{display:inline-flex;width:50%;box-sizing:border-box;", block)
        outside = CSS.replace("@media (pointer:coarse){" + block + "}", "")
        self.assertNotIn("label{min-height:44px}", outside)                    # laptop panel unchanged
        self.assertNotIn(".vrbody>label{display:inline-flex", outside)

    def test_closed_layers_button_keeps_its_height(self):
        # the 44 px button replaces the closed panel's padding, so the closed panel is no taller than before (44 px)
        self.assertIn("#vrmap.vrcompact .vrlegend:not(.open){padding-top:0;padding-bottom:0}", coarse_block())

    def test_mouse_sizes_unchanged(self):
        outside = CSS.replace("@media (pointer:coarse){" + coarse_block() + "}", "")
        self.assertNotIn("44px;height:44px;line-height:44px", outside)        # zoom stays Leaflet's 30 px with a mouse
        self.assertIn(".leaflet-popup-content .vrbtn,.leaflet-popup-content .vrlink,.leaflet-popup-content .vrfav"
                      "{min-height:32px;padding:4px 8px}", outside)
        self.assertNotIn("leaflet-popup-close-button", outside)

    def test_popup_actions_are_one_row_that_stays_in_view(self):
        self.assertIn("'<div class=\"vract\">' + (NOTRACK[p.cat] ? \"\" : '<button type=\"button\" class=\"vrbtn\" data-found=", V2)
        row = V2[V2.index("'<div class=\"vract\">'"):]
        row = row[:row.index("</div>\";") + 8]
        for attr in ("data-found", "data-copy", "data-fav"):
            self.assertIn(attr, row)
        self.assertIn(".leaflet-popup-scrolled .vract{position:sticky;bottom:0;background:#fff;", CSS)

    def test_copy_fallback_box_lands_in_the_row(self):
        # copyLink's manual box goes into the button's parent, which is now the action row (visible when it sticks)
        self.assertIn("btn.parentNode.appendChild(box);", V2)


if __name__ == "__main__":
    unittest.main()
