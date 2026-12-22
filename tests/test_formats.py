import json
import unittest

from studio import charts, diagrams, formats


class RecipeScaffolds(unittest.TestCase):
    def test_every_recipe_scaffolds_spanish_cards_and_a_first_frame(self):
        for recipe in formats.RECIPES:
            ep = formats.new(recipe, "gta6-test-x", "GTA 6 test", steps="Vice City|A;Key Lento|B",
                             place="Key Lento", frm="Vice City", options="Key Lento;Port Gellhorn;Ambrosia")
            self.assertEqual(ep["recipe"], recipe)
            self.assertTrue(ep["hook_type"] and ep["first_frame"])
            self.assertGreaterEqual(len(ep["short"]), 3)
            for seg in ep["short"]:
                self.assertIn("chart_es", seg, recipe)
                self.assertEqual(seg["chart_es"].get("locale"), "es")
            self.assertEqual(ep["claims"], [], "a scaffold never ships evidence it hasn't got")

    def test_step_tutorial_uses_the_payoff_first_frame(self):
        ep = formats.new("step-tutorial", "gta6-test-x", "GTA 6 test", steps="Vice City|A;Key Lento|B")
        first, second = ep["short"][0]["chart"], ep["short"][1]["chart"]
        self.assertEqual(first["type"], "kinetic")
        self.assertEqual(second["type"], "map")
        self.assertEqual(second["style"], "steps")
        self.assertIn(second["type"], charts.PAYOFF_TYPES)  # make_video puts the hook on the finished map
        self.assertEqual([c["chart"]["n"] for c in ep["short"][2:-1]], [1, 2])

    def test_location_intro_keeps_its_own_photo(self):
        ep = formats.new("location-intro", "gta6-test-x", "GTA 6 test", place="Key Lento",
                         photo="media/official/leonida-map-poster.jpg")
        seg = ep["short"][0]
        self.assertEqual(seg["chart"]["bg"], "photo:media/official/leonida-map-poster.jpg")
        self.assertIs(seg["payoff"], False)  # the payoff hook would replace the photo with the map
        self.assertEqual(len(seg["chart"]["lines"]), 1)

    def test_map_challenge_answer_matches_the_place(self):
        ep = formats.new("map-challenge", "gta6-test-x", "GTA 6 test", place="Port Gellhorn",
                         options="Key Lento;Port Gellhorn;Ambrosia")
        q = ep["short"][0]["chart"]
        self.assertEqual(q["options"][q["answer"]], "Port Gellhorn")
        self.assertEqual(ep["short"][1]["chart"]["at"], "Port Gellhorn")


class RecipeCheck(unittest.TestCase):
    def test_scaffold_is_flagged_until_filled(self):
        ep = formats.new("step-tutorial", "gta6-test-x", "GTA 6 test", steps="Vice City|A")
        issues = formats.check(ep)
        self.assertTrue(any("TODO" in i for i in issues))
        self.assertTrue(any("claims" in i for i in issues))

    def test_wrong_card_order_is_flagged(self):
        ep = formats.new("step-tutorial", "gta6-test-x", "GTA 6 test", steps="Vice City|A")
        ep["short"][0], ep["short"][1] = ep["short"][1], ep["short"][0]
        self.assertTrue(any("payoff shows in the first frame" in i for i in formats.check(ep)))

    def test_long_first_line_is_flagged_on_a_location_intro(self):
        ep = formats.new("location-intro", "gta6-test-x", "GTA 6 test", place="Key Lento",
                         photo="media/official/leonida-map-poster.jpg")
        ep["short"][0]["text"] = " ".join(["word"] * 20)
        self.assertTrue(any("no long intros" in i for i in formats.check(ep)))

    def test_pilot_episodes_follow_their_recipe(self):
        """Every episode that names a recipe and is past the scaffold stage keeps the recipe's shape."""
        from pathlib import Path
        for p in sorted((formats.ROOT / "episodes").glob("*.json")):
            ep = json.loads(p.read_text())
            if ep.get("recipe") and formats.TODO not in json.dumps(ep, ensure_ascii=False):
                shape = [i for i in formats.check(ep) if "words" not in i]
                self.assertEqual(shape, [], p.name)


class ProofDemo(unittest.TestCase):
    def test_scaffold_opens_on_the_mistake_over_our_own_photo(self):
        ep = formats.new("proof-demo", "gta6-test-x", "GTA 6 test", question="Move this first?",
                         wrong="LEFT AS IS|✗", right="MOVED|✓", steps="a.jpg|Off;b.jpg|Cover off", result="c.jpg")
        first = ep["short"][0]["chart"]
        self.assertEqual(first["type"], "versus")
        self.assertEqual(first["winner"], "b")
        self.assertEqual(first["bg"], "photo:media/hardware/a.jpg")
        self.assertTrue(any(s.get("result") for s in ep["short"]))
        self.assertTrue(all(s.get("payoff") is False for s in ep["short"][:-1]))  # keep the photo, no payoff swap

    def test_missing_own_photos_are_flagged(self):
        ep = formats.new("proof-demo", "gta6-test-x", "GTA 6 test", steps="nope-1.jpg|Off")
        issues = formats.check(ep)
        self.assertTrue(any("photo not here yet" in i for i in issues))
        ep["short"][1]["chart"]["bg"] = "photo:media/official/leonida-map-poster.jpg"
        self.assertTrue(any("needs our own photo" in i for i in formats.check(ep)))


class DiagramDemo(unittest.TestCase):
    """Owner Dec 7 handoff review #6: an original diagram version when photos are missing (episode-format.md)."""

    def test_pilot_episode_passes_and_uses_our_own_drawings(self):
        ep = json.load(open("episodes/gta6-ps5-ssd-install.json"))
        self.assertEqual(ep["recipe"], "diagram-demo")
        self.assertEqual(formats.check(ep), [])
        self.assertIs(ep["card_photos"], False)

    def test_foreign_picture_and_emoji_lettering_are_flagged(self):
        ep = json.load(open("episodes/gta6-ps5-ssd-install.json"))
        ep["short"][1]["chart"] = {"type": "diagram", "img": "media/official/leonida-map-poster.jpg"}
        self.assertTrue(any("needs our own diagram" in i for i in formats.check(ep)))
        ep = json.load(open("episodes/gta6-ps5-ssd-install.json"))
        ep["short"][-1]["chart"]["lines"] = ["WORKED?", "\u2705 OR \U0001f62d"]
        self.assertTrue(any("emoji" in i.lower() for i in formats.check(ep)))

    def test_missing_drawing_is_flagged(self):
        ep = json.load(open("episodes/gta6-ps5-ssd-install.json"))
        ep["short"][2]["chart"]["img"] = "media/diagrams/ps5-ssd/not-drawn-en.png"
        self.assertTrue(any("not drawn yet" in i for i in formats.check(ep)))

    def test_dec8_diagram_reserves_pass_and_english_only_needs_no_spanish_cards(self):
        for slug in ("gta6-ps5-usb-make-room", "gta6-ps5-save-clip", "gta6-ps5-backup-usb", "gta6-ps5-clips-to-phone",
                     "gta6-ps5-screenshot"):
            ep = json.load(open(f"episodes/{slug}.json"))
            self.assertEqual(formats.check(ep), [], slug)
            # the gate's QA keeps statement openings (questions first held 35% vs 60%): no opening question
            self.assertNotIn("?", ep["short"][0]["text"], slug)
            self.assertNotIn("?", ep["short"][0].get("text_es", ""), slug)
        for name in ("ps5-phone", "ps5-shot"):
            self.assertIn(name, diagrams.SETS)
            for key, fn in diagrams.SETS[name].items():
                for lang in ("en", "es"):
                    self.assertEqual(fn(lang).size, (diagrams.W, diagrams.H), (name, key, lang))
        ep = json.load(open("episodes/gta6-ps5-backup-usb.json"))
        self.assertNotIn("short_es", ep)  # es-mx page's erase sentence differs from en-us: English only
        bilingual = json.load(open("episodes/gta6-ps5-usb-make-room.json"))
        del bilingual["short"][1]["chart_es"]
        self.assertTrue(any("chart without chart_es" in i for i in formats.check(bilingual)))

    def test_generic_layouts_fit_the_longest_spanish_menu_name(self):
        from PIL import ImageDraw
        img = diagrams.menu_path("es", diagrams.USB_FORMAT)
        self.assertEqual(img.size, (diagrams.W, diagrams.H))
        d = ImageDraw.Draw(img)
        lab = "FORMATEAR COMO ALMACENAMIENTO AMPLIADO USB"
        s = diagrams._fit(d, lab, 50, diagrams.W - 460 - 120)
        self.assertLessEqual(d.textlength(lab, font=diagrams._f(int(s * diagrams.FS))), diagrams.W - 460 - 120)
        self.assertEqual(diagrams._caps("SuperSpeed USB 5 Gbps · exFAT"), "SUPERSPEED USB 5 Gbps · exFAT")
        self.assertEqual(diagrams.LANGS["ps5-backup"], ("en",))

def _seg(text, chart, **kw):
    return dict({"text": text, "chart": chart}, **kw)


class CreativeReview(unittest.TestCase):
    def test_all_lettering_on_the_brand_background_fails_proof_and_variety_inside_the_short(self):
        k = {"type": "kinetic", "lines": ["X"], "bg": "vice"}
        ep = {"hook_type": "x", "first_frame": "x",
              "short": [_seg("Check this first.", k)] + [_seg("One more fact here.", k)] * 4
              + [_seg("The guide is on our site, link on our profile.", k)]}
        res = dict((name, ok) for name, ok, _ in formats.review(ep))
        self.assertFalse(res["proof"])
        self.assertFalse(res["interest"])     # six identical cards in a row
        self.assertFalse(res["conclusion"])   # ends on a plug
        self.assertFalse(res["demonstration"])

    def test_a_demo_with_answer_proof_and_result_passes(self):
        ph = "photo:media/hardware/x.jpg"
        ep = {"hook_type": "mistake", "first_frame": "x", "short": [
            _seg("Putting an SSD in? Move this first.", {"type": "versus", "a": ["A", "✗"], "b": ["B", "✓"], "bg": ph}),
            _seg("Turn it off and unplug it.", {"type": "countdown", "n": 1, "of": 2, "bg": ph}),
            _seg("Slide it in and screw it down.", {"type": "countdown", "n": 2, "of": 2, "bg": ph}),
            _seg("Power on: the format guide appears.", {"type": "kinetic", "lines": ["DONE"], "bg": ph}, result=True),
            _seg("Worked? Reply.", {"type": "kinetic", "lines": ["WORKED?"]})]}
        res = formats.review(ep)
        self.assertEqual([n for n, ok, _ in res if not ok], [], res)

    def test_unverified_numbers_are_never_produced(self):
        """The review reads the episode only: it never predicts views or retention."""
        out = formats.review({"short": [_seg("x", {"type": "kinetic"})]})
        self.assertFalse(any("view" in note.lower() for _, _, note in out))


class Variety(unittest.TestCase):
    def test_three_booked_shorts_with_one_template_are_flagged(self):
        k = {"short": [_seg("x", {"type": "kinetic", "bg": "photo:media/official/a.jpg"})]}
        m = {"short": [_seg("x", {"type": "map", "style": "area"})]}
        eps = {"a": k, "b": k, "c": k, "d": m}
        items = [{"slug": s, "item": "short", "en": ["2026-12-20", t]}
                 for s, t in (("a", "8:00 AM"), ("b", "6:00 PM"), ("c", "8:00 AM"), ("d", "6:00 PM"))]
        items[2]["en"][0] = items[3]["en"][0] = "2026-12-21"
        rows, warn = formats.variety("en", today="2026-12-19", items=items, load=eps.get)
        self.assertEqual([r[1] for r in rows], ["a", "b", "c", "d"])  # 8 AM before 6 PM
        self.assertEqual(len(warn), 1)
        rows, warn = formats.variety("en", today="2026-12-19", items=items[1:], load=eps.get)
        self.assertEqual(warn, [])


class HardwareRights(unittest.TestCase):
    def test_card_photo_backgrounds_go_through_the_rights_gate(self):
        from studio.vice import rights
        ep = {"music": "none", "short": [{"text": "x", "audio": "a", "chart": {"type": "kinetic",
                                                                                "bg": "photo:media/hardware/x.jpg"}}]}
        checks = rights.check_episode(ep)["checks"]
        rec = [c for c in checks if c["asset"].startswith("media/hardware/")]
        self.assertEqual(len(rec), 1)
        self.assertTrue(rec[0]["ok"], rec[0])
        ep["short"][0]["chart"]["bg"] = "photo:media/somewhere-else/x.jpg"
        self.assertFalse(rights.check_episode(ep)["ok"])  # unknown picture source: blocked by default


if __name__ == "__main__":
    unittest.main()


def test_recipes_fit_the_publish_word_limit():
    """Dec 7: the step-tutorial recipe asked for 110-160 words while studio.vice publish blocks any Short over 75 words,
    so a recipe-perfect pilot could never pass the gate. Every recipe's range must sit inside the gate's limit."""
    from studio import diagrams, formats
    for name, r in formats.RECIPES.items():
        assert r["words"][1] <= 75, name


class PayoffStillLanguage(unittest.TestCase):
    """Dec 22: a Spanish Short's first frame (the payoff still of the next card's map) showed the English credit."""

    def test_spanish_payoff_still_uses_the_spanish_locale(self):
        from studio import make_video
        nxt = {"chart": {"type": "map", "at": "Little Cuba"}, "chart_es": {"type": "map", "at": "Little Cuba"}}
        es = make_video.payoff_chart({"_lang": "es", "_payoff": nxt})
        self.assertEqual(es["locale"], "es")
        self.assertNotIn("locale", nxt["chart_es"])  # the episode's own card is never changed
        only_en = make_video.payoff_chart({"_lang": "es", "_payoff": {"chart": {"type": "map", "at": "Crosstown"}}})
        self.assertEqual(only_en["locale"], "es")
        en = make_video.payoff_chart({"_lang": "en", "_payoff": nxt})
        self.assertNotIn("locale", en)


class OneLineCaptions(unittest.TestCase):
    """Dec 22: a 3-word caption wider than the Short wrapped to two lines, over the follow pill / a map pin."""

    def test_a_too_wide_group_is_split_in_order_and_a_fitting_one_is_kept(self):
        from studio import make_video
        toks = lambda s: [(wd, i, i, False) for i, wd in enumerate(s.split())]
        size, avail = int(1920 * 0.052), 1080 - 120
        wide = make_video.split_wide_groups([toks("DESDE EL ESTACIONAMIENTO,")], size, avail)
        self.assertEqual([[t[0] for t in g] for g in wide], [["DESDE", "EL"], ["ESTACIONAMIENTO,"]])
        for ok in ("THE HIGH-END HOMES", "LUJO DE STARFISH", "ESTACIONADOS EN LA"):
            self.assertEqual(len(make_video.split_wide_groups([toks(ok)], size, avail)), 1, ok)
        one = make_video.split_wide_groups([toks("SUPERCALIFRAGILISTICOEXPIALIDOSOSOSOSOSOS")], size, 300)
        self.assertEqual(len(one), 1)  # a single word is never cut
