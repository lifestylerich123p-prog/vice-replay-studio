"""Owner Nov 30: performance regression budgets (config/perf-budgets.json) for the built site: image files, HTML size,
one high-priority image per page, every <img> sized, below-the-fold art lazy."""
import json
import os
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE = Path(os.environ.get("VICEREPLAY_SITE") or ROOT.parent / "vicereplay-site")
B = json.loads((ROOT / "config/perf-budgets.json").read_text())


@unittest.skipUnless((SITE / "index.html").exists(), "site checkout not present")
class PerfBudgets(unittest.TestCase):
    def test_image_files_stay_within_budget(self):
        for pattern, kb in B["files_kb_max"].items():
            files = list(SITE.glob(pattern))
            self.assertTrue(files, pattern)
            for f in files:
                self.assertLessEqual(f.stat().st_size / 1024, kb, f"{f.relative_to(SITE)} > {kb} KB")

    def test_pages_stay_light_and_stable(self):
        for page in B["html_pages"]:
            html = (SITE / page).read_text()
            self.assertLessEqual(len(html.encode()) / 1024, B["html_kb_max"], page)
            self.assertLessEqual(html.count('fetchpriority="high"'), B["max_high_priority_images"], page)
            for img in re.findall(r"<img\b[^>]*>", html):
                if "/img/art/" in img:
                    self.assertRegex(img, r'width="\d+" height="\d+"', f"{page}: unsized art image")
                    self.assertTrue('fetchpriority="high"' in img or 'loading="lazy"' in img, f"{page}: {img[:80]}")
            self.assertNotIn("hero.mp4", html, page)   # the 690 KB intro clip stays off the homepage


if __name__ == "__main__":
    unittest.main()
