"""Dec 28: Quick jump (studio/quickjump.py), the search in every page's menu. Fast checks without a site build: which pages
get it and where, the off switch, one matcher for both searches (run in Node on the same questions), words in both
languages, size. Then the browser checks (tools/quick_jump_check.js) on the built site; they skip without node, Playwright
or a built site that has it."""
import ast
import gzip
import json
import os
import re
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from studio import csp, mapv2, quickjump as Q

ROOT = Path(__file__).resolve().parents[1]
SITE = Path(os.environ.get("VICEREPLAY_SITE") or ROOT.parent / "vicereplay-site")
BUILD = (ROOT / "tools/site_guides.py").read_text()
JS = (ROOT / "site/assets/vr-jump.js").read_text()
CSS = (ROOT / "site/assets/vr-jump.css").read_text()
VS_JS = next(ast.literal_eval(n.value) for n in ast.parse(BUILD).body
             if isinstance(n, ast.Assign) and getattr(n.targets[0], "id", None) == "VS_JS")
LIVE = mapv2.vs_js_v2(VS_JS)   # as the home page carries it since the map release


def page(lang="en", nav=True, main="<main><h1>x</h1></main>"):
    home = "/es/" if lang == "es" else "/"
    menu = f'<nav><a class="brand" href="{home}">VICE <b>REPLAY</b></a><div class="menu"><a href="/guides/">Guides</a></div></nav>' if nav else ""
    return f'<!doctype html><html lang="{lang}"><head><meta charset="utf-8"><title>t</title>\n</head><body>{menu}{main}</body></html>'


class Pages(unittest.TestCase):
    def setUp(self):
        d = tempfile.TemporaryDirectory()
        self.addCleanup(d.cleanup)
        self.site = Path(d.name)
        out = mock.patch.object(Q, "EXCLUDED", {"guides/gta-6-ps5-pro-worth-it/index.html": "a page in a running test"})
        out.start()
        self.addCleanup(out.stop)
        self.docs = {
            "guides/a/index.html": page(), "es/guias/a/index.html": page("es"), "404.html": page(),
            "index.html": page(nav=False, main='<main class="wrap"><input data-vs="en"></main>'),
            "gear/index.html": page(nav=False, main='<main class="wrap">\n  <a class="brand" href="/" style="x">VICE <b>REPLAY</b></a>\n  <nav>m</nav></main>'),
            "guides/gta-6-ps5-pro-worth-it/index.html": page(), "e/mark/index.html": page(nav=False), "v/ig/index.html": page(),
            "offline/index.html": page(nav=False), "map/index.html": page().replace("<title>", '<meta http-equiv="refresh" content="0;url=/x/"><title>'),
        }
        for f, doc in self.docs.items():
            (self.site / f).parent.mkdir(parents=True, exist_ok=True)
            (self.site / f).write_text(doc)

    def read(self, f):
        return (self.site / f).read_text()

    def test_every_page_with_a_menu_gets_the_button_and_the_home_page_the_keys(self):
        self.assertEqual(Q.install(self.site, LIVE, on=True), 5)
        for f, lang, home in (("guides/a/index.html", "en", "/"), ("es/guias/a/index.html", "es", "/es/"), ("404.html", "en", "/"), ("gear/index.html", "en", "/")):
            doc = self.read(f)
            self.assertEqual(len(re.findall(r'<a class="vrj', doc)), 1, f)
            self.assertIn(f'href="{home}#vs"', doc)                          # without JavaScript: the page with the search box
            self.assertIn(f"<span>{Q.W[lang]['word']}</span></a>", doc)       # the icon is hidden from screen readers, the word isn't
            self.assertLess(doc.index('class="brand"'), doc.index('class="vrj'))
            self.assertEqual(doc.count(f'<script src="/js/vr-jump-{lang}.js" defer></script>'), 1)
        self.assertNotIn('class="vrj', self.read("index.html"))
        self.assertIn("/js/vr-jump-en.js", self.read("index.html"))
        for f in ("guides/gta-6-ps5-pro-worth-it/index.html", "e/mark/index.html", "v/ig/index.html", "offline/index.html", "map/index.html"):
            self.assertEqual(self.read(f), self.docs[f], f)

    def test_twice_changes_nothing_and_off_takes_it_out(self):
        Q.install(self.site, LIVE, on=True)
        once = {f: self.read(f) for f in self.docs}
        Q.install(self.site, LIVE, on=True)
        self.assertEqual({f: self.read(f) for f in self.docs}, once)
        self.assertEqual(Q.install(self.site, LIVE, on=False), 0)
        self.assertEqual({f: self.read(f) for f in self.docs}, self.docs)
        self.assertEqual(list((self.site / "js").glob("vr-jump*")), [])

    def test_quick_links_only_to_pages_that_exist(self):
        self.assertEqual([t["u"] for t in Q.tools("en", self.site)], ["/gear/"])
        for lang in ("en", "es"):
            self.assertEqual(len(Q.TOOLS[lang]), 6)

    def test_no_inline_script_so_the_security_policy_stays(self):
        self.assertEqual(csp.policy(Q.fit(page())), csp.policy(page()))
        self.assertNotRegex(Q.link("en") + Q.head("en"), r"\son\w+=")

    def test_switch_and_place_in_the_build(self):
        with tempfile.TemporaryDirectory() as d:
            f = Path(d) / "x.json"
            self.assertFalse(Q.enabled(f))
            f.write_text('{"enabled": false}')
            self.assertFalse(Q.enabled(f))
        self.assertIsInstance(json.loads(Q.CONFIG.read_text())["enabled"], bool)
        self.assertLess(BUILD.index("fix_lastmod(), "), BUILD.index("_jump.install("))
        self.assertLess(BUILD.index("_jump.install("), BUILD.index("_csp.apply("))

    def test_the_date_rule_does_not_see_the_button(self):
        words = next(x for x in ast.parse(BUILD).body if isinstance(x, ast.FunctionDef) and x.name == "page_words")
        import html
        from studio import passport
        ns = {"_re": re, "html": html, "_passport": passport}
        exec(ast.unparse(words), ns)
        gear = page(nav=False, main='<main class="wrap">\n  <a class="brand" href="/">VICE</a>\n  <nav>m</nav></main>')
        for doc in (page(), page("es"), gear):
            self.assertIn('class="vrj', Q.fit(doc))
            self.assertEqual(ns["page_words"](Q.fit(doc)), ns["page_words"](doc))


class OneMatcher(unittest.TestCase):
    def test_the_file_carries_the_home_searchs_own_lines(self):
        shared = Q.FIND.search(LIVE)[1].strip()
        for name in ("SYN=", "function sc(", "function own(", "function find(", "function load(", "function cut("):
            self.assertIn(name, shared)
        for lang in ("en", "es"):
            js = Q.bundle(lang, ROOT, LIVE)
            self.assertIn(shared, js)
            self.assertNotIn('"@', js)
        for name in ("SYN", "STOP", "e1", "normalize"):   # nothing of it is written a second time
            self.assertNotRegex(JS, rf"\b{name}\b")

    def test_a_changed_home_search_fails_loudly(self):
        with self.assertRaises(SystemExit):
            Q.bundle("en", ROOT, VS_JS.replace("/*find*/", ""))

    @unittest.skipUnless(shutil.which("node"), "node not installed")
    def test_accents_synonyms_one_typo_and_the_word_as_typed(self):
        items = [["guide", "Map", "GTA 6 Safe Codes", "/safe/", "cheat codes for safes"], ["guide", "Tips", "GTA 6 Cheats: all codes", "/cheats/", ""],
                 ["spot", "Shops", "Barnacle Beauties (peluquería)", "/map/#b", "Vice City"], ["place", "Places", "Port Gellhorn", "/map/#p", ""],
                 ["vehicle", "Legendary", "Ocelot Jugular", "/progress/#v", ""], ["guide", "Cars", "Garage guide", "/garage/", ""]] + [
                 ["answer", "Quick", f"Where is the crab {i}?", f"/a/#{i}", "x" * 100 + " " + "y" * 100, "Dec 1"] for i in range(6)]
        asks = {"peluqueria": "/map/#b", "peluqeria": "/map/#b", "jugluar": "/progress/#v", "cochera": "/garage/", "cheats": "/cheats/", "gellhorn map": "/map/#p"}
        for src in (VS_JS, LIVE):
            find = Q.FIND.search(src)[1]
            code = ("var window={},L='en',K=['guide','spot','place','vehicle','answer'],D=null,P=null;" + (Q._typo_rule() if "VRF." in find else "")
                    + "global.fetch=function(){return Promise.resolve({ok:true,json:function(){return Promise.resolve({items:" + json.dumps(items) + "})}})};" + find
                    + "load().then(function(d){console.log(JSON.stringify({r:" + json.dumps(list(asks))
                    + ".map(function(q){return find(d,q,'all')[0].it.u}),crab:find(d,'crab','all').length,only:find(d,'crab','answer').length,"
                      "none:find(d,'zzzz','all').length,stop:ask('the gta 6').length,cut:cut(" + json.dumps(items[-1][4]) + ")}))})")
            r = json.loads(subprocess.run(["node", "-e", code], capture_output=True, text=True, check=True, timeout=60).stdout)
            self.assertEqual(r, {"r": list(asks.values()), "crab": 4, "only": 6, "none": 0, "stop": 0, "cut": "x" * 100 + "…"})

    @unittest.skipUnless(shutil.which("node"), "node not installed")
    def test_the_finished_files_are_valid_javascript(self):
        for lang in ("en", "es"):
            for src in (VS_JS, LIVE):
                subprocess.run(["node", "--check", "-"], input=Q.bundle(lang, ROOT, src), text=True, check=True, capture_output=True)


class WordsAndRules(unittest.TestCase):
    def test_both_languages_say_the_same_things(self):
        self.assertEqual(set(Q.W["en"]), set(Q.W["es"]))
        for k, v in Q.W["en"].items():
            self.assertEqual(type(v), type(Q.W["es"][k]), k)
            self.assertEqual(re.findall(r"\{\w\}", str(v)), re.findall(r"\{\w\}", str(Q.W["es"][k])), k)
        self.assertLessEqual(set(re.findall(r"\bT\.(\w+)", JS)), set(Q.W["en"]))
        self.assertEqual([len(t) for t in Q.TOOLS["en"]], [len(t) for t in Q.TOOLS["es"]])
        self.assertNotRegex(json.dumps([Q.W["es"], Q.TOOLS["es"]], ensure_ascii=False), r"(?i)\b(coche|vosotros|ordenador|móvil)\b")

    def test_nothing_stored_or_sent(self):
        self.assertEqual(re.findall(r"(?:local|session)Storage\.\w+\([^)]*\)", JS), ['sessionStorage.setItem("vr-ans", "1")'])   # the home search's own mark
        self.assertNotRegex(JS, r"\b(XMLHttpRequest|sendBeacon|innerHTML|eval|iframe|cookie)\b|https?://")
        self.assertEqual(re.findall(r"fetch\([^)]*\)", Q.bundle("en", ROOT, LIVE)), ['fetch("/js/search-"+L+".json")'])
        self.assertNotRegex(CSS + Q.CSS, r"url\(|https?://")

    def test_under_6_kb_on_a_normal_page(self):
        """As sent (gzipped): the file plus what the button and its style add to a page that has the site's own style."""
        style = next(ast.literal_eval(n.value) for n in ast.parse(BUILD).body if isinstance(n, ast.Assign) and getattr(n.targets[0], "id", None) == "CSS")
        sent = lambda x: len(gzip.compress(x.encode()))
        for lang in ("en", "es"):
            doc = page(lang).replace("</head>", f"<style>{style}</style></head>")
            self.assertLess(sent(Q.bundle(lang, SITE, LIVE)) + sent(Q.fit(doc)) - sent(doc), 6000, lang)


@unittest.skipUnless(shutil.which("node"), "node not installed")
@unittest.skipUnless((SITE / "js/vr-jump-en.js").exists(), "no built site with quick jump")
class InTheBrowser(unittest.TestCase):
    def run_part(self, only, at_least):
        r = subprocess.run(["node", str(ROOT / "tools/quick_jump_check.js"), str(SITE), "--only", only],
                           capture_output=True, text=True, timeout=180, cwd=str(ROOT))
        if r.returncode == 3 or "Cannot find module 'playwright'" in r.stderr:
            self.skipTest("playwright/chromium not available: " + r.stderr[:200])
        res = json.loads(r.stdout.strip().splitlines()[-1])
        self.assertGreaterEqual(len(res), at_least)
        self.assertEqual({k: v for k, v in res.items() if v is not True}, {})

    def test_opening_results_and_keys(self):
        self.run_part("^open|^same|^keys|^arrows", 8)

    def test_history_map_offline_and_no_script(self):
        self.run_part("^Back|^Escape|^a map|^nothing|^an answer|^the list|^offline|^without|^the page", 10)

    def test_sizes(self):
        self.run_part("^sizes", 6)


if __name__ == "__main__":
    unittest.main()
