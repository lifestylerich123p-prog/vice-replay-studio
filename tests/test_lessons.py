"""The lessons registry must stay enforced (owner Nov 29: every verified lesson improves future decisions)."""
import json
import unittest
from pathlib import Path

from studio import lessons

AREAS = lessons.AREAS


class Registry(unittest.TestCase):
    def test_every_lesson_is_complete_and_its_check_still_exists(self):
        d = lessons.load()
        ids = [x["id"] for x in d["lessons"]]
        self.assertEqual(len(ids), len(set(ids)))
        for x in d["lessons"]:
            for f in ("what_happened", "expected", "evidence", "correction", "measurement"):
                self.assertTrue(x[f].strip(), (x["id"], f))
            self.assertIn(x["root_cause"]["status"], ("confirmed", "suspected"))
            self.assertTrue(set(x["areas"]) <= AREAS, x["id"])
            self.assertIn(x["status"], ("fixed", "open", "monitoring"))
            self.assertIn(x["prevention"]["kind"], ("test", "code", "gate", "process"))
        missing = [(i, why) for i, ok, why in lessons.check(d) if ok is False]
        self.assertEqual(missing, [], "a lesson's prevention check disappeared")

    def test_add_refuses_an_unknown_area(self):
        before = lessons.REG.read_text()
        args = ["add", "--id", "L-test-area", "--areas", "publishing,instagram"]
        for f in ("title", "what", "expected", "evidence", "cause", "correction", "prevention-ref", "measure"):
            args += ["--" + f, "x"]
        self.assertEqual(lessons.main(args + ["--prevention-kind", "test"]), 1)
        self.assertEqual(lessons.REG.read_text(), before)

    def test_a_repeat_reopens_the_lesson(self):
        import tempfile
        tmp = Path(tempfile.mkdtemp()) / "lessons.json"
        tmp.write_text(json.dumps({"lessons": [dict(lessons.load()["lessons"][0])]}))
        old = lessons.REG
        try:
            lessons.REG = tmp
            lessons.main(["repeat", lessons.load()["lessons"][0]["id"], "--evidence", "synthetic"])
            x = lessons.load()["lessons"][0]
            self.assertEqual(x["status"], "open")
            self.assertEqual(x["repeats"][-1]["evidence"], "synthetic")
        finally:
            lessons.REG = old


if __name__ == "__main__":
    unittest.main()
