# Amazon Associates: why clicks stopped, what changed, how it's measured (Dec 8, 2026)

Owner directive Dec 8, "AMAZON ASSOCIATES — MONETIZATION RECOVERY" (decision `amazon-recovery-dec8`). Owner dashboard,
Dec 8: last 30 days 42 clicks, $0 commissions, $0 bounties; Dec 1-7: 0 clicks, 0 orders, 0 shipped, $0.

## Findings (evidence, not guesses)

| Area | Finding | Evidence |
|---|---|---|
| Links + tracking ID | Healthy. 156 Amazon links on the 24 baseline pages, all `tag=vicereplay-20`, all direct amazon.com. A real click opens a new tab with the tag intact; no JS errors on phone or desktop; the service worker doesn't touch them. | Playwright run on the live site with every Amazon request aborted (no real clicks): scratchpad audit, Dec 8 |
| When the clicks stopped | Clicks were ~2 a day in November and stopped at the turn of the month: 40 by Nov 29 (November to date, 1 ordered item, 0 shipped), 41 by Nov 30, 42 in the 30 days to Dec 7, 0 in Dec 1-7. | content/revenue/snapshots.json (owner dashboard snapshots) |
| Why they stopped | **Not determinable from the data we have.** Every placement used the same tag and the dashboard has no per-placement split. Four things changed within ~36 hours: (1) Cyber Monday ended Nov 30; (2) on Dec 1 the Amazon lines came off YouTube pinned comments and descriptions (YouTube isn't a listed property; licensing hold); (3) Nov 30-Dec 1 the site's Amazon *search* links were replaced by exact verified listings and a few links were removed (PS5 Pro console with no Amazon.com offer, a stale Black Friday deal); (4) traffic to the home page and the bio page `/links/`, which carried a few picks, fell from 168 page views (Nov 18-30) to 35 (Dec 1-7). | content/learn/our-comments.json `affiliate_cleanup`; site git log Nov 30-Dec 1; content/learn/web-daily.json |
| What the data rules out | The YouTube lines alone can't explain 42 clicks: the 6 public videos that carried them have 62 views together (3 more are private; their views aren't readable with our key). Buying-guide traffic didn't fall: 41 page views Nov 18-30 vs 96 in Dec 1-7. Whether any November clicks came from our own earlier link checks can't be told now; since Nov 30 every check opens Amazon without the tag ("no tag, no clicks recorded") and browser tests abort Amazon requests, so December's numbers contain none of ours. | YouTube Data API read Dec 8; web-daily.json; content/learn/affiliate-link-status.json |
| Website buying-guide traffic | Too small and on the wrong pages. Dec 1-7: 96 buying-guide page views, but 69 of them on the gift guide (36), GTA 6 vs GTA 5 (21) and deals (12). The ten storage/gear pages (EN + ES) got about 15 page views together. Much of the site's traffic is Direct/none, which includes automated visits (studio.webquality). | content/learn/web-daily.json; `python -m studio.funnel`; launch-batch baseline below |
| Search | The buying guides get almost no qualified search traffic. PS5 Pro guide: ~160 impressions, positions 8-15, 0 clicks (Nov 9-Dec 7; at those positions about 1-3 clicks would be normal, so 0 is not evidence the snippet is wrong). Best SSD, deals, gear, Xbox storage: 0 impressions; storage: 1. | Windsor Search Console rows (content/learn/search-daily.json) |
| Placement | The first affiliate link was never above the fold: 2.8-9.8 phone screens down (gear 7.6, best SSD 4.2, storage 5.5, PS5 Pro 9.8, /es/equipo/ 8.5). | live Playwright audit |
| On-page click measurement | Did not exist: the funnel jumped from page views to Amazon's site-wide dashboard, so no page could be credited or blamed. | studio/funnel.py before Dec 8 |
| Artificial clicks | None from our automation now: link checks open Amazon untagged (studio.linkhealth); browser tests abort Amazon requests. | studio/linkhealth.py; tests |

## What changed (Dec 8)

1. **On-page affiliate click count** (all 24 baseline pages): a click on an Amazon (`/e/aff/`) or Razer (`/e/affrz/`) link
   is counted once per page view per store, with the blank counted page every feature count uses. The link is untouched
   (direct merchant link, no redirect, no cloaking, nothing appended); nothing about the product is sent; the guide is
   known from the counted page's referrer; "don't count my visits" turns it off. /privacy/ and /es/privacidad/ updated;
   docs/PRIVACY-FEATURE-COUNTS.md has the inventory row. Code: studio/sitelinks.py (`AFF_COUNT_JS`), tools/site_guides.py
   (`aff_count_everywhere`). Test: tests/test_affcount.py (a real-browser run, Amazon requests aborted).
2. **Quick answer + pick under the opening paragraph** on the 10 storage/gear pages (EN + ES): the purchase question
   answered in one line from the page's own sourced sections (Sony/Xbox rules), the free route first where the page has
   one, the disclosure first, then the one listing the page already recommends. Build stops if a page isn't on the
   licensing baseline or a product isn't already vetted on that page. These pages use our own graphics, not Rockstar
   imagery. First affiliate link, phone: gear 7.6 -> 1.6 screens, best SSD 4.2 -> 1.3, storage 5.5 -> 1.5, Xbox storage
   -> 1.5, PS5 Pro 9.8 -> 3.8 (the verdict stays first), /es/equipo/ 8.5 -> 1.4, mejor SSD 4.4 -> 1.5. Desktop: the
   pick is above the fold on 7 of the 10 pages (none of the 6 measured before the change had a link above the fold).
3. **Funnel** (`python -m studio.funnel`): video -> site (YouTube-referred visits + counted /v/ link clicks) -> visits ->
   buying-guide page views -> on-site affiliate clicks per page (new) -> Amazon clicks -> ordered -> shipped -> earnings,
   each stage with its own source and period. Before the count went live a window says "not measured", never 0.
4. **Checkpoints**: launch batch `amazon-recovery-2026-12-08` in content/learn/guide-launches.json, 24 h / 72 h / 7 d /
   28 d, with baseline windows ending Dec 7 (`python -m studio.guidelaunch --due` in the 1:05 PM report). Each page
   window now carries `affiliate_click_views` (from Dec 9).

Not changed, on purpose: no Amazon links in YouTube or Instagram (not listed properties; licensing hold), no new
affiliate pages, no links next to the map, no prices, no title rewrites on the PS5 Pro page (sample too small).

## How to read results

- Our on-page count is **page views with an affiliate-link click**, not Amazon's click count (opt-out browsers are
  missing; Amazon filters some clicks) and never revenue. Amazon clicks, orders, shipped items and earnings come only from
  the owner's dashboard snapshots (`python -m studio.revenue snapshot amazon ...`) or an imported Associates report.
- Ordered items are not earnings; only shipped, non-returned items earn.
- With ~15 page views a week on the storage/gear pages, a week of data can show whether the boxes get clicked at all,
  not a conversion rate. The binding constraint is qualified traffic to these pages.
- **Measurement risk:** the feature-count pipeline (same blank counted pages) recorded 4 events on Nov 30 and none
  since, while the map pages had 82 page views in Dec 1-7. The mechanism is unchanged since Nov 30 (the Dec 7 service
  worker skips /e/ and /v/), so "very few real interactions" is the likely reason, but it is not proven: this cloud
  container can't reach Cloudflare's beacon host, so we can't run a positive control from here (it also means none of
  our own browser tests can be counted). Rule: if buying-page views continue and no `/e/aff/` row arrives by the 7-day
  readout (Dec 15), the on-page count is reported as **unverified**, never as zero clicks.

## Live verification (Dec 8, 14:10 ET, after the site release)

All 10 pages, phone (iPhone 13) and desktop (1280x800): quick box present, disclosure before the first link, links
`https://www.amazon.com/dp/<ASIN>?tag=vicereplay-20` only, no prices, counter script present, 0 JavaScript errors.
One test click on the storage guide (Amazon request aborted, counter answered locally) opened a new tab to the tagged
listing and fired `/e/aff/` once. `/e/aff/` and `/e/affrz/` answer 200 with noindex. Baseline launch batch
`amazon-recovery-2026-12-08` published_at 2026-12-08 14:03 ET.

## Owner-only options (no action needed for the changes above)

- **Tracking IDs per placement** (Associates Central -> Account Settings -> Manage Tracking IDs): e.g. one ID for the
  storage guides and one for /gear/ + /es/equipo/. Amazon's reports would then split clicks, orders and earnings by
  placement. Free. We would switch the tag per page group only after the IDs exist and are confirmed.
- **Associates report export** (Reports -> download Orders/Earnings by day): `python -m studio.revenue import <file>`
  gives per-day figures instead of 7- or 30-day totals.

## Next measurable checks

- Dec 9-10: first complete day with the on-page count (Dec 9); confirm `/e/aff/` rows arrive in web-daily.json.
- Dec 11 (72 h) and Dec 15 (7 d): launch-batch readouts per page; Amazon dashboard snapshot for Dec 8-14 when the
  owner shares one.
- Traffic to the storage pages: the public 2-minute storage video ("Not Enough Space?", 25 views) already links to the
  storage guide in its description; the SSD Shorts route viewers only through search and the related-video link (Shorts
  description links aren't clickable). Video -> site arrivals are counted in the funnel's first line; the website side
  is tracked per page in the same batch. More traffic to these pages has to come from search and from new useful guides
  and videos, not from more links.
