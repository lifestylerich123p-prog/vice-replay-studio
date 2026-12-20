"""Owner Dec 1 (December plan): AI usage is measured from transcripts, deterministically, without inventing prices."""
import json
import tempfile
import unittest
from pathlib import Path

from studio import usage


def line(uuid, ts, model, inp=10, cr=1000, cc=50, out=20):
    return json.dumps({"type": "assistant", "uuid": uuid, "timestamp": ts, "message": {
        "model": model, "usage": {"input_tokens": inp, "cache_read_input_tokens": cr,
                                  "cache_creation_input_tokens": cc, "output_tokens": out}}})


class Meter(unittest.TestCase):
    def test_sums_by_day_kind_and_model_and_skips_duplicates(self):
        base = Path(tempfile.mkdtemp())
        (base / "p" / "s" / "subagents").mkdir(parents=True)
        (base / "p" / "s.jsonl").write_text("\n".join([
            line("a", "2026-12-01T15:00:00Z", "claude-opus-5-5"),
            line("a", "2026-12-01T15:00:00Z", "claude-opus-5-5"),          # written twice: counted once
            line("b", "2026-12-02T03:00:00Z", "claude-opus-5-5"),          # 10 PM ET on Dec 1
            json.dumps({"type": "assistant", "uuid": "c", "message": {"model": "<synthetic>", "usage": {}}}),
            "not json"]))
        (base / "p" / "s" / "subagents" / "x.jsonl").write_text(line("d", "2026-12-01T16:00:00Z", "claude-haiku-5-5"))
        r = usage.rollup(usage.scan(base))
        day = r["2026-12-01"]
        self.assertEqual(day["total"]["calls"], 3)
        self.assertEqual(day["by"]["main:claude-opus-5-5"]["calls"], 2)
        self.assertEqual(day["by"]["subagent:claude-haiku-5-5"]["output_tokens"], 20)
        self.assertEqual(day["total"]["context_per_call"], 1060)

    def test_report_never_prices_tokens(self):
        self.assertNotIn("$", usage.report.__doc__ or "")
        self.assertIn("not dollars", usage.report(days=1))

    def test_save_keeps_days_stored_by_earlier_containers(self):
        # Dec 20: a fresh container saw 2 days and its save replaced 29 stored days.
        stored = {"2026-12-14": {"total": {"calls": 500}}, "2026-12-16": {"total": {"calls": 900}}}
        fresh = {"2026-12-16": {"total": {"calls": 92}}, "2026-12-20": {"total": {"calls": 2508}}}
        m = usage.merge(stored, fresh)
        self.assertEqual(list(m), ["2026-12-14", "2026-12-16", "2026-12-20"])
        self.assertEqual(m["2026-12-16"]["total"]["calls"], 900)   # the partial fresh day never shrinks a stored one
        self.assertEqual(m["2026-12-20"]["total"]["calls"], 2508)


if __name__ == "__main__":
    unittest.main()
