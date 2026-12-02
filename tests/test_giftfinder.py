"""Gift finder rules (owner Dec 2 Christmas campaign #3): no incompatible picks, budgets only with evidence, no game for
someone who owns it, the 'unknown console' path never guesses, and the real data file has no problems."""
import unittest

from studio import giftfinder as gf

EV = {"url": "https://maker.example/p", "read": "2026-12-02", "list_price_usd": 0}


def item(i, plats, cat="controller", form="physical", price=None, **kw):
    it = {"id": i, "platforms": plats, "category": cat, "form": form, "tested": False,
          "en": {"name": i, "why": "w"}, "es": {"name": i, "why": "w"}, "assets": "text only", "claims_short": ["c"],
          "evidence": [{"url": "https://maker.example/p", "read": "2026-12-02", "supports": "s"}]}
    if price is not None:
        it["budget_evidence"] = dict(EV, list_price_usd=price)
    it.update(kw)
    return it


ITEMS = [
    item("dualsense", ["ps5", "ps5pro"], price=74.99),
    item("xbox-pad", ["xsx", "xss"], price=64.99),
    item("game-ps5", ["ps5", "ps5pro"], cat="game", form="physical"),
    item("game-xbox", ["xsx", "xss"], cat="game", form="digital"),
    item("portal", ["ps5", "ps5pro"], cat="remote", price=199.99),
    item("merch", ["any"], cat="merch"),
    item("psn-card", ["ps5", "ps5pro"], cat="giftcard", form="digital"),
]


def ids(**kw):
    return [it["id"] for it in gf.recommend(ITEMS, **kw)]


class Rules(unittest.TestCase):
    def test_no_cross_platform_items(self):
        for plat in ("ps5", "ps5pro"):
            self.assertFalse({"xbox-pad", "game-xbox"} & set(ids(platform=plat)))
        for plat in ("xsx", "xss"):
            self.assertFalse({"dualsense", "game-ps5", "portal", "psn-card"} & set(ids(platform=plat)))

    def test_unknown_console_gets_only_platform_neutral_items(self):
        self.assertEqual(ids(platform="unknown"), ["merch"])

    def test_owner_of_the_game_never_gets_the_game(self):
        self.assertNotIn("game-ps5", ids(platform="ps5", owns="yes"))
        self.assertIn("game-ps5", ids(platform="ps5", owns="no"))

    def test_budget_needs_evidence(self):
        self.assertEqual(ids(platform="ps5", budget="under100"), ["dualsense"])
        self.assertEqual(ids(platform="ps5", budget="over100"), ["portal"])
        self.assertEqual(ids(platform="xss", budget="under50"), [])          # 64.99 isn't under 50
        self.assertNotIn("game-ps5", ids(platform="ps5", budget="under100"))  # no evidence -> any budget only

    def test_category_and_form_filters(self):
        self.assertEqual(ids(platform="xsx", category="game"), ["game-xbox"])
        self.assertEqual(ids(platform="ps5", form="digital"), ["psn-card"])

    def test_bad_answer_is_refused(self):
        with self.assertRaises(ValueError):
            gf.recommend(ITEMS, platform="switch")

    def test_table_covers_every_combination(self):
        t = gf.table(ITEMS)
        self.assertEqual(len(t), len(gf.PLATFORMS) * len(gf.BUDGETS) * len(gf.OWNS) * len(gf.CATEGORIES) * len(gf.FORMS))
        self.assertEqual(t[gf.key("unknown", "any", "no", "any", "any")], ["merch"])

    def test_problems_catch_unsafe_data(self):
        bad = {"items": [item("a", ["ps5"], links=[{"merchant": "amazon", "url": "https://amzn.to/x"}]),
                         item("b", ["ps5"], cat="giftcard", links=[{"merchant": "amazon", "url": "https://www.amazon.com/dp/X"}]),
                         item("c", ["ps5"], tested=True),
                         item("d", ["ps5"], links=[{"merchant": "rakuten", "url": "https://x"}]),
                         item("e", ["ps5"], links=[{"merchant": "amazon", "url": "https://www.amazon.com/dp/Y",
                                                    "label_en": "Only 2 left at this price"}])]}
        bad["items"].append(dict(item("f", ["ps5"]), evidence=[]))
        text = " ".join(gf.problems(bad))
        for frag in ("direct amazon.com", "commission is verified", "tested", "rakuten", "price/scarcity", "evidence needs"):
            self.assertIn(frag, text)

    def test_real_data_has_no_problems(self):
        data = gf.load()
        self.assertEqual(gf.problems(data), [])
        t = gf.table(data["items"])
        for plat in ("ps5", "ps5pro", "xsx", "xss"):   # every console gets real suggestions
            self.assertGreaterEqual(len(t[gf.key(plat, "any", "yes", "any", "any")]), 3, plat)
        ps = {it["id"] for it in data["items"] if it["platforms"] != ["any"] and not set(it["platforms"]) & {"xsx", "xss"}}
        for k, v in t.items():
            if k.split("|")[0] in ("xsx", "xss"):
                self.assertFalse(ps & set(v), k)


if __name__ == "__main__":
    unittest.main()
