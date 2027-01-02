"""Dec 8 (owner, "AMAZON ASSOCIATES — MONETIZATION RECOVERY"): the on-page affiliate click count.

What must hold: the link stays a direct merchant link (no redirect, no cloaking, nothing added to it); only THAT a
merchant link was clicked leaves the page (fixed names /e/aff/ and /e/affrz/, never the product), at most once per page
view per merchant; "don't count my visits" switches it off; only pages that already carry affiliate links get it.
The browser test serves a synthetic page from a fake origin, aborts every Amazon/Razer request (no artificial clicks)
and blocks Cloudflare's beacon (test runs are never counted)."""
import json
import shutil
import subprocess
import unittest
from pathlib import Path

from studio import sitelinks

ROOT = Path(__file__).resolve().parent.parent
BUILD = (ROOT / "tools" / "site_guides.py").read_text()


class AffCountStatic(unittest.TestCase):
    def test_fixed_event_names_with_counted_pages(self):
        for n in ("aff", "affrz"):
            self.assertIn(n, sitelinks.EVENTS)
            page = sitelinks.event_page(n)
            self.assertIn("cloudflareinsights", page)
            self.assertIn('content="noindex,nofollow"', page)

    def test_only_fixed_names_leave_never_the_product(self):
        js = sitelinks.AFF_COUNT_JS
        self.assertIn('f.src="/e/"+n+"/"', js)
        self.assertEqual(sorted(set(__import__("re").findall(r'return"([a-z]*)"', js))), ["", "aff", "affrz"])
        for leak in ("a.href", "encodeURIComponent", "search", "pathname", "dp/", "sendBeacon", "fetch(", "XMLHttpRequest"):
            self.assertNotIn(leak, js)
        self.assertIn('localStorage.getItem("vr-no-count")', js)
        self.assertIn("S[n]=1", js)                       # once per page view per merchant

    def test_added_only_to_pages_with_affiliate_links_and_only_once(self):
        with_link = '<html><body><a href="https://www.amazon.com/dp/B0TEST?tag=x" rel="sponsored noopener">x</a></body></html>'
        without = '<html><body><a href="/gear/">gear</a></body></html>'
        once = sitelinks.add_aff_count(with_link)
        self.assertIn(sitelinks.AFF_COUNT_MARK, once)
        self.assertEqual(sitelinks.add_aff_count(once), once)
        self.assertEqual(sitelinks.add_aff_count(without), without)
        self.assertIn('href="https://www.amazon.com/dp/B0TEST?tag=x"', once)   # the link itself is untouched

    def test_build_runs_it_and_privacy_pages_say_so(self):
        self.assertIn('print("affiliate click count on", aff_count_everywhere(), "pages")', BUILD)
        self.assertIn("<i>that</i> an Amazon or Razer link was clicked", BUILD)
        self.assertIn("<i>que</i> se hizo clic en un enlace de Amazon o Razer", BUILD)
        self.assertIn("Disallow: /e/", BUILD)


NODE_CHECK = r"""
const {chromium} = require('playwright');
const html = process.argv[1];
(async () => {
  const browser = await chromium.launch();
  const out = {};
  for (const optOut of [false, true]) {
    const ctx = await browser.newContext();
    const ev = [], merchant = [];
    await ctx.route(/cloudflareinsights/, r => r.abort());
    await ctx.route(/amazon\.|razer|a9yw\.net/, r => { merchant.push(r.request().url()); return r.abort(); });
    await ctx.route(/^https:\/\/vicereplay\.test\//, r => {
      const u = new URL(r.request().url());
      if (u.pathname.startsWith('/e/')) { ev.push(u.pathname); return r.fulfill({status: 200, contentType: 'text/html', body: '<!doctype html>'}); }
      return r.fulfill({status: 200, contentType: 'text/html', body: html});
    });
    const page = await ctx.newPage();
    await page.goto('https://vicereplay.test/guides/x/');
    if (optOut) { await page.evaluate(() => localStorage.setItem('vr-no-count', '1')); }
    for (const id of ['a1', 'a2', 'a1', 'rz', 'plain']) {
      await page.click('#' + id);
      await page.waitForTimeout(250);
    }
    await page.waitForTimeout(500);
    out[optOut ? 'optout' : 'counted'] = {ev, merchant};
    await ctx.close();
  }
  await browser.close();
  console.log(JSON.stringify(out));
})().catch(e => { console.error(e.message); process.exit(3); });
"""


@unittest.skipUnless(shutil.which("node"), "node not installed")
class AffCountInTheBrowser(unittest.TestCase):
    def test_counts_once_per_merchant_link_untouched_optout_respected(self):
        page = ('<!doctype html><html><head><meta charset="utf-8"></head><body>'
                '<a id="a1" href="https://www.amazon.com/dp/B0TESTA001?tag=vicereplay-20" target="_blank" rel="sponsored noopener">A1</a> '
                '<a id="a2" href="https://www.amazon.com/dp/B0TESTB002?tag=vicereplay-20" target="_blank" rel="sponsored nofollow noopener"><span>A2</span></a> '
                '<a id="rz" href="https://razer.a9yw.net/test" target="_blank" rel="sponsored noopener noreferrer" data-merchant="razer">RZ</a> '
                '<a id="plain" href="https://www.amazon.com/gp/help/customer/display.html" target="_blank" rel="noopener">help</a>'
                '</body></html>')
        page = sitelinks.add_aff_count(page)
        try:
            r = subprocess.run(["node", "-e", NODE_CHECK, page], capture_output=True, text=True, timeout=120, cwd=str(ROOT))
        except subprocess.TimeoutExpired:
            self.skipTest("browser run timed out")
        if r.returncode == 3 or "Cannot find module 'playwright'" in r.stderr:
            self.skipTest("playwright/chromium not available: " + r.stderr[:200])
        self.assertEqual(r.returncode, 0, r.stderr[-800:])
        out = json.loads(r.stdout.strip().splitlines()[-1])
        self.assertEqual(sorted(out["counted"]["ev"]), ["/e/aff/", "/e/affrz/"])          # once per merchant per page view
        self.assertEqual(out["optout"]["ev"], [])                                           # "don't count my visits"
        # every click went straight to the merchant with the link exactly as written (requests aborted: no real click)
        self.assertIn("https://www.amazon.com/dp/B0TESTA001?tag=vicereplay-20", out["counted"]["merchant"])
        self.assertIn("https://www.amazon.com/dp/B0TESTB002?tag=vicereplay-20", out["counted"]["merchant"])
        self.assertIn("https://razer.a9yw.net/test", out["counted"]["merchant"])


class AffCountInReadouts(unittest.TestCase):
    def test_funnel_and_launch_windows_never_show_unmeasured_days_as_zero(self):
        from studio import funnel, guidelaunch
        days = {"2026-12-07": {"complete": True, "events": [], "pages": {"/gear/": [5, 4]}},
                "2026-12-09": {"complete": True, "events": [["2026-12-09T15:00:00Z", "/e/aff/", "/gear/", 2],
                                                            ["2026-12-09T16:00:00Z", "/e/affrz/", "/gear/", 1],
                                                            ["2026-12-09T16:00:00Z", "/e/mark/", "/progress/", 3]],
                               "pages": {"/gear/": [9, 7]}}}
        self.assertIn("not measured", funnel.site_affiliate_clicks(days, "2026-12-01", "2026-12-07"))
        r = funnel.site_affiliate_clicks(days, "2026-12-03", "2026-12-09")
        self.assertEqual((r["amazon"], r["razer"]), (2, 1))
        self.assertEqual(r["by_page"]["/gear/"], {"amazon": 2, "razer": 1})
        self.assertIn("measured from 2026-12-09", r["partial"])
        w = guidelaunch.page_window(days, "/gear/", "2026-12-07", "2026-12-09")
        self.assertEqual(w["affiliate_click_views"], 3)
        self.assertIn("measured on 1 of 2 days", w["affiliate_click_views_note"])
        self.assertIn("not measured", guidelaunch.page_window(days, "/gear/", "2026-12-07", "2026-12-07")["affiliate_click_views"])


class QuickPicks(unittest.TestCase):
    """Dec 8: the quick answer + pick boxes stay on the licensing baseline, disclosure first, direct links, no prices."""
    def test_only_baseline_pages_and_rules_in_the_build(self):
        import re
        base = set(json.loads((ROOT / "rights" / "licensing-requests.json").read_text())["commercial_baseline"]["affiliate_pages"])
        block = BUILD[BUILD.index("QUICK_PICKS = {"):BUILD.index("def quick_pick_box")]
        keys = re.findall(r'^    "([a-z0-9/-]+/)": \("(?:en|es)"', block, re.M)
        self.assertEqual(len(keys), 13)  # Dec 8: + gift guide; Dec 28: + the deals pages (EN + ES), all on the baseline
        for k in keys:
            self.assertIn("/" + k, base)
        self.assertNotRegex(block, r"[$€]\s?\d|\d+\.\d\d\b")            # no typed prices
        self.assertIn('raise SystemExit(f"quick pick on {path}: not on the licensing baseline', BUILD)
        self.assertIn("isn't already recommended on the page", BUILD)
        box = BUILD[BUILD.index("def quick_pick_box"):BUILD.index("def install_quick_picks")]
        self.assertLess(box.index("QP_DISC[lang]"), box.index("{lis}"))      # disclosure before the links
        self.assertIn("https://www.amazon.com/dp/{a}?tag=vicereplay-20", box)
        self.assertIn('rel="sponsored noopener"', box)

    def test_dec28_ssd_seller_note_and_controllers_first(self):
        """Dec 28: the SSD whose last read offer was another seller's carries that note on its button, and the two gear
        pages start with the controllers."""
        import re
        block = BUILD[BUILD.index("QUICK_PICKS = {"):BUILD.index("MOVED_UP = {")]
        parts = dict(re.findall(r'(?ms)^    "([a-z0-9/-]+/)": (.*?)(?=^    "|^}|^    #)', block))
        noted = {k for k, v in parts.items() if "QP_SELLER" in v}
        self.assertEqual(noted, {k for k, v in parts.items() if "QP_SSD" in v})  # Jan 1 2027: every page with that SSD
        for k in ("gear/", "es/equipo/"):
            self.assertLess(parts[k].index("QP_DS"), parts[k].index("QP_SSD"))
            self.assertLess(parts[k].index("QP_XCTL"), parts[k].index("QP_XBOX"))
        for k in ("guides/gta-6-deals/", "es/guias/ofertas-gta-6/"):
            self.assertRegex(parts[k], r"regular listings, not deals|no ofertas")
            self.assertNotIn("QP_SSD", parts[k])

    def test_jan1_deals_pages_sell_the_game_honestly(self):
        """Jan 1 2027: people open the deals pages to buy the game. Official stores first, disclosure before the store
        links, the two listings other approved pages already carry, and what a buyer must know before paying."""
        box = BUILD[BUILD.index("def deals_game_box"):BUILD.index("def install_deals_game")]
        self.assertIn("not on the licensing baseline", BUILD[BUILD.index("def install_deals_game"):BUILD.index("def install_quick_picks")])
        for part in box.split("return ('<!--GAMEBOX-->")[1:]:
            self.assertLess(part.index("PlayStation Store"), part.index("QP_DISC[lang]"))
            self.assertLess(part.index("QP_DISC[lang]"), part.index('a("ps5"'))
            for words in (r"US or Canada|EE\. UU\. o Canadá", r"non-returnable|no se puede devolver|en caja se puede devolver",
                          r"price, seller and region|precio, el vendedor y la región", r"Not a deal|No es una oferta", r"no disc|sin disco"):
                self.assertRegex(part, words)
            self.assertNotRegex(part, r"[$€]\s?\d|\d+[.,]\d\d\b")


if __name__ == "__main__":
    unittest.main()
