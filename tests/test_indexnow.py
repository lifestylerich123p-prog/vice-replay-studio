"""IndexNow (Dec 8): only our host, only pages changed since the last accepted submission, never the network in tests."""
import json
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from studio import indexnow

SITEMAP = """<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
  <url><loc>https://vicereplay.com/</loc><lastmod>2026-12-08</lastmod></url>
  <url><loc>https://vicereplay.com/guides/gta-6-patch-notes/</loc><lastmod>2026-12-08</lastmod></url>
  <url><loc>https://vicereplay.com/contact/</loc><lastmod>2026-11-18</lastmod></url>
  <url><loc>https://example.com/not-ours/</loc><lastmod>2026-12-08</lastmod></url>
</urlset>
"""
SITEMAP_ES = SITEMAP.replace("/guides/gta-6-patch-notes/", "/es/guias/gta-6-notas-del-parche/").replace(
    "https://vicereplay.com/</loc>", "https://vicereplay.com/es/</loc>")


class IndexNowTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        d = Path(self.tmp.name)
        (d / "sitemap.xml").write_text(SITEMAP)
        (d / "sitemap-es.xml").write_text(SITEMAP_ES)
        self.site = d
        self.state = d / "state.json"
        self.cfg = d / "site_guides.py"
        self.cfg.write_text('INDEXNOW_KEY = "0123456789abcdef0123456789abcdef"  # test\n')
        self.patches = [mock.patch.object(indexnow, "STATE", self.state), mock.patch.object(indexnow, "KEY_SOURCE", self.cfg)]
        for p in self.patches:
            p.start()

    def tearDown(self):
        for p in self.patches:
            p.stop()
        self.tmp.cleanup()

    def test_entries_are_our_host_only_and_deduplicated(self):
        urls = [u for u, _ in indexnow.sitemap_entries(self.site)]
        self.assertNotIn("https://example.com/not-ours/", urls)
        self.assertEqual(len(urls), len(set(urls)))
        self.assertIn("https://vicereplay.com/es/guias/gta-6-notas-del-parche/", urls)

    def test_only_new_or_changed_pages_per_url(self):
        entries = indexnow.sitemap_entries(self.site)
        self.assertEqual(len(indexnow.pending(entries, {})), len(entries))
        sent = dict(entries)
        self.assertEqual(indexnow.pending(entries, sent), [])
        url = "https://vicereplay.com/es/guias/gta-6-notas-del-parche/"
        sent[url] = "2026-12-07"  # accepted earlier the same week, page changed since
        self.assertEqual(indexnow.pending(entries, sent), [url])

    def test_payload_names_host_key_and_key_location(self):
        body = indexnow.payload(["https://vicereplay.com/"])
        self.assertEqual(body["host"], "vicereplay.com")
        self.assertEqual(body["keyLocation"], "https://vicereplay.com/0123456789abcdef0123456789abcdef.txt")

    def test_no_send_when_key_file_not_live_and_state_records_only_real_answers(self):
        with mock.patch.object(indexnow, "key_file_live", return_value=False), \
                mock.patch.object(indexnow, "post") as post:
            self.assertEqual(indexnow.submit(site=self.site), 1)
            post.assert_not_called()
        self.assertFalse(self.state.exists())
        with mock.patch.object(indexnow, "key_file_live", return_value=True), \
                mock.patch.object(indexnow, "post", return_value=(202, "")):
            self.assertEqual(indexnow.submit(site=self.site), 0)
        rec = json.loads(self.state.read_text())["submissions"][-1]
        self.assertEqual(rec["status"], 202)
        self.assertEqual(json.loads(self.state.read_text())["sent"], dict(indexnow.sitemap_entries(self.site)))
        with mock.patch.object(indexnow, "key_file_live", return_value=True), \
                mock.patch.object(indexnow, "post") as post:
            indexnow.submit(site=self.site)
            post.assert_not_called()  # nothing changed since the accepted submission

    def test_dry_run_sends_nothing(self):
        with mock.patch.object(indexnow, "post") as post, mock.patch.object(indexnow, "key_file_live") as live:
            indexnow.submit(dry_run=True, site=self.site)
            post.assert_not_called()
            live.assert_not_called()


    def test_rejected_answer_records_nothing_as_sent(self):
        with mock.patch.object(indexnow, "key_file_live", return_value=True), \
                mock.patch.object(indexnow, "post", return_value=(403, "")):
            self.assertEqual(indexnow.submit(site=self.site), 1)
        st = json.loads(self.state.read_text())
        self.assertEqual(st["submissions"][-1]["status"], 403)
        self.assertEqual(st.get("sent", {}), {})


class RealKeyTest(unittest.TestCase):
    def test_key_is_the_one_the_site_build_publishes(self):
        # one key only: the builder writes <INDEXNOW_KEY>.txt; studio.indexnow must announce that same file
        k = indexnow.key()
        self.assertRegex(k, r"^[0-9a-f]{32}$")
        self.assertTrue(indexnow.key_location(k).endswith(f"/{k}.txt"))


if __name__ == "__main__":
    unittest.main()
