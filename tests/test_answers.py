"""Ask Vice Replay (Dec 21): answers come only from PUBLIC Shorts whose claims are still confirmed; the narration is
written out without calls to action; nothing is guessed. The page builder is read as source (never imported: it builds
the real site checkout on import, lesson L-test-imported-site-builder)."""
import json
import re
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from studio import answers, sitelinks
from studio import sources as S

ROOT = Path(__file__).resolve().parent.parent
VID = "AbCdEfGhIj1"


def claim(status="confirmed", material=True, at="2026-12-20T10:00:00Z", publisher="Game8 (Game8 Inc.)",
          url="https://game8.co/x", **kw):
    return {"claim": "x", "material": material, "_status": status,
            "evidence": [{"url": url, "publisher": publisher, "support": "explicit",
                          "quote_verified": {"at": at, "sha": "0"}}], **kw}


def episode(claims=None, short=None):
    return {"claims": [claim()] if claims is None else claims,
            "short": short or [{"text": "The crab is at the pier.", "text_es": "El cangrejo está en el muelle."},
                               {"text": "Go at night and look under the boards.",
                                "text_es": "Ve de noche y mira bajo las tablas."}]}


class AnswersTest(unittest.TestCase):
    def setUp(self):
        self.d = tempfile.TemporaryDirectory()
        self.root = Path(self.d.name)
        (self.root / "episodes").mkdir()
        patches = [mock.patch.object(S, "verdict", lambda c: (c.get("_status", "confirmed"), "high", [])),
                   mock.patch.object(answers, "PIN_VIDEOS", self.root / "pins.json")]
        for p in patches:
            p.start()
            self.addCleanup(p.stop)
        self.addCleanup(self.d.cleanup)

    def run_build(self, ep, rec=None, public=True, lang="en", cut=()):
        (self.root / "episodes" / "crab-where.json").write_text(json.dumps(ep))
        r = {"slug": "crab-where", "item": "short", "title": "GTA 6 giant crab location 🦀 #gta6",
             "uploaded": "2026-12-19T12:00:00Z", **(rec or {})}
        return answers.build(self.root, {lang: {VID} if public else set()}, {lang: {VID: r}},
                             None if cut is None else list(cut))

    def test_public_confirmed_short_becomes_an_answer(self):
        entries, skipped = self.run_build(episode())
        self.assertEqual(skipped, [])
        e = entries[0]
        self.assertEqual(e["q"], "GTA 6 giant crab location")
        self.assertEqual(e["topic"], "where")
        self.assertEqual(e["sources"], [{"name": "Game8", "url": "https://game8.co/x"}])  # publisher note cut
        self.assertEqual(e["checked"], "2026-12-20T10:00:00Z")
        self.assertEqual(answers.problems(entries), [])

    def log(self, *rows):
        (self.root / "content" / "learn").mkdir(parents=True, exist_ok=True)
        (self.root / "content" / "learn" / "corrections-log.jsonl").write_text(
            "".join(json.dumps(r) + "\n" for r in rows))

    def test_a_corrected_short_is_left_out(self):
        """Dec 24: the answers page still said Randy's Thrax is 'in Chapter 3' after the public Short got its correction."""
        self.log({"fact": "crab-hour", "assets": [f"{VID} (our comment corrected)", "/guides/crab/"]})
        entries, skipped = self.run_build(episode())
        self.assertEqual(entries, [])
        self.assertIn("corrected after publishing: crab-hour", skipped[0][3])

    def test_a_correction_elsewhere_or_marked_fine_keeps_the_answer(self):
        self.log({"fact": "other-video", "assets": ["ZZZZZZZZZZZ", "episodes/crab-where.json", "x" + VID]},
                 {"fact": "title-only", "assets": [VID], "answer_ok": "only the title was wrong"})
        entries, _ = self.run_build(episode())
        self.assertEqual(len(entries), 1)

    def test_no_live_answer_comes_from_a_corrected_short(self):
        fixed = answers.corrected(ROOT)
        self.assertIn("7XLSoKyp8vE", fixed)  # the Thrax Short of Dec 24: proves the real log is read
        self.assertEqual([e["slug"] for e in answers.build()[0] if e["video"] in fixed], [])

    def test_exclusions_are_reported_never_guessed(self):
        cases = [({"hidden": True}, episode(), True, (), "hidden"),
                 ({"retired": True}, episode(), True, (), "retired"),
                 ({}, episode(), False, (), "not public on YouTube"),
                 ({}, episode(claims=[]), True, (), "no claims ledger"),
                 ({}, episode(claims=[claim("reported")]), True, (), "claim not confirmed"),
                 ({}, episode(claims=[claim(at=None)]), True, (), "no check date"),
                 ({"title": "GTA 6 map quiz: name these places"}, episode(), True, (), "a quiz"),
                 ({}, episode(), True, ("under the boards",), "cut claim"),
                 ({}, episode(short=[{"text": "The crab is at the pier."}]), True, (), "too little narration")]
        for rec, ep, public, cut, why in cases:
            with self.subTest(why=why):
                entries, skipped = self.run_build(ep, rec, public, cut=cut)
                self.assertEqual(entries, [])
                self.assertIn(why, skipped[0][3])

    def test_unconfirmed_minor_claim_is_left_out_but_does_not_block(self):
        ep = episode(claims=[claim(), claim("reported", material=False, url="https://example.com/y")])
        entries, _ = self.run_build(ep)
        self.assertEqual([s["url"] for s in entries[0]["sources"]], ["https://game8.co/x"])

    def test_never_looser_than_the_gate(self):
        # the gate (sources.evaluate) still reads a claim marked superseded_by, so the answers page does too
        ep = episode(claims=[claim(), claim("reported", superseded_by="c2", wording="hedged")])
        entries, skipped = self.run_build(ep)
        self.assertEqual(entries, [])
        self.assertIn("(gate)", skipped[0][3])

    def test_shop_links_and_first_party_never_shown_as_sources(self):
        ep = episode(claims=[claim(), claim(url="https://vicereplay.com/guides/x/", publisher="Vice Replay")])
        ep["claims"][1]["evidence"][0]["type"] = "first-party"
        entries, _ = self.run_build(ep)
        self.assertEqual(len(entries[0]["sources"]), 1)
        bad = dict(entries[0], sources=[{"name": "A", "url": "https://www.amazon.com/dp/x"}])
        self.assertTrue(answers.problems([bad]))

    def test_spanish_uses_the_spanish_narration(self):
        entries, _ = self.run_build(episode(), {"title": "Dónde está el cangrejo gigante en GTA 6"}, lang="es")
        self.assertEqual(entries[0]["lines"][0], "El cangrejo está en el muelle.")
        self.assertEqual(entries[0]["topic"], "where")

    def test_accented_cut_phrase_is_found_in_the_narration(self):
        # Dec 22 (audit WEB-5): the narration was accent-stripped but the phrase wasn't ('benny moré' never matched)
        entries, skipped = self.run_build(episode(), {"title": "Dónde está el cangrejo gigante en GTA 6"}, lang="es",
                                          cut=("cangrejo está en el muelle",))
        self.assertEqual(entries, [])
        self.assertIn("cut claim", skipped[0][3])

    def test_cut_claim_variants_are_left_out(self):
        # Dec 22 (audit WEB-5): only each entry's "phrase" was used, never its recorded variants (translations)
        reg = self.root / "cut-claims.json"
        reg.write_text(json.dumps({"claims": [{"phrase": "under the pier boards", "variants": ["bajo las tablas"]}]}))
        with mock.patch.object(S, "CUT_FILE", reg, create=True):
            entries, skipped = self.run_build(episode(), {"title": "Dónde está el cangrejo gigante en GTA 6"},
                                              lang="es", cut=None)
        self.assertEqual(entries, [])
        self.assertIn("cut claim", skipped[0][3])


class AnswerLinesTest(unittest.TestCase):
    def test_drops_calls_to_action_questions_duplicates_and_a_trailing_intro(self):
        ep = {"short": [{"text": "Want the crab?"}, {"text": "It's at the pier in GTA six."},
                        {"text": "It's at the pier in GTA six."}, {"text": "Comment ✅ if you found it."},
                        {"text": "Follow for part 2."}, {"text": "So here's the short version:"}]}
        self.assertEqual(answers.answer_lines(ep, "en"), ["It's at the pier in GTA 6."])

    def test_spanish_calls_to_action(self):
        ep = {"short": [{"text_es": "Está en el muelle de GTA seis."},
                        {"text_es": "¿Te salió? Escribe sí o no en los comentarios."},
                        {"text_es": "Síguenos para más."}]}
        self.assertEqual(answers.answer_lines(ep, "es"), ["Está en el muelle de GTA 6."])


class PageRulesTest(unittest.TestCase):
    SRC = (ROOT / "tools" / "site_guides.py").read_text()

    def body(self, name):
        m = re.search(rf"^def {name}\(.*?(?=^def |\Z)", self.SRC, re.S | re.M)
        self.assertIsNotNone(m, name)
        return m.group(0)

    def test_answers_page_has_no_shop_links_and_works_without_javascript(self):
        html = self.body("answers_html")
        self.assertNotRegex(html.lower(), r"amazon|amzn|razer|affiliate|tag=")
        self.assertIn('rel="noopener nofollow"', html)
        self.assertIn("<article", html)  # every answer is in the HTML; the script only filters

    def test_build_stops_on_a_problem(self):
        self.assertIn("problems(", self.body("answers_pages"))
        self.assertIn("SystemExit", self.body("answers_pages"))

    def test_search_use_is_counted_once_and_respects_no_count(self):
        self.assertIn("ask", sitelinks.EVENTS)
        js = (ROOT / "site" / "assets" / "answers.js").read_text()
        self.assertIn("vr-no-count", js)
        self.assertIn("/e/ask/", js)
        self.assertNotRegex(js, r"fetch\(|XMLHttpRequest|sendBeacon")  # no data leaves the page except the /e/ load

    def test_cache_lists_only_registered_shorts(self):
        cache = json.loads(answers.CACHE.read_text())
        for lang, reg in answers.REGISTRY.items():
            known = json.loads(reg.read_text())
            self.assertFalse(set(cache.get(lang) or []) - set(known), lang)


if __name__ == "__main__":
    unittest.main()
