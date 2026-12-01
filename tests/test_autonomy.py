"""Owner Dec 1, Autonomy 2.0 #17: autonomy scenarios with real evidence (not documentation).

A fresh session recovers instructions + state      -> test_a_fresh_session_recovers_instructions_and_state
B a completed task isn't repeated                  -> test_b_completed_wakeup_makes_no_calls
C an interrupted task resumes from its checkpoint   -> test_c_interrupted_task_resumes
D a lost subagent notification loses no work        -> test_d_unfinished_work_shows_up_without_the_notification
E upload timeout -> no duplicate                    -> tests/test_approvals.py::test_case3_timeout_after_upload_is_reconciled_not_reposted
F unsupported claim can't enter production          -> tests/test_sources_first_party.py::test_gameplay_instruction_needs_a_directly_read_source
G unauthorized affiliate link can't publish         -> tests/test_affscan.py (+ the gate condition in studio/approvals.py)
H unauthorized spending is blocked                  -> tests/test_everygen_claim.py::test_vice_replay_needs_owner_authorization_other_projects_keep_their_budget
I another task is picked while one waits            -> test_i_next_runnable_skips_blocked_tasks
J a restored backup recovers operational state      -> test_j_restore_from_git_recovers_state
K tomorrow continues today's unfinished work        -> test_k_next_session_sees_holds_and_pending_work
"""
import datetime as dt
import json
import os
import shutil
import sqlite3
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from studio import brief, tasks, wakeup

ROOT = Path(__file__).resolve().parent.parent
UTC = dt.timezone.utc


def tmp_learn():
    d = Path(tempfile.mkdtemp())
    (d / "content" / "learn").mkdir(parents=True)
    return d, d / "content" / "learn"


class Autonomy(unittest.TestCase):
    def test_a_fresh_session_recovers_instructions_and_state(self):
        env = {k: v for k, v in os.environ.items() if not k.startswith("CLAUDE")}
        env["CLAUDE_PROJECT_DIR"] = str(ROOT)
        hook = json.loads((ROOT / ".claude" / "settings.json").read_text())["hooks"]["SessionStart"][0]["hooks"]
        cmds = [h["command"] for h in hook if "studio." in h["command"]]
        out = "".join(subprocess.run(c, shell=True, env=env, capture_output=True, text=True, cwd=ROOT).stdout for c in cmds)
        for must in ("English slots 8:00 AM and 6:00 PM", "Spanish slots 12:30 PM and 7:00 PM", "$0",
                     "STATE BRIEF", "emergency stop", "next slots", "Everygen"):
            self.assertIn(must, out)

    def test_b_completed_wakeup_makes_no_calls(self):
        root, learn = tmp_learn()
        (learn / "publish-verify.jsonl").write_text(json.dumps({"video": "V1", "result": "PUBLIC"}) + "\n")
        (learn / "our-comments.json").write_text(json.dumps({"posted": {"V1": {"text": "Found it?"}}}))
        (learn / "reels_queue.json").write_text("[]")
        calls = []
        line, failed = wakeup.run("V1", "slug", do_verify=lambda v: calls.append("verify"),
                                  do_comment=lambda *a: calls.append("comment"), do_ig=lambda: calls.append("ig"),
                                  ig=True, path=learn / "task-ledger.json", learn=learn)
        self.assertEqual(calls, [])
        self.assertFalse(failed)
        self.assertIn("comment already posted", line)
        h = tasks.fingerprint("x")
        tasks.done("render:x", h, path=learn / "t.json")
        self.assertEqual(tasks.should_run("render:x", h, path=learn / "t.json"), (False, "already done (same inputs)"))
        self.assertTrue(tasks.should_run("render:x", tasks.fingerprint("y"), path=learn / "t.json")[0])

    def test_c_interrupted_task_resumes(self):
        _, learn = tmp_learn()
        p = learn / "t.json"
        t0 = dt.datetime(2026, 12, 1, 12, 0, tzinfo=UTC)
        tasks.start("render:big", "h1", now=t0, path=p, checkpoint={"done_items": ["en"]})
        self.assertEqual(tasks.should_run("render:big", "h1", now=t0 + dt.timedelta(minutes=10), path=p),
                         (False, "running elsewhere"))
        go, why = tasks.should_run("render:big", "h1", now=t0 + dt.timedelta(hours=3), path=p)
        self.assertTrue(go and why == "interrupted: resume")
        self.assertEqual(tasks.load(p)["tasks"]["render:big"]["checkpoint"], {"done_items": ["en"]})

    def test_d_unfinished_work_shows_up_without_the_notification(self):
        root, learn = tmp_learn()
        tasks.start("agent:es-research", "h", path=learn / "task-ledger.json")
        out = "\n".join(brief.lines(root=root))
        self.assertIn("agent:es-research", out)  # a fresh session sees it even if the completion message never came

    def test_i_next_runnable_skips_blocked_tasks(self):
        _, learn = tmp_learn()
        p = learn / "t.json"
        now = dt.datetime(2026, 12, 1, 12, 0, tzinfo=UTC)
        tasks.done("publish:slot", "h", next_due=now + dt.timedelta(hours=6), now=now, path=p)  # waits for its slot
        tasks.fail("research:x", "host blocked", now=now, path=p)                                # in backoff
        tid, why = tasks.next_runnable([("publish:slot", "h"), ("research:x", "r"), ("site:faq", "s")], now=now, path=p)
        self.assertEqual(tid, "site:faq")

    def test_j_restore_from_git_recovers_state(self):
        d = Path(tempfile.mkdtemp())
        files = ["database/vice.db", "content/learn/approvals.json", "content/learn/approved_queue.json",
                 "content/learn/uploads.json", "content/learn/uploads-es.json", "config/decisions.json",
                 "site/map-pins.json"]
        for f in files:
            blob = subprocess.run(["git", "show", f"HEAD:{f}"], cwd=ROOT, capture_output=True).stdout
            self.assertTrue(blob, f"{f} isn't in git")
            (d / f).parent.mkdir(parents=True, exist_ok=True)
            (d / f).write_bytes(blob)
        con = sqlite3.connect(d / "database" / "vice.db")
        self.assertEqual(con.execute("PRAGMA integrity_check").fetchone()[0], "ok")
        con.close()
        for f in files[1:]:
            json.loads((d / f).read_text())

    def test_k_next_session_sees_holds_and_pending_work(self):
        out = "\n".join(brief.lines())
        self.assertIn("next slots", out)
        self.assertIn("unfinished tasks", out)
        self.assertIn("owner checklist", out)


if __name__ == "__main__":
    unittest.main()
