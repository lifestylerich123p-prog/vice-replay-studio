# Monetization research, Nov 30, 2026

Research only. Nothing was applied for, signed, accepted, bought or created, and nobody was contacted. No upload, post or
comment command was run. Cost: $0 (free web search). There are no revenue estimates in this file: earnings are reported
only from official exports, and they are "not available" where none exist.

Builds on (and doesn't repeat): docs/MONETIZATION-REGISTER.md, docs/MONETIZATION-2026-11-26.md,
docs/AFFILIATE-PROGRAMS-2026-11-29.md, docs/OWNER-TODO.md (7h-7l), site/affiliates.json, rights/licensing-requests.json,
content/legal.md.

## How this was checked

- **No official page could be read directly today.** `support.google.com` and `affiliate-program.amazon.com` both failed
  DNS from this session (not on the session's allowed network list). I stopped trying other hosts, as the tool
  advised. OWNER-TODO item 1 (allow the research sites) is still open.
- **Labels used below:**
  - **search summary (official)**: the search engine's summary of the program's own page at the URL given. I did not
    read the page.
  - **search summary (press)**: trade press or news coverage.
  - **third-party**: blogs and directories. Often stale or conflicting, and never treated as verified.
  - **repo**: numbers read from this repository's files today.
- Every term below should be re-checked in the program's own dashboard before anyone relies on it.

## Where we stand today (repo numbers only)

| Item | Number | Source (repo) |
|---|---|---|
| English channel | 15 subscribers; 44,822 lifetime views; 75 public, 3 scheduled, 25 private videos; 8,431 views in the last 7 days; 74% of views from the Shorts feed | content/learn/growth-audit.json (read 2026-11-30 08:14 UTC) |
| English engaged views (the YPP metric) | 16,076 engaged of 38,558 views, Nov 16-27 (42%) | growth-audit.json `daily` |
| English long-form watch hours | 2.5 h in 12 months (proxy). growth-audit.json has no watch-hour field | MONETIZATION-REGISTER.md (Nov 29 measurement) |
| Spanish channel | 0 subscribers; 115 lifetime views; 19 public, 3 scheduled | growth-audit.json |
| Website, exact days Nov 21-28 | 159 page views, 132 visits (19.9 page views and 16.5 visits a day). Visits are arrivals, not people, and may include our own checks | content/learn/web-daily.json (Cloudflare) |
| Website visitor countries, same 8 days | US 43%; Mediavine's 7 countries 47%; Raptive's 5 countries 44%; EEA/UK/Switzerland 8% (11 of 130 country-attributed visits) | web-daily.json |
| Website, Nov 18-20 | sampled at 1 in 10, so coarse; Nov 29 partial: 89 page views, 38 visits | web-daily.json |
| Amazon Associates | owner's dashboard screenshot, Nov 29: 40 clicks, 1 ordered, 0 shipped, $0.00 earnings. No CSV report imported | `python -m studio.revenue report` |
| Razer (Impact) | partnership active (owner, Nov 29); site links OFF until promotional terms are verified; clicks/earnings not available | site/affiliates.json, revenue report |
| Campaign clips (Lacy pool) | 6 clips public on Vice Replay (views checked Nov 26: 9,557 / 1,855 / 1,009 / 8 / 7 / 2). Submitted, approved views, payout: unknown | content/campaigns/lacy-gta6.json, tracker.md |

## What is new since Nov 29

1. **Journey by Mediavine is 5,000 sessions a month**, counted only from the US, UK, Canada, Australia, Germany,
   France and the Netherlands. Mediavine's page is marked updated Nov 17, 2026. Many 2026 guides still say 1,000
   (a Jan 15, 2026 change), so ignore those. [S22]
2. **YouTube's July 2026 "inauthentic content" clarification** (press) groups ineligible content as generic/repetitive,
   unsatisfying, or AI personas on sensitive topics. YouTube calls it a clarification, not a new rule. The policy's
   examples include "image slideshows, templated storylines, or scrolling text with minimal or no narrative,
   commentary, or educational value" and "slideshows that all have the same narration". It applies to the whole
   channel. [S7, S8, S9] This is the closest description of our risk (see section 1).
3. **YouTube Branded Content Policy (reported Sept 2026, secondary sources only)**: YouTube may add the
   paid-promotion label automatically when it detects undisclosed sponsorships, and free products count as branded
   content. [S14, S15]
4. **Amazon Operating Agreement update, effective April 14, 2026** (Amazon's "What's changed" page, search summary):
   - a new definition says original content must add value through commentary, analysis or transformation;
   - Associates now get a Storefront and a Unique Creator Link after registration, not only Influencer Program members.

   [S29] Our guide pages are original text, but a page that is mostly links would be exposed under the new definition.
5. **Gift cards very likely earn nothing**: Amazon's US commission page lists Gift Cards among items that appear to
   earn no commission (partial snippet). Microsoft's program reportedly excludes gift cards (third-party), and
   Walmart excludes them (Nov 29). Don't build PlayStation/Xbox gift-card content for commission. [S28, S34]
6. **Amazon OneLink does not cover Mexico.** It covers Canada, UK, Spain, Germany, France and Italy, plus seven more
   (Japan, Singapore, Netherlands, Saudi Arabia, Poland, Sweden, Australia). Spain is in the simplified single-store-ID
   group, but payment and tax setup is per country, and Amazon's pages conflict on whether a separate account is
   needed. [S30]
7. **Best Buy**: Marketing Brew (April 2025) reported Best Buy's rate on Impact as 0% across categories, and the US
   cookie is reported as 1 day (third-party). This lowers it further. [S33]
8. **Lacy pool eligibility doubt (repo)**: content/channels.md (Nov 20) records that the Lacy pool needs a 100+
   follower account. Vice Replay's YouTube channel has 15 subscribers, so its 6 public Lacy clips may not count toward
   any payout at all. Only the Content Rewards dashboard can settle this.
9. **Contact page vs licensing hold (repo)**: the site's contact page offers "Sponsored segments in a GTA 6 video or
   Short", while the hold bars paid/sponsored posts until Take-Two answers. The owner decides whether the page should
   say sponsorships are paused (the main chat edits it on a yes).
10. **US tax forms (secondary sources)**: for payments made in 2026, the 1099-NEC/1099-MISC reporting threshold rose
    from $600 to $2,000, and the 1099-K threshold is back to $20,000 and 200 transactions (One Big Beautiful Bill Act,
    July 4, 2025). No form doesn't mean no tax: the owner's tax adviser decides. [S44]
11. **Content Rewards** reportedly runs as its own company since Aug 2026, with Whop processing payouts.
    Third-party sources put clipper-side fees around 7% and typical campaign rates around $1 per 1,000 views. None of
    this is verified. [S45]

## 1. YouTube monetization (both channels)

### Tiers (search summaries; check Studio > Earn for the channel's own status)

| Tier | What it pays | Requirement | Source |
|---|---|---|---|
| Expanded / fan-funding tier | memberships, Super Chat, Super Stickers, Super Thanks (creator gets 70% of net, per a help-page snippet), YouTube Shopping | 500 subscribers, 3 public uploads in 90 days, and 3,000 public watch hours in 12 months OR 3M public Shorts views in 90 days. **Unchanged in 2027** | [S1, S2, S4, S10] |
| Ad-revenue tier, until Jan 31, 2027 | ads on long-form (creator share 55%) and Shorts (45% of the creator's allocation) | 1,000 subscribers + 4,000 hours OR 10M Shorts views in 90 days | [S1, S10] |
| Ad-revenue tier, new applicants from Feb 1, 2027 | same | 1,000 subscribers + **8,000 hours (365 days) OR 20M Shorts views (90 days)**. Existing partners accept new terms by Jan 31, 2027 | [S2, S3, S4, S5] |
| Shorts ad revenue from Feb 1, 2027 | Shorts-feed ads and Premium | 10M qualified Shorts views in the last 90 days, ongoing | [S2] |
| YouTube Shopping affiliate | commission on tagged products | YPP member with 500+ subscribers (YouTube blog, March 25, 2026); older help text says 10,000 | [S11] |
| All tiers | | 18+, an available country (the US is one), no active strikes, 2-step verification, a linked AdSense for YouTube account. Meeting a threshold doesn't enrol a channel automatically | [S1] |

Notes:
- Since March 31, 2025, a Shorts view counts on every start or replay, but YPP eligibility and Shorts revenue still use
  **engaged views** (the old count). [S12]
- One third-party page says the 2027 change won't happen. YouTube's own blog post and several press reports say it
  will. I go with YouTube's post. [S2, S6]

### Where each channel stands

| | English | Spanish |
|---|---|---|
| Subscribers vs 500 / 1,000 | 15 (485 / 985 short) | 0 (500 / 1,000 short) |
| Shorts route | lifetime views 44,822 (all views; engaged is lower) = 1.5% of 3M, 0.45% of 10M, 0.22% of 20M. 3M in 90 days averages about 33,000 engaged views a day; the last 7 days averaged about 1,200 views a day | 115 lifetime views |
| Watch-hour route | about 2.5 h of 3,000 / 8,000 | 0 h |
| Earliest realistic tier | fan funding, and even that is far off | none in sight |

### Policy risk for a fan channel built on official screenshots

- **Reused content** (third-party material without significant original commentary or modification): our Shorts are
  our own lettering cards and narration over Rockstar press screenshots and the official map. That is a
  transformation, but a reviewer judges it. YouTube says permission from the rights holder does not settle reused
  content on its own. [S7]
- **Inauthentic content** is the bigger risk: one TTS voice, one card template and two Shorts a day fit the policy's
  "templated" and "same narration" examples if the videos look alike. The policy covers the whole channel. The
  register already rates this "medium". What lowers it:
  - the owner's gameplay;
  - real tutorials and answers that differ from video to video;
  - fewer near-duplicate formats.

  [S7, S8]
- **Campaign clips on the main channel**: the 6 public Lacy clips are another creator's footage. That is reused
  content at a YPP review. Recorded owner decision: keep them public until the pool is final, then set them unlisted.
- **Rockstar's policy** treats making money from its material as commercial use outside the fan policy (content/legal.md).

### Licensing hold

No YPP application on either channel until Take-Two answers in writing. A follow-up draft is due for owner review
around Dec 17. In practice the hold costs nothing today, because neither channel is near any tier. It matters if the
answer is still missing when a channel nears 500 subscribers.

**Cost:** $0. **Privacy:** none beyond YouTube's own terms. **Legal:** FTC disclosure for any recommendation (section 6).
**Next step:** us: keep the eligibility table in the register current from growth-audit.json; owner (optional, no
application): turn on the eligibility notification in Studio > Earn for each channel.

## 2. Website revenue (vicereplay.com, GitHub Pages)

### Networks compared with our traffic

At the Nov 21-28 rate, a 30-day month would hold about 600 page views and about 500 visits, about 230 of them from
Mediavine's seven countries. That is arithmetic on Cloudflare numbers, not a forecast.

| Network | Entry bar | We are | Payout | Basis |
|---|---|---|---|---|
| Google AdSense | no traffic minimum; 18+, own original content, HTML access, policy compliance | eligible on paper; content/copyright risk (below) | payment at $100; identity check and mailed PIN at $10; tax info from $0 | search summary (official) [S16, S17] |
| Journey by Mediavine | 5,000 sessions/month from US/UK/CA/AU/DE/FR/NL; GA4 access; reportedly the Grow script | about 230 qualifying visits/month (about 1/22 of the bar) | not verified | search summary (official) + third-party [S22] |
| Mediavine (full) | reportedly now $5,000 a year in ad revenue (was 50,000 sessions) | no | | third-party [S22] |
| Raptive | 25,000 pageviews/month; 50% from US/CA/UK/AU/NZ below 100,000 | about 600 pageviews/month; 44% from those countries | not verified | search summary (official) [S23] |
| Ezoic | 250,000 monthly users for sites added after Feb 19, 2026. Incubator: about 10-20 sites a month (sources conflict); a rejection is permanent | no | not verified | search summary (official) [S24] |
| Nitro (gaming) | official FAQ: "no set minimum", case by case; Nitro's blog: 100,000 visitors or 300,000 pageviews | no | not verified | search summary (official) [S25] |
| Playwire (gaming) | 500,000 pageviews (official FAQ) | no | | [S25] |
| Venatus (gaming) | 0.5M-1.5M pageviews (competitor/third-party) | no | | third-party [S25] |

### Content policy for a fan site using publisher screenshots
- Google's long-standing AdSense guidance: no ads on pages with copyrighted material the publisher doesn't own or
  license (it names images explicitly). Google may be cautious when a site can't show a legal basis. [S19]
- Our map uses Rockstar's official Leonida map, and many guides use press screenshots. Rockstar's policy says it
  doesn't cover advertising and calls money-making use commercial (content/legal.md). So **ads on those pages are a
  new commercial use**, and an AdSense review looks at the whole site. My reading, not Google's ruling: an application
  now risks a rejection and also breaks the hold.
- The 24 affiliate pages no longer show Rockstar screenshot thumbnails (content/legal.md, Nov 29). Ads limited to
  them would be cleaner, but ads.txt and the site review are site-wide.

### GitHub Pages
- GitHub's Pages limits page says Pages is not for running "your online business, e-commerce site, or any other
  website that is primarily directed at either facilitating commercial transactions". A guide site with a few
  affiliate links and ads is arguably not "primarily" commercial, but heavy ad or shop use raises the risk. GitHub
  doesn't mention ads or affiliate links. [S21]
- ads.txt must be served at the root domain (`vicereplay.com/ads.txt`). On Pages that means a plain file at the
  published site's root, which should work on a custom domain. I found no source confirming the Pages custom-domain
  case directly. Test by opening the URL after publishing. Nothing was added today (no `site/ads.txt` exists). [S20]

### Consent and privacy
- **EEA, UK, Switzerland:** personalized Google ads need a Google-certified, TCF-integrated CMP (EEA/UK since
  Jan 16, 2024; Switzerland since July 31, 2024). Google's own "Privacy & messaging" European message is certified and
  free. Without one, traffic gets only non-personalized or limited ads. About 8% of our visits come from these
  countries. [S18]
- **US:** Google's CMP also offers US state privacy messages. I found no Google mandate to use them. [S18]
- **Florida:** Florida's Digital Bill of Rights covers controllers with more than $1B in global revenue (plus other
  prongs), so it doesn't reach this site as a controller. [S26]
- **California:** CCPA's thresholds (about $25M revenue, among others) are also far above us. [S26]
- **Our privacy page:** it now says analytics are cookieless (Cloudflare). Ads (or GA4 for Mediavine) would set
  cookies, so the page needs new text, plus the consent message for EEA/UK/CH visitors. GA4 itself is free.

**Cost:** $0 for AdSense, GA4, Google's CMP and ads.txt. **Licensing hold:** treat site ads as blocked until a
written answer (new commercial use of official imagery). **Next step:** owner decision after Take-Two answers: ads or
no ads, and on which pages. Us: nothing now; the prerequisites are listed above. No application.

## 3. Affiliate

### Amazon Associates (active on vicereplay.com only)

| Point | Finding | Basis |
|---|---|---|
| Keep-alive rule | Amazon reviews the account after 3 qualifying sales within 180 days of applying; personal orders don't count; a rejected account can't be reinstated; an application can be withdrawn after 180 days without enough sales | search summary (official) [S27] |
| Our status | 1 ordered, 0 shipped (Nov 29 screenshot). Sign-up date, and so the deadline, unknown (OWNER-TODO 7l) | repo |
| Rates (US standard) | physical video games and consoles 1%; digital video games and televisions 2%; Gift Cards listed among items that appear to earn nothing; separate "Onsite" table lists consoles at 0.5% | search summary (official) [S28] |
| Payout | about 60 days after month end; direct deposit or gift card from $10, check from $100 | register (search summary, Nov 26) |
| Florida | no Florida exclusion found; Amazon's old excluded-state list (AR, CO, ME, MO, RI, VT; undated) doesn't include Florida; the account is already active | search summary [S32] |
| April 14, 2026 changes | "original content" definition; Storefront + Unique Creator Link for Associates | search summary (official) [S29] |
| Spanish audience | amazon.com links pay only on US-store orders. OneLink covers Spain (amazon.es) but not Mexico; each country needs its own payment and tax setup, and may need its own account | search summary (official) [S30] |
| Amazon Influencer Program | separate program (storefront, videos on Amazon); reviews followers and engagement, no published minimum | search summary (official + third-party) [S31] |
| Disclosure | "As an Amazon Associate I earn from qualifying purchases." next to the links; the Spanish line plus the English sentence; spoken or on screen when a video recommends a product | register; studio/affiliate.py |
| Prices | no typed prices; Creators API needs 10 sales in 30 days (out of reach) | register |

### Other no-cost programs (status unchanged from Nov 29 unless marked NEW)

| Program (network) | Requirement / terms as published | US/Florida | Payout | Fit | Status / next step |
|---|---|---|---|---|---|
| Razer (Impact) | partnership active; contract terms not visible to us | not verified | Impact: $10 vs $20 minimum (conflict); W-9; $10/month fee after 6 months unpayable | headsets, controllers | owner sends terms (7h); links then go live on reviewed pages |
| Logitech G / Astro (Impact) | 5% Logitech G and Astro, 30-day cookie; may refuse sites with "violence" or IP problems | US must be in scope; no state exclusion found | about 90 days after sale | headsets | owner reads the contract in the existing Impact account; no application |
| PowerA (Impact) | "up to 10%"; base rate and cookie not stated | none found | monthly after a 15-day lock | licensed controllers | owner reads terms |
| SanDisk / WD_BLACK (CJ) | "up to 10%", 90-day window; base rate unknown | none found | CJ $50 deposit / $100 check (old) | PS5 M.2 SSD, Xbox C50 card | owner decides whether a CJ account is worth it (free) |
| Walmart (Impact) | 1-4% (old pages); approves each site and post; "#WalmartPartner" / "paid link"; excludes gift cards | 18+ US resident | $10 (creator guide); about 90 days | broad | wait for steady traffic |
| Best Buy (Impact) | **NEW:** reported 0% across categories (2025 press); 1-day cookie (third-party) | | | high, but low value | not worth pursuing now |
| GameStop (reportedly Rakuten) | terms third-party only; 1-day cookie | unknown | Rakuten $50 | very high | owner checks whether it appears in Rakuten (7j) |
| PlayStation Direct (Partnerize) | new-customer model; rates third-party | US listed | unknown | high | owner reads terms later |
| Microsoft Store / Xbox (Impact) | "up to 10%"; **NEW:** gift cards reportedly excluded; Game Pass reportedly fixed bounties (third-party) | regional | third Tuesday after country minimum | medium | research only |
| Corsair/SCUF, Turtle Beach, HyperX | terms conflicting or creator-only | | | high fit, low verifiability | no action |
| Samsung (US) | **NEW:** no official US affiliate page found; one third-party says FlexOffers; one campaign listing shows "paused" | | | SSDs | no action |
| Seagate, Crucial | Seagate: no program found; Crucial: consumer business ending | | | | no action |
| Gift cards (PlayStation/Xbox) | **NEW:** likely 0% at Amazon, Microsoft and Walmart | | | | don't build gift-card pages for commission |
| Newegg (Rakuten) | ON_HOLD_FLORIDA_ELIGIBILITY | waiting for Newegg's written answer | | | nothing until it arrives |
| SteelSeries | applications closed | | | | none |

Network basics (Nov 29 research, search summaries):
- **Rakuten**: W-9 or 24% backup withholding; $50 threshold; PayPal/ACH/check; inactivity fee after 12 months; its
  disclosure must begin with "Disclosure:".
- **CJ**: free; $50 direct deposit.
- **Awin**: a **$1 refundable deposit**. That is spending, so it needs the owner's authorization.

**Licensing hold:**
- No new affiliate pages, and no affiliate links next to the map.
- A new merchant appears only on the 24 baseline pages (rights/licensing-requests.json).
- Amazon links in YouTube descriptions stay off for two reasons: the channels aren't verified as listed properties,
  and the videos are built on official screenshots (my reading of the hold; the owner confirms).

## 4. Sponsorship potential

| Route | Eligibility (published) | Us | Basis |
|---|---|---|---|
| YouTube BrandConnect | 18+, in YPP and eligible for ad revenue, available country; non-YPP creators can only accept a brand's reported deal, not search for brands. The old "25K US subscribers" figure isn't on the current help page | not in YPP | search summary (official) [S13] |
| StreamElements Mercury (YouTube) / sponsorships | "creators of all sizes" (company claim); invitation-based, judged on past sponsorship results; gaming campaigns usually pay for new players | possible later; needs an account (owner) | search summary (official) [S38] |
| Lurkit (keys, game campaigns) | Shorts/TikTok creators: account 90+ days old and 250 subscribers; key requests reviewed separately | 15 subscribers | search summary (official) [S37] |
| Woovit, Keymailer (keys) | Woovit has YouTube minimums (figures not seen); Keymailer publishes none | unknown | search summary [S41] |
| TikTok One Creator Marketplace | 18+, Community Guidelines; support page says 10,000 followers (varies by region); some projects 1,000+ | follower count not in repo | search summary (official) [S39] |
| Instagram Creator Marketplace | US only (testing); eligibility shown in-app | unknown | search summary (official) [S40] |
| Direct inbound deals | brand decides | contact page offers sponsored segments | repo |

Realistically, at 15 and 0 subscribers, offers would be free keys or products at most. The register gives no rates and
neither does this file.

**Legal:**
- FTC: a clear disclosure in the video itself, early, plus one near any link. Free products are a material
  connection (section 6).
- YouTube: tick "My video contains paid promotion" in Studio, which shows a disclosure at the start of the video.
- Instagram: use the Paid partnership label.
- Spanish videos: disclose in Spanish.

[S14, S42]

**Why the hold matters:** a paid or sponsored post built on official screenshots, artwork or the map is exactly the
commercial use Rockstar's fan policy excludes. CLAUDE.md bars it until a written answer.

**Next step:** owner decides whether the contact page should say sponsorships are paused pending the licensing answer.
Any inbound offer goes to the owner unanswered. No marketplace accounts.

## 5. Clipping / campaign revenue (existing arrangement only)

- Approved campaigns: Lacy pool (Content Rewards, joined Nov 19), KreekCraft ($1/1K, no clips recorded), Tomo
  (paused). GTA 6 clips post on ClipCircuit; non-GTA campaigns belong to ClipCircuit. No new sign-ups.
- **Earnings: not available.** tracker.md has no "submitted", "views" or "earned" entries for any clip.
- New and worth checking (repo + third-party):
  - **(a)** the Lacy pool's reported 100+ follower rule may exclude the Vice Replay YouTube posts (15 subscribers);
  - **(b)** Content Rewards reportedly runs as its own company with Whop payouts and fees of about 7% (third-party).
  [S45]
- Licensing hold: as written it covers official screenshots, artwork and the map, not streamer footage clipped under a
  campaign's terms. Rights still last only as long as the campaign's permission.
- **Next step:** owner opens the Content Rewards dashboard and notes:
  - campaign status;
  - which clips were submitted and approved, and the approved views;
  - whether the follower rule applied;
  - the payout date.

  The main chat then records them in content/campaigns/lacy-gta6.json and tracker.md.

## 6. Legal and privacy checklist (applies to every option)

| Rule | What it requires | Basis |
|---|---|---|
| FTC Endorsement Guides (16 CFR 255, revised July 2023) | disclosure "difficult to miss and easily understandable"; not hidden behind "more"; platform tools may not be enough; in videos, disclose in the video and near the links | search summary (official + law firms) [S42] |
| FTC Consumer Reviews and Testimonials Rule (16 CFR 465) | in force since Oct 21, 2024; bans fake or AI-written reviews and undisclosed insider reviews; civil penalties for knowing violations (proposal cited up to about $50,120 per violation) | search summary (official) [S43] |
| Amazon | exact statement, no typed prices, no offline/email-PDF links, listed properties only | register |
| Rakuten / Walmart | "Disclosure:" opener / "#WalmartPartner" or "paid link" | Nov 29 research |
| YouTube | paid-promotion box; Branded Content Policy (Sept 2026, secondary) | [S14, S15] |
| Privacy (site ads, GA4) | certified CMP for EEA/UK/CH; privacy page update for third-party cookies; Florida FDBR and CCPA thresholds not met | [S18, S26] |
| Tax | W-9 for each network (Impact, Rakuten, CJ, AdSense); 2026 1099-NEC/MISC threshold $2,000; Florida has no state personal income tax (general knowledge, not checked today); owner's adviser decides | [S44] |
| Licensing hold | no YPP, paid posts, new affiliate pages, links next to the map, or other new commercial use of official imagery until Take-Two answers in writing | content/legal.md |

## 7. What the licensing hold blocks

| Option | Status under the hold |
|---|---|
| YPP (both tiers, both channels), YouTube Shopping | blocked (explicit) |
| BrandConnect, sponsorships, paid posts, gifted products with obligations | blocked (explicit) |
| Amazon on the 24 baseline pages | allowed (existing, reviewed case by case) |
| A new merchant (e.g. Razer) on baseline pages | allowed once its terms are verified |
| New affiliate pages; affiliate links next to the map | blocked |
| Amazon links in YouTube descriptions | blocked in practice: property not verified, and the videos are built on official screenshots |
| AdSense or any ad network on the site | treat as blocked (new commercial use of a site built on the official map and screenshots) |
| Tips/supporter tier on the site | treat as blocked; owner decision later |
| Existing clipping campaigns | not covered as written; no new sign-ups |

## Ranked: no-spend opportunities

| # | Opportunity | Single next step | Who |
|---|---|---|---|
| 1 | **Amazon Associates on vicereplay.com** (only live revenue line; a lapse is permanent) | In Associates Central: note the sign-up date (deadline = +180 days) and qualifying sales so far. Download the Orders/Earnings CSV for `python -m studio.revenue import` (OWNER-TODO 7l) | Owner |
| 2 | **Razer via Impact** (partnership already active, integration built) | Send the Impact contract/terms screenshot: allowed methods, approved properties, disclosure, countries (OWNER-TODO 7h). Links then go live on the reviewed /gear/ pages under the owner's Nov 29 rule | Owner, then us |
| 3 | **Lacy pool payout** (existing campaign) | Open the Content Rewards dashboard. Note submitted/approved clips, approved views, whether the 100+ follower rule applied, and the payout date | Owner, then us records |
| 4 | **Rakuten account** (GameStop may be there) | Activate the login before the link expires (about Dec 1, 9:30 AM ET). Note the W-9 and payment status and whether GameStop is listed (OWNER-TODO 7j). Don't apply to anyone | Owner |
| 5 | **Logitech G / PowerA** (existing Impact account) | Read each brand's contract in Impact (rate, cookie, territory, content clauses on "violence" and IP). Decide later; no application | Owner |
| 6 | **YouTube fan-funding tier** (far off; application blocked by the hold) | Keep the eligibility table current from growth-audit.json. Optional: owner turns on the Studio > Earn notification | Us (owner optional) |
| 7 | **Sponsorship inbound** (blocked by the hold) | Decide whether the contact page should say sponsored segments are paused until the licensing answer | Owner decides; main chat edits |
| 8 | **Website ads** (AdSense first; others need far more traffic) | Decide after Take-Two answers whether the site carries ads at all, and on which pages. Prerequisites: consent message, privacy text, ads.txt | Owner |
| 9 | **SanDisk storage (CJ)** | Decide whether one more free network account (CJ, W-9) is worth it for the best storage fit | Owner |
| 10 | **Spanish-audience Amazon (amazon.es / Mexico)** | None now. Revisit only if Spanish pages show real ES/MX traffic; Mexico isn't in OneLink | None now |

**Not worth pursuing now:**
- gift-card pages for commission (likely 0%);
- Best Buy (reported 0%);
- the Ezoic Incubator (permanent rejection risk);
- Raptive, Playwire and Venatus (traffic 40x to 2,500x short);
- the Amazon Influencer Program (low followers; would put Amazon links on social pages that aren't listed);
- Awin (needs a $1 deposit, which is spending).

**Reminder for the main chat (not monetization research):** the site still says "Black Friday deals on Amazon" with
`DEALS_CHECKED = "Nov 28"` in tools/site_guides.py. The register's fix-first item 2 says to take the sale wording down
after Nov 30, so it needs a look tomorrow (`python -m studio.site_stale`).

## Sources

Every web source below was seen **only as a search summary** on 2026-11-30; no page was opened. "Official" = the
program's own domain.

YouTube
- [S1] https://support.google.com/youtube/answer/72851 (official: YPP overview and eligibility)
- [S2] https://blog.youtube/news-and-events/youtube-partner-program-updates-2027-new-opportunities-earn/ (official blog: Feb 1, 2027 changes)
- [S3] https://www.searchenginejournal.com/youtube-updates-partner-program-terms-shorts-payout-rules/585331/ (press)
- [S4] https://thenextweb.com/news/youtube-partner-program-doubles-entry-requirements-2027 (press)
- [S5] https://www.newscaststudio.com/2026/08/10/youtube-partner-program-monetization-changes-2027/ (press); also https://www.tubefilter.com/2026/08/10/youtube-partner-program-ad-eligibility-requirements-shorts/
- [S6] https://vidiq.com/blog/post/monetize-youtube-guide/ (third-party; includes the conflicting "no 2027 change" claim)
- [S7] https://support.google.com/youtube/answer/1311392 (official: YPP monetization policies, inauthentic and reused content)
- [S8] https://www.tubefilter.com/2026/07/13/youtube-inauthentic-content-monetization-policy-update/ (press)
- [S9] https://techcrunch.com/2026/07/20/youtube-clarifies-policies-around-ai-slop-and-upsetting-videos/ (press)
- [S10] https://support.google.com/youtube/answer/72902 (official: partner earnings, 70% fan funding); https://blog.youtube/news-and-events/new-opportunities-to-earn-and-changes-to-the-youtube-partner-program/ (official: 55% / 45%)
- [S11] https://support.google.com/youtube/answer/13376398 (official: Shopping affiliate); https://blog.youtube/creator-and-artist-stories/youtube-shopping-expansion-500-subscribers/ (official blog)
- [S12] https://www.searchenginejournal.com/youtube-changes-shorts-view-counts-no-change-to-monetization/543005/ (press: engaged views)
- [S13] https://support.google.com/youtube/answer/9385307 (official: BrandConnect)
- [S14] https://support.google.com/youtube/answer/154235 and https://support.google.com/youtube/answer/17596007 (official: paid promotion, Branded Content Policies)
- [S15] https://www.relevantaudience.com/youtube/youtube-automatic-branded-content-labels/ and https://ppc.land/youtube-will-label-brand-deals-that-creators-fail-to-disclose/ (secondary: Sept 2026 changes)

Website
- [S16] https://support.google.com/adsense/answer/9724 (official: AdSense eligibility)
- [S17] https://support.google.com/adsense/answer/1709871 (official: payment thresholds)
- [S18] https://support.google.com/adsense/answer/13554116 and https://support.google.com/adsense/answer/13554020 (official: certified CMP requirement, US state messages)
- [S19] https://adsense.googleblog.com/2009/02/my-content-your-content-other-peoples.html (official blog, old: copyright); https://support.google.com/publisherpolicies/answer/48182 (official: AdSense Program policies; full text not seen)
- [S20] https://support.google.com/adsense/answer/12171612 and https://developers.google.com/adsense/platforms/direct/ads-txt (official: ads.txt at the root domain)
- [S21] https://docs.github.com/en/pages/getting-started-with-github-pages/github-pages-limits (official: GitHub Pages prohibited uses)
- [S22] https://www.mediavine.com/application-requirements/ (official, marked updated Nov 17, 2026: 5,000 sessions); conflicting older third-party: https://www.jupiter.co/blog/mediavine-requirements-2026-how-to-qualify, https://www.outrank.so/blog/mediavine-requirements
- [S23] https://help.raptive.com/hc/en-us/articles/360032840891-How-do-I-apply-to-Raptive (official); https://www.searchenginejournal.com/raptive-drops-traffic-requirement-by-75-to-25000-views/558780/ (press)
- [S24] https://support.ezoic.com/kb/article/getting-started-ezoics-requirements, https://www.ezoic.com/incubator, https://www.ezoic.com/levels (official)
- [S25] https://nitropay.com/docs (official); https://blog.nitropay.com/nitro-vs-playwire-vs-venatus-which-ad-network-is-right-for-gaming-publishers/ (competitor blog); https://playwire.com/faq (official)
- [S26] https://iapp.org/news/a/the-ranging-impacts-of-floridas-digital-bill-of-rights and https://www.whitecase.com/insight-alert/florida-enacts-digital-bill-rights-joining-growing-privacy-landscape (secondary: Florida FDBR thresholds, CCPA comparison)

Affiliate
- [S27] https://affiliate-program.amazon.com/help/node/topic/G8TW5AE9XL2VX9VM (official: application review, 3 sales in 180 days)
- [S28] https://affiliate-program.amazon.com/help/node/topic/GRXPHT8U84RAYDXZ (official: standard commission statement); https://affiliate-program.amazon.com/help/node/topic/G4ARBJC7Z2NK48CA (official: onsite rates)
- [S29] https://affiliate-program.amazon.com/help/operating/compare (official: "What's changed", effective April 14, 2026)
- [S30] https://affiliate-program.amazon.com/help/node/topic/G2L3ZBRGXTS7EMEY and https://affiliate-program.amazon.com/resource-center/onelink-faq (official: OneLink)
- [S31] https://www.aboutamazon.com/news/retail/how-amazon-influencer-program-works (official: Influencer Program)
- [S32] https://developer.amazon.com/sdk/mobile-associates/faq.html (official, undated: historical excluded states)
- [S33] https://marketingbrew.com/stories/2025/04/29/broader-economic-factors-are-putting-pressure-on-best-buy-s-affiliate-program (press); https://getlasso.co/affiliate/bestbuy/ (third-party)
- [S34] https://www.authorityhacker.com/microsoft-affiliate-program-review/ (third-party: Microsoft gift-card exclusion, Game Pass bounties)
- [S35] https://www.samsung.com/us/business/partners/ (official) and https://www.creator-hero.com/blog/samsung-affiliate-program-in-depth-review-pros-and-cons (third-party)
- [S36] docs/AFFILIATE-PROGRAMS-2026-11-29.md (repo: all other merchant terms and their sources)

Sponsorship
- [S37] https://support.lurkit.com/how-to-join-lurkit-if-i-make-youtube-shorts-or-use-tiktok (official)
- [S38] https://support.streamelements.com/hc/en-us/articles/24499335976338-SE-Sponsorship-Eligibility-FAQ (official); https://www.tubefilter.com/2023/04/04/stream-elements-mercury-youtube-sponsorship-creator-economy-platform/ (press)
- [S39] https://ads.tiktok.com/help/article/about-tiktok-one-for-creators and https://support.tiktok.com/en/business-and-creator/tiktok-one/creator-marketing (official)
- [S40] https://creators.facebook.com/tools/branded-content (official, undated)
- [S41] https://intercom.help/woovit/en/collections/1137906-help-for-creators (official); https://www.creator-hero.com/blog/keymailer-pricing-and-review (third-party)

Legal, tax, clipping
- [S42] https://www.federalregister.gov/documents/2023/07/26/2023-14795/guides-concerning-the-use-of-endorsements-and-testimonials-in-advertising (official); https://www.ftc.gov/system/files/documents/plain-language/pdf-0205-endorsement-guides-faqs_0.pdf (official)
- [S43] https://www.federalregister.gov/documents/2024/08/22/2024-18519/trade-regulation-rule-on-the-use-of-consumer-reviews-and-testimonials, https://www.ecfr.gov/current/title-16/chapter-I/subchapter-D/part-465, https://www.ftc.gov/news-events/news/press-releases/2024/08/federal-trade-commission-announces-final-rule-banning-fake-reviews-testimonials (official)
- [S44] https://www.patriotsoftware.com/blog/accounting/1099-reporting-threshold/, https://www.avalara.com/us/en/blog/one-big-beautiful-bill-act-1099-reporting-threshold.html, https://support.stripe.com/questions/whats-new-for-the-2026-tax-season (secondary)
- [S45] https://findclout.com/blog/whop-content-rewards-fees, https://findclout.com/blog/how-does-content-rewards-work, https://contentrewards.com/articles/is-content-rewards-part-of-whop (official article), https://docs.whop.com/memberships-and-access/third-party-apps/content-rewards (official docs)

Repo files read: content/learn/growth-audit.json, content/learn/web-daily.json, content/campaigns/*.json,
content/campaigns/tracker.md, content/channels.md, content/monetization/register.json, site/affiliates.json,
rights/licensing-requests.json, content/legal.md, docs/OWNER-TODO.md, docs/MONETIZATION-REGISTER.md,
docs/MONETIZATION-2026-11-26.md, docs/AFFILIATE-PROGRAMS-2026-11-29.md, tools/site_guides.py (privacy and contact
text); command output of `python -m studio.revenue report` and `python -m studio.affiliate status` (read-only).
