"""Dec 7 growth phase, G1 (docs/proposals/map-layers-count-RECEIPT.md): the map's "Layers" button counts the pins that
are on the map, not every pin. Before, it said "(52)" while a search hid 51 of them; on phones a one-result search also
closes the panel, so the closed button was the only hint that a filter was on.

Fast checks only (no site build): the label rule runs in Node when it is installed; the wiring is checked in the source.
The browser check (search, no match, layers off/on, EN + ES, iPhone + laptop) is in the receipt."""
import json
import re
import shutil
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
V2 = (ROOT / "site/assets/vr-map-v2.js").read_text()


def function_source(name):
    m = re.search(r"\n  function " + name + r"\(.*?\n  }\n", V2, re.S)
    assert m, name + " not found in vr-map-v2.js"
    return m.group(0)


class LayersCount(unittest.TestCase):
    def test_button_starts_with_every_pin(self):
        self.assertIn("'\">' + layersLabel(D.pins.length) + \"</button>\"", V2)
        self.assertNotIn('T.layers + " (" + D.pins.length + ")', V2)   # the old fixed count is gone

    def test_refresh_counts_the_pins_it_shows(self):
        body = function_source("refresh")
        self.assertIn("if (show) shown++;", body)
        self.assertIn("if (toggle) toggle.textContent = layersLabel(shown);", body)
        # counted from the same "show" that adds/removes the marker, so label and map can't disagree
        self.assertLess(body.index("var show ="), body.index("if (show) shown++;"))
        self.assertLess(body.index("if (show) shown++;"), body.index("if (show && !layers[p.cat].hasLayer(m))"))

    def test_toggle_is_found_once_with_the_legend(self):
        self.assertIn('toggle = box.querySelector(".vrtoggle");', V2)

    @unittest.skipUnless(shutil.which("node"), "node not installed")
    def test_label_rule_in_node(self):
        src = function_source("layersLabel")
        js = ("var T={layers:'Layers & search'}, D={pins:new Array(52)};" + src +
              "console.log(JSON.stringify([layersLabel(52), layersLabel(1), layersLabel(0), layersLabel(40)]));")
        out = json.loads(subprocess.run(["node", "-e", js], capture_output=True, text=True, check=True).stdout)
        self.assertEqual(out, ["☰ Layers & search (52)", "☰ Layers & search (1/52)", "☰ Layers & search (0/52)",
                               "☰ Layers & search (40/52)"])


if __name__ == "__main__":
    unittest.main()
