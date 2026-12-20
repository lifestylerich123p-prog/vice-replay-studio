"""Owner Dec 20: never cross-post a video that was held, replaced or has not been confirmed public on YouTube."""
import json
import tempfile
import unittest
from pathlib import Path

from studio import instagram_upload as ig


class YouTubePublicBeforeCrossPost(unittest.TestCase):
    def setUp(self):
        self.d = tempfile.TemporaryDirectory()
        self.ep = Path(self.d.name) / "ep.json"
        self.ep.write_text(json.dumps({"slug": "gta6-x"}))

    def tearDown(self):
        self.d.cleanup()

    def test_not_uploaded_waits(self):
        ok, why = ig.youtube_public(str(self.ep), uploads={}, privacy=lambda v: "public")
        self.assertFalse(ok)
        self.assertIn("no YouTube upload", why)

    def test_private_or_held_or_missing_waits(self):
        reg = {"vid1": {"slug": "gta6-x", "item": "short"}}
        for st in ("private", "unlisted", None):
            ok, _ = ig.youtube_public(str(self.ep), uploads=reg, privacy=lambda v, st=st: st)
            self.assertFalse(ok, st)

    def test_api_failure_waits(self):
        def boom(v):
            raise SystemExit("quota")
        ok, why = ig.youtube_public(str(self.ep), uploads={"vid1": {"slug": "gta6-x"}}, privacy=boom)
        self.assertFalse(ok)
        self.assertIn("unknown", why)

    def test_public_short_of_this_episode_goes(self):
        reg = {"other": {"slug": "gta6-y", "item": "short"}, "vid1": {"slug": "gta6-x", "item": "short"}}
        ok, why = ig.youtube_public(str(self.ep), uploads=reg, privacy=lambda v: "public" if v == "vid1" else "private")
        self.assertTrue(ok, why)

    def test_queue_code_checks_before_posting(self):
        src = Path(ig.__file__).read_text()
        run = src[src.index("def run_queue"):]
        self.assertLess(run.index("youtube_public("), run.index("instagram_duplicate("))
