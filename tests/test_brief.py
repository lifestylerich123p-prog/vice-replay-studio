"""Dec 23 (upgrade scan round 2 DH-5): the session brief's Everygen line says VERIFIED/UNVERIFIED with the reading's
date (CLAUDE.md: "verified balance or UNVERIFIED, never an estimate as fact"), and it stays local (no ledger fetch)."""
import datetime as dt
import atexit
import json
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from studio import brief, credits, everygen_claim

DEC8 = {"t": "2026-12-08T20:17:37Z", "source": "everygen get_credit_balance", "remaining": 56, "purchased_remaining": 56,
        "subscription_remaining": 0, "subscription_used": 500, "subscription_max": 500}


_TMP = []
atexit.register(lambda: [t.cleanup() for t in _TMP])  # Dec 23 (round 2 review): every temp root is removed at exit, none left in /tmp


def _root(rows=None, raw=None):
    td = tempfile.TemporaryDirectory()
    _TMP.append(td)
    root = Path(td.name)
    learn = root / "content" / "learn"
    learn.mkdir(parents=True)
    (learn / "approved_queue.json").write_text(json.dumps({"items": []}))
    if rows is not None or raw is not None:
        (learn / "credits.jsonl").write_text(raw if raw is not None else "".join(json.dumps(r) + "\n" for r in rows))
    return root


def _everygen(out):
    return [x for x in out if "Everygen" in x]


class BriefEverygenLine(unittest.TestCase):
    NOW = dt.datetime(2026, 12, 23, 9, 40, tzinfo=brief.ET)

    def _lines(self, root, now=None):
        with mock.patch.object(everygen_claim, "fetch_ledger", side_effect=AssertionError("the brief must stay local")):
            return brief.lines(root=root, now=now or self.NOW)

    def test_old_reading_is_unverified_with_its_date_and_the_reset(self):
        line, = _everygen(self._lines(_root([DEC8])))
        self.assertIn("UNVERIFIED", line)
        self.assertIn("2026-12-08T20:17Z", line)
        self.assertIn("15 d old", line)
        self.assertIn("plan credits reset on 2026-12-12", line)
        self.assertNotIn("- Everygen: 56 credits", line)

    def test_fresh_reading_names_the_check_still_owed(self):
        line, = _everygen(self._lines(_root([dict(DEC8, t="2026-12-23T12:00:00Z")])))
        self.assertIn("56 credits at a provider reading 2026-12-23T12:00Z", line)
        self.assertIn("VERIFIED only if no paid call followed it", line)
        self.assertNotIn("UNVERIFIED", line)

    def test_newest_reading_wins_even_out_of_order(self):
        rows = [dict(DEC8, t="2026-12-23T12:00:00Z", remaining=40), DEC8]   # file order is not time order
        line, = _everygen(self._lines(_root(rows)))
        self.assertIn("40 credits", line)

    def test_unreadable_file_never_breaks_the_brief(self):
        with mock.patch.object(credits, "snapshots", side_effect=ValueError("bad")):
            line, = _everygen(self._lines(_root([DEC8])))
        self.assertEqual(line, "- Everygen: unavailable (ValueError)")

    def test_no_file_no_line(self):
        self.assertEqual(_everygen(self._lines(_root())), [])


class BriefBackupCheckableLine(unittest.TestCase):
    """Dec 23 (round 2 review, F5): one short 'backup-checkable' line; 'unavailable' when the rehearsals' access file
    is missing or unreadable; never raises."""
    NOW = dt.datetime(2026, 12, 23, 9, 0, tzinfo=brief.ET)

    def _lines(self, root):
        with mock.patch.object(everygen_claim, "fetch_ledger", side_effect=AssertionError("the brief must stay local")):
            return [x for x in brief.lines(root=root, now=self.NOW) if "backup-checkable" in x]

    def test_missing_or_unreadable_access_file_says_unavailable(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            (root / "content" / "learn").mkdir(parents=True)
            line, = self._lines(root)
            self.assertTrue(line.startswith("- backup-checkable: unavailable (content/learn/backup-access.json missing "
                                            "or unreadable"), line)
            (root / "content" / "learn" / "backup-access.json").write_text("{not json")
            line, = self._lines(root)
            self.assertIn("backup-checkable: unavailable", line)

    def test_counts_the_next_7_days(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            learn = root / "content" / "learn"
            learn.mkdir(parents=True)
            (root / "episodes").mkdir()
            (root / "episodes" / "a.json").write_text(json.dumps(
                {"claims": [{"claim": "x", "evidence": [{"url": "https://good.com/p", "quote": "q"}]}]}))
            (learn / "approved_queue.json").write_text(json.dumps(
                {"items": [{"slug": "a", "item": "short", "en": ["2026-12-24", "8:00 AM"]}]}))
            (learn / "backup-access.json").write_text(json.dumps({"hosts": {"good.com": {"status": "readable"}}}))
            (learn / "reserve-check.json").write_text(json.dumps({"at": "2026-12-23T13:00:00+00:00",
                                                                  "eligible": {"en": [], "es": []}}))
            line, = self._lines(root)
        self.assertEqual(line, "- backup-checkable (booked + reserves, next 7 days): EN 1/1, ES 0/0")

    def test_a_failure_never_breaks_the_brief(self):
        from studio import reserve
        with tempfile.TemporaryDirectory() as td, \
                mock.patch.object(reserve, "backup_checkable_line", side_effect=RuntimeError("x")):
            (Path(td) / "content" / "learn").mkdir(parents=True)
            line, = self._lines(Path(td))
        self.assertEqual(line, "- backup-checkable: unavailable (RuntimeError)")


if __name__ == "__main__":
    unittest.main()
