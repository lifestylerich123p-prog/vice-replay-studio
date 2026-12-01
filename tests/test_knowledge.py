"""The knowledge index is rebuilt from existing records (owner Nov 29): statuses stay separated."""
import json
import tempfile
import unittest
from pathlib import Path

from studio import knowledge


def _write(p, obj):
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(obj))


class Knowledge(unittest.TestCase):
    def test_statuses_stay_separate_by_topic(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            ev = lambda u, t="guide": {"url": u, "type": t, "checked": "search-summary", "supports": "x"}
            _write(root / "episodes" / "a.json", {"claims": [
                {"claim": "Register stolen cars at Moses' garage", "wording": "hedged",
                 "evidence": [ev("https://games.gg/a"), ev("https://www.keengamer.com/b")]},
                {"claim": "Fans think the UFO is a secret mission", "wording": "hedged",
                 "evidence": [ev("https://x.fandom.com/a", "wiki")]}]})
            _write(root / "site" / "map-pins.json", {"pins": [{"cat": "shops", "src": ["A", "B"],
                    "en": {"t": "Yasmani", "d": "sell jewelry in Little Cuba"}}]})
            _write(root / "content" / "learn" / "cut-claims.json", {"claims": [
                {"phrase": "tracker can't be removed", "claim": "Advanced trackers can never be removed", "status": "wrong"}]})
            rs = knowledge.rows(root)
            veh = {r["claim"]: r["status"] for r in rs if r["topic"] == "vehicles"}
            # Dec 1 (owner): a gameplay instruction on search summaries only is held, not "reported"
            self.assertTrue(veh["Register stolen cars at Moses' garage"].startswith("UNVERIFIED"))
            self.assertTrue(veh["Advanced trackers can never be removed"].startswith("CUT"))
            self.assertIn("FAN THEORY", {r["status"] for r in rs if "UFO" in r["claim"]})
            self.assertIn("money", {r["topic"] for r in rs if r["claim"].startswith("Yasmani")})
            out = root / "k.md"
            knowledge.build(root, out)
            self.assertIn("## Vehicles", out.read_text())


if __name__ == "__main__":
    unittest.main()
