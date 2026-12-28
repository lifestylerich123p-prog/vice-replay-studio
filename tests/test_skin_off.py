"""Dec 28: one part of the look switched off gives a whole page, not half of one (config/skin.json, docs/SKIN.md). Every switch is
tried on the English home page, the one page where most parts meet: built in this process from the version without the look (skin.before,
or site/handmade/ when the site was built elsewhere), then opened in the browser (tools/skin_checks/off.js)."""
import json
import tempfile
import unittest
from pathlib import Path

from studio import skin
from tests.test_skin import SITE, browser_check


class Needs(unittest.TestCase):
    def cfg(self, *off):
        return {"enabled": True, "parts": {p: p not in off for p in skin.PARTS}}

    def test_a_part_goes_off_with_the_one_it_needs_and_so_do_its_styles(self):
        ctx = skin.Context(SITE, self.cfg("cards"))
        self.assertEqual(ctx.on, [p for p in skin.PARTS if p not in ("cards", "home")])
        self.assertRegex(" ".join(ctx.notes), "home: needs the part cards")
        self.assertNotIn(skin._part("home"), skin.stylesheet(ctx.on))
        self.assertIn(skin._part("home"), skin.stylesheet(skin.Context(SITE, self.cfg()).on))

    def test_without_the_menu_the_old_search_button_stays_inside_a_wide_page(self):
        """Dec 28 (review): it hung 58 px out of the window on /about/ and /night/ at 1280 px, because only four parts had this rule."""
        css = skin.stylesheet(skin.Context(SITE, self.cfg("menu", "guidetop")).on)
        self.assertRegex(css, r"\.sk-wide nav \.vrj\{position:relative")

    def test_every_other_switch_takes_only_its_own_part_away(self):
        for p in skin.PARTS:
            if p not in skin.NEEDS.values():
                self.assertEqual(skin.Context(SITE, self.cfg(p)).on, [x for x in skin.PARTS if x != p])


@unittest.skipUnless((SITE / "skin").is_dir(), "no built site with the look")
class EachPartOff(unittest.TestCase):
    def test_the_home_page_stays_whole(self):
        plain = {rel: skin.before(SITE, rel) or (skin.ORIGINALS / rel).read_text() for rel in skin.HANDMADE}
        with tempfile.TemporaryDirectory() as t:
            site, cfg = Path(t) / "site", Path(t) / "skin.json"
            (site / "img").mkdir(parents=True)
            for f in [*SITE.iterdir(), *(SITE / "img").iterdir()]:   # everything else is only looked at: links, never written to
                if f.name not in (".git", "gear", "skin", "img", "g") and f.suffix != ".html":
                    (site / f.relative_to(SITE)).symlink_to(f)
            for part in skin.PARTS:
                for rel in skin.HANDMADE:
                    (site / rel).parent.mkdir(exist_ok=True)
                    (site / rel).write_text(plain[rel])
                cfg.write_text(json.dumps({"enabled": True, "parts": {p: p != part for p in skin.PARTS}}))
                self.assertEqual(skin.install(site, words=None, path=cfg), 2, "only the two pages made here")
                doc = (site / "index.html").read_text()
                self.assertEqual('class="coast"' in doc, part not in ("home", "cards"), part)
                (site / f"off/{part}").mkdir(parents=True)
                (site / f"off/{part}/index.txt").write_text(doc)   # .txt: the next part's build leaves it alone
            for part in skin.PARTS:
                (site / f"off/{part}/index.txt").rename(site / f"off/{part}/index.html")
            bad = {k: v for k, v in browser_check("off", site=site).items() if v is not True}
        self.assertFalse(bad, json.dumps(bad, indent=1))


if __name__ == "__main__":
    unittest.main()
