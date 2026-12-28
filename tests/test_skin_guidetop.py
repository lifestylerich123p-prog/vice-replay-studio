"""Dec 28: the top of a guide and its answer plates (studio/skin/guidetop.py, site/plates.json).
A plate is a fact in large type: found word for word in its guide, and never in conflict with the guide's first paragraph."""
import html
import json
import re
import unittest
from pathlib import Path

from studio.skin import guidetop
from tests.test_skin import SITE, browser_check

ROOT = Path(__file__).resolve().parents[1]
PLATES = json.loads((ROOT / "site/plates.json").read_text())["plates"]
built = unittest.skipUnless((SITE / "skin").is_dir(), "no built site with the look")
MAIN = ('<h1>Gyms</h1><p class="meta">Updated today</p><p class="lede">Muscle Sands is <b>free</b>, the next is $250.</p><p class="nightlink">Now?</p>'
        '<!--Q--><div class="box quickpick">Affiliate link</div><!--/Q--><img class="lead" src="/og/x.jpg" width="1200" height="630" alt="" fetchpriority="high">'
        '<nav class="toc" aria-label="On this page"><b>On this page</b><a href="#all">All</a><a href="#code">Code</a></nav>'
        '<h2 id="all">All</h2><p>Muscle Sands, $250 and $1,200</p><h2 id="code">Garage: 360782</h2><p>x</p><div class="related"><h2>Related</h2></div>')
PAGE = f'<html><head></head><body class="sk sk-guide"><div class="wrap"><main>{MAIN}</main></div></body></html>'
REL = "guides/gta-6-test/index.html"


def page(slug):
    f = SITE / "guides" / slug / "index.html"
    return (f if f.exists() else SITE / "es/guias" / slug / "index.html")


class Ctx:
    def art(self, slug):
        return {"art": "gyms"}


class Rules(unittest.TestCase):
    def test_the_order_and_nothing_lost(self):
        new = guidetop.apply(PAGE, REL, "en", Ctx())
        at = [new.index(x) for x in ("<h1>", 'class="lede"', 'class="meta"', 'class="nightlink"', "quickpick", 'class="toc"', '<h2 id="all">', 'class="related"')]
        self.assertEqual(at, sorted(at))
        for x in ("<!--Q-->", "<!--/Q-->", '<span class="pl">360782</span>', "sk-wide", 'alt=""', "<details><summary>"):
            self.assertIn(x, new)
        self.assertNotIn("/og/x.jpg", new)
        self.assertEqual(new.count('fetchpriority="high"'), 1)
        self.assertEqual(guidetop.apply(new, REL, "en", Ctx()), new)

    def test_the_date_stands_behind_the_first_paragraph_on_the_map_too(self):
        doc = '<html><body><main><h1>Map</h1><p class="meta">Updated</p><p class="lede">All spots.</p><h2>x</h2></main></body></html>'
        new = guidetop.apply(doc, "es/guias/mapa-gta-6/index.html", "es", Ctx())
        self.assertIn('<h1>Map</h1><p class="lede">All spots.</p><p class="meta">Updated</p><h2>', new)

    def test_without_contents_what_stands_first_takes_the_side_column(self):
        new = guidetop.apply(re.sub(r"<nav.*?</nav>", "", PAGE), REL, "en", Ctx())
        self.assertIn('class="gb solo"', new)
        self.assertIn("sk-wide", new)

    def test_a_value_that_left_its_guide_stops_the_build(self):
        ok = [{"label": "Cheapest", "value": "$250", "to": "all"}]
        guidetop.check(PAGE, ok, REL)
        for change in ({"value": "$25"}, {"value": "$300"}, {"to": "gone"}):
            with self.assertRaisesRegex(ValueError, "plates.json"):
                guidetop.check(PAGE, [{**ok[0], **change}], REL)

    def test_a_value_the_first_paragraph_does_not_say_needs_a_reason(self):
        """The warning example: a plate "50-70 h" above "expect 60 to 80 hours"."""
        plate = {"label": "Dearest", "value": "$1,200", "to": "all"}
        with self.assertRaisesRegex(ValueError, "first paragraph"):
            guidetop.check(PAGE, [plate], REL)
        guidetop.check(PAGE, [{**plate, "why": "from the list"}], REL)

    def test_part_of_a_number_or_word_is_not_a_match(self):
        for where, value, yes in (("costs $250.", "$250", 1), ("costs $2,500", "$2", 0), ("7.91 million", "91 million", 0), ("a nova", "no", 0), ("Short answer: no.", "no", 1), ("212 GB", "212 GB", 1), ("3.790 millones", "790 millones", 0)):
            self.assertEqual(guidetop.holds(where, value), bool(yes), (where, value))

    def test_broken_markup_is_said_and_not_guessed(self):
        for bad in ("<p>a</p></div>", "<div><p>a</p>"):
            with self.assertRaises(ValueError):
                guidetop.blocks(bad)
        self.assertEqual("".join(p for _, p in guidetop.blocks(MAIN)), MAIN)


class PlateFile(unittest.TestCase):
    def test_a_place_you_cannot_enter_says_so(self):
        """Dec 28 (review): both casinos are locked, and the plates sent people there."""
        for slug, word in (("gta-6-where-is", "locked"), ("donde-esta-gta-6", "cerrado")):
            labels = [p["label"] for p in PLATES[slug] if "Casino" in p["label"]]
            self.assertEqual([word in x for x in labels], [True, True], labels)

    def test_the_thrax_plate_names_the_one_you_keep(self):
        """The Thrax on Dalton Island goes to Randy; the guide sends whoever wants one to Starfish Island."""
        for slug in ("gta-6-rare-car-locations", "carros-raros-gta-6"):
            self.assertEqual([p["value"] for p in PLATES[slug] if "Thrax" in p["label"]], ["Starfish Island"], slug)

    def test_about_is_written_one_way_in_spanish(self):
        labels = [p["label"] for s in PLATES if (SITE / "es/guias" / s).is_dir() for p in PLATES[s]]
        self.assertEqual([x for x in labels if re.search(r"\b(unos|unas|más o menos)\b", x.lower())], [], "aprox.")

    def test_two_to_four_per_guide_in_both_languages(self):
        for slug, plates in PLATES.items():
            self.assertTrue(2 <= len(plates) <= 4, slug)
            for p in plates:
                self.assertFalse(set(p) - {"label", "value", "to", "why", "lede_only"}, slug)
                self.assertLessEqual(len(p["label"]), 34, p)
                self.assertLessEqual(len(p["value"]), 32, p)
                self.assertFalse(p.get("why") and p.get("lede_only"), p)

    def test_the_first_plate_is_the_answer_of_the_first_paragraph(self):
        no_answer_there = {"gta-6-xbox-storage-size", "gta-6-xbox-almacenamiento"}
        self.assertEqual({s for s, p in PLATES.items() if p[0].get("why")}, no_answer_there)

    def test_our_own_fact_files_say_the_same(self):
        value = lambda slug, i: PLATES[slug][i]["value"]
        cheats = json.loads((ROOT / "site/cheats.json").read_text())
        n = len(cheats["cheats"] if isinstance(cheats, dict) else cheats)
        self.assertEqual([value("gta-6-cheats", 0), value("trucos-gta-6", 0)], [str(n)] * 2)
        night = {s["id"]: s for s in json.loads((ROOT / "site/night.json").read_text())["secrets"]}
        for lang, slug in (("en", "gta-6-ghost-lady"), ("es", "mujer-fantasma-gta-6")):
            self.assertIn(value(slug, 1), night["ghost-lady"][lang]["hours"])
        for lang, slug in (("en", "gta-6-ufo-vice-beach"), ("es", "ovni-gta-6-vice-beach")):
            self.assertIn(value(slug, 0), night["ufo-beach"][lang]["hours"])
        self.assertEqual((night["ghost-ship"]["wide"][1], value("gta-6-ghost-ship", 2), value("barco-fantasma-gta-6", 2)), (240, "4 AM", "4 AM"))
        said = "".join((ROOT / "episodes" / f"{e}.json").read_text() for e in ("gta6-applesauce-bobcat-where", "gta6-laptop-password-garage", "gta6-spiderweb-coquette-where", "gta6-emancipator-stallion-where"))
        for slug in ("gta-6-garage-codes", "codigos-de-garajes-gta-6"):   # the claims behind the Shorts about the same garages
            for p in PLATES[slug]:
                self.assertIn(p["value"], said)

    def test_no_plate_repeats_a_claim_we_took_back(self):
        cut = json.loads((ROOT / "content/learn/cut-claims.json").read_text())
        said = " | ".join(f'{p["label"]} {p["value"]}' for ps in PLATES.values() for p in ps).lower()
        for c in cut if isinstance(cut, list) else cut["claims"]:
            for phrase in (c["phrase"], *c.get("variants", [])):
                self.assertNotIn(phrase.lower(), said)


@built
class OnTheSite(unittest.TestCase):
    def test_every_plate_stands_word_for_word_in_its_guide(self):
        n = {"en": 0, "es": 0}
        for slug, plates in PLATES.items():
            f = page(slug)
            doc = f.read_text()
            bare = re.sub(r'(?s)<ul class="plates.*?</ul>', "", doc)   # without the plates themselves
            guidetop.check(bare, plates, slug)
            shown = [html.unescape(x).replace("\xa0", " ") for x in re.findall(r'<a class="plate[^>]*><small>[^<]*</small> <b>([^<]*)</b>', doc)]
            self.assertEqual([s.lower() for s in shown], [p["value"].lower() for p in plates], slug)
            n["es" if "/es/" in str(f) else "en"] += 1
        self.assertGreaterEqual(min(n.values()), 25, n)

    def test_twins_show_the_same_numbers(self):
        numbers = lambda slug: [re.sub(r"\D", "", p["value"]) for p in PLATES[slug] if re.fullmatch(r"[\d.,$ GBMKm/]+", p["value"])]
        for slug in PLATES:
            twin = re.search(r'hreflang="es"[^>]*href="[^"]*/es/guias/([^/"]+)/"', page(slug).read_text())
            if twin and twin[1] in PLATES and twin[1] != slug:
                self.assertEqual(numbers(slug), numbers(twin[1]), f"{slug} and {twin[1]}")

    def test_a_guide_without_plates_keeps_its_first_paragraph_under_the_heading(self):
        for d in ("guides", "es/guias"):
            for f in (SITE / d).glob("*/index.html"):
                doc = f.read_text()
                if 'class="gh' in doc and 'class="plates' not in doc:
                    self.assertRegex(doc, r'</h1>(<div class="note update".*?</div>|<p class="note update".*?</p>)?<p class="lede">', f)

    def test_in_the_browser(self):
        bad = {k: v for k, v in browser_check("guidetop", 500).items() if v is not True}
        self.assertFalse(bad, json.dumps(bad, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    unittest.main()
