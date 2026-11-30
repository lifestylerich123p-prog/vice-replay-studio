# Affiliate partner comparison for the owner (Nov 30, 2026)

**Research only. Nothing was applied for, joined, accepted or submitted, and no account was created. Cost: $0.**
**Best Buy and Best Buy Mobile Solutions are excluded by the owner's order and were not researched.**

This file adds to rakuten-advertisers.md and monetization-options.md (same folder) and
docs/AFFILIATE-PROGRAMS-2026-11-29.md. It doesn't repeat their Rakuten basics (W-9, $50 threshold, disclosure wording)
or their Newegg, Razer and Dell notes. It holds no account, publisher or program IDs, no emails and no payment or tax
details, because the repos are public.

## How this was checked
- Pages were fetched with `curl` through the session proxy on Nov 30, 2026. Each fact carries one of four labels:
  - **direct**: I read the page myself today.
  - **search summary**: a search engine's summary of the program's own page. I didn't read the page itself.
  - **third-party**: affiliate directories and blogs. These are often stale and often conflict, so none of their
    numbers is verified.
  - **unverified**: nothing readable either way.
- **Readable (direct):**
  - gamestop.com affiliate page and privacy policy;
  - Lenovo's US affiliate resources page and its Legion page;
  - the logitechg.com US footer;
  - Samsung's UK affiliate page;
  - impact.com's Rakuten migration FAQ;
  - xbox.com's Seagate card page;
  - the westerndigital.com home page.
- **Not readable from here:**
  - Blocked or JS challenge:
    - pubhelp.rakutenadvertising.com and www.corsair.com (Cloudflare "Just a moment" challenge, HTTP 403);
    - www.microsoft.com ("experiencing high demand" bot page, HTTP 403).
  - Refused by the proxy:
    - www.sandisk.com (shop.sandisk.com redirects there);
    - www.logitech.com;
    - microsoftaffiliates.com;
    - gamestop.rmaffiliate.com.
  - Gone or empty pages:
    - logitechg.com/en-us/affiliate-program (404);
    - westerndigital.com's affiliate URL (301 to the home page);
    - samsung.com/us/affiliate/ (404);
    - asus.com's US affiliate URLs (empty shell or redirect to the home page).
  - Not tried (not on the allowed list): app.impact.com, ui.awin.com, roccat.com, turtlebeach.com, hp.com/hyperx.com,
    seagate.com, 8bitdo.com.

## Summary

| Partner | Network | Accepting? | FL eligible | Commission (as published) | Cookie | Key exclusions | Fit for us | Evidence |
|---|---|---|---|---|---|---|---|---|
| GameStop | **Rakuten** (third-party; the join link's host suggests it: my inference) | Program page live with "Join Now" (direct) | not stated | 1.6-6.4%, 2%, up to 5% or 7% (third-party, conflicting) | 1 day (third-party) | unverified (pre-owned, digital, Pro, gift cards unknown) | **very high**: game, consoles, controllers, headsets, storage | page direct; terms third-party |
| Microsoft Store / Xbox | Impact in the US (search summary); Rakuten only in Australia (search summary) | unverified | not stated / unverified | "up to 10%" (search summary); 0.8-5.6% (third-party) | 14 days (third-party) | gift cards (third-party); Game Pass unclear (third-party says it pays a flat amount) | **high** (Xbox section) | official pages blocked |
| Logitech G (+ Astro) | **Impact** (direct: the logitechg.com footer links to Impact's Logitech-G brand page) | unverified | not stated (unverified) | Logitech G 5%, Astro 5% (search summary of logitech.com US) | 30 days (search summary) | unverified; "violence" refusal clause on the UK page (search summary) | medium-high (headsets) | network direct; terms search summary |
| Corsair (SCUF, Elgato) | Impact (third-party) | unverified | unverified | 1%, 2.4%, 3% (third-party, conflicting) | 30 days (third-party) | trademark bidding banned (third-party) | high (headsets, SCUF, Elgato capture) | third-party only |
| Samsung (US) | unclear: FlexOffers, CJ or Rakuten (third-party). **UK program is on Rakuten (direct)** | US: unverified | unverified | about 1.6% (third-party) | 14 days (third-party) | "non-commissionable SKUs" (third-party) | medium (PS5 M.2 SSDs) | UK direct; US none |
| Western Digital | CJ (search summary of the old page) | **affiliate URL now redirects to the home page (direct)**: status unknown | unverified | "up to 10%" (search summary) | 90 days (search summary) | unverified | low (now HDDs only, direct) | redirect direct |
| SanDisk (WD_BLACK gaming SSDs) | CJ + CreatorIQ (search summary) | "free, no minimum" (search summary) | unverified | "up to 10%" (search summary) | 90 days (search summary) | unverified | **very high** (PS5 M.2, Xbox C50 card) | search summary; site refused |
| Lenovo (Legion) | **Impact** (direct) | **yes**: Apply Now, about 14 business days (direct) | not stated (direct page silent) | Legion: 3% PCs and more, 5% Legion gaming accessories, 1% outlet; store minimum 2% (direct) | **3 days** (direct) | paid media only with approval; Lenovo images need permission (direct) | low (PC; GTA 6 is console-only) | **direct** |
| ASUS (ROG) | Awin, "ASUS (US & Canada)" (search summary of the Awin listing) | unverified | unverified | 1% default (search summary of Awin) | 30 days (search summary of Awin) | unverified | low (PC) | search summary |
| Turtle Beach | Impact or CJ (third-party, conflicting) | "anyone may apply" (search summary); an older article said "on brief hiatus" | unverified; "US sales" (third-party) | 4% or 5-10% (third-party) | 30 days (third-party) | unverified | high (console headsets, controllers) | search summary + third-party |
| HyperX | HP store on Awin; HyperX Partner Program is for creators (Nov 29 search summary) | unverified | n/a | 4% level 1 (third-party); "up to 10%" (2020 press release) | unverified | unverified | medium; creator-only | search summary + third-party |
| Seagate | no consumer affiliate program found | n/a | n/a | n/a | n/a | n/a | product fit high (Xbox card), but no program | search only |
| 8BitDo | none found | n/a | n/a | n/a | n/a | n/a | n/a | search only |
| SteelSeries | applications closed (owner, Nov 29) | no | n/a | n/a | n/a | n/a | n/a | repo |

**Rules for every row:**
- **Licensing hold.** A new merchant may appear only on the 24 baseline affiliate pages, never next to the official
  Leonida map, and never with official Rockstar images used to sell something. No new affiliate pages until Take-Two
  answers in writing.
- **Properties.** YouTube EN/ES and Instagram stay off until they're listed properties.
- **Disclosure.** Each merchant needs its own disclosure check before any link goes live. Rakuten wants text that
  starts with "Disclosure:" (Nov 29, search summary).

## Partners

### GameStop
- **Network:**
  - gamestop.com/affiliate.html (**direct**, Nov 30) says the program is free and pays "commission for click-throughs
    and purchases on GameStop.com". Its "Join Now" button points to `gamestop.rmaffiliate.com/register`.
  - That host was refused by the proxy. "RM" may stand for Rakuten Marketing, Rakuten Advertising's former name.
    That's **my inference, not verified**; a search found nothing on the domain.
  - The privacy policy (**direct**) says only "a third-party affiliate manager".
  - Third-party directories name Rakuten.
- **Accepting:** the page is live and invites sign-ups. Whether a new publisher is approved is unverified.
- **US / Florida:** not stated on either page.
- **Commission:** third-party only, and the figures conflict: 1.6-6.4%, 2%, up to 5% or 7%. **Unverified.**
- **Cookie:** search summary only: 1 day (several third-party sources agree).
- **Exclusions and restrictions:** unverified (pre-owned, digital, GameStop Pro, gift cards, coupon and trademark
  rules). The dashboard profile's Features and Services tab shows these.
- **Fit:** very high for the game, consoles, DualSense and Xbox controllers, headsets and storage.
  - The search page didn't render product names without JS, so whether GameStop lists GTA VI is unverified.
  - Traps:
    - a pre-owned code-in-box copy may already be redeemed: link new items only;
    - digital codes are US-region;
    - no Pro membership or gift-card pushes.
- **Hold:** only on the baseline storage, gear and edition pages; nothing beside the map.
- **Rakuten lookup (owner only):** Advertisers -> Find Advertisers -> search "GameStop" -> open the US profile and read
  the commission, return days and Features and Services. **Applying is the owner's decision.**
- **Sources:** https://www.gamestop.com/affiliate.html, https://www.gamestop.com/PrivacyPolicy.html (direct);
  https://getlasso.co/affiliate/gamestop/, https://geniuslink.com/blog/gamestop-affiliate-program/ (third-party).

### Microsoft Store / Xbox
- **Network:** Impact for the US. Microsoft's FAQ calls it a "private network powered by Impact" (search summary of
  microsoftaffiliates.com, Nov 29). Third parties say it has been on Impact since 2018.
  - Rakuten's case study is about **Australia** (search summary). A Microsoft listing in Rakuten would be the wrong
    store unless it is the US one.
- **Accepting / US / Florida:** unverified. www.microsoft.com returned a bot page, microsoftaffiliates.com was refused,
  and xbox.com's home page has no affiliate link (direct).
- **Commission:**
  - search summary only: "up to 10%";
  - third-party: 0.8-5.6%, or flat $1.30-$1.50 for Game Pass (Authority Hacker, 2024).
- **Cookie:** third-party: 14 days.
- **Exclusions:** gift cards (third-party); Game Pass is unclear.
- **Restrictions:** unverified.
- **Fit:** high for the Xbox part of /gear/: Xbox Wireless Controller, Xbox Wireless Headset and expansion cards.
  xbox.com's Seagate card page (**direct**) says the card keeps "the same peak speed and performance as the console's
  internal SSD".
- **Route:** the owner's existing Impact account, not Rakuten.
- **Sources:** https://geniuslink.com/blog/microsoft-affiliate-program/, https://getlasso.co/affiliate/microsoft-affiliates/,
  https://www.authorityhacker.com/microsoft-affiliate-program-review/ (third-party);
  https://rakutenadvertising.com/en-au/resources/case-study-microsoft-lowkey-discord/ (search summary).

### Logitech G (and Astro)
- **Network:** **Impact (direct).** The "Affiliate Program" link in the logitechg.com US footer goes to Impact's
  Logitech-G brand page. logitechg.com/en-us/affiliate-program returns 404.
- **Accepting / US / Florida:** unverified (www.logitech.com was refused).
  - Search summary: non-US affiliates must include the US in their promotional area. No state clause was seen.
- **Commission:** search summary of logitech.com/en-us: Logitech G 5%, Astro 5%; seasonal incentives up to 10%; free,
  no minimum.
- **Cookie:** search summary only: 30 days.
- **Restrictions:** search summary of the UK page: Logitech may refuse or revoke sites with "objectionable material",
  including "violence". Whether the US terms say the same is **unverified**. This is a real risk for a GTA site.
- **Fit:** medium-high (console headsets). No product compatibility page was read today.
- **Route:** the existing Impact account.
- **Sources:** https://www.logitechg.com/en-us (footer, direct); https://logitech.com/en-us/affiliates,
  https://futureisnow.logitech.com/en-gb/promo/affiliate-program.html (search summary).

### Corsair (SCUF, Elgato)
- **Network:** Impact (third-party). www.corsair.com shows a Cloudflare challenge: page not readable from here
  (blocked / JS).
- **Accepting / US / Florida:** unverified.
- **Commission:** third-party only: 1%, 2.4%, 3%.
- **Cookie:** third-party: 30 days.
- **Restrictions:** third-party: trademark bidding banned.
- **Fit:** high:
  - headsets;
  - SCUF controllers;
  - Elgato capture cards, which match capture-transfer-guide.md.
- **Route:** Impact.
- **Sources:** https://getlasso.co/affiliate/corsair/, https://affi.io/m/corsair (third-party).

### Samsung (US consumer store)
- **Network:**
  - **UK program is on Rakuten (direct):** "Powered by our partner, Rakuten Advertising." That's the UK store, so it's
    wrong for a US publisher.
  - US: third parties name FlexOffers, CJ or Rakuten. No US affiliate page was found; samsung.com/us/affiliate/
    returns 404 (direct).
- **Accepting / Florida:** unverified.
- **Commission:** third-party: about 1.6%.
- **Cookie:** third-party: 14 days.
- **Exclusions:** third-party: "non-commissionable SKUs".
- **Fit:** medium (PS5 M.2 SSDs). The 990 PRO heatsink "PS5 Compatible" label couldn't be re-checked: the old product
  URL now returns 404.
- **Rakuten lookup (owner only):** search "Samsung" and count only a **US consumer** program. Ignore UK, Business and
  other-country programs. Applying is the owner's decision.
- **Sources:** https://www.samsung.com/uk/samsung-affiliate-partners/ (direct);
  https://www.flexoffers.com/affiliate-programs/samsung-affiliate-program (third-party).

### Western Digital
- **Program status:** its US affiliate URL now **301-redirects to the home page (direct)**. The home page title reads
  "High-Capacity HDDs for PCs, NAS, Gaming..." (direct). WD_BLACK gaming SSDs are sold by SanDisk now.
- **Older page (search summary):**
  - CJ; "up to 10%"; free; 90-day referral window;
  - the North America program covers the US and Canada.
- **Current status, Florida and exclusions:** unverified.
- **Fit:** low (external HDDs only).
- **Sources:** https://www.westerndigital.com/company/programs/affiliate-program (redirect, direct).

### SanDisk
- **Program (search summary of sandisk.com):**
  - CJ Affiliate + CreatorIQ;
  - "up to 10%"; free; no minimum sales; 90-day referral window;
  - SanDisk may refuse applicants.
  - www.sandisk.com was refused by the proxy.
- **Base rate, Florida, exclusions, coupon and trademark rules:** unverified.
- **Fit:** very high:
  - PS5 M.2 (WD_BLACK SN850P, now "Optimus GX PRO 850P");
  - Xbox C50 card.
- **Route:** a new CJ account (owner).
- **Sources:** https://www.sandisk.com/company/programs/affiliate-program (search summary).

### Lenovo (Legion)
- **What the pages say (direct, Nov 30):**
  - Impact: new Impact users apply through Lenovo's link; existing Impact partners apply to the Lenovo USA program in
    Impact's Marketplace.
  - Applications need "an active and relevant website" and examples of how you'll promote Lenovo. They're processed
    in about 14 business days, and Lenovo "reserves the right to refuse certain partners".
  - Commission: at least 2% on online and small-business Pro Store sales. Legion: 3% on PCs and more, 5% on Legion
    gaming accessories, 1% on outlet sales.
  - Cookie: 3 days. Sales lock 1 month and 15 days after month end, and are paid 1 month and 19 days after they lock.
  - Paid media only once Lenovo approves it. Using graphics from Lenovo's site needs permission.
  - Florida: not stated.
- **Fit:** low. Legion sells PCs and PC handhelds, and GTA 6 has no PC edition announced. A Legion link on a GTA 6
  page would fail the relevance rule.
- **Sources:** https://www.lenovo.com/us/en/affiliate-program/resources/,
  https://www.lenovo.com/us/en/affiliate-program/resources/legion/ (direct).

### ASUS (ROG)
- **Program:** search summary of the Awin listing "ASUS (US & Canada)": 1% default commission, 30 days.
- **ASUS's own pages:** asus.com's US affiliate URLs return no program content (direct).
- **Accepting, Florida, exclusions:** unverified. Awin would be a new network: a $1 refundable deposit (Nov 29 search
  summary).
- **Fit:** low (PC).
- **Sources:** https://ui.awin.com/merchant-profile/31828 (search summary).

### Others
- **Turtle Beach:**
  - Its own affiliate page (on roccat.com) says "anyone may apply" but Turtle Beach may refuse or revoke (search
    summary). An older support article said the program was "on brief hiatus".
  - Network Impact or CJ (third-party, conflicting); 4% or 5-10%; 30 days; US sales only (third-party).
  - Fit: high (console headsets, controllers).
  - Sources: https://roccat.com/pages/affiliate-program (search summary), https://getlasso.co/affiliate/turtle-beach/
    (third-party).
- **HyperX:**
  - The Partner Program targets streamers and creators (2020 press release: "up to 10 percent", US first); level 1
    4% (third-party).
  - The HP store runs on Awin (Nov 29 search summary).
  - Fit for a guide site: poor.
- **Seagate:** no consumer affiliate program found. Its Xbox card is sold through other stores (xbox.com page, direct).
- **8BitDo:** no program found.
- **SteelSeries:** applications closed (owner's attempt Nov 29). Don't reapply repeatedly.

## Recommendation for the owner's one Rakuten partner

**Rakuten migration (impact.com FAQ, direct):**
- Rakuten brands are moving to impact.com in waves, and partnerships, terms and links carry over.
- The owner links the Rakuten account to an impact.com account through Rakuten's emailed "Action Required: Connect or
  Create Your impact.com Account" link. Which Impact account to choose is the owner's call; the existing Razer one is
  an option.
- **Unlinked accounts get a separate shell account, and its payouts stay there permanently.**

Ranked, among programs that may be on Rakuten US:
1. **GameStop**, if Find Advertisers shows a US program.
   - Why first: the best fit for our pages, and the official page is live.
   - Unverified: the network (my inference plus third parties), the rate, the cookie (1 day per third parties) and the
     exclusions.
   - Conditions if approved: new items only; no pre-owned codes, Pro or gift cards; baseline pages only; US-store label
     on Spanish pages.
2. **Samsung**, only if a **US consumer** program appears. Smaller fit (PS5 SSDs only). The US network and terms are
   unverified. Skip any UK or Business listing.
3. **Dell / Alienware** (from rakuten-advertisers.md): look only. Low fit for a console game.

**Not available through Rakuten as far as can be seen:**
- on Impact: Logitech G (direct), Lenovo (direct), Microsoft US (search summary), Corsair (third-party);
- on CJ: SanDisk and WD;
- on Awin: ASUS.

**If GameStop isn't listed:**
- No candidate is strong enough to pick just to finish the profile.
- Whether Rakuten sets a deadline for the last onboarding step is **unverified**.
- Before any application, confirm that the tax form is done: affiliates.json says tax verification is NOT confirmed.
- A low-traffic application risks a permanent decline (Nov 29, search summary).

All decisions above are the owner's.

## Amazon stays the priority
- Amazon Associates is active, and vicereplay.com is the listed property. It already covers every product type above
  on the baseline pages.
- Owner screenshot, Nov 29: 1 ordered, 0 shipped, $0.00.
- Three qualifying sales are due within 180 days of sign-up, and the sign-up date is unknown. That keep-alive matters
  more than adding a second merchant with a 1-3 day cookie and unverified terms.
