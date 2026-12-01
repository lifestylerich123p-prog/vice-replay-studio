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
