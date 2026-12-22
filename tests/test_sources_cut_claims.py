"""Dec 22 fault audit (F2, F5, F7, F1 code part): the gate's claim checks see every wording of a cut claim (its variants,
accents, curly quotes, tags), every word on a card and in every Short of an episode, and the Spanish lines of a claim."""
import json
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from studio import sources


def registry(*claims):
    d = Path(tempfile.mkdtemp())
    f = d / "cut-claims.json"
    f.write_text(json.dumps({"claims": list(claims)}, ensure_ascii=False))
    return f


TWICE = {"phrase": "twice the size of Los Santos", "variants": ["el doble que Los Santos"]}
DRAIN = {"phrase": "storm drain", "variants": ["desagüe"]}
JETS = {"phrase": "north half of the base", "keywords": ["north half", "Mile Zero"]}


class CutClaimVariants(unittest.TestCase):
    """F2: cut_phrases() returned only "phrase", so a cut claim passed in its recorded Spanish wording."""

    def test_variant_in_text_es_blocks_the_gate(self):
        ep = {"claims": [], "short": [{"text": "Vice City is big.", "text_es": "Vice City es el doble que Los Santos."}]}
        with mock.patch.object(sources, "CUT_FILE", registry(TWICE), create=True):
            blocks = sources.evaluate(ep)["blockers"]
        self.assertTrue(any("short[0].text_es repeats a cut claim" in b for b in blocks), blocks)

    def test_accents_quotes_and_tags_do_not_hide_a_cut_claim(self):
        reg = registry({"phrase": "Benny Moré"}, {"phrase": "tracker can't be removed"}, {"phrase": "pays <b>$500</b>"})
        cases = ["Suena Benny More en la radio.", "The tracker can’t be removed.", "The first hunt pays $500.",
                 "BENNY MORÉ", "the tracker can't\n be  removed"]
        with mock.patch.object(sources, "CUT_FILE", reg, create=True):
            for text in cases:
                with self.subTest(text=text):
                    self.assertTrue(sources.evaluate({"claims": [], "short": [{"text": text}]})["blockers"])
            self.assertEqual(sources.evaluate({"claims": [], "short": [{"text": "Benny plays more."}]})["blockers"], [])

    def test_variant_in_a_render_is_caught(self):
        v = Path(tempfile.mkdtemp()) / "x-short-es.mp4"
        v.write_bytes(b"v")
        v.with_suffix(".timings.json").write_text(json.dumps([{"text": "", "text_es": "Está en un desagüe."}]))
        with mock.patch.object(sources, "CUT_FILE", registry(DRAIN), create=True):
            probs = sources.rendered_claim_problems({}, v)
        self.assertTrue(any("timings.json[0].text_es" in p for p in probs), probs)

    def test_cut_phrases_include_variants(self):
        dup = {"phrase": "Storm  Drain", "variants": ["desague"]}  # same words after normalizing: listed once
        with mock.patch.object(sources, "CUT_FILE", registry(TWICE, DRAIN, dup), create=True):
            self.assertEqual(sources.cut_phrases(), ["twice the size of Los Santos", "el doble que Los Santos",
                                                     "storm drain", "desagüe"])


class CutClaimKeywords(unittest.TestCase):
    """F1 (code): an entry's optional "keywords" catch a paraphrase with the strict website rule."""

    def test_keywords_catch_other_wording_and_a_lone_keyword_does_not(self):
        hit = sources.cut_hits("Fighter jets are parked in the north half of Mile Zero Air Station.", [], [JETS])
        self.assertEqual(hit, ["north half of the base (keywords north half + mile zero)"])
        self.assertEqual(sources.cut_hits("Mile Zero Air Station is on Goose Key.", [], [JETS]), [])

    def test_keywords_reach_the_gate(self):
        ep = {"claims": [], "short": [{"text": "The jets sit in the north half of Mile Zero."}]}
        with mock.patch.object(sources, "CUT_FILE", registry(JETS), create=True):
            self.assertTrue(any("keywords" in b for b in sources.evaluate(ep)["blockers"]))

    def test_a_phrase_hit_is_reported_once(self):
        self.assertEqual(sources.cut_hits("the north half of the base", ["north half of the base"], [JETS]),
                         ["north half of the base"])


class EveryWordOnScreen(unittest.TestCase):
    """F5: map labels, list items, quiz options... and multi-Short episodes were never read by the claim checks."""

    def gate(self, ep, *claims):
        with mock.patch.object(sources, "CUT_FILE", registry(*claims), create=True):
            return sources.evaluate(ep)["blockers"]

    def test_cut_claim_in_a_map_label_or_list_item_blocks(self):
        label = {"claims": [], "short": [{"text": "Find the book.",
                                          "chart": {"type": "map", "at": "Millport", "label": "New Austin book"}}]}
        self.assertTrue(any("short[0].chart.card" in b for b in self.gate(label, {"phrase": "New Austin"})))
        items = {"claims": [], "short": [{"text": "Spots.", "chart_es": {"type": "list", "title": "Lugares",
                                                                         "items": [["El desagüe", "1"]]}}]}
        self.assertTrue(any("short[0].chart_es.card" in b for b in self.gate(items, DRAIN)))

    def test_style_keys_are_not_text(self):
        ep = {"claims": [], "short": [{"text": "x", "chart": {"type": "map", "bg": "photo:media/storm-drain.jpg"}}]}
        self.assertEqual(self.gate(ep, DRAIN), [])

    def test_multi_short_segments_and_titles_are_read(self):
        ep = {"claims": [], "shorts": [{"id": "s1", "title": "GTA 6 secrets", "segments": [{"text": "Look in the storm drain."}],
                                        "es": {"title": "Secretos de GTA 6", "description": "Está en el desagüe."}}]}
        blocks = self.gate(ep, DRAIN)
        self.assertTrue(any(b.startswith("shorts[s1][0].text") for b in blocks), blocks)
        self.assertTrue(any(b.startswith("shorts[s1].description_es") for b in blocks), blocks)

    def test_unhedged_label_of_a_hedged_claim_is_flagged_unless_the_card_hedges(self):
        c = {"claim": "The Key Cloner comes in Chapter 3", "wording": "hedged", "keywords": ["Key Cloner"]}
        bare = {"short": [{"text": "Guides say you need it.", "chart": {"type": "map", "label": "Key Cloner: Chapter 3"}}]}
        self.assertTrue(any("chart.card" in p for p in sources.wording_problems(bare, c)))
        hedged = {"short": [{"text": "x", "chart": {"type": "map", "title": "Guides say", "label": "Key Cloner"}}]}
        self.assertEqual(sources.wording_problems(hedged, c), [])


class SpanishKeywords(unittest.TestCase):
    """F7: a claim with English-only keywords never had its Spanish lines hedge-checked."""
    C = {"claim": "The Key Cloner comes in Chapter 3", "material": True, "wording": "hedged",
         "keywords": ["Key Cloner", "Chapter 3"], "keywords_es": ["clonador de llaves"]}

    def test_keywords_es_are_hedge_checked(self):
        ep = {"short": [{"text": "Guides say the Key Cloner comes in Chapter 3.",
                         "text_es": "Necesitas el clonador de llaves del capítulo tres."}]}
        self.assertTrue(any("text_es states it without a hedge" in p for p in sources.wording_problems(ep, self.C)))
        ep["short"][0]["text_es"] = "Necesitas el clonador de llaves, del capítulo tres según las fuentes."
        self.assertEqual(sources.wording_problems(ep, self.C), [])

    def test_removed_claim_found_by_its_spanish_keyword(self):
        ep = {"claims_removed": [dict(self.C)], "short": [{"text": "x", "text_es": "El clonador de llaves está aquí."}]}
        self.assertTrue(sources.removed_claim_problems(ep))

    def test_gap_is_reported_until_keywords_es_exist(self):
        c = {k: v for k, v in self.C.items() if k != "keywords_es"}
        ep = {"claims": [c], "short": [{"text": "Key Cloner: Chapter 3, guides say.",
                                        "text_es": "El clonador de llaves, del capítulo tres según las fuentes."}]}
        self.assertEqual([w for _, w in sources.spanish_keyword_gaps(ep)], ["short[0]"])
        ep["claims"] = [self.C]
        self.assertEqual(sources.spanish_keyword_gaps(ep), [])


if __name__ == "__main__":
    unittest.main()
