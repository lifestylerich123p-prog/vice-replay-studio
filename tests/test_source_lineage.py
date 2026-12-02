"""Owner Dec 1 (Map Intelligence 2.0): "GTABase and a website importing GTABase cannot automatically count as
independent corroboration." studio.sources.independent() collapses a derived site into its origin."""
import json
import tempfile
import unittest
from pathlib import Path

from studio import sources

PAIRS = {"gamemapa.com": "gtabase.com", "github.com/fbritoferreira/gta6": "gtabase.com"}


def ev(url):
    return {"url": url, "checked": "direct"}


class Lineage(unittest.TestCase):
    def setUp(self):
        # lineage mechanics are tested on their own; the lead-only policy (tests/test_source_policy.py) is separate
        self._rule, sources.LEAD_RULE = sources.LEAD_RULE, False

    def tearDown(self):
        sources.LEAD_RULE = self._rule

    def test_derived_site_counts_as_origin(self):
        out = sources.independent([ev("https://www.gtabase.com/gta-6/map/"),
                                   ev("https://gamemapa.com/en/gta-6/guides/gta-6-interactive-map/")], PAIRS)
        self.assertEqual(len(out), 1)

    def test_path_prefix_pair(self):
        self.assertEqual(sources.origin_host("https://github.com/fbritoferreira/gta6/blob/main/x.json", PAIRS),
                         "gtabase.com")
        self.assertEqual(sources.origin_host("https://github.com/someone-else/repo", PAIRS), "github.com")

    def test_unrelated_sites_stay_independent(self):
        out = sources.independent([ev("https://www.gtabase.com/a"), ev("https://www.powerpyx.com/b")], PAIRS)
        self.assertEqual(len(out), 2)

    def test_repo_file_loads_and_covers_known_pairs(self):
        pairs = sources.lineage()
        self.assertEqual(pairs.get("gamemapa.com"), "gtabase.com")
        self.assertEqual(pairs.get("fbritoferreira.github.io"), "gtabase.com")

    def test_missing_file_means_no_pairs(self):
        self.assertEqual(sources.lineage(Path(tempfile.gettempdir()) / "no-such-lineage.json"), {})

    def test_every_pair_has_evidence(self):
        d = json.loads(sources.LINEAGE_FILE.read_text())
        for p in d["pairs"]:
            self.assertTrue(p.get("evidence") and p.get("basis") and p.get("recorded"), p)


if __name__ == "__main__":
    unittest.main()
