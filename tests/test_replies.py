"""Dec 27 (security review F5, F6, F14): public replies are checked in code (links, mentions, length, repeats, a cap per
run), a viewer never gets the same reply twice after a dropped connection, the uploader sends an episode's replies only
when its video passed the gate, and viewers' names stay out of the public repository. No network: everything is stubbed."""
import json
import sys
import tempfile
import unittest
import urllib.error
from pathlib import Path
from unittest import mock

from studio import approvals, learn, longform, postguard, replies, safety
from studio import youtube_upload as yu

ROOT = Path(__file__).resolve().parent.parent
GOOD = [  # real replies (episodes' comment_replies, content/drafts) and the wording the reply docs ask for
    "Fair point! Everyone's gonna be in their own Vice City. Are you playing at midnight or waiting for the morning?",
    "1 AM Atlantic was rough 😭 Worth the lost sleep though? How far in are you now?",
    "The timing was weird, no argument there 👀 Now that it's out with a 99, do you think it takes Game of the Year?",
    "Fair take 😂 but Speed just did 52 straight hours and millions still tuned in. Are you playing it yourself?",
    "RDR2 gators don't play around 😭 GTA 6 ones seem a little more forgiving... for now 🐊",
    "¡Felicidades! Primero deja que se descargue y se actualice. ¿Juegas en PS5 o en Xbox?",
    "Get an SSD with 212GB free. Our gear page has the ones that fit: https://vicereplay.com/gear/",
    "All the picks are on vicereplay.com/gear.",
    "Every spot is on our free map (www.vicereplay.com/v/map-yt-en/) 🌴",
    "Glad you subscribed! First! 🏆 Newest update is 1.003.001, out Dec 8 at 9 a.m. in the U.S. What's next?",
    "En EE.UU. salió el 19 de noviembre. ¿Ya lo tienes?",
    "For GTA 5, put -windowed in commandline.txt next to GTA5.exe. Did that fix it?",
    "Wow…look at that. Full list at vicereplay.com: what did you find?",
]
BAD = [
    "Thanks! Join https://evil.example/x",
    "Get it at evil.com",
    "Get it at EVIL.COM/free now",
    "Go to evil.com- it's free",
    "Go to evil.com_ now",
    "Go to evil.com1",
    "Get evil.com/setup.exe or evil.com.exe",
    "Our map: https://vicereplay.com.evil.com/map",
    "Our map: https://vicereplay.com@evil.com/map",
    "Our map: notvicereplay.com",
    "Our map: vicereplay.com-evil.com",
    "https://evil.com/vicereplay.com",
    "https://vicereplay.com/v/x?u=https://evil.com",
    "Watch youtu.be/abc and vicereplay.com/gear",
    "ev\u200bil.c\u200bom has it",
    "ｅｖｉｌ．ｃｏｍ has it",
    "SSD: https://amzn.to/3abc (affiliate link)",
    "SSD: https://www.amazon.com/dp/B000TEST00?tag=x-20 (affiliate link)",
    "Ask @somebody about it",
    "x" * 501,
]


class Problems(unittest.TestCase):
    def test_normal_replies_pass(self):
        for t in GOOD:
            with self.subTest(t=t):
                self.assertEqual(replies.problems(t), [])

    def test_links_mentions_and_long_texts_are_refused(self):
        for t in BAD:
            with self.subTest(t=t[:60]):
                self.assertTrue(replies.problems(t))

    def test_same_text_a_third_time_is_refused(self):
        self.assertEqual(replies.problems("Enjoy it!", ["Enjoy it!"]), [])
        self.assertTrue(replies.problems("Enjoy it!", ["Enjoy it!"] * 2))


class World(unittest.TestCase):
    """replied.json in a temp folder, no stop file, and yu.req records the replies (fail = {comment id: exception})."""
    def setUp(self):
        self.d = Path(tempfile.mkdtemp())
        self.sent, self.fail = [], {}

        def req(method, url, tok, body=None, **k):
            if method == "GET":
                return {"items": [{"id": "UC_EN"}]}, {}
            cid = body["snippet"]["parentId"]
            self.sent.append(cid)
            if cid in self.fail:
                raise self.fail.pop(cid)
            return {}, {}
        for p in (mock.patch.object(replies, "DONE", self.d / "replied.json"), mock.patch.object(yu, "req", req),
                  mock.patch.object(safety, "STOP", self.d / "stop.json"), mock.patch.object(replies, "token", lambda: "t")):
            p.start()
            self.addCleanup(p.stop)

    def run_post(self, items):
        f = self.d / "replies.json"
        f.write_text(json.dumps(items))
        with mock.patch.object(sys, "argv", ["replies", "post", str(f)]):
            replies.main()

    def done(self):
        return json.loads(replies.DONE.read_text())


def item(cid, text=None, **k):
    return dict({"id": cid, "author": "viewer", "reply": f"Nice one, number {cid}!" if text is None else text}, **k)


class Post(World):
    def test_a_refused_reply_is_not_sent_and_stays_unanswered(self):
        self.run_post([item(f"b{i}", t) for i, t in enumerate(BAD)] + [item("ok"), item("s", "", skip=True), item("e", "")])
        self.assertEqual(self.sent, ["ok"])
        self.assertEqual(self.done(), ["ok", "s"])

    def test_cap_per_run(self):
        self.run_post([item(f"c{i}") for i in range(replies.MAX_PER_RUN + 5)])
        self.assertEqual(len(self.sent), replies.MAX_PER_RUN)
        self.run_post([item(f"c{i}") for i in range(replies.MAX_PER_RUN + 5)])     # the rest goes out next time
        self.assertEqual(len(set(self.sent)), len(self.sent))
        self.assertEqual(len(self.sent), replies.MAX_PER_RUN + 5)

    def test_dropped_connection_never_answers_a_viewer_twice(self):
        for exc in (urllib.error.URLError("proxy"), TimeoutError("slow"), SystemExit("YouTube error 503 on POST x: y")):
            with self.subTest(exc=exc):
                self.sent.clear()
                replies.DONE.unlink(missing_ok=True)
                self.fail = {"c3": exc}
                items = [item(f"c{i}") for i in (1, 2, 3, 4)]
                self.run_post(items)
                self.assertEqual(self.sent, ["c1", "c2", "c3"])       # stops there: c4 is not written off
                self.run_post(items)
                self.assertEqual(self.sent, ["c1", "c2", "c3", "c4"])

    def test_a_killed_run_has_already_saved_what_it_sent(self):
        self.fail = {"c2": KeyboardInterrupt()}
        with self.assertRaises(KeyboardInterrupt):
            self.run_post([item("c1"), item("c2")])
        self.assertEqual(self.done(), ["c1", "c2"])

    def test_a_clear_refusal_by_youtube_is_tried_again_later(self):
        self.fail = {"c1": SystemExit("YouTube error 403 on POST comments: forbidden")}
        self.run_post([item("c1"), item("c2")])
        self.assertEqual(self.done(), ["c2"])
        self.run_post([item("c1"), item("c2")])
        self.assertEqual(self.sent, ["c1", "c2", "c1"])


class UploaderReplies(World):
    """youtube_upload --approve all: the episode's comment_replies."""
    def upload(self, gate_ok, approve="all", done=None, replies_=None):
        out = self.d / "output" / "gta6-x"
        out.mkdir(parents=True, exist_ok=True)
        (out / "gta6-x-short.mp4").write_bytes(b"v")
        (out / "gta6-x-short.txt").write_text("TITLE\nGTA 6 x location #Shorts\n\nDESCRIPTION\nWhere x is.\n")
        if done:
            (out / "uploaded.json").write_text(json.dumps(done))
        (self.d / "config").mkdir(exist_ok=True)
        (self.d / "config" / "channel.json").write_text(json.dumps({"channels": {"vice-replay": {"channel_id": "UC_EN"}}}))
        (self.d / "content" / "learn").mkdir(parents=True, exist_ok=True)
        ep = self.d / "gta6-x.json"
        ep.write_text(json.dumps({"slug": "gta6-x", "title": "x", "short": [{"text": "a"}], "comment_replies": replies_ or [
            {"url": "https://www.youtube.com/watch?v=V&lc=c1", "reply": "Nice find!"},
            {"url": "https://www.youtube.com/watch?v=V&lc=c2", "reply": "Look at evil.com"}]}))

        def require(*a, **k):
            if not gate_ok:
                raise approvals.Blocked("facts not re-checked")
        with mock.patch.object(yu, "ROOT", self.d), mock.patch.object(yu, "token", lambda *a: "t"), \
                mock.patch.object(postguard, "registry_entries", lambda: {}), \
                mock.patch.object(postguard, "channel_titles", lambda *a: {}), \
                mock.patch.object(postguard, "channel_recent", lambda *a: []), \
                mock.patch.object(longform, "final_description", lambda ep, desc, **k: desc), \
                mock.patch.object(approvals, "reconcile", lambda *a, **k: None), \
                mock.patch.object(approvals, "require", require), \
                mock.patch.object(approvals, "set_state", lambda *a, **k: None), \
                mock.patch.object(approvals, "upload_result", lambda *a, **k: None), \
                mock.patch.object(yu, "add_to_playlist", lambda *a: None), \
                mock.patch.object(yu, "upload", lambda *a, **k: {"id": "Zz0_testid1", "status": {}}), \
                mock.patch.object(sys, "argv", ["youtube_upload", str(ep), "--approve", approve, "--date", "2099-01-01",
                                                "--at", "8:00 AM"]):
            yu.main()

    def test_blocked_video_sends_no_replies(self):
        self.upload(gate_ok=False)
        self.assertEqual(self.sent, [])

    def test_passed_video_sends_only_replies_that_pass_the_check_and_once(self):
        self.upload(gate_ok=True)
        self.assertEqual(self.sent, ["c1"])
        self.assertEqual(self.done(), ["c1"])                          # studio.replies knows it too
        self.upload(gate_ok=True)
        self.assertEqual(self.sent, ["c1"])

    def test_replies_alone_need_an_uploaded_video(self):
        self.upload(gate_ok=True, approve="replies")
        self.assertEqual(self.sent, [])
        self.upload(gate_ok=True, approve="replies", done={"short": {"id": "Zz0_testid1", "url": "u"}})
        self.assertEqual(self.sent, ["c1"])

    def test_unknown_result_is_never_sent_twice(self):
        self.fail = {"c1": urllib.error.URLError("proxy")}
        two = [{"url": f"https://www.youtube.com/watch?v=V&lc={c}", "reply": f"Nice {c}!"} for c in ("c1", "c2")]
        self.upload(gate_ok=True, replies_=two)
        self.upload(gate_ok=True, replies_=two)
        self.assertEqual(self.sent, ["c1", "c2"])


class NoViewerNames(unittest.TestCase):
    def test_learn_writes_no_author(self):
        d = Path(tempfile.mkdtemp())
        th = {"id": "T1", "snippet": {"videoId": "V1", "totalReplyCount": 0, "topLevelComment": {"snippet": {
            "authorDisplayName": "@viewer", "authorChannelId": {"value": "UC_V"}, "textOriginal": "where?", "likeCount": 2}}}}
        with mock.patch.object(learn, "LEARN", d), mock.patch.object(learn, "call", lambda *a, **k: {"items": [th]}):
            learn.comments("UC_EN", None)
        text = (d / "comments.json").read_text()
        self.assertNotIn("viewer", text)
        self.assertEqual(json.loads(text)[0]["url"], "https://www.youtube.com/watch?v=V1&lc=T1")

    def test_the_committed_file_has_no_author(self):
        rows = json.loads((ROOT / "content" / "learn" / "comments.json").read_text())
        self.assertFalse([r for r in rows if "author" in r])


if __name__ == "__main__":
    unittest.main()
