"""Dec 23 upgrade scan: RESERVE-1 (a consistent reserve whose local render differs counts like a missing one),
CAP-1 (reserves are evaluated at a far parking slot; the 2-a-day cap itself stays strict) and RUNWAY-1 (days of cover
and first empty slot per language)."""
import datetime as dt
import hashlib
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

from studio import approvals, brief, quota, reserve
from tests.test_approvals import NOW as GATE_NOW, SLOT as GATE_SLOT, evaluate as gate_evaluate, world  # noqa: F401

REGISTERED, LOCAL = b"registered render", b"this container's render"
R, L = hashlib.sha256(REGISTERED).hexdigest(), hashlib.sha256(LOCAL).hexdigest()


class LocalRenderDiffers(unittest.TestCase):
    """RESERVE-1: counts() took a missing file as restorable but a different local file as FIX, so each container
    counted the same reserves differently (ES 7 in the worker, 3 here) and kept re-registering them."""

    def _verify(self, rec_sha=R, last_sha=R, gate_sha=R, local=LOCAL, gate_extra=None, edit_episode=False):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            (root / "episodes").mkdir()
            ep = root / "episodes" / "x.json"
            ep.write_text(json.dumps({"slug": "x", "short": [{"text": "A line."}]}))
            if local is not None:
                (root / "output" / "x").mkdir(parents=True)
                (root / "output" / "x" / "x-short.mp4").write_bytes(local)
            (root / "content" / "learn").mkdir(parents=True)
            appr = dict({"state": "NEEDS_REVIEW", "video_sha256": gate_sha}, **(gate_extra or {}))
            (root / "content" / "learn" / "approvals.json").write_text(json.dumps({"x:short:youtube-en": appr}))
            with mock.patch.object(reserve, "ROOT", root), mock.patch.object(reserve, "uploaded", lambda lang: set()):
                last = {"state": "NEEDS_REVIEW", "blockers": []}
                if last_sha is not None:
                    last["video_sha256"] = last_sha
                store = {"reserves": {"x:en": {"episode_sha256": reserve.episode_hash("x"),
                                               "episode_content_sha256": reserve.content_hash("x"),
                                               "artifact": {"sha256": rec_sha}, "review": {"last_evaluate": last}}}}
                if edit_episode:
                    ep.write_text(json.dumps({"slug": "x", "short": [{"text": "A different line."}]}))
                return reserve.verify("x", "en", store)

    def test_consistent_record_with_a_different_local_file_is_eligible(self):
        probs = self._verify()
        self.assertEqual(probs, [reserve.RERENDER])
        self.assertTrue(reserve.eligible(probs))
        self.assertEqual(reserve.counts([("x:en", probs)]), {"en": 1, "es": 0})
        self.assertNotIn("artifact", reserve.RERENDER)  # its own string, never confused with an unevaluated record

    def test_record_whose_artifact_is_not_the_gate_file_is_not_eligible(self):
        probs = self._verify(gate_sha="0" * 64)
        self.assertNotIn(reserve.RERENDER, probs)
        self.assertTrue(any("artifact hash differs" in p for p in probs), probs)
        self.assertTrue(any(p.startswith(reserve.NOT_EVALUATED) for p in probs), probs)
        self.assertEqual(reserve.counts([("x:en", probs)]), {"en": 0, "es": 0})

    def test_record_review_on_another_file_or_without_its_hash_is_not_eligible(self):
        for last in ("1" * 64, None):  # None: a record registered before the review carried the gate's file hash
            probs = self._verify(last_sha=last)
            self.assertNotIn(reserve.RERENDER, probs)
            self.assertFalse(reserve.eligible(probs), probs)

    def test_gate_blockers_or_a_changed_episode_keep_it_out(self):
        probs = self._verify(gate_extra={"blockers": ["QA: black frames"]})
        self.assertFalse(reserve.eligible(probs), probs)
        probs = self._verify(edit_episode=True)
        self.assertNotIn(reserve.RERENDER, probs)
        self.assertTrue(any(p.startswith("episode changed") for p in probs), probs)
        self.assertFalse(reserve.eligible(probs), probs)

    def test_missing_file_is_still_eligible_and_an_identical_one_is_healthy(self):
        self.assertEqual(self._verify(local=None), [reserve.RESTORABLE])
        self.assertTrue(reserve.eligible([reserve.RESTORABLE]))
        self.assertEqual(self._verify(local=REGISTERED), [])

    def test_list_writes_the_eligible_reserves_and_only_real_problems_as_fix(self):
        rows = [("a:es", [reserve.RERENDER]), ("b:es", [reserve.RESTORABLE]), ("c:es", []),
                ("d:es", ["artifact hash differs from the record: re-evaluate", reserve.NOT_EVALUATED + ": x"])]
        rw = {lang: {"covered_slots": 4, "days_of_cover": 2.0, "first_gap": None, "reserves_used": 0} for lang in ("en", "es")}
        with tempfile.TemporaryDirectory() as d:
            check = Path(d) / "reserve-check.json"
            with mock.patch.object(reserve, "listing", lambda queue=None: rows), mock.patch.object(reserve, "CHECK", check), \
                 mock.patch.object(reserve, "runway_now", lambda elig, now=None, root=None: rw), \
                 mock.patch.object(reserve, "minimum", lambda root=None: {"en": 0, "es": 0}), \
                 mock.patch.object(reserve, "strays_now", lambda: ("warn", "TEST STRAYS LINE")), \
                 mock.patch.object(reserve, "backup_listing", lambda rows: ({}, "backup-checkable reserves: TEST")), \
                 mock.patch.object(sys, "argv", ["reserve", "list"]), \
                 mock.patch("sys.stdout", new_callable=io.StringIO) as out:
                reserve.main()
            saved = json.loads(check.read_text())
        printed = out.getvalue().splitlines()
        self.assertTrue(printed[0].startswith("OK  a:es  (counts; place() restores it"), printed[0])
        self.assertTrue(printed[3].startswith("FIX d:es"), printed[3])
        self.assertIn("reserve runway", out.getvalue())
        self.assertIn("WARN TEST STRAYS LINE", out.getvalue())  # Dec 23 (round 2 GH-1): report only
        self.assertEqual(saved["have"], {"en": 0, "es": 3})
        self.assertEqual(saved["fix"], ["d:es"])
        self.assertEqual(saved["eligible"], {"en": [], "es": ["a", "b", "c"]})

    def test_place_restores_a_differing_render_then_reads_the_fresh_record(self):
        d = Path(tempfile.mkdtemp())
        queue, store = d / "queue.json", d / "reserves.json"
        queue.write_text(json.dumps({"items": [{"slug": "held", "item": "short", "es": ["2026-12-07", "12:30 PM"]}]}))
        store.write_text(json.dumps({"reserves": {"res:es": {"artifact": {"sha256": "old"}}}}))
        calls, restored = [], []

        def verify(slug, lang, st=None):
            calls.append(st)
            return [reserve.RERENDER] if len(calls) == 1 else [reserve.NOT_EVALUATED + ": evaluate it"]

        with mock.patch.object(reserve, "QUEUE", queue), mock.patch.object(reserve, "STORE", store), \
             mock.patch.object(reserve, "JOURNAL", d / "journal.jsonl"), \
             mock.patch.object(reserve, "verify", verify), \
             mock.patch.object(reserve, "restore", lambda slug, lang: restored.append(slug) or False), \
             mock.patch.object(reserve, "uploaded", lambda lang: set()), \
             mock.patch.object(reserve.subprocess, "run",
                               lambda *a, **k: SimpleNamespace(returncode=0, stdout="3/3 quotes found", stderr="")), \
             mock.patch.object(reserve.approvals, "stamp_factcheck", lambda *a, **k: None), \
             mock.patch.object(reserve.approvals, "evaluate",
                               lambda *a, **k: {"state": "AUTO_APPROVED", "blockers": [], "reviews": []}):
            out = reserve.place("res", "es", replace="held")
        self.assertEqual(restored, ["res"])
        self.assertIsNone(calls[1])  # the second verify reads the record restore() wrote, not the copy from before
        self.assertEqual(out["slot"], ["2026-12-07", "12:30 PM"])


class ParkingSlot(unittest.TestCase):
    """CAP-1 (ops part): an unbooked reserve evaluated AUTO_APPROVED on a booked day counts toward that day's cap
    (Dec 21: usb-make-room:en held save-clip). Reserves are evaluated far out instead; the cap stays as strict as it is."""

    def test_parking_is_a_gate_slot_45_days_ahead_on_a_day_without_bookings(self):
        today = dt.date(2026, 12, 23)
        self.assertEqual(reserve.parking_slot("en", today, {"items": []}), ("2027-02-06", quota.gate_slots("en")[0]))
        self.assertEqual(reserve.parking_slot("es", today, {"items": []}), ("2027-02-06", quota.gate_slots("es")[0]))
        q = {"items": [{"slug": "a", "item": "short", "en": ["2027-02-06", "8:00 AM"]},
                       {"slug": "b", "item": "short", "en": ["2027-02-07", "6:00 PM"]}]}
        self.assertEqual(reserve.parking_slot("en", today, q)[0], "2027-02-08")
        self.assertEqual(reserve.parking_slot("es", today, q)[0], "2027-02-06")  # English bookings don't move Spanish
        for lang in ("en", "es"):
            self.assertIn(reserve.parking_slot(lang, today, q)[1], approvals.auto_cfg(reserve.PLATFORM[lang])["slots"])

    def test_the_suggested_evaluate_command_uses_the_parking_slot(self):
        today, real, seen = dt.datetime.now(approvals.ET).date(), reserve.parking_slot, []
        with mock.patch.object(reserve, "parking_slot", lambda lang, *a, **k: seen.append(real(lang, *a, **k)) or seen[-1]):
            cmd = reserve._evaluate_cmd("gta6-x", "es")
        d, t = seen[0]
        self.assertIn(f'--at "{d} {t}"', cmd)
        self.assertIn("--platform youtube-es", cmd)
        self.assertGreaterEqual((dt.date.fromisoformat(d) - today).days, reserve.PARK_DAYS)
        self.assertNotIn("artifact", cmd)  # place() restores on any problem mentioning the artifact


def test_cap1_a_reserve_parked_far_out_only_waits_for_facts_and_never_holds_a_booked_day(world):  # noqa: F811
    park = reserve.parking_slot("en", GATE_NOW.date(), {"items": []})
    r = gate_evaluate(world, publish=park)  # what an unbooked reserve's evaluation at its parking slot says
    assert r["state"] == "NEEDS_REVIEW" and r["reviews"] and all("within 2 days of the slot" in x for x in r["reviews"]), r
    store = json.loads(approvals.STORE.read_text())
    rec = {"item": "short", "platform": "youtube-en", "state": "AUTO_APPROVED"}
    store["booked:short:youtube-en"] = dict(rec, slug="booked", publish=[GATE_SLOT[0], "6:00 PM"])
    # Dec 21: an unbooked reserve approved at a real slot of the booked day held that day's booked Shorts
    store["res:short:youtube-en"] = dict(rec, slug="res", publish=[GATE_SLOT[0], "8:00 AM"])
    approvals.STORE.write_text(json.dumps(store))
    held = gate_evaluate(world)
    assert held["state"] == "NEEDS_REVIEW" and any("already 2" in x for x in held["reviews"]), held
    # parked, even the worst case (approved) sits on its own far day and no longer holds the booked one
    store["res:short:youtube-en"]["publish"] = list(park)
    approvals.STORE.write_text(json.dumps(dict(json.loads(approvals.STORE.read_text()),
                                               **{"res:short:youtube-en": store["res:short:youtube-en"]})))
    assert gate_evaluate(world)["state"] == "AUTO_APPROVED"


def test_cap1_the_cap_still_counts_unbooked_approvals(world):  # noqa: F811
    """CAP-1 was NOT changed in code: `approvals evaluate --at now` + `youtube_upload --now`, and the manual
    `youtube_upload` / `ship --upload` / `youtube_es --approve ... --date --at` commands, upload any AUTO_APPROVED record
    whose slot matches without reading approved_queue.json, so an unbooked approval can really publish. Until every
    uploader is queue-only, an unbooked AUTO_APPROVED record must keep counting toward its day."""
    other = {"item": "short", "platform": "youtube-en", "state": "AUTO_APPROVED"}
    approvals.STORE.write_text(json.dumps({"y:short:youtube-en": dict(other, slug="y", publish=[GATE_SLOT[0], "8:00 AM"]),
                                           "z:short:youtube-en": dict(other, slug="z", publish=[GATE_SLOT[0], "6:00 PM"])}))
    r = gate_evaluate(world)
    assert r["state"] == "NEEDS_REVIEW" and any("already 2" in x for x in r["reviews"]), r


TIMES = {"en": ["8:00 AM", "6:00 PM"], "es": ["12:30 PM", "7:00 PM"]}
QUEUE = {"items": [{"slug": "b1", "item": "short", "en": ["2026-12-23", "8:00 AM"], "es": ["2026-12-23", "12:30 PM"]},
                   {"slug": "b2", "item": "short", "en": ["2026-12-23", "6:00 PM"]},
                   {"slug": "b3", "item": "short", "en": ["2026-12-24", "8:00 AM"]}]}
RESERVES = {"reserves": {"r1:en": {"registered": "2026-12-20T10:00:00-05:00"},
                         "r2:en": {"registered": "2026-12-21T10:00:00-05:00"},
                         "r3:en": {"registered": "2026-12-19T10:00:00-05:00"},
                         "r4:en": {"registered": "2026-12-18T10:00:00-05:00", "placed": {"slot": ["2026-12-30", "8:00 AM"]}},
                         "e1:es": {"registered": "2026-12-22T10:00:00-05:00"}}}


class Runway(unittest.TestCase):
    """RUNWAY-1: booked slots ahead + eligible reserves filling free slots in order, 2 a day, offline."""
    NOW = dt.datetime(2026, 12, 23, 7, 0, tzinfo=approvals.ET)

    def rw(self, now=None, eligible=None, regs=None, days=reserve.RUNWAY_DAYS):
        return reserve.runway(QUEUE, regs or {"en": {}, "es": {}}, RESERVES,
                              eligible if eligible is not None else {"en": {"r1", "r2", "r4"}, "es": set()},
                              now or self.NOW, TIMES, days)

    def test_booked_then_eligible_reserves_until_the_first_gap(self):
        rw = self.rw()
        # EN: 3 booked + r1, r2 (r3 not eligible, r4 already placed) = 5 slots; the gap is Dec 25 6 PM
        self.assertEqual(rw["en"], {"covered_slots": 5, "days_of_cover": 2.5, "first_gap": ["2026-12-25", "6:00 PM"],
                                    "reserves_used": 2})
        # ES: one booking, then nothing eligible (e1 isn't): gap at Dec 23 7 PM
        self.assertEqual(rw["es"]["covered_slots"], 1)
        self.assertEqual(rw["es"]["first_gap"], ["2026-12-23", "7:00 PM"])

    def test_passed_slots_are_skipped_and_uploaded_ones_count(self):
        later = self.rw(now=dt.datetime(2026, 12, 23, 9, 0, tzinfo=approvals.ET))
        self.assertEqual(later["en"]["covered_slots"], 4)
        regs = {"en": {"vid": {"slug": "b2", "item": "short"}}, "es": {}}
        self.assertEqual(self.rw(regs=regs)["en"]["covered_slots"], 5)

    def test_spanish_reserves_fill_spanish_slots_only(self):
        rw = self.rw(eligible={"en": set(), "es": {"e1"}})
        self.assertEqual(rw["es"]["covered_slots"], 2)
        self.assertEqual(rw["es"]["first_gap"], ["2026-12-24", "12:30 PM"])
        self.assertEqual(rw["en"]["covered_slots"], 3)

    def test_text_names_the_gap_and_flags_low_cover(self):
        txt = reserve.runway_text(self.rw())
        self.assertIn("EN 2.5 days of cover (first gap Dec 25 6:00 PM)", txt)
        self.assertIn("ES 0.5 days of cover (first gap Dec 23 7:00 PM)", txt)
        self.assertIn("LOW: EN, ES under 5 days", txt)
        full = {lang: {"covered_slots": 20, "days_of_cover": 10.0, "first_gap": None, "reserves_used": 0} for lang in ("en", "es")}
        self.assertNotIn("LOW", reserve.runway_text(full, days=60))
        self.assertIn("first gap none in 60 days", reserve.runway_text(full, days=60))

    def test_brief_line_uses_a_fresh_full_check_else_the_quick_count_and_never_raises(self):
        seen = []
        rw = self.rw()
        with tempfile.TemporaryDirectory() as d:
            check = Path(d) / "reserve-check.json"
            check.write_text(json.dumps({"at": "2026-12-23T11:00:00+00:00", "have": {"en": 2, "es": 0},
                                         "eligible": {"en": ["r1", "r2"], "es": []}}))
            with mock.patch.object(reserve, "runway_now", lambda elig, now=None, root=None: seen.append(elig) or rw), \
                 mock.patch.object(reserve, "eligible_slugs", lambda **k: {"en": {"q"}, "es": set()}):
                fresh = reserve.runway_line(now=self.NOW, check=check)
                stale = reserve.runway_line(now=self.NOW + dt.timedelta(hours=20), check=check)
            self.assertEqual(seen, [{"en": ["r1", "r2"], "es": []}, {"en": {"q"}, "es": set()}])
            self.assertIn("EN 2.5 days of cover", fresh)
            self.assertNotIn("quick count", fresh)
            self.assertIn("[quick count]", stale)
            with mock.patch.object(reserve, "runway_now", mock.Mock(side_effect=OSError("disk"))):
                self.assertEqual(reserve.runway_line(now=self.NOW, check=check), "reserve runway: unavailable (OSError)")

    def test_the_session_brief_prints_the_runway_line(self):
        with mock.patch.object(reserve, "runway_line", lambda root=None: "reserve runway: TEST LINE"), \
             mock.patch.object(reserve, "brief_line", lambda root=None: "reserves: TEST"):
            out = brief.lines()
        self.assertIn("- reserve runway: TEST LINE", out)


if __name__ == "__main__":
    unittest.main()


class RecordStaysRegistered(unittest.TestCase):
    """Upgrade review Dec 23: restore() writes the new local hash into the record, so an aborted placement (or a restore
    by hand) left a consistent, eligible reserve inconsistent (FIX) and brought back the re-register churn."""

    def _world(self, d):
        queue, store = d / "queue.json", d / "reserves.json"
        queue.write_text(json.dumps({"items": [{"slug": "held", "item": "short", "es": ["2026-12-07", "12:30 PM"]}]}))
        rec = {"artifact": {"sha256": R}, "review": {"last_evaluate": {"video_sha256": R}}}
        store.write_text(json.dumps({"reserves": {"res:es": rec}}))
        return queue, store, rec

    def _restore_writes_new_hash(self, store):
        def restore(slug, lang):
            st = json.loads(store.read_text())
            st["reserves"][f"{slug}:{lang}"]["artifact"]["sha256"] = L
            store.write_text(json.dumps(st))
            return False
        return restore

    def test_a_placement_that_stops_at_the_quote_recheck_puts_the_record_back(self):
        with tempfile.TemporaryDirectory() as td:
            d = Path(td)
            queue, store, rec = self._world(d)
            with mock.patch.object(reserve, "QUEUE", queue), mock.patch.object(reserve, "STORE", store), \
                 mock.patch.object(reserve, "JOURNAL", d / "journal.jsonl"), \
                 mock.patch.object(reserve, "verify", lambda slug, lang, st=None: [reserve.RERENDER]), \
                 mock.patch.object(reserve, "restore", self._restore_writes_new_hash(store)), \
                 mock.patch.object(reserve, "uploaded", lambda lang: set()), \
                 mock.patch.object(reserve.time, "sleep", lambda s: None), \
                 mock.patch.object(reserve.subprocess, "run",
                                   lambda *a, **k: SimpleNamespace(returncode=1, stdout="2/3 quotes found", stderr="")), \
                 mock.patch.object(reserve.approvals, "evaluate", lambda *a, **k: self.fail("must stop before the gate")):
                with self.assertRaises(SystemExit):
                    reserve.place("res", "es", replace="held")
            self.assertEqual(json.loads(store.read_text())["reserves"]["res:es"], rec)
            self.assertEqual(json.loads(queue.read_text())["items"][0]["slug"], "held")

    def test_a_restore_by_hand_that_differs_keeps_a_consistent_record(self):
        with tempfile.TemporaryDirectory() as td:
            d = Path(td)
            _, store, rec = self._world(d)
            (d / "content" / "learn").mkdir(parents=True)
            (d / "content" / "learn" / "approvals.json").write_text(json.dumps({"res:short:youtube-es": {"video_sha256": R}}))
            with mock.patch.object(reserve, "STORE", store), mock.patch.object(reserve, "ROOT", d), \
                 mock.patch.object(reserve, "restore", self._restore_writes_new_hash(store)), \
                 mock.patch.object(sys, "argv", ["reserve", "restore", "res", "--lang", "es"]), \
                 mock.patch("sys.stdout", new_callable=io.StringIO) as out:
                reserve.main()
            self.assertEqual(json.loads(store.read_text())["reserves"]["res:es"], rec)
            self.assertIn("record kept", out.getvalue())
