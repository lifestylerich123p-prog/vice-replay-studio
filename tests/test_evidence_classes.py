"""Owner Nov 30: evidence classes official / first-party / gameplay-verified / corroborated / reported / disputed /
unverified; first-party verifies only our own products; official needs an inspected authoritative source; same-origin
repeats aren't independent; a hedge never makes an unsupported claim publishable."""
import unittest

from studio import sources as S


def ev(url, typ="news", checked="search-summary", **kw):
    return {"url": url, "type": typ, "checked": checked, "supports": "x", "accessed": "2026-11-30", **kw}


def cls(claim):
    status, _, probs = S.verdict(claim)
    return S.evidence_class(claim, status), status, probs


class EvidenceClasses(unittest.TestCase):
    def test_official_needs_an_inspected_page(self):
        c = {"claim": "x", "evidence": [ev("https://www.rockstargames.com/VI", "official", "direct")]}
        self.assertEqual(cls(c)[0], "official")
        c2 = {"claim": "x", "evidence": [ev("https://www.rockstargames.com/VI", "official", "search-summary")]}
        self.assertNotEqual(cls(c2)[0], "official")

    def test_first_party_only_for_our_own_products(self):
        ours = {"claim": "the map has 52 pins", "kind": "first-party",
                "evidence": [ev("https://vicereplay.com/guides/gta-6-map-leonida-places/", "first-party", "direct")]}
        self.assertEqual(cls(ours)[:2], ("first-party", "confirmed"))
        game = {"claim": "the crab is in Gullet Marsh", "kind": "game",
                "evidence": [ev("https://vicereplay.com/guides/gta-6-map-leonida-places/", "first-party", "direct")]}
        c, status, probs = cls(game)
        self.assertEqual((c, status), ("unverified", "unsupported"))
        self.assertTrue(any("only verifies claims about our own products" in p for p in probs))

    def test_first_party_needs_a_direct_read(self):
        ours = {"claim": "x", "kind": "first-party",
                "evidence": [ev("https://vicereplay.com/progress/", "first-party", "search-summary")]}
        self.assertNotEqual(cls(ours)[1], "confirmed")

    def test_same_origin_repeats_count_once(self):
        c = {"claim": "x", "evidence": [ev("https://a.com/1", checked="direct"), ev("https://a.com/2", checked="direct")]}
        self.assertNotIn(cls(c)[0], ("corroborated", "official"))   # one site = one source
        c2 = {"claim": "x", "evidence": [ev("https://a.com/1", checked="direct"), ev("https://b.com/2", checked="direct", copies="https://a.com/1")]}
        self.assertNotIn(cls(c2)[0], ("corroborated", "official"))   # a copy adds nothing

    def test_corroborated_reported_disputed(self):
        corr = {"claim": "x", "evidence": [ev("https://ign.com/a", checked="direct"), ev("https://gamespot.com/b", checked="direct")]}
        self.assertEqual(cls(corr)[0], "corroborated")   # owner Dec 2: 2 qualifying sources, both read directly
        half = {"claim": "x", "evidence": [ev("https://ign.com/a", checked="direct"), ev("https://gamespot.com/b")]}
        self.assertNotEqual(cls(half)[0], "corroborated")   # a search summary is a lead, never the second source
        rep = {"claim": "x", "kind": "reporting", "evidence": [ev("https://ign.com/a"), ev("https://polygon.com/b")]}
        self.assertEqual(cls(rep)[0], "reported")
        game = dict(rep, kind="game")  # Dec 1: a gameplay claim on search summaries only is held as unverified
        self.assertEqual(cls(game)[0], "unverified")
        dis = {"claim": "x", "evidence": [ev("https://ign.com/a", checked="direct"), ev("https://polygon.com/b", contradicts=True)]}
        self.assertEqual(cls(dis)[0], "disputed")

    def test_gameplay_verified_needs_a_complete_test(self):
        c = {"claim": "x", "evidence": [{"type": "first-hand", "url": "local", "checked": "direct", "supports": "x", "test": {}}]}
        self.assertNotEqual(cls(c)[0], "gameplay-verified")   # incomplete record = no test

    def test_hedge_never_makes_an_unverified_material_claim_publishable(self):
        ep = {"claims": [{"claim": "secret car", "material": True, "wording": "hedged", "keywords": ["secret car"],
                          "evidence": [ev("https://fandom.com/x", "wiki")]}],
              "short": [{"text": "Reportedly there's a secret car"}]}
        r = S.evaluate(ep)
        self.assertTrue(r["blockers"])
        self.assertEqual(r["claims"][0]["class"], "unverified")

    def test_every_class_is_known(self):
        self.assertEqual(S.CLASSES, ("official", "first-party", "gameplay-verified", "corroborated", "reported",
                                     "disputed", "unverified"))

    def test_access_dates_and_limitations_are_advised(self):
        c = {"claim": "x", "evidence": [{"url": "https://ign.com/a", "type": "news", "checked": "direct", "supports": "x"}]}
        adv = S.record_advice(c)
        self.assertTrue(any("access date" in a for a in adv))
        self.assertTrue(any("limitations" in a for a in adv))


if __name__ == "__main__":
    unittest.main()
