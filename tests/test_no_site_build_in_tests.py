"""Dec 7 lesson L-test-imported-site-builder: a new test imported tools/site_guides.py, whose import builds the whole
website into the sibling site checkout; a test run rewrote 141 built files there (nothing was pushed, the checkout was
restored). Tests read the builder's source (ast / text) or build into a temporary VICEREPLAY_SITE, never import it."""
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
IMPORT = re.compile(r"^\s*(from\s+tools\s+import\s+[^\n]*\bsite_guides\b|import\s+tools\.site_guides\b|"
                    r"from\s+tools\.site_guides\s+import\b|import\s+site_guides\b)|import_module\(\s*['\"](tools\.)?site_guides",
                    re.M)


class NoSiteBuildOnImport(unittest.TestCase):
    def test_no_test_imports_the_site_builder(self):
        bad = [p.name for p in sorted((ROOT / "tests").glob("*.py"))
               if p.name != Path(__file__).name and IMPORT.search(p.read_text(encoding="utf-8", errors="replace"))]
        self.assertEqual(bad, [], "these tests import tools/site_guides.py, which builds the real site checkout on "
                                  "import; read its source with ast instead (see tests/test_gear_advisor.py)")

    def test_the_pattern_catches_the_dec7_import(self):
        self.assertTrue(IMPORT.search("        from tools import site_guides\n"))
        self.assertTrue(IMPORT.search("import tools.site_guides as g\n"))
        self.assertFalse(IMPORT.search('SRC = (ROOT / "tools" / "site_guides.py").read_text()\n'))


if __name__ == "__main__":
    unittest.main()
