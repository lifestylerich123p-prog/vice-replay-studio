import json
import unittest

from studio import charts, formats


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


if __name__ == "__main__":
    unittest.main()


def test_recipes_fit_the_publish_word_limit():
    """Dec 7: the step-tutorial recipe asked for 110-160 words while studio.vice publish blocks any Short over 75 words,
    so a recipe-perfect pilot could never pass the gate. Every recipe's range must sit inside the gate's limit."""
    from studio import formats
    for name, r in formats.RECIPES.items():
        assert r["words"][1] <= 75, name
