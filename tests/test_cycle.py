"""studio.cycle rows that can be checked without git, YouTube or the live files.

Dec 23 (upgrade scan round 2 DH-1): the "generation cost" row read s["spends"] / x["at"], which credits.summary() never
returns, so it printed "0 Everygen credits ... PASS" whatever Vice Replay spent. Dec 23 (DH-4): growth-audit.json stayed
at Dec 9 for two weeks with nothing saying so; the report-only "growth audit age" row warns past 48 h.
Synthetic ledger rows and temp files only: no network, no content/learn data."""
import datetime as dt
import json
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from studio import credits, cycle

NOW = dt.datetime(2026, 12, 23, 18, 0, tzinfo=dt.timezone.utc)


def claim(job, t, n, project="vice-replay"):
    return {"job": job, "act": "claim", "t": t, "credits": n, "project": project, "what": "test"}


def done(job, t, n):
    return {"job": job, "act": "done", "t": t, "credits": n, "balance": 70}


ROWS = [
    claim("voice:gta6-test-es:es", "2026-12-23T12:00:00Z", 5), done("voice:gta6-test-es:es", "2026-12-23T12:05:00Z", 5),
    claim("video:wia-shark:main", "2026-12-23T13:00:00Z", 7, project="what-if-arena"),
    done("video:wia-shark:main", "2026-12-23T13:10:00Z", 7),
    # 22:30 ET on Dec 22 (03:30 UTC Dec 23): a Dec 22 spend in ET, not a Dec 23 one
    claim("voice:gta6-late:es", "2026-12-23T03:20:00Z", 4), done("voice:gta6-late:es", "2026-12-23T03:30:00Z", 4),
]


class CostRow(unittest.TestCase):
    def setUp(self):
        d = tempfile.TemporaryDirectory()        # Dec 23 (round 2 review): removed after each test
        self.addCleanup(d.cleanup)
        tmp = Path(d.name)
        # the provider-history audit and the attribution file are live content/learn files: point both elsewhere
        self.patches = [mock.patch.object(credits, "AUDIT", tmp / "no-audit.json"), mock.patch.object(credits, "ROOT", tmp)]
        for p in self.patches:
            p.start()

    def tearDown(self):
        for p in self.patches:
            p.stop()

    def summary(self, rows=ROWS, snaps=()):
        return credits.summary(rows=list(rows), snaps=list(snaps), now=NOW)

    def test_counts_vice_replay_spends_of_the_et_day_from_the_ledger(self):
        name, status, ev = cycle.cost_row("2026-12-23", self.summary())
        self.assertEqual((name, status), ("generation cost", "PASS"))
        self.assertIn("5 Everygen credits for Vice Replay on 2026-12-23", ev)
        self.assertIn("voice:gta6-test-es:es 5", ev)
        self.assertNotIn("wia-shark", ev)                     # another project's spend is not Vice Replay's
        self.assertNotIn("gta6-late", ev)                     # 22:30 ET Dec 22 belongs to Dec 22
        self.assertIn("UNVERIFIED", ev)                       # no provider reading: never a made-up balance
        _, _, ev22 = cycle.cost_row("2026-12-22", self.summary())
        self.assertIn("4 Everygen credits for Vice Replay on 2026-12-22", ev22)

    def test_a_day_without_spends_is_a_read_zero_with_the_balance_line(self):
        snap = {"t": "2026-12-23T17:00:00Z", "remaining": 70, "purchased_remaining": 70, "subscription_remaining": 0}
        _, status, ev = cycle.cost_row("2026-12-20", self.summary(snaps=[snap]))
        self.assertEqual(status, "PASS")
        self.assertTrue(ev.startswith("0 Everygen credits for Vice Replay on 2026-12-20 (claim ledger"), ev)
        self.assertIn("70 credits VERIFIED", ev)

    def test_unreachable_ledger_is_unknown_never_zero(self):
        s = dict(self.summary(rows=[]), ledger_error="GitHub API 503")
        name, status, ev = cycle.cost_row("2026-12-23", s)
        self.assertEqual(status, "UNKNOWN")
        self.assertTrue(ev.startswith("unavailable (claim ledger unreachable: GitHub API 503"), ev)
        self.assertNotIn("0 Everygen credits", ev)
        self.assertTrue(cycle.verdict([(name, status, ev)]).startswith("NOT VERIFIED YET"))   # stricter, never PASS

    def test_failed_summary_and_broken_ledger_are_unknown(self):
        with mock.patch.object(credits, "summary", side_effect=RuntimeError("boom")):
            _, status, ev = cycle.cost_row("2026-12-23")
        self.assertEqual(status, "UNKNOWN")
        self.assertIn("unavailable (credits summary failed", ev)
        _, status, ev = cycle.cost_row("2026-12-23", {"ledger_error": "", "ledger": {"spends": [{"credits": 3}]}})
        self.assertEqual(status, "UNKNOWN")
        self.assertIn("unavailable (claim ledger unreadable", ev)

    def test_a_broken_balance_line_is_not_an_unreadable_ledger(self):
        """Dec 23 (round 2 review, DH-1-a): the count and the balance line shared one try, so a formatting error in
        credits.lines() turned a correctly read count into "claim ledger unreadable"."""
        s = self.summary()
        with mock.patch.object(credits, "lines", side_effect=KeyError("purchased")):
            name, status, ev = cycle.cost_row("2026-12-23", s)
        self.assertEqual(status, "PASS")                                   # the ledger WAS read: the count stands
        self.assertIn("5 Everygen credits for Vice Replay on 2026-12-23", ev)
        self.assertIn("Everygen balance line unavailable (KeyError", ev)
        self.assertNotIn("unreadable", ev)
        self.assertNotIn("VERIFIED", ev.replace("UNVERIFIED", ""))         # no balance invented in its place

    def test_open_claims_of_the_day_are_named_not_counted(self):
        rows = ROWS + [claim("image:gta6-open:thumb", "2026-12-23T15:00:00Z", 3)]
        _, status, ev = cycle.cost_row("2026-12-23", self.summary(rows=rows))
        self.assertEqual(status, "PASS")
        self.assertIn("5 Everygen credits", ev)
        self.assertIn("1 claim(s) opened that day not closed yet, not counted", ev)
        self.assertIn("image:gta6-open:thumb 3 cr", ev)


class GrowthAuditRow(unittest.TestCase):
    def setUp(self):
        d = tempfile.TemporaryDirectory()        # Dec 23 (round 2 review): removed after each test
        self.addCleanup(d.cleanup)
        self.tmp = Path(d.name)

    def audit(self, at):
        p = self.tmp / "growth-audit.json"
        p.write_text(json.dumps({"en": {"at": at, "shorts": []}, "es": {"at": at, "shorts": []}}))
        return p

    def test_stale_audit_warns_and_never_changes_the_verdict(self):
        name, status, ev = cycle.growth_audit_row(NOW, path=self.audit("2026-12-09T18:14+00:00"))
        self.assertEqual((name, status), ("growth audit age", "WARN"))
        self.assertIn("2026-12-09 18:14 UTC, 14.0 d old: STALE", ev)
        self.assertIn("python -m studio.growth", ev)
        rows = [("queue", "PASS", ""), (name, status, ev)]
        self.assertTrue(cycle.verdict(rows).startswith("OPERATIONAL"))      # report-only, like the site-links row

    def test_fresh_audit_passes_and_missing_file_is_na(self):
        _, status, ev = cycle.growth_audit_row(NOW, path=self.audit("2026-12-23T13:05+00:00"))
        self.assertEqual(status, "PASS")
        self.assertIn("5 h old", ev)
        self.assertNotIn("STALE", ev)
        _, status, ev = cycle.growth_audit_row(NOW, path=self.tmp / "missing.json")
        self.assertEqual(status, "n/a")
        self.assertTrue(ev.startswith("unavailable"), ev)


if __name__ == "__main__":
    unittest.main()
