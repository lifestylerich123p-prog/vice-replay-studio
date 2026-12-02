"""Shared evidence library (owner Dec 2): studio.sources.lookup finds machine-verified claims across episodes."""
import json
import tempfile
import unittest
from pathlib import Path

from studio import sources


class LookupTest(unittest.TestCase):
    def test_lookup_returns_only_machine_verified_evidence(self):
        with tempfile.TemporaryDirectory() as t:
            ep = {"claims": [{"claim": "Barnacle Beauties is in Key Lento", "keywords": ["salon"], "wording": "fact",
                              "evidence": [
                                  {"url": "https://www.dexerto.com/a", "type": "guide", "checked": "direct", "quote": "q",
                                   "quote_verified": {"at": "2026-12-02", "sha": "x"}, "supports": "salon in Key Lento"},
                                  {"url": "https://x.example/b", "type": "guide", "checked": "search-summary"}]}]}
            Path(t, "a.json").write_text(json.dumps(ep))
            res = sources.lookup(["barnacle", "lento"], root=t)
            self.assertEqual(len(res), 1)
            self.assertEqual([v["url"] for v in res[0]["verified"]], ["https://www.dexerto.com/a"])
            self.assertEqual(sources.lookup(["nonexistent"], root=t), [])


if __name__ == "__main__":
    unittest.main()
