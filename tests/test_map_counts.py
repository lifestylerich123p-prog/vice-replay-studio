"""Owner Dec 1 (Autopilot #3): "Map counts and guide counts must come from the site's current verified data, not
manually maintained numbers." The site computes them from site/map-pins.json (tools/site_guides.py SPOTS_N /
PIN_CLASS_N). A video can't: its number is frozen at render time. So every UNPUBLISHED or SCHEDULED episode that
states a spot count must match the pin data today (published videos are historical and keep their own date)."""
import json
import re
import unittest
from pathlib import Path

from studio import facts

ROOT = Path(__file__).resolve().parent.parent
COUNT = re.compile(r"\b(?:(more than|over|más de)\s+)?(\d{2,3})\s+(spots|pins|places|lugares|puntos)\b", re.I)
WORDS = re.compile(r"\b(?:(more than|over|más de)\s+)?(forty|fifty|cuarenta|cincuenta)\s+(spots|places|lugares)\b", re.I)
WORD_N = {"forty": 40, "fifty": 50, "cuarenta": 40, "cincuenta": 50}


def pin_counts():
    data = json.loads((ROOT / "site" / "map-pins.json").read_text())
    pins = data.get("pins", data) if isinstance(data, dict) else data
    spots = sum(1 for p in pins if p.get("cat") != "places")
    return {"total": len(pins), "spots": spots, "places": len(pins) - spots}


def problems(ep, counts):
    out = []
    allowed = set(counts.values())
    for lang, where, text in facts.episode_texts(ep):
        for m in list(COUNT.finditer(text)) + list(WORDS.finditer(text)):
            more, n = m.group(1), m.group(2)
            n = int(n) if n.isdigit() else WORD_N[n.lower()]
            if more:
                if n >= counts["total"]:
                    out.append(f"{where}: '{m.group(0)}' but the map has {counts['total']} pins")
            elif n not in allowed:
                out.append(f"{where}: '{m.group(0)}' isn't a current count {sorted(allowed)}")
    return out


class MapCounts(unittest.TestCase):
    def test_checker(self):
        c = {"total": 52, "spots": 40, "places": 12}
        ok = {"short": [{"text": "More than fifty spots.", "text_es": "40 lugares."}]}
        bad = {"short": [{"text": "44 spots on the map."}]}
        self.assertEqual(problems(ok, c), [])
        self.assertTrue(problems(bad, c))

    def test_unpublished_and_scheduled_map_shorts_match_the_pin_data(self):
        counts = pin_counts()
        bad = []
        for f in sorted((ROOT / "episodes").glob("*.json")):
            ep = json.loads(f.read_text())
            if not re.search(r"\bmap|mapa\b", json.dumps(ep.get("short_title", "")) + f.stem, re.I):
                continue
            for lang in ("en", "es"):
                cls, _ = facts.episode_status(f.stem, "short", lang)
                if cls in ("UNPUBLISHED", "SCHEDULED"):
                    bad += [f"{f.name} ({lang}, {cls}): {p}" for p in problems(ep, counts)
                            if ("_es" in p.split(":")[0] or p.startswith("short_es")) == (lang == "es")]
        self.assertEqual(bad, [], "\n".join(bad))


if __name__ == "__main__":
    unittest.main()
