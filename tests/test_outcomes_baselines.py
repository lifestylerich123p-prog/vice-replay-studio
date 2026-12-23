"""Owner Nov 30: business baselines per channel/platform with the source and window on every row; unavailable data is
labelled, never zero; snapshots saved once per day and compared at 7 / 28 / 90 days."""
import json
import tempfile
import unittest
from pathlib import Path

from studio import outcomes as O
from tests.test_outcomes import current_web_store, fixture_web


class Baselines(unittest.TestCase):
    def test_rows_cover_the_owner_list_and_name_their_source(self):
        with fixture_web(current_web_store()):   # Dec 23 (CAL-1): a fixture store, never the live, clock-aged one
            rows = O.scorecard()
        names = " | ".join(r["outcome"] for r in rows)
        for want in ("English channel growth", "Spanish channel growth", "TikTok", "Instagram", "Organic search",
                     "Visits", "Guide engagement", "Tracker interactions", "Affiliate", "Operating costs",
                     "Published content consistency"):
            self.assertIn(want, names)
        for r in rows:
            self.assertTrue(r["source"], r["outcome"])
            self.assertNotEqual(str(r["value"]).strip(), "0", r["outcome"])   # a bare zero is never a value here

    def test_snapshots_and_checkpoints(self):
        with tempfile.TemporaryDirectory() as d:
            f = Path(d) / "b.json"
            rows = [{"outcome": "x", "value": "1", "source": "s", "note": ""}]
            self.assertEqual(O.save(rows, today="2026-11-30", path=f), [])
            self.assertEqual(O.save(rows, today="2026-12-07", path=f), [7])
            self.assertEqual(O.save(rows, today="2026-12-28", path=f), [7, 28])
            self.assertEqual(sorted(json.loads(f.read_text())["snapshots"]), ["2026-11-30", "2026-12-07", "2026-12-28"])


if __name__ == "__main__":
    unittest.main()
