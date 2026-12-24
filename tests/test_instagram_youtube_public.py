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
        asked, slept = [], []

        def boom(v):
            asked.append(v)
            raise SystemExit("quota")
        ok, why = ig.youtube_public(str(self.ep), uploads={"vid1": {"slug": "gta6-x"}}, privacy=boom, sleep=slept.append)
        self.assertFalse(ok)
        self.assertIn("unknown (SystemExit: quota)", why)
        self.assertEqual((len(asked), slept), (2, [ig.ASK_AGAIN_S]))  # twice, never a loop

    def test_one_failed_read_is_asked_again(self):
        """Dec 24: a single YouTube error stopped a drain although both waiting videos were public."""
        answers = iter([SystemExit("YouTube error 503"), "public"])

        def look(v):
            a = next(answers)
            if isinstance(a, BaseException):
                raise a
            return a
        ok, why = ig.youtube_public(str(self.ep), uploads={"vid1": {"slug": "gta6-x"}}, privacy=look, sleep=lambda s: None)
        self.assertTrue(ok, why)

    def test_a_private_answer_is_final(self):
        slept = []
        ok, _ = ig.youtube_public(str(self.ep), uploads={"vid1": {"slug": "gta6-x"}}, privacy=lambda v: "private", sleep=slept.append)
        self.assertFalse(ok)
        self.assertEqual(slept, [])

    def test_public_short_of_this_episode_goes(self):
        reg = {"other": {"slug": "gta6-y", "item": "short"}, "vid1": {"slug": "gta6-x", "item": "short"}}
        ok, why = ig.youtube_public(str(self.ep), uploads=reg, privacy=lambda v: "public" if v == "vid1" else "private")
        self.assertTrue(ok, why)

    def test_queue_code_checks_before_posting(self):
        src = Path(ig.__file__).read_text()
        run = src[src.index("def run_queue"):]
        self.assertLess(run.index("youtube_public("), run.index("instagram_duplicate("))
