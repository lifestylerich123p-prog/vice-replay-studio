import json
import tempfile
import unittest
from pathlib import Path

from studio import scriptsheet as s


def episode():
    return {"title": "Long title", "short_meta": {"title": "GTA 6 door code"}, "short_es": {"title": "Código en GTA 6"},
            "short": [{"text": "The code is 1010. ", "text_es": "El código es 1010.", "headline": "CODE", "headline_es": "CÓDIGO",
                       "chart": {"type": "kinetic", "lines": ["DOOR", "1010"], "bg": "photo:x.jpg", "seed": 4},
                       "chart_es": {"type": "kinetic", "lines": ["PUERTA", "1010"], "locale": "es"}}]}


class Sheet(unittest.TestCase):
    def setUp(self):
        t = tempfile.TemporaryDirectory()
        self.addCleanup(t.cleanup)
        self.root = Path(t.name)
        (self.root / "episodes").mkdir()
        (self.root / "content/learn").mkdir(parents=True)
        self.write(episode())
        self.queue([{"slug": "a", "item": "short", "en": ["2027-01-10", "8:00 AM"], "es": ["2027-01-11", "7:00 PM"]},
                    {"slug": "gone", "item": "short", "en": ["2027-01-10", "6:00 PM"]}])

    def write(self, ep, slug="a"):
        (self.root / f"episodes/{slug}.json").write_text(json.dumps(ep), encoding="utf-8")

    def queue(self, items):
        (self.root / "content/learn/approved_queue.json").write_text(json.dumps({"items": items}), encoding="utf-8")

    def get(self, start="2027-01-10", end="2027-01-12"):
        return s.collect(start, end, root=self.root)

    def test_each_language_shows_only_its_own_words(self):
        r = self.get()
        en, es = r["en"][0][2], r["es"][0][2]
        self.assertIn("GTA 6 door code", en)
        self.assertIn("[screen: CODE | DOOR | 1010]", en)
        self.assertIn("[screen: CÓDIGO | PUERTA | 1010]", es)
        self.assertNotIn("PUERTA", en)
        self.assertNotIn("DOOR", es)
        self.assertNotIn("photo:", en)

    def test_only_the_asked_days(self):
        self.assertEqual([len(v) for v in self.get("2027-01-10", "2027-01-10").values()], [1, 0])

    def test_a_reviewed_script_comes_back_only_when_its_words_change(self):
        s.mark([x for rows in self.get().values() for x in rows], "2026-12-28", root=self.root)
        self.assertEqual([len(v) for v in self.get().values()], [0, 0])
        self.queue([{"slug": "a", "item": "short", "en": ["2027-01-12", "6:00 PM"]}])
        self.assertEqual(self.get()["en"], [], "another slot is not a new script")
        ep = episode()
        ep["short"][0]["text"] = "The code is 2020."
        self.write(ep)
        self.assertEqual(len(self.get()["en"]), 1)

    def test_a_changed_card_or_title_is_a_new_script(self):
        before = s.fingerprint(self.get()["en"][0][2])
        for change in (lambda e: e["short"][0]["chart"].update(lines=["DOOR", "2020"]),
                       lambda e: e["short_meta"].update(title="GTA 6 garage code")):
            ep = episode()
            change(ep)
            self.write(ep)
            self.assertNotEqual(s.fingerprint(self.get()["en"][0][2]), before)

    def test_a_language_without_words_is_left_out(self):
        ep = episode()
        del ep["short"][0]["text_es"]
        self.write(ep)
        self.assertEqual(self.get()["es"], [])

    def test_same_day_is_in_clock_order(self):
        self.write(episode(), "b")
        self.queue([{"slug": "a", "item": "short", "en": ["2027-01-10", "6:00 PM"]},
                    {"slug": "b", "item": "short", "en": ["2027-01-10", "12:00 PM"]}])
        self.assertEqual([r[0] for r in self.get()["en"]], ["b:short:en", "a:short:en"])

    def test_the_checks_fit_the_saved_run(self):
        self.assertTrue(1 <= len(s.CHECKS) <= 12)
        self.assertNotIn("content/learn/approved_queue.json", s.MEMORY)


if __name__ == "__main__":
    unittest.main()
