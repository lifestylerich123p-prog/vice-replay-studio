"""studio.comments correct (owner Nov 30): a correction on an already-public video edits OUR top comment (keeps a pin),
puts the correction first, keeps the old text, refuses duplicates and confirms by reading back (YouTube lags)."""
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from studio import comments

WANT = "UC_TEST_CHANNEL"


class FakeYT:
    def __init__(self, ours=True, stale_reads=1):
        self.text = "Found it? Reply ✅"
        self.ours, self.stale, self.puts = ours, stale_reads, []

    def __call__(self, method, url, tok, body=None, **k):
        if "channels?" in url:
            return {"items": [{"id": WANT}]}, {}
        if "videos?" in url:
            return {"items": [{"snippet": {"channelId": WANT, "title": "GTA 6 tattoo shops"}, "status": {"privacyStatus": "public"}}]}, {}
        if "commentThreads?" in url:
            top = {"id": "C1", "snippet": {"textOriginal": self.text, "authorChannelId": {"value": WANT if self.ours else "UC_X"}}}
            return {"items": [{"snippet": {"topLevelComment": top}}]}, {}
        if method == "PUT":
            self.puts.append(body)
            self.new = body["snippet"]["textOriginal"]
            return {}, {}
        if "comments?" in url:
            if self.stale > 0:
                self.stale -= 1
                return {"items": [{"snippet": {"textOriginal": self.text}}]}, {}
            return {"items": [{"snippet": {"textOriginal": self.new}}]}, {}
        raise AssertionError(url)


class Corrections(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp()) / "our-comments.json"
        self.p = [mock.patch.object(comments, "LEDGER", self.tmp), mock.patch.object(comments, "channel_id", lambda lang: WANT),
                  mock.patch.object(comments.time, "sleep", lambda s: None)]
        for x in self.p:
            x.start()

    def tearDown(self):
        for x in self.p:
            x.stop()

    def test_edits_our_comment_correction_first_and_survives_a_stale_read(self):
        yt = FakeYT(stale_reads=2)
        rec = comments.correct("V1", "📌 Correction: guides disagree on that split.", req=yt, tok="t")
        self.assertEqual(len(yt.puts), 1)
        self.assertTrue(rec["text"].startswith("📌 Correction"))
        self.assertIn("Found it? Reply ✅", rec["text"])                  # the old text stays under it
        self.assertIn("can't pin", rec["pinned"])

    def test_refuses_without_the_correction_prefix_and_twice(self):
        with self.assertRaises(comments.Fail):
            comments.correct("V1", "guides disagree", req=FakeYT(), tok="t")
        comments.correct("V1", "Correction: one.", req=FakeYT(stale_reads=0), tok="t")
        with self.assertRaises(comments.Fail):
            comments.correct("V1", "Correction: one.", req=FakeYT(stale_reads=0), tok="t")


    def test_kept_text_drops_amazon_lines_while_youtube_links_are_off(self):
        # Dec 1: a pre-gate comment carried an Amazon link; editing it must not re-publish the link
        old = "Score out of 20? 👇\n\nGTA 6 for PS5: https://www.amazon.com/dp/B000TEST00?tag=x-20 (affiliate link)"
        off = {"enabled": True, "account_status": "active", "properties": {"youtube-en": {"status": "unverified"}}}
        on = {"enabled": True, "account_status": "active", "properties": {"youtube-en": {"status": "listed"}}}
        self.assertEqual(comments.keep_old_text(old, "en", c=off), "Score out of 20? 👇")
        self.assertEqual(comments.keep_old_text(old, "en", c=on), old)
        yt = FakeYT(stale_reads=0)
        yt.text = old
        with mock.patch("studio.affiliate.cfg", lambda: off):
            rec = comments.correct("V2", "📌 Correction: west, not southeast.", req=yt, tok="t")
        self.assertNotIn("amazon", rec["text"].lower())
        self.assertIn("Score out of 20?", rec["text"])

    def test_clean_drops_only_the_amazon_line_and_keeps_the_original(self):
        old = "Quiz score? 👇\nGet it: https://www.amazon.com/dp/B000TEST00?tag=x-20 (affiliate link)"
        off = {"enabled": True, "account_status": "active", "properties": {"youtube-en": {"status": "unverified"}}}
        yt = FakeYT(stale_reads=1)
        yt.text = old
        with mock.patch("studio.affiliate.cfg", lambda: off):
            self.assertEqual(comments.clean("V3", req=yt, tok="t", dry=True)[0]["new_text"], "Quiz score? 👇")
            recs = comments.clean("V3", req=yt, tok="t")
        self.assertEqual(recs[0]["after"], "Quiz score? 👇")
        self.assertEqual(recs[0]["before"], old)              # the original stays in the ledger
        yt2 = FakeYT(stale_reads=0)                             # nothing to remove -> no edit
        with mock.patch("studio.affiliate.cfg", lambda: off):
            self.assertEqual(comments.clean("V4", req=yt2, tok="t"), [])
        self.assertEqual(yt2.puts, [])

if __name__ == "__main__":
    unittest.main()


class PiperUnclearWords(unittest.TestCase):
    def test_piper_guias_blocks_but_prerecorded_lines_and_fuentes_pass(self):
        from studio import approvals
        segs = [{"text_es": "Según las guías, está aquí."}, {"text_es": "Según las guías, ya.", "audio_es": "x.wav"},
                {"text_es": "Según las fuentes, está aquí."}]
        self.assertEqual(len(approvals.piper_unclear(segs, "piper:es_MX-claude-high")), 1)
        self.assertEqual(approvals.piper_unclear(segs, "kokoro:em_alex"), [])

    def test_no_booked_spanish_piper_line_says_guias(self):
        import json
        import re
        root = Path(__file__).resolve().parent.parent
        q = json.loads((root / "content" / "learn" / "approved_queue.json").read_text())
        up = {r.get("slug") for r in json.loads((root / "content" / "learn" / "uploads-es.json").read_text()).values()}
        bad = []
        for it in q["items"]:
            if not it.get("es") or it["slug"] in up or it["es"][0] < "2026-12-01":
                continue
            p = root / "episodes" / f"{it['slug']}.json"
            if not p.exists():
                continue
            ep = json.loads(p.read_text())
            segs = ep["short"] if isinstance(ep.get("short"), list) else (ep.get("short") or {}).get("segments", [])
            bad += [it["slug"] for s in segs if not s.get("audio_es") and re.search(r"\bguías?\b", s.get("text_es") or "", re.I)]
        self.assertEqual(bad, [])
