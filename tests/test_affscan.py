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


if __name__ == "__main__":
    unittest.main()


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

