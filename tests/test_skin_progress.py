"""Dec 28: the progress pages in the new look (studio/skin/progress.py): the same blocks, ids and scripts as before in new
places, one window per spot that counts, a full list that works without script. What a visitor saved is only ever read by
vr-progress.js and vr-passport.js: the script of the look opens no storage."""
import html
import json
import re
import subprocess
import unittest
from pathlib import Path

from studio import skin
from studio.skin import progress
from tests.test_skin import SITE, browser_check
from tests.test_skin_home import links, plain

ROOT = Path(__file__).resolve().parents[1]
ON = json.loads(skin.CONFIG.read_text())["parts"]
built = unittest.skipUnless((SITE / "skin").is_dir() and ON["progress"], "no built site with the progress part")
PAGES = (("progress/index.html", "en"), ("es/progreso/index.html", "es"))
OPEN = lambda doc: json.loads(re.search(r'(?s)id="vr-me-data">(.*?)</script>', doc)[1])


class Drawing(unittest.TestCase):
    def city(self, counts):
        cats = [(c, [{"id": f"{c}{i}"} for i in range(n)]) for c, n in counts.items()]
        return progress.skyline(cats, "x")

    def test_one_window_per_spot_also_when_the_lists_grow(self):
        for counts in ({"wild": 10, "eggs": 15, "cars": 20, "mods": 7, "shops": 6}, {"wild": 1, "eggs": 48, "cars": 61, "mods": 11, "shops": 9, "new": 23}):
            got = self.city(counts)
            for c, n in counts.items():
                g = re.search(rf'<g class="bg" data-c="{c}">.*?<g class="wn">(.*?)</g>', got)[1]
                self.assertEqual(g.count("<rect"), n)
            wide = int(re.search(r'viewBox="0 0 (\d+)', got)[1])
            xs = [float(x) for x in re.findall(r'<rect x="([\d.]+)"', got)]
            self.assertTrue(0 < min(xs) and max(xs) + 16 < wide, "inside the picture")
            self.assertGreater(min(float(y) for y in re.findall(r'<rect x="[\d.]+" y="([\d.-]+)"', got)), 20)

    def test_places_to_know_and_empty_categories_get_no_building(self):
        data = {"cats": {"wild": "W", "places": "P", "mods": "M"}, "notrack": ["places"], "pins": [{"cat": "wild"}, {"cat": "places"}]}
        self.assertEqual([c for c, _ in progress.categories(data)], ["wild"])

    def test_the_script_of_the_look_reads_and_writes_no_saved_entry(self):
        code = (ROOT / "site/assets/skin/progress.js").read_text()
        self.assertNotRegex(code, r"localStorage|sessionStorage|indexedDB|setItem|vr-map-found|vr-track-|innerHTML")


@built
class BuiltProgress(unittest.TestCase):
    def test_windows_list_and_total_are_the_spots_that_count(self):
        for rel, lang in PAGES:
            doc = (SITE / rel).read_text()
            data = OPEN(doc)
            ids = [p["id"] for p in data["pins"] if p["cat"] not in data["notrack"]]
            self.assertEqual(len(re.findall(r"<rect ", re.search(r'(?s)<svg class="city".*?</svg>', doc)[0])), len(ids), rel)
            every = re.search(r'(?s)<details class="sec every".*?</details>', doc)[0]
            self.assertEqual(sorted(re.findall(r'data-id="([^"]+)"', every)), sorted(ids), rel)
            self.assertEqual(sorted(re.findall(rf'href="{data["map"]}#([^"]+)"', every)), sorted(ids), rel)
            self.assertIn(progress.T[lang]["all"].format(n=len(ids)), every)
            self.assertIn(f"– / {len(ids)}</span>", doc)

    def test_every_row_of_the_full_list_marks_the_spot_it_names(self):
        for rel, _ in PAGES:
            doc = (SITE / rel).read_text()
            data = OPEN(doc)
            pins = {html.escape(p["t"], quote=False): p for p in data["pins"] if p["cat"] not in data["notrack"]}
            every = re.search(r'(?s)<details class="sec every".*?</details>', doc)[0]
            rows = re.findall(r'<li><a href="[^"]*#([^"]+)"><i class="key">(\d+)</i>(.*?)</a><button [^>]*data-id="([^"]+)"', every)
            self.assertEqual(len(rows), len(pins), rel)
            for href, n, name, mark in rows:
                self.assertEqual((href, n, mark), (pins[name]["id"], str(pins[name]["n"]), pins[name]["id"]), name)

    def test_no_id_twice_and_every_id_the_scripts_ask_for(self):
        code = (ROOT / "site/assets/vr-progress.js").read_text()
        for rel, _ in PAGES:
            doc = (SITE / rel).read_text()
            ids = re.findall(r'\sid="([^"]+)"', re.sub(r"(?s)<script.*?</script>", "", doc))
            self.assertEqual(len(ids), len(set(ids)), rel)
            made = set(re.findall(r'\.id = "([^"]+)"', code)) | {"vr-me-data"}
            for want in set(re.findall(r'\$\("(vrme-[a-z-]+)"\)', code)) - made:
                self.assertIn(want, ids, rel)
            for anchor in ("vrme-veh", "vrme-tracker"):   # other pages link to them
                self.assertIn(anchor, ids)

    def test_every_word_and_link_of_the_live_page_is_there(self):
        for rel, _ in PAGES:
            r = subprocess.run(["git", "-C", str(SITE), "show", f"HEAD:{rel}"], capture_output=True, text=True)
            if r.returncode or "<!--SKIN-->" in r.stdout:
                continue
            now = (SITE / rel).read_text()
            for what in (r"<title>.*?</title>", r'<meta name="description" content="[^"]*"', r'(?s)id="vr-me-data">.*?</script>'):
                self.assertEqual(re.findall(what, now), re.findall(what, r.stdout), rel)
            self.assertFalse(links(r.stdout) - links(now), rel)
            self.assertFalse(plain(r.stdout) - plain(now), rel)

    def test_marks_are_hidden_until_the_script_runs(self):
        css = (ROOT / "site/assets/skin/progress.css").read_text()
        self.assertIn("#vr-me:not(.vrme-on) :is(.vrme-js,.keys .vrme-mark){display:none}", css)
        for rel, _ in PAGES:
            doc = (SITE / rel).read_text()
            self.assertGreater(doc.index('class="keys"'), doc.index('id="vr-me"'), rel)
            self.assertEqual(len(re.findall(r'<script src="/skin/progress-[0-9a-f]{8}\.js" defer></script>', doc)), 1, rel)


@unittest.skipUnless(ON["progress"], "the progress part is off")
class InTheBrowser(unittest.TestCase):
    def test_old_progress_marks_backup_share_and_every_width(self):
        bad = {k: v for k, v in browser_check("progress").items() if v is not True}
        self.assertFalse(bad, json.dumps(bad, indent=1))


if __name__ == "__main__":
    unittest.main()
