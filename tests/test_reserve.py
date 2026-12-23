"""Reserve placement safety (owner Dec 2): pure queue planning, idempotence, no slot theft, no uploaded reserves."""
import unittest

from studio import reserve


def q():
    return {"items": [{"slug": "held", "item": "short", "es": ["2026-12-07", "12:30 PM"]},
                      {"slug": "other", "item": "short", "es": ["2026-12-07", "7:00 PM"]}]}


class PlanQueue(unittest.TestCase):
    def test_replace_moves_the_slot_exactly(self):
        new, state = reserve.plan_queue(q(), "res", "es", ("2026-12-07", "12:30 PM"), replace="held")
        self.assertEqual(state, "placed")
        by = {i["slug"]: i for i in new["items"]}
        self.assertNotIn("es", by["held"])
        self.assertEqual(by["res"]["es"], ["2026-12-07", "12:30 PM"])
        self.assertEqual(by["other"]["es"], ["2026-12-07", "7:00 PM"])  # untouched
        self.assertIn("replaced_by", by["held"])

    def test_taken_slot_needs_an_explicit_replace(self):
        with self.assertRaises(ValueError):
            reserve.plan_queue(q(), "res", "es", ("2026-12-07", "12:30 PM"))

    def test_wrong_replace_target_is_refused(self):
        with self.assertRaises(ValueError):
            reserve.plan_queue(q(), "res", "es", ("2026-12-07", "12:30 PM"), replace="other")

    def test_rerun_after_interruption_is_idempotent(self):
        once, _ = reserve.plan_queue(q(), "res", "es", ("2026-12-07", "12:30 PM"), replace="held")
        again, state = reserve.plan_queue(once, "res", "es", ("2026-12-07", "12:30 PM"), replace="held")
        self.assertEqual(state, "already placed")
        self.assertEqual(again, once)

    def test_a_reserve_already_booked_elsewhere_is_not_free(self):
        base = q()
        base["items"].append({"slug": "res", "item": "short", "es": ["2026-12-20", "12:30 PM"]})
        with self.assertRaises(ValueError):
            reserve.plan_queue(base, "res", "es", ("2026-12-07", "12:30 PM"), replace="held")

    def test_input_queue_is_never_mutated(self):
        base = q()
        reserve.plan_queue(base, "res", "es", ("2026-12-07", "12:30 PM"), replace="held")
        self.assertEqual(base, q())


if __name__ == "__main__":
    unittest.main()


class RollingMinimum(unittest.TestCase):
    """Owner Dec 8 'Growth phase': a rolling minimum of 7 eligible unbooked reserves per language."""

    def test_config_minimum_is_seven_per_language(self):
        self.assertEqual(reserve.minimum(), {"en": 7, "es": 7})

    def test_only_clean_or_restorable_rows_count(self):
        rows = [("a:en", []), ("b:en", [reserve.RESTORABLE]), ("c:en", ["claims: one source"]),
                ("d:es", []), ("e:es", ["already uploaded (private/historical uploads never count as reserves)"])]
        self.assertEqual(reserve.counts(rows), {"en": 2, "es": 1})

    def test_shortfall_and_summary_flag_a_language_below_the_minimum(self):
        need = {"en": 7, "es": 7}
        self.assertEqual(reserve.shortfall({"en": 8, "es": 5}, need), {"es": 2})
        self.assertIn("BELOW MINIMUM: ES needs 2", reserve.summary_line({"en": 8, "es": 5}, need))
        self.assertNotIn("BELOW", reserve.summary_line({"en": 7, "es": 7}, need))

    def test_fast_count_skips_placed_and_changed_records(self):
        store = {"reserves": {"nope-missing-episode:en": {"episode_sha256": "x"},
                              "placed-one:es": {"placed": {"slot": None}}}}
        self.assertEqual(reserve.counts(store=store, fast=True), {"en": 0, "es": 0})

class BriefLineTest(unittest.TestCase):
    def test_fresh_full_check_wins_and_old_one_falls_back_to_a_labelled_quick_count(self):
        import datetime as dt
        import json
        import tempfile
        from pathlib import Path
        from unittest import mock
        f = Path(tempfile.mkdtemp()) / "reserve-check.json"
        now = dt.datetime(2026, 12, 8, 20, 0, tzinfo=dt.timezone.utc)
        f.write_text(json.dumps({"at": "2026-12-08T19:37:00+00:00", "have": {"en": 8, "es": 7}}))
        line = reserve.brief_line(now=now, check=f)
        self.assertIn("EN 8 / ES 7", line)
        self.assertIn("full check Dec 08 14:37 ET", line)
        with mock.patch.object(reserve, "counts", return_value={"en": 8, "es": 8}):
            old = reserve.brief_line(now=now + dt.timedelta(hours=13), check=f)
        self.assertIn("EN 8 / ES 8", old)
        self.assertIn("quick count, not fully checked", old)


class StampOnlyRecheck(unittest.TestCase):
    """Dec 20 (lesson L-reserve-stamp-staleness): the other language's fact re-check rewrites `accessed` and
    `quote_verified`; that alone must not make a reserve stale, but a lost quote or any content edit must."""

    def _ep(self, root, ev):
        import json
        (root / "episodes").mkdir(exist_ok=True)
        ep = {"slug": "x", "short": [{"text": "A line."}],
              "claims": [{"claim": "c", "evidence": [dict({"url": "https://a.example/p", "quote": "q"}, **ev)]}]}
        (root / "episodes" / "x.json").write_text(json.dumps(ep))

    def test_restamped_evidence_keeps_the_content_hash_but_a_lost_quote_or_edit_changes_it(self):
        import json
        import tempfile
        from pathlib import Path
        from unittest import mock
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            with mock.patch.object(reserve, "ROOT", root):
                self._ep(root, {"accessed": "2026-12-18", "quote_verified": {"at": "2026-12-18", "sha": "a"}})
                full, content = reserve.episode_hash("x"), reserve.content_hash("x")
                self._ep(root, {"accessed": "2026-12-20", "quote_verified": {"at": "2026-12-20", "sha": "b"}})
                self.assertNotEqual(reserve.episode_hash("x"), full)
                self.assertEqual(reserve.content_hash("x"), content)
                self._ep(root, {"accessed": "2026-12-20", "quote_verified": False})
                self.assertNotEqual(reserve.content_hash("x"), content)
                self._ep(root, {"accessed": "2026-12-20", "quote_verified": {"at": "2026-12-20", "sha": "b"}})
                ep = json.loads((root / "episodes" / "x.json").read_text())
                ep["short"][0]["text"] = "A different line."
                (root / "episodes" / "x.json").write_text(json.dumps(ep))
                self.assertNotEqual(reserve.content_hash("x"), content)


class BookedIsNotAReserve(unittest.TestCase):
    """Dec 22: golf-where (EN) and mod-shops / early-helicopter (ES) were booked without `reserve place`; after their
    records were re-registered they counted as free reserves. A Short holding a slot in a language never counts."""

    def test_booked_reads_the_language_slot(self):
        self.assertEqual(reserve.booked("es", q()), {"held", "other"})
        self.assertEqual(reserve.booked("en", q()), set())

    def test_listing_and_fast_count_skip_booked_records(self):
        import json
        import tempfile
        from pathlib import Path
        from unittest import mock
        with tempfile.TemporaryDirectory() as d:
            store = Path(d) / "reserves.json"
            store.write_text(json.dumps({"reserves": {"held:es": {"episode_sha256": "x"},
                                                      "held:en": {"episode_sha256": "x"}}}))
            with mock.patch.object(reserve, "STORE", store), \
                 mock.patch.object(reserve, "verify", lambda slug, lang, st=None: []):
                self.assertEqual([k for k, _ in reserve.listing(q())], ["held:en"])
                self.assertEqual(reserve.counts(queue=q()), {"en": 1, "es": 0})
                with mock.patch.object(reserve, "episode_hash", lambda slug: "x"), \
                     mock.patch.object(reserve, "uploaded", lambda lang: set()):
                    self.assertEqual(reserve.counts(fast=True, queue=q(), store=json.loads(store.read_text())),
                                     {"en": 1, "es": 0})


class ReplaceKeepsSeriesPlace(unittest.TestCase):
    """Dec 22 (audit Q2): `place --replace` of a booked English map Short popped its slot with no placeholder, so the
    positional English numbering moved a Short already uploaded early (#3 -> #2: two on-air badges with one number)."""

    def test_replacing_a_series_member_never_renumbers_an_uploaded_short(self):
        from studio import mapseries
        queue = {"items": [{"slug": "a", "item": "short", "en": ["2026-12-22", "8:00 AM"]},
                           {"slug": "b", "item": "short", "en": ["2026-12-23", "8:00 AM"]},
                           {"slug": "c", "item": "short", "en": ["2026-12-23", "6:00 PM"]},
                           {"slug": "d", "item": "short", "en": ["2026-12-24", "8:00 AM"]}]}
        eps = {s: {"series": mapseries.SERIES, "spot": n} for n, s in enumerate("abcd", 1)}
        eps["howto"] = {"series": "How To"}
        up = {"vA": {"slug": "a"}, "vC": {"slug": "c"}}  # c was uploaded early (scheduled) with its #3 badge
        before = {m["slug"]: m["n"] for m in mapseries.members(queue["items"], up, eps.get, "en")}
        new, state = reserve.plan_queue(queue, "howto", "en", ("2026-12-23", "8:00 AM"), replace="b")
        self.assertEqual(state, "placed")
        by = {i["slug"]: i for i in new["items"]}
        self.assertNotIn("en", by["b"])
        self.assertEqual(by["b"]["en_held"]["slot"], ["2026-12-23", "8:00 AM"])
        after = {m["slug"]: m["n"] for m in mapseries.members(new["items"], up, eps.get, "en")}
        self.assertEqual((after["a"], after["c"]), (before["a"], before["c"]))
        self.assertEqual(after["d"], 4)
        self.assertEqual(mapseries.stale(mapseries.members(new["items"], up, eps.get, "en")), [])

    def test_an_existing_hold_for_the_same_slot_keeps_its_reason(self):
        base = q()
        base["items"][0]["es_held"] = {"slot": ["2026-12-07", "12:30 PM"], "why": "quote lost", "fix_by": "2026-12-06"}
        new, _ = reserve.plan_queue(base, "res", "es", ("2026-12-07", "12:30 PM"), replace="held")
        self.assertEqual(new["items"][0]["es_held"]["why"], "quote lost")
        base["items"][0]["es_held"] = {"slot": ["2026-11-30", "12:30 PM"], "why": "older hold, since rebooked"}
        new, _ = reserve.plan_queue(base, "res", "es", ("2026-12-07", "12:30 PM"), replace="held")
        self.assertEqual(new["items"][0]["es_held"]["slot"], ["2026-12-07", "12:30 PM"])


class SlotSpelling(unittest.TestCase):
    """Dec 22 (audit Q4): '08:00 AM' / '8:00 am' got past the holder check and double-booked a slot the gate accepts."""

    def test_other_spellings_of_a_taken_slot_are_refused(self):
        for t in ("12:30 pm", "12:30PM", " 12:30 PM"):
            with self.assertRaises(ValueError):
                reserve.plan_queue(q(), "res", "es", ("2026-12-07", t))
        with self.assertRaises(ValueError):
            reserve.plan_queue(q(), "res", "es", ("2026-12-07", "07:00 PM"))  # held by "other"
        with self.assertRaises(ValueError):
            reserve.plan_queue(q(), "res", "es", ("2026-12-07", "half past noon"))

    def test_the_booking_is_written_in_the_gate_spelling(self):
        new, state = reserve.plan_queue(q(), "res", "es", "2026-12-07 07:00 pm", replace="other")
        self.assertEqual(state, "placed")
        self.assertEqual({i["slug"]: i.get("es") for i in new["items"]}["res"], ["2026-12-07", "7:00 PM"])
        self.assertEqual(reserve.norm_slot(("2026-12-24", "08:00 AM")), ("2026-12-24", "8:00 AM"))

    def test_place_refuses_a_time_that_is_not_a_publishing_slot_before_any_work(self):
        import json
        import tempfile
        from pathlib import Path
        from unittest import mock
        with tempfile.TemporaryDirectory() as d:
            d = Path(d)
            (d / "queue.json").write_text(json.dumps(q()))
            with mock.patch.object(reserve, "QUEUE", d / "queue.json"), \
                 mock.patch.object(reserve, "STORE", d / "reserves.json"), \
                 mock.patch.object(reserve, "JOURNAL", d / "journal.jsonl"):
                with self.assertRaises(SystemExit) as e:
                    reserve.place("res", "es", slot="2026-12-24 9:00 AM")
            self.assertIn("not a ES publishing slot", str(e.exception))
            self.assertFalse((d / "journal.jsonl").exists())
            self.assertEqual(json.loads((d / "queue.json").read_text()), q())


class GateEvaluatedThisFile(unittest.TestCase):
    """Dec 22 (audit Q6): a re-render registered on the strength of a gate evaluation of an older file counted as an
    eligible reserve that never passed QA on the file it would publish."""

    def test_verify_flags_a_render_the_gate_never_evaluated(self):
        import hashlib
        import json
        import tempfile
        from pathlib import Path
        from unittest import mock
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            (root / "episodes").mkdir()
            (root / "episodes" / "x.json").write_text(json.dumps({"slug": "x", "short": [{"text": "A line."}]}))
            (root / "output" / "x").mkdir(parents=True)
            (root / "output" / "x" / "x-short.mp4").write_bytes(b"new render")
            (root / "content" / "learn").mkdir(parents=True)
            appr = root / "content" / "learn" / "approvals.json"
            new_sha = hashlib.sha256(b"new render").hexdigest()
            with mock.patch.object(reserve, "ROOT", root), mock.patch.object(reserve, "uploaded", lambda lang: set()):
                store = {"reserves": {"x:en": {"episode_sha256": reserve.episode_hash("x"),
                                               "artifact": {"sha256": new_sha}}}}
                appr.write_text(json.dumps({"x:short:youtube-en": {"state": "NEEDS_REVIEW", "video_sha256": "0" * 64}}))
                probs = reserve.verify("x", "en", store)
                self.assertTrue(any(p.startswith(reserve.NOT_EVALUATED) for p in probs), probs)
                self.assertNotIn("artifact", " ".join(p for p in probs if p.startswith(reserve.NOT_EVALUATED)))
                self.assertEqual(reserve.counts([("x:en", probs)]), {"en": 0, "es": 0})
                appr.write_text(json.dumps({"x:short:youtube-en": {"state": "NEEDS_REVIEW", "video_sha256": new_sha}}))
                self.assertEqual(reserve.verify("x", "en", store), [])

    def test_register_refuses_a_render_the_gate_never_evaluated(self):
        import json
        import tempfile
        from pathlib import Path
        from unittest import mock
        rec = {"claims": {"blockers": []}, "repro": ["", "render"], "artifact": {"sha256": "b" * 64},
               "review": {"last_evaluate": {"state": "NEEDS_REVIEW", "blockers": [], "video_sha256": "a" * 64}}}
        with tempfile.TemporaryDirectory() as d:
            store = Path(d) / "reserves.json"
            with mock.patch.object(reserve, "STORE", store), mock.patch.object(reserve, "uploaded", lambda lang: set()), \
                 mock.patch.object(reserve, "build_record", lambda *a: json.loads(json.dumps(rec))):
                with self.assertRaises(SystemExit) as e:
                    reserve.register("x", "en")
                self.assertIn(reserve.NOT_EVALUATED, str(e.exception))
                self.assertFalse(store.exists())
                rec["review"]["last_evaluate"]["video_sha256"] = "b" * 64
                reserve.register("x", "en")
                self.assertIn("x:en", json.loads(store.read_text())["reserves"])


class PlaceWritesTheFreshQueue(unittest.TestCase):
    """Dec 22 (audit Q7): place() wrote back the queue (and reserve store) it read before minutes of restore/requote/
    evaluate, silently dropping a booking another tool made in between."""

    def _run(self, during_evaluate):
        import json
        import tempfile
        from pathlib import Path
        from types import SimpleNamespace
        from unittest import mock
        d = Path(tempfile.mkdtemp())
        queue, store = d / "queue.json", d / "reserves.json"
        queue.write_text(json.dumps(q()))
        store.write_text(json.dumps({"reserves": {"res:es": {"artifact": {"sha256": "old"}}}}))
        calls = []

        def verify(slug, lang, st=None):
            calls.append(slug)
            return [reserve.RESTORABLE] if len(calls) == 1 else [reserve.NOT_EVALUATED + ": evaluate it"]

        def restore(slug, lang):  # re-render: the record gets the new file's hash
            s = json.loads(store.read_text())
            s["reserves"]["res:es"]["artifact"] = {"sha256": "new"}
            store.write_text(json.dumps(s))
            return False

        def evaluate(*a, **k):
            during_evaluate(queue)
            return {"state": "AUTO_APPROVED", "blockers": [], "reviews": []}

        with mock.patch.object(reserve, "QUEUE", queue), mock.patch.object(reserve, "STORE", store), \
             mock.patch.object(reserve, "JOURNAL", d / "journal.jsonl"), \
             mock.patch.object(reserve.approvals, "STORE", d / "approvals.json"), \
             mock.patch.object(reserve, "verify", verify), mock.patch.object(reserve, "restore", restore), \
             mock.patch.object(reserve, "uploaded", lambda lang: set()), \
             mock.patch.object(reserve.subprocess, "run",
                               lambda *a, **k: SimpleNamespace(returncode=0, stdout="3/3 quotes found", stderr="")), \
             mock.patch.object(reserve.approvals, "stamp_factcheck", lambda *a, **k: None), \
             mock.patch.object(reserve.approvals, "evaluate", evaluate):
            try:
                out = reserve.place("res", "es", replace="held")
            except SystemExit as e:
                out = e
        return out, json.loads(queue.read_text()), json.loads(store.read_text())

    def test_a_booking_written_during_placement_survives(self):
        import json

        def book_elsewhere(queue):
            cur = json.loads(queue.read_text())
            cur["items"].append({"slug": "director", "item": "short", "es": ["2026-12-08", "12:30 PM"]})
            queue.write_text(json.dumps(cur))
        out, queue, store = self._run(book_elsewhere)
        self.assertEqual(out["slot"], ["2026-12-07", "12:30 PM"])
        by = {i["slug"]: i for i in queue["items"]}
        self.assertEqual(by["director"]["es"], ["2026-12-08", "12:30 PM"])
        self.assertEqual(by["res"]["es"], ["2026-12-07", "12:30 PM"])
        self.assertEqual(store["reserves"]["res:es"]["artifact"], {"sha256": "new"})  # restore's record kept
        self.assertIn("placed", store["reserves"]["res:es"])

    def test_a_slot_taken_during_placement_aborts_without_writing(self):
        import json
        taken = {"items": [{"slug": "held", "item": "short"},
                           {"slug": "other", "item": "short", "es": ["2026-12-07", "7:00 PM"]},
                           {"slug": "moved-in", "item": "short", "es": ["2026-12-07", "12:30 PM"]}]}
        out, queue, _ = self._run(lambda queue: queue.write_text(json.dumps(taken)))
        self.assertIsInstance(out, SystemExit)
        self.assertIn("queue changed during placement", str(out))
        self.assertEqual(queue, taken)


class UnreadableQuote(unittest.TestCase):
    """Dec 22 (lesson L-reserve-unreadable-quote-dec22): place() re-finds every quote, so a reserve quoting a page that
    refuses automated reads must not count as eligible; place() itself lets its live re-read decide."""
    EP = {"claims": [
        {"claim": "a", "evidence": [{"url": "https://game8.co/a", "quote": "x"}, {"url": "https://www.powerpyx.com/a", "quote": "y"}]},
        {"claim": "b", "evidence": [{"url": "https://www.videogameschronicle.com/g", "quote": "z"},
                                    {"url": "https://kotaku.com/p", "quote": "w"},
                                    {"url": "https://www.pcgamer.com/p", "quote": None}]}]}
    STATUS = {"https://www.videogameschronicle.com/g": "bot-protected", "https://kotaku.com/p": "login-required",
              "https://www.pcgamer.com/p": "bot-protected", "https://game8.co/a": "readable"}

    def test_quotes_on_refused_pages_are_listed_by_claim(self):
        out = reserve.unreadable_quotes(self.EP, cache_status=self.STATUS.get)
        self.assertEqual(out, ["claim 2: www.videogameschronicle.com (bot-protected)", "claim 2: kotaku.com (login-required)"])

    def test_readable_or_never_fetched_pages_pass(self):
        self.assertEqual(reserve.unreadable_quotes(self.EP, cache_status=lambda url: None), [])
        self.assertEqual(reserve.unreadable_quotes({"claims": [self.EP["claims"][0]]}, cache_status=self.STATUS.get), [])

    def test_place_lets_the_live_reread_decide(self):
        import inspect
        src = inspect.getsource(reserve.place)
        self.assertIn("not p.startswith(UNREADABLE)", src)

    def test_gone_pages_count_like_refused_ones(self):
        """Dec 23 (upgrade scan round 2 F1-xbox-dead-source): the retired xbox.com Seagate page answered 301 with no
        Location (error-301) and no machine can read the quote; a 404, a 202 or an empty 2xx page is gone the same way."""
        gone = ("not-found", "error-301", "error-302", "error-202", "error-200", "empty-page", "error-410")
        for st in gone:
            out = reserve.unreadable_quotes(self.EP, cache_status=lambda url, st=st: st)
            self.assertEqual(len(out), 4, (st, out))  # every quoted URL; the unquoted pcgamer one never counts
            self.assertTrue(all(f"({st})" in x for x in out), out)

    def test_transient_or_our_network_problems_are_left_to_the_live_reread(self):
        for st in ("readable", "proxy-refused", "error-28", "error-0", "error-6", "error-503", "error-500", None):
            self.assertEqual(reserve.unreadable_quotes(self.EP, cache_status=lambda url, st=st: st), [], st)
        self.assertFalse(reserve.refused_status("error-2020"))
