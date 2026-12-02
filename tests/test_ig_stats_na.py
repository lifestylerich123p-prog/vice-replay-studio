"""Instagram stats must report missing views/reach as n/a, never 0 (owner Dec 2: 'Do not count missing Instagram
reach or view metrics as actual zeros'). The Meta app has no instagram_manage_insights permission (API error #10)."""
import os
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from studio import ig_stats

MEDIA = {"data": [
    {"id": "1", "caption": "Reel one", "media_type": "VIDEO", "media_product_type": "REELS",
     "timestamp": "2026-12-01T12:00:00+0000", "like_count": 12, "comments_count": 1, "permalink": "https://x/1"},
    {"id": "2", "caption": "Reel two", "media_type": "VIDEO", "media_product_type": "REELS",
     "timestamp": "2026-12-02T12:00:00+0000", "like_count": 18, "comments_count": 0, "permalink": "https://x/2"},
]}


def fake_call(method, path, params=None):
    if path.endswith("/insights"):
        raise SystemExit("Instagram API 400: (#10) Application does not have permission for this action")
    return MEDIA


class MissingInsightsAreNotZero(unittest.TestCase):
    def test_missing_views_and_reach_print_na(self):
        with tempfile.TemporaryDirectory() as d, mock.patch.object(ig_stats, "call", fake_call), \
                mock.patch.object(ig_stats, "LEARN", Path(d)), mock.patch.dict(os.environ, {"IG_USER_ID": "test"}), \
                mock.patch("builtins.print"):
            ig_stats.main()
            md = (Path(d) / "ig-stats.md").read_text()
        row = next(line for line in md.splitlines() if line.startswith("| Reel |"))
        cells = [c.strip() for c in row.strip("|").split("|")]
        self.assertEqual(cells[2], "n/a")   # median views
        self.assertEqual(cells[3], "n/a")   # median reach
        self.assertEqual(cells[4], "15.0")  # median likes are real numbers
        self.assertIn("instagram_manage_insights", md)


if __name__ == "__main__":
    unittest.main()
