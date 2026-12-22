"""Owner decisions are versioned, project-specific and loaded by the scheduled jobs' commands (owner Nov 30)."""
import json
import tempfile
import unittest
from pathlib import Path

from studio import decisions, release

ROOT = Path(__file__).resolve().parent.parent


class Decisions(unittest.TestCase):
    def test_committed_file_is_clean_and_doc_in_step(self):
        self.assertEqual(decisions.problems(), [])
        self.assertTrue(decisions.in_sync(), "python -m studio.decisions render")

    def test_edit_without_bump_is_caught_and_blocks_release(self):
        d = decisions.load()
        d["decisions"][0]["rule"] += " (edited)"
        self.assertTrue(any("version bump" in p for p in decisions.problems(d)))
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "decisions.json"
            p.write_text(json.dumps(d))
            orig = decisions.FILE
            decisions.FILE = p
            try:
                ok, msg = release.decisions_ok()
            finally:
                decisions.FILE = orig
        self.assertFalse(ok)
        self.assertIn("version bump", msg)

    def test_bump_versions_and_logs(self):
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "d.json"
            d = decisions.load()
            p.write_text(json.dumps(d))
            n = decisions.bump("test", p)
            self.assertEqual(n["version"], d["version"] + 1)
            self.assertEqual(n["sha"], decisions.sha(n))
            self.assertEqual(n["changelog"][-1]["why"], "test")

    def test_project_specific(self):
        es = {x["id"] for x in decisions.for_project("vice-replay-es")}
        en = {x["id"] for x in decisions.for_project("vice-replay-en")}
        self.assertIn("es-slots", es)
        self.assertNotIn("es-slots", en)
        self.assertIn("attribute-every-generation", es & en)  # all-projects rules apply everywhere

    def test_enforcement_paths_must_exist(self):
        d = decisions.load()
        d["decisions"][0]["enforced_by"] = ["studio/does_not_exist.py"]
        d["sha"] = decisions.sha(d)
        self.assertTrue(any("missing" in p for p in decisions.problems(d)))

    def test_loaded_by_the_scheduled_commands(self):
        for f in ("studio/approvals.py", "studio/comments.py", "studio/everygen_claim.py"):
            self.assertIn("decisions.loaded()", (ROOT / f).read_text(), f)
        self.assertIn('("decisions", decisions_ok)', (ROOT / "studio/release.py").read_text())
        hooks = json.loads((ROOT / ".claude/settings.json").read_text())["hooks"]["SessionStart"]
        self.assertTrue(any("studio.decisions --brief" in h["command"] for b in hooks for h in b["hooks"]))


class EndedDecisions(unittest.TestCase):
    """Dec 22 (audit OPS-7): a superseded or expired decision is never printed as a standing rule."""

    def _d(self, **first):
        d = decisions.load()
        d = dict(d, decisions=[dict(x) for x in d["decisions"]])
        d["decisions"][0].update(first)
        d["sha"] = decisions.sha(d)
        return d, d["decisions"][0]

    def test_until_passed_is_marked_not_standing(self):
        import datetime as dt
        d, x = self._d(until="2026-12-31")
        jan1, dec31 = dt.date(2027, 1, 1), dt.date(2026, 12, 31)
        self.assertEqual(decisions.ended(x, d, dec31), "")                # the last day still counts
        self.assertEqual(decisions.ended(x, d, jan1), "EXPIRED 2026-12-31")
        short = decisions.brief_text(d, today=jan1)
        self.assertIn(f"- {x['id']}: [EXPIRED 2026-12-31, not a standing rule]", short)
        self.assertNotIn(decisions._short(x["rule"]), short)               # its rule text isn't shown as standing
        self.assertIn("ENDED and marked: not standing", short.splitlines()[0])
        full = decisions.brief_text(d, full=True, today=jan1)
        self.assertIn("[EXPIRED 2026-12-31, not a standing rule] " + x["rule"], full)
        self.assertIn(f"{x['id']}: EXPIRED 2026-12-31", " ".join(decisions.warnings(d, jan1)))
        self.assertEqual(decisions.problems(d), [])                       # reported, never a release failure
        self.assertNotIn("[EXPIRED", decisions.brief_text(d, today=dec31))

    def test_committed_time_boxed_rule_reads_its_until(self):
        import datetime as dt
        d = decisions.load()
        dated = [x for x in d["decisions"] if x.get("until")]
        self.assertTrue(dated)                                            # e.g. december-max-temporary
        later = max(decisions._date(x["until"]) for x in dated) + dt.timedelta(days=1)
        short = decisions.brief_text(d, today=later)
        for x in dated:
            self.assertIn(f"- {x['id']}: [EXPIRED", short)

    def test_superseded_both_ways(self):
        d, x = self._d()
        y = d["decisions"][1]
        x["superseded_by"] = y["id"]
        self.assertIn(f"- {x['id']}: [SUPERSEDED by {y['id']}, not a standing rule]", decisions.brief_text(d))
        x.pop("superseded_by")
        y["supersedes"] = [x["id"]]
        self.assertEqual(decisions.ended(x, d), f"SUPERSEDED by {y['id']}")
        self.assertIn(f"- {x['id']}: [SUPERSEDED by {y['id']}", decisions.brief_text(d))

    def test_unreadable_end_is_a_problem(self):
        d, _ = self._d(until="Sun Dec 20")
        d["decisions"][1]["superseded_by"] = "no-such-rule"
        d["sha"] = decisions.sha(d)
        probs = " ".join(decisions.problems(d))
        self.assertIn("is not a date", probs)
        self.assertIn("superseded_by unknown decision", probs)

    def test_listing_and_check_mark_ended_rules(self):
        import io
        from contextlib import redirect_stdout
        d, x = self._d()
        x["superseded_by"] = d["decisions"][1]["id"]
        d["sha"] = decisions.sha(d)
        with tempfile.TemporaryDirectory() as td:
            f, doc = Path(td) / "decisions.json", Path(td) / "CONTINUITY.md"
            f.write_text(json.dumps(d))
            orig = decisions.FILE, decisions.DOC
            decisions.FILE, decisions.DOC = f, doc
            try:
                doc.write_text(decisions.table() + "\n")
                buf = io.StringIO()
                with redirect_stdout(buf):
                    decisions.main(["--project", "all-projects"] if "all-projects" in x["project"]
                                   else ["--project", x["project"].split(",")[0].strip()])
                    code = decisions.main(["--check"])
            finally:
                decisions.FILE, decisions.DOC = orig
        line = next(ln for ln in buf.getvalue().splitlines() if f" {x['id']} " in ln)
        self.assertIn(f"[SUPERSEDED by {d['decisions'][1]['id']}, NOT a standing rule]", line)
        self.assertEqual(code, 0)
        self.assertIn(f"WARN: {x['id']}: SUPERSEDED", buf.getvalue())


if __name__ == "__main__":
    unittest.main()
