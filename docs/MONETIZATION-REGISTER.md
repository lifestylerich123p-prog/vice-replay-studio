# Vice Replay monetization register (Phase 6, Nov 26, 2026)

> **Dec 1, 2026 (permanent owner decision rakuten-discontinued):** Rakuten Advertising and its merchants (GameStop, Newegg)
> are discontinued for good: never recommend, apply, migrate or contact. Amazon Associates and Razer continue.
> Compliance check Dec 1: Amazon links only on vicereplay.com (YouTube/Instagram off), 24 pages with Amazon links all carry
> the disclosure, 0 affiliate links on the map pages (licensing hold); Razer gate PASS, links only on /gear/ + /es/equipo/,
> contract re-checked Nov 30, 0 notices; site check 0 problems. Open risk: Amazon still needs 3 qualifying sales within
> 180 days of sign-up (none confirmed yet).

The full data is in `content/monetization/register.json`: 28 programs with eligibility, our real numbers, geo, cost,
disclosure, payment and sources.

**How this was checked:** this session couldn't open support.google.com or affiliate-program.amazon.com (DNS blocked),
so every entry is `search-summary-only`: a search read of the program's own pages, dated 2026-11-26. Anything taken
from third parties is marked unverified in the JSON. Nothing was applied for, signed or bought, and there are no
earnings estimates.

**Where we stand (repo numbers):** English channel 15 subscribers, 63 public videos, 40,140 lifetime views, about 0
long-form watch hours. Spanish channel 0 subscribers, 40 views. Site: 230 search impressions and 6 clicks (Nov 20-23),
no GA4. TikTok: 0 of 24 recent videos are 60 s or longer. Campaign and Amazon earnings: unknown (not recorded).

## Fix first (compliance, us = main chat)
1. DONE (re-checked Dec 1): no typed prices left in `content/affiliate.json`, tools/site_guides.py or the live
   description of S_H61BzbFKA (read back from YouTube). Amazon allows prices only from Amazon-served links or API data
   refreshed within 24 h.
1b. DONE Dec 1: Amazon links from before the Nov 26 gate removed from our top comments on 4 public English videos
   (kSufP4pt08I, S_H61BzbFKA, rHaMTePDRUQ, EJOdYW3sx44) with `python -m studio.comments clean` (read back; originals in
   content/learn/our-comments.json `affiliate_cleanup`). YouTube isn't a listed Associates property. Still in the
   descriptions of 4 PRIVATE videos (RmONg7-uN4w, MIvka1jBpJ0, 3T1de9Fnygg, PJgR2lmq_Nc): not visible; remove the link
   before any of them is made public. Lesson L-legacy-affiliate-links. **Dec 6:** done. All 4 private descriptions and 2
   hand-uploaded public ones (GjhaJdjHR4Q, YqnShunG7WY) have no Amazon links (read back); they carry the affiliate
   disclosure line instead (FTC, owner Dec 6). The live scan now reads every channel upload (lesson L-affscan-registry-only).
2. After Nov 30, take down the Black Friday "on sale" and "best deal this week" lines (tools/site_guides.py DEALS).
3. Owner decision: 6 Lacy campaign clips (12,422 views) are still public on Vice Replay. The owner's Nov 20 rule says
   campaign clips go on ClipCircuit, and the YPP review judges the whole channel for reused content. Set them private
   (never delete) or keep them; the owner decides.

## Register

| Program | Status | Next step | Who |
|---|---|---|---|
| Amazon Associates (vicereplay-20) | eligible-owner-action (P1) | Check account status, 180-day deadline, sales count, tax interview and payment method in Associates Central; report to main chat | Owner (us: fix the prices above) |
| YPP fan-funding tier, English | not-eligible-yet (P1) | Turn on eligibility alerts in Studio > Earn; track 500 subs + 3M Shorts views/90 d or 3,000 h | Owner (alerts), us (tracking) |
| YPP ad-revenue tier, English | not-eligible-yet (P1) | Plan for the Feb 1, 2027 bar: 1,000 subs + 8,000 h or 20M Shorts views/90 d (confirmed, answer/12843009) | Us |
| Shorts Creator Pool (both channels) | not-eligible-yet (P2) | Only after the ad tier. From Feb 2027 it also needs 10M Shorts views/90 d each month | Us |
| Whop Content Rewards (GTA 6, on ClipCircuit) | active (P2) | Record real earnings in tracker.md; decide on the 6 public Lacy clips | Owner |
| YPP both tiers, Spanish | not-eligible-yet (P3) | Grow per docs/ES-RECOVERY.md; separate application later | Us |
| Razer Affiliate Program (Impact) | **ACTIVE (owner confirmed Nov 29)**; site links OFF until promotional terms are verified | Owner created tracking link razer.a9yw.net/xJgQa1 (Nov 29). Impact invitation email Nov 29. Commission, allowed methods, approved properties and regions not visible to us (no Impact access); owner sends them (OWNER-TODO 7h) and the links then go live without another routine approval. Integration built and preview-tested. Measured only from Impact exports (`studio.revenue import-impact` / `snapshot razer` / `report`). Terms + money: private Drive record | Owner → us |
| Newegg (Rakuten) | ON_HOLD_FLORIDA_ELIGIBILITY | Not joined, agreement not accepted, no tracking link, no links allowed. Eligibility email sent Nov 29 (owner; seen in Sent), no reply yet. Wait for the written answer; owner decides. Offer details + concerns + follow-up draft: private Drive record (repos are public) | Owner |
| Rakuten Advertising (network) | **PROFILE 3/4 (owner, Nov 30)**: login, channel details, company details and payment method done; tax verification NOT confirmed | Remaining onboarding step: partner with an advertiser (owner's decision; we never apply). Candidates: content/research/2026-11-30/rakuten-advertisers.md + affiliate-partners-2026-11-30.md. Rakuten announced (Apr 28, 2026) a move of publishers onto impact.com: linking goes through Rakuten's one-time email ("Action Required: Connect or Create Your impact.com Account"); linked accounts keep contracts and old links redirect for at least a year; unlinked accounts get a separate Impact account whose payouts stay there (help.impact.com, read Nov 30). Which Impact login to link is the owner's call (two exist). Details: content/research/2026-11-30/impact-consolidation.md. Account details: private Drive record | Owner (applications) |
| SteelSeries | APPLICATIONS_CLOSED | Owner's Nov 29 attempt: applications unavailable. Re-check occasionally; no repeat applications or extra accounts | None now |
| Best Buy + Best Buy Mobile Solutions | **REMOVED from research (owner, Nov 30)** | Not working for the owner; no further investigation (history: Impact declined Nov 18) | None |
| AdSense (site) | research (P3) | Decide whether to run ads at all, and only on pages without Rockstar map/screenshots | Owner |
| Mediavine Journey | not-eligible-yet (P3) | Create a GA4 property so sessions can be measured (needs 5,000/month from 7 countries, domain 4+ months) | Owner, then us (tag) |
| PlayStation Direct (Partnerize) | research (P4) | Optional application once traffic is steady | Owner |
| Microsoft Store / Xbox | research (P4) | US network conflicting (Impact vs Rakuten); owner checks both dashboards read-only (OWNER-TODO 1). No application | Owner (look-up) |
| Raptive | not-eligible-yet (P4) | Wait: 25,000 pageviews/month | None now |
| YouTube Shopping affiliate | not-eligible-yet (P4) | Needs YPP | None now |
| YouTube BrandConnect | not-eligible-yet (P4) | Needs the YPP ad tier | None now |
| Direct sponsorships / seeding | research (P4) | Review any inbound offer; media kit from real Studio numbers only | Owner |
| Lurkit | not-eligible-yet (P4) | At 250 YouTube subs; keep TikTok a personal account | Owner |
| TikTok Creator Rewards | not-eligible-yet (P4) | Check the follower count; pays only for 1 min+ videos | Owner |
| Amazon Afiliados MX / ES | research (P5) | Only if Spanish traffic from MX/ES appears | None now |
| GameStop, Green Man Gaming | research (P5) | GameStop has third-party data only; GMG waits for a GTA 6 PC edition (none announced) | None now |
| Ezoic | not-eligible-yet (P5) | Don't apply to the Incubator early (a rejection is permanent) | None now |
| Instagram Gifts | research (P5) | Check eligibility in the Professional Dashboard | Owner |
| Premium site features (tips / ad-free) | research (P5) | Only after map usage is measured; nothing Rockstar-made behind a paywall | Owner decides |
| Original digital products | research (P5) | Free checklist first to test demand; our own work only | Owner decides |
| Grey-market key resellers | rejected-trust-risk | Never | n/a |
| Selling Rockstar's map/assets | rejected-trust-risk | Never | n/a |
| Gambling/crypto/"free money" sponsors | rejected-trust-risk | Never | n/a |

## Affiliate placements allowed today (Amazon account status unknown)
- **vicereplay.com pages:** yes. owner.md says the site is listed in Associates Central. Keep the footer and box
  statement "As an Amazon Associate I earn from qualifying purchases", rel="sponsored", and no typed prices.
- **YouTube long-video descriptions and our own pinned comments:** only if the owner confirms the channel URL is
  listed in Associates Central (Amazon expects established social pages, "in most cases at least 500 followers"; we
  have 15). Until then, link to vicereplay.com/gear instead. Any video that recommends gear says so out loud or on
  screen, early (FTC).
- **Shorts descriptions:** no (links aren't clickable).
- **Spanish channel, Instagram, TikTok:** no (not listed, and amazon.com links pay only on US-store orders).
- **Email/DMs:** only to people who opted in (we have no list). **PDFs, printables, e-books, offline:** never.

## What we will NOT do
- Sell, paywall or put on merch anything Rockstar made: the official map, screenshots, logos, trailer footage, music.
- Use grey-market key resellers (G2A, Kinguin, Eneba, CDKeys and similar).
- Promote gambling, skin/case betting, crypto casinos, "free GTA money", modded accounts, cheats or account sales.
- Type Amazon prices by hand, invent deals, or use fake scarcity ("today only") or stale "on sale" claims.
- Post an affiliate or sponsored link without a disclosure next to it, and in the video when the video recommends it.
- Claim we used or tested a product we didn't.
- Post GTA 6 campaign clips on Vice Replay (they go on ClipCircuit), or repost other creators' videos.
- Publish revenue projections or treat a search summary as a page we read.
- Apply, sign, accept terms, or enter tax or bank details for the owner.

## YPP eligibility tracker (updated Nov 29; each channel on its own, never combined)
Thresholds read through search summaries (support.google.com is blocked here; re-read answer 72851 / 12843009 /
13376398 when reachable). Today: 1,000 subs + 4,000 public watch hours (12 months) or 10M Shorts views (90 days).
**From Feb 1, 2027 for new applicants: 1,000 subs + 8,000 hours (365 days) or 20M Shorts views (90 days)**; existing
members keep their status if they accept the new terms by Jan 31, 2027; Shorts Creator Pool revenue reportedly needs 10M
Shorts views per 90 days, ongoing. Fan funding (expanded YPP): 500 subs + 3,000 hours or 3M Shorts views (secondary sources
also mention 3 public uploads in 90 days). YouTube Shopping affiliate: YPP members with 500+ subscribers in eligible
countries (YouTube blog, March 2026; a help-page snippet still says 10,000: unresolved). Originality: the inauthentic
(mass-produced/repetitive) content policy applies to the whole channel at review and after.

Measured Nov 29 (YouTube Analytics API, Nov 29 2025 - Nov 29 2026; "qualified" counts are Studio-only, so these are labelled proxies):

| Channel | Subscribers (net) | Shorts views / engaged | Long-form views / engaged | Long-form watch hours (proxy for qualified public hours) | Subs gained per 1,000 engaged views |
|---|---|---|---|---|---|
| English | 15 (24 gained, 10 lost) | 40,649 / 17,431 | 482 / 170 | 2.5 h (152 min); Shorts minutes 5,951 don't count toward hours | Shorts 1.3; long-form 5.9 (n=170 engaged views: preliminary) |
| Spanish | 0 | 43 / 14 | 0 / 0 | 0 h | 0 |

| Tier | English | Spanish |
|---|---|---|
| Ad revenue (Feb 2027 bar) | 985 subs + 7,997.5 h (or ~20M Shorts views) short | 1,000 subs + 8,000 h short |
| Fan funding | 485 subs + 2,997.5 h (or ~3M Shorts views) short | 500 subs + 3,000 h short |
| Shopping affiliate | needs YPP first | needs YPP first |
| Originality risk | medium: one TTS voice + card style on every Short; mitigation = gameplay, tests, tutorials | same |

Reading: Shorts views alone are far from either bar (40,649 of 3M-20M); watch hours only come from long videos, and the
English long videos have 2.5 hours in a year. Long-form is a route to test (the vehicle pilot), not a guaranteed one.
No buying views/subs; no repetitive mass-produced uploads.

## Amazon product data (Nov 29)
Amazon's Creators API replaces PA-API 5 (PA-API retirement reported for spring 2026) and needs **10 qualifying sales in the
last 30 days** (Amazon's Creators API docs, via search summaries; affiliate-program.amazon.com is blocked here). We have no
imported Associates report, so sales and earnings are "not available" and the API is out of reach: no development time on
automated prices. Until then the site shows no typed Amazon prices or availability ("check the price on Amazon"),
disclosure before the first link on every page (studio.sitecheck enforces it).

## Website merchants + measurement (Nov 29, Razer directive)
- One file decides which merchant links the site may show: `site/affiliates.json` (Amazon ON, Razer OFF). The builder
  emits a merchant's links only when `enabled` is true; `studio.sitecheck` fails the build if a disabled merchant's
  domain appears, if an affiliate link lacks `rel="sponsored"`, or if the disclosure doesn't come before the first link.
- Gear advisor (/gear/, /es/equipo/): console picker, storage rules quoted from PlayStation and Xbox support pages,
  a storage calculator (runs in the browser, nothing sent), and accessory categories with merchant-neutral links
  (Amazon search links today; Razer appears automatically once enabled). Every card says "Tested by us? No".
- Budget tiers (Under $50 / $50-100 / $100-200 / $200+): **not built**. We have no verified price source we may show
  (Amazon forbids typed prices outside its API; no Creators API access) and inventing tiers would be a price claim.
  Build them only with a permitted, live price source.
- Earnings: `python -m studio.revenue report` shows Razer clicks/conversions/approved/pending and Amazon
  clicks/orders/shipped/earnings from imported official exports only, and "Not available" until one is imported.
  On-page count (Dec 23, round 2 review: this line used to say the site has no click tracking, untrue since Dec 8):
  since 2026-12-09 (the first complete ET day with it live) pages with affiliate links count THAT an Amazon (/e/aff/)
  or Razer (/e/affrz/) link was clicked, at most once per page view per merchant, by loading that blank counted page
  (a Cloudflare Web Analytics page view, `studio/sitelinks.py` AFF_COUNT_JS); off with "don't count my visits".
  It is our count of page views with an affiliate-link click, not Amazon's clicks and never revenue; earlier days are
  "not measured", never 0 (`python -m studio.funnel`, `python -m studio.revenue report`).
  The links themselves stay direct merchant links: not cloaked, not redirected through our own domain.

## Candidate affiliate programs (Nov 29 research; nothing applied for)
Full table, sources and basis: docs/AFFILIATE-PROGRAMS-2026-11-29.md. Every term there is from search summaries (no
official page was reachable from this environment), so each one is re-checked inside the network dashboard before the
owner applies. Ranked by fit with storage/controllers/headsets, then by how checkable the terms are:
1. SanDisk (CJ): PS5 SSD (Optimus GX PRO 850P / SN850P), Xbox C50 card, USB drives; free, 90-day window; base rate unverified.
2. Logitech G / Astro (Impact, existing account): headsets; official page: 5%, 30 days. Risk: may refuse "violent" or IP-infringing sites.
3. PowerA (Impact): licensed controllers; "up to 10%", base rate + cookie unverified.
4. Walmart (Impact): broad; 1-4% (old pages), approves each site/post, "#WalmartPartner"/"paid link" wording.
5. GameStop (reportedly Rakuten): very relevant, terms unverifiable; owner can look it up in Rakuten.
6. B&H Photo: 2% then 3% (official agreement), payout threshold conflicting; California-only clause.
7. PlayStation Direct (Partnerize): PS5 Pro, DualSense, PULSE; rates third-party only.
Not pursued: Crucial (Micron left consumer business), Target (family-friendly sites only), eBay (24 h cookie),
HyperX (creators only), WD (gaming SSDs moved to SanDisk). No Florida exclusion found for any candidate (snippets only).
Rakuten publisher basics (help-center summaries): W-9 by the master user (else 24% backup withholding), $50 payment
threshold per network, PayPal/ACH/check, inactivity fee after 12 months without commissions, disclosure starting with
"Disclosure:" above the fold. Licensing hold still applies: a new merchant only on already-reviewed pages.

## Razer products (Nov 29 research; shown only once Razer links are switched on)
Every fact below is from search summaries of Razer's and the console makers' pages (razer.com isn't reachable from this
environment), so the cards make no claims beyond the edition and platform; "Tested by us? No" on every card. Razer links
go to Razer's store front (no product deep links yet), so each card names the exact product and edition.

| Advisor category | Razer pick (store link label) | Why it fits | Main caveat | Amazon card in the same slot |
|---|---|---|---|---|
| Headset (all consoles) | BlackShark V3 Pro, "for PlayStation" or "for Xbox" edition | console editions with their own wireless dongle; PS edition reported as officially licensed for PS5, Xbox edition as licensed by Xbox | editions aren't interchangeable; PS5 has no Bluetooth audio, so the dongle is needed; top-tier model, more than many players need | broad search across brands and prices (more choice, more wrong-edition risk) |
| PS controller | Raiju V3 Pro for PS5 | reported as officially licensed for PS5 | sources disagree on haptics/rumble: we claim neither; the stock DualSense stays the default pick | DualSense search |
| Xbox controller | Wolverine V3 Pro (Xbox Series X\|S and PC) | reported as officially licensed by Xbox; listed by Xbox | wireless needs its USB dongle; no PlayStation | Xbox Wireless Controller search |
| Storage | none | Razer sells no console storage | | Amazon stays the only option |

Not recommended for console GTA 6 players: Kitsune (leverless fight stick, no analog sticks), Barracuda X Chroma for Xbox
players (no Xbox wireless), PC-only editions (easy wrong buy from a store-front link), discontinued bundles.
Re-check before relying on details (needs razer.com allowed or the owner's eyes): Raiju V3 Pro haptics, BlackShark V3 X
HyperSpeed US availability, BlackShark V3 Pro for Xbox in USB mode on PS5. PS5 Pro: say "works with PS5 accessories"
only, never "PS5 Pro certified". Commission/cookie/region terms: private Drive record only (public summaries conflict).

**Separate measurement:** Amazon from Associates Central CSV/snapshots (`studio.revenue import` / `snapshot amazon`), Razer
from Impact exports (`import-impact` / `snapshot razer`); `python -m studio.revenue report` prints each merchant on its
own and "Not available" until a report exists. The site sends no click events, links aren't cloaked or redirected, and
our tests never request a tracking URL (checked in the preview run: 0 requests to Razer or Amazon hosts).


## Removed from research (owner, Nov 30)
Best Buy and Best Buy Mobile Solutions: not working for the owner; do not investigate further.

## Impact consolidation (owner, Nov 30: "make existing accounts profitable")
Impact Trackonomics, Nov 29 (owner): 1 tracked click across Impact, 0 sales, 0 leads, $0. Not attributed to Razer until the click report names the program. The Razer contract isn't in email; the owner reads it in Impact (path in OWNER-TODO 1). Microsoft/Logitech G/Corsair/Lenovo are looked up through the existing Impact login only (no new networks). Research: content/research/2026-11-30/impact-consolidation.md.

## GameStop (Rakuten): APPLICATION_PENDING (owner applied Nov 30, 2026)
US network, 24-hour referral window. Offer terms and IDs: private Drive record only (public repo). Links stay OFF until approval is confirmed and eligibility, the SKU exclusion list and promotional restrictions are verified, and the owner confirms. Decision email checked read-only daily (12:41 PM ET run). Amazon stays the primary partner (payment info submitted by the owner Nov 30; tax interview status not stated). Product strategy: content/research/2026-11-30/gamestop-strategy.md.

## Razer (Impact): ACTIVE_CONTRACT_CONFIRMED, terms reviewed by the owner (Nov 30, 2026)
Contract effective Nov 29; the owner reviewed the CURRENT terms and policies (they changed recently; earlier third-party research is superseded). Terms only in the private Drive record. Owner authorized conditional activation on /gear/ and /es/equipo/ only. Activation gate (`python -m studio.affiliate status`, studio.affiliate.razer_gate): website property approved, Florida/US eligibility, stand-down policy read, approved assets only (text links), contract re-checked within 35 days, no unresolved notice, website channel only; product deep links only from Impact with the SKU checked against the ineligible list. studio.sitecheck blocks Razer/Impact images, iframes, scripts and pixels on every page, Razer links outside the gear pages, hand-built URLs, and coupon/discount-code or official-representation wording. Impact exports keep pending, approved, locked, reversed and paid commissions apart (only paid = received). Contract notices from the daily mail check switch links off until reviewed. Paid search, trademark bidding, Razer-branded domains and incentives: never (no ads, $0 budget).

## Razer links LIVE (Dec 1, 2026)
vicereplay.com verified in Impact (owner). Razer program policy (razer.com/affiliate) and Impact's stand-down policy read directly: no restriction on content websites or Florida; stand-down covers extensions/toolbars/in-cart tools only. Generic Impact store link as plain text on /gear/ and /es/equipo/ (3 categories each: PS5 charging stand, Wolverine V3 Pro, BlackShark V3 Pro); Spanish lines say US store only; no 'official' wording; disclosure first. Ineligible-SKU list not visible here: commission is never assumed. Tracking: Impact exports only.

## Amazon Associates records (Nov 30 night)
OWNER-REPORTED (not verified platform records): 41 clicks month to date (Nov 30 night; Nov 29: 40 clicks, 1 ordered, 0 shipped, $0.00); payment information submitted. VERIFIED platform records: none yet (no Associates export imported). Tax interview and sign-up date: not reported. Revenue stays "unavailable" until Amazon's own export is imported (docs/AMAZON-REPORT-IMPORT.md).
