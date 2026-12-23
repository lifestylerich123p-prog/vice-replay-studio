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


class PcCoverage(unittest.TestCase):
    """Dec 23 (owner: track GTA 6 on PC, decision pc-coverage-dec23): PC how-to questions are collected; piracy, port,
    emulator, scam-launcher and "no console / free" intents never are; in-game words stay allowed."""

    def test_pc_seeds_and_spanish_jugar_question(self):
        self.assertIn("how to play gta 6 on pc", t.SEEDS["en"])
        # Dec 23 review: seeds start with a question word, since collect() keeps only QUESTION matches
        self.assertIn("how to remote play gta 6", t.SEEDS["en"])
        self.assertIn("can you remote play gta 6", t.SEEDS["en"])
        self.assertNotIn("gta 6 remote play", t.SEEDS["en"])
        for seed in ("how to play gta 6 on pc", "how to remote play gta 6", "can you remote play gta 6",
                     "como jugar gta 6 en pc"):  # every completion starts with the seed, so it keeps the question word
            self.assertTrue(t.QUESTION.search(seed + " con xbox"), seed)
        self.assertIn("como jugar gta 6 en pc", t.SEEDS["es"])
        for q in ("como jugar gta 6 en pc con xbox", "cómo jugar gta 6 en pc"):
            self.assertTrue(t.QUESTION.search(q), q)

    def test_piracy_port_and_no_console_intents_are_skipped(self):
        for q in ("gta 6 how to install vodka", "how to play gta 6 on pc port", "gta 6 pc ports tracker", "gta 6 emulator",
                  "como jugar gta 6 en pc emulador", "gta 6 recomp pc", "how to crack gta 6", "gta 6 pc crack",
                  "is gta 6 cracked", "gta 6 crack", "gta 6 pc torrent", "gta 6 repack", "gta 6 fitgirl",
                  "gta 6 cyber leek", "gta 6 cyberleek", "gta 6 pivigames", "gta 6 apk", "gta 6 para pc apk",
                  "how to play gta 6 on pc without console", "how to play gta 6 on pc without a console",
                  "como jugar gta 6 sin consola", "como jugar gta 6 en pc sin ps5", "como jugar gta 6 sin la xbox",
                  "how to play gta 6 on pc for free", "is gta 6 free on pc", "como jugar gta 6 en pc gratis",
                  "gta 6 gratis para pc", "gta 6 pc requirements prediction", "gta 6 americas launcher",
                  "gta 6 remote play veyra", "gta 6 remote play vera", "como jugar gta 6 con vieyra", "gta 6 mapcity",
                  # Dec 23 review: each phrase the reviewer listed
                  "how to install gta 6 on pc", "gta 6 pc install", "gta 6 como instalar en pc", "instalar gta 6 pc",
                  "how to play gta 6 on pc without ps5", "how to play gta 6 on pc without xbox",
                  "how to play gta 6 without a playstation", "how to play gta 6 on pc without your console",
                  "como jugar gta 6 en pc cyberlink", "como jugar gta 6 en pc sin capturadora",
                  "how to get gta 6 for free on xbox", "how do you get gta 6 for free on ps5",
                  "how to play gta 6 free", "como tener gta 6 gratis", "como conseguir gta 6 gratis", "gta 6 gratis",
                  "gta 6 for free", "gta 6 pc crackeado", "como crackear gta 6", "como emular gta 6",
                  "gta 6 emulación pc", "gta 6 emular", "gta 6 remote play chiaki", "gta 6 pengvin", "gta 6 larp pc"):
            self.assertTrue(t.SKIP.search(q), q)

    def test_in_game_words_stay_allowed(self):
        # no bare free / key / gratis; Port Gellhorn is a place; cracking a vault or safe is a heist step
        for q in ("gta 6 where is the free garage", "gta 6 free car location", "gta 6 where is the key",
                  "gta 6 key location", "gta 6 where is port gellhorn", "gta 6 how to crack the vault",
                  "gta 6 how to crack the safe", "gta 6 how to crack lucia", "gta 6 como conseguir recompensa",
                  "gta 6 donde estan las recompensas", "gta 6 how to get several cars", "gta 6 donde esta el npc",
                  "how to play gta 6 on pc with xbox", "como jugar gta 6 en pc con xbox", "gta 6 remote play pc",
                  # Dec 23 review: in-game words and controls that must stay visible
                  "gta 6 how to install", "gta 6 ps5 ssd install", "gta 6 how to install mods", "gta 6 free roam",
                  "how to play gta 6 free roam", "gta 6 how to get free roam", "gta 6 how to go free roam",
                  "gta 6 como conseguir dinero gratis", "gta 6 dinero gratis", "gta 6 where is the npc",
                  "gta 6 how to talk to npc", "gta 6 npc locations", "gta 6 how to play on steam deck",
                  "gta 6 how to crack the safe in the heist", "gta 6 port gellhorn location",
                  "gta 6 where is port gellhorn gas station", "gta 6 safe key location", "gta 6 car key location"):
            self.assertFalse(t.SKIP.search(q), q)

    def test_get_it_for_free_is_held_by_never_promote(self):
        # the reviewer's one phrase SKIP lets through: its topic is marked never_promote in the backlog instead
        self.assertFalse(t.SKIP.search("gta 6 how to get it for free"))
        self.assertEqual(t.core("gta 6 how to get it for free"), "it free")

    def test_gta6_is_generic_and_pc_is_kept(self):
        self.assertEqual(t.core("how to play gta6 on pc"), "play pc")
        self.assertEqual(t.core("how to play gta 6 on pc"), "play pc")

    def test_pc_matches_whole_words_only(self):
        npc = [("gta6 npc reactions how npcs react", frozenset({"en"}))]
        self.assertFalse(t.covered("play pc", npc + [("gta6 remote play phone", frozenset({"en"}))], ["en"]))
        self.assertFalse(t.covered("pc", npc, ["en"]))
        self.assertFalse(t.covered("pcs", npc, ["en"]))
        self.assertTrue(t.covered("play pc", [("gta6 pc remote play how to play gta 6 on pc", frozenset({"en"}))], ["en"]))
        self.assertTrue(t.covered("pc", ["gta 6 pc release date"], ["en"]))
        # before Dec 23 "pc" dropped out as a 2-letter word and any text with "play" covered "how to play gta 6 on pc"
        self.assertFalse(t.covered("play pc", ["gta6 remote play phone how to play gta 6 on your phone"], ["en"]))
        self.assertTrue(t.covered("jugar pc", [("donde se puede jugar gta 6 ps4, xbox one, pc y nube", ES)], ["es"]))

    def test_skipped_phrases_never_reach_the_backlog(self):
        with tempfile.TemporaryDirectory() as d, mock.patch.object(t, "OUT", Path(d) / "topic-backlog.json"):
            data = t.update([("gta 6 how to install vodka", "en", "youtube-suggest"),
                             ("how to play gta 6 on pc without console", "en", "youtube-suggest"),
                             ("como jugar gta 6 en pc con xbox", "es", "youtube-suggest")], today="2026-12-23", texts=[])
        self.assertEqual(list(data["topics"]), ["jugar pc xbox"])


class NeverPromote(unittest.TestCase):
    def test_marked_topics_are_kept_but_never_listed(self):
        with tempfile.TemporaryDirectory() as d:
            out = Path(d) / "topic-backlog.json"
            out.write_text(json.dumps({"topics": {
                "free ps5": {"examples": ["how do you get gta 6 for free on ps5"], "langs": ["en"],
                             "sources": ["youtube-suggest"], "days": ["2026-12-01", "2026-12-07"], "hits": {},
                             "recurring": True, "never_promote": "scam intent"},
                "it free": {"examples": ["gta 6 how to get it for free"], "langs": ["en"],
                            "sources": ["youtube-suggest"], "days": ["2026-12-01"], "hits": {},
                            "never_promote": "scam intent"},
                "zzz bowling alley": {"examples": ["gta 6 where is the zzz bowling alley"], "langs": ["en"],
                                      "sources": ["youtube-suggest"], "days": ["2026-12-01"], "hits": {}}}}))
            found = [("how do you get gta 6 for free on ps5", "en", "youtube-suggest"),   # SKIPped since Dec 23 review
                     ("gta 6 how to get it for free", "en", "youtube-suggest")]           # passes SKIP: never_promote
            with mock.patch.object(t, "OUT", out), mock.patch.object(t, "collect", lambda: found), \
                    mock.patch.object(t, "known_text", lambda: []), mock.patch("sys.stdout") as so:
                t.main([])
            printed = "".join(str(c.args[0]) for c in so.write.call_args_list if c.args)
            data = json.loads(out.read_text())
        self.assertEqual(data["topics"]["free ps5"]["never_promote"], "scam intent")   # stored record left as it was
        self.assertEqual(data["topics"]["free ps5"]["days"], ["2026-12-01", "2026-12-07"])  # SKIP: not counted again
        self.assertEqual(data["topics"]["it free"]["never_promote"], "scam intent")    # kept through update()
        self.assertEqual(data["topics"]["it free"]["days"], ["2026-12-01", data["updated"]])
        self.assertTrue(data["topics"]["it free"]["recurring"])
        self.assertNotIn("free ps5", printed)
        self.assertNotIn("it free", printed)
        self.assertIn("zzz bowling alley", printed)
        self.assertIn("2 marked never_promote", printed)
        self.assertFalse(t.promotable(data["topics"]["free ps5"]))
        self.assertTrue(t.promotable(data["topics"]["zzz bowling alley"]))

    def test_the_two_pc_scam_topics_are_marked_in_the_backlog(self):
        topics = json.loads((Path(t.__file__).resolve().parent.parent / "content" / "learn" / "topic-backlog.json")
                            .read_text())["topics"]
        for key in ("install vodka", "free ps5"):
            self.assertTrue(topics[key].get("never_promote"), key)


if __name__ == "__main__":
    unittest.main()
