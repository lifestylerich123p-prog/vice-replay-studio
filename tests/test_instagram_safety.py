"""Dec 27 (security review F2, F3, F7): the emergency stop during a drain, temporary hosting that never touches the site
checkout, one run at a time, and the queue's checks for posts made by hand. No network: throwaway git repositories on
this disk, and a stand-in for the Instagram API."""
import contextlib
import datetime as dt
import io
import json
import subprocess
import sys
import tempfile
import unittest
import urllib.error
from pathlib import Path
from unittest import mock

from studio import instagram_upload as ig
from studio import safety

LINK = "https://www.instagram.com/reel/{}/"


def git(cwd, *args):
    return subprocess.run(["git", "-c", "user.name=T", "-c", "user.email=noreply@anthropic.com", "-c",
                           "core.hooksPath=/dev/null", *args], cwd=cwd, check=True, capture_output=True, text=True).stdout.strip()


class Live:
    status = 200

    def __enter__(self):
        return self

    def __exit__(self, *a):
        pass


class Hosting(unittest.TestCase):
    """F3, as reproduced: a clone holding one unpushed commit ("UNTESTED BUILD") and one staged draft."""

    def setUp(self):
        d = tempfile.TemporaryDirectory()
        self.addCleanup(d.cleanup)
        t = Path(d.name)
        self.remote, self.site, self.other = t / "remote.git", t / "site", t / "other"
        git(t, "init", "-q", "--bare", "-b", "main", str(self.remote))
        git(t, "clone", "-q", str(self.remote), str(self.other))
        git(self.other, "checkout", "-q", "-B", "main")
        (self.other / "index.html").write_text("live")
        git(self.other, "add", ".")
        git(self.other, "commit", "-qm", "Website: live")
        git(self.other, "push", "-q", "origin", "main")
        git(t, "clone", "-q", str(self.remote), str(self.site))
        (self.site / "index.html").write_text("untested")
        git(self.site, "commit", "-qam", "UNTESTED BUILD")
        (self.site / "draft.html").write_text("draft")
        git(self.site, "add", "draft.html")
        (self.site / "notes.txt").write_text("not even staged")
        self.video = t / "v.mp4"
        self.video.write_bytes(b"\x00video\r\n\x01")
        self.sleeps = []
        for p in (mock.patch.object(ig, "SITE", self.site), mock.patch.object(ig, "STILL_PUBLIC", []),
                  mock.patch.object(ig.time, "sleep", self.sleeps.append)):
            p.start()
            self.addCleanup(p.stop)
        self.before = self.checkout()

    def checkout(self):
        return (git(self.site, "rev-parse", "HEAD"), git(self.site, "status", "--porcelain", "--branch"),
                git(self.site, "diff", "--cached"), git(self.site, "symbolic-ref", "HEAD"))

    def tree(self):
        return git(self.remote, "ls-tree", "-r", "--name-only", "main").splitlines()

    def live(self, error=None):
        return mock.patch.object(ig.urllib.request, "urlopen", mock.Mock(return_value=Live(), side_effect=error))

    def untouched(self):
        now = self.checkout()
        # the "## main...origin/main" line may count the remote's new commits; nothing else may differ
        self.assertEqual((now[0], now[1].splitlines()[1:], *now[2:]),
                         (self.before[0], self.before[1].splitlines()[1:], *self.before[2:]))
        self.assertFalse((self.site / "r").exists())

    def test_only_the_video_goes_live_and_the_checkout_is_untouched(self):
        with self.live():
            url, dest = ig.host_publicly(self.video)
        self.assertEqual(url, f"https://vicereplay.com/r/{dest.name}")
        self.assertEqual(self.tree(), ["index.html", f"r/{dest.name}"])
        self.assertEqual(git(self.remote, "show", "main:index.html"), "live")
        blob = subprocess.run(["git", "show", f"main:r/{dest.name}"], cwd=self.remote, capture_output=True).stdout
        self.assertEqual(blob, self.video.read_bytes())
        self.untouched()
        ig.unhost(dest)
        self.assertEqual(self.tree(), ["index.html"])
        self.untouched()
        self.assertEqual(git(self.remote, "log", "--format=%s", "main").splitlines(),
                         ["Remove temporary Reel upload", "Temporary Reel upload", "Website: live"])
        self.assertEqual(ig.STILL_PUBLIC, [])

    def test_several_files_in_one_commit_and_the_release_check_knows_the_messages(self):
        from studio import approvals
        with self.live():
            urls, dests = ig.host_many([self.video, self.video])
        self.assertEqual(len(self.tree()), 3)
        ig.unhost_many(dests)
        self.assertEqual(self.tree(), ["index.html"])
        subjects = git(self.remote, "log", "--format=%s", "main").splitlines()[:2]
        self.assertEqual(subjects, ["Remove temporary Instagram upload", "Temporary Instagram upload"])
        self.assertLessEqual(set(subjects), approvals.IG_TEMP_COMMITS)

    def competing_push(self, times):
        """Another session pushes between our fetch and our push, `times` times."""
        real, left = subprocess.run, [times]

        def run(cmd, *a, **k):
            if "push" in cmd and str(ig.SITE) in cmd and left[0]:
                left[0] -= 1
                git(self.other, "pull", "-q", "--rebase", "origin", "main")
                (self.other / f"page{len(self.tree())}.html").write_text("release")
                git(self.other, "add", ".")
                git(self.other, "commit", "-qm", "Website: release")
                git(self.other, "push", "-q", "origin", "main")
            return real(cmd, *a, **k)
        return mock.patch.object(ig.subprocess, "run", run)

    def test_a_competing_push_is_kept_and_ours_is_tried_again(self):
        with self.live(), self.competing_push(1):
            url, dest = ig.host_publicly(self.video)
        self.assertEqual(self.tree(), ["index.html", "page1.html", f"r/{dest.name}"])
        with self.competing_push(2):
            ig.unhost(dest)
        self.assertEqual(self.tree(), ["index.html", "page1.html", "page3.html", "page4.html"])
        self.untouched()

    def test_a_removal_that_keeps_failing_is_said_loudly_and_never_raises(self):
        with self.live():
            _, dest = ig.host_publicly(self.video)
        out = io.StringIO()
        with self.competing_push(99), contextlib.redirect_stdout(out):
            ig.unhost(dest)
        self.assertIn("WARNING", out.getvalue())
        self.assertIn(f"r/{dest.name}", out.getvalue())
        self.assertIn(f"r/{dest.name}", ig._left_note())

    def test_a_video_that_never_goes_live_is_taken_down(self):
        for err in (urllib.error.URLError("404"), TimeoutError("slow"), KeyboardInterrupt()):
            for host in (ig.host_publicly, lambda f: ig.host_many([f])):
                with self.live(err), self.assertRaises(KeyboardInterrupt if isinstance(err, KeyboardInterrupt)
                                                                   else SystemExit):
                    host(self.video)
                self.assertEqual(self.tree(), ["index.html"], repr(err))

    def test_nothing_pushed_means_nothing_to_take_down(self):
        git(self.site, "remote", "set-url", "origin", str(self.remote) + "-gone")
        with mock.patch.object(ig, "unhost") as un, self.assertRaises(ig.SiteGitError):
            ig.host_publicly(self.video)
        un.assert_not_called()


class Posting(unittest.TestCase):
    """run_queue, drain and posting by hand against a stand-in account."""

    def setUp(self):
        d = tempfile.TemporaryDirectory()
        self.addCleanup(d.cleanup)
        self.t = Path(d.name)
        self.video = self.t / "clip.mp4"
        self.video.write_bytes(b"v")
        self.queue = self.t / "reels_queue.json"
        self.stop = self.t / "emergency-stop.json"
        self.account, self.reads, self.unhosted, self.on_host = [], [0], [], lambda: None

        def host(video):
            self.on_host()
            return "https://x.test/r/a.mp4", Path("r/a.mp4")
        for p in (mock.patch.object(ig, "QUEUE", self.queue), mock.patch.object(safety, "STOP", self.stop),
                  mock.patch.object(ig, "call", self.api), mock.patch.object(ig, "host_publicly", host),
                  mock.patch.object(ig, "unhost", self.unhosted.append), mock.patch.object(ig, "MIN_GAP_MIN", 60),
                  mock.patch.object(ig, "MAX_PER_DAY", 4), mock.patch.object(ig, "ig_user_id", lambda: "uid"),
                  mock.patch.object(ig.time, "sleep", lambda s: None), mock.patch.object(ig, "LAST_GAP_WAIT", [0])):
            p.start()
            self.addCleanup(p.stop)

    def put(self, caption, minutes_ago=0):
        ts = dt.datetime.now(dt.timezone.utc) - dt.timedelta(minutes=minutes_ago)
        self.account.insert(0, {"caption": caption, "permalink": LINK.format(len(self.account)),
                                "timestamp": ts.strftime("%Y-%m-%dT%H:%M:%S+0000")})

    def api(self, method, path, params=None):
        if path == "uid/media" and method == "GET":
            self.reads[0] += 1
            return {"data": list(self.account)}
        if path == "uid/media":
            self.pending = params.get("caption")
            return {"id": "c1"}
        if path == "uid/media_publish":
            self.put(self.pending)
            return {"id": "p1"}
        if path == "p1":
            return {"permalink": self.account[0]["permalink"]}
        return {"status_code": "FINISHED"}

    def fill(self, n):
        self.queue.write_text(json.dumps([{"at": f"2000-01-0{k + 1} 08:00", "video": str(self.video), "caption": f"clip {k}"}
                                          for k in range(n)]))

    def items(self):
        return json.loads(self.queue.read_text())

    def turn_stop_on(self, *_):
        safety.write_json(self.stop, {"stopped": True, "why": "test"})

    def age_account(self, *_):
        for m in self.account:
            m["timestamp"] = "2000-01-01T00:00:00+0000"
        q = self.items()
        for i in q:
            if i.get("posted_at"):
                i["posted_at"] = "2000-01-01 00:00"
        self.queue.write_text(json.dumps(q))

    def run_main(self, *args):
        out = io.StringIO()
        with mock.patch.object(sys, "argv", ["instagram_upload", *args]), contextlib.redirect_stdout(out):
            ig.main()
        return out.getvalue()

    # F2 -----------------------------------------------------------------------------------------------------------
    def test_a_stop_during_the_wait_ends_the_drain(self):
        self.fill(3)

        def wait(_):
            self.age_account()
            self.turn_stop_on()
        self.assertEqual(ig.drain("uid", 3, sleep=wait), 1)
        self.assertEqual(len(self.account), 1)
        self.assertEqual(sum(1 for i in self.items() if not i.get("posted")), 2)
        self.assertEqual(len(self.unhosted), 1)  # the stopped run didn't even put its video on the website

    def test_a_stop_while_the_video_is_processing_posts_nothing_and_still_removes_the_file(self):
        self.fill(1)
        self.on_host = self.turn_stop_on
        self.assertEqual(ig.run_queue("uid"), "stopped")
        self.assertEqual((self.account, len(self.unhosted)), ([], 1))
        self.assertNotIn("posted", self.items()[0])

    def test_carousels_and_images_ask_the_stop_too(self):
        self.turn_stop_on()
        taken = []
        with mock.patch.object(ig, "host_many", lambda f: (["u"] * len(f), ["d"])), \
                mock.patch.object(ig, "unhost_many", taken.append):
            for post in (lambda: ig.post_carousel("uid", ["a", "b"], "x"), lambda: ig.post_image("uid", "a", "x")):
                with self.assertRaises(SystemExit):
                    post()
        self.assertEqual((self.account, len(taken)), ([], 2))

    # F7 -----------------------------------------------------------------------------------------------------------
    def test_a_second_run_at_the_same_time_posts_nothing(self):
        self.fill(2)
        second = []
        self.on_host = lambda: second.append(ig.run_queue("uid")) if not second else None
        self.assertEqual(ig.run_queue("uid"), "posted")
        self.assertEqual((second, len(self.account)), (["busy"], 1))
        self.age_account()
        self.assertEqual(ig.run_queue("uid"), "posted")  # the lock is free again

    def test_a_drain_waits_for_the_other_run(self):
        self.fill(1)
        answers, slept = iter(["busy", "none"]), []
        with mock.patch.object(ig, "run_queue", lambda uid: next(answers)):
            ig.drain("uid", 2, sleep=slept.append)
        self.assertEqual(slept, [5 * 60 + 30])

    def test_the_same_reel_posted_by_another_machine_meanwhile_is_not_posted_again(self):
        self.fill(2)
        self.on_host = lambda: self.put("clip 0")
        self.assertEqual(ig.run_queue("uid"), "gap")
        self.assertGreater(ig.LAST_GAP_WAIT[0], 55 * 60)
        self.assertEqual((len(self.account), len(self.unhosted)), (1, 1))
        first, other = self.items()
        self.assertEqual(first["posted"], LINK.format(0))
        self.assertIn("found_on_instagram", first)
        self.assertNotIn("posted", other)

    def test_the_cap_reached_meanwhile_stops_the_post(self):
        self.fill(1)
        self.on_host = lambda: [self.put(f"other {k}") for k in range(4)]
        self.assertEqual(ig.run_queue("uid"), "cap")
        self.assertEqual(len(self.account), 4)
        self.assertNotIn("posted", self.items()[0])

    def test_one_failed_read_right_before_publishing_is_asked_again(self):
        for err in (SystemExit("Instagram API 500"), urllib.error.URLError("reset"), TimeoutError()):
            self.account.clear()
            self.fill(1)
            fail, real = [], self.api

            def api(method, path, params=None):
                if fail and method == "GET" and path == "uid/media":
                    raise fail.pop()
                return real(method, path, params)
            self.on_host = lambda: fail.append(err)
            with mock.patch.object(ig, "call", api):
                self.assertEqual(ig.run_queue("uid"), "posted")
            self.assertEqual((len(self.account), fail), (1, []))
            self.on_host = lambda: fail.extend([err, err])  # still no answer: nothing goes out unchecked
            self.account.clear()
            self.fill(1)
            with mock.patch.object(ig, "call", api), self.assertRaises(type(err)):
                ig.run_queue("uid")
            self.assertEqual(self.account, [])
            self.assertNotIn("posted", self.items()[0])

    def test_a_file_left_public_is_named_also_when_nothing_was_posted(self):
        self.fill(1)
        self.on_host = self.turn_stop_on
        out = io.StringIO()
        with mock.patch.object(ig, "STILL_PUBLIC", ["r/a.mp4"]), contextlib.redirect_stdout(out):
            ig.run_queue("uid")
        self.assertIn("r/a.mp4", out.getvalue().splitlines()[-2])  # the line studio.wakeup reports

    def test_campaign_clips_of_one_slot_still_go_out_together(self):
        self.queue.write_text(json.dumps([{"at": "2000-01-01 08:00", "video": str(self.video), "campaign": "C",
                                           "caption": "the same long opening words of both campaign clips, credit and tags"}
                                          for _ in range(2)]))
        self.assertEqual(ig.run_queue("uid"), "posted")
        self.assertEqual(len(self.account), 2)
        self.assertEqual([i["posted"] for i in self.items()], [LINK.format(0), LINK.format(1)])

    def test_changes_made_to_the_queue_during_a_post_survive(self):
        self.fill(3)

        def meanwhile():
            q = self.items()
            q[0]["note"] = "added"
            q[1]["at"] = "2099-01-01 08:00"
            del q[2]
            q.append({"at": "2099-01-02 08:00", "video": "new.mp4", "caption": "new"})
            self.queue.write_text(json.dumps(q))
        self.on_host = meanwhile
        self.assertEqual(ig.run_queue("uid"), "posted")
        q = self.items()
        self.assertEqual([i["at"] for i in q], ["2000-01-01 08:00", "2099-01-01 08:00", "2099-01-02 08:00"])
        self.assertEqual((q[0]["note"], q[0]["posted"]), ("added", LINK.format(0)))
        self.assertTrue(all("posted" not in i for i in q[1:]))

    def test_a_post_whose_item_was_removed_is_still_recorded(self):
        self.fill(1)
        self.on_host = lambda: self.queue.write_text("[]")
        ig.run_queue("uid")
        self.assertEqual([i["posted"] for i in self.items()], [LINK.format(0)])

    # by hand ------------------------------------------------------------------------------------------------------
    def refused(self, *args):
        with self.assertRaises(SystemExit) as e:
            self.run_main(*args)
        return str(e.exception)

    def test_by_hand_keeps_cap_spacing_and_duplicates(self):
        hand = (str(self.video), "--caption", "by hand")
        self.put("something else", minutes_ago=10)
        self.assertIn("under 60 min ago", self.refused(*hand))
        self.account.clear()
        self.put("by hand", minutes_ago=3000)
        self.assertIn("Already on Instagram", self.refused(*hand))
        self.account.clear()
        with mock.patch.object(ig, "MAX_PER_DAY", 0):
            self.assertIn("Daily limit", self.refused(*hand))
        self.assertEqual((self.account, self.unhosted), ([], []))
        self.assertIn("Posted Reel: " + LINK.format(0), self.run_main(*hand))

    def test_by_hand_looks_again_right_before_publishing(self):
        self.on_host = lambda: self.put("by hand")
        self.assertIn("Already on Instagram", self.refused(str(self.video), "--caption", "by hand"))
        self.assertEqual((len(self.account), len(self.unhosted)), (1, 1))

    def test_by_hand_needs_the_short_public_on_youtube_also_when_given_as_a_file(self):
        (self.t / "episodes").mkdir()
        (self.t / "episodes" / "gta6-x.json").write_text(json.dumps({"slug": "gta6-x", "title": "GTA 6 x"}))
        f = self.t / "output" / "gta6-x" / "gta6-x-short.mp4"
        f.parent.mkdir(parents=True)
        f.write_bytes(b"v")
        asked = []

        def public(ep, item=None):
            asked.append((Path(ep).name, item or "short"))
            return False, "YouTube doesn't report it public: v private"
        with mock.patch.object(ig, "ROOT", self.t), mock.patch.object(ig, "youtube_public", public):
            self.assertIn("doesn't report it public", self.refused("--episode", str(self.t / "episodes" / "gta6-x.json")))
            self.assertIn("doesn't report it public", self.refused(str(f), "--caption", "x"))
        self.assertEqual(asked, [("gta6-x.json", "short")] * 2)
        self.assertEqual(self.account, [])

    def test_carousel_by_hand_is_checked_before_the_cards_are_built(self):
        spec = self.t / "c.json"
        spec.write_text(json.dumps({"caption": "cards"}))
        self.put("something else", minutes_ago=1)
        self.assertIn("under 60 min ago", self.refused("--carousel", str(spec)))

    def test_force_skips_the_four_checks_but_never_the_stop_or_the_lock(self):
        self.put("by hand", minutes_ago=1)
        hand = (str(self.video), "--caption", "by hand", "--force")
        self.assertIn("Posted Reel", self.run_main(*hand))
        with ig._one_run() as mine:
            self.assertTrue(mine)
            self.assertIn("Another Instagram run", self.refused(*hand))
        self.on_host = self.turn_stop_on
        self.assertIn("EMERGENCY STOP", self.refused(*hand))
        self.assertEqual(len(self.account), 2)


if __name__ == "__main__":
    unittest.main()
