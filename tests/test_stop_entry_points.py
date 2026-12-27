"""Dec 27 (security review F1): the emergency stop halts every way a comment, a reply, a test upload or a title change
goes out, not only the gate. Each command runs twice over a stubbed connection: stop off = it writes (so the test really
reaches the write), stop on = no request other than GET. Link removal and asked-for corrections still work."""
import datetime as dt
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from studio import comments, doctor, quota, replies, safety, title_swap, youtube_es
from studio import youtube_upload as yu

CH = "UC_TEST"


class Resp(io.BytesIO):
    headers = {"Location": "https://upload.example/session"}


class StopEverywhere(unittest.TestCase):
    def setUp(self):
        self.d = Path(tempfile.mkdtemp())
        self.writes, self.ours, self.text = [], True, "Found it?\nhttps://www.amazon.com/dp/B000TEST00?tag=x-20 (affiliate link)"
        published = (dt.datetime.now(dt.timezone.utc) - dt.timedelta(hours=48)).strftime("%Y-%m-%dT%H:%M:%SZ")
        self.video = {"id": "V1", "snippet": {"channelId": CH, "title": "Old title", "categoryId": "20", "publishedAt": published},
                      "status": {"privacyStatus": "public"}, "statistics": {"viewCount": "3"}}

        def urlopen(rq, timeout=None):
            url, method = rq.full_url, rq.get_method()
            if method != "GET":
                body = rq.data if isinstance(rq.data, bytes) else b""
                self.writes.append((method, url))
                if method == "PUT" and "/comments?" in url:
                    self.text = json.loads(body)["snippet"]["textOriginal"]
                return Resp(json.dumps({"id": "NEW1", "status": {}}).encode())
            top = {"id": "C1", "snippet": {"textOriginal": self.text, "authorChannelId": {"value": CH if self.ours else "UC_X"}}}
            d = {"items": [{"id": CH, "contentDetails": {"relatedPlaylists": {"uploads": "UU"}}}]}
            if "commentThreads?" in url:
                d = {"items": [{"snippet": {"videoId": "V1", "topLevelComment": top}}]}
            elif "/comments?" in url:
                d = {"items": [top]}
            elif "playlistItems?" in url:
                d = {"items": [{"contentDetails": {"videoId": "V1"}}]}
            elif "/videos?" in url:
                d = {"items": [self.video]}
            return Resp(json.dumps(d).encode())
        (self.d / "output").mkdir()
        (self.d / "output" / "_upload_test.mp4").write_bytes(b"v")
        (self.d / "config").mkdir()
        (self.d / "config" / "channel.json").write_text(json.dumps(
            {"channels": {"vice-replay": {"channel_id": CH}, "vice-replay-es": {"channel_id": "UC_ES"}}}))
        (self.d / "replies.json").write_text(json.dumps([{"id": "T1", "author": "viewer", "reply": "Nice find!"}]))
        tok = lambda *a, **k: "t"  # noqa: E731
        cands = {"V1": {"kind": "long", "options": ["Old title", "New title"]}}
        for p in (mock.patch.object(yu.urllib.request, "urlopen", urlopen), mock.patch.object(quota, "spend", lambda *a: None),
                  mock.patch.object(safety, "STOP", self.d / "stop.json"), mock.patch.object(yu, "ROOT", self.d),
                  mock.patch.object(yu, "token", tok), mock.patch.object(replies, "token", tok),
                  mock.patch.object(title_swap, "token", tok), mock.patch.object(youtube_es, "token_for", tok),
                  mock.patch.object(youtube_es, "check_channel", lambda t: CH), mock.patch.object(comments, "token", tok),
                  mock.patch.object(comments, "channel_id", lambda lang: CH),
                  mock.patch.object(comments, "LEDGER", self.d / "ours.json"),
                  mock.patch.object(comments.time, "sleep", lambda s: None), mock.patch.object(yu.os, "system", lambda c: 0),
                  mock.patch.object(replies, "DONE", self.d / "replied.json"),
                  mock.patch.object(title_swap, "HISTORY", self.d / "titles.jsonl"),
                  mock.patch.object(title_swap, "candidates", lambda: cands),
                  mock.patch.object(title_swap, "should_swap", lambda *a: (True, "test")),
                  mock.patch("studio.owner_actions.add", lambda *a, **k: None)):
            p.start()
            self.addCleanup(p.stop)

    def run_cmd(self, module, *argv):
        self.writes.clear()
        with mock.patch.object(sys, "argv", ["x", *argv]):
            try:
                module.main()
            except SystemExit as e:
                return e.code
        return 0

    def check(self, module, *argv, ours=True):
        self.ours = ours
        for f in ("ours.json", "replied.json"):
            (self.d / f).unlink(missing_ok=True)
        text = self.text
        self.stop(True)
        self.run_cmd(module, *argv)
        self.assertEqual(self.writes, [], "a write went out during the stop")
        self.stop(False)
        self.run_cmd(module, *argv)
        self.assertTrue(self.writes, "stop off: the test must reach the write")
        self.text = text

    def stop(self, on):
        safety.write_json(self.d / "stop.json", {"stopped": on, "why": "test"})

    def test_replies(self):
        self.check(replies, "post", str(self.d / "replies.json"))

    def test_a_stopped_reply_run_says_so_and_keeps_the_viewer_for_later(self):
        self.stop(True)
        self.assertIn("EMERGENCY STOP", self.run_cmd(replies, "post", str(self.d / "replies.json")))
        self.assertEqual(json.loads((self.d / "replied.json").read_text()), [])

    def test_episode_replies(self):
        ep = {"comment_replies": [{"url": "https://www.youtube.com/watch?v=V&lc=T1", "reply": "Nice find!"}]}
        self.stop(True)
        yu.post_replies("t", ep, {}, self.d / "uploaded.json")
        self.assertEqual(self.writes, [])
        self.stop(False)
        yu.post_replies("t", ep, {}, self.d / "uploaded.json")
        self.assertEqual(len(self.writes), 1)

    def test_comment_commands(self):
        self.check(yu, "--comment", "V1", "Which door?", ours=False)
        self.check(youtube_es, "comment", "V1", "¿Cuál puerta?", ours=False)

    def test_direct_comments_run_the_comment_checks(self):
        self.ours = False
        self.run_cmd(yu, "--comment", "V1", "SSD: https://www.amazon.com/dp/B000TEST00?tag=x-20 (affiliate link)")
        self.assertEqual(self.writes, [])
        code = self.run_cmd(youtube_es, "comment", "V1", "SSD: https://www.amazon.com/dp/B000TEST00?tag=x-20 (affiliate link)")
        self.assertEqual(self.writes, [])
        self.assertIn("affiliate", code)

    def test_pinned_comment_helper(self):          # doctor --fix and the uploader's own comment step
        self.stop(True)
        with self.assertRaises(SystemExit):
            yu.comment("t", "V1", "Which door?")
        self.assertEqual(self.writes, [])

    def test_the_health_check_still_finishes_during_a_stop(self):      # the daily run starts with doctor --fix
        learn = self.d / "content" / "learn"
        learn.mkdir(parents=True)
        (self.d / "episodes").mkdir()
        (self.d / "episodes" / "x.json").write_text(json.dumps({"pinned_comment": "Which door?"}))
        (learn / "uploads.json").write_text(json.dumps({"V1": {"slug": "x", "item": "short"}}))
        self.ours = False
        with mock.patch.object(doctor, "ROOT", self.d), mock.patch.object(doctor, "LEARN", learn), \
                mock.patch("subprocess.run", side_effect=OSError("no git here")):
            for on in (True, False):
                self.stop(on)
                self.run_cmd(doctor, "--fix")
                self.assertEqual(len(self.writes), 0 if on else 1)
                self.assertIn("EMERGENCY STOP" if on else "Posted the missing comment", (learn / "health.md").read_text())

    def test_test_upload(self):
        self.check(yu, "--test")

    def test_title_swaps(self):
        self.check(title_swap)
        self.check(title_swap, "--video", "V1", "--expect", "Old title", "--to", "New title", "--why", "test")

    def test_corrections_stop_unless_asked_for(self):
        for ours in (True, False):
            self.check(comments, "correct", "V1", "--text", "Correction: west, not east.", ours=ours)
            self.stop(True)
            (self.d / "ours.json").unlink()
            self.run_cmd(comments, "correct", "V1", "--text", "Correction: north, not south.", "--during-stop")
            self.assertEqual(len(self.writes), 1)

    def test_during_stop_is_not_for_new_comments(self):
        self.stop(True)
        self.ours = False
        self.assertEqual(self.run_cmd(comments, "post", "V1", "--text", "Which door?", "--during-stop"), 2)
        self.assertEqual(self.writes, [])

    def test_clean_stops_but_link_removal_tools_keep_working(self):
        self.check(comments, "clean", "V1")
        text = self.text
        self.stop(True)
        self.run_cmd(comments, "clean", "V1", "--during-stop")
        self.assertEqual(len(self.writes), 1)
        self.text, self.writes[:] = text, []
        comments.clean("V1")                      # what affscan --fix calls
        self.assertEqual(len(self.writes), 1)

    def test_making_a_video_private_still_works(self):
        self.stop(True)
        yu.req("PUT", "https://youtube.googleapis.com/youtube/v3/videos?part=status", "t",
               {"id": "V1", "status": {"privacyStatus": "private"}})       # flops --apply sends exactly this kind
        self.assertEqual(len(self.writes), 1)


if __name__ == "__main__":
    unittest.main()
