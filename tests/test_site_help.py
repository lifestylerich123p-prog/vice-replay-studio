"""Owner Dec 24 (decision brand-lanes-dec24: "add anything needed including in the webside"): the "Console and PC help"
section, /help/ + /es/ayuda/. Both languages exist and are paired; every section has a source; nothing of Rockstar's in
a title, share card or picture; no product link; the mods page links only to our own or official pages."""
import copy
import html
import json
import os
import re
import tempfile
import unittest
from pathlib import Path

from studio import lanes, sitehelp

ROOT = Path(__file__).resolve().parent.parent
SITE = Path(os.environ.get("VICEREPLAY_SITE") or ROOT.parent / "vicereplay-site")
PATHS = {"help/": "es/ayuda/", "help/ps5-fixes/": "es/ayuda/arreglos-ps5/", "help/ps5-settings/": "es/ayuda/ajustes-ps5/",
         "help/ps5-controller/": "es/ayuda/control-ps5/",
         "help/pc-gaming/": "es/ayuda/pc-gaming/", "help/pc-games/": "es/ayuda/juegos-pc/",
         "help/mods-safety/": "es/ayuda/mods-seguros/"}
OFFICIAL_OR_OURS = re.compile(r"(^|\.)(vicereplay\.com|rockstargames\.com|playstation\.com|samsung\.com|asus\.com"
                              r"|help\.steampowered\.com|support\.microsoft\.com|news\.xbox\.com)$")


def text(doc):
    return html.unescape(re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", doc)))


class HelpData(unittest.TestCase):
    def setUp(self):
        self.data = sitehelp.load()

    def test_the_shipped_section_has_no_problems(self):
        self.assertEqual(sitehelp.problems(self.data), [])

    def test_seven_pages_per_language_paired_both_ways(self):
        pairs = sitehelp.alt_pairs(self.data)
        self.assertEqual({k: v for k, v in pairs.items() if k.startswith("help/")}, PATHS)
        self.assertTrue(all(pairs[v] == k for k, v in pairs.items()))

    def test_both_languages_answer_the_same_problems(self):
        for p in self.data["pages"][1:]:
            en, es = p["en"], p["es"]
            self.assertEqual(len(en["sections"]), len(es["sections"]), p["key"])
            self.assertEqual(len(en["faq"]), len(es["faq"]), p["key"])
            self.assertNotEqual(en["title"], es["title"])

    def broken(self, change):
        data = copy.deepcopy(self.data)
        change(data)
        return " | ".join(sitehelp.problems(data))

    def page(self, data, key):
        return next(p for p in data["pages"] if p["key"] == key)

    def test_what_stops_the_build(self):
        cases = {
            "missing": lambda d: self.page(d, "pc-gaming").pop("es"),
            "has no source": lambda d: self.page(d, "ps5-fixes")["en"]["sections"][0].update(src=[]),
            "unknown source": lambda d: self.page(d, "ps5-fixes")["en"]["sections"][0].update(src=["nope"]),
            "title uses 'GTA 6'": lambda d: self.page(d, "pc-gaming")["en"].update(title="GTA 6 at 144 Hz"),
            "card uses": lambda d: self.page(d, "mods-safety")["es"].update(card=["MODS DE GTA 6", "REGLAS"]),
            "isn't one of our drawings": lambda d: d["pictures"].update(shot=["../official/lucia.jpg", 0.5, 1.5]),
            "doesn't say it is our drawing": lambda d: self.page(d, "ps5-fixes")["en"]["sections"][0]["pic"].__setitem__(1, "A controller"),
            "affiliate link": lambda d: self.page(d, "ps5-controller")["en"]["sections"][0]["blocks"].append(
                {"p": '<a href="https://www.amazon.com/dp/X?tag=y">Buy one</a>'}),
            "mods-rules.md rule 3": lambda d: self.page(d, "mods-safety")["en"]["sections"][0]["blocks"].append(
                {"p": '<a href="https://example.com/mods">mods</a>'}),
            "source shacknews links to": lambda d: d["sources"]["shacknews"].update(
                link=True, en={"name": "x", "url": "https://www.shacknews.com/a"}, es={"name": "x", "url": "https://www.shacknews.com/a"}),
            "used twice": lambda d: self.page(d, "pc-gaming")["en"].update(path="help/ps5-fixes/"),
            "outside the section": lambda d: self.page(d, "pc-gaming")["en"].update(path="guides/pc/"),
        }
        for words, change in cases.items():
            with self.subTest(words):
                self.assertIn(words, self.broken(change))

    def test_mods_page_follows_the_rules(self):
        """content/mods-rules.md: the exact GTA 6 sentence, nothing promised, the news articles named but not linked."""
        p = self.page(self.data, "mods-safety")
        en, es = json.dumps(p["en"], ensure_ascii=False), json.dumps(p["es"], ensure_ascii=False)
        self.assertIn("We found no official GTA 6 mods. What is going around is unofficial and can cost you your account.", en)
        self.assertIn("No encontramos mods oficiales de GTA 6. Lo que circula no es oficial y puede costarte la cuenta.", es)
        self.assertNotRegex(en + es, r"https?://|nexusmods|vortex|script hook|openiv|cheat engine")
        for sid in ("shacknews", "gamesradar", "pcgamer"):
            self.assertFalse(self.data["sources"][sid].get("link", True))

    def test_never_says_we_tested(self):
        words = " ".join(sitehelp._strings(self.data["pages"])).lower()
        self.assertNotRegex(words, r"\bwe (have )?tested\b|\bwe tried\b|\b(lo|la|los|las) probamos\b|(?<!no )los hemos probado")
        for p in self.data["pages"]:
            self.assertRegex(p["en"]["from"], "not tested by us")
            self.assertRegex(p["es"]["from"], "no los hemos probado nosotros|sin pruebas nuestras")

    def test_two_erasing_options_named_the_same_everywhere(self):
        """The one mistake that would cost a reader their saves: which Safe Mode options erase data."""
        for lang, yes, names in (("en", "YES", {"Reset PS5", "Reset PS5 (Reinstall System Software)"}),
                                 ("es", "SÍ", {"Restablecer PS5", "Restablecer PS5 (reinstalar el software del sistema)"})):
            c = self.page(self.data, "ps5-fixes")[lang]
            rows = [r for s in c["sections"] for b in s["blocks"] if "table" in b for r in b["table"]["rows"]]
            self.assertEqual(len(rows), 8)
            self.assertEqual({r[0] for r in rows if yes in r[2]}, names)
            answer = " ".join(a for q, a in c["faq"] if "Safe Mode" in q or "modo seguro" in q)
            self.assertTrue(all(n in answer for n in names), answer)


class HelpBuild(unittest.TestCase):
    """The pages as the builder receives them, written to a throwaway folder."""
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.pages = {}

        def page(path, title, desc, body, image=None, jsonld=None, lang="en", canonical=None):
            cls.pages[path] = {"title": title, "desc": desc, "body": body, "image": image, "jsonld": jsonld, "lang": lang}
        cls.urls = sitehelp.build(cls.tmp.name, page)

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_every_page_is_written_and_listed(self):
        self.assertEqual(set(self.pages), set(PATHS) | set(PATHS.values()))
        self.assertEqual([u for u, _ in self.urls], list(self.pages))
        for path, p in self.pages.items():
            self.assertEqual(p["lang"], "es" if path.startswith("es/") else "en")

    def test_pictures_and_cards_are_ours_and_exist(self):
        for path, p in self.pages.items():
            self.assertRegex(p["image"], r"^https://vicereplay\.com/og/help-[a-z0-9-]+\.jpg$")
            for src in re.findall(r'(?:src|srcset)="([^"]+)"', p["body"]) + [p["image"].replace(sitehelp.DOMAIN, "")]:
                for one in (x.split()[0] for x in src.split(",")):
                    self.assertRegex(one, r"^/(og/help-|img/help/)", path)
                    self.assertTrue((Path(self.tmp.name) / one.lstrip("/")).exists(), one)
            for img in re.findall(r"<img[^>]+>", p["body"]):
                self.assertRegex(img, r'width="\d+" height="\d+"')
                self.assertRegex(img, r'alt="(Our drawing|Dibujo propio): ')

    def test_no_gta_in_titles_and_only_one_line_on_the_pc_page(self):
        for path, p in self.pages.items():
            for field in ("title", "desc"):
                self.assertIsNone(lanes.GTA.search(p[field]), f"{path} {field}")
            for h in re.findall(r"<h[12][^>]*>(.*?)</h[12]>", p["body"]):
                self.assertNotRegex(h, r"(?i)\bgta\b|grand theft", path)
            if "mods" not in path:
                n = len(re.findall("GTA", text(p["body"])))
                self.assertEqual(n, 1 if "pc-gaming" in path else 0, path)
        self.assertIn('href="/guides/gta-6-pc-release-date/"', self.pages["help/pc-gaming/"]["body"])
        self.assertIn('href="/es/guias/gta-6-pc/"', self.pages["es/ayuda/pc-gaming/"]["body"])

    def test_links_are_official_or_ours_and_never_affiliate(self):
        for path, p in self.pages.items():
            self.assertIsNone(sitehelp.SHOP.search(p["body"]), path)
            for host in re.findall(r'href="https?://([^/"]+)', p["body"]):
                self.assertRegex(host, OFFICIAL_OR_OURS, path)
                if "mods" in path:
                    self.assertTrue(lanes.MOD_LINKS_OK.search(host), f"{path}: {host}")

    def test_every_section_shows_its_source_and_the_day_it_was_read(self):
        for path, p in self.pages.items():
            body, es = p["body"], path.startswith("es/")
            if path not in ("help/", "es/ayuda/"):
                for sec in re.split(r"(?=<h2 id=)", body.split('<h2 id="faq"')[0])[1:]:
                    self.assertRegex(sec, r'<p class="sources">(Source|Fuente): \S', path)
            self.assertIn(sitehelp.nice_date(sitehelp.load()["checked"], "es" if es else "en"), body.split('<div class="sources">')[1])
            self.assertRegex(text(body), "canal independiente, no afiliado con" if es else "independent channel, not affiliated with")

    def test_a_source_read_on_another_day_says_so(self):
        data = sitehelp.load()
        late = {i for i, s in data["sources"].items() if s.get("read")}
        self.assertTrue(late)
        for lang, word in (("en", "read on December 28, 2026"), ("es", "leída el 28 de diciembre de 2026")):
            box = sitehelp.sources_box(["warranty", "pair"], data, lang)
            self.assertEqual(box.count(word), 1)
            self.assertIn(sitehelp.T[lang]["other"].split("{date}")[1], box)
            self.assertNotIn(sitehelp.T[lang]["other"].split("{date}")[1], sitehelp.sources_box(["pair"], data, lang))

    def test_front_page_links_to_the_exact_section(self):
        for hub in ("help/", "es/ayuda/"):
            links = re.findall(r'<a class="item" href="/([^"#]+)#([^"]+)"', self.pages[hub]["body"])
            self.assertGreater(len(links), 20)
            for path, anchor in links:
                self.assertIn(f'<h2 id="{anchor}">', self.pages[path]["body"], f"{hub} -> {path}#{anchor}")

    def test_structured_data_matches_the_visible_text(self):
        for path, p in self.pages.items():
            kinds = [b["@type"] for b in p["jsonld"]]
            self.assertNotIn("HowTo", kinds)
            self.assertIn("BreadcrumbList", kinds)
            seen = text(p["body"])
            for b in p["jsonld"]:
                if b["@type"] == "FAQPage":
                    for q in b["mainEntity"]:
                        self.assertIn(q["name"], seen)
                        self.assertIn(q["acceptedAnswer"]["text"], seen)

    def test_search_rows(self):
        for lang, prefix in (("en", "/help/"), ("es", "/es/ayuda/")):
            rows = sitehelp.search_items(lang)
            self.assertEqual(sum(r[0] == "guide" for r in rows), 7)
            self.assertTrue(all(r[3].startswith(prefix) for r in rows))
            self.assertTrue(all(r[3].endswith("#faq") for r in rows if r[0] == "answer"))
            self.assertTrue(all(sitehelp.T[lang]["section"] == r[1] for r in rows if r[0] == "guide"))


class BuilderHooks(unittest.TestCase):
    """The builder calls the module (read as text: importing tools/site_guides.py would build the site)."""
    def test_hooks(self):
        src = (ROOT / "tools/site_guides.py").read_text()
        for call in ("ALT.update(_help.alt_pairs())", "HELP_PAGES = _help.build(SITE, page, STUDIO)", "urls += HELP_PAGES",
                     "items += _help.search_items(lang)", '_help.hub_line("es")', '_help.hub_line("en")',
                     '_help.link_item("en")', '_help.link_item("es")'):
            self.assertEqual(src.count(call), 1, call)


@unittest.skipUnless((SITE / "help/index.html").exists(), "built site with the help section not present")
class BuiltSite(unittest.TestCase):
    def read(self, path):
        return (SITE / path / "index.html").read_text()

    def test_pairs_canonicals_and_sitemaps(self):
        en_map, es_map = (SITE / "sitemap.xml").read_text(), (SITE / "sitemap-es.xml").read_text()
        for en, es in PATHS.items():
            for path, other, lang in ((en, es, "en"), (es, en, "es")):
                doc, url = self.read(path), f"https://vicereplay.com/{path}"
                self.assertIn(f'<html lang="{lang}"', doc)
                self.assertIn(f'<link rel="canonical" href="{url}">', doc)
                self.assertIn(f'href="https://vicereplay.com/{other}"', doc.split("</head>")[0])
                self.assertIn(f"<loc>{url}</loc>", en_map)  # sitemap.xml lists every page, sitemap-es.xml the Spanish ones
                self.assertEqual(f"<loc>{url}</loc>" in es_map, lang == "es")
                self.assertRegex(doc, r'property="og:image" content="https://vicereplay\.com/og/help-')
                self.assertIn("Rockstar Games", doc)  # the site's own "not affiliated" footer line

    def test_nothing_else_of_rockstars_on_the_page(self):
        for path in [*PATHS, *PATHS.values()]:
            imgs = re.findall(r'<img[^>]+src="([^"]+)"', self.read(path))
            self.assertTrue(imgs and all(re.match(r"/(og/help-|img/help/|img/g/)", i) for i in imgs), f"{path}: {imgs}")  # /img/g/ = studio/siteart, drawn in code

    def test_visitors_can_find_it(self):
        self.assertIn('href="/help/"', self.read("guides"))
        self.assertIn('href="/es/ayuda/"', self.read("es/guias"))
        self.assertIn('href="/help/"', self.read("links"))
        self.assertIn('href="/es/ayuda/"', self.read("links"))
        self.assertNotIn('href="/help/', (SITE / "index.html").read_text())  # GTA 6 stays the home page's only subject
        for lang, paths in (("en", PATHS), ("es", PATHS.values())):
            urls = {i[3] for i in json.loads((SITE / f"js/search-{lang}.json").read_text())["items"]}
            self.assertTrue(all("/" + p in urls for p in paths), lang)


if __name__ == "__main__":
    unittest.main()
