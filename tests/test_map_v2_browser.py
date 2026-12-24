"""(d) Dec 7 map release in a real browser: Playwright + Chromium (pre-installed for Node), iPhone 13-sized, against the
VR_MAP_V2=1 build served by `python3 -m http.server` from a temp dir (tests/_mapv2_site.py). The checks themselves are
tools/map_v2_check.js (it blocks the analytics beacon and /e/ counters: test runs are never counted).

Skips cleanly when node, the playwright package or its Chromium is missing. axe-core is not installed locally, so no
automated accessibility scan runs (the result says so). Screenshots: $VR_MAP_V2_SHOTS, else the temp build dir."""
import json
import os
import shutil
import socket
import subprocess
import sys
import time
import unittest
from pathlib import Path

from studio import mapv2
from tests import _mapv2_site as S

ROOT = Path(__file__).resolve().parent.parent
CHECK = ROOT / "tools" / "map_v2_check.js"


def chromium_ready():
    node = shutil.which("node")
    if not node:
        return "node is not installed"
    try:
        subprocess.run([node, "-e", "const {chromium}=require('playwright');chromium.launch().then(b=>b.close())"
                        ".catch(e=>{console.error(e.message);process.exit(3)})"], check=True, capture_output=True, timeout=90)
    except (subprocess.CalledProcessError, subprocess.TimeoutExpired, OSError) as e:
        return f"playwright/chromium not available: {getattr(e, 'stderr', b'') or e}"[:300]
    return ""


def free_port():
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def serve(directory):
    port = free_port()
    p = subprocess.Popen([sys.executable, "-m", "http.server", str(port), "--bind", "127.0.0.1", "--directory", str(directory)],
                         stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    for _ in range(100):
        try:
            socket.create_connection(("127.0.0.1", port), timeout=0.2).close()
            return p, f"http://127.0.0.1:{port}"
        except OSError:
            time.sleep(0.05)
    p.kill()
    raise RuntimeError("http.server did not start")


class MapV2InTheBrowser(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        why = chromium_ready()
        if why:
            raise unittest.SkipTest(why)
        b = S.builds()
        cls.servers = []
        try:
            p_on, on = serve(b["on"])
            cls.servers.append(p_on)
            p_off, off = serve(b["off"])
            cls.servers.append(p_off)
            out = Path(os.environ.get("VR_MAP_V2_SHOTS") or (b["tmp"] / "browser"))
            cls.out = out
            run = subprocess.run(["node", str(CHECK), "--base", on, "--old", off, "--out", str(out), "--shots", str(out)],
                                 capture_output=True, text=True, timeout=600)
            res = out / "result.json"
            if not res.exists():
                raise AssertionError("map_v2_check.js wrote no result: " + (run.stderr or run.stdout)[-1500:])
            cls.r = {c["name"]: c for c in json.loads(res.read_text())["checks"]}
        except Exception:
            cls.tearDownClass()
            raise
        cls.reg = {loc["id"]: loc for loc in mapv2.load_registry()["locations"]}

    @classmethod
    def tearDownClass(cls):
        for p in getattr(cls, "servers", []):
            p.kill()
            p.wait()

    def check(self, name):
        c = self.r.get(name)
        self.assertIsNotNone(c, f"check {name} did not run")
        self.assertTrue(c["ok"], f"{name}: {c.get('error')}")
        return c.get("data") or {}

    def test_popup_shows_the_registry_status_in_plain_words_en_and_es(self):
        for lang in ("en", "es"):
            d = self.check(f"popup-{lang}")
            st = self.reg[d["id"]]["status"]
            self.assertEqual(d["status"], st)
            self.assertEqual(d["label"], mapv2.STATUS_LABELS[st][lang])
            self.assertTrue(d["copy"])
            self.assertTrue((self.out / f"map-{lang}-iphone.png").stat().st_size > 20000)

    def test_search_is_accent_insensitive_and_typo_tolerant(self):
        d = self.check("search-es-accents-typo")
        self.assertEqual(d["fillerOnly"], d["all"])
        self.check("search-en-typo")

    def test_full_screen_toggle_works_with_the_api_and_the_css_fallback(self):
        d = self.check("fullscreen")
        self.assertTrue(d["on"]["native"] or d["on"]["css"])
        self.assertTrue(d["fallback"]["css"])

    def test_tap_targets_are_at_least_24_px_when_pins_cluster(self):
        d = self.check("tap-targets")
        self.assertTrue(d["zoomedOut"])
        for k in ("minMarker", "minDot", "minControl", "minPopupButton"):
            self.assertGreaterEqual(d[k], 24, k)

    def test_a_tap_on_overlapping_pins_zooms_in_until_each_pin_is_reachable(self):
        d = self.check("crowded-pin-tap")
        if "note" in d:
            self.skipTest(d["note"])
        self.assertIsNone(d["taps"][0]["popup"])
        # the covered pin itself is hit, or (pins on the very same spot, Dec 23) its "pins here" chooser row opened it
        self.assertTrue(d["taps"][-1]["hitTarget"] or d["taps"][-1].get("chooser"))
        self.assertIn(d["covered"], d["taps"][-1]["popup"])

    def test_pins_on_the_same_spot_open_from_a_pins_here_chooser(self):
        # Dec 23 (docs/proposals/map-overlap-INVESTIGATION.md option C): nothing moves; 44 px rows; found state shown;
        # a row opens the normal popup; the #anchor link and progress are unchanged
        d = self.check("pins-here-chooser")
        if "note" in d:
            self.skipTest(d["note"])
        self.assertGreaterEqual(len(d["rows"]), 2)
        self.assertTrue(all(r["h"] >= 44 for r in d["rows"]))
        rows = {r["n"]: r for r in d["rows"]}
        self.assertTrue(d["anchor"].startswith(d["a"] + ". "))           # #anchor of the stacked pin opens that pin
        self.assertTrue(rows[d["a"]]["found"])                           # marked found -> ✓ in its row
        self.assertFalse(rows[d["b"]]["found"])
        self.assertTrue(d["popup"].startswith(d["b"] + ". "))            # the row opened the other pin's normal popup

    def test_a_tap_zooms_past_4_when_pins_only_separate_there(self):
        # Dec 23 (option B): the tap-to-zoom no longer stops at zoom 4 while the tapped pins are still closer than 24 px
        d = self.check("tap-zoom-past-4")
        if "note" in d:
            self.skipTest(d["note"])
        self.assertLess(d["apartAtZoom4"], 24)
        self.assertGreaterEqual(d["taps"][-1]["apart"], 24)
        self.assertFalse(any(t["chooser"] for t in d["taps"]))
        self.assertEqual(len(d["opened"]), 2)

    def test_copy_link_and_its_fallback(self):
        self.assertTrue(self.check("copy-link")["clip"].endswith("#ufo-abduction"))
        self.assertTrue(self.check("copy-link-fallback")["value"].endswith("#ufo-abduction"))

    def test_shared_pin_links_keep_working(self):
        self.assertEqual(self.check("old-pin-link")["hash"], "#giant-crab")

    def test_approximate_pins_get_a_dashed_ring(self):
        d = self.check("approximate-pin-ring")
        self.assertEqual((d["ring"], d["dot"], d["exact"]), ("dashed", "dashed", "solid"))
        self.assertEqual(d["approxMarkers"], d["approxPins"])     # every approximate pin, and only those
        self.assertIn("(approximate area)", d["title"])

    def test_a_backup_exported_today_imports_into_the_v2_site(self):
        d = self.check("backup-from-today-imports-into-v2")
        self.assertEqual(d["backup"]["app"], "vicereplay-progress")
        self.assertEqual(sorted(d["backup"]["found"]), d["after"]["stored"])

    def test_saved_data_of_the_wrong_shape_never_stops_the_map(self):
        """Dec 7 live audit: "null" / broken text in storage left the map with no pins at all."""
        d = self.check("saved-data-of-the-wrong-shape")
        self.assertGreater(d["markers"], 10)
        self.assertRegex(d["counter"], r"\b1/")

    def test_a_save_the_browser_refuses_is_reported_on_the_map(self):
        """Dec 7 live audit: in a private window / full storage "Mark as found" looked saved but wasn't."""
        d = self.check("failed-save-warns")
        self.assertEqual((d["n"], d["href"]), (1, "/progress/"))

    def test_popups_stay_clear_of_the_map_controls(self):
        """Dec 7 live audit: popups near the top slid under the zoom / full-screen / Layers buttons (phones) and the open
        Layers panel (desktop): place name cut, × and Copy link unreachable."""
        for label in ("phone", "small-phone", "desktop"):
            d = self.check(f"popup-clear-of-controls-{label}")
            self.assertTrue(all(p["closeOk"] and p["titleOk"] and p["inMap"] for p in d["popups"]), label)

    def test_desktop_panel_leaves_the_pins_clickable(self):
        """Dec 7 live audit: on a 1366x900 laptop the always-open Layers panel blocked 27 of 52 pins (42 at 1280x720)."""
        d = self.check("desktop-panel-leaves-the-pins-clickable")
        self.assertLessEqual(d["under"], 2)
        self.assertIn("rab", d["searchOpened"])

    def test_no_console_errors(self):
        self.check("console-errors")

    def test_accessibility_scan_status_is_reported(self):
        d = self.check("axe-core")
        self.assertIn("note", d)


if __name__ == "__main__":
    unittest.main()
