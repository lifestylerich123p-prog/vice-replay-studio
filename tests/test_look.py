"""Dec 28: the shared press and focus look (studio/look.py), its switches, and the font stand-ins in /fonts/fonts.css."""
import json
import os
import re
import tempfile
import unittest
from pathlib import Path

from studio import csp, look, skin

ROOT = Path(__file__).resolve().parent.parent
SITE = Path(os.environ.get("VICEREPLAY_SITE") or ROOT.parent / "vicereplay-site")
PAGE = '<html><head><meta charset="utf-8"></head><body><a class="brand" href="/">V</a></body></html>'


def pages(site):
    for f in sorted(site.rglob("*.html")):
        rel = f.relative_to(site).as_posix()
        if not re.match(r"(?:e|v|r|offline|\.git)/", rel) and 'http-equiv="refresh"' not in (doc := f.read_text(encoding="utf-8")):
            yield rel, doc


class Look(unittest.TestCase):
    def install(self, tmp, **config):
        c = Path(tmp) / "look.json"
        c.write_text(json.dumps(config))
        return look.install(Path(tmp) / "site", c)

    def test_on_twice_and_off_again(self):
        with tempfile.TemporaryDirectory() as tmp:
            site = Path(tmp) / "site"
            docs = {"index.html": PAGE, "v/x/index.html": PAGE, "e/x/index.html": PAGE, "offline/index.html": PAGE,
                    "map/index.html": PAGE.replace("</head>", '<meta http-equiv="refresh" content="0; url=/"></head>')}
            for name, doc in docs.items():
                (site / name).parent.mkdir(parents=True, exist_ok=True)
                (site / name).write_text(doc)
            read = lambda: {n: (site / n).read_text() for n in docs}
            self.assertEqual(self.install(tmp, enabled=True), 1)
            on = read()
            self.assertEqual({n for n in docs if on[n] != docs[n]}, {"index.html"})
            self.assertNotIn("view-transition", on["index.html"])
            self.install(tmp, enabled=True)
            self.assertEqual(read(), on)
            self.install(tmp, enabled=True, page_fade=True)
            self.assertIn("@view-transition{navigation:auto}", read()["index.html"])
            self.assertEqual(self.install(tmp, enabled=False, page_fade=True), 0)
            self.assertEqual(read(), docs)

    def test_a_missing_or_broken_switch_file_means_off(self):
        self.assertFalse(look.enabled("/nope.json"))

    def test_the_fade_is_off_for_reduced_motion_and_short(self):
        self.assertIn("@media (prefers-reduced-motion:no-preference){@view-transition{navigation:auto}}", look.FADE)
        self.assertEqual(look.FADE.count("@view-transition"), 1)
        self.assertEqual(set(re.findall(r"duration:([\d.]+)s", look.FADE)), {".2"})

    def test_the_press_look_moves_nothing(self):
        self.assertIsNone(re.search(r"transform|margin|padding|border|animation|transition|width:|height:", look.PRESS))


class Fonts(unittest.TestCase):
    css = (ROOT / "site/assets/fonts/fonts.css").read_text()

    def test_each_weight_has_a_local_stand_in(self):
        faces = re.findall(r"@font-face\{([^}]*)\}", self.css)
        real = {(re.search(r"family:'([^']+)'", f)[1], re.search(r"weight:(\d+)", f)[1]) for f in faces if "url(" in f}
        local = {(re.search(r"family:'([^']+)'", f)[1], re.search(r"weight:(\d+)", f)[1]): f for f in faces if "url(" not in f}
        self.assertEqual(set(local), {(f"{n} Fallback", w) for n, w in real})
        for f in local.values():
            self.assertRegex(f, r'src:local\("')
            for k in ("size-adjust", "ascent-override", "descent-override", "line-gap-override"):
                self.assertRegex(f, k + r":[\d.]+%")

    def test_line_metrics_come_from_the_real_fonts(self):
        import struct
        for name, family in (("Anton", "Anton"), ("Montserrat", "Montserrat")):
            b = (ROOT / f"assets/fonts/{name}.ttf").read_bytes()
            t = {b[12 + i * 16:16 + i * 16]: struct.unpack(">I", b[20 + i * 16:24 + i * 16])[0] for i in range(struct.unpack(">H", b[4:6])[0])}
            em, (up, down, gap) = struct.unpack(">H", b[t[b"head"] + 18:t[b"head"] + 20])[0], struct.unpack(">hhh", b[t[b"hhea"] + 4:t[b"hhea"] + 10])
            self.assertEqual(gap, 0)
            for f in re.findall(rf"@font-face\{{font-family:'{family} Fallback'([^}}]*)\}}", self.css):
                v = {k: float(x) / 100 for k, x in re.findall(r"([\w-]+):([\d.]+)%", f)}
                self.assertAlmostEqual(v["ascent-override"] * v["size-adjust"], up / em, delta=.002)
                self.assertAlmostEqual(v["descent-override"] * v["size-adjust"], -down / em, delta=.002)


@unittest.skipUnless((SITE / "index.html").exists() and "vr-look" in (SITE / "index.html").read_text(), "no built site with the look")
class BuiltSite(unittest.TestCase):
    def test_every_page_has_it_once_and_the_policy_still_fits(self):
        n = 0
        for rel, doc in pages(SITE):
            n += 1
            self.assertEqual(len(look.STYLE.findall(doc)), 1, rel)
            logos = 2 if rel == "404.html" else 1   # 404 carries a header per language and shows one
            self.assertLessEqual(len(re.findall(r'<a class="brand"', doc)), logos, rel + ": the fade needs one logo link a page")
            self.assertEqual(csp.problems("/" + rel, doc), [])
        self.assertGreater(n, 100)

    def test_every_page_names_the_stand_ins_second_and_loads_todays_font_file(self):
        import hashlib
        now = f'/fonts/fonts-{hashlib.sha256((ROOT / "site/assets/fonts/fonts.css").read_bytes()).hexdigest()[:8]}.css'
        self.assertTrue((SITE / now[1:]).exists())
        self.assertTrue((SITE / "fonts/fonts.css").exists(), "saved pages still ask for the old name")
        for rel, doc in pages(SITE):
            if "<!--SKIN-->" in doc:   # the look carries these styles in the page (studio/skin/__init__.py)
                self.assertIn(re.search(r"@font-face\{font-family:'Montserrat Fallback'[^}]*\}", skin.font_faces())[0], doc, rel)
            else:
                self.assertIn(f'<link rel="stylesheet" href="{now}">', doc, rel)
            self.assertIn('"Anton","Anton Fallback"', doc, rel)
            self.assertIn('"Montserrat","Montserrat Fallback"', doc, rel)
            self.assertEqual(doc.count('rel="preload" href="/fonts/'), 2, rel)


if __name__ == "__main__":
    unittest.main()
