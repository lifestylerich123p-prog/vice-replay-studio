import unittest

from studio import oppscore as o

C = {"key": "fishing-spots", "family": "money", "status": "verified", "claim_status": "community-found",
     "sources": ["https://www.pcgamer.com/fishing", "https://games.gg/fishing"], "search": ["gta 6 fishing", "gta 6 pescar"], "keywords": ["fishing"]}


class OppScore(unittest.TestCase):
    def test_missing_data_is_left_out_not_zero(self):
        s, cov = o.score({"search": None, "freshness": 1.0, "history": None, "usefulness": 1.0, "competition": None,
                          "website": None, "monetization": 0.0}, o.DEFAULT_W)
        self.assertEqual(cov, 40)
        self.assertEqual(s, 88)

    def test_search_match_needs_the_topic_word(self):
        yt = {"en": [{"insightTrafficSourceDetail": "gta 6", "views": 5000},
                     {"insightTrafficSourceDetail": "gta 6 fishing spots", "views": 300}], "es": []}
        f = o.search_factor(C, "en", yt, {"en": [], "es": []})
        self.assertAlmostEqual(f, round(min(1.0, __import__("math").log10(301) / 3.5), 2))
        self.assertIsNone(o.search_factor(C, "es", yt, {"en": [], "es": []}))
        bl = {"fishing spots": {"langs": ["es"], "examples": ["gta 6 donde pescar fishing"], "days": ["d1", "d2"],
                                "hits": {"d1": 2}}}
        self.assertEqual(o.search_factor(C, "es", yt, {"en": [], "es": []}, bl), 0.6)

    def test_gates_and_duplicates(self):
        self.assertTrue(o.gate(C, ["gta6-fishing-pays"]).startswith("COVERED by gta6-fishing-pays"))
        self.assertEqual(o.gate(C, ["gta6-shoe-store-where"]), "READY")
        self.assertTrue(o.gate(dict(C, status="idea", sources=[]), []).startswith("RESEARCH_REQUIRED"))

    def test_capture_leads_are_never_research_targets_or_ready(self):
        # owner Dec 6: the Spanish settings Shorts wait for the owner's capture and never hold up regular production
        g = o.gate(dict(C, needs_capture=True, status="pending_capture"), [])
        self.assertTrue(g.startswith("WAITS_FOR_CAPTURE"))
        self.assertFalse(g.startswith("RESEARCH_REQUIRED"))   # scouts research RESEARCH_REQUIRED topics: not these
        self.assertEqual(o.gate(C, []), "READY")             # the same topic without the flag is unaffected


class Predictions(unittest.TestCase):
    def test_evaluate_needs_enough_data_and_keeps_languages_apart(self):
        import tempfile
        from pathlib import Path
        o.ACC = Path(tempfile.mkdtemp()) / "acc.json"
        preds = [{"lang": "en", "slug": f"s{i}", "score": i * 10, "factors": {"search": i / 10}} for i in range(10)]
        audit = {"en": {"shorts": [{"id": f"v{i}", "at_72h": i * 100} for i in range(10)]}, "es": {"shorts": []}}
        regs = {"en": {f"v{i}": {"slug": f"s{i}"} for i in range(10)}, "es": {}}
        r = o.evaluate(preds, audit, regs)
        self.assertEqual(r["en"]["n"], 10)
        self.assertEqual(r["en"]["score_vs_views_72h"], 1.0)
        self.assertTrue(r["en"]["verdict"].startswith("exploratory"))
        self.assertTrue(r["es"]["verdict"].startswith("insufficient"))
        r2 = o.evaluate(preds[:3], audit, regs)
        self.assertTrue(r2["en"]["verdict"].startswith("insufficient"))


class CoveredByDec8(unittest.TestCase):
    """Dec 8: covered topics were offered as READY ('garages' vs gta6-garage-locations, 'vehicle-ownership' vs
    gta6-keep-stolen-car); singular stems and an explicit per-language covered_by now catch them."""

    def test_plural_key_matches_singular_slug(self):
        self.assertEqual(o.covered_by({"key": "garages"}, ["gta6-garage-locations"]), "gta6-garage-locations")

    def test_spanish_titles_find_spanish_episodes_behind_an_english_key(self):
        # Dec 24: es-hurricane-unlock and es-bank-limit-deposit stayed READY although both Shorts were finished
        slugs = {"gta6-huracanes-desbloquear-es": {"es"}, "gta6-guardar-dinero-banco-es": {"es"}, "gta6-whistle-how": {"en"}}
        c = {"key": "es-hurricane-unlock", "topic": "Cómo desbloquear los huracanes en GTA 6 #GTA6"}
        self.assertEqual(o.duplicate(c, slugs, "es"), ("POSSIBLE", "gta6-huracanes-desbloquear-es"))
        c = {"key": "es-map-fog-reveal", "topic": "Cómo desbloquear el mapa de GTA 6 rápido #GTA6"}
        self.assertEqual(o.duplicate(c, slugs, "es"), (None, None))  # one shared word is not a duplicate

    def test_explicit_covered_by_is_per_language(self):
        c = {"key": "safehouses", "covered_by": {"es": "gta6-comprar-casas-es"}}
        slugs = ["gta6-comprar-casas-es"]
        self.assertEqual(o.covered_by(c, slugs, "es"), "gta6-comprar-casas-es")
        self.assertIsNone(o.covered_by(c, slugs, "en"))

    def test_explicit_slug_must_exist(self):
        self.assertIsNone(o.covered_by({"key": "zzzz", "covered_by": "gta6-missing"}, ["gta6-other"]))

    def test_gate_reports_covered_for_the_language(self):
        c = {"key": "vehicle-ownership", "covered_by": {"en": "gta6-keep-stolen-car"}}
        self.assertTrue(o.gate(c, ["gta6-keep-stolen-car"], "en").startswith("COVERED by gta6-keep-stolen-car"))


class LanguageAwareDuplicatesDec23(unittest.TestCase):
    """Dec 23 (upgrade scan TOPIC-1): the only READY topic (safehouses EN) was already published as gta6-buy-houses,
    a Spanish-only Short marked English topics COVERED, and a shared word ('jewelry') hid the robbery gap as COVERED.
    Duplicates are now checked per language; a partial match is held as POSSIBLE DUPLICATE (never READY)."""
    V = {"family": "money", "status": "verified", "claim_status": "community-found",
         "sources": ["https://www.pcgamer.com/x", "https://games.gg/y"]}

    def test_spanish_only_episode_never_covers_english(self):
        slugs = {"gta6-bad-bunny-radio-es": {"es"}}
        self.assertIsNone(o.covered_by({"key": "radio-songs-list"}, slugs, "en"))
        self.assertFalse(o.gate(dict(self.V, key="radio-songs-list"), slugs, "en").startswith(("COVERED", "POSSIBLE")))
        self.assertTrue(o.gate(dict(self.V, key="radio-songs-list"), slugs, "es").startswith("POSSIBLE DUPLICATE: check"))

    def test_bare_slug_list_knows_the_es_suffix(self):
        slugs = ["gta6-ocelot-jugular-es", "gta6-ocelot-jugular-where"]
        self.assertEqual(o.covered_by({"key": "ocelot-jugular-where"}, slugs, "en"), "gta6-ocelot-jugular-where")
        self.assertEqual(o.covered_by({"key": "ocelot-jugular-where"}, slugs, "es"), "gta6-ocelot-jugular-es")

    def test_partial_match_is_held_not_ready_until_checked(self):
        c = dict(self.V, key="jewelry-store-rob-how")
        self.assertEqual(o.gate(c, []), "READY")                     # the same topic with nothing like it made
        g = o.gate(c, ["gta6-sell-jewelry-where"], "en")
        self.assertTrue(g.startswith("POSSIBLE DUPLICATE: check gta6-sell-jewelry-where"), g)
        self.assertIsNone(o.covered_by(c, ["gta6-sell-jewelry-where"], "en"))
        # a recorded check that the episode is a different topic releases it; an explicit cover still wins
        self.assertEqual(o.gate(dict(c, distinct_from=["gta6-sell-jewelry-where"]), ["gta6-sell-jewelry-where"], "en"), "READY")
        self.assertTrue(o.gate(dict(c, distinct_from=["gta6-sell-jewelry-where"], covered_by="gta6-sell-jewelry-where"),
                               ["gta6-sell-jewelry-where"], "en").startswith("COVERED"))

    def test_every_key_word_in_the_slug_is_a_cover(self):
        self.assertTrue(o.gate(dict(self.V, key="bank-vault-how"), ["gta6-bank-vault-how"], "en").startswith("COVERED"))
        self.assertTrue(o.gate(dict(self.V, key="fast-travel-skip"), ["gta6-fast-travel-skip"], "es").startswith("COVERED"))

    def test_explicit_cover_for_english_houses(self):
        c = dict(self.V, key="safehouses", covered_by={"es": "gta6-comprar-casas-es", "en": "gta6-buy-houses"})
        slugs = {"gta6-buy-houses": {"en"}, "gta6-comprar-casas-es": {"es"}}
        self.assertTrue(o.gate(c, slugs, "en").startswith("COVERED by gta6-buy-houses"))
        self.assertTrue(o.gate(c, slugs, "es").startswith("COVERED by gta6-comprar-casas-es"))

    def test_id_like_keys_match_on_their_topic_not_their_id(self):
        # dec1-lead-1 was 'COVERED by gta6-vs-gta5-leads' through the word 'lead' of its id
        c = {"key": "dec1-lead-1", "topic": "Kenton's treasures / sunken treasure hunt (new angle: metal detector)"}
        kind, slug = o.duplicate(c, ["gta6-sunken-treasure", "gta6-vs-gta5-leads"], "en")
        self.assertEqual((kind, slug), ("POSSIBLE", "gta6-sunken-treasure"))
        self.assertEqual(o.duplicate({"key": "dec6-en-9", "topic": "zzz qqq"}, ["gta6-vs-gta5-leads"], "en"), (None, None))

    def test_episode_langs(self):
        import json
        import tempfile
        from pathlib import Path
        with tempfile.TemporaryDirectory() as d:
            p = Path(d)
            (p / "gta6-a-es.json").write_text(json.dumps({"title": "x"}))
            (p / "gta6-b.json").write_text(json.dumps({"es_only": True, "short_title": "English words"}))
            (p / "gta6-c.json").write_text(json.dumps({"title": "c", "short_es": {"title": "c es"}}))
            (p / "gta6-d.json").write_text(json.dumps({"title": "d"}))
            (p / "gta6-e.json").write_text(json.dumps({"title": "e", "es_only": False}))
            got = o.episode_langs(p, es_uploads={"gta6-e"})
        self.assertEqual(got, {"gta6-a-es": {"es"}, "gta6-b": {"es"}, "gta6-c": {"en", "es"}, "gta6-d": {"en"},
                               "gta6-e": {"en", "es"}})

    def test_spanish_backlog_is_ranked_for_spanish_only(self):
        c = dict(self.V, key="dec1-es-9", topic="Lugares para pescar", rank_langs=["es"])
        rows = o.rank([c], ({"en": [], "es": []}, {"en": [], "es": []}, [], [], {}), fetch=None)
        self.assertEqual([r["lang"] for r in rows], ["es"])

    def test_ranking_regressions_on_fixed_candidates(self):
        """The Dec 22 ranking mistakes, on fixed copies of the candidates and episode languages (upgrade review Dec 23:
        the first version read the live candidates file, so marking one produced would have failed the gate's suite)."""
        cands = [
            {"key": "safehouses", "keywords": ["buy a house", "buy houses", "casas", "comprar casas", "safehouse"],
             "search": ["can you buy houses in gta 6"], "covered_by": {"es": "gta6-comprar-casas-es", "en": "gta6-buy-houses"}},
            {"key": "go-to-jail", "keywords": ["jail", "busted", "cárcel"], "covered_by": {"en": "gta6-busted-what-you-lose"}},
            {"key": "radio-songs-list", "keywords": ["radio", "songs", "canciones"]},
            {"key": "jewelry-store-rob-how", "keywords": ["jewelry store", "joyería"], "distinct_from": ["gta6-sell-jewelry-where"]},
            {"key": "dec1-lead-2", "topic": "Safes and safe cracking"},
            {"key": "ocelot-jugular-where", "keywords": ["ocelot", "jugular", "bloodless jugular"]},
        ]
        slugs = {"gta6-buy-houses": {"en"}, "gta6-comprar-casas-es": {"es"}, "gta6-busted-what-you-lose": {"en"},
                 "gta6-bad-bunny-radio-es": {"es"}, "gta6-sell-jewelry-where": {"en", "es"}, "gta6-vs-gta5-leads": {"en", "es"},
                 "gta6-ocelot-jugular-es": {"es"}, "gta6-ocelot-jugular-where": {"en"}}
        g = {c["key"]: o.gate(c, slugs, "en") for c in cands}
        self.assertTrue(g["safehouses"].startswith("COVERED by gta6-buy-houses"), g["safehouses"])
        self.assertTrue(g["go-to-jail"].startswith("COVERED by gta6-busted-what-you-lose"), g["go-to-jail"])
        self.assertNotIn("gta6-bad-bunny-radio-es", g["radio-songs-list"])
        self.assertNotIn("gta6-sell-jewelry-where", g["jewelry-store-rob-how"])
        self.assertNotIn("gta6-vs-gta5-leads", g["dec1-lead-2"])
        self.assertNotIn("-es ", g["ocelot-jugular-where"] + " ")
        self.assertTrue(o.gate(cands[0], slugs, "es").startswith("COVERED by gta6-comprar-casas-es"))


class PlatformFamilyDec23(unittest.TestCase):
    """Dec 23 (owner: track GTA 6 on PC, decision pc-coverage-dec23): a PC Remote Play how-to scores as a tutorial,
    fully useful, with no monetization weight; never as "hardware" (a ranking with monetization 1.0)."""

    PC = {"key": "pc-remote-play-how", "family": "platform", "status": "RESEARCH_REQUIRED",
          "search": ["how to play gta 6 on pc", "como jugar gta 6 en pc"], "keywords": ["remote play pc"]}

    def test_platform_family_tables(self):
        self.assertEqual(o.USEFUL["platform"], 1.0)
        self.assertEqual(o.MONEY["platform"], 0.0)
        self.assertEqual(o.CATEGORY["platform"], "tutorial")
        self.assertEqual(o.CATEGORY["platform"], o.CATEGORY["activities"])
        self.assertNotEqual(o.CATEGORY["platform"], o.CATEGORY["hardware"])

    def test_platform_row_scores_as_a_tutorial_with_no_money(self):
        patterns = {"en": {"category": {"tutorial": {"views": 400, "n": 5}, "ranking": {"views": 100, "n": 5},
                                        "location": {"views": 200, "n": 5}}}}
        rows = o.rank([self.PC], ({"en": [], "es": []}, {"en": [], "es": []}, [], [], patterns), fetch=None)
        en = next(r for r in rows if r["lang"] == "en")
        self.assertEqual(en["factors"]["usefulness"], 1.0)
        self.assertEqual(en["factors"]["monetization"], 0.0)
        self.assertEqual(en["factors"]["history"], o.history_factor(dict(self.PC, family="activities"), "en", patterns))
        self.assertNotEqual(en["factors"]["history"], o.history_factor(dict(self.PC, family="hardware"), "en", patterns))
        hw = next(r for r in o.rank([dict(self.PC, family="hardware")], ({"en": [], "es": []}, {"en": [], "es": []},
                                                                          [], [], patterns), fetch=None) if r["lang"] == "en")
        self.assertEqual(hw["factors"]["monetization"], 1.0)   # why the PC how-to must never be filed as hardware

    def test_never_promote_backlog_topics_are_not_demand(self):
        c = {"key": "free-ps5", "search": ["gta 6 free ps5"], "keywords": ["free on ps5"]}
        bl = {"free ps5": {"langs": ["en"], "examples": ["how do you get gta 6 for free on ps5"], "days": ["d1", "d2"],
                           "hits": {"d1": 1, "d2": 1}}}
        none = {"en": [], "es": []}
        self.assertEqual(o.search_factor(c, "en", none, none, bl), 0.6)
        bl["free ps5"]["never_promote"] = "scam intent"
        self.assertIsNone(o.search_factor(c, "en", none, none, bl))


class FreshSearchTermsDec23(unittest.TestCase):
    """Dec 23 (upgrade scan TOPIC-3): Spanish search terms came only from growth-audit.json (Dec 9); the newest list
    (analytics-es.json, refreshed daily) wins, growth-audit stays the fallback."""

    def _dir(self, files):
        import json
        import tempfile
        from pathlib import Path
        d = Path(tempfile.mkdtemp())
        for name, data in files.items():
            (d / name).write_text(json.dumps(data))
        return d

    def test_newest_list_per_language(self):
        ga = {"es": {"at": "2026-12-09T18:14+00:00", "search_terms": [{"insightTrafficSourceDetail": "old", "views": 1}]},
              "en": {"at": "2026-12-09T18:14+00:00", "search_terms": [{"insightTrafficSourceDetail": "old en", "views": 1}]}}
        es = {"to": "2026-12-22", "search_terms": [{"insightTrafficSourceDetail": "lugares para meditar gta 6", "views": 16}]}
        en = {"to": "2026-12-22", "terms": [{"insightTrafficSourceDetail": "gta 6 shoe store", "views": 65}]}
        yt, src = o.newest_search_terms(self._dir({"growth-audit.json": ga, "analytics-es.json": es, "search-terms.json": en}))
        self.assertEqual(yt["es"][0]["insightTrafficSourceDetail"], "lugares para meditar gta 6")
        self.assertIn("analytics-es.json", src["es"])
        self.assertEqual(yt["en"][0]["views"], 65)
        old = dict(es, to="2026-12-01")
        yt, src = o.newest_search_terms(self._dir({"growth-audit.json": ga, "analytics-es.json": old}))
        self.assertEqual(yt["es"][0]["insightTrafficSourceDetail"], "old")       # the fresher fallback
        self.assertIn("growth-audit.json", src["es"])
        yt, src = o.newest_search_terms(self._dir({}))
        self.assertEqual((yt, src), ({"en": [], "es": []}, {"en": "none", "es": "none"}))   # no data: n/a, not zero

    def test_spanish_search_factor_uses_the_new_terms(self):
        c = {"key": "meditation-spots", "keywords": ["meditar"], "search": ["lugares para meditar gta 6"]}
        yt = {"en": [], "es": [{"insightTrafficSourceDetail": "lugares para meditar gta 6", "views": 16}]}
        self.assertIsNotNone(o.search_factor(c, "es", yt, {"en": [], "es": []}))


class EvaluateHonestyDec23(unittest.TestCase):
    """Dec 23 (upgrade scan round 2 DH-4): evaluate() paired a re-recorded topic twice, turned missing scores/factors into
    0 (against its own "n/a, not counted as zero" rule) and said nothing about a growth audit frozen at Dec 9 that
    didn't hold 4 of the 6 uploaded predictions."""
    NOW = __import__("datetime").datetime(2026, 12, 23, 14, 0, tzinfo=__import__("datetime").timezone.utc)

    def setUp(self):
        import tempfile
        from pathlib import Path
        self._acc = o.ACC
        tmp = tempfile.TemporaryDirectory()                # Dec 23 (round 2 review): removed after each test
        self.addCleanup(tmp.cleanup)
        self.tmp = Path(tmp.name)
        o.ACC = self.tmp / "acc.json"                      # never the live prediction-accuracy.json

    def tearDown(self):
        o.ACC = self._acc

    def data(self, n=10):
        preds = [{"at": "2026-12-01T10:00", "lang": "en", "slug": f"s{i}", "score": i * 10,
                  "factors": {"search": i / 10 if i >= 3 else None, "history": None, "usefulness": 1.0}} for i in range(n)]
        audit = {"en": {"at": "2026-12-22T18:00+00:00", "shorts": [{"id": f"v{i}", "at_72h": i * 100} for i in range(n)]},
                 "es": {"at": "2026-12-22T18:00+00:00", "shorts": []}}
        regs = {"en": {f"v{i}": {"slug": f"s{i}"} for i in range(n)}, "es": {}}
        return preds, audit, regs

    def test_factor_is_correlated_only_where_it_exists(self):
        preds, audit, regs = self.data(11)
        r = o.evaluate(preds, audit, regs, now=self.NOW)["en"]
        self.assertEqual(r["n"], 11)
        self.assertEqual(r["factors_n"], {"search": 8, "usefulness": 11})   # 3 pairs without search are left out
        self.assertEqual(r["factors_vs_views_72h"]["search"], 1.0)
        self.assertNotIn("history", r["factors_vs_views_72h"])            # no data at all: not a factor of zeros
        preds, audit, regs = self.data(10)                                # search on 7 pairs only: below MIN_N
        r = o.evaluate(preds, audit, regs, now=self.NOW)["en"]
        self.assertEqual(r["factors_vs_views_72h"]["search"], "n<8")

    def test_missing_score_is_left_out_and_duplicates_count_once(self):
        preds, audit, regs = self.data(9)
        preds[0] = dict(preds[0], score=None)
        preds.append(dict(preds[5], at="2026-12-02T10:00", score=55))     # s5 re-recorded: the latest one counts
        r = o.evaluate(preds, audit, regs, now=self.NOW)["en"]
        self.assertEqual((r["n"], r["score_missing"]), (8, 1))
        self.assertTrue(r["verdict"].startswith("exploratory"))
        self.assertFalse(r["audit_stale"])

    def test_stale_audit_and_uploads_it_lacks_are_reported(self):
        preds, audit, regs = self.data(3)
        regs["en"]["v9"] = {"slug": "gta6-new"}
        preds.append({"at": "2026-12-15T10:00", "lang": "en", "slug": "gta6-new", "score": 70, "factors": {}})
        audit = {"en": dict(audit["en"], at="2026-12-09T18:14+00:00"), "es": {}}
        r = o.evaluate(preds, audit, regs, now=self.NOW)
        en = r["en"]
        self.assertEqual((en["uploaded_not_in_audit"], en["uploaded_not_in_audit_slugs"]), (1, ["gta6-new"]))
        self.assertTrue(en["audit_stale"])
        self.assertEqual(en["audit_at"], "2026-12-09T18:14+00:00")
        self.assertIn("1 uploaded prediction(s) aren't in the growth audit; growth audit 2026-12-09 18:14 UTC, 13.8 d old: "
                      "STALE", en["verdict"])
        self.assertIn("python -m studio.growth", en["verdict"])
        self.assertEqual(r["es"]["audit_at"], "unknown")                   # no "at": said, never a crash

    def test_insufficient_verdict_names_a_stale_audit_whatever_the_cause(self):
        """Dec 23 (round 2 review, DH-4-a): a stale audit holding every uploaded prediction (too few pairs) was a plain
        'insufficient'; a fresh audit missing a new upload says so without calling the audit stale."""
        preds, audit, regs = self.data(3)
        stale = {"en": dict(audit["en"], at="2026-12-09T18:14+00:00"), "es": {}}
        en = o.evaluate(preds, stale, regs, now=self.NOW)["en"]
        self.assertEqual(en["uploaded_not_in_audit"], 0)
        self.assertTrue(en["verdict"].startswith("insufficient (n=3 < 8)"), en["verdict"])
        self.assertIn("13.8 d old: STALE", en["verdict"])
        self.assertIn("python -m studio.growth", en["verdict"])
        self.assertNotIn("aren't in the growth audit", en["verdict"])
        regs["en"]["v9"] = {"slug": "gta6-new"}
        preds.append({"at": "2026-12-22T10:00", "lang": "en", "slug": "gta6-new", "score": 70, "factors": {}})
        en = o.evaluate(preds, audit, regs, now=self.NOW)["en"]                # audit 20 h old: current
        self.assertIn("1 uploaded prediction(s) aren't in the growth audit yet", en["verdict"])
        self.assertNotIn("STALE", en["verdict"])

    def test_history_source_names_the_audit_age(self):
        import json
        d = self.tmp / "learn"
        d.mkdir()
        (d / "growth-audit.json").write_text(json.dumps({"en": {"at": "2026-12-09T18:14+00:00"}, "es": {}}))
        src = o.history_source(d, now=self.NOW)
        self.assertIn("13.8 d old: STALE", src["en"])
        self.assertIn("date unknown", src["es"])
        self.assertTrue(o.history_source(self.tmp)["en"].startswith("unavailable"))   # no growth-audit.json there


# Dec 23 (round 2 review, TEST-a): the guard comes last, so running this file directly runs every class
if __name__ == "__main__":
    unittest.main()
