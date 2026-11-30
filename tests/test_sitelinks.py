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
