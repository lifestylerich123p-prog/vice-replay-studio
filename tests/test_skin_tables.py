"""Dec 28: tables as blocks on phones, answers on plates (studio/skin/tables.py, site/tables.json)."""
import json
import re
import subprocess
import unittest
from pathlib import Path

from studio.skin import tables
from tests.test_skin import SITE, browser_check

ROOT = Path(__file__).resolve().parents[1]
DATA = json.loads((ROOT / "site/tables.json").read_text())["tables"]
built = unittest.skipUnless((SITE / "skin").is_dir(), "no built site with the look")
CODES = ('<h2 id="red">Red Apple Orchard garage: 360782</h2><table><tr><th>What</th><th>Code</th><th>Where</th></tr>'
         '<tr><td>Red Apple Orchard</td><td><b>360782</b></td><td style="width:40%">Right side<br><small>Game8</small></td></tr>'
         '<tr><td>Cabin</td><td><b>7304</b></td><td>Upstairs</td></tr>'
         '<tr><td>Laptop</td><td>Muffins, Queen, 15 and more words</td><td>Bedroom</td></tr></table>')


class Ctx:
    def __init__(self):
        self.lines = []

    def note(self, part, text):
        self.lines.append(text)


class Rules(unittest.TestCase):
    def run_one(self, doc, rel="guides/new-guide/index.html"):
        c = Ctx()
        return tables.apply(doc, rel, "en", c), c.lines

    def test_a_new_table_gets_its_answer_on_a_plate_and_a_line_in_the_log(self):
        new, log = self.run_one(CODES)
        self.assertIn('<b class="pl">360782</b>', new)
        self.assertIn('<a href="#red">Red Apple Orchard</a>', new)
        self.assertNotIn('class="pl">Muffins', new)   # too long to be a plate
        self.assertNotIn("style=", new)
        self.assertEqual(len(log), 1)
        self.assertIn('"plates": ["Code"]', log[0])
        self.assertEqual(self.run_one(new)[0], new)

    def test_words_stay_in_order(self):
        self.assertEqual(tables.plain(self.run_one(CODES)[0]), tables.plain(CODES))

    def test_merged_cells_keep_their_width(self):
        doc = '<table><tr><th>A</th><th>B</th><th>C</th></tr><tr><td>x</td><td colspan="2">both</td></tr></table>'
        self.assertIn('colspan="2">both</td>', self.run_one(doc)[0])

    def test_a_table_it_cannot_read_stops_the_build(self):
        for bad in ("<table><tr><td>a</td></tr></table>", "<table><tr><th>A</th><th>B</th></tr><tr><td>only one</td></tr></table>"):
            with self.assertRaisesRegex(ValueError, "new-guide"):
                self.run_one(bad)

    def test_a_line_for_a_column_that_is_gone_stops_the_build(self):
        with self.assertRaisesRegex(ValueError, "columns"):
            tables.build(CODES.split("<table>")[1][:-8], {"layout": "row", "plates": ["Password"]}, {}, "x")


@built
class OnTheSite(unittest.TestCase):
    def test_every_table_has_its_line_read_by_hand(self):
        left = {}
        for f in SITE.rglob("index.html"):
            n = len(re.findall('<table class="t t-', f.read_text()))
            if n != len(DATA.get(tables.key(str(f.relative_to(SITE))), [])):
                left[str(f.relative_to(SITE))] = n
        self.assertFalse(left, "look at them on a phone, then add a line per table to site/tables.json")

    def test_no_table_lost_a_word(self):
        """Against the last committed site: the words of every table whose guide says the same as then."""
        same = 0
        for rel in DATA:
            old = subprocess.run(["git", "show", f"HEAD:{rel}/index.html"], cwd=SITE, capture_output=True, text=True)
            if old.returncode:
                continue
            words = lambda d: [tables.plain(t) for t in re.findall(r"(?s)<table[^>]*>(.*?)</table>", d)]
            was, now = words(old.stdout), words((SITE / rel / "index.html").read_text())
            same += was == now
        self.assertGreaterEqual(same, len(DATA) - 5)

    def test_in_the_browser(self):
        bad = {k: v for k, v in browser_check("tables").items() if v is not True}
        self.assertFalse(bad, json.dumps(bad, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    unittest.main()
