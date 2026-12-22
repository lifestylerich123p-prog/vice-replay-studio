import json
import tempfile
import unittest
from pathlib import Path

from studio.sitecheck import check_pins, check_site

D = "https://vicereplay.com"


def page(title, canon, extra="", alts=""):
    lang = "es" if "/es/" in canon or canon.rstrip("/").endswith("/es") else "en"  # Nov 29: lang must match the section
    return (f'<html lang="{lang}"><head><meta name="viewport" content="width=device-width"><title>{title}</title>'
            f'<meta name="description" content="d"><link rel="canonical" href="{D}{canon}">{alts}</head>'
            f'<body>{extra}<footer>As an Amazon Associate I earn from qualifying purchases.</footer></body></html>')


class SiteCheck(unittest.TestCase):
    def build(self, pages, sitemap):
        tmp = Path(tempfile.mkdtemp())
        for path, doc in pages.items():
            f = tmp / path.lstrip("/") / "index.html" if path.endswith("/") else tmp / path.lstrip("/")
            f.parent.mkdir(parents=True, exist_ok=True)
            f.write_text(doc)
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
        tmp = Path(tempfile.mkdtemp())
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
        tmp = Path(tempfile.mkdtemp())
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
        tmp = Path(tempfile.mkdtemp())
        (tmp / "content" / "learn").mkdir(parents=True)
        (tmp / "content" / "learn" / "cut-claims.json").write_text(json.dumps({"claims": claims}, ensure_ascii=False))
        site = self.build(pages, list(pages))
        for rel, body in (extra or {}).items():
            (site / rel).parent.mkdir(parents=True, exist_ok=True)
            (site / rel).write_text(body)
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
        f = Path(tempfile.mkdtemp()) / "pins.json"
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
        tmp = Path(tempfile.mkdtemp())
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
