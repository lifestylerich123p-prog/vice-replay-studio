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
        self.assertIn("no-store", self.sw)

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
