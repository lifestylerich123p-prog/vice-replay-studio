"""Dec 28: guide cards with our own drawings (studio/skin/cards.py, studio/siteart/, site/pictures.json)."""
import html
import json
import os
import re
import unittest
from pathlib import Path

from studio import nightclock, siteart, skin
from studio.siteart.recipes import RECIPES
from studio.skin import cards
from tests.test_skin import SITE, browser_check

ROOT = Path(__file__).resolve().parents[1]
DATA = json.loads((ROOT / "site/pictures.json").read_text())
BUILD = (ROOT / "tools/site_guides.py").read_text()
LISTS = ("guides/index.html", "es/guias/index.html", "index.html", "es/index.html", "links/index.html")
built = unittest.skipUnless((SITE / "skin").is_dir(), "no built site with the look")
CODES = "360782 120113 092319 92665 1010 6156 2727 8554013 5270 7304 010317 085355 0212"
SAFES = "44017 62412 955214 23554 0072 6769 0300 6823 6969 7777 4444 1982 2121 4124 1965 1122 8046 9256 5800 1819"
HIDEOUTS = ("fishing sunrise manatee kingpin june cascara brooks stash nova tallaloko palmer watson farm thirsty hog irons "
            "sound4sound perle sneaker janjak parlor southside kamar yard facility casa exotic mill quarry slator carrier cigar "
            "chatfield ocean vespucci emerald walker pearl carter")
COUNTED = {"gta-6-garage-codes": (13, CODES), "codigos-de-garajes-gta-6": (13, CODES),
           "gta-6-christmas-house": (3, "house tao poodle"), "casa-de-navidad-gta-6": (3, "casa tao poodle"),
           # Dec 30: "5 fixed codes" passed only because a golf card next to it said "5 courses": count the codes themselves
           "gta-6-illegal-operations": (39, HIDEOUTS), "operaciones-ilegales-gta-6": (39, HIDEOUTS),
           "gta-6-safe-codes": (20, SAFES), "codigos-cajas-fuertes-gta-6": (20, SAFES),
           "gta-6-missable-missions": (5, "tourist checking cartel sunset protective"),
           "misiones-perdibles-gta-6": (5, "tourist checking cartel sunset protective"),
           "gta-6-legendary-animals": (9, "bear buck swamp panther coyote fox boar golf crocodile"),
           "animales-legendarios-gta-6": (9, "oso ciervo pantano pantera coyote zorro jabalí golf cocodrilo"),
           "gta-6-missions-not-showing": (6, "story phone calls playing time update"),
           "no-aparecen-misiones-gta-6": (6, "historia celular llamadas juegas tiempo actualización"),
           "gta-6-max-health-stamina-focus": (9, "alien satan flush obstacle strawberry rum iguana ranges meditation"),
           "subir-vida-maxima-gta-6": (9, "alien satán flush obstáculos fresa ron iguanas tiro meditación")}
OWN_WORDS = {"\U0001f534 GTA 6 news: live updates": ("/guides/gta-6-launch-live/", "Every confirmed update since launch, newest first"),
             "\U0001f5fa\ufe0f Interactive GTA 6 map (official HD)": ("/guides/gta-6-map-leonida-places/", "Zoom to street names: easter eggs, the UFO, Bigfoot, bonus cars and mod shops pinned"),
             **{nightclock.W[g]["links"]["card"][0]: (f"/{nightclock.PATHS[g]}", nightclock.W[g]["links"]["card"][1]) for g in ("en", "es")}}
low = lambda s: " ".join(re.sub(r"[^\w.:$?]+", " ", html.unescape(s)).lower().split())


def text(rel):
    d = re.sub(r"(?s)<script.*?</script>|<style.*?</style>", " ", (SITE / rel).read_text())
    return low(re.sub(r"<[^>]+>", " ", d[d.index("<main"):]))


def strips():
    """slug -> the two lines of its old lettered card, from the guides' data and the builder."""
    out = {m[1]: (m[2], m[3]) for m in re.finditer(r'"([a-z0-9-]+)": \("([^"]*)", "([^"]*)", (?:"[^"]*"|None)\)', BUILD)}
    for f in (ROOT / "site/guides").glob("*.json"):
        g = json.loads(f.read_text())
        if g.get("card"):
            out[g["slug"]] = tuple(g["card"][:2])
    return out


class Pictures(unittest.TestCase):
    def test_every_recipe_is_drawn_and_nothing_else_is_there(self):
        self.assertEqual(siteart.stale(), [], "python -m studio.siteart draw --missing, then look at the result")
        known = {f.name for n in [*siteart.names(), "home-wide", "home-tall", "motel"] for f in siteart.files(n)} | {"made.json"}
        self.assertEqual({f.name for f in siteart.FILES.iterdir()} - known, set())

    def test_the_files_are_small(self):
        for f in siteart.FILES.glob("*.avif"):
            size = f.stem.rsplit("-", 1)[1]
            limit = 90 if size in ("1200", "1600") else siteart.LIMIT_KB.get(int(size) if size.isdigit() else size, 60)
            if f.name.startswith(("home-", "motel-")):
                limit = 90
            self.assertLessEqual(f.stat().st_size / 1024, limit, f.name)

    def test_no_letters_in_a_drawing(self):
        """Pictures carry no words: only keys and dials may use text, and only digits and signs."""
        for f in ("kit.py", "objects.py", "scenes.py"):
            self.assertNotRegex((ROOT / "studio/siteart" / f).read_text(), r"\.text\([^)]*\"[A-Za-z]{2,}\"", f)

    def test_the_map_names_known_drawings_and_the_seven_tiles(self):
        tiles = {s for s, g in DATA["guides"].items() if "tile" in g}
        self.assertEqual(tiles, {f"gta-6-{x}" for x in ("hacker-sentence", "streaming-records", "patch-notes", "launch-week-numbers", "reviews", "characters", "vs-gta-5")})
        for s, g in DATA["guides"].items():
            self.assertTrue(g.get("art") in RECIPES or s in tiles, s)

    def test_facts_are_the_words_of_the_old_card(self):
        old = strips()
        for s, fact in DATA["facts"].items():
            self.assertIn(s, old)
            rest = low(" ".join(old[s])).replace(":", "")
            self.assertIn(low(fact).replace(":", ""), rest, s)

    def test_the_ghost_ship_card_gives_the_hour_to_start(self):
        """Dec 28 (review): "1:30 AM" is the hour of the fog; the ghosts stand on the tower an hour earlier."""
        for slug in ("gta-6-ghost-ship", "barco-fantasma-gta-6"):
            self.assertRegex(DATA["facts"][slug].lower(), "(from midnight|desde medianoche)$", slug)

    def test_the_card_about_a_real_person_says_what_happened(self):
        """Dec 28 (review): "7 years, then free" read as if he had served seven years. He was released on licence the same day."""
        guide = json.loads((ROOT / "site/guides/gta-6-hacker-sentence.json").read_text())
        for words in (DATA["facts"]["gta-6-hacker-sentence"], guide["card"][1]):
            self.assertRegex(words.lower(), r"^sentenced, .*on licence$")
            self.assertNotRegex(words.lower(), r"\byears?\b|\bfree\b")
        self.assertIn("released on licence the same day", guide["lede"])


class Cards(unittest.TestCase):
    def test_titles_keep_their_words(self):
        for t in ("GTA 6 Masks: Where", "\U0001f534 GTA 6 news", "¿GTA 6 tiene dardos?", "Is GTA 6 on PC?", "\U0001f5fa️ Interactive map", "GTA 6 en vivo"):
            self.assertEqual(re.sub(r"<[^>]+>", "", cards.title(t)), t)

    def test_the_last_row_of_a_four_column_grid_is_full(self):
        for n in range(5, 40):
            for lead in (True, False):
                wide = cards.shape(n, lead)
                cells = n + (3 if lead else 0) + sum({"w2": 1, "w4": 3}[w] for w in wide.values())
                if n >= 6:
                    self.assertEqual(cells % 4, 0, (n, lead, wide))

    def test_an_unknown_card_stops_the_build(self):
        bad = '<div class="cards"><a class="card pic" href="/guides/x/"><img src="a.webp"><span><b>x</b></span></a></div>'
        with self.assertRaisesRegex(ValueError, "another shape"):
            cards.apply(bad, "guides/index.html", "en", skin.Context(Path("/nowhere"), {"parts": {"cards": True}}))


@built
class OnTheSite(unittest.TestCase):
    def pages(self):
        skip = set(json.loads(skin.CONFIG.read_text())["skip"])
        for f in SITE.rglob("*.html"):
            rel = f.relative_to(SITE).as_posix()
            if not skin.SKIP.match(rel) and rel not in skip:
                yield rel, f.read_text()

    def test_every_guide_has_a_picture_or_a_named_tile(self):
        ctx = skin.Context(SITE, {"parts": {}})
        for folder in ("guides", "es/guias"):
            for d in sorted((SITE / folder).iterdir()):
                if d.is_dir():
                    self.assertTrue(ctx.art(d.name), f"{folder}/{d.name}: add it to site/pictures.json")

    def test_no_lettered_picture_no_repeated_picture_one_high_priority(self):
        seen = 0
        for rel, doc in self.pages():
            self.assertNotIn('class="card pic', doc, rel)
            part = "".join(re.findall(r'(?s)<a class="card c[^>]*>.*?</a>', doc))
            self.assertNotIn("/og/", part, rel)
            pics = re.findall(r'<img src="/img/g/([a-z0-9-]+)-480\.webp"', part)
            self.assertEqual(len(pics), len(set(pics)), rel)
            self.assertLessEqual(len(re.findall(r'<img[^>]*fetchpriority="high"', doc)), 1, rel)
            seen += len(pics)
        self.assertGreater(seen, 400)

    def test_every_picture_used_is_there(self):
        for rel, doc in self.pages():
            for p in set(re.findall(r'/img/g/[a-z0-9-]+\.(?:avif|webp)', doc)):
                self.assertTrue((SITE / p.lstrip("/")).exists(), f"{rel}: {p}")

    def test_every_card_leads_to_the_page_its_words_belong_to(self):
        """Dec 28 (review): with every card on the home pages and under the guides linking to its neighbour's guide, all tests
        passed. Title, description, short fact and drawing are compared with the page behind the link, on every page."""
        ctx, n, rels, seen = skin.Context(SITE, {"parts": {}}), 0, set(), set()
        plain = lambda x: " ".join(html.unescape(re.sub(r"<[^>]+>", "", x)).split())
        for rel, doc in self.pages():
            for href, body in re.findall(r'(?s)<a class="card c[^"]*" href="([^"]+)">(.*?)</a>', doc):
                name, desc = plain(re.search(r"<b>(.*?)</b>", body)[1]), plain(re.search(r"<small>(.*?)</small>", body)[1])
                at, n = f"{rel}: the card {name!r} links to {href}", n + 1
                rels.add(rel)
                if name in OWN_WORDS:   # words written for the card, not taken from its page
                    self.assertEqual((href, desc), OWN_WORDS[name], at)
                    seen.add(name)
                else:
                    target = (SITE / href.strip("/") / "index.html").read_text()
                    meta = html.unescape(re.search(r'<meta name="description" content="([^"]*)"', target)[1])
                    self.assertTrue(desc.startswith(meta.rstrip("\u2026").rstrip()), at)   # the meta tag cuts long ones
                    self.assertIn(name, plain(re.search(r"(?s)<title>(.*?)</title>", target)[1]), at)
                slug = cards.slug(href)
                fact, art = re.search(r'<i class="fact">(.*?)</i>', body), (ctx.art(slug) or {}).get("art")
                self.assertEqual(html.unescape(fact[1]) if fact else None, DATA["facts"].get(slug), at)
                if art == "map-places" and rel in ("index.html", "es/index.html"):
                    art = "map-size"   # the picture links above the lists already show the map
                if art:
                    self.assertIn(f'src="/img/g/{art}-480.webp"', body, at)
        self.assertEqual(seen, set(OWN_WORDS), "a card with words of its own is gone: take it out of OWN_WORDS")
        self.assertLessEqual({"index.html", "es/index.html", "guides/index.html", "es/guias/index.html", "guides/gta-6-gyms/index.html"}, rels)
        self.assertGreater(n, 550)

    def test_facts_and_tiles_are_true_for_their_guide(self):
        """Every number stands in the guide; counted things are counted."""
        for s, fact in DATA["facts"].items():
            rel = f"guides/{s}/index.html" if (SITE / f"guides/{s}").is_dir() else f"es/guias/{s}/index.html"
            page = text(rel) + " " + low(re.search(r'<meta name="description" content="([^"]*)"', (SITE / rel).read_text())[1])
            if s in COUNTED:   # a count of things the guide lists one by one: all of them are there
                n, things = COUNTED[s]
                self.assertIn(str(n), fact)
                self.assertEqual(len([t for t in things.split() if t in page]), n, s)
                continue
            for n in re.findall(r"\d+(?:[.:]\d+)*", fact):
                self.assertTrue(re.search(rf"\b{re.escape(n)}\b", page), f"{s}: {fact}")
        for s, g in DATA["guides"].items():
            if "text" in g.get("tile", {}):
                self.assertIn(low(g["tile"]["text"]), text(f"guides/{s}/index.html"), s)

    def test_topic_links_lead_to_their_headings(self):
        for rel in LISTS[:2]:
            doc = (SITE / rel).read_text()
            to = re.findall(r'<a href="#(g-[a-z]+)">', doc)
            self.assertGreaterEqual(len(to), 6)
            for i in to:
                self.assertEqual(len(re.findall(rf'<h2 class="cat" id="{i}">', doc)), 1, i)


class InTheBrowser(unittest.TestCase):
    def test_cards(self):
        bad = {k: v for k, v in browser_check("cards").items() if v is not True}
        self.assertFalse(bad, json.dumps(bad, indent=1))


if __name__ == "__main__":
    unittest.main()
