"""Owner Dec 1 (Autopilot #3): affiliate scanning covers episodes, rendered descriptions, the Instagram queue, carousels,
templates, the publishing gate and the long-video pinned comment. Synthetic data only (no real IDs or tracking tags)."""
import json
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from studio import affiliate, affscan

OFF = {"enabled": True, "account_status": "active",
       "properties": {"vicereplay.com": {"status": "listed"}, "youtube-en": {"status": "unverified"},
                      "youtube-es": {"status": "unverified"}, "instagram": {"status": "unverified"}}}
ON = json.loads(json.dumps(OFF))
ON["properties"]["youtube-en"]["status"] = "listed"
LINK = "https://www.amazon.com/dp/B000TEST00?tag=x-20"


class Scan(unittest.TestCase):
    def test_episode_fields_for_youtube_and_spanish(self):
        ep = {"short_description": f"Get it: {LINK}", "es": {"description": f"Cómpralo: {LINK}"},
              "site_note": f"website text {LINK}"}            # website fields are not YouTube text
        probs = affscan.scan_episode(ep, "x.json", c=OFF)
        self.assertEqual({p[1] for p in probs}, {"short_description", "es.description"})
        self.assertEqual([p for p in affscan.scan_episode(ep, "x.json", c=ON) if p[2] == "youtube-en"], [])

    def test_local_scan_covers_outputs_queue_carousels_templates(self):
        root = Path(tempfile.mkdtemp())
        for d in ("episodes", "output/a", "content/learn", "content/carousels", "config"):
            (root / d).mkdir(parents=True)
        (root / "episodes" / "a.json").write_text(json.dumps({"description": "clean"}))
        (root / "output" / "a" / "description.txt").write_text(f"x\n{LINK}\n")
        (root / "content" / "learn" / "reels_queue.json").write_text(json.dumps([{"caption": LINK}]))
        (root / "content" / "carousels" / "c.json").write_text(json.dumps({"slides": [{"text": LINK}]}))
        (root / "config" / "channel.json").write_text(json.dumps({"description_footer": LINK}))
        where = {p[0] for p in affscan.scan_local(root, c=OFF)}
        self.assertEqual(where, {"output/a/description.txt", "content/learn/reels_queue.json",
                                 "content/carousels/c.json", "config/channel.json"})

    def test_gate_problem_and_strip(self):
        self.assertTrue(affscan.gate_problem(f"Text\n{LINK}", "en", c=OFF))
        self.assertEqual(affscan.gate_problem(f"Text\n{LINK}", "en", c=ON), "")
        self.assertEqual(affscan.gate_problem("no links", "es", c=OFF), "")
        self.assertEqual(affscan.strip_links(f"A\n\n{LINK}\n\nB"), "A\n\nB")

    def test_long_video_pin_uses_the_property_gate(self):
        # the old path added a link whenever content/affiliate.json was enabled, without the property check
        ep = {"affiliate": ["storage"], "title": "GTA 6 storage", "description": "SSD for PS5 storage"}
        with mock.patch.object(affiliate, "cfg", lambda: dict(OFF, sets={"storage": [["SSD", LINK]]})):
            self.assertEqual(affiliate.sets_for(ep, prop="youtube-en"), [])
        src = Path(affscan.ROOT / "studio" / "youtube_upload.py").read_text()
        self.assertIn('affiliate.sets_for(ep, cfg, prop="youtube-en")', src)

    def test_repo_has_no_amazon_links_in_youtube_or_instagram_text(self):
        bad = [p for p in affscan.scan_local() if not p[0].startswith("output/")]  # output/ isn't in git
        self.assertEqual(bad, [])



class ChannelUploadsAreScanned(unittest.TestCase):
    """Dec 6: videos uploaded by hand aren't in uploads.json; the live scan must still read them."""
    def test_uploads_list_adds_unregistered_videos(self):
        pages = {"": ({"items": [{"contentDetails": {"videoId": "REG1"}}, {"contentDetails": {"videoId": "HAND1"}}],
                       "nextPageToken": "p2"}, {}),
                 "p2": ({"items": [{"contentDetails": {"videoId": "HAND2"}}]}, {})}

        def req(method, url, tok, body=None):
            return pages["p2" if "pageToken=p2" in url else ""]
        found = {"units": 0}
        ids = affscan._with_channel_uploads(req, "t", "https://x/", "UCabc", ["REG1"], found)
        self.assertEqual(ids, ["REG1", "HAND1", "HAND2"])
        self.assertEqual(found["units"], 2)


class OnlyProhibitedContentIsRemoved(unittest.TestCase):
    """Owner Dec 6: "Preserve the original text in an existing audit record before automatic corrections. Remove only
    prohibited affiliate content and preserve legitimate disclosures. If a link is ambiguous, report it rather than
    automatically deleting it." Synthetic links only."""
    DISC = "Affiliate disclosure: vicereplay.com guides contain affiliate links; we may earn a commission."

    def test_kinds(self):
        self.assertEqual(affiliate.link_kind(f"GTA 6 for PS5: {LINK} (affiliate link)"), "affiliate")
        self.assertEqual(affiliate.link_kind("https://www.amazon.com/dp/B000TEST00?linkCode=ll1&x=1"), "affiliate")
        self.assertEqual(affiliate.link_kind("https://www.amazon.com/dp/B000TEST00"), "ambiguous")     # no marker
        self.assertEqual(affiliate.link_kind("https://amzn.to/3xTEST"), "ambiguous")                  # target unknown
        self.assertEqual(affiliate.link_kind(f"{LINK} or https://vicereplay.com/gear/"), "ambiguous")  # mixed line
        self.assertEqual(affiliate.link_kind(f"{LINK} see vicereplay.com/gear"), "ambiguous")
        self.assertEqual(affiliate.link_kind(self.DISC), "")
        self.assertEqual(affiliate.link_kind("As an Amazon Associate we earn from qualifying purchases."), "")

    def test_strip_keeps_disclosure_and_ambiguous_lines(self):
        text = f"Intro\n\nBuy: {LINK}\nShort: https://amzn.to/3xTEST\n\n{self.DISC}"
        new, removed, amb = affiliate.drop_affiliate_lines(text)
        self.assertEqual(new, f"Intro\n\nShort: https://amzn.to/3xTEST\n\n{self.DISC}")
        self.assertEqual(removed, [f"Buy: {LINK}"])
        self.assertEqual(amb, ["Short: https://amzn.to/3xTEST"])
        self.assertEqual(affscan.strip_links(text), new)

    def test_ambiguous_only_comment_is_not_edited(self):
        from studio import comments
        old = "Nice spot!\nhttps://amzn.to/3xTEST"
        self.assertEqual(comments.keep_old_text(old, "en", c=OFF), old)

    def _ledger(self, tmp):
        from studio import comments
        return mock.patch.object(comments, "LEDGER", Path(tmp) / "our-comments.json")

    def test_original_is_saved_before_the_edit_and_kept_when_it_fails(self):
        from studio import comments
        sn = {"title": "T", "categoryId": "20", "description": f"Intro\n{LINK}\n{self.DISC}"}
        with tempfile.TemporaryDirectory() as tmp, self._ledger(tmp):
            seen = {}

            def req(method, url, tok, body=None):
                if method == "PUT":
                    seen["at_put"] = json.loads(comments.LEDGER.read_text())["affiliate_cleanup"][-1]
                    raise SystemExit("HTTP 403: forbidden")
                raise AssertionError("no read-back after a failed edit")
            res = affscan.fix_description(req, "t", "VID1", sn, "https://x/")
            self.assertEqual(seen["at_put"]["before"], sn["description"])     # saved BEFORE the edit was sent
            self.assertEqual(seen["at_put"]["status"], "pending")
            rec = json.loads(comments.LEDGER.read_text())["affiliate_cleanup"][-1]
            self.assertEqual((rec["status"], rec["before"]), ("failed", sn["description"]))
            self.assertFalse(res["read_back_ok"])

    def test_successful_edit_removes_only_the_tagged_line(self):
        from studio import comments
        sn = {"title": "T", "categoryId": "20", "description": f"Intro\n{LINK}\nhttps://amzn.to/3xTEST\n{self.DISC}"}
        sent = {}
        with tempfile.TemporaryDirectory() as tmp, self._ledger(tmp), mock.patch.object(affscan.time, "sleep"):
            def req(method, url, tok, body=None):
                if method == "PUT":
                    sent["desc"] = body["snippet"]["description"]
                    return {}, {}
                return {"items": [{"snippet": {"title": "T", "description": sent["desc"]}}]}, {}
            res = affscan.fix_description(req, "t", "VID2", sn, "https://x/")
            rec = json.loads(comments.LEDGER.read_text())["affiliate_cleanup"][-1]
        self.assertEqual(sent["desc"], f"Intro\nhttps://amzn.to/3xTEST\n{self.DISC}")
        self.assertTrue(res["read_back_ok"])
        self.assertEqual((rec["status"], rec["removed"], rec["ambiguous_kept"]),
                         ("done", [LINK], ["https://amzn.to/3xTEST"]))


if __name__ == "__main__":
    unittest.main()
