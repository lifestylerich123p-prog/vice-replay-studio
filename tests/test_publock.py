"""Owner Dec 20: protection against stale schedules, duplicate bookings and simultaneous upload workers
(studio/publock.py, lesson L-worker-stale-queue-dec20). Everything runs against throw-away git repos: a bare 'GitHub'
and two clones standing in for the main chat's and the ops worker's containers."""
import contextlib
import datetime as dt
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
import uuid
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from studio import publock  # noqa: E402

ENV = {"GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@example.invalid",
       "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@example.invalid"}
_STATE = tempfile.mkdtemp(prefix="publock-state-")
_ENV = mock.patch.dict(os.environ, {"XDG_STATE_HOME": _STATE})


def setUpModule():
    # Dec 22 (audit PC-1): every test keeps its container id in a throw-away folder, never in the real home
    _ENV.start()
    getattr(publock, "_KEYS", {}).clear()


def tearDownModule():
    _ENV.stop()
    getattr(publock, "_KEYS", {}).clear()
    shutil.rmtree(_STATE, ignore_errors=True)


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


@mock.patch.dict(os.environ, ENV)
@mock.patch.object(publock.time, "sleep", lambda s: None)
class ContainersAllNamedVm(unittest.TestCase):
    """Dec 22 (audit PC-1): every Claude container's host name is "vm" and each has its own pid namespace, so the old
    hash-of-host-name holder made another container's live run read as dead (pid not here) or as ours (same pid)."""

    def setUp(self):
        self.d = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.d, True)

    @contextlib.contextmanager
    def container(self, name, boot="boot-1"):
        """A container: its own home for the stored id, a kernel boot id, and the host name every container has."""
        home, boot_file = self.d / name, self.d / f"{boot}.id"
        home.mkdir(exist_ok=True)
        if not boot_file.exists():
            boot_file.write_text(str(uuid.uuid4()) + "\n")
        keys = getattr(publock, "_KEYS", {})
        keys.clear()
        try:
            with mock.patch.dict(os.environ, {"XDG_STATE_HOME": str(home)}), \
                    mock.patch("socket.gethostname", return_value="vm"), \
                    mock.patch.object(publock, "BOOT_ID", boot_file, create=True):
                yield publock.me().split(":")[0]
        finally:
            keys.clear()

    def test_a_live_run_in_another_vm_container_is_never_read_as_dead_or_ours(self):
        with tempfile.TemporaryDirectory() as d:
            w = World(d)
            with self.container("main-chat", "boot-a") as key_a:
                lock = publock.acquire("spend upload", w.main)     # holder = key_a + THIS process's pid
                dead = dict(lock, holder=f"{key_a}:999999999")     # a pid that doesn't exist in our namespace
            with self.container("ops-worker", "boot-b") as key_b:
                self.assertNotEqual(key_a, key_b)
                self.assertIn("another upload run holds the publish lock", publock.held_by_other(lock))  # same pid
                self.assertIn(key_a, publock.held_by_other(dead))                                       # pid not here
                with self.assertRaises(publock.Refused):
                    publock.acquire("spend upload", w.worker)
                self.assertFalse(publock.release(w.worker))   # never frees another container's hold
                # only the lease frees another container's hold
                after = publock._parse(lock["expires"]) + dt.timedelta(seconds=1)
                self.assertEqual(publock.held_by_other(dead, now=after), "")
                self.assertEqual(publock.held_by_other(lock, now=after), "")
            with self.container("main-chat", "boot-a"):
                self.assertTrue(publock.release(w.main))
            with self.container("ops-worker", "boot-b") as key_b:
                self.assertTrue(publock.acquire("spend upload", w.worker)["holder"].startswith(key_b + ":"))

    def test_a_copied_container_id_on_another_vm_is_still_another_container(self):
        # e.g. a cached setup snapshot carried the stored id: the kernel boot id still tells the VMs apart
        with self.container("a", "boot-a") as key_a:
            pass
        (self.d / "b").mkdir()
        shutil.copytree(self.d / "a" / "vice-replay", self.d / "b" / "vice-replay")
        with self.container("b", "boot-b") as key_b:
            self.assertNotEqual(key_a, key_b)
            dead = {"act": "hold", "holder": f"{key_a}:999999999", "what": "spend upload",
                    "t": "2026-12-20T03:00:00Z", "expires": "2099-01-01T00:00:00Z"}
            self.assertIn(key_a, publock.held_by_other(dead))

    def test_two_containers_on_one_kernel_are_told_apart_by_their_stored_id(self):
        with self.container("a", "boot-same") as key_a:
            pass
        with self.container("b", "boot-same") as key_b:
            self.assertNotEqual(key_a, key_b)
            dead = {"act": "hold", "holder": f"{key_a}:999999999", "what": "spend upload",
                    "t": "2026-12-20T03:00:00Z", "expires": "2099-01-01T00:00:00Z"}
            self.assertIn(key_a, publock.held_by_other(dead))

    def test_the_same_container_keeps_its_key_across_runs_and_takes_over_its_own_dead_run(self):
        home = self.d / "home"
        env = {**os.environ, "XDG_STATE_HOME": str(home)}
        run = lambda: subprocess.run([sys.executable, "-c", "from studio import publock; print(publock.me())"],
                                     cwd=ROOT, env=env, capture_output=True, text=True, check=True).stdout.strip()
        first, second = run(), run()                      # two separate runs (processes) of this container
        self.assertEqual(first.split(":")[0], second.split(":")[0])
        self.assertNotEqual(first, second)
        with mock.patch.dict(os.environ, {"XDG_STATE_HOME": str(home)}):
            getattr(publock, "_KEYS", {}).clear()
            try:
                self.assertEqual(publock.me().split(":")[0], first.split(":")[0])
                dead = {"act": "hold", "holder": f"{first.split(':')[0]}:999999999", "what": "spend upload",
                        "t": "2026-12-20T03:00:00Z", "expires": "2099-01-01T00:00:00Z"}
                self.assertEqual(publock.held_by_other(dead), "")
            finally:
                getattr(publock, "_KEYS", {}).clear()

    def test_without_a_stored_id_every_process_is_its_own_container(self):
        # stricter, never looser: if the id can't be kept, a run of this container waits for the lease too
        blocked = self.d / "not-a-folder"
        blocked.write_text("x")
        env = {**os.environ, "XDG_STATE_HOME": str(blocked)}
        other = subprocess.run([sys.executable, "-c", "from studio import publock; print(publock.me())"],
                               cwd=ROOT, env=env, capture_output=True, text=True, check=True).stdout.strip()
        with mock.patch.dict(os.environ, {"XDG_STATE_HOME": str(blocked)}):
            getattr(publock, "_KEYS", {}).clear()
            try:
                key = publock.me().split(":")[0]
                self.assertNotEqual(key, other.split(":")[0])
                self.assertEqual(publock.me().split(":")[0], key)   # stable within this run (release still works)
                dead = dict(holder=f"{other.split(':')[0]}:999999999", act="hold", what="spend upload",
                            t="2026-12-20T03:00:00Z", expires="2099-01-01T00:00:00Z")
                self.assertIn("another upload run", publock.held_by_other(dead))
            finally:
                getattr(publock, "_KEYS", {}).clear()

    def test_the_id_lives_outside_git_in_the_home_folder_also_on_a_github_runner(self):
        runner_home = self.d / "runner"
        env = {k: v for k, v in os.environ.items() if k != "XDG_STATE_HOME"}
        env["HOME"] = str(runner_home)
        with mock.patch.dict(os.environ, env, clear=True):
            getattr(publock, "_KEYS", {}).clear()
            try:
                holder = publock.me()
                f = runner_home / ".config" / "vice-replay" / "container-id"
                self.assertRegex(f.read_text().strip(), r"^[0-9a-f]{32}$")
                self.assertRegex(holder, r"^[0-9a-f]{10}:\d+$")
                self.assertNotIn(f.read_text().strip(), holder)   # only a hash of it goes into the lock
                self.assertFalse(str(f.resolve()).startswith(str(ROOT.resolve()) + os.sep))
            finally:
                getattr(publock, "_KEYS", {}).clear()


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
