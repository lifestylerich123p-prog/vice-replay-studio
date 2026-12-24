"""Video -> website short links (Phase 5 #11): measurable /v/ pages, noindex, UTM kept, no English page for
Spanish-channel-only Shorts."""
import tempfile
import unittest
from pathlib import Path

from studio import sitelinks


class SiteLinksTest(unittest.TestCase):
    def test_page_is_noindex_with_utm_and_canonical(self):
        ep = {"slug": "x-where", "short_title": "GTA 6 X location", "site_target": "/guides/x/#spot"}
        html = sitelinks.page(ep, "en")
        self.assertIn('name="robots" content="noindex"', html)
        self.assertIn('rel="canonical" href="https://vicereplay.com/guides/x/"', html)
        self.assertIn("utm_source=youtube&amp;utm_medium=short&amp;utm_campaign=x-where#spot", html)

    def test_spanish_path_and_line(self):
        ep = {"slug": "x-where", "site_target": "/guides/x/", "short_es": {"title": "GTA 6: X"}}
        self.assertEqual(sitelinks.short_path("x-where", "es"), "/v/x-where-es/")
        self.assertIn("/v/x-where-es/", sitelinks.line(ep, "es"))

    def test_the_line_promises_only_what_the_link_opens(self):
        """Dec 24: six booked Shorts said "Full guide + interactive map" but opened the general map page, which had no
        guide on their topic. Each promise now follows the target: a guide, the Short's own pin, or just the map."""
        pins = [{"id": "giant-crab", "en": {"t": "Crab"}, "es": {"t": "Cangrejo"}, "videos": ["crab-where"]}]
        cases = [({"slug": "x-where", "site_target": "/guides/x/", "site_target_es": "/es/guias/x/"},
                  "Full guide: ", "Guía completa: "),
                 ({"slug": "crab-where", "category": "location"}, "This spot on our interactive map: ",
                  "Este lugar en nuestro mapa interactivo: "),
                 ({"slug": "y-where", "category": "location"}, "Interactive GTA 6 map: ", "Mapa interactivo de GTA 6: "),
                 ({"slug": "z-where", "site_target": sitelinks.DEFAULT["en"], "site_target_es": sitelinks.DEFAULT["es"]},
                  "Interactive GTA 6 map: ", "Mapa interactivo de GTA 6: ")]
        for ep, en, es in cases:
            for lang, words in (("en", en), ("es", es)):
                url = sitelinks.link(ep, lang)
                self.assertEqual(sitelinks.line(ep, lang, pins), f"📍 {words}{url}", ep["slug"])
                # make_video and promo find the link as everything after the first ": "
                self.assertEqual(sitelinks.line(ep, lang, pins).split(": ", 1)[-1], url)

    def test_spanish_only_episode_gets_no_english_page(self):
        es_only = [p for p in (sitelinks.ROOT / "episodes").glob("*.json")
                   if '"es_only": true' in p.read_text() and '"site_target' in p.read_text()]
        if not es_only:
            self.skipTest("no Spanish-only episode with a site target")
        with tempfile.TemporaryDirectory() as d:
            sitelinks.build(d)
            for p in es_only:
                self.assertFalse((Path(d) / "v" / p.stem / "index.html").exists(), p.stem)


class ChannelLinksTest(unittest.TestCase):
    """Owner Nov 29: channel/profile links are counted paths that forward to EXISTING pages (no duplicate landing pages)."""

    def test_each_channel_link_is_noindex_counted_and_tagged(self):
        for key, (lang, tgt, src, med, _w) in sitelinks.CHANNEL_LINKS.items():
            page = sitelinks.channel_page(key)
            self.assertIn('name="robots" content="noindex"', page, key)
            self.assertIn(f'rel="canonical" href="https://vicereplay.com{tgt}"', page, key)
            self.assertIn(f"utm_source={src}&amp;utm_medium={med}&amp;utm_campaign={key}", page, key)
            self.assertIn(f'lang="{lang}"', page, key)
            self.assertEqual(tgt.startswith("/es/"), lang == "es", key)

    def test_targets_exist_and_keys_never_collide_with_short_links(self):
        site = sitelinks.SITE
        if not (site / "index.html").exists():
            self.skipTest("no site checkout next to the studio")
        slugs = {p.stem for p in (sitelinks.ROOT / "episodes").glob("*.json")}
        for key, (_l, tgt, *_r) in sitelinks.CHANNEL_LINKS.items():
            self.assertTrue((site / tgt.strip("/") / "index.html").exists(), f"{key} -> {tgt} is not a page")
            self.assertNotIn(key, slugs)
            self.assertNotIn(key.removesuffix("-es"), slugs)

    def test_spanish_channel_description_uses_only_registered_links_and_no_affiliate(self):
        import re
        from studio import youtube_es
        d = youtube_es.DESCRIPTION
        keys = re.findall(r"https://vicereplay\.com/v/([\w-]+)/", d)
        self.assertTrue(keys)
        for k in keys:
            self.assertIn(k, sitelinks.CHANNEL_LINKS)
            self.assertEqual(sitelinks.CHANNEL_LINKS[k][0], "es", k)
        self.assertNotRegex(d.lower(), r"amazon|amzn|tag=|razer|impact")  # YouTube isn't an Associates property
        self.assertIn("no afiliado a Rockstar", d)
        self.assertLessEqual(len(d), 1000)

    def test_build_writes_channel_links(self):
        with tempfile.TemporaryDirectory() as d:
            sitelinks.build(d)
            for key in sitelinks.CHANNEL_LINKS:
                self.assertTrue((Path(d) / "v" / key / "index.html").exists(), key)


if __name__ == "__main__":
    unittest.main()


def test_spanish_only_short_with_spanish_target_gets_a_link():
    """Nov 30: gta6-comprar-casas-es / gta6-ps4-xbox-one-es had only site_target_es and got no counted /v/ link."""
    from studio import sitelinks
    assert sitelinks.wants_link({"es_only": True, "site_target_es": "/es/guias/donde-se-puede-jugar-gta-6/"})


class PinDeepLinkTest(unittest.TestCase):
    """Dec 7 live audit: a "where is X" Short's counted link opens the map ON its pin (only 6 of 194 links did)."""
    PINS = [{"id": "giant-crab", "en": {"t": "Giant crab"}, "es": {"t": "Cangrejo"}, "videos": ["crab", "guide"]},
            {"id": "skunk-ape", "en": {"t": "Skunk ape"}, "es": {"t": "Skunk ape"}, "videos": ["guide"]},
            {"id": "shop-a", "en": {"t": "A"}, "es": {"t": "A"}, "videos": ["shops"]},
            {"id": "shop-b", "en": {"t": "B"}, "es": {"t": "B"}, "videos": ["shops"]},
            {"id": "en-only", "en": {"t": "E"}, "videos": ["enonly"]}]

    def test_single_spot_short_opens_its_pin_in_both_languages(self):
        ep = {"slug": "crab"}
        self.assertEqual(sitelinks.target(ep, "en", self.PINS), "/guides/gta-6-map-leonida-places/#giant-crab")
        self.assertEqual(sitelinks.target(ep, "es", self.PINS), "/es/guias/mapa-gta-6/#giant-crab")
        ep["site_target_es"] = "/es/guias/mapa-gta-6/"   # an explicit plain map target still gets the pin
        self.assertEqual(sitelinks.target(ep, "es", self.PINS), "/es/guias/mapa-gta-6/#giant-crab")

    def test_multi_spot_short_explicit_guide_and_missing_language_keep_their_page(self):
        self.assertEqual(sitelinks.target({"slug": "shops"}, "en", self.PINS), "/guides/gta-6-map-leonida-places/")
        self.assertEqual(sitelinks.target({"slug": "guide"}, "en", self.PINS), "/guides/gta-6-map-leonida-places/")
        self.assertEqual(sitelinks.target({"slug": "crab", "site_target": "/guides/gta-6-masks/"}, "en", self.PINS),
                         "/guides/gta-6-masks/")
        self.assertEqual(sitelinks.target({"slug": "enonly"}, "es", self.PINS), "/es/guias/mapa-gta-6/")

    def test_every_pin_link_in_the_real_data_names_an_existing_pin(self):
        import json
        pins = json.loads((sitelinks.ROOT / "site" / "map-pins.json").read_text())["pins"]
        ids = {p["id"] for p in pins}
        for p in sorted((sitelinks.ROOT / "episodes").glob("*.json")):
            try:
                ep = json.loads(p.read_text())
            except ValueError:
                continue
            for lang in ("en", "es"):
                frag = sitelinks.target(ep, lang, pins).partition("#")[2]
                if frag and sitelinks.target(ep, lang, pins).startswith(sitelinks.DEFAULT[lang]):
                    self.assertIn(frag, ids, f"{p.name} {lang}")
