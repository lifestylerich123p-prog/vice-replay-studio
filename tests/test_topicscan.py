"""Dec 23 (upgrade scan TOPIC-1 + TOPIC-3): studio.topicscan coverage is per language, and a comment-insights file is
counted once (on its own date, questions only) instead of adding a 'day' on every run."""
import json
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from studio import topicscan as t

ES = frozenset({"es"})


class LanguageAwareCoverage(unittest.TestCase):
    def test_spanish_text_covers_only_spanish(self):
        texts = [("gta6 meditar lugares es lugares para meditar en gta 6", ES)]
        self.assertFalse(t.covered("meditar", texts, ["en"]))      # 'meditate' EN was hidden by the ES-only Short
        self.assertTrue(t.covered("meditar", texts, ["es"]))
        self.assertFalse(t.covered("meditar", texts, ["en", "es"]))  # seen in both: open until both have an answer
        self.assertTrue(t.covered("meditar", texts))                 # no language recorded: any text, as before

    def test_plain_strings_count_for_both_languages(self):
        self.assertTrue(t.covered("shoe store", ["gta6 shoe store where"], ["en"]))
        self.assertTrue(t.covered("shoe store", ["gta6 shoe store where"], ["es"]))

    def test_known_text_tags_languages(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            (root / "episodes").mkdir()
            (root / "site" / "guides").mkdir(parents=True)
            (root / "episodes" / "gta6-meditar-lugares-es.json").write_text(json.dumps(
                {"es_only": True, "title": "Lugares para meditar", "short_title": "GTA 6 meditation spots"}))
            (root / "episodes" / "gta6-shoe-store-where.json").write_text(json.dumps(
                {"title": "GTA 6 shoe store", "short_es": {"title": "Tienda de zapatos"}}))
            (root / "site" / "guides" / "mapa-gta-6.json").write_text(json.dumps({"lang": "es", "title": "Mapa", "h1": "Mapa"}))
            with mock.patch.object(t, "ROOT", root):
                texts = t.known_text()
        by = {txt.split()[0] + " " + txt.split()[1]: langs for txt, langs in texts}
        self.assertEqual(by["gta6 meditar"], ES)
        self.assertEqual(by["gta6 shoe"], frozenset({"en", "es"}))
        self.assertEqual(by["mapa gta"], ES)
        self.assertFalse(t.covered("meditation", texts, ["en"]))     # English words in an ES-only episode don't count


class InsightFileCountedOnce(unittest.TestCase):
    def setUp(self):
        self.d = Path(tempfile.mkdtemp())
        self.out = self.d / "topic-backlog.json"
        (self.d / "comment-insights-2026-11-30.json").write_text(json.dumps({"questions": [
            {"text": "WHO ATE MY FRIDGE?"}, {"text": "Where is the GTA 6 shoe store?"}, "¿Dónde está la tienda de máscaras?"]}))
        self.p = [mock.patch.object(t, "OUT", self.out), mock.patch.object(t, "LEARN", self.d)]
        for p in self.p:
            p.start()

    def tearDown(self):
        for p in self.p:
            p.stop()

    def test_only_questions_are_collected_with_the_file_date(self):
        found = t.collect(fetch=lambda q, lang: [], pause=0)
        comp = [f for f in found if f[2] == "competitor-comments"]
        self.assertEqual([f[0] for f in comp], ["Where is the GTA 6 shoe store?", "¿Dónde está la tienda de máscaras?"])
        self.assertEqual({f[3] for f in comp}, {"2026-11-30"})
        self.assertEqual([f[1] for f in comp], ["en", "es"])

    def test_rereading_the_same_file_adds_no_day_or_hit(self):
        found = [("Where is the GTA 6 zzz bowling alley?", "en", "competitor-comments", "2026-11-30")]
        for today in ("2026-12-01", "2026-12-02", "2026-12-03"):
            data = t.update(found, today=today, texts=[])
        topic = data["topics"]["zzz bowling alley"]
        self.assertEqual(topic["days"], ["2026-11-30"])
        self.assertEqual(topic["hits"], {"2026-11-30": 1})
        self.assertFalse(topic["recurring"])
        self.assertEqual(data["insights_counted"], ["2026-11-30"])

    def test_padded_legacy_topics_stop_being_recurring(self):
        days = [f"2026-12-{d:02d}" for d in range(1, 16)] + ["2026-11-30"]
        self.out.write_text(json.dumps({"topics": {
            "who ate my fridge": {"examples": ["WHO ATE MY FRIDGE?"], "langs": ["en"], "sources": ["competitor-comments"],
                                  "days": days, "hits": {d: 1 for d in days}, "recurring": True},
            "shoe store bowling": {"examples": ["x"], "langs": ["en"], "sources": ["competitor-comments", "youtube-suggest"],
                                   "days": days[:2], "hits": {}, "recurring": True}}}))
        data = t.update([], today="2026-12-23", texts=[])
        self.assertFalse(data["topics"]["who ate my fridge"]["recurring"])   # one file, re-read 16 times
        self.assertTrue(data["topics"]["shoe store bowling"]["recurring"])   # 2 sources: still recurring

    def test_suggestions_still_count_per_day(self):
        found = [("gta 6 where is the zzz bowling alley", "en", "youtube-suggest")]
        t.update(found, today="2026-12-01", texts=[])
        data = t.update(found, today="2026-12-02", texts=[])
        topic = next(v for k, v in data["topics"].items() if "bowling" in k)
        self.assertEqual(topic["days"], ["2026-12-01", "2026-12-02"])
        self.assertTrue(topic["recurring"])


if __name__ == "__main__":
    unittest.main()
