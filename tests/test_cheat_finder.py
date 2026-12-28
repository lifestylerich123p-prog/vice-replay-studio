"""Dec 27: the cheat list, the finder and the Big view (studio/cheatfinder.py + site/assets/vr-cheats.*): the pages
without a browser, then tools/cheat_check.js on the built site (skips without node, Playwright or a site with the finder)."""
import json
import os
import re
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

from studio import cheatfinder as F, csp, sitelinks

ROOT = Path(__file__).resolve().parents[1]
SITE = Path(os.environ.get("VICEREPLAY_SITE") or ROOT.parent / "vicereplay-site")
JS = (ROOT / "site/assets/vr-cheats.js").read_text()
CSS = (ROOT / "site/assets/vr-cheats.css").read_text()


def page(lang="en", rows=None):
    list_ = F.table(lang, rows).replace("<h2>", '<h2 id="first">', 1)
    return ('<html><head><meta charset="utf-8"></head><body><main><h1>x</h1><nav class="toc"><a href="#first">First</a></nav>'
            + list_ + "</main></body></html>")


class TheList(unittest.TestCase):
    def test_every_cheat_once_with_its_own_link_in_both_languages(self):
        rows = F.cheats()
        ids = [F.cheat_id(c["code"]) for c in rows]
        self.assertEqual(len(set(ids)), len(rows))
        for lang in ("en", "es"):
            doc = F.table(lang)
            self.assertEqual(re.findall(r'id="cheat-([udlr]+)"', doc), re.findall(r'href="#cheat-([udlr]+)"', doc))
            self.assertEqual(sorted(re.findall(r'id="cheat-([udlr]+)"', doc)), sorted(ids))
            self.assertEqual(sorted(re.findall(r">([↑↓←→]+)</a>", doc)), sorted(c["code"] for c in rows))
            self.assertNotIn("<button", doc)   # nothing dead without JavaScript

    def test_saved_ids_come_from_the_arrows_not_the_row(self):
        rows = F.cheats()
        id_of = lambda rs: dict(re.findall(r'id="cheat-([udlr]+)"[^>]*><div class="cheat-n"><b>(.*?)</b>', F.table("en", rs)))
        new = {**rows[0], "en": "A new one", "es": "Uno nuevo", "code": "↓↓↓↓↓↓↓"}
        after = id_of([new] + rows[::-1])
        self.assertEqual({k: v for k, v in after.items() if v != "A new one"}, id_of(rows))
        self.assertEqual(F.cheat_id("↑→↓←"), "urdl")

    def test_a_mistake_in_the_data_stops_the_build(self):
        rows = F.cheats()
        for wrong in ([rows[0], rows[0]], [{**rows[0], "code": "↑ ↓"}], [{**rows[0], "group": "other"}]):
            with self.assertRaises(ValueError):
                F.table("en", wrong)

    def test_text_is_escaped(self):
        c = {**F.cheats()[0], "en": "<img src=x>", "what_en": "a & b"}
        doc = page("en", [c])
        self.assertNotIn("<img", doc)
        self.assertNotIn("</script", F.block("en", [c]).split('class="ct-data">')[1].split("</script>")[0])


class TheFinder(unittest.TestCase):
    def test_words(self):
        self.assertEqual(set(F.T["en"]), set(F.T["es"]))
        used = set(re.findall(r"\bT\.(\w+)", JS)) | {w for m in re.findall(r"T\[on \? \"(\w+)\" : \"(\w+)\"\]", JS) for w in m}
        self.assertEqual(used - set(F.JS_WORDS), set())
        self.assertEqual({k for k in F.JS_WORDS if k not in F.T["en"]}, set())
        self.assertNotRegex(json.dumps(F.T["es"], ensure_ascii=False), r"\b(coche|vosotros|pulsa|mando)\b")
        names = {c["en"] for c in F.cheats()}
        self.assertEqual({k for k in F.SEARCH if k not in names}, set(), "search words for a cheat that isn't in the list")

    def test_the_words_we_suggest_find_something(self):
        code = ("const m=require(process.argv[1]),a=JSON.parse(process.argv[2]);"
                "console.log(JSON.stringify(a.words.map(w=>a.texts.filter(t=>m.finds(m.plain(t),w)).length)))")
        if not shutil.which("node"):
            self.skipTest("node not installed")
        for lang in ("en", "es"):
            more = json.loads(re.search(r'class="ct-data">(.*?)</script>', F.block(lang), re.S)[1])["more"]
            texts = [f'{c[lang]} {c["en"]} {c["what_" + lang]} {more.get(F.cheat_id(c["code"]), "")}' for c in F.cheats()]
            arg = json.dumps({"words": F.T[lang]["ph"].split(", ") + ["zzz"], "texts": texts})
            r = subprocess.run(["node", "-e", code, str(ROOT / "site/assets/vr-cheats.js"), arg], capture_output=True, text=True, check=True)
            found = json.loads(r.stdout)
            self.assertTrue(all(0 < n < len(texts) for n in found[:-1]), (lang, found))
            self.assertEqual(found[-1], 0)

    def test_switch_puts_it_in_and_takes_it_out_cleanly(self):
        with tempfile.TemporaryDirectory() as t:
            site = Path(t)
            before = {}
            for lang, name in F.PAGES.items():
                (site / name).parent.mkdir(parents=True)
                (site / name).write_text(page(lang), encoding="utf-8")
                before[name] = page(lang)
            home = '<li><a class="item" href="/guides/gta-6-cheats/">' + F.HOME_LABEL[1] + "<span></span></a></li>"
            (site / "index.html").write_text(home)
            self.assertEqual(F.install(site, on=True), 2)
            for lang, name in F.PAGES.items():
                doc = (site / name).read_text(encoding="utf-8")
                self.assertEqual(doc.count('id="cheat-finder"'), 1)
                self.assertLess(doc.index('href="#cheat-finder"'), doc.index('href="#first"'))
                self.assertLess(doc.index('id="cheat-finder"'), doc.index('id="cheat-'  + F.cheat_id(F.cheats()[0]["code"])))
                csp_doc = csp.add(doc, True)
                self.assertEqual(csp.problems("/x/", csp_doc), [])
                self.assertNotIn("sha256-", csp_doc)   # no inline script of its own
            self.assertIn(F.HOME_LABEL[0], (site / "index.html").read_text())
            first = {n: (site / n).read_bytes() for n in F.PAGES.values()}
            F.install(site, on=True)
            self.assertEqual(first, {n: (site / n).read_bytes() for n in F.PAGES.values()})
            self.assertEqual(sorted(p.name for p in (site / "js").iterdir()), sorted(F.ASSETS))
            self.assertEqual(F.install(site, on=False), 0)
            self.assertEqual(before, {n: (site / n).read_text(encoding="utf-8") for n in F.PAGES.values()})
            self.assertEqual((site / "index.html").read_text(), home)
            self.assertEqual(list((site / "js").iterdir()), [])

    def test_config(self):
        self.assertIsInstance(json.loads(F.CONFIG.read_text())["enabled"], bool)
        with tempfile.TemporaryDirectory() as t:
            for text, want in (('{"enabled": false}', False), ("{oops", False), ("[]", False), ('{"enabled": true}', True)):
                f = Path(t) / "c.json"
                f.write_text(text)
                self.assertEqual(F.enabled(f), want)
            self.assertFalse(F.enabled(Path(t) / "none.json"))

    def test_script_and_style_stay_on_our_site(self):
        for s in (JS, CSS, F.block("en"), F.block("es")):
            self.assertEqual(set(re.findall(r"https?://[^\s\"')]+", s)) - {"http://www.w3.org/2000/svg"}, set())
        self.assertNotRegex(JS, r"\b(fetch|XMLHttpRequest|sendBeacon|innerHTML|eval)\b")
        self.assertEqual(re.findall(r"(\w+): 1", re.search(r"EVENTS = \{(.*?)\}", JS)[1]), ["cheats"])
        self.assertIn("cheats", sitelinks.EVENTS)
        self.assertNotRegex(F.block("en") + F.block("es"), r"\son\w+=")

    def test_both_privacy_pages_name_what_is_saved(self):
        src = (ROOT / "tools/site_guides.py").read_text()
        self.assertRegex(src, r"<b>Cheat finder:</b>[^\n]*cheats you save[^\n]*best practice times[^\n]*only in this browser")
        self.assertRegex(src, r"<b>Buscador de trucos:</b>[^\n]*trucos que guardas[^\n]*mejores tiempos[^\n]*solo en este navegador")


@unittest.skipUnless(shutil.which("node"), "node not installed")
@unittest.skipUnless((SITE / "js/vr-cheats.js").exists(), "no built site with the finder")
class InTheBrowser(unittest.TestCase):
    def run_part(self, only, at_least):
        r = subprocess.run(["node", str(ROOT / "tools/cheat_check.js"), str(SITE), "--only", only],
                           capture_output=True, text=True, timeout=180, cwd=str(ROOT))
        if r.returncode == 3 or "Cannot find module 'playwright'" in r.stderr:
            self.skipTest("playwright/chromium not available: " + r.stderr[:200])
        res = json.loads(r.stdout.strip().splitlines()[-1])
        self.assertGreaterEqual(len(res), at_least)
        self.assertEqual({k: v for k, v in res.items() if v is not True}, {})

    def test_finding_and_saving(self):
        self.run_part("^find|^search|^save|^nothing saved|^damaged|^storage|arrow keys|two languages|count my", 16)

    def test_big_view_copy_and_practice(self):
        self.run_part("^big view|^copy|^practice|shak", 13)

    def test_links_no_script_and_loading(self):
        self.run_part("^a link|JavaScript|^script missing|loading", 5)

    def test_sizes(self):
        self.run_part("^sizes", 10)


if __name__ == "__main__":
    unittest.main()
