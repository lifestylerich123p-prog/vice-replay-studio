"""Dec 23 upgrade scan round 2: GH-2 (a placement that stops after the gate evaluated the real slot says so, journals
it, and never leaves an AUTO_APPROVED record on a slot the Short doesn't hold), GH-1 (strays: gate records on a near
slot their Short doesn't hold, report only) and GH-3 (backfill-sha: a proven gate-file hash for old reserve records;
consistent() itself is not relaxed)."""
import datetime as dt
import json
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

from studio import approvals, reserve

SLOT = ["2026-12-07", "12:30 PM"]


class PlaceAbortAfterTheGate(unittest.TestCase):
    """GH-2: reserve.py raised '(nothing changed)' after approvals.evaluate() had written the record at the real slot,
    with no journal line (gta6-tree-effigies-where:en, Dec 21: phases start + evaluated only)."""

    def _run(self, state, reviews=(), take_slot=False, set_state=None):
        td = tempfile.TemporaryDirectory()  # Dec 23 (round 2 review): cleaned up (mkdtemp left a dir per run)
        self.addCleanup(td.cleanup)
        d = Path(td.name)
        queue, store, gate = d / "queue.json", d / "reserves.json", d / "approvals.json"
        queue.write_text(json.dumps({"items": [{"slug": "held", "item": "short", "es": SLOT}]}))
        store.write_text(json.dumps({"reserves": {"res:es": {"artifact": {"sha256": "a"}}}}))

        def evaluate(ep, item, platform, slot, *a, **k):
            rec = {"slug": "res", "item": "short", "platform": platform, "state": state, "publish": list(slot),
                   "blockers": [], "reviews": list(reviews), "history": []}
            approvals._save({approvals.key_of("res", "short", platform): rec})
            if take_slot:  # another tool books the slot while restore/requote/evaluate run
                queue.write_text(json.dumps({"items": [{"slug": "held", "item": "short"},
                                                       {"slug": "moved-in", "item": "short", "es": SLOT}]}))
            return dict(rec)

        with mock.patch.object(reserve, "QUEUE", queue), mock.patch.object(reserve, "STORE", store), \
             mock.patch.object(reserve, "JOURNAL", d / "journal.jsonl"), mock.patch.object(approvals, "STORE", gate), \
             mock.patch.object(reserve, "verify", lambda slug, lang, st=None: []), \
             mock.patch.object(reserve, "uploaded", lambda lang: set()), \
             mock.patch.object(reserve.subprocess, "run",
                               lambda *a, **k: SimpleNamespace(returncode=0, stdout="3/3 quotes found", stderr="")), \
             mock.patch.object(approvals, "stamp_factcheck", lambda *a, **k: None), \
             mock.patch.object(approvals, "evaluate", evaluate), \
             mock.patch.object(approvals, "set_state", set_state or approvals.set_state):
            try:
                out = reserve.place("res", "es", replace="held")
            except SystemExit as e:
                out = e
        journal = [json.loads(x) for x in (d / "journal.jsonl").read_text().splitlines()]
        return out, json.loads(gate.read_text())["res:short:youtube-es"], journal, json.loads(queue.read_text())

    def test_queue_changed_after_an_approval_demotes_the_record_and_journals_it(self):
        out, rec, journal, queue = self._run("AUTO_APPROVED", take_slot=True)
        self.assertIsInstance(out, SystemExit)
        self.assertIn("queue unchanged; gate record left NEEDS_REVIEW at that slot", str(out))
        self.assertIn("python -m studio.reserve parking res --lang es", str(out))
        self.assertEqual(rec["state"], "NEEDS_REVIEW")
        self.assertIn("reserve place aborted", rec["history"][-1][3])
        self.assertEqual((journal[-1]["phase"], journal[-1]["state"]), ("abort", "NEEDS_REVIEW"))
        self.assertIn("queue changed during placement", journal[-1]["why"])
        self.assertEqual([i["slug"] for i in queue["items"]], ["held", "moved-in"])  # the other tool's booking stands

    def test_queue_changed_while_waiting_for_facts_keeps_the_state(self):
        out, rec, journal, _ = self._run("NEEDS_REVIEW", reviews=["facts last re-checked x: re-check within 2 days of "
                                                                  "the slot"], take_slot=True)
        self.assertIsInstance(out, SystemExit)
        self.assertEqual(rec["state"], "NEEDS_REVIEW")  # NEEDS_REVIEW -> NEEDS_REVIEW is not a transition
        self.assertEqual((journal[-1]["phase"], journal[-1]["state"]), ("abort", "NEEDS_REVIEW"))

    def test_a_gate_refusal_is_journalled_and_says_where_the_record_is(self):
        out, rec, journal, queue = self._run("NEEDS_REVIEW", reviews=["the test suite hasn't passed on the current code"])
        self.assertIsInstance(out, SystemExit)
        self.assertNotIn("nothing changed", str(out))
        self.assertIn("queue unchanged; gate record left NEEDS_REVIEW at that slot", str(out))
        self.assertEqual(journal[-1]["phase"], "abort")
        self.assertEqual(journal[-1]["why"], ["the test suite hasn't passed on the current code"])
        self.assertEqual(queue["items"], [{"slug": "held", "item": "short", "es": SLOT}])

    def test_a_record_moved_by_another_run_is_journalled_not_a_traceback(self):
        # Dec 23 (round 2 review GH-2-set_state-race): spend moves the record AUTO_APPROVED -> UPLOADING between the
        # re-read and the demotion; set_state raises Blocked; place() still journals the abort with the state as it is
        def racing_set_state(slug, item, platform, new, note="", **info):
            d = approvals._load()
            d[approvals.key_of(slug, item, platform)]["state"] = "UPLOADING"
            approvals._save(d)
            raise approvals.Blocked("invalid state change UPLOADING -> NEEDS_REVIEW")
        out, rec, journal, queue = self._run("AUTO_APPROVED", take_slot=True, set_state=racing_set_state)
        self.assertIsInstance(out, SystemExit)
        self.assertIn("queue unchanged; gate record is UPLOADING: an upload took it", str(out))
        self.assertNotIn("parking", str(out))              # Dec 23 (round 2 review): no parking advice for an upload
        self.assertEqual(rec["state"], "UPLOADING")
        self.assertEqual((journal[-1]["phase"], journal[-1]["state"]), ("abort", "UPLOADING"))
        self.assertEqual([i["slug"] for i in queue["items"]], ["held", "moved-in"])

    def test_the_happy_path_is_unchanged(self):
        out, rec, journal, queue = self._run("AUTO_APPROVED")
        self.assertEqual(out["slot"], SLOT)
        self.assertEqual(rec["state"], "AUTO_APPROVED")
        self.assertEqual(journal[-1]["phase"], "done")
        self.assertEqual(next(i for i in queue["items"] if i["slug"] == "res")["es"], SLOT)


TODAY = dt.date(2026, 12, 23)


def _rec(slug, state="NEEDS_REVIEW", platform="youtube-en", publish=("2026-12-29", "8:00 AM"), item="short"):
    return {"slug": slug, "item": item, "platform": platform, "state": state,
            "publish": list(publish) if isinstance(publish, tuple) else publish}


class Strays(unittest.TestCase):
    QUEUE = {"items": [{"slug": "booked", "item": "short", "en": ["2026-12-29", "8:00 AM"]},
                       {"slug": "en-only", "item": "short", "en": ["2026-12-30", "6:00 PM"]},
                       {"slug": "held", "item": "short", "es_held": {"slot": ["2026-12-28", "12:30 PM"], "why": "x"}}]}
    APPR = {"booked:short:youtube-en": _rec("booked", "AUTO_APPROVED", publish=("2026-12-29", "08:00 am")),
            "res:short:youtube-en": _rec("res"),
            "res2:short:youtube-en": _rec("res2", "AUTO_APPROVED", publish=("2026-12-31", "8:00 AM")),
            "en-only:short:youtube-es": _rec("en-only", platform="youtube-es", publish=("2026-12-30", "7:00 PM")),
            "held:short:youtube-es": _rec("held", platform="youtube-es", publish=("2026-12-28", "12:30 PM")),
            "up:short:youtube-en": _rec("up", "SCHEDULED"),
            "guide:main:youtube-en": _rec("guide", item="main", publish=("2026-12-29", "7:00 AM")),
            "now:short:youtube-en": _rec("now", "AUTO_APPROVED", publish="now"),
            "far:short:youtube-en": _rec("far", publish=("2027-02-06", "8:00 AM")),
            "past:short:youtube-en": _rec("past", publish=("2026-12-20", "8:00 AM")),
            "ig:short:instagram": _rec("ig", platform="instagram")}

    def test_records_on_near_slots_their_short_does_not_hold(self):
        rows = reserve.strays(self.APPR, self.QUEUE, TODAY)
        self.assertEqual([r["key"] for r in rows], ["held:short:youtube-es", "res:short:youtube-en",
                                                    "en-only:short:youtube-es", "res2:short:youtube-en"])
        self.assertEqual(rows[0], {"key": "held:short:youtube-es", "slug": "held", "lang": "es", "state": "NEEDS_REVIEW",
                                   "slot": ["2026-12-28", "12:30 PM"]})

    def test_line_levels(self):
        self.assertEqual(reserve.strays_line([])[0], "ok")
        rows = reserve.strays(self.APPR, self.QUEUE, TODAY)
        level, line = reserve.strays_line([r for r in rows if r["state"] != "AUTO_APPROVED"])
        self.assertEqual(level, "warn")
        self.assertIn("(0 AUTO_APPROVED)", line)
        level, line = reserve.strays_line(rows)
        self.assertEqual(level, "bad")  # an approved stray holds booked Shorts through the cap and can be uploaded
        self.assertIn("res2:en AUTO_APPROVED 12-31 8:00 AM", line)
        self.assertIn("python -m studio.reserve parking", line)

    def test_strays_now_never_raises(self):
        with tempfile.TemporaryDirectory() as td, mock.patch.object(approvals, "STORE", Path(td) / "approvals.json"), \
                mock.patch.object(reserve, "strays", mock.Mock(side_effect=KeyError("x"))):
            self.assertEqual(reserve.strays_now(TODAY), ("warn", "Unbooked gate-record check: unavailable (KeyError)"))

    def test_strays_now_says_unavailable_for_an_unreadable_gate_store(self):
        # Dec 23 (round 2 review GH-1b): approvals._load() made a corrupt approvals.json look like "no records" (green)
        with tempfile.TemporaryDirectory() as td:
            gate, queue = Path(td) / "approvals.json", Path(td) / "queue.json"
            queue.write_text(json.dumps(self.QUEUE))
            with mock.patch.object(approvals, "STORE", gate), mock.patch.object(reserve, "QUEUE", queue):
                self.assertEqual(reserve.strays_now(TODAY)[0], "ok")            # missing file: no records
                gate.write_text("{not json")
                self.assertEqual(reserve.strays_now(TODAY),
                                 ("warn", "Unbooked gate-record check: unavailable (approvals.json unreadable)"))
                gate.write_text("[]")
                level, line = reserve.strays_now(TODAY)
                self.assertEqual(level, "warn")
                self.assertIn("unavailable", line)
                gate.write_text(json.dumps(self.APPR))
                self.assertEqual(reserve.strays_now(TODAY)[0], "bad")

    def test_list_prints_bad_for_an_approved_stray(self):
        # Dec 23 (round 2 review GH-1b-list-label): BAD and WARN were both printed as WARN
        import io
        import sys
        for level, prefix in (("bad", "BAD X"), ("warn", "WARN X"), ("ok", "X")):
            with tempfile.TemporaryDirectory() as td, \
                    mock.patch.object(reserve, "listing", lambda queue=None: []), \
                    mock.patch.object(reserve, "CHECK", Path(td) / "check.json"), \
                    mock.patch.object(reserve, "runway_now", mock.Mock(side_effect=OSError("x"))), \
                    mock.patch.object(reserve, "minimum", lambda root=None: {"en": 0, "es": 0}), \
                    mock.patch.object(reserve, "backup_listing", lambda rows: ({}, "backup-checkable reserves: TEST")), \
                    mock.patch.object(reserve, "strays_now", lambda lv=level: (lv, "X")), \
                    mock.patch.object(sys, "argv", ["reserve", "list"]), \
                    mock.patch("sys.stdout", new_callable=io.StringIO) as out:
                reserve.main()
            self.assertIn(prefix, out.getvalue().splitlines(), level)


class BackfillSha(unittest.TestCase):
    """GH-3: 49 records lack review.last_evaluate.video_sha256 (register() records it only since Dec 22), so a container
    with another render counted 7 of 8 eligible EN reserves as FIX."""
    REG = "2026-12-20T21:20:10-05:00"
    GOOD = {"slug": "a", "registered": REG, "artifact": {"sha256": "S"},
            "review": {"last_evaluate": {"state": "NEEDS_REVIEW", "blockers": [], "reviews": ["facts: within 2 days of the slot"]}}}
    GATE = {"state": "NEEDS_REVIEW", "blockers": [], "reviews": ["facts: within 2 days of the slot"], "video_sha256": "S",
            "evaluated_at": "2026-12-20 21:19 ET"}

    def _world(self):
        def rec(**kw):
            r = json.loads(json.dumps(self.GOOD))
            r.update(kw)
            return r
        store = {"reserves": {"a:en": rec(), "b:en": rec(slug="b"), "c:en": rec(slug="c"), "d:en": rec(slug="d"),
                              "e:en": rec(slug="e", placed={"slot": ["2026-12-29", "8:00 AM"]}), "f:en": rec(slug="f"),
                              "g:en": rec(slug="g"), "h:es": rec(slug="h"), "i:en": rec(slug="i")}}
        store["reserves"]["g:en"]["review"]["last_evaluate"]["video_sha256"] = "S"  # already has it
        gate = {f"{s}:short:youtube-en": dict(self.GATE, slug=s) for s in "abcdefgi"}
        gate["b:short:youtube-en"]["reviews"] = ["something else"]                  # not the same evaluation
        gate["c:short:youtube-en"]["evaluated_at"] = "2026-12-20 21:31 ET"          # evaluated again since
        gate["d:short:youtube-en"]["blockers"] = ["QA: black frames"]
        gate["i:short:youtube-en"]["video_sha256"] = "OTHER"                         # the gate saw another file
        gate["h:short:youtube-es"] = dict(self.GATE, slug="h", evaluated_at="2026-12-20 21:17 ET")  # 3 min before
        queue = {"items": [{"slug": "f", "item": "short", "en": ["2026-12-30", "8:00 AM"]}]}  # f is booked
        return store, gate, queue

    def test_only_records_with_every_proof_are_candidates(self):
        store, gate, queue = self._world()
        rows = reserve.backfill_candidates(store, gate, queue)
        self.assertEqual([(k, sha) for k, sha, _ in rows], [("a:en", "S")])
        self.assertIn("evaluated_at 2026-12-20 21:19 ET", rows[0][2])
        # consistent() is unchanged: without the hash the record is not consistent, with the proven hash it is
        self.assertFalse(reserve.consistent(store["reserves"]["a:en"], gate["a:short:youtube-en"]))

    def test_dry_run_writes_nothing_and_apply_records_the_provenance(self):
        store, gate, queue = self._world()
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            (root / "content" / "learn").mkdir(parents=True)
            gp = root / "content" / "learn" / "approvals.json"
            gp.write_text(json.dumps(gate))
            sp, qp = root / "reserves.json", root / "queue.json"
            sp.write_text(json.dumps(store))
            qp.write_text(json.dumps(queue))
            before = sp.read_bytes()
            # Dec 23 (round 2 review GH-3): the gate store is read through approvals.STORE
            with mock.patch.object(reserve, "ROOT", root), mock.patch.object(reserve, "STORE", sp), \
                 mock.patch.object(reserve, "QUEUE", qp), mock.patch.object(approvals, "STORE", gp):
                self.assertEqual([k for k, *_ in reserve.backfill_sha()], ["a:en"])
                self.assertEqual(sp.read_bytes(), before)
                reserve.backfill_sha(apply=True, today=TODAY)
            after = json.loads(sp.read_text())["reserves"]
        last = after["a:en"]["review"]["last_evaluate"]
        self.assertEqual(last["video_sha256"], "S")
        self.assertEqual(last["video_sha256_backfilled"]["at"], "2026-12-23")
        self.assertTrue(reserve.consistent(after["a:en"], gate["a:short:youtube-en"]))
        self.assertEqual({k: v for k, v in after.items() if k != "a:en"},
                         {k: v for k, v in store["reserves"].items() if k != "a:en"})  # nothing else touched

    def test_an_unreadable_file_stops_it_instead_of_printing_zero(self):
        # Dec 23 (round 2 review GH-3-backfill-zero-for-unavailable): "0 record(s)" for unavailable data
        store, gate, queue = self._world()
        with tempfile.TemporaryDirectory() as td:
            d = Path(td)
            paths = {"reserves.json": d / "reserves.json", "approvals.json": d / "approvals.json",
                     "queue.json": d / "queue.json"}
            for name, data in (("reserves.json", store), ("approvals.json", gate), ("queue.json", queue)):
                paths[name].write_text(json.dumps(data))
            for name, path in paths.items():
                good = path.read_text()
                path.write_text("{broken")
                with mock.patch.object(reserve, "STORE", paths["reserves.json"]), \
                        mock.patch.object(reserve, "QUEUE", paths["queue.json"]), \
                        mock.patch.object(approvals, "STORE", paths["approvals.json"]):
                    with self.assertRaises(SystemExit) as e:
                        reserve.backfill_sha(apply=True)
                self.assertEqual(str(e.exception), f"backfill-sha: {name} unreadable: nothing listed or written")
                path.write_text(good)
            self.assertEqual(json.loads(paths["reserves.json"].read_text()), store)  # nothing written


def _ep(*claims):
    """An episode whose claims quote the given URL lists ([] = a claim with no quoted source)."""
    return {"claims": [{"claim": f"c{i}", "evidence": [{"url": u, "quote": "q"} for u in urls]}
                       for i, urls in enumerate(claims)]}


ACCESS = {"hosts": {"good.com": {"status": "readable"}, "also.com": {"status": "readable"},
                    "game8.co": {"status": "blocked", "statuses": {"error-202": 3}},
                    "legacy.co": {"status": "unreadable", "statuses": {"error-202": 1}},   # older failures-only line
                    "dead.com": {"status": "unreadable", "statuses": {"error-301": 1}},    # a retired page, not a block
                    "half.com": {"status": "partial", "pages": 1}}}


class BackupSignal(unittest.TestCase):
    """Dec 23 (round 2 review, F5-production-backup-signal): `reserve list` and the session brief show which Shorts the
    GitHub backup could re-check itself (every claim quoted, every quote found, else HELD); informational only."""

    def test_backup_tag_classes(self):
        tag = reserve.backup_tag
        self.assertEqual(tag(_ep(["https://good.com/a"], ["https://also.com/b"]), ACCESS),
                         ("ok", "backup: OK (all 2 quotes on hosts its runner read in the rehearsals)"))
        kind, text = tag(_ep(["https://good.com/a", "https://game8.co/x"], ["https://game8.co/y"]), ACCESS)
        self.assertEqual(kind, "hold")
        self.assertIn("game8.co x2 error-202; 2 of 3 quotes unreadable", text)
        self.assertNotIn("replace", text)                            # never an instruction to change a source
        self.assertEqual(tag(_ep(["https://half.com/a"]), ACCESS)[0], "unknown")
        self.assertIn("half.com x1 partly read", tag(_ep(["https://half.com/a"]), ACCESS)[1])
        self.assertIn("new.com x1 untested", tag(_ep(["https://new.com/a"]), ACCESS)[1])   # never assumed OK
        # Dec 23 (round 2 review): the same classes as sourcecheck.backup_line
        self.assertEqual(tag(_ep(["https://legacy.co/a"]), ACCESS)[0], "unknown")
        self.assertIn("legacy.co x1 older failures-only line: may HOLD", tag(_ep(["https://legacy.co/a"]), ACCESS)[1])
        self.assertEqual(tag(_ep(["https://dead.com/a"]), ACCESS), ("unknown", "backup: unknown (dead.com x1 untested)"))
        self.assertEqual(tag(_ep(["https://good.com/a"], []), ACCESS),
                         ("hold", "backup: HOLD (1 claim(s) without a quoted source)"))
        self.assertEqual(tag({}, ACCESS), ("hold", "backup: HOLD (no claims ledger)"))
        self.assertEqual(tag(_ep(["https://good.com/a"]), None)[0], "unknown")        # no rehearsal data

    def _root(self, td, access=True, fresh=True):
        root = Path(td)
        learn = root / "content" / "learn"
        (root / "episodes").mkdir(parents=True)
        learn.mkdir(parents=True)
        eps = {"b-ok": _ep(["https://good.com/a"]), "b-hold": _ep(["https://game8.co/a"]),
               "b-unknown": _ep(["https://new.com/a"]), "r-ok": _ep(["https://also.com/a"]),
               "r-other": _ep(["https://game8.co/b"])}
        for slug, ep in eps.items():
            (root / "episodes" / f"{slug}.json").write_text(json.dumps(ep))
        (learn / "approved_queue.json").write_text(json.dumps({"items": [
            {"slug": "b-ok", "item": "short", "en": ["2026-12-24", "8:00 AM"]},
            {"slug": "b-hold", "item": "short", "en": ["2026-12-24", "6:00 PM"]},
            {"slug": "b-unknown", "item": "short", "en": ["2026-12-25", "8:00 AM"]},
            {"slug": "b-ok", "item": "short", "es": ["2027-01-20", "12:30 PM"]}]}))   # beyond 7 days: not counted
        (learn / "reserves.json").write_text(json.dumps({"reserves": {
            "r-ok:en": {"registered": "2026-12-20T10:00:00-05:00"},
            "r-other:en": {"registered": "2026-12-21T10:00:00-05:00"}}}))
        if access:
            (learn / "backup-access.json").write_text(json.dumps(ACCESS))
        at = "2026-12-23T13:00:00+00:00" if fresh else "2026-12-20T13:00:00+00:00"
        (learn / "reserve-check.json").write_text(json.dumps({"at": at, "eligible": {"en": ["r-ok"], "es": []}}))
        return root

    NOW = dt.datetime(2026, 12, 23, 9, 0, tzinfo=approvals.ET)

    def test_brief_line_counts_booked_and_reserve_slots_of_the_next_7_days(self):
        with tempfile.TemporaryDirectory() as td:
            line = reserve.backup_checkable_line(self._root(td), self.NOW)
        # EN: r-ok fills today 6 PM (r-other isn't eligible in the fresh check), then b-ok, b-hold, b-unknown
        self.assertEqual(line, "backup-checkable (booked + reserves, next 7 days): EN 2/4 (1 hold, 1 unknown), ES 0/0")

    def test_brief_line_without_a_fresh_check_counts_every_unplaced_record_and_says_so(self):
        with tempfile.TemporaryDirectory() as td:
            line = reserve.backup_checkable_line(self._root(td, fresh=False), self.NOW)
        self.assertIn("EN 2/5 (2 hold, 1 unknown)", line)
        self.assertTrue(line.endswith("[reserves unchecked]"), line)

    def test_brief_line_is_unavailable_without_the_access_file_and_never_raises(self):
        with tempfile.TemporaryDirectory() as td:
            root = self._root(td, access=False)
            line = reserve.backup_checkable_line(root, self.NOW)
            self.assertTrue(line.startswith("backup-checkable: unavailable (content/learn/backup-access.json missing"))
            (root / "content" / "learn" / "backup-access.json").write_text("{bad")
            self.assertIn("unavailable", reserve.backup_checkable_line(root, self.NOW))
            (root / "content" / "learn" / "backup-access.json").write_text(json.dumps(ACCESS))
            with mock.patch("studio.fallback.timeline", mock.Mock(side_effect=KeyError("x"))):
                self.assertEqual(reserve.backup_checkable_line(root, self.NOW), "backup-checkable: unavailable (KeyError)")

    def test_list_column_and_footer(self):
        rows = [("r-ok:en", []), ("r-other:en", [reserve.RESTORABLE]), ("b-unknown:en", ["claims: x"]),
                ("missing:es", [])]
        with tempfile.TemporaryDirectory() as td:
            root = self._root(td)
            access = root / "content" / "learn" / "backup-access.json"
            tags, foot = reserve.backup_listing(rows, access, root)
            self.assertTrue(tags["r-ok:en"].startswith("backup: OK"))
            self.assertTrue(tags["r-other:en"].startswith("backup: HOLD (game8.co x1"))
            self.assertEqual(tags["missing:es"], "backup: unknown (episode unreadable: FileNotFoundError)")
            # eligible ones only (b-unknown has a real problem): EN r-ok OK, r-other HOLD; ES missing: unknown
            self.assertEqual(foot, "backup-checkable reserves (eligible ones the GitHub backup could re-check itself): "
                                   "EN 1/2, ES 0/1")
            tags, foot = reserve.backup_listing(rows, root / "nope.json", root)
            self.assertTrue(tags["r-ok:en"].startswith("backup: unknown"))
            self.assertIn("backup-checkable reserves: unavailable", foot)
            with mock.patch.object(reserve, "backup_tags", mock.Mock(side_effect=RuntimeError("x"))):
                self.assertEqual(reserve.backup_listing(rows, access, root),
                                 ({}, "backup-checkable reserves: unavailable (RuntimeError)"))


if __name__ == "__main__":
    unittest.main()
