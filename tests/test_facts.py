"""Owner Dec 1 (Autopilot #2): one fact registry rebuilt from the existing records, and an impact check that finds and
classifies every asset carrying a claim. Synthetic repo in a temp dir; one test runs the audit on the real repo."""
import datetime as dt
import json
import tempfile
import unittest
from pathlib import Path

from studio import facts

NOW = dt.datetime(2026, 12, 1, 9, 0, tzinfo=facts.ET)


def repo():
    root = Path(tempfile.mkdtemp())
    for d in ("episodes", "content/learn", "site/guides"):
        (root / d).mkdir(parents=True)
    ep = lambda title, line, line_es: {"short_title": title, "short": [{"text": line, "text_es": line_es}]}
    (root / "episodes" / "draft.json").write_text(json.dumps(ep("GTA 6 jets", "Jets, southeast of Key Lento.", "x")))
    (root / "episodes" / "sched.json").write_text(json.dumps(ep("GTA 6 base", "Base: southeast of Key Lento.", "y")))
    (root / "episodes" / "pub.json").write_text(json.dumps(ep("GTA 6 trivia", "Intro line.", "z") | {
        "short": [{"text": "Intro."}, {"text": "Fighter jets: southeast of Key Lento."}]}))
    (root / "episodes" / "head.json").write_text(json.dumps(ep("Jets southeast of Key Lento", "Hi.", "z")))
    (root / "episodes" / "hidden.json").write_text(json.dumps(ep("GTA 6 old", "southeast of Key Lento", "z")))
    (root / "content" / "learn" / "uploads.json").write_text(json.dumps({
        "VSCHED": {"slug": "sched", "item": "short"}, "VPUB": {"slug": "pub", "item": "short"},
        "VHEAD": {"slug": "head", "item": "short"}, "VHID": {"slug": "hidden", "item": "short", "hidden": "flop"}}))
    (root / "content" / "learn" / "approvals.json").write_text(json.dumps({
        "youtube-en:sched:short": {"state": "SCHEDULED", "publish": ["2026-12-02", "6:00 PM"]}}))
    (root / "content" / "learn" / "approved_queue.json").write_text(json.dumps({"items": [], "paused": []}))
    (root / "content" / "learn" / "cut-claims.json").write_text(json.dumps({"claims": [
        {"phrase": "southeast of Key Lento", "status": "rejected", "checked": "2026-12-01"}]}))
    (root / "site" / "map-pins.json").write_text(json.dumps({"pins": [
        {"id": "jets", "at": "Mile Zero Air Station", "src": ["A", "B"], "en": {"t": "Jets", "d": "southeast of Key Lento"},
         "es": {"t": "Cazas", "d": "x"}}]}))
    return root


class Impact(unittest.TestCase):
    def test_every_asset_is_found_and_classified(self):
        root = repo()
        got = {(h["asset"], h["class"]) for h in facts.impact("southeast of Key Lento", root, site=root / "none", now=NOW)}
        self.assertIn(("episodes/draft.json", "UNPUBLISHED"), got)
        self.assertIn(("episodes/sched.json", "SCHEDULED"), got)
        self.assertIn(("episodes/pub.json", "PUBLIC_CLARIFY"), got)          # a detail line, not the opening
        self.assertIn(("episodes/head.json", "PUBLIC_MISLEADING"), got)      # in the title
        self.assertIn(("episodes/hidden.json", "PRIVATE"), got)              # kept private: not viewer-facing
        self.assertIn(("site/map-pins.json#jets", "WEBSITE"), got)

    def test_a_recorded_correction_marks_the_public_video_corrected(self):
        root = repo()
        (root / "content" / "learn" / "our-comments.json").write_text(json.dumps({"corrections": [
            {"video": "VPUB", "text": "Correction: west, not southeast of Key Lento."}]}))
        got = {h["asset"]: h["class"] for h in facts.impact("southeast of Key Lento", root, site=root / "none", now=NOW)}
        self.assertEqual(got["episodes/pub.json"], "PUBLIC_CORRECTED")

    def test_registry_has_ids_coordinates_and_sources(self):
        root = repo()
        idx = facts.build(root)
        ids = {r["id"] for r in idx["records"]}
        self.assertIn("pin:jets", ids)
        self.assertIn("cut:southeast-of-key-lento", ids)
        pin = next(r for r in idx["records"] if r["id"] == "pin:jets")
        self.assertIn("x", pin["coords"])
        self.assertEqual(len(pin["sources"]), 2)

    def test_reel_queue_scan_reads_captions_not_timestamps(self):
        # Dec 13: a Reel posted at "2026-12-13 16:50" normalized to "... 13 16 ..." and matched the cut phrase "13-16".
        root = repo()
        q = root / "content" / "learn" / "reels_queue.json"
        q.write_text(json.dumps([{"episode": "episodes/x.json", "posted_at": "2026-12-13 16:50", "at": "2026-12-13 18:05"}]))
        self.assertFalse([h for h in facts.impact("13-16", root, site=root / "none", now=NOW)
                          if h["asset"].endswith("reels_queue.json")])
        q.write_text(json.dumps([{"caption": "For the other 13-16 stores, check the map", "at": "2026-12-14 08:05"}]))
        self.assertTrue([h for h in facts.impact("13-16", root, site=root / "none", now=NOW)
                         if h["asset"].endswith("reels_queue.json")])

    def test_real_repo_has_no_uncorrected_cut_claim_on_viewer_facing_assets(self):
        bad = [r for r in facts.audit() if r["class"] in ("UNPUBLISHED", "SCHEDULED", "PUBLIC_MISLEADING")]
        self.assertEqual(bad, [], bad)

    def test_correction_log_lines_parse(self):
        if facts.LOG.exists():
            for ln in facts.LOG.read_text().splitlines():
                rec = json.loads(ln)
                self.assertTrue(rec["fact"] and rec["to"] and rec["why"])


if __name__ == "__main__":
    unittest.main()


class Variations(unittest.TestCase):
    """Owner Dec 1 #5: paraphrases, translations, geographic direction errors and outdated numbers."""

    def test_normalization_catches_spelling_case_hyphens_accents_and_number_words(self):
        n = facts.normalize
        self.assertEqual(n("South-East of KEY LENTO."), n("southeast of key lento"))
        self.assertEqual(n("Guides count fourteen to seventeen"), n("guides count 14 to 17"))
        self.assertEqual(n("entre catorce y diecisiete"), n("entre 14 y 17"))
        self.assertEqual(n("al sureste de Key Lento"), n("al Sureste de KEY LENTO"))

    def test_paraphrase_and_translation_variants_are_followed(self):
        root = repo()
        cc = json.loads((root / "content" / "learn" / "cut-claims.json").read_text())
        cc["claims"][0]["variants"] = ["SE of Key Lento", "al sureste de Key Lento"]
        (root / "content" / "learn" / "cut-claims.json").write_text(json.dumps(cc))
        (root / "episodes" / "es.json").write_text(json.dumps({"short": [{"text": "x", "text_es": "Está al sureste de Key Lento."}]}))
        (root / "episodes" / "para.json").write_text(json.dumps({"short": [{"text": "It's SE of Key Lento."}]}))
        got = {h["asset"] for h in facts.impact("southeast of Key Lento", root, site=root / "none", now=NOW)}
        self.assertIn("episodes/es.json", got)
        self.assertIn("episodes/para.json", got)

    def test_direction_error_in_a_script_is_found_without_a_recorded_phrase(self):
        root = repo()
        (root / "episodes" / "dir.json").write_text(json.dumps({"short": [
            {"text": "Fighter jets wait at Mile Zero Air Station, northeast of Key Lento."}]}))
        rows = facts.direction_rows(root, now=NOW)
        self.assertTrue(any(r["asset"] == "episodes/dir.json" for r in rows))

    def test_comments_and_screen_recordings_are_dependents(self):
        root = repo()
        (root / "content" / "learn" / "our-comments.json").write_text(json.dumps({"posted": {
            "VPUB": {"text": "It's southeast of Key Lento!"}}}))
        (root / "rights").mkdir()
        (root / "rights" / "provenance.json").write_text(json.dumps({"files": [
            {"file": "media/site/demo.mp4", "shows_pins": ["jets"]}]}))
        got = {h["asset"]: h["class"] for h in facts.impact("southeast of Key Lento", root, site=root / "none", now=NOW)}
        self.assertEqual(got.get("comment:VPUB"), "PUBLIC_CLARIFY")
        self.assertEqual(got.get("media/site/demo.mp4"), "RECORDING")

    def test_outdated_numbers_are_covered_by_the_map_count_test(self):
        self.assertTrue((Path(__file__).parent / "test_map_counts.py").exists())


class ProvenanceKeepsPins(unittest.TestCase):
    """Dec 1: `python -m studio.provenance` rebuilt the manifest and dropped the hand-recorded shows_pins, which cut the
    screen recordings out of the fact impact check. The rebuild must carry them over."""

    def test_rebuild_carries_over_shows_pins(self):
        from studio import provenance
        d = Path(tempfile.mkdtemp())
        real = json.loads(provenance.OUT.read_text())
        rec = next(r for r in real["files"] if r.get("shows_pins"))
        out = d / "provenance.json"
        out.write_text(json.dumps({"files": [{"file": rec["file"], "shows_pins": ["pin-x"]}]}))
        res = provenance.build(out_path=out)
        got = next(r for r in res["files"] if r["file"] == rec["file"])
        self.assertEqual(got.get("shows_pins"), ["pin-x"])
