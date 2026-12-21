"""Outage dry-run (Dec 21, docs/OUTAGE-RESILIENCE-2026-12-20.md item 3): it only reads and reports. Slots come from the
gate's config, booked + uploaded items come first, free slots take reserves oldest first, an empty pool is a GAP, and
anything the gate says that the fallback can't fix itself is a HOLD (never a looser rule)."""
import datetime as dt
import re
import unittest
from pathlib import Path

from studio import fallback as F

ROOT = Path(__file__).resolve().parent.parent
NOW = dt.datetime(2026, 12, 21, 3, 0, tzinfo=F.ET)
TIMES = {"en": ["6:00 PM", "8:00 AM"], "es": ["12:30 PM", "7:00 PM"]}


def queue(*items):
    return {"items": list(items), "paused": [{"slug": "paused-one", "en": ["2026-12-22", "8:00 AM"]}]}


class TimelineTest(unittest.TestCase):
    def test_slots_are_in_time_order_per_day(self):
        s = F.slots(dt.date(2026, 12, 21), 2, TIMES["en"])
        self.assertEqual(s, [("2026-12-21", "8:00 AM"), ("2026-12-21", "6:00 PM"),
                             ("2026-12-22", "8:00 AM"), ("2026-12-22", "6:00 PM")])

    def test_uploaded_booked_reserve_then_gap(self):
        q = queue({"slug": "a", "item": "short", "en": ["2026-12-21", "8:00 AM"]},
                  {"slug": "b", "item": "short", "en": ["2026-12-21", "6:00 PM"]})
        regs = {"en": {"vid1": {"slug": "a", "item": "short"}}, "es": {}}
        res = {"reserves": {"r2:en": {"registered": "2026-12-10"}, "r1:en": {"registered": "2026-12-01"},
                            "used:en": {"registered": "2026-11-01", "placed": "2026-12-01"},
                            "b:en": {"registered": "2026-11-02"}}}  # b is booked: never counted twice
        tl = F.timeline(q, regs, res, dt.date(2026, 12, 21), 2, NOW, TIMES)["en"]
        self.assertEqual([(r["kind"], r["slug"]) for r in tl],
                         [("uploaded", "a"), ("booked", "b"), ("reserve", "r1"), ("reserve", "r2")])
        tl3 = F.timeline(q, regs, res, dt.date(2026, 12, 21), 3, NOW, TIMES)["en"]
        self.assertEqual(tl3[-1]["kind"], "gap")
        self.assertEqual(F.cover(tl3), (4, 2.0))

    def test_paused_items_and_past_slots_are_not_coverage(self):
        q = queue({"slug": "a", "item": "short", "es": ["2026-12-21", "12:30 PM"]})
        late = dt.datetime(2026, 12, 21, 13, 0, tzinfo=F.ET)
        tl = F.timeline(q, {"en": {}, "es": {}}, {}, dt.date(2026, 12, 21), 2, late, TIMES)
        self.assertEqual(tl["es"][0]["kind"], "passed")
        self.assertNotIn("paused-one", [r["slug"] for r in tl["en"]])
        self.assertEqual(F.cover(tl["es"])[0], 0)  # a passed slot is skipped, then the first gap ends the run

    def test_eligible_set_narrows_the_pool(self):
        res = {"reserves": {"ok:es": {"registered": "1"}, "bad:es": {"registered": "0"}}}
        tl = F.timeline(queue(), {"en": {}, "es": {}}, res, dt.date(2026, 12, 22), 1, NOW, TIMES,
                        eligible={"en": set(), "es": {"ok"}})
        self.assertEqual([r["slug"] for r in tl["es"]], ["ok", None])

    def test_a_hold_ends_the_cover(self):
        rows = [{"kind": "booked", "holds": []}, {"kind": "booked", "holds": ["QA"]}, {"kind": "reserve"}]
        self.assertEqual(F.cover(rows), (1, 0.5))


class ClassifyTest(unittest.TestCase):
    def test_routine_steps_vs_holds(self):
        steps, holds = F.classify(["no rendered video x-short.mp4", "sources: a claim is reported, not confirmed"],
                                  ["facts last re-checked 2026-12-18: re-check within 2 days of the slot",
                                   "the test suite hasn't passed on the current code (python -m studio.approvals tests)"])
        self.assertEqual(len(steps), 3)
        self.assertEqual(holds, ["sources: a claim is reported, not confirmed"])

    def test_title_mismatch_is_a_hold_unless_the_render_is_stale(self):
        msg = "rendered title 'A' differs from the episode's 'B': re-render"
        self.assertEqual(F.classify([msg], [])[1], [msg])
        self.assertEqual(F.classify([msg], [], "stale-package")[1], [])

    def test_never_looser_than_the_gate(self):
        for msg in ("already uploaded (registry)", "the slot 2026-12-21 8:00 AM has passed: never post a missed slot "
                    "automatically", "auto-publishing is paused (owner)", "QA: black frames"):
            self.assertEqual(F.classify([msg], [])[1], [msg], msg)


class ReadOnlyTest(unittest.TestCase):
    SRC = (ROOT / "studio" / "fallback.py").read_text()

    def test_no_writes_uploads_or_keys(self):
        bad = re.findall(r"write_text|\.write\(|\b_save\(|\bevaluate\(|apply=True|youtube_es|studio\.ship|"
                         r"\bupload\(|publock|\bplace\(|\brestore\(", self.SRC)
        self.assertEqual(bad, [])
        self.assertIn("apply=False", self.SRC)

    def test_replay_reads_git_without_checkout(self):
        self.assertRegex(self.SRC, r'"git", "-C", str\(root\), "show"')
        self.assertNotRegex(self.SRC, r'"checkout"|"reset"|"stash"')


if __name__ == "__main__":
    unittest.main()
