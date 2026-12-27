import json
import shutil
import tempfile
import unittest
from pathlib import Path

from studio import csp
from studio.sitecheck import check_pins, check_site

D = "https://vicereplay.com"
_TMP = []  # Dec 23 (round 2 review): temp sites were left in /tmp on every run; removed in tearDownModule


def _mkdtemp():
    d = tempfile.mkdtemp(prefix="vr-sitecheck-")
    _TMP.append(d)
    return d


def tearDownModule():
    while _TMP:
        shutil.rmtree(_TMP.pop(), ignore_errors=True)


def page(title, canon, extra="", alts=""):
    lang = "es" if "/es/" in canon or canon.rstrip("/").endswith("/es") else "en"  # Nov 29: lang must match the section
    return (f'<html lang="{lang}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>{title}</title>'
            f'<meta name="description" content="d"><link rel="canonical" href="{D}{canon}">{alts}</head>'
            f'<body>{extra}<footer>As an Amazon Associate I earn from qualifying purchases.</footer></body></html>')


class SiteCheck(unittest.TestCase):
    def build(self, pages, sitemap):
        tmp = Path(_mkdtemp())
        for path, doc in pages.items():
            f = tmp / path.lstrip("/") / "index.html" if path.endswith("/") else tmp / path.lstrip("/")
            f.parent.mkdir(parents=True, exist_ok=True)
            f.write_text(csp.add(doc))   # as the build does last (Dec 27)
        (tmp / "sitemap.xml").write_text("".join(f"<url><loc>{D}{u}</loc></url>" for u in sitemap))
        return tmp

    def test_clean_site_has_no_problems(self):
        alt = lambda: (f'<link rel="alternate" hreflang="en" href="{D}/guides/a/">'
                       f'<link rel="alternate" hreflang="es" href="{D}/es/guias/a/">')
        site = self.build({"/": page("Home", "/", '<a href="/guides/a/">a</a>'),
                           "/guides/a/": page("A", "/guides/a/", alts=alt()),
                           "/es/guias/a/": page("A es", "/es/guias/a/", alts=alt())},
                          ["/", "/guides/a/", "/es/guias/a/"])
        r = check_site(site)
        self.assertEqual(r["problems"], [])
        self.assertEqual(r["indexable"], 3)

    def test_broken_link_missing_hreflang_and_untagged_amazon(self):
        site = self.build({"/": page("Home", "/", '<a href="/guides/gone/">x</a>'
                                     '<a href="https://www.amazon.com/dp/B0TEST">buy</a>'
                                     '<a href="https://amzn.to/abc">short</a>',
                                     alts=f'<link rel="alternate" hreflang="es" href="{D}/es/missing/">')}, ["/"])
        text = " | ".join(check_site(site)["problems"])
        self.assertIn("broken link / -> /guides/gone/", text)
        self.assertIn("hreflang es on / points to a missing page", text)
        self.assertIn("without tag=vicereplay-20", text)
        self.assertIn("not a direct amazon.com link", text)

    def test_homepages_must_name_each_other(self):
        # Dec 8 search audit: / and /es/ had no hreflang pair while every guide pair did
        pair = (f'<link rel="alternate" hreflang="en" href="{D}/"><link rel="alternate" hreflang="es" href="{D}/es/">'
                f'<link rel="alternate" hreflang="x-default" href="{D}/">')
        unpaired = self.build({"/": page("Home", "/", '<a href="/es/">es</a>'), "/es/": page("Inicio", "/es/", '<a href="/">en</a>')},
                              ["/", "/es/"])
        self.assertIn("homepage / has no hreflang link to /es/", " | ".join(check_site(unpaired)["problems"]))
        paired = self.build({"/": page("Home", "/", '<a href="/es/">es</a>', alts=pair),
                             "/es/": page("Inicio", "/es/", '<a href="/">en</a>', alts=pair)}, ["/", "/es/"])
        self.assertFalse([x for x in check_site(paired)["problems"] if "homepage" in x])

    def test_wrong_language_and_late_or_missing_disclosure(self):
        es_in_english = page("A es", "/es/guias/a/").replace('<html lang="es">', '<html lang="en">')
        link = '<a href="https://www.amazon.com/dp/B0TEST?tag=vicereplay-20">buy</a>'
        no_disc = page("B", "/guides/b/", link).replace("As an Amazon Associate I earn from qualifying purchases.", "")
        site = self.build({"/es/guias/a/": es_in_english, "/guides/a/": page("A", "/guides/a/", link),
                           "/guides/b/": no_disc}, ["/es/guias/a/", "/guides/a/", "/guides/b/"])
        r = check_site(site)
        text = " | ".join(r["problems"])
        self.assertIn("doesn't match the section of /es/guias/a/", text)
        self.assertIn("without the Amazon Associates disclosure on /guides/b/", text)
        self.assertIn("disclosure comes after the first affiliate link on /guides/a/", " | ".join(r["warnings"]))

    def test_non_reciprocal_hreflang_and_secret(self):
        site = self.build({"/guides/a/": page("A", "/guides/a/",
                                              alts=f'<link rel="alternate" hreflang="es" href="{D}/es/guias/a/">'),
                           "/es/guias/a/": page("A es", "/es/guias/a/", alts="<!-- no link back -->"),
                           "/js/x.js": 'const k = "AIza' + "A" * 35 + '";'}, ["/guides/a/", "/es/guias/a/"])
        text = " | ".join(check_site(site)["problems"])
        self.assertIn("hreflang not reciprocal", text)
        self.assertIn("secret-looking string", text)

    def test_cut_claim_on_site_is_a_problem(self):
        import studio.sitecheck as sc
        tmp = Path(_mkdtemp())
        (tmp / "content" / "learn").mkdir(parents=True)
        (tmp / "content" / "learn" / "cut-claims.json").write_text(json.dumps({"claims": [{"phrase": "Benny Moré"}]}))
        site = self.build({"/": page("Home", "/", "<p>On the radio: Benny Mor&eacute;</p>")}, ["/"])
        old, sc.ROOT = sc.ROOT, tmp
        try:
            text = " | ".join(check_site(site)["problems"])
        finally:
            sc.ROOT = old
        self.assertIn("cut claim still on the site: 'Benny Moré'", text)

    def test_cut_claim_variant_on_site_is_a_problem(self):
        # Dec 7: the cut Moses claim was live only in other words ("right next to his garage", "junto a su taller")
        import studio.sitecheck as sc
        tmp = Path(_mkdtemp())
        (tmp / "content" / "learn").mkdir(parents=True)
        (tmp / "content" / "learn" / "cut-claims.json").write_text(json.dumps({"claims": [
            {"phrase": "stolen too close to his garage", "variants": ["junto a su taller", ""]}]}))
        site = self.build({"/": page("Home", "/", "<p>No lo robes junto a su taller.</p>")}, ["/"])
        old, sc.ROOT = sc.ROOT, tmp
        try:
            text = " | ".join(check_site(site)["problems"])
        finally:
            sc.ROOT = old
        self.assertIn("cut claim still on the site: 'junto a su taller'", text)
        self.assertNotIn("'stolen too close to his garage'", text)

    def cut_problems(self, claims, pages, extra=None):
        import studio.sitecheck as sc
        tmp = Path(_mkdtemp())
        (tmp / "content" / "learn").mkdir(parents=True)
        (tmp / "content" / "learn" / "cut-claims.json").write_text(json.dumps({"claims": claims}, ensure_ascii=False))
        site = self.build(pages, list(pages))
        for rel, body in (extra or {}).items():
            (site / rel).parent.mkdir(parents=True, exist_ok=True)
            (site / rel).write_text(csp.add(body))
        old, sc.ROOT = sc.ROOT, tmp
        try:
            return [p for p in check_site(site)["problems"] if p.startswith("cut claim")]
        finally:
            sc.ROOT = old

    def test_cut_claim_in_bold_nbsp_curly_quotes_or_line_breaks_is_found(self):
        # Dec 22 (audit F6): tags became spaces and nothing was normalized, so these were all reported clean
        claims = [{"phrase": "first hunt pays $500"}, {"phrase": "twice the size of Los Santos"},
                  {"phrase": "GTABase <b>14"}, {"phrase": "tracker can't be removed"},
                  {"phrase": "stolen right by his garage"}, {"phrase": "paga <b>500 dólares</b>"}]
        body = ("<p>The first hunt pays <b>$500</b>.</p><p>Vice City is twice the size of\n Los Santos.</p>"
                "<p>GTABase <b>14</b> spots.</p><p>The tracker can’t be removed.</p>"
                "<p>Cars stolen&nbsp;right by his garage.</p><p>La caza paga <b>500 dolares</b>.</p>")
        got = " | ".join(self.cut_problems(claims, {"/": page("Home", "/", body)}))
        for c in claims:
            self.assertIn(repr(c["phrase"]), got)

    def test_cut_claim_paraphrase_found_by_its_keywords(self):
        # Dec 22 (audit F1): the jets pin said "north half of Mile Zero Air Station", the entry "north half of the base"
        claims = [{"phrase": "north half of the base", "keywords": ["north half", "mitad norte", "Mile Zero"]}]
        pages = {"/": page("Home", "/", "<p>Fighter jets are parked in the north half of Mile Zero Air Station.</p>"),
                 "/es/": page("Inicio", "/es/", "<p>Los cazas están en la <b>mitad norte</b> de Mile Zero Air Station.</p>"),
                 "/guides/a/": page("A", "/guides/a/", "<p>Mile Zero Air Station is on Goose Key.</p>")}
        got = " | ".join(self.cut_problems(claims, pages))
        self.assertIn("(keywords north half + mile zero)' on / (", got)
        self.assertIn("(keywords mitad norte + mile zero)' on /es/ (", got)
        self.assertNotIn("/guides/a/", got)

    def test_search_index_and_feed_are_checked(self):
        # Dec 22 (audit F6): js/search-*.json and feed.xml are public text too
        claims = [{"phrase": "storm drain", "variants": ["desagüe"]}]
        extra = {"js/search-es.json": json.dumps({"items": [["guide", "Guías", "Tortugas", "/es/x/", "Están en un desagüe."]]}),
                 "feed.xml": "<rss><item><description>Look in the &lt;b&gt;storm drain&lt;/b&gt;.</description></item></rss>"}
        got = " | ".join(self.cut_problems(claims, {"/": page("Home", "/", "<p>Clean.</p>")}, extra))
        self.assertIn("'desagüe' on /js/search-es.json", got)
        self.assertIn("'storm drain' on /feed.xml", got)

    def test_pins_need_two_sources_unless_official(self):
        f = Path(_mkdtemp()) / "pins.json"
        f.write_text(json.dumps({"cats": [{"id": "eggs"}, {"id": "places"}], "pins": [
            {"cat": "places", "at": "Vice City", "src": ["Rockstar Games"], "en": {"t": "Vice City"}, "es": {"t": "VC"}},
            {"cat": "eggs", "at": "G7", "src": ["one guide"], "en": {"t": "Egg"}, "es": {"t": "Huevo"}},
            {"cat": "nope", "at": "G8", "src": ["a", "b"], "en": {"t": "X"}, "es": {"t": "X"}}]}))
        out = " | ".join(check_pins(f))
        self.assertNotIn("Vice City", out)
        self.assertIn("map pin Egg: 1 source(s)", out)
        self.assertIn("unknown category nope", out)

    def test_orphan_and_weak_pages_are_warned(self):
        site = self.build({"/": page("Home", "/", '<a href="/guides/a/">a</a>'),
                           "/guides/a/": page("A", "/guides/a/", '<a href="/guides/b/">b</a>'),
                           "/guides/b/": page("B", "/guides/b/"),
                           "/guides/lost/": page("Lost", "/guides/lost/"),
                           "/v/x/": page("X", "/guides/lost/", '<a href="/guides/lost/">go</a>')},
                          ["/", "/guides/a/", "/guides/b/", "/guides/lost/"])
        r = check_site(site)
        text = " | ".join(r["warnings"])
        self.assertIn("orphan page (0 internal links in): /guides/lost/", text)  # /v/ redirects don't count
        self.assertIn("weakly linked page (1 internal link in): /guides/b/", text)
        self.assertNotIn("page ( ", text)
        self.assertFalse(any(u == "/" for _, u in r["weakly_linked"]))


# a map page as the site build writes it: the map div + its own pin data, which vr-map(-v2).js reads for #<pin id>
MAP_PAGE = ('<div id="vrmap"></div><h2 id="how-to-use">How</h2><script type="application/json" id="vrpins">'
            + json.dumps({"lang": "en", "pins": [{"n": 1, "id": "crab"}, {"n": 2, "id": "ufo-abduction", "old": ["ufo"]}]})
            + '</script><script src="/js/vr-map-v2.js" defer></script>')


class RoundTwoSeo(unittest.TestCase):
    """Dec 23 (upgrade scan round 2 SEO-1/3/4/6): weak links without the language switcher, #fragment targets,
    no description noise on noindex pages, both sitemaps list only indexable self-canonical pages, hreflang pairs
    name themselves and an x-default."""
    def build(self, pages, sitemap, sitemap_es=None, extra=None):
        site = SiteCheck().build(pages, sitemap)
        if sitemap_es is not None:
            (site / "sitemap-es.xml").write_text("".join(f"<url><loc>{D}{u}</loc></url>" for u in sitemap_es))
        for rel, body in (extra or {}).items():
            (site / rel).parent.mkdir(parents=True, exist_ok=True)
            (site / rel).write_text(csp.add(body))
        return site

    @staticmethod
    def pair(en, es, x_default=True, self_ref=True):
        out = (f'<link rel="alternate" hreflang="en" href="{D}{en}">' if self_ref else "") + \
              f'<link rel="alternate" hreflang="es" href="{D}{es}">'
        return out + (f'<link rel="alternate" hreflang="x-default" href="{D}{en}">' if x_default else "")

    def test_language_switcher_is_not_a_link_in(self):
        # SEO-1: /answers/ = {hub, its ES pair}: the ES page's EN/ES switcher link made it look linked (3 links in)
        alts = self.pair("/answers/", "/es/respuestas/")
        site = self.build({"/": page("Home", "/", '<a href="/answers/">a</a><a href="/guides/b/">b</a>'),
                           "/answers/": page("A", "/answers/", '<a href="/es/respuestas/" hreflang="es">ES</a>', alts),
                           "/es/respuestas/": page("R", "/es/respuestas/", '<a href="/answers/" hreflang="en">EN</a>', alts),
                           "/guides/b/": page("B", "/guides/b/", '<a href="/answers/">q</a>')},
                          ["/", "/answers/", "/es/respuestas/", "/guides/b/"], ["/es/respuestas/"])
        text = " | ".join(check_site(site)["warnings"])
        self.assertIn("weakly linked page (2 internal links in): /answers/", text)  # / and /guides/b/, not the pair
        self.assertIn("orphan page (0 internal links in): /es/respuestas/", text)

    def test_noindex_page_needs_no_description(self):
        # SEO-4: 19 of 28 warnings were the noindex /e/ event stubs
        nodesc = lambda d: d.replace('<meta name="description" content="d">', "")
        robots = '<meta name="robots" content="noindex,nofollow">'
        site = self.build({"/": page("Home", "/", '<a href="/guides/a/">a</a>'),
                           "/e/aff/": nodesc(page("E", "/privacy/", alts=robots)), "/privacy/": page("P", "/privacy/"),
                           "/guides/a/": nodesc(page("A", "/guides/a/"))}, ["/", "/privacy/", "/guides/a/"])
        text = " | ".join(check_site(site)["warnings"])
        self.assertIn("no meta description on /guides/a/", text)
        self.assertNotIn("no meta description on /e/aff/", text)

    def test_jump_links_must_reach_an_id(self):
        # SEO-3: ids were made from escaped text (x27) and nothing checked #fragments
        body = ('<a href="/guides/b/#present">ok</a><a href="/guides/b/#missing">bad</a><a href="#here">same ok</a>'
                '<a href="#gone">same bad</a><a href="#top">top</a><a href="#">empty</a>'
                '<a href="/guides/map/#crab" data-pin="crab">map</a><a href="/gear/#ps5">advisor</a>'
                '<a href="/es/guias/c/#resoluci%C3%B3n">accent</a><h2 id="here">x</h2>')
        site = self.build({"/": page("Home", "/", '<a href="/guides/a/">a</a>'),
                           "/guides/a/": page("A", "/guides/a/", body),
                           "/guides/b/": page("B", "/guides/b/", '<h2 id="present">p</h2>'),
                           "/guides/map/": page("M", "/guides/map/", MAP_PAGE),
                           "/gear/": page("G", "/gear/", '<script src="/js/gear-advisor.js" defer></script>'),
                           "/es/guias/c/": page("C", "/es/guias/c/", '<h2 id="resolución">r</h2>')},
                          ["/", "/guides/a/", "/guides/b/", "/guides/map/", "/gear/", "/es/guias/c/"],
                          extra={"js/gear-advisor.js": "", "js/vr-map-v2.js": "",
                                 "js/search-en.json": json.dumps({"items": [
                                     ["answer", "A", "q", "/guides/b/#present", "a"],
                                     ["answer", "A", "q", "/guides/b/#nope", "a"],
                                     ["spot", "S", "crab", "/guides/map/#crab", ""]]})})
        warns = [w for w in check_site(site)["warnings"] if w.startswith("broken jump link")]
        self.assertEqual(sorted(warns), sorted([
            "broken jump link /guides/a/ -> #gone: no id 'gone' on /guides/a/",
            "broken jump link /guides/a/ -> /guides/b/#missing: no id 'missing' on /guides/b/",
            "broken jump link /js/search-en.json -> /guides/b/#nope: no id 'nope' on /guides/b/"]))

    def test_meta_names_are_not_jump_targets(self):
        # Dec 23 (round 2 review): <meta name="viewport"> is not a jump target; an <a name> anchor is
        body = '<a href="/guides/b/#viewport">bad</a><a href="/guides/b/#old-anchor">ok</a>'
        site = self.build({"/": page("Home", "/", '<a href="/guides/a/">a</a>'),
                           "/guides/a/": page("A", "/guides/a/", body),
                           "/guides/b/": page("B", "/guides/b/", '<a name="old-anchor"></a><p>b</p>')},
                          ["/", "/guides/a/", "/guides/b/"])
        warns = [w for w in check_site(site)["warnings"] if w.startswith("broken jump link")]
        self.assertEqual(warns, ["broken jump link /guides/a/ -> /guides/b/#viewport: no id 'viewport' on /guides/b/"])

    def test_map_pages_exempt_only_their_pin_ids(self):
        # Dec 23 (round 2 review): the whole map page was exempt, so a broken heading jump into it was never reported
        body = ('<a href="/guides/map/#crab">pin</a><a href="/guides/map/#ufo">old pin id</a>'
                '<a href="/guides/map/#how-to-use">heading</a><a href="/guides/map/#missing-heading">bad heading</a>'
                '<a href="/guides/nodata/#crab">pin, no pin data</a><a href="/gear/#xsx">advisor</a>')
        site = self.build({"/": page("Home", "/", '<a href="/guides/a/">a</a>'),
                           "/guides/a/": page("A", "/guides/a/", body),
                           "/guides/map/": page("M", "/guides/map/", MAP_PAGE + '<a href="#gone-h2">same page</a>'),
                           "/guides/nodata/": page("N", "/guides/nodata/", '<div id="vrmap"></div>'),
                           "/gear/": page("G", "/gear/", '<script src="/js/gear-advisor.js" defer></script>')},
                          ["/", "/guides/a/", "/guides/map/", "/guides/nodata/", "/gear/"],
                          extra={"js/gear-advisor.js": "", "js/vr-map-v2.js": ""})
        warns = [w for w in check_site(site)["warnings"] if w.startswith("broken jump link")]
        self.assertEqual(sorted(warns), sorted([
            "broken jump link /guides/a/ -> /guides/map/#missing-heading: no id 'missing-heading' on /guides/map/",
            "broken jump link /guides/a/ -> /guides/nodata/#crab: no id 'crab' on /guides/nodata/",
            "broken jump link /guides/map/ -> #gone-h2: no id 'gone-h2' on /guides/map/"]))

    def test_sitemaps_list_only_indexable_self_canonical_pages(self):
        # SEO-6: a noindex page, a redirect stub or a page canonicalised elsewhere in a sitemap passed every check
        robots = '<meta name="robots" content="noindex">'
        stub = '<meta http-equiv="refresh" content="0;url=/progress/">'
        site = self.build({"/": page("Home", "/", '<a href="/guides/a/">a</a><a href="/guides/dup/">d</a>'),
                           "/guides/a/": page("A", "/guides/a/"), "/guides/dup/": page("Dup", "/guides/a/"),
                           "/gifts/": page("G", "/gifts/", alts=robots), "/track/": page("T", "/progress/", alts=stub),
                           "/progress/": page("P", "/progress/"),
                           "/es/guias/a/": page("A es", "/es/guias/a/"), "/es/guias/b/": page("B es", "/es/guias/b/")},
                          ["/", "/guides/a/", "/guides/dup/", "/gifts/", "/track/", "/progress/", "/es/guias/a/",
                           "/es/guias/b/"], ["/es/guias/a/", "/guides/a/", "/es/guias/gone/"])
        r = check_site(site)
        text = " | ".join(r["warnings"])
        self.assertIn("sitemap.xml lists /guides/dup/, whose canonical is /guides/a/", text)
        self.assertIn("sitemap.xml lists a noindex page: /gifts/", text)
        self.assertIn("sitemap.xml lists a redirect stub: /track/", text)
        self.assertIn("sitemap-es.xml lists a page outside /es/: /guides/a/", text)
        self.assertIn("indexable Spanish page not in sitemap-es.xml: /es/guias/b/", text)
        self.assertIn("sitemap-es.xml lists a missing page: https://vicereplay.com/es/guias/gone/", " | ".join(r["problems"]))
        self.assertNotIn("lists a noindex page: /guides/a/", text)
        self.assertFalse([w for w in r["warnings"] if "sitemap" in w and "/progress/" in w])  # self-canonical: fine

    def test_sitemap_es_missing_is_a_warning_when_there_are_spanish_pages(self):
        site = self.build({"/": page("Home", "/", '<a href="/es/">es</a>'), "/es/": page("Inicio", "/es/")}, ["/", "/es/"])
        self.assertIn("sitemap-es.xml missing", " | ".join(check_site(site)["warnings"]))
        en_only = self.build({"/": page("Home", "/")}, ["/"])
        self.assertNotIn("sitemap-es.xml", " | ".join(check_site(en_only)["warnings"]))

    def test_hreflang_pair_names_itself_and_an_x_default(self):
        good, no_x, no_self = self.pair("/guides/a/", "/es/guias/a/"), self.pair("/guides/b/", "/es/guias/b/", x_default=False), \
            self.pair("/guides/c/", "/es/guias/c/", self_ref=False)
        pages = {"/guides/a/": page("A", "/guides/a/", alts=good), "/es/guias/a/": page("Aes", "/es/guias/a/", alts=good),
                 "/guides/b/": page("B", "/guides/b/", alts=no_x), "/es/guias/b/": page("Bes", "/es/guias/b/", alts=no_x),
                 "/guides/c/": page("C", "/guides/c/", alts=no_self), "/es/guias/c/": page("Ces", "/es/guias/c/", alts=no_self)}
        site = self.build(pages, list(pages), [u for u in pages if u.startswith("/es/")])
        r = check_site(site)
        text = " | ".join(r["warnings"])
        self.assertIn("hreflang on /guides/b/ has no x-default", text)
        self.assertIn("hreflang on /es/guias/b/ has no x-default", text)
        self.assertIn("hreflang on /guides/c/ doesn't name the page itself", text)
        self.assertNotIn("hreflang on /guides/a/", text)
        self.assertNotIn("hreflang on /es/guias/a/", text)
        self.assertNotIn("hreflang on /es/guias/c/", text)  # the ES page of pair c names itself


class LicensingHold(unittest.TestCase):
    def test_no_new_commercial_pages_while_licensing_is_pending(self):
        import studio.sitecheck as sc
        orig = sc._licensing
        sc._licensing = lambda: {"hold": True, "pages": ["/guides/old/"]}
        try:
            link = '<a href="https://www.amazon.com/dp/B0TEST?tag=vicereplay-20" rel="sponsored noopener">buy</a>'
            site = SiteCheck().build({"/guides/old/": page("Old", "/guides/old/", link),
                                      "/guides/new/": page("New", "/guides/new/", link),
                                      "/guides/map/": page("Map", "/guides/map/", '<div id="vrmap"></div>' + link)},
                                     ["/guides/old/", "/guides/new/", "/guides/map/"])
            text = " | ".join(check_site(site)["problems"])
            self.assertIn("new page with affiliate links /guides/new/", text)
            self.assertIn("affiliate links next to the official map on /guides/map/", text)
            self.assertNotIn("/guides/old/", text)
            sc._licensing = lambda: {"hold": False, "pages": ["/guides/old/"]}  # written permission saved: no hold
            self.assertNotIn("new page with affiliate links", " | ".join(check_site(site)["problems"]))
        finally:
            sc._licensing = orig


class MerchantFlag(unittest.TestCase):
    """Nov 29 (owner: Razer behind a disabled flag until the Impact agreement is verified)."""
    RAZER = '<a href="https://razer.a9yw.net/xJgQa1" target="_blank" rel="sponsored noopener noreferrer">Razer</a>'
    GENERAL = "<p>Vice Replay may earn a commission from qualifying purchases through our links.</p>"

    def run_check(self, body, merchants):
        from unittest import mock
        site = SiteCheck().build({"/gear/": page("Gear", "/gear/", body)}, ["/gear/"])
        with mock.patch("studio.sitecheck._merchants", return_value=merchants), \
                mock.patch("studio.sitecheck._licensing", return_value={}):
            return " | ".join(check_site(site)["problems"])

    def razer(self, enabled):
        import datetime as dt
        from studio import affiliate
        today = dt.date.today().isoformat()
        # Nov 30: a passing configuration also needs the activation gate (studio.affiliate.razer_gate) satisfied
        return {"razer": {"name": "Razer", "enabled": enabled, "status": "ACTIVE_CONTRACT_CONFIRMED",
                          "tracking_url": "https://razer.a9yw.net/xJgQa1", "link_domains": ["razer.a9yw.net", "rzr.to"],
                          "contract": {"status": "ACTIVE_CONTRACT_CONFIRMED", "last_checked": today, "notices": []},
                          "verification": {k: {"ok": True, "date": today} for k in affiliate.RAZER_REQUIRED_CHECKS},
                          "channels": ["website"], "links": {}},
                "amazon": {"enabled": True, "link_domains": ["www.amazon.com", "amazon.com"]}}

    def test_disabled_merchant_link_is_a_problem(self):
        self.assertIn("Razer affiliate link on /gear/ while that merchant is disabled", self.run_check(self.GENERAL + self.RAZER, self.razer(False)))

    def test_enabled_merchant_needs_disclosure_first_and_sponsored(self):
        self.assertEqual(self.run_check(self.GENERAL + self.RAZER, self.razer(True)), "")
        self.assertIn("without the general disclosure before it", self.run_check(self.RAZER + self.GENERAL, self.razer(True)))
        bare = self.RAZER.replace('rel="sponsored noopener noreferrer"', 'rel="noopener"')
        self.assertIn('without rel="sponsored"', self.run_check(self.GENERAL + bare, self.razer(True)))

    def test_real_razer_config_is_gated_and_private(self):
        # Dec 1: Razer may be switched on; links still render only while studio.affiliate.razer_gate passes (tested in
        # tests/test_razer_compliance.py), so a stale or expired contract turns them off without breaking releases.
        cfg = json.loads((Path(__file__).resolve().parent.parent / "site" / "affiliates.json").read_text())["merchants"]
        self.assertNotRegex(str(cfg["razer"]["commission_rate"]), r"\d\s*%")  # no rates in the public repo (private record)
        self.assertEqual(cfg["razer"]["channels"], ["website"])
        self.assertEqual(cfg["razer"]["tracking_url"], "https://razer.a9yw.net/xJgQa1")

    def test_unapproved_network_link_is_a_problem(self):
        from unittest import mock
        link = '<a href="https://click.linksynergy.com/deeplink?id=x&mid=1" rel="sponsored noopener">Newegg</a>'
        site = SiteCheck().build({"/gear/": page("Gear", "/gear/", self.GENERAL + link)}, ["/gear/"])
        with mock.patch("studio.sitecheck._licensing", return_value={}):
            text = " | ".join(check_site(site)["problems"])
        self.assertIn("affiliate network link for an unapproved program on /gear/: click.linksynergy.com", text)

    def test_real_config_keeps_newegg_off(self):
        """Newegg ran through Rakuten: discontinued permanently (owner Dec 1, 2026, decision rakuten-discontinued)."""
        cfg = json.loads((Path(__file__).resolve().parent.parent / "site" / "affiliates.json").read_text())
        n = cfg["merchants"]["newegg"]
        self.assertEqual(n["status"], "DISCONTINUED_PERMANENTLY")
        self.assertFalse(n.get("enabled") or n.get("joined") or n.get("may_publish_links") or n.get("tracking_link_available"))
        self.assertEqual(cfg["merchants"]["steelseries"]["status"], "APPLICATIONS_CLOSED")
        self.assertIn("click.linksynergy.com", cfg["unapproved_link_hosts"])


class SecretPatternTest(unittest.TestCase):
    """Nov 30: the masks guide's heading id "what-a-mask-does-and-doesn-x27-t" was read as an API key."""
    def test_words_ending_in_sk_are_not_keys(self):
        from studio.sitecheck import SECRET
        for text in ('id="what-a-mask-does-and-doesn-x27-t"', "how-to-get-a-mask-in-grand-theft-auto-6", "desk-lamp-buying-guide-2026-extra"):
            self.assertIsNone(SECRET.search(text), text)

    def test_key_shaped_strings_still_caught(self):
        from studio.sitecheck import SECRET
        fake = "sk-" + "Ab1" * 8   # synthetic, not a real key
        for text in (f'key="{fake}"', f"OPENAI={fake}", fake):
            self.assertIsNotNone(SECRET.search(text), text)


class AuditRecurrenceTest(unittest.TestCase):
    """Dec 6 independent website audit: expired offers/events, stale relative dates, contradictory specs and
    Spanish localization regressions must be caught by the existing check (built site and --live pages)."""
    import datetime as _dt
    TODAY = _dt.date(2026, 12, 6)

    def probs(self, body, url="/guides/a/", lang=None, brand=None):
        from studio.sitecheck import content_problems
        lang = lang or ("es" if url.startswith("/es/") else "en")
        brand = brand if brand is not None else ("/es/" if lang == "es" else "/")
        doc = (f'<html lang="{lang}"><body><a class="brand" href="{brand}">VICE REPLAY</a><main>{body}</main>'
               f'</body></html>')
        return content_problems(url, doc, self.TODAY)

    def test_expired_dated_item_and_future_item(self):
        self.assertTrue(any("expired dated item" in p for p in
                            self.probs('<ul><li data-ends="2026-11-28">Black Friday</li></ul>')))
        self.assertEqual(self.probs('<ul><li data-ends="2026-12-10">The Game Awards, Dec 10</li></ul>'), [])

    def test_update_frequency_claims_but_not_channel_tagline(self):
        for body in ("<p>Live GTA 6 news, updated every day.</p>", "<p>Deal prices change daily.</p>",
                     "<p>Some may still be live today.</p>"):
            self.assertTrue(any("update-frequency" in p for p in self.probs(body)), body)
        self.assertTrue(any("update-frequency" in p for p in
                            self.probs("<p>Las ofertas cambian cada día.</p>", url="/es/guias/a/")))
        self.assertEqual(self.probs("<h3>GTA 6 every day, in under a minute</h3>"), [])
        self.assertEqual(self.probs("<h3>GTA 6 en español, cada día</h3>", url="/es/guias/a/"), [])

    def test_passed_offer_dates_present_tense_only(self):
        self.assertTrue(any("already passed" in p for p in
                            self.probs("<p>The DualSense is on sale until Nov 30.</p>")))
        self.assertTrue(any("already passed" in p for p in
                            self.probs("<p>PS Plus tiene descuento hasta el 30 de noviembre.</p>", url="/es/guias/a/")))
        self.assertEqual(self.probs("<p>The DualSense was on sale through Nov 30.</p>"), [])
        self.assertEqual(self.probs("<p>Venía incluido con las compras hechas hasta el 19 de noviembre.</p>",
                                    url="/es/guias/a/"), [])
        self.assertEqual(self.probs("<p>Voting is open until Dec 10.</p>"), [])

    def test_sale_event_present_tense_after_the_event(self):
        self.assertTrue(any("sale-event" in p for p in self.probs("<p>Today (Cyber Monday) the headset is off.</p>")))
        self.assertEqual(self.probs("<p>Black Friday deals were reported on sale (check today's prices).</p>"), [])

    def test_contradictory_storage_spec(self):
        for body in ("<p>GTA 6 is a 212 GB download.</p>", "<p>On Xbox Series X, GTA 6 needs 212 GB.</p>",
                     "<p>The install size is about 212 GB.</p>", "<p>GTA 6 pesa unos 212 GB.</p>"):
            self.assertTrue(any("contradictory spec" in p for p in self.probs(body)), body)
        ok = ("<p>PlayStation says to clear at least 212 GB on a PS5; the Xbox Store's listing data shows about "
              "210 GB on Xbox Series X|S.</p>")
        self.assertEqual(self.probs(ok), [])

    def test_preview_text_and_faq_data_are_checked(self):
        # Dec 6: the body was fixed but /gear/'s og:description still said "the 212 GB download",
        # and the homepage's social description still said "updated daily".
        for head in ('<meta property="og:description" content="Storage for the 212 GB download.">',
                     '<meta name="description" content="Fan-made, no spoilers, updated daily.">',
                     '<title>GTA 6: a 212 GB download</title>',
                     '<script type="application/ld+json">{"acceptedAnswer": {"text": "It is a 212 GB '
                     'download on every console."}}</script>'):
            self.assertTrue(self.probs(head), head)
        ok = ('<meta property="og:description" content="Console storage (PlayStation says to clear at least '
              '212 GB on a PS5), the game and gear.">')
        self.assertEqual(self.probs(ok), [])
        same = '<meta name="description" content="A 212 GB download."><p>Intro.</p><p>A 212 GB download.</p>'
        self.assertEqual(len(self.probs(same)), 1)  # one problem per wording, not one per copy

    def test_spanish_chrome_regressions(self):
        p = self.probs('<div class="sources"><h2>Sources</h2></div>', url="/es/guias/a/", brand="/")
        self.assertTrue(any("logo leaves /es/" in x for x in p))
        self.assertTrue(any("'Sources'" in x for x in p))
        self.assertEqual(self.probs('<div class="sources"><h2>Fuentes</h2></div>', url="/es/guias/a/"), [])
        self.assertTrue(any("'Fuentes'" in x for x in self.probs("<h2>Fuentes</h2>")))

    def test_sitemap_and_visible_dates(self):
        from studio.sitecheck import date_problems
        tmp = Path(_mkdtemp())
        doc = ('<p class="meta">Updated December 6, 2026 · By the Vice Replay team</p>'
               '<script type="application/ld+json">{"dateModified": "2026-12-01"}</script>')
        (tmp / "sitemap.xml").write_text(f"<url><loc>{D}/guides/a/</loc><lastmod>2026-11-30</lastmod></url>"
                                         f"<url><loc>{D}/guides/b/</loc><lastmod>2026-12-09</lastmod></url>")
        out = date_problems({"/guides/a/": doc}, tmp, self.TODAY)
        self.assertTrue(any("shows 2026-12-06" in p for p in out))
        self.assertTrue(any("older than the page's dateModified" in p for p in out))
        self.assertTrue(any("in the future" in p for p in out))
        (tmp / "sitemap.xml").write_text(f"<url><loc>{D}/guides/a/</loc><lastmod>2026-12-06</lastmod></url>")
        good = doc.replace("2026-12-01", "2026-12-06")
        self.assertEqual(date_problems({"/guides/a/": good}, tmp, self.TODAY), [])


if __name__ == "__main__":
    unittest.main()
