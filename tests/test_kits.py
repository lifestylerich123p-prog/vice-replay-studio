"""Release-day kits and the mod rules (studio/kits.py, studio/lanes.py mod_problems; owner Dec 24)."""
import copy
import datetime as dt
import json
import unittest
from pathlib import Path

from studio import kits, lanes, youtube_upload

ROOT = Path(__file__).resolve().parent.parent
GOOD = dict(quote="Buy now on PC", url="https://www.rockstargames.com/VI", en="Yes, on PC", es="Sí, en PC")


class Sheets(unittest.TestCase):
    def setUp(self):
        self.doc = kits.load()

    def test_the_saved_sheets_hold_only_official_facts(self):
        for name in self.doc["sheets"]:
            for k, f in kits.facts(self.doc, name).items():
                self.assertEqual(kits.problems(f), [], f"{name} {k}")

    def test_every_short_waits_for_real_lines_and_its_titles_are_search_titles(self):
        for x in self.doc["shorts"]:
            self.assertTrue(x["needs"], x["id"])
            self.assertLessEqual(set(x["needs"]), set(kits.facts(self.doc, x["sheet"])), x["id"])
            for lang in ("en", "es"):
                self.assertIsNone(lanes.title_problem({}, x[lang]), x["id"])
                self.assertLessEqual(len(x[lang]), 60, x[lang])
                self.assertIsNone(lanes.re.search(r"\b20\d\d\b|\$|\bGB\b", x[lang]), x[lang])   # never a guessed value

    def test_a_short_stays_locked_until_its_facts_are_official(self):
        d = copy.deepcopy(self.doc)
        for f in kits.facts(d, "pc").values():
            f.update(quote=None, url=None, read_on=None, answer_en=None, answer_es=None)
        s = next(x for x in d["shorts"] if x["id"] == "pc-before-install")
        self.assertEqual(kits.waiting(d, s), ["announced", "date", "space", "stores"])
        for k in ["announced", *s["needs"]]:
            kits.fill(d, "pc", k, **GOOD, today=dt.date(2027, 3, 1))
        self.assertEqual(kits.waiting(d, s), [])
        self.assertIn("pc-before-install", kits.summary(d)[0])
        self.assertIn("not said yet", kits.sheet_text(d, "pc"))

    def test_bad_lines_are_refused(self):
        for bad in ({"url": "https://www.gamesradar.com/x"}, {"url": "https://rockstargames.com.example.test/VI"},
                    {"quote": ""}, {"es": None}):
            with self.assertRaises(ValueError):
                kits.fill(copy.deepcopy(self.doc), "pc", "price", **{**GOOD, **bad})

    def test_no_never_unlocks_the_announcement(self):
        with self.assertRaises(ValueError):
            kits.fill(copy.deepcopy(self.doc), "pc", "announced", **{**GOOD, "en": "No, only consoles"})
        for en, es in (("Yesterday Rockstar said nothing", "Sí"), ("Yes", "No, todavía no")):
            with self.assertRaises(ValueError):
                kits.fill(copy.deepcopy(self.doc), "pc", "announced", **{**GOOD, "en": en, "es": es})

    def test_an_answer_that_says_unknown_never_counts(self):
        for en, es in (("Not said yet", "Todavía no"), ("TBA", "Por confirmar"), ("unknown", "Sin fecha"), ("No date yet", "No se sabe"),
                       ("Not yet announced", "Aún no"), ("No", "No")):
            with self.assertRaises(ValueError, msg=en):
                kits.fill(copy.deepcopy(self.doc), "pc", "stores", **{**GOOD, "en": en, "es": es})
        kits.fill(copy.deepcopy(self.doc), "pc", "stores", **{**GOOD, "en": "Not on Steam at launch, only Rockstar's launcher",
                                                               "es": "No sale en Steam el primer día, solo en el launcher de Rockstar"})

    def test_filling_every_other_line_never_unlocks_a_short_before_the_announcement(self):
        d = copy.deepcopy(self.doc)
        for f in kits.facts(d, "pc").values():
            f.update(quote=None, url=None, read_on=None, answer_en=None, answer_es=None)
        for k in kits.facts(d, "pc"):
            if k != "announced":
                kits.fill(d, "pc", k, **GOOD)
        self.assertTrue(all(kits.waiting(d, x) == ["announced"] for x in d["shorts"] if x["sheet"] == "pc"))


class Mods(unittest.TestCase):
    def test_a_mods_video_links_only_to_our_own_or_official_pages(self):
        e = {"slug": "m", "short_title": "Mods on PS5 can switch off your trophies", "short_description": "See https://vicereplay.com/x/"}
        self.assertEqual(lanes.mod_problems(e, youtube_upload.with_subscribe("ok", "en")), [])
        for u in ("https://www.nexus.example/mod/1", "https://playstation.com.example.test/x"):
            self.assertTrue(lanes.mod_problems({**e, "pinned_comment": f"get it: {u}"}), u)
        for field in ({"short_pinned_comment": "nexus-example.com has it"}, {"pinned_comment_es": "en nexus-example.com/mods"},
                      {"shorts": [{"id": "b", "description": "www.nexus-example.gg"}]}):
            self.assertTrue(lanes.mod_problems({**e, **field}), field)
        self.assertEqual(lanes.mod_problems({"slug": "g", "short_title": "GTA 6 map", "pinned_comment": "https://x.example/"}), [])

    def test_mod_shops_in_the_game_are_not_blocked(self):
        for f in (ROOT / "episodes").glob("*mod*.json"):
            e = json.loads(f.read_text())
            if isinstance(e, dict):
                self.assertEqual(lanes.mod_problems(e), [], f.name)


if __name__ == "__main__":
    unittest.main()
