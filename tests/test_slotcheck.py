"""Owner Dec 28 (fewer credits, better work): one command checks every Short whose slot just passed."""
import datetime as dt
import json
import tempfile
import unittest
from pathlib import Path

from studio import safety, slotcheck as s

NOW = dt.datetime(2026, 12, 28, 18, 10, tzinfo=s.ET)


HOLD = {("held", "short", "youtube-en"): {"why": "fact", "slot": ["2026-12-28", "6:00 PM"]}}


def rec(slug, at, plat="youtube-en", state="SCHEDULED", vid=None, item="short", day="2026-12-28"):
    return {"slug": slug, "item": item, "platform": plat, "state": state, "publish": [day, at], "video_id": vid or f"id-{slug}"}


class Due(unittest.TestCase):
    def pick(self, *rows, holds=None, seen=()):
        return [x[1] for x in s.due({str(n): r for n, r in enumerate(rows)}, holds or {}, NOW, lambda v: v in seen)]

    def test_videos_whose_slot_just_passed_oldest_first(self):
        self.assertEqual(self.pick(rec("six", "6:00 PM"), rec("four", "4:00 PM", "youtube-es"), rec("seven", "7:00 PM"),
                                   rec("long", "7:00 AM", item="main"), rec("long-es", "7:00 AM", "youtube-es", item="main"), rec("old", "6:00 AM", day="2026-12-27"),
                                   rec("yesterday", "7:00 PM", day="2026-12-27")), ["yesterday", "long", "four", "six"])

    def test_too_early_not_uploaded_done_and_held_are_never_due(self):
        early = rec("early", "6:05 PM")
        none = rec("none", "6:00 PM")
        none["video_id"] = None
        self.assertEqual(self.pick(early, none, rec("done", "6:00 PM"), rec("held", "6:00 PM"),
                                   rec("review", "6:00 PM", state="NEEDS_REVIEW"), rec("ig", "6:00 PM", "instagram"),
                                   holds=HOLD, seen=["id-done"]), [])

    def test_an_old_hold_never_hides_a_short_booked_again(self):
        old = {k: {**v, "slot": ["2026-12-05", "6:00 PM"]} for k, v in HOLD.items()}
        self.assertEqual(self.pick(rec("held", "6:00 PM"), holds=old), ["held"])

    def test_a_public_short_without_our_comment_is_still_due(self):
        self.assertEqual(self.pick(rec("nocomment", "4:00 PM", state="PUBLISHED")), ["nocomment"])


class Check(unittest.TestCase):
    ITEMS = [("a", "one", "en", NOW), ("b", "two", "es", NOW)]

    def test_one_failure_never_hides_the_others_and_views_are_read_once(self):
        calls = []

        def run(vid, slug, lang, snapshot=False):
            calls.append((vid, lang, snapshot))
            if vid == "a":
                raise RuntimeError("boom")
            return "verified public; comment posted", False
        lines, bad = s.check(self.ITEMS, run, lambda v: v == "b")
        self.assertEqual(calls, [("a", "en", False), ("b", "es", True)])
        self.assertTrue(bad)
        self.assertIn("boom", lines[0])
        self.assertIn("comment posted", lines[1])

    def test_a_step_that_gave_up_is_never_calm(self):
        lines, bad = s.check(self.ITEMS[:1], lambda *a, **k: ("comment: gave up after 4 attempts", False), lambda v: False)
        self.assertTrue(bad)
        self.assertIn("NOT FINISHED", lines[0])

    def test_a_commit_left_from_an_earlier_run_is_pushed(self):
        calls = []

        def git(*a):
            calls.append(a)
            return (0, "1") if a[0] == "rev-list" else (0, "")
        self.assertEqual(s.save(git=git, module=lambda *a, **k: (0, [])), (True, "saved and pushed"))
        ok, msg = s.save(git=git, module=lambda *a, **k: (1, ["[FAIL] sync: conflict"]))
        self.assertFalse(ok)
        self.assertIn("conflict", msg)
        self.assertIn(("rebase", "--abort"), calls)
        self.assertEqual(s.save(git=lambda *a: (0, "0")), (True, "nothing to save"))

    def test_the_emergency_stop_ends_the_run(self):
        def run(*a, **k):
            raise safety.Stopped("stop")
        with self.assertRaises(safety.Stopped):
            s.check(self.ITEMS, run, lambda v: True)

    def test_state_files_are_committed_but_anyones_work_stops_the_run(self):
        did = []

        def git(status):
            def g(*a):
                did.append(a)
                return 0, (status if a[0] == "status" else "")
            return g
        self.assertIsNone(s.tidy_tree(git("")))
        self.assertIsNone(s.tidy_tree(git(" M content/learn/quota.json")))
        self.assertEqual(did[-1][-1], "content/learn/quota.json")
        n = len(did)
        self.assertIn("approved_queue", s.tidy_tree(git(" M content/learn/quota.json\n M content/learn/approved_queue.json")))
        self.assertFalse(any(a[0] == "commit" for a in did[n:]))

    def test_the_website_is_down_only_when_a_critical_page_fails(self):
        def res(*levels):
            return lambda mode: {"pages": [1, 2], "problems": [{"level": x, "what": f"/{x} returned 503"} for x in levels]}
        self.assertEqual(s.website(res()), ("site: 2 pages up", False))
        self.assertFalse(s.website(res("warn"))[1])
        line, down = s.website(res("critical", "warn"))
        self.assertTrue(down)
        self.assertEqual(line, "SITE DOWN: /critical returned 503")

        def boom(mode):
            raise OSError("no network")
        self.assertTrue(s.website(boom)[1])  # a check that couldn't run is never called fine

    def test_log_line_has_the_fields_the_daily_report_reads(self):
        d = Path(tempfile.mkdtemp())
        s.log("x", "worker", True, d)
        row = json.loads((d / "ops-alerts.jsonl").read_text())
        self.assertEqual((row["job"], row["by"], row["needs_owner"], row["needs_look"]), ("slot-check", "worker", False, True))
        self.assertIsNotNone(dt.datetime.fromisoformat(row["at"]).tzinfo)


if __name__ == "__main__":
    unittest.main()
