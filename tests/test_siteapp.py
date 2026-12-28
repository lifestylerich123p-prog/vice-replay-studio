"""Installable app layer (studio/siteapp.py, owner Dec 6 'COMPANION APP EXPANSION' #1). These pin the safety rules:
feature counters and campaign redirects are never intercepted, pages are network-first, caches are bounded, updates
wait for the visitor, and one flag rolls everything back."""
import json
import os
import re
import tempfile
import unittest
from pathlib import Path

from studio import siteapp

ROOT = Path(__file__).resolve().parents[1]
HEAD = ('<!doctype html><html lang="{lang}"><head><meta charset="utf-8"><link rel="apple-touch-icon" href="/favicon.png">'
        '<link rel="manifest" href="/site.webmanifest">\n</head><body><main><h1>x</h1></main></body></html>')


class ManifestTest(unittest.TestCase):
    def test_two_apps_one_per_language(self):
        en, es = siteapp.manifest("en"), siteapp.manifest("es")
        self.assertEqual((en["lang"], en["start_url"], en["id"]), ("en", "/", "/"))
        self.assertEqual((es["lang"], es["start_url"], es["id"]), ("es", "/es/", "/es/"))
        for m in (en, es):
            self.assertEqual(m["display"], "standalone")
            self.assertEqual(m["scope"], "/")
            sizes = {(i["sizes"], i["purpose"]) for i in m["icons"]}
            self.assertTrue({("192x192", "any"), ("512x512", "any"), ("512x512", "maskable")} <= sizes)
            self.assertIn("not affiliated" if m is en else "sin relación", m["description"])
            for s in m["shortcuts"]:
                self.assertTrue(s["url"].startswith("/es/") == (m is es) or s["url"] == "/guides/", s)

    def test_shortcuts_point_to_existing_pages(self):
        site = Path(os.environ.get("VICEREPLAY_SITE") or ROOT.parent / "vicereplay-site")
        if not (site / "index.html").exists():
            self.skipTest("no site checkout")
        for lang in ("en", "es"):
            for s in siteapp.manifest(lang)["shortcuts"]:
                self.assertTrue((site / s["url"].strip("/") / "index.html").exists(), s["url"])


class InjectTest(unittest.TestCase):
    def test_language_manifest_icon_and_script_once(self):
        es = siteapp.inject(HEAD.format(lang="es"), "es")
        self.assertIn('<link rel="manifest" href="/es/site.webmanifest">', es)
        self.assertIn('<link rel="apple-touch-icon" href="/icons/apple-touch-icon.png">', es)
        self.assertEqual(es.count('<script src="/js/vr-app.js" defer></script>'), 1)
        self.assertEqual(siteapp.inject(es, "es"), es)  # idempotent: a second build changes nothing
        en = siteapp.inject(HEAD.format(lang="en"), "en")
        self.assertIn('<link rel="manifest" href="/site.webmanifest">', en)

    def test_pages_without_tags_get_them(self):  # hand-made pages (gear, gifts) had no manifest link
        doc = siteapp.inject('<html lang="en"><head><title>t</title></head><body></body></html>', "en")
        for tag in ('rel="manifest"', 'rel="apple-touch-icon"', 'name="theme-color"', "/js/vr-app.js"):
            self.assertIn(tag, doc)

    def test_redirect_pages_untouched(self):
        doc = '<html><head><meta http-equiv="refresh" content="0;url=/"></head></html>'
        self.assertEqual(siteapp.inject(doc, "en"), doc)

    def test_switched_off_pages_lose_the_script(self):
        on = siteapp.inject(HEAD.format(lang="en"), "en")
        off = siteapp.inject(on, "en", enabled=False)
        self.assertNotIn("vr-app.js", off)
        self.assertIn('rel="manifest"', off)


class WorkerRulesTest(unittest.TestCase):
    sw = siteapp.sw_js(True)

    def test_counters_redirects_and_other_sites_pass_through(self):
        self.assertIn(r'if(/^\/(?:e|v)\//.test(u.pathname)||u.pathname==="/sw.js")return;', self.sw)
        self.assertIn('if(u.origin!==self.location.origin)return;', self.sw)
        self.assertIn('if(r.method!=="GET")return;', self.sw)
        self.assertIn('r.headers.get("range")', self.sw)

    def test_pages_and_scripts_are_network_first(self):
        page = re.search(r"function page\(req,u\)\{return fetch\(req\)", self.sw)
        self.assertTrue(page, "pages must try the network first")
        self.assertIn("function netFirst(req,u){return fetch(req)", self.sw)
        self.assertRegex(self.sw, r"\\.\(\?:js\|css\|json")

    def test_only_complete_own_responses_are_kept_and_caches_are_bounded(self):
        self.assertIn('res.type!=="basic"||res.redirected||res.status!==200', self.sw)
        self.assertIn("MAXP=40,MAXF=150", self.sw)
        self.assertIn('SKIN="vr-skin-v1",MAXS=6', self.sw)   # Dec 28: the look's scripts have their own store
        self.assertIn(r"/^\/(?:fonts|icons|skin)\//", self.sw)   # Dec 28: the look's scripts are cache-first too
        self.assertIn("no-store", self.sw)
        self.assertIn('TILES="vr-tiles-v1",MAXT=250', self.sw)   # Dec 27: map tiles can't push the scripts out
        self.assertIn("keep(tile(u)?TILES:FILES,tile(u)?MAXT:MAXF", self.sw)

    def test_a_saved_copy_replaces_server_errors_and_silence_only(self):
        """Dec 27: before, a 503 was shown as it came and a silent connection never fell back to the saved copy."""
        self.assertEqual(self.sw.count("return res.status<500?res:"), 2)
        self.assertRegex(self.sw, r"WAIT=8000;")
        silent = self.sw[self.sw.index("function unlessSilent"):self.sw.index('self.addEventListener("fetch"')]
        self.assertIn("if(hit)ok(hit)", silent)                  # no saved copy: keep waiting for the network
        self.assertNotIn("/offline/", silent)

    def test_home_map_and_progress_are_never_trimmed(self):
        rx = re.compile(re.search(r"var HOMES=/(.+)/;", self.sw).group(1).replace("\\/", "/"))
        bar = [re.search(rf'[,{{]{k}:"([^"]+)"', part).group(1) for part in siteapp.APP_JS.split(":{upd:") for k in "HMP"]
        self.assertEqual(len(bar), 6)
        for u in bar:
            self.assertTrue(rx.match(u), u)
        for u in ("/guides/", "/es/guias/", "/guides/gta-6-cheats/", "/progress/x/"):
            self.assertFalse(rx.match(u), u)
        self.assertIn("if(name===PAGES)ks=ks.filter(", self.sw)

    def test_update_waits_for_the_visitor(self):
        self.assertNotRegex(self.sw.split('addEventListener("message"')[0], r"skipWaiting")
        self.assertIn('if(e.data==="vr-update")self.skipWaiting()', self.sw)
        self.assertIn("if(asked){asked=false;location.reload()}", siteapp.APP_JS)

    def test_version_tracks_the_app_shell_only(self):
        v = siteapp.version()
        self.assertRegex(v, r"^[0-9a-f]{10}$")
        self.assertEqual(v, siteapp.version())
        self.assertIn(f'var V="{v}"', self.sw)

    def test_kill_switch_unregisters_and_clears(self):
        off = siteapp.sw_js(False)
        self.assertIn("self.registration.unregister()", off)
        self.assertIn('k.indexOf("vr-")===0', off)
        self.assertNotIn("addEventListener(\"fetch\"", off)
        self.assertIn("unregister()", siteapp.APP_OFF)


class AppScriptTest(unittest.TestCase):
    def test_privacy_switch_and_once_per_session(self):
        js = siteapp.APP_JS
        self.assertIn('localStorage.getItem("vr-no-count")', js)
        self.assertIn('sessionStorage.getItem("vr-ev-"+n)', js)
        self.assertEqual(set(re.findall(r'ev\("(\w+)"\)', js)), {"install", "standalone", "answer"})

    def test_counted_events_exist(self):
        from studio.sitelinks import EVENTS
        for name in re.findall(r'ev\("(\w+)"\)', siteapp.APP_JS):
            self.assertIn(name, EVENTS)

    def test_the_off_switch_deletes_the_saved_copies_too(self):
        for js in (siteapp.sw_js(False), siteapp.APP_OFF):       # whichever of the two runs first
            self.assertIn('k.indexOf("vr-")===0', js)
            self.assertIn('caches["delete"](k)', js)

    def test_bar_and_notices_sit_above_the_map(self):
        """Dec 27: Leaflet's layers go up to 1000 and covered the Back button; the full-screen map (9999) stays on top."""
        z = [int(x) for x in re.findall(r"\.vr-(?:bar|toast)\{[^}]*z-index:(\d+)", siteapp.APP_JS)]
        self.assertEqual(len(z), 2)
        self.assertTrue(all(1000 < x < 9999 for x in z), z)

    def test_the_first_page_copy_never_asks_for_a_counter(self):
        js = siteapp.APP_JS
        self.assertIn(r"/\.(?:js|css|json|webp|avif|png|jpe?g|svg|woff2)$/i.test(u.pathname))fetch(", js)

    def test_later_is_remembered_only_until_the_tab_closes(self):
        self.assertIn("sessionStorage.setItem(LATER", siteapp.APP_JS)
        self.assertNotRegex(siteapp.APP_JS, r"localStorage\.setItem")   # the app layer writes nothing lasting

    def test_the_continue_line_finds_its_place_on_both_home_pages(self):
        site = Path(os.environ.get("VICEREPLAY_SITE") or ROOT.parent / "vicereplay-site")
        if not (site / "index.html").exists():
            self.skipTest("no site checkout")
        self.assertRegex((site / "index.html").read_text(), r'(?s)class="hact".*?<a class="hbtn(?: ht)?" href="/progress/">(?:(?!</a>).)*?<small>')
        self.assertRegex((site / "es/index.html").read_text(), r'(?s)<li><a href="/es/progreso/">[^<]*</a>[^<]+</li>|class="hact".*?<a class="hbtn ht" href="/es/progreso/">(?:(?!</a>).)*?<small>')
        for page in ("index.html", "es/index.html"):
            self.assertIn('<input type="search" id="vs"', (site / page).read_text())   # the bar's Search opens it

    def test_both_languages(self):
        js = siteapp.APP_JS
        for s in ("Actualizar", "Sin conexión", "Agregar a pantalla de inicio", "Update", "You're offline", "Add to Home Screen"):
            self.assertIn(s, js)


class ApplyTest(unittest.TestCase):
    def test_build_writes_files_and_skips_counters_and_redirects(self):
        site = Path(tempfile.mkdtemp())
        for rel, lang in (("index.html", "en"), ("es/index.html", "es"), ("e/mark/index.html", "en"),
                          ("v/map-yt/index.html", "en")):
            (site / rel).parent.mkdir(parents=True, exist_ok=True)
            (site / rel).write_text(HEAD.format(lang=lang))
        n = siteapp.apply(str(site), str(ROOT))
        self.assertEqual(n, 2)
        for f in ("site.webmanifest", "es/site.webmanifest", "sw.js", "js/vr-app.js", "offline/index.html",
                  "icons/icon-192.png", "icons/icon-512.png", "icons/apple-touch-icon.png"):
            self.assertTrue((site / f).exists(), f)
        self.assertEqual(json.loads((site / "es/site.webmanifest").read_text())["lang"], "es")
        self.assertNotIn("vr-app.js", (site / "e/mark/index.html").read_text())
        self.assertNotIn("vr-app.js", (site / "v/map-yt/index.html").read_text())
        off = (site / "offline/index.html").read_text()
        self.assertIn('content="noindex,nofollow"', off)
        self.assertEqual(off.count('rel="canonical"'), 1)
        self.assertEqual(siteapp.apply(str(site), str(ROOT)), 0)  # second build: nothing to change
        from PIL import Image
        self.assertEqual(Image.open(site / "icons/icon-512.png").size, (512, 512))


if __name__ == "__main__":
    unittest.main()
