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
        rule = "var start = (day * 101) % tracked.length;"
        self.assertIn(rule, MAP)
        self.assertIn(rule, DASH)

    def test_every_spot_gets_its_day(self):
        """Dec 31: 7 steps through 63 spots only ever landed on 9 of them. The step must share no divisor with the count."""
        import json
        import math
        from pathlib import Path
        pins = json.loads((Path(__file__).resolve().parent.parent / "site" / "map-pins.json").read_text())["pins"]
        count = sum(1 for p in pins if p["cat"] != "places")
        self.assertGreater(count, 40)
        self.assertEqual(math.gcd(101, count), 1, f"{count} spots")
        self.assertEqual(len({day * 101 % count for day in range(count)}), count)

    def test_import_validates_and_merges(self):
        self.assertIn('d.app !== "vicereplay-progress"', DASH)
        self.assertIn("f.size > 200000", DASH)
        self.assertNotRegex(DASH, r"localStorage\.clear\(")

    def test_saved_progress_is_never_written_from_an_old_copy(self):
        """Dec 27: the map read the lists once and wrote them back whole, erasing marks made meanwhile on the Progress
        page (then Back) or in another tab. tests/test_app_browser.py runs the real thing."""
        v2 = (A / "vr-map-v2.js").read_text()
        for js, redraw in ((v2, "resync()"), (DASH, "render()")):
            self.assertRegex(js, r'window\.addEventListener\("storage", function \(e\) \{ if \(e\.key === null \|\| .*' + re.escape(redraw))
            self.assertIn('window.addEventListener("pageshow", function (e) { if (e.persisted) ' + redraw, js)
        for write in ("save(FAV, fav);", "save(KEY, found);\n      if (!found[id])"):
            i = v2.index(write)
            self.assertIn("fresh();", v2[i - 160:i], write)          # read again right before every write

    def test_the_chapter_menus_match_the_checked_answer(self):
        import json
        ans = json.loads((A.parents[1] / "content/research/2026-12-27/checked-answers.json").read_text())["answers"]["how-many-chapters"]
        self.assertTrue(ans["research"]["answer_en"].startswith("Five chapters"))
        v2 = (A / "vr-map-v2.js").read_text()
        self.assertIn("[1, 2, 3, 4, 5].map(", v2)
        self.assertRegex(BUILD, r"opts = .*range\(1, 6\)")
        for js in (v2, DASH):
            self.assertIn("var LAST = 5;", js)
        self.assertIn("c >= 1 && c <= 7", DASH)                       # a backup made with the old menu still imports

    def test_tracker_is_honest_and_part_of_the_backup(self):
        self.assertIn('"vr-track-vehicles"', DASH)
        self.assertIn("vehicles: Object.keys(owned)", DASH)       # backups carry the vehicle checklist
        self.assertIn("not the game's official 100%", BUILD)      # never presented as official completion
        self.assertIn("no es el 100% oficial", BUILD.replace("no el 100% oficial", "no es el 100% oficial"))


if __name__ == "__main__":
    unittest.main()


class FeatureCounts(unittest.TestCase):
    """Nov 29 (owner: measure real feature use, privacy-preserving; docs/PRIVACY-FEATURE-COUNTS.md)."""

    def test_only_fixed_event_names_ever_leave(self):
        from studio import sitelinks
        for js in (MAP, DASH):
            names = re.findall(r'vrEvent\(([^)]*)\)', js)
            self.assertTrue(names)
            for n in names:
                if n == "name":                                    # the helper's own signature
                    continue
                self.assertRegex(n, r'^"[a-z]+"$')                 # a literal, never a spot id or a number
                self.assertIn(n.strip('"'), sitelinks.EVENTS)
            self.assertIn('f.src = "/e/" + name + "/";', js)       # the only outbound URL: a fixed blank page
            self.assertIn("if (!EVENTS[name] || SENT[name]) return;", js)
            self.assertNotRegex(js, r'localStorage\.setItem\("vr-ev')  # nothing extra stored on the device
            self.assertIn('localStorage.getItem("vr-no-count")', js)  # the visitor's switch wins

    def test_event_pages_carry_nothing_but_the_counter(self):
        from studio import sitelinks
        for n in sitelinks.EVENTS:
            page = sitelinks.event_page(n)
            self.assertIn('content="noindex,nofollow"', page)
            self.assertIn('vr-no-count', page)
            self.assertEqual(re.sub(r"<script>.*?</script>|<!--.*?-->", "", page, flags=re.S).count("<script"), 0)
            self.assertIn("<body></body>", page)

    def test_retired_events_never_leave_and_their_pages_count_nothing(self):
        """Nov 30 privacy inventory: "first" and "catdone" were derived from saved progress -> retired."""
        from studio import sitelinks
        self.assertEqual(set(sitelinks.RETIRED_EVENTS), {"first", "catdone"})
        self.assertFalse(set(sitelinks.RETIRED_EVENTS) & set(sitelinks.EVENTS))
        for js in (MAP, DASH):
            for n in sitelinks.RETIRED_EVENTS:
                self.assertNotIn(f'vrEvent("{n}")', js)
                self.assertNotRegex(js, rf"var EVENTS = \{{[^}}]*\b{n}:")
        for n in sitelinks.RETIRED_EVENTS:
            page = sitelinks.event_page(n)
            self.assertNotIn("cloudflareinsights", page)
            self.assertNotIn("<script", page)
            self.assertIn('content="noindex,nofollow"', page)

    def test_our_own_browser_runs_are_never_counted(self):
        """Nov 30 (owner: "prevent synthetic browser tests from being recorded"): every script that drives a browser
        blocks the counter (or, for the privacy probe, captures it locally)."""
        root = Path(__file__).resolve().parent.parent / "tools"
        for f in sorted(root.glob("*.js")):
            js = f.read_text()
            if "chromium" not in js or "goto(" not in js:
                continue
            self.assertRegex(js, r"route\(/cloudflareinsights", f.name)
            self.assertRegex(js, r"\\/e\\/\[a-z-\]\+", f.name)

    def test_every_page_counter_has_the_switch(self):
        from studio import sitelinks
        self.assertIn('localStorage.getItem("vr-no-count")', sitelinks.BEACON)
        self.assertIn("{CF_LOADER}", BUILD)
        self.assertNotIn("type='module' src='https://static.cloudflareinsights.com", BUILD)
        self.assertIn("Disallow: /e/", BUILD)
        self.assertIn('id="vr-nocount"', BUILD)


class CompanionFeatures(unittest.TestCase):
    """Nov 29 (owner: nearest unfinished spot, route suggestions, category completion, what's left, companion mode)."""

    def test_route_is_labelled_straight_line_not_road_directions(self):
        self.assertIn("Straight-line order between pins, not in-game roads.", MAP)
        self.assertIn("Orden en línea recta entre pines, no por carreteras del juego.", MAP)
        self.assertIn("!(myChap && p.ch && p.ch > myChap)", MAP)     # spoiler-free: never routes into later chapters
        self.assertIn('vrEvent("route")', MAP)

    def test_category_percent_and_whats_left(self):
        self.assertIn('"%)"', DASH)
        self.assertIn("T.left", DASH)
        self.assertIn('"left": "What\'s left"', BUILD)
        self.assertIn('"left": "Lo que falta"', BUILD)

    def test_companion_mode_stores_and_sends_nothing(self):
        part = DASH[DASH.find("mobile companion mode"):DASH.find('window.addEventListener("storage"')]
        self.assertIn('navigator.wakeLock.request("screen")', part)
        self.assertNotIn("localStorage", part)
        self.assertNotIn("vrEvent", part)

    def test_guide_links_only_to_existing_pages(self):
        self.assertIn('os.path.exists(os.path.join(SITE, g[lang].strip("/"), "index.html"))', BUILD)
