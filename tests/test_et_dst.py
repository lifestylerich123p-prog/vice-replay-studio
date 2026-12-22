"""Dec 22 (audit OPS-8): 'ET' is America/New_York, not a fixed UTC-5. From Mar 8, 2027 (EDT, UTC-4) a fixed offset put
Instagram wake-ups an hour late, kept public Shorts 'SCHEDULED' an hour too long and counted usage on the wrong day."""
import datetime as dt
import json
import tempfile
import unittest
from pathlib import Path
from zoneinfo import ZoneInfo

from studio import brief, facts, usage, wakeup

NY = ZoneInfo("America/New_York")
SUMMER = dt.datetime(2027, 3, 15, 9, 30, tzinfo=NY)          # EDT: 13:30 UTC


class EasternTime(unittest.TestCase):
    def test_every_module_uses_new_york_time(self):
        for m in (brief, facts, usage, wakeup):
            self.assertEqual(dt.datetime(2027, 3, 15, 12, tzinfo=m.ET).utcoffset(), dt.timedelta(hours=-4), m.__name__)
            self.assertEqual(dt.datetime(2026, 12, 22, 12, tzinfo=m.ET).utcoffset(), dt.timedelta(hours=-5), m.__name__)

    def test_instagram_item_due_on_time_in_summer(self):
        learn = Path(tempfile.mkdtemp())
        (learn / "reels_queue.json").write_text(json.dumps({"items": [
            {"id": "a", "at": "2027-03-15 09:00"}, {"id": "b", "at": "2027-03-15 10:00"}]}))
        due = [it["id"] for it in wakeup.ig_due(now=SUMMER.astimezone(dt.timezone.utc), learn=learn)]
        self.assertEqual(due, ["a"])                                 # 9:00 EDT has passed at 9:30 EDT; 10:00 hasn't

    def test_public_short_is_not_scheduled_after_its_summer_slot(self):
        root = Path(tempfile.mkdtemp())
        (root / "content" / "learn").mkdir(parents=True)
        (root / "content" / "learn" / "approvals.json").write_text(json.dumps({
            "youtube-en:spot:short": {"state": "SCHEDULED", "publish": ["2027-03-15", "8:00 AM"]}}))
        args = dict(root=root, up={("spot", "short", "en"): "vid1"}, book={}, paused=set())
        just_after = dt.datetime(2027, 3, 15, 8, 30, tzinfo=NY)    # public since 8:00 AM EDT (12:00 UTC)
        self.assertEqual(facts.episode_status("spot", "short", "en", now=just_after, **args), ("PUBLIC", "vid1"))
        early = dt.datetime(2027, 3, 15, 7, 55, tzinfo=NY)
        self.assertEqual(facts.episode_status("spot", "short", "en", now=early, **args), ("SCHEDULED", "vid1"))

    def test_usage_day_follows_daylight_time(self):
        base = Path(tempfile.mkdtemp())
        (base / "p").mkdir()
        (base / "p" / "s.jsonl").write_text(json.dumps({"type": "assistant", "uuid": "x", "timestamp":
                                                        "2027-03-16T04:30:00Z", "message": {
            "model": "m", "usage": {"input_tokens": 1, "output_tokens": 1}}}))  # 12:30 AM EDT on Mar 16
        self.assertEqual(list(usage.scan(base)), ["2027-03-16"])

    def test_brief_header_and_slots_in_new_york_time(self):
        root = Path(tempfile.mkdtemp())
        (root / "content" / "learn").mkdir(parents=True)
        (root / "content" / "learn" / "approved_queue.json").write_text(json.dumps({"items": [
            {"slug": "past", "en": ["2027-03-15", "8:00 AM"]}, {"slug": "next", "en": ["2027-03-15", "6:00 PM"]}]}))
        out = brief.lines(root=root, now=SUMMER.astimezone(dt.timezone.utc).astimezone(brief.ET))
        self.assertTrue(out[0].startswith("STATE BRIEF Mon Mar 15 09:30 AM ET"), out[0])
        slots = next(x for x in out if x.startswith("- next slots"))
        self.assertIn("next", slots)
        self.assertNotIn("past", slots)                              # 8:00 AM EDT is gone at 9:30 AM EDT


if __name__ == "__main__":
    unittest.main()
