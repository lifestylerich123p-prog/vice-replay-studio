"""Dec 28: what every built page may weigh and wait for (studio/pageweight.py; limits: config/perf-budgets.json)."""
import gzip
import os
import re
import tempfile
import unittest
from pathlib import Path

from studio.pageweight import B, SITE, kind, near, pages, problems, weigh


class SpeedBudget(unittest.TestCase):
    @unittest.skipUnless((SITE / "index.html").exists(), "no built site")
    def test_every_page_stays_within_its_budget(self):
        found = {weigh(SITE, r)["kind"] for r in pages(SITE)}
        self.assertLessEqual({"home", "guide", "map", "progress"}, found, "a kind of page is missing from the site")
        self.assertEqual(problems(SITE), [], "over budget: make it lighter, or raise the limit in config/perf-budgets.json with the reason")

    def site(self, tmp, body, head="", files=()):
        site = Path(tmp)
        for name, data in {"guides/fat/index.html": f"<html><head>{head}</head><body>{body}</body></html>", **dict(files)}.items():
            (site / name).parent.mkdir(parents=True, exist_ok=True)
            (site / name).write_bytes(data if isinstance(data, bytes) else data.encode())
        return problems(site)

    def test_a_fat_page_fails_and_the_message_says_where_and_how_much(self):
        noise = os.urandom(60 * 1024).hex()   # gzips to about half: 60 KB
        with tempfile.TemporaryDirectory() as tmp:
            out = self.site(tmp, f"<p>{noise}</p>")
        self.assertEqual(len(out), 1, out)
        over = float(re.search(r"([\d.]+) KB over", out[0]).group(1))
        self.assertIn("/guides/fat/ (guide)", out[0])
        self.assertIn("the page", out[0])
        self.assertAlmostEqual(over, kb_of(noise) - B["kinds"]["guide"]["code_kb"], delta=1)

    def test_a_heavy_script_counts_even_when_only_another_script_names_it(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = self.site(tmp, '<script src="/js/a.js" defer></script>', files={"js/a.js": 'load("/js/b.js")', "js/b.js": os.urandom(60 * 1024).hex()}.items())
        self.assertEqual(len(out), 1, out)
        self.assertIn("b.js 6", out[0])

    def test_a_picture_named_by_its_full_address_counts_too(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = "\n".join(self.site(tmp, '<img src="https://vicereplay.com/og/a.jpg" width="9" height="9">', files={"og/a.jpg": os.urandom(400 * 1024)}.items()))
        self.assertIn("/og/a.jpg is 400 KB", out)
        self.assertIn(f"400 KB of pictures at once, {400 - B['kinds']['guide']['eager_images_kb']} KB over", out)

    def test_blocking_files_big_pictures_and_pictures_without_size(self):
        files = {f"js/{i}.js": "1" for i in range(9)} | {"img/big.webp": os.urandom(900 * 1024), "img/ok.webp": b"1"}
        head = "".join(f'<script src="/js/{i}.js"></script>' for i in range(9)) + '<script src="/js/1.js" defer></script>'
        with tempfile.TemporaryDirectory() as tmp:
            out = "\n".join(self.site(tmp, '<img src="/img/big.webp" width="9" height="9" loading="lazy"><img src="/img/ok.webp" alt=""><img src="/img/big.webp" width="9" height="9">', head, files.items()))
        self.assertIn(f"waits for 9 files, {9 - B['kinds']['guide']['blocking']} over", out)
        self.assertIn("/img/big.webp is 900 KB", out)
        self.assertIn("KB of pictures at once", out)
        self.assertEqual(out.count("without width and height"), 1, out)

    def test_a_page_close_to_its_limit_is_named_before_it_is_over(self):
        with tempfile.TemporaryDirectory() as tmp:
            site = Path(tmp)
            self.site(tmp, "<p>small</p>")
            size = sum(weigh(site, "guides/fat/index.html")["code"].values())
            limit = lambda kb: {"kinds": {"guide": {"code_kb": kb}}}
            self.assertEqual(near(site, limit(size + 5)), [])
            self.assertEqual(near(site, limit(size - 1)), [])  # over the limit is problems()' job
            self.assertIn("NEAR LIMIT /guides/fat/ (guide): 0.5 KB left", near(site, limit(size + 0.5)))


def kb_of(text):
    return len(gzip.compress(text.encode(), 6)) / 1024


if __name__ == "__main__":
    unittest.main()
