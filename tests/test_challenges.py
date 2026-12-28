"""Dec 28: the 80 challenges with boxes to tick (studio/challenges.py + site/assets/vr-challenges.*): the list without a
browser, then tools/challenges_check.js on the built site (skips without node, Playwright or a site with the list)."""
import copy
import json
import os
import re
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

from studio import challenges as C, sitelinks

ROOT = Path(__file__).resolve().parents[1]
SITE = Path(os.environ.get("VICEREPLAY_SITE") or ROOT.parent / "vicereplay-site")
JS = (ROOT / "site/assets/vr-challenges.js").read_text()
CSS = (ROOT / "site/assets/vr-challenges.css").read_text()


class TheList(unittest.TestCase):
    def test_all_eighty_in_both_languages_without_scripts(self):
        d = C.data()
        ids = [i["id"] for i in d["items"]]
        for lang in ("en", "es"):
            doc = C.table(lang)
            self.assertEqual(sorted(re.findall(r'<li id="challenge-([^"]+)"', doc)), sorted(ids))
            for c in d["categories"]:
                self.assertIn(f'<a href="#ch-{c["id"]}">', doc)
                self.assertIn(f'<h3 id="ch-{c["id"]}"', doc)
            plain = C.table(lang, on=False)
            self.assertNotIn("<button", plain)      # nothing dead when the boxes are off
            self.assertNotIn("<script", plain)
            self.assertNotIn("<input", doc)         # the script adds the boxes, so none is dead without it

    def test_ids_are_never_dropped_or_renamed(self):
        """People's ticks are saved under these ids: once published, an id stays."""
        kept = json.loads((ROOT / "site/challenge-ids.json").read_text())["ids"]
        self.assertEqual(sorted(i["id"] for i in C.data()["items"]), sorted(kept))

    def test_a_mistake_in_the_data_stops_the_build(self):
        good = C.data()
        def missing(d): d["items"].pop()
        def doubled(d): d["items"][1]["id"] = d["items"][0]["id"]
        def bad_id(d): d["items"][0]["id"] = "Not An Id"
        def uneven(d): d["items"][0]["cat"] = d["items"][-1]["cat"]
        def no_rule(d): d["items"][0]["es"] = ""
        for wrong in (missing, doubled, bad_id, uneven, no_rule):
            d = copy.deepcopy(good)
            wrong(d)
            with tempfile.TemporaryDirectory() as t:
                f = Path(t) / "c.json"
                f.write_text(json.dumps(d))
                with self.assertRaises(ValueError, msg=wrong.__name__):
                    C.data(f)

    def test_the_cheats_come_from_the_checked_list(self):
        for c in C.data()["categories"]:
            got = C.rewards(c["en"])
            self.assertEqual([n for n, _, _ in got], [5, 10], c["en"])
        self.assertEqual(C.rewards("Sports", []), [])

    def test_text_is_escaped(self):
        d = copy.deepcopy(C.data())
        d["items"][0].update(name="<img src=x>", en="a & b <i>", note_en="</li><script>")
        doc = C.table("en", d)
        self.assertNotIn("<img", doc)
        self.assertNotIn("</li><script>", doc)


class TheBoxes(unittest.TestCase):
    def test_words(self):
        self.assertEqual(set(C.T["en"]), set(C.T["es"]))
        self.assertEqual({w for w in re.findall(r"\bT\.(\w+)", JS)} - set(C.JS_WORDS), set())
        self.assertNotRegex(json.dumps(C.T["es"], ensure_ascii=False), r"\b(coche|vosotros|pulsa|retos?)\b")   # the page says "desafíos"

    def test_only_a_fixed_name_leaves_and_nothing_else(self):
        self.assertEqual(re.findall(r'"/e/([a-z]+)/"', JS), ["challenges"])
        self.assertIn("challenges", sitelinks.EVENTS)
        self.assertNotRegex(JS, r"\b(fetch|XMLHttpRequest|sendBeacon|innerHTML|eval)\b")
        self.assertIn('localStorage.getItem("vr-no-count")', JS)
        self.assertEqual(re.findall(r"localStorage\.setItem\((\w+)", JS), ["KEY"])
        for s in (JS, CSS, C.table("en"), C.table("es")):
            self.assertNotRegex(s, r"https?://")
            self.assertNotRegex(s, r"\son\w+=")

    def test_both_privacy_pages_name_what_is_saved(self):
        src = (ROOT / "tools/site_guides.py").read_text()
        self.assertRegex(src, r"<b>Challenge list:</b>[^\n]*only in this browser")
        self.assertRegex(src, r"<b>Lista de desafíos:</b>[^\n]*solo en este navegador")

    def test_the_backup_carries_the_ticks(self):
        dash = (ROOT / "site/assets/vr-progress.js").read_text()
        self.assertIn("challenges: Object.keys(now(CHAL, {}))", dash)   # now(): also what this browser refused to save
        self.assertIn("var ticks = now(CHAL, {})", dash)
        self.assertIn('.replace("{c}", out.challenges.length)', dash)   # both messages count them
        self.assertIn('.replace("{c}", fresh)', dash)
        self.assertIn("Array.isArray(d.challenges)", dash)

    def test_switch_off_takes_the_files_away(self):
        with tempfile.TemporaryDirectory() as t:
            self.assertTrue(C.install(t, True))
            self.assertEqual(sorted(p.name for p in (Path(t) / "js").iterdir()), sorted(C.ASSETS))
            self.assertFalse(C.install(t, False))
            self.assertEqual(list((Path(t) / "js").iterdir()), [])


@unittest.skipUnless(shutil.which("node"), "node not installed")
class InTheBrowser(unittest.TestCase):
    def test_goals(self):
        code = ("const m=require(process.argv[1]),g={50:1,70:1,80:1};"
                "console.log(JSON.stringify([0,49,50,69,79,80].map(n=>m.goal(n,g))))")
        r = subprocess.run(["node", "-e", code, str(ROOT / "site/assets/vr-challenges.js")], capture_output=True, text=True, timeout=60)
        self.assertEqual(json.loads(r.stdout), [{"m": 50, "at": 50}, {"m": 1, "at": 50}, {"m": 20, "at": 70}, {"m": 1, "at": 70}, {"m": 1, "at": 80}, None])

    @unittest.skipUnless((SITE / "js/vr-challenges.js").exists(), "no built site with the list")
    def test_ticking_saving_views_and_backup(self):
        r = subprocess.run(["node", str(ROOT / "tools/challenges_check.js"), str(SITE)], capture_output=True, text=True, timeout=240, cwd=str(ROOT))
        if "Cannot find module 'playwright'" in r.stderr:
            self.skipTest("playwright/chromium not available: " + r.stderr[:200])
        res = json.loads(r.stdout.strip().splitlines()[-1])
        self.assertGreaterEqual(len(res), 14)
        self.assertEqual({k: v for k, v in res.items() if v is not True}, {})


if __name__ == "__main__":
    unittest.main()
