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


class BriefPCLine(unittest.TestCase):
    """Dec 23 (decision pc-coverage-dec23): one PC line from the nightly patchwatch read (patches.json["pc"]); only what
    that read found, "unavailable" otherwise; never raises."""
    NOW = dt.datetime(2026, 12, 23, 13, 5, tzinfo=brief.ET)
    OK = {"checked": "2026-12-23T02:04-05:00", "status": "no change", "rockstar_platforms": ["PlayStation 5",
          "Xbox Series X|S"], "xbox_cloud_flags": ["CloudStreamableOnSamsungTV", "CloudStreamableOnConsole", "XboxSeriesX"],
          "last_ok": {"date": "2026-12-23", "status": "no change"}}

    def _line(self, store=None, raw=None, now=None):
        root = _root()
        if store is not None or raw is not None:
            (root / "content" / "learn" / "patches.json").write_text(raw if raw is not None else json.dumps(store))
        with mock.patch.object(everygen_claim, "fetch_ledger", side_effect=AssertionError("the brief must stay local")):
            got = [x for x in brief.lines(root=root, now=now or self.NOW) if "PC status" in x]
        self.assertEqual(len(got), 1, got)
        return got[0]

    def test_no_change_names_the_read_date(self):
        self.assertEqual(self._line({"headlines": [], "pc": self.OK}), "- PC status: no change (read 2026-12-23)")

    def test_old_read_says_its_age(self):
        line = self._line({"pc": self.OK}, now=dt.datetime(2026, 12, 26, 9, 0, tzinfo=brief.ET))
        self.assertEqual(line, "- PC status: no change (read 2026-12-23, 3 d old: python -m studio.patchwatch)")

    def test_a_missed_nightly_read_is_flagged_after_3_am(self):
        """Dec 23 review: at 1:05 PM on Dec 24 a Dec 23 read printed 'no change' with no warning, although that night's
        2:04 AM read was missing."""
        missed = "- PC status: no change (read 2026-12-23, missed tonight's 2:04 AM read: python -m studio.patchwatch)"
        self.assertEqual(self._line({"pc": self.OK}, now=dt.datetime(2026, 12, 24, 13, 5, tzinfo=brief.ET)), missed)
        self.assertEqual(self._line({"pc": self.OK}, now=dt.datetime(2026, 12, 24, 3, 0, tzinfo=brief.ET)), missed)
        for now in (dt.datetime(2026, 12, 24, 2, 30, tzinfo=brief.ET),   # tonight's run may still be going
                    dt.datetime(2026, 12, 24, 1, 0, tzinfo=brief.ET)):   # before tonight's run
            self.assertEqual(self._line({"pc": self.OK}, now=now), "- PC status: no change (read 2026-12-23)")
        late = dict(self.OK, checked="2026-12-23T10:33-05:00")  # a by-hand read today, after the 2:04 AM run
        self.assertEqual(self._line({"pc": late}), "- PC status: no change (read 2026-12-23)")
        early = dict(self.OK, checked="2026-12-23T01:50-05:00")  # before tonight's run: tonight's read is missing
        self.assertIn("missed tonight's 2:04 AM read", self._line({"pc": early}))
        utc = dict(self.OK, checked="2026-12-23T07:04+00:00")  # 2:04 AM ET written in UTC
        self.assertEqual(self._line({"pc": utc}), "- PC status: no change (read 2026-12-23)")
        failed = {"checked": "2026-12-23T02:04-05:00", "status": "unavailable",
                  "last_ok": {"date": "2026-12-22", "status": "no change"}}
        self.assertEqual(self._line({"pc": failed}, now=dt.datetime(2026, 12, 24, 13, 5, tzinfo=brief.ET)),
                         "- PC status: unavailable (tried 2026-12-23, missed tonight's 2:04 AM read: python -m "
                         "studio.patchwatch); last complete read 2026-12-22: no change")

    def test_leads_are_counted_never_hidden_behind_no_change(self):
        """Dec 23 review: a 'no change' read with an official-page lead (e.g. a new Xbox cloud flag) showed only
        'no change'; tonight's headline leads are counted too (titles: python -m studio.patchwatch)."""
        rec = dict(self.OK, leads=["Xbox cloud flags changed since 2026-12-22: +CloudStreamableOnLGTV"],
                   headline_leads=[{"title": "a", "source": "x", "date": "2026-12-22"},
                                   {"title": "b", "source": "y", "date": None}])
        self.assertEqual(self._line({"pc": rec}), "- PC status: no change (read 2026-12-23); leads to verify: "
                                                  "1 official-page, 2 headline (not facts)")
        self.assertEqual(self._line({"pc": dict(self.OK, headline_leads=[{"title": "a"}])}),
                         "- PC status: no change (read 2026-12-23); leads to verify: 1 headline (not facts)")
        self.assertEqual(self._line({"pc": dict(self.OK, leads=[], headline_leads=[])}),
                         "- PC status: no change (read 2026-12-23)")
        self.assertEqual(self._line({"pc": dict(self.OK, leads="junk", headline_leads=None)}),
                         "- PC status: no change (read 2026-12-23)")
        change = dict(rec, status="change", changes=["Rockstar's GTA VI buy block now names PC (https://x.test)"])
        self.assertTrue(self._line({"pc": change}).endswith("(docs/GTA6-PC-READINESS.md); leads to verify: "
                                                            "1 official-page, 2 headline (not facts)"))

    def test_change_lists_what_changed(self):
        rec = dict(self.OK, status="change", changes=["Rockstar's GTA VI buy block now names PC (https://x.test)"])
        line = self._line({"pc": rec})
        self.assertTrue(line.startswith("- PC status: CHANGE (read 2026-12-23): Rockstar's GTA VI buy block now names PC"))
        self.assertIn("docs/GTA6-PC-READINESS.md", line)

    def test_failed_read_or_missing_record_is_unavailable_never_a_value(self):
        rec = {"checked": "2026-12-23T02:04-05:00", "status": "unavailable", "rockstar_platforms": None,
               "last_ok": {"date": "2026-12-22", "status": "no change"}}
        self.assertEqual(self._line({"pc": rec}),
                         "- PC status: unavailable (tried 2026-12-23); last complete read 2026-12-22: no change")
        missing = "- PC status: unavailable (no patchwatch PC read in content/learn/patches.json)"
        self.assertEqual(self._line(), missing)                                   # no patches.json
        self.assertEqual(self._line({"versions": [], "headlines": []}), missing)  # no PC read yet
        self.assertEqual(self._line(raw="{not json"), missing)                    # unreadable file
        self.assertEqual(self._line(raw="[]"), missing)
        self.assertEqual(self._line({"pc": dict(self.OK, checked="soon")}),
                         "- PC status: unavailable (the PC read has no valid date)")
        self.assertEqual(self._line({"pc": dict(self.OK, status="maybe")}),
                         "- PC status: unavailable (unknown status 'maybe')")

    def test_a_failure_never_breaks_the_brief(self):
        with mock.patch.object(brief, "pc_line", side_effect=RuntimeError("x")):
            self.assertEqual(self._line(), "- PC status: unavailable (RuntimeError)")


if __name__ == "__main__":
    unittest.main()
