"""Owner Dec 28 (fewer credits, better work): the daily report's reads run in one command and only problems are printed."""
import datetime as dt
import subprocess
import tempfile
import types
import unittest
from pathlib import Path

from studio import dailyrun as d

MON, TUE = dt.date(2026, 12, 28), dt.date(2026, 12, 29)
DOC = (Path(d.ROOT) / "docs" / "DAILY-REPORT.md").read_text()


class Steps(unittest.TestCase):
    def test_every_step_is_a_command_the_checklist_names(self):
        for name, args, *_ in d.YOUTUBE + d.LOCAL + d.WEB + d.LAST:
            self.assertIn("python -m " + " ".join(args), DOC, name)

    def test_nothing_that_posts_fixes_or_publishes(self):
        text = " ".join(" ".join(a) for _, a, *_ in d.YOUTUBE + d.LOCAL + d.WEB + d.LAST)
        for bad in ("--fix", "instagram", "release", "upload", "comments", "indexnow"):
            self.assertNotIn(bad, text)

    def test_monday_steps_only_on_monday(self):
        names = lambda day: {s[0] for s in d.todays(d.YOUTUBE + d.LOCAL + d.WEB + d.LAST, day)}  # noqa: E731
        self.assertIn("targets-set", names(MON))
        self.assertNotIn("targets-set", names(TUE))
        self.assertIn("verify", names(TUE))


class Digest(unittest.TestCase):
    def test_problems_come_first_and_calm_lines_are_not_problems(self):
        t = "all fine here\n0 problems found\n! NOT PUBLIC (x): a video\nEverygen: 465 credits"
        self.assertEqual(d.pick(t, "^Everygen"), ["! NOT PUBLIC (x): a video", "Everygen: 465 credits"])

    def test_everyday_words_are_not_problems(self):
        self.assertEqual(d.pick("gta6-bad-bunny-radio-es 2\nreleased/failed setup: none\n  AMBIGUOUS (never deleted): 0", None), [])
        self.assertEqual(d.pick("- 🟡 old note\nEverygen: 465", "only:^Everygen"), ["Everygen: 465"])

    def test_a_long_list_of_problems_says_how_many_are_left(self):
        self.assertIn("... 3 more problem line(s)", d.pick("\n".join(f"PROBLEM {n}" for n in range(10)), None))

    def step(self, runner):
        folder = Path(tempfile.mkdtemp())
        return d.one(("x", ["studio.x"], None, None), folder, runner=runner), folder

    def test_a_crash_or_a_timeout_is_failed_never_calm(self):
        def late(*a, **k):
            raise subprocess.TimeoutExpired("x", 1)
        crash = lambda *a, **k: types.SimpleNamespace(  # noqa: E731
            returncode=1, stdout="", stderr="Traceback (most recent call last)\n  x\nValueError: no key")
        for runner, word in ((late, "no answer"), (crash, "ValueError")):
            r, _ = self.step(runner)
            self.assertTrue(r["crashed"])
            self.assertIn(word, d.digest([r]))
            self.assertIn("unavailable, never 0", d.digest([r]))

    def test_an_error_exit_always_says_how_it_ended(self):
        r, _ = self.step(lambda *a, **k: types.SimpleNamespace(returncode=2, stdout="", stderr="usage: x\nx: error: bad"))
        self.assertIn("x: error: bad", d.digest([r]))

    def test_the_full_output_is_kept(self):
        r, folder = self.step(lambda *a, **k: types.SimpleNamespace(returncode=0, stdout="hello\n" * 50, stderr=""))
        self.assertEqual((folder / "x.txt").read_text().count("hello"), 50)
        self.assertIn("nothing to report", d.digest([r]))


if __name__ == "__main__":
    unittest.main()
