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

    def test_one_answer_written_as_several_lines_is_one_call(self):
        # Dec 28: every text / tool block of an answer is its own line with its own uuid and the same usage.
        base = Path(tempfile.mkdtemp())
        rows = [json.loads(line(u, "2026-12-01T15:00:00Z", "m", out=o)) for u, o in (("a", 20), ("b", 20), ("c", 35))]
        for x in rows:
            x["message"]["id"] = "msg_1"
        other = json.loads(line("d", "2026-12-01T15:01:00Z", "m"))
        other["message"]["id"] = "msg_2"
        (base / "s.jsonl").write_text("\n".join(json.dumps(x) for x in rows + [other]))
        t = usage.rollup(usage.scan(base))["2026-12-01"]["total"]
        self.assertEqual((t["calls"], t["lines"], t["cache_read_input_tokens"], t["output_tokens"]), (2, 4, 2000, 55))

    def test_a_corrected_day_replaces_the_old_count_only_with_the_same_coverage(self):
        stored = {"2026-12-13": {"total": {"calls": 900}}, "2026-12-21": {"total": {"calls": 100}}}
        fresh = {"2026-12-13": {"method": 2, "total": {"calls": 40, "lines": 92}},
                 "2026-12-21": {"method": 2, "total": {"calls": 48, "lines": 100}}}
        m = usage.merge(stored, fresh)
        self.assertEqual(m["2026-12-13"]["total"]["calls"], 900)
        self.assertNotIn("method", m["2026-12-13"])
        self.assertEqual(m["2026-12-21"]["total"]["calls"], 48)

    def test_agents_are_counted_by_type_with_their_start_size(self):
        import datetime as dt
        base = Path(tempfile.mkdtemp())
        sub = base / "p" / "s" / "subagents" / "workflows" / "w"
        sub.mkdir(parents=True)
        two = [line("a", "2026-12-01T15:00:00Z", "m"), line("b", "2026-12-01T15:01:00Z", "m", cr=5000)]
        twin = json.loads(two[1])  # the same answer written as a second line: still one call
        two[1] = json.dumps({**twin, "message": {**twin["message"], "id": "msg_9"}})
        two.append(json.dumps({**twin, "uuid": "b2", "message": {**twin["message"], "id": "msg_9"}}))
        (sub / "agent-1.jsonl").write_text("\n".join(two))
        (sub / "agent-1.meta.json").write_text('{"agentType": "vr-checker"}')
        (sub / "agent-2.jsonl").write_text(two[0].replace('"a"', '"z"'))
        (sub / "agent-3.jsonl").write_text(line("old", "2026-11-01T15:00:00Z", "m"))
        (base / "p" / "s.jsonl").write_text(line("c", "2026-12-01T15:00:00Z", "m"))   # the main chat is no agent
        rows = {r["type"]: r for r in usage.agents(base, days=2, today=dt.date(2026, 12, 2))}
        self.assertEqual(set(rows), {"vr-checker", "unavailable"})
        self.assertEqual((rows["vr-checker"]["runs"], rows["vr-checker"]["calls"], rows["vr-checker"]["start"]), (1, 2, 1060))
        self.assertEqual([rows["vr-checker"][k] for k in ("read", "new", "out")], [6000, 100, 40])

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
