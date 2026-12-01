"""Nov 30: affiliate link health classifies pages without ever requesting a tracking link."""
import tempfile
import unittest
from pathlib import Path

from studio import linkhealth


class LinkHealth(unittest.TestCase):
    def test_amazon_states(self):
        c = linkhealth.classify_amazon
        t = '<span id="productTitle">X</span>'
        self.assertEqual(c(200, t + '<div id="availability"> <span>In Stock</span> </div>'), "in_stock")
        self.assertEqual(c(200, t + '<div id="availability"><span>Currently unavailable.</span></div>'), "unavailable")
        self.assertEqual(c(200, t + ' No featured offers available'), "no_featured_offer")
        self.assertEqual(c(200, "Click the button below to continue shopping"), "unreadable")  # bot page != broken
        self.assertEqual(c(200, "<html>shell</html>"), "unreadable")
        self.assertEqual(c(404, ""), "broken")

    def test_razer_states(self):
        c = linkhealth.classify_razer
        self.assertEqual(c(200, '{"availability":"http://schema.org/InStock"}{"availability":"https://schema.org/OutOfStock"}'), "in_stock")
        self.assertEqual(c(200, '{"availability":"https://schema.org/OutOfStock"}'), "unavailable")
        self.assertEqual(c(200, "<html>challenge</html>"), "unreadable")

    def test_targets_use_product_pages_not_tracking_links(self):
        d = Path(tempfile.mkdtemp())
        (d / "gear").mkdir()
        (d / "gear" / "index.html").write_text('<a href="https://www.amazon.com/dp/B0TESTTEST?tag=x">a</a>'
                                               '<a href="https://razer.a9yw.net/abc">r</a>')
        urls = [u for m, u, p in linkhealth.targets(d)]
        self.assertIn("https://www.amazon.com/dp/B0TESTTEST", urls)  # no tag: a check is never an affiliate click
        self.assertFalse(any("a9yw" in u or "rzr.to" in u for u in urls))


if __name__ == "__main__":
    unittest.main()
