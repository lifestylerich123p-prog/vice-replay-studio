"""Owner Dec 20: protection against stale schedules, duplicate bookings and simultaneous upload workers
(studio/publock.py, lesson L-worker-stale-queue-dec20). Everything runs against throw-away git repos: a bare 'GitHub'
and two clones standing in for the main chat's and the ops worker's containers."""
import datetime as dt
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from studio import publock  # noqa: E402

ENV = {"GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@example.invalid",
       "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@example.invalid"}


def sh(cwd, *a):
    return subprocess.run(["git", *a], cwd=cwd, capture_output=True, text=True, check=True).stdout


def queue(*bookings):
    """bookings: (slug, lang, date, time)"""
    items = {}
    for slug, lang, d, t in bookings:
        items.setdefault(slug, {"slug": slug, "item": "short"})[lang] = [d, t]
    return {"items": list(items.values())}


class World:
    def __init__(self, d):
        self.d = Path(d)
        self.hooks = self.d / "nohooks"
        self.hooks.mkdir()
        self.origin = self.d / "origin.git"
        sh(self.d, "init", "-q", "--bare", "-b", "main", str(self.origin))
        seed = self.clone("seed")
        self.write(seed, queue(("a", "en", "2026-12-21", "8:00 AM")))
        sh(seed, "add", ".")
        sh(seed, "commit", "-qm", "seed")
        sh(seed, "push", "-q", "origin", "HEAD:main")
        self.main, self.worker = self.clone("main"), self.clone("worker")

    def clone(self, name):
        p = self.d / name
        sh(self.d, "clone", "-q", str(self.origin), str(p))
        sh(p, "config", "core.hooksPath", str(self.hooks))
        sh(p, "checkout", "-q", "-B", "main")
        return p

    @staticmethod
    def write(repo, q):
        f = repo / publock.QUEUE
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(json.dumps(q))

    def push_queue(self, repo, q, msg="book"):
        self.write(repo, q)
        sh(repo, "commit", "-qam", msg)
        sh(repo, "push", "-q", "origin", "HEAD:main")


@mock.patch.dict(os.environ, ENV)
@mock.patch.object(publock.time, "sleep", lambda s: None)
class StaleCheckout(unittest.TestCase):
    def test_a_checkout_behind_github_main_cannot_book_or_upload(self):
        with tempfile.TemporaryDirectory() as d:
            w = World(d)
            self.assertEqual(publock.fresh(w.worker), (True, ""))
            w.push_queue(w.main, queue(("a", "en", "2026-12-21", "8:00 AM"), ("b", "en", "2026-12-21", "6:00 PM")))
            ok, why = publock.fresh(w.worker)
            self.assertFalse(ok)
            self.assertIn("1 commit(s) behind GitHub main", why)
            with self.assertRaises(publock.Refused):
                publock.require_fresh("python -m studio.spend upload", w.worker)
            sh(w.worker, "pull", "-q", "--rebase", "origin", "main")
            self.assertEqual(publock.fresh(w.worker), (True, ""))

    def test_unpushed_local_commits_are_not_stale(self):
        with tempfile.TemporaryDirectory() as d:
            w = World(d)
            w.write(w.worker, queue(("a", "en", "2026-12-21", "8:00 AM"), ("c", "es", "2026-12-21", "7:00 PM")))
            sh(w.worker, "commit", "-qam", "local booking")
            self.assertEqual(publock.fresh(w.worker), (True, ""))


class SlotConflict(unittest.TestCase):
    base = queue(("a", "en", "2026-12-21", "8:00 AM"))

    def test_the_dec20_collision_is_held(self):
        # another container booked Monday 8 AM for a different Short while this run was going
        remote = queue(("x", "en", "2026-12-21", "8:00 AM"))
        it = {"slug": "a", "en": ["2026-12-21", "8:00 AM"]}
        self.assertIn("GitHub main now books EN 2026-12-21 8:00 AM for x", publock.slot_conflict(it, "en", self.base, remote))

    def test_this_runs_own_placement_is_not_a_conflict(self):
        # a reserve placed by this run into a free slot (not pushed yet): main doesn't know it, nothing changed there
        it = {"slug": "r", "es": ["2026-12-21", "7:00 PM"]}
        self.assertEqual(publock.slot_conflict(it, "es", self.base, self.base), "")
        # and a held item this run replaced keeps its slot on main until the push: still this run's decision
        it = {"slug": "r", "en": ["2026-12-21", "8:00 AM"]}
        self.assertEqual(publock.slot_conflict(it, "en", self.base, self.base), "")

    def test_a_short_moved_elsewhere_during_the_run_is_held(self):
        remote = queue(("a", "en", "2026-12-22", "8:00 AM"))
        it = {"slug": "a", "en": ["2026-12-21", "8:00 AM"]}
        self.assertIn("moved a EN to 2026-12-22 8:00 AM", publock.slot_conflict(it, "en", self.base, remote))

    def test_unreadable_main_queue_refuses(self):
        it = {"slug": "a", "en": ["2026-12-21", "8:00 AM"]}
        self.assertIn("can't be read", publock.slot_conflict(it, "en", self.base, None))

    @mock.patch.dict(os.environ, ENV)
    @mock.patch.object(publock.time, "sleep", lambda s: None)
    def test_queue_guard_rereads_github_before_each_upload(self):
        with tempfile.TemporaryDirectory() as d:
            w = World(d)
            g = publock.QueueGuard(w.worker)
            it = {"slug": "a", "en": ["2026-12-21", "8:00 AM"]}
            self.assertEqual(g.check(it, "en"), "")
            w.push_queue(w.main, queue(("z", "en", "2026-12-21", "8:00 AM")), "main chat rebooked Monday")
            self.assertIn("for z", g.check(it, "en"))


@mock.patch.dict(os.environ, ENV)
@mock.patch.object(publock.time, "sleep", lambda s: None)
class OneUploadRunAtATime(unittest.TestCase):
    def test_second_container_is_refused_while_the_lease_is_live_and_gets_it_after_release(self):
        with tempfile.TemporaryDirectory() as d:
            w = World(d)
            with mock.patch.object(publock, "me", lambda: "aaaaaaaaaa:1"):
                lock = publock.acquire("spend upload", w.main)
                self.assertEqual(lock["act"], "hold")
            with mock.patch.object(publock, "me", lambda: "bbbbbbbbbb:2"):
                with self.assertRaises(publock.Refused) as e:
                    publock.acquire("spend upload", w.worker)
                self.assertIn("another upload run holds the publish lock", str(e.exception))
                self.assertFalse(publock.release(w.worker))          # can't free someone else's lock
            with mock.patch.object(publock, "me", lambda: "aaaaaaaaaa:1"):
                self.assertTrue(publock.release(w.main))
            with mock.patch.object(publock, "me", lambda: "bbbbbbbbbb:2"):
                self.assertEqual(publock.acquire("spend upload", w.worker)["holder"], "bbbbbbbbbb:2")

    def test_an_expired_lease_never_blocks_publishing(self):
        old = {"act": "hold", "holder": "cccccccccc:9", "what": "spend upload", "t": "2026-12-20T03:00:00Z",
               "expires": "2026-12-20T04:00:00Z"}
        self.assertEqual(publock.held_by_other(old, now=dt.datetime(2026, 12, 20, 4, 1, tzinfo=dt.timezone.utc)), "")
        self.assertIn("cccccccccc:9", publock.held_by_other(old, now=dt.datetime(2026, 12, 20, 3, 30,
                                                                                    tzinfo=dt.timezone.utc)))

    def test_a_dead_run_of_this_same_container_is_taken_over(self):
        host = publock.me().split(":")[0]
        dead = {"act": "hold", "holder": f"{host}:999999999", "what": "spend upload", "t": "2026-12-20T03:00:00Z",
                "expires": "2099-01-01T00:00:00Z"}
        self.assertEqual(publock.held_by_other(dead), "")

    def test_the_lock_records_no_identity_beyond_a_host_hash_and_pid(self):
        holder = publock.me()
        host, pid = holder.split(":")
        self.assertRegex(host, r"^[0-9a-f]{10}$")
        self.assertEqual(int(pid), os.getpid())


class Wired(unittest.TestCase):
    def test_upload_booking_and_swap_commands_use_the_guards(self):
        spend = (ROOT / "studio" / "spend.py").read_text()
        self.assertIn('publock.require_fresh("python -m studio.spend upload")', spend)
        self.assertIn("publock.acquire(", spend)
        self.assertIn("guard=publock.QueueGuard()", spend)
        self.assertIn("publock.release()", spend)
        self.assertIn("publock.require_fresh", (ROOT / "studio" / "schedule.py").read_text())
        self.assertIn('publock.require_fresh("python -m studio.reserve place")', (ROOT / "studio" / "reserve.py").read_text())


if __name__ == "__main__":
    unittest.main()
