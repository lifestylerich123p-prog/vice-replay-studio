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
