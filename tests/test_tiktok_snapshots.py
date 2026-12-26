"""Impl 002.3 (Dec 6): from Nov 30 the daily report saved TikTok snapshots as a table ({"columns", "rows"}), but
studio.opportunities and studio.xplat read only {"videos": [...]}, so both silently saw 0 TikTok videos for a week.
One reader (opportunities.tiktok_videos) now handles every shape; a 0-view count next to watch time is unavailable."""
import json
import tempfile
import unittest
from pathlib import Path

from studio import opportunities as op
from studio import outcomes, xplat

TABLE = {"columns": ["created_utc", "caption", "views", "avg_watch_s", "duration_s", "new_followers"],
         "rows": [["2026-11-30T18:13:13", "GTA 6 white fox location", 830, 9.75, 15.2, 0],
                  ["2026-11-30T18:13:35", "GTA 6: dónde está el zorro blanco", 219, 6.03, 18.5, 0],
                  ["2026-12-04T18:48:51", "GTA 6: can you keep a stolen car?", 0, 26.82, 21.2, 0]]}
WINDSOR = {"videos": [{"video_create_datetime": "2026-11-27 14:05:00", "video_views_count": 17445,
                       "video_caption": "GTA 6: dónde está la tienda de zapatos"}]}
OURS = {"videos": [{"posted_at_utc": "2026-11-27T14:05:00", "views": 3, "caption": "GTA 6 shoe store", "lang": "en"}]}


def _file(d, data):
    p = Path(d) / "tiktok-2026-12-06.json"
    p.write_text(json.dumps(data, ensure_ascii=False))
    return p


class TikTokSnapshots(unittest.TestCase):
    def test_table_shape_is_read(self):
        with tempfile.TemporaryDirectory() as d:
            v = op.tiktok_videos(_file(d, TABLE))
        self.assertEqual([x["views"] for x in v], [830, 219, None])
        self.assertEqual([x["lang"] for x in v], ["en", "es", "en"])
        self.assertEqual(v[0]["posted_at_utc"], "2026-11-30T18:13:13")

    def test_zero_views_with_watch_time_is_unavailable_not_zero(self):
        with tempfile.TemporaryDirectory() as d:
            v = op.tiktok_videos(_file(d, {"columns": TABLE["columns"], "rows": [["2026-12-01T00:00:00", "x", 0, 0, 0, 0],
                                                                                ["2026-12-01T00:00:00", "y", 0, 4.2, 9, 0]]}))
        self.assertEqual([x["views"] for x in v], [0, None])  # no watch time either: a real 0 stays 0

    def test_older_shapes_still_read(self):
        with tempfile.TemporaryDirectory() as d:
            w = op.tiktok_videos(_file(d, WINDSOR))[0]
            o = op.tiktok_videos(_file(d, OURS))[0]
        self.assertEqual((w["posted_at_utc"], w["views"], w["lang"]), ("2026-11-27T14:05:00", 17445, "es"))
        self.assertEqual((o["views"], o["lang"]), (3, "en"))

    def test_xplat_and_outcomes_see_the_table(self):
        with tempfile.TemporaryDirectory() as d:
            p = _file(d, TABLE)
            rows = xplat.tiktok_rows(p)
            orig = outcomes.LEARN
            outcomes.LEARN = Path(d)
            try:
                g = outcomes.tiktok_growth()
            finally:
                outcomes.LEARN = orig
        self.assertEqual(len(rows), 3)
        self.assertEqual(rows[2]["views"], None)
        self.assertIn("3 videos in the snapshot; top views 830", g["value"])
        self.assertTrue(g["value"].startswith("OLD, as of 2026-12-06"))

    def test_fresh_snapshot_is_not_marked_old_and_the_pause_is_on_record(self):
        """Owner Dec 26 (decision windsor-one-account-dec26): Windsor keeps only Search Console; TikTok is paused."""
        import datetime as dt
        from studio import webstats
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / f"tiktok-{dt.datetime.now(webstats.ET).date().isoformat()}.json"
            p.write_text(json.dumps(TABLE))
            orig, outcomes.LEARN = outcomes.LEARN, Path(d)
            try:
                g = outcomes.tiktok_growth()
            finally:
                outcomes.LEARN = orig
        self.assertTrue(g["value"].startswith("3 videos in the snapshot"))
        docs = (Path(__file__).resolve().parent.parent / "docs" / "AUTOMATION.md").read_text()
        self.assertIn("windsor-one-account-dec26", docs)

    def test_winners_skip_unreported_views(self):
        with tempfile.TemporaryDirectory() as d:
            w = op.tiktok_winners(_file(d, TABLE))
        self.assertEqual(len(w), 2)


if __name__ == "__main__":
    unittest.main()
