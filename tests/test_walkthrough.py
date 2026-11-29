"""Long website walkthrough (owner Nov 29 #5) and the traffic -> revenue funnel (#10-#11): pure parts only, no render."""
import json
import tempfile
import unittest
from pathlib import Path

from studio import funnel, walkthrough, webstats

ROOT = Path(__file__).resolve().parent.parent
EP = json.loads((ROOT / "episodes" / "gta6-map-walkthrough.json").read_text())


class Walkthrough(unittest.TestCase):
    def plan(self, lang):
        n = len(walkthrough.WALKS["map"]["beats"]) + 1
        d = Path(tempfile.mkdtemp())
        return walkthrough.build_plan(EP, lang, "http://127.0.0.1:1", [8.0] * n, d, d / "v.mp4")

    def test_script_covers_every_beat_in_both_languages(self):
        ids = [b["id"] for b in walkthrough.WALKS["map"]["beats"]]
        for lang in ("en", "es"):
            w = EP["walkthrough"][lang]
            self.assertEqual(len(w["lines"]), len(ids) + 1, lang)            # one line per beat + the end card
            self.assertEqual(set(w["captions"]), set(ids), lang)
            self.assertEqual(set(w["chapters"]), set(ids), lang)
            self.assertFalse(walkthrough.FORBIDDEN.search(" ".join(w["lines"] + [w["title"], w["description"]])), lang)
            self.assertLessEqual(len(w["title"]), 60)
            self.assertIn("GTA 6", w["title"])
            self.assertNotIn("amazon.", w["description"])                   # YouTube isn't a listed Associates property
            for u in w["links"]:
                self.assertIn(u, w["description"])
                self.assertRegex(u, r"/v/(map|tracker)-yt-(en|es)/$")      # counted campaign paths, per language
        self.assertIn("vicereplay.com/mapa", EP["walkthrough"]["es"]["end"]["url"])

    def test_plan_is_16x9_and_language_specific(self):
        en, es = self.plan("en"), self.plan("es")
        self.assertEqual([round(v * en["dpr"]) for v in en["viewport"]], [1920, 1080])
        self.assertTrue(en["url"].endswith("/guides/gta-6-map-leonida-places/"))
        self.assertTrue(es["url"].endswith("/es/guias/mapa-gta-6/"))
        search = lambda p: next(a for b in p["beats"] for a in b["actions"] if a["type"] == "type")["text"]  # noqa: E731
        self.assertEqual((search(en), search(es)), ("shoe", "zapatos"))
        prog = next(b for b in es["beats"] if b["id"] == "progress")
        self.assertEqual(prog["camera"]["target"], 'a[href="/es/progreso/"]')
        self.assertTrue(all("GTA 6" not in b["caption"] for b in en["beats"]))   # no-break space, never split

    def test_beat_order_keeps_popups_open(self):
        """Nov 29 render bugs: Mark found closes the popup (Save must come first); a leftover search query or a chapter
        filter hides the pin Next unfound opens (its popup closes), so the search is emptied first and the filters
        (layers, chapter) come after the Next / Share / Today steps."""
        b = walkthrough.WALKS["map"]["beats"]
        ids = [x["id"] for x in b]
        self.assertLess(ids.index("save"), ids.index("found"))
        for later in ("layers", "chapter"):
            for nav in ("next", "share", "today"):
                self.assertLess(ids.index(nav), ids.index(later))
        nxt = next(x for x in b if x["id"] == "next")["actions"]
        self.assertEqual(nxt[0]["type"], "clear")
        self.assertLess(nxt[0]["at"], nxt[1]["at"])

    def test_chapters_start_at_zero_and_are_ten_seconds_apart(self):
        p = self.plan("en")
        lines = walkthrough.chapters(p, EP, "en").splitlines()
        self.assertTrue(lines[0].startswith("0:00 "))
        self.assertGreaterEqual(len(lines), 3)                              # YouTube needs 3+ chapters
        secs = [int(x.split()[0].split(":")[0]) * 60 + int(x.split()[0].split(":")[1]) for x in lines]
        self.assertTrue(all(b - a >= 10 for a, b in zip(secs, secs[1:])))

    def test_card_renderer_refuses_it(self):
        import subprocess
        import sys
        r = subprocess.run([sys.executable, "-m", "studio.make_video", "episodes/gta6-map-walkthrough.json", "--short"],
                           cwd=ROOT, capture_output=True, text=True, timeout=120)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("studio.walkthrough render", r.stdout + r.stderr)


class Funnel(unittest.TestCase):
    def test_stages_keep_sources_apart_and_ordered_is_not_earnings(self):
        site = Path(tempfile.mkdtemp())
        for path, body in (("gear", "tag=vicereplay-20"), ("links", "tag=vicereplay-20"), ("guides/x", "no links"), ("", "tag=vicereplay-20")):
            (site / path).mkdir(parents=True, exist_ok=True)
            (site / path / "index.html").write_text(body)
        self.assertEqual(funnel.buying_guides(site), ["/", "/gear/", "/links/"])
        day = {"window_et": ["2026-11-28T00:00-05:00", "2026-11-29T00:00-05:00"], "complete": True, "read_at_et": "x",
               "sample_interval": 1.0, "exact": True, "page_views": 10, "visits": 8, "bot_page_views": 0,
               "pages": {"/": [5, 5], "/gear/": [3, 2], "/links/": [2, 1]}, "pages_truncated": False,
               "refs": {"": [8, 8]}, "devices": {}, "countries": {}, "clicks": []}
        import datetime as dt
        store = {"days": {"2026-11-28": day}}
        f = funnel.funnel(store, now=dt.datetime(2026, 11, 29, 20, tzinfo=dt.timezone.utc), site=site)
        self.assertEqual(f["buying_guide_page_views"], 3)                   # /gear/ only: home + links counted apart
        self.assertEqual(f["hub_page_views_with_picks"], 7)
        text = "\n".join(funnel.lines(f))
        self.assertIn("ordered items are not earnings", text)
        self.assertIn("Useful tracker interactions: not measured before Nov 29 evening", text)  # no event rows = never 0
        self.assertIn(webstats.ET.key, "America/New_York")


if __name__ == "__main__":
    unittest.main()


class MapPopupButtons(unittest.TestCase):
    def test_popup_buttons_survive_a_rebuilt_popup(self):
        """Nov 29 site bug found by the walkthrough render: typing past a unique search match ("shoe store", "zapatos")
        reopened the popup, Leaflet rebuilt its content and the per-popup click listeners were lost (Mark found, Save
        and Copy link went dead). One capture-phase handler on the map container fixes it for good."""
        js = (ROOT / "site" / "assets" / "vr-map.js").read_text()
        self.assertNotIn('map.on("popupopen"', js)
        self.assertIn('el.addEventListener("click", function (ev) {', js)
        self.assertIn('closest("[data-copy],[data-fav],[data-found]")', js)
        self.assertIn("}, true);", js)                     # capture phase: Leaflet stops clicks bubbling out of popups


class ReleaseGuard(unittest.TestCase):
    def test_release_refuses_uncommitted_code(self):
        """Nov 29 lesson: the suite passed on a working-tree fix that was never committed, and the test went out alone."""
        import subprocess
        from studio import release
        d = Path(tempfile.mkdtemp())
        run = lambda *c: subprocess.run(c, cwd=d, capture_output=True, text=True)  # noqa: E731
        run("git", "init", "-q")
        run("git", "config", "user.email", "t@example.invalid")
        run("git", "config", "user.name", "t")
        (d / "studio").mkdir()
        (d / "studio" / "x.py").write_text("A = 1\n")
        (d / "notes.md").write_text("x\n")
        run("git", "add", "-A")
        run("git", "commit", "-qm", "init")
        self.assertTrue(release.committed(d)[0])
        (d / "notes.md").write_text("y\n")                        # docs/data changes don't block
        self.assertTrue(release.committed(d)[0])
        (d / "studio" / "x.py").write_text("A = 2\n")             # code does
        ok, why = release.committed(d)
        self.assertFalse(ok)
        self.assertIn("studio/x.py", why)
