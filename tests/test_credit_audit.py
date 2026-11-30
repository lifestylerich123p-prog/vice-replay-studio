"""The Everygen provider-history audit (owner Nov 30) must stay arithmetically closed: every step, project split
and the plan-cycle split add up, and the chain ends at the verified provider reading. A broken audit file is
reported by studio.credits, never silently dropped."""
import json
import tempfile
import unittest
from pathlib import Path

from studio import credits


class CommittedAudit(unittest.TestCase):
    def test_chain_closes_at_verified_reading(self):
        au = credits.audit_check()
        self.assertIsNotNone(au, "content/learn/everygen-audit.json is missing")
        self.assertTrue(au["closes"], au["problems"])
        self.assertEqual(au["spent_since_start"], 933)

    def test_no_raw_provider_rows_or_media_paths(self):
        # raw history rows carry the account's media paths and other projects' prompts: they stay out of git
        txt = credits.AUDIT.read_text()
        for bad in ("media.everygen.ai", "outputUrl", "/users/", "prompt\":"):
            self.assertNotIn(bad, txt)

    def test_shown_by_credits_show(self):
        s = {"balance": {"verified": True, "remaining": 56, "read_at": "2026-11-30T08:14:58Z", "purchased": 56,
                         "subscription": 0},
             "ledger": {"per_day": {}, "per_month": {}, "spends": [], "per_episode": {}, "pending": [], "failed": []},
             "reconcile": [], "ledger_error": "", "audit": credits.audit_check()}
        text = "\n".join(credits.lines(s))
        self.assertIn("chain CLOSES", text)
        self.assertIn("what-if-arena 700", text)


class BrokenAudit(unittest.TestCase):
    def test_a_wrong_step_is_reported(self):
        a = json.loads(credits.AUDIT.read_text())
        a["chain"]["steps"][0]["credits"] += 1
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "audit.json"
            p.write_text(json.dumps(a))
            au = credits.audit_check(p)
        self.assertFalse(au["closes"])
        self.assertTrue(any("arithmetic" in x or "chain ends" in x for x in au["problems"]))

    def test_missing_file_is_none(self):
        self.assertIsNone(credits.audit_check("/nonexistent/audit.json"))


if __name__ == "__main__":
    unittest.main()
