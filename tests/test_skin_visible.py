"""Dec 28 (review of the look): one style rule could hide the affiliate disclosure, the sources, a table column or the card
descriptions, and every test stayed green, because they read the markup. This one looks at the drawn page, at 390 and 1280 px:
tools/skin_checks/visible.js (what counts as seen: a click on the words would hit them)."""
import json
import unittest

from tests.test_skin import browser_check


class Visible(unittest.TestCase):
    def test_in_the_browser(self):
        got = browser_check("visible", 420)
        self.assertGreaterEqual(len(got), 11)
        bad = {k: v for k, v in got.items() if v is not True}
        self.assertFalse(bad, json.dumps(bad, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    unittest.main()
