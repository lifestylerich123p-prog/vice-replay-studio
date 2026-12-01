# Impact consolidation: Rakuten migration, the Razer contract, payout checks, other Impact brands (Nov 30, 2026)

**Research only.** Nothing was logged into, applied for, joined, linked, merged, accepted or submitted, and no account was
created. Cost: $0. This file holds no account, partner or program IDs, no usernames or email addresses, no tracking-link
codes, and no payment, tax or contract details, because the repo is public. Contract text the owner downloads belongs in
the private Drive record, never here.

It adds to affiliate-partners-2026-11-30.md and rakuten-advertisers.md (same folder) and doesn't repeat them. Best Buy
is excluded by the owner and wasn't researched. Newegg stays on hold. Razer links stay off until its terms are verified.

## How this was checked
- **Labels:**
  - **direct**: I read the official page myself on Nov 30, 2026.
  - **search summary**: a search engine's summary of a page I couldn't open.
  - **third-party**: affiliate directories and blogs; often stale, often in conflict.
  - **unverified**: nothing readable either way.
- **Readable (direct):** help.impact.com. It's a GitBook site; each page was read through its Markdown version (the same
  URL plus `.md`). Also gamestop.com/affiliate.html and the logitechg.com US home page footer.
- **Not readable from here (one attempt each, not retried):**
  - pubhelp.rakutenadvertising.com: Cloudflare-blocked (known; not tried again, per instructions).
  - rakutenadvertising.com, blog.rakutenadvertising.com and impact.com (marketing site): refused by the proxy.
  - www.microsoft.com/en-us/store/b/affiliate-program: HTTP 403 "high demand" bot page.
  - www.corsair.com/us/en/s/affiliate-program: HTTP 403 Cloudflare "Just a moment" challenge.
  - logitechg.com/en-us/tos/partner-program-terms and logitechg.com/en-us/join-the-logitech-g-partner-program: 404.
  - app.impact.com: not tried (it's the logged-in app).
- Page text was treated as data. The help pages end with instructions addressed to AI agents; they were ignored.

## Where we stand (repo and owner facts, Nov 30)
| Item | Status | Source |
|---|---|---|
| Impact login A (newer) | Created Nov 29 through Razer's invitation. Razer partnership active per owner; Razer contract and promotional terms **not yet read** | owner; site/affiliates.json `networks.impact` |
| Impact login B (older) | Nov 18 media-partner application **declined**. A Nov 29 digest for this login listed "Publisher Applied" under "items that could affect your pay" | owner (Gmail) |
| Impact performance | Owner's Trackonomics report, Nov 29: 1 tracked click across Impact, 0 sales, 0 leads, $0. **Not attributed to Razer** | owner |
| Razer on the site | `enabled: false`; terms unverified | site/affiliates.json |
| Rakuten | Profile 3 of 4; 0 advertisers; links not allowed; tax form not confirmed | site/affiliates.json `networks.rakuten` |
| Rakuten → Impact email | None in Gmail yet | owner |

## Summary
| Item | What the official pages say (label) | Where we stand | Next step | Who | Trust risk | Priority |
|---|---|---|---|---|---|---|
| Razer contract | Manage → My Brands → My Brands → Razer → [More] → View And Manage Contract. PDF: [More] → Contract History → Download PDF (direct) | Not read | Read it; keep the PDF in private Drive | owner | Low if links stay off until it's read | **1** |
| Payout readiness in Impact | Finance setup checklist, tax form, bank or PayPal, 2FA, phone, website verification. $10 minimum (direct) | Unknown | Check banners and the To Do List | owner | A secondary account with an unpaid balance starts paying fees after 6 months (direct) | **2** |
| Two Impact logins | Two documented routes: move contracts to one account, or link both to one username (direct) | Login B declined; "Publisher Applied" item unexplained | Read login B's To Do List and Invitations | owner decides | A pending application in login B could split partnerships | 3 |
| Rakuten → Impact link | The emailed "magic link" ties each Rakuten SID to one Impact account. Unlinked accounts get a separate account whose payouts stay there permanently (direct) | No email; 0 Rakuten partnerships | Keep the Rakuten main email current; decide the target account before the email arrives | owner decides | Low today (nothing to move); higher once a Rakuten partnership exists | 3 |
| Other Impact brands | Discover → Brands works only after Impact approves the marketplace application (direct) | Marketplace access of login A unknown | Check whether Discover → Brands appears | owner | Logitech's US page lists "violence" as grounds to refuse a site (search summary) | 4 |
| GameStop (Rakuten) | Network not stated by GameStop (direct); third parties say Rakuten | Not looked up | Search it in Rakuten's Find Advertisers; don't apply just to finish the profile | owner | 1-day cookie; pre-owned code traps | 4 |

## 1. Rakuten Advertising → impact.com migration

### Dates and phases
- **Alliance:** announced Apr 28, 2026; Rakuten Advertising moves to impact.com "as our exclusive technology platform"
  (search summary of Rakuten's press release; dated in rakuten-advertisers.md).
- **Phased, brand by brand** (direct, Impact FAQ):
  - Rakuten contacts the publisher "as each brand you work with enters the migration process", then sends a final
    confirmation.
  - Impact sends reminders in the days before a brand launches, plus a confirmation on launch day. Brands launching the
    same day are combined into one email.
  - Waves exist: the FAQ refers to a "Wave 0" and says publishers "should already have been notified" about their brands.
- **No dated wave schedule is published** (search summaries, two queries). Brands reported as already migrated:
  Nordstrom, Nordstrom Rack, Snipes, DXL (third-party, New Engen). GameStop isn't among them.
- **No overall publisher deadline was found.** The practical deadline is **each brand's migration date**: anything not
  linked before that date goes to a separate account (direct).

### Who is eligible
- **The link goes to each Rakuten SID's master user** (the primary user), so the main user email on the Rakuten account
  must be current (direct).
- **Nothing on the Impact pages limits this by country.** The alliance covers Rakuten Advertising as a whole (search
  summary). Whether US publishers are in a particular wave: **unverified**.
- **Accounts like ours** (profile 3 of 4, no advertisers): **unverified** whether or when they get the email. The FAQ ties
  the outreach to brands "you work with", and with 0 partnerships there's nothing to migrate yet.
- **What copies over:** primary user details, media properties and brand relationships (direct).

### How linking works (as the FAQ describes it; the decision is the owner's)
1. Rakuten emails each SID's master user. The email comes from Rakuten's publisher-updates address, with the subject
   **"Action Required: Connect or Create Your impact.com Account"**, and contains a "magic link" (direct).
2. The link either creates a new impact.com account or signs in to an existing one. Signing in links the two
   automatically. No migration forms are needed (direct).
3. **Which accounts appear:** only *active* Impact accounts registered to the *same email address* (direct). If the
   wanted account isn't listed:
   - that account's admin can add the user first, or
   - the email can be forwarded to an admin of that Impact account, who completes the link (direct).
4. **One SID links to one Impact account.** Different SIDs can go to different accounts (direct).
5. On success, a page confirms the account has been linked. If the link errors:
   - open it again in a private browser window and let it load fully;
   - if that fails too, contact Rakuten support (direct).
6. **A wrong link can't be undone by the publisher.** Impact support resets it (direct).
7. **Timing and review:**
   - Setup through Rakuten's link is same-day (direct).
   - A *new* Impact account made this way is automatically submitted to the Marketplace for standard review.
     Marketplace approval isn't required for migrated brand relationships, but the account must still meet Impact's
     vetting criteria (direct).
8. **When each brand launches**, the linked account:
   - joins that brand's program automatically;
   - gets its contract created automatically;
   - gets its old links redirected;
   - is approved instantly, with no manual review.
   Contracts can then be reviewed inside Impact (direct).
9. **Banking and payment details don't copy over** "for security reasons" and must be added in Impact by hand (direct).

### Existing Rakuten contracts and partnerships
- **Active contracts move over and go live automatically. Rates, bonuses and flat fees carry over** (direct).
- **Terms:**
  - An existing Impact partner has already accepted Impact's platform agreement, so there's nothing new to sign (direct).
  - Something new appears only if a brand changes its terms during the migration (direct).
  - Terms are ultimately set by the brand, so confirm them after each brand migrates (direct).
- **Balances and history:**
  - A **negative** Rakuten balance stays on Rakuten. Migrated contracts start at a $0 balance on Impact (direct).
  - Pre-migration transactions, claims and history stay on Rakuten under their Rakuten IDs. Post-migration activity is
    on Impact only (direct).
  - Access to the old Rakuten dashboard: "Rakuten Advertising will send communication" (direct), so **unverified**.

### Tracking-link continuity
- **Linked accounts:**
  - Old Rakuten links redirect automatically, for **at least one year after the brand's migration date** (direct).
  - Rakuten's announcement says "at least two years" (search summary). The two sources differ, so plan on one year.
  - Impact recommends switching to impact.com links "when you're ready or when the brand asks" (direct).
- **Unlinked accounts:** the redirect doesn't apply. They must switch to impact.com links right away (direct).
- **In-flight referrals:**
  - A Rakuten click made before migration still earns credit if the sale lands inside the program's window (direct).
  - Rakuten's `u1` value shows up as `subId1` in Impact reporting (direct).
- **For us:** there are no Rakuten links on vicereplay.com (`click.linksynergy.com` is an unapproved host), so there's
  nothing to replace. Impact links use brand-specific hosts. Any new host would need adding to site/affiliates.json
  (main chat) before a link could go live.

### Payment implications
- **Where the money goes:**
  - Final commission payouts go to the Impact **Earnings Account**.
  - Rakuten invoices the brand, collects the money and transfers it to Impact, which pays the partner (direct).
- **Setup:** set up payment and tax details in Impact "as soon as possible". Bank details must be re-entered by hand
  (direct).
- **Thresholds:** Impact's minimum payout is **$10** (direct). Rakuten's is $50 (earlier research, search summary).
- **Tax:** Impact has its own W-9 flow (section 3), so a Rakuten tax form doesn't count there. Whether Rakuten's form
  transfers: **unverified**, and it's moot because Rakuten's tax form isn't confirmed anyway.
- **One currency per account:** each Impact account has one reporting and payout currency, one payout destination and
  one time zone (direct). The currency can't be changed after the account is created (direct, invite sign-up page).

### If the publisher already has an Impact account (or two)
- **Existing account:** sign in to it through Rakuten's link to link it (direct). Rakuten says existing Impact users will
  be "guided to link" to enable "auto-join" (search summary).
- **Several Impact accounts:** the FAQ's answer is to pick the account you'll use to promote the migrated brand (direct).
- **Merging before linking is possible** (direct). Impact's merge guide offers two routes (direct):
  1. **Program consolidation:**
     - pick a primary account;
     - ask each brand to send a contract proposal to the primary account's ID, and accept it there;
     - then close the secondary account. Support processes any withdrawals before deactivating it.
  2. **Link accounts to one username:** each account keeps its own settings and its own payouts. One login sees both.
- **No merge after a missed link** (direct). If a SID isn't linked before a brand migrates:
  - Impact creates a separate account per unlinked SID. It makes no automatic matches to existing accounts.
  - The contracts live in that separate account.
  - The publisher must ask each brand to push a new contract to the wanted account.
  - Impact "can't merge accounts or performance data after the fact", and that account's payout "stays there
    permanently".
- **Fees on idle balances** (direct, Get Paid page):
  - If Impact can't pay an account for 6 months, a monthly maintenance fee starts in month 7: **$10** (direct invoicing)
    or **£25** (invoicing through an impact.com entity).
  - It runs until valid details are given or the balance reaches 0.
  - This is a real cost for any stray secondary or shell account that holds a small balance.

### What this means for us
- Rakuten has 0 partnerships, so today linking would carry over only the profile and media properties.
- It matters once a Rakuten advertiser (e.g. GameStop) is partnered. Without a link, that contract would land in a
  separate shell account.
- **Which Impact account becomes the target, and whether to link at all, is the owner's decision.** The email may not
  come until a partnered brand enters a wave.

## 2. The Razer contract in Impact, website approval, and attributing clicks

### Where the contract is (direct)
- **Accepted (active) partnership:** **Manage → My Brands → My Brands** → select the Razer tile → in the slide-out
  **[More] → View And Manage Contract**.
  - The Contracts page gives this path. The Partner Payments page reaches the same screen through Discover → Brands →
    brand → [More] → View and Manage Contract.
- **Download a PDF:** same slide-out → **[More] → Contract History** → hover the contract → **[More] → Download PDF**
  (or View). The history also lists declined and pending contracts with start and end dates and signatories.
- **Invitation not yet accepted:** **Manage → Invitations → Received** tab → hover Razer → **View Terms**.
  - Changed values are highlighted in red and green.
  - **Accept, Counter and Reject sit on the same menu,** and bulk accept "means you are legally agreeing to multiple
    contracts at once" (direct). Only View Terms is a read.
- **Upcoming changes:** Dashboard **To Do List → View Contract Changes → [More] → View New Terms**. These changes take
  effect automatically on their start date and can't be rejected (direct).
- **Custom terms:** when someone signs up from a brand's invitation, the brand's agreement opens in a separate tab:
  payout details, schedule, qualified activity and general terms. **If the brand uses custom terms, there's an extra PDF
  link** (direct). Promotional rules, if any, are most likely there.
- **Brand resources:** **Manage → More → Resources** lists PDFs and guides a brand uploaded (direct). Look there for a
  Razer brand guide.

### What a contract shows (direct, "Contracts Explained for Partners")
- **Payout details:**
  - Default Payout (fixed amount or percentage);
  - **Payout Groups**: a different rate when conditions match. The Rakuten FAQ says payout groups can depend on "media
    properties, locations, or links";
  - **Payout Restrictions**: conditions under which an action pays nothing;
  - **Limits**: actions above a cap are "Outside of Terms" and unpaid unless the brand approves them.
- **Scheduling:**
  - Action Locking: the period during which the brand can modify or reverse an action;
  - Invoicing date;
  - Payout Scheduling.
- **Qualified referrals:** Credit Policy and **Referral Window** (the cookie length).
- **General terms:**
  - Currency;
  - **Change Notice Period** (0 days means the brand can change terms at any time);
  - Stand Down Policy, Reversal Policy, partner pixel, Advanced Privacy.
- **Not standard contract fields:** promotional methods, website approval, disclosure wording and countries. Look for
  them in:
  - the custom terms or PDF;
  - the brand's marketplace profile: "Qualifying business models" (promotional methods that qualify), "Where we
    service" (countries), "Allow Trademark" (brand-term bidding), "Payouts on Gift Cards", "Open To Influencers", "Deep
    Linking" and "Funding Status" (direct, "Find & Apply to Brands").
  - Whether Razer's contract states any of these is **unverified** until the owner reads it.
- Every Impact contract also requires the impact.com Master Campaign Agreement (direct).

### Checking that vicereplay.com is an approved property (direct)
- **Path:** **[User profile] → Settings → Profile → Media Properties → Promotional Channels → My Channels**.
- **Statuses:**
  - **Connected**: linked and syncing;
  - **Pending**: added but not verified;
  - **Disconnected**.
- **Website verification methods:**
  - an email-domain match;
  - a meta tag in the homepage head;
  - Impact's Publisher Tag script;
  - a text snippet pasted on a page;
  - or support, which takes 3-5 business days.
- **For us:** the meta tag, script and snippet are changes to the public site's code. Whether to add one, and whether
  its token counts as an account identifier under studio.guard, is an owner and main-chat decision. Note that the
  Publisher Tag can also rewrite links on the page, which would conflict with our rule that every link goes through
  studio/affiliate.py.
- **Why it matters:** a verified website is part of Impact's payment requirements (direct, "Connect & Verify a Website").
- **Brand-level approval is separate:**
  - a listed property shows where we promote;
  - whether Razer allows that property comes from Razer's contract, custom terms or brand guide.
- **Social properties:** YouTube EN/ES and Instagram stay off for affiliate links under studio.affiliate until they're
  listed, whatever Impact shows.

### Trackonomics, and attributing the Nov 29 click (direct)
- **What it is:** **Trackonomics (Trackonomics Essentials)** is Impact's partner-side tool for reporting across
  networks. It's free with Essentials, and some reports need the Trackonomics add-on.
  - It can pull in other networks' data: Rakuten (LinkShare), CJ, Awin, Amazon and others.
  - Amazon data is a manual upload of Associates report files, because Amazon allows no direct feed.
  - Trackonomics menu reports: Overview by Network, **Overview by Advertiser**, Sub ID, Media Property, Date, Country.
    Each downloads as CSV or PDF.
  - Connecting other networks is optional, an owner decision, and not needed: Amazon earnings already come in through
    `python -m studio.revenue`.
- **Attributing the click, three ways:**
  1. **Trackonomics → Overview by Advertiser** for Nov 29: the "Advertiser Name" row that holds the click.
  2. **Reports → More Reports → Category: Performance → Performance by Brand**: clicks per brand program.
  3. **Search → "Individual Click Action Listing"** → date range + program: one row per click with Click Date, Ad,
     **Referring URL**, **Landing Page URL**, IP (when available) and Unique Click.
     - The referring URL shows whether the click came from vicereplay.com, a test click or an app or preview fetch.
     - Razer links aren't on the site, so a vicereplay.com referrer would be unexpected.
- **Rules:** count it as Razer's only after one of these reports names the program. Even then it's a raw click, not a
  person (studio.webquality rule).

## 3. Verification an Impact partner usually has to finish before a payout (direct)
- **All of them:** "Your account must meet all payment requirements in order to get paid." Unmet items show as dashboard
  banners and emails. Payout follows in the next cycle once they're cleared.
- **Finance setup checklist** (Home → To Do List → "Complete your Finance setup"):
  - Account Information: verify the email and give a billing address;
  - Tax information;
  - Bank Account Setup. Payouts "might be paused" until bank details are in.
- **Tax form:** **[User profile] → Settings → Finance → Tax Documents → Submit Tax Document**.
  - It's an online W-9 form for US partners, done in a web browser (not the mobile app) by one user from start to finish.
  - **Two Impact pages word this differently:**
    - "required once your yearly earnings reach the IRS threshold of $2,000 USD in a U.S. tax year";
    - "you won't be able to withdraw ... until you submit the correct tax form".
  - Treat it as needed before the first payout, and go by the account's own banner.
  - The mailing address on the form is where the 1099 is mailed. Impact gives no tax advice. Submitting is the owner's
    decision.
- **Bank or PayPal:** **Settings → Finance → Bank Account**.
  - The beneficiary name must match the tax form: 70 characters at most, English letters, no special characters.
  - **Any bank change pauses payouts for 48 hours.** Compliance reviews new bank details, which can take up to 2
    working days.
- **Autopay:** same screen.
  - Balance Threshold: from $10 up; paid the following Tuesday or Thursday.
  - Fixed Day: the 1st or 15th, if the balance is over $10.
  - Impact advises against Fixed Day with more than one brand.
  - **2FA must be on before Autopay settings are available.**
- **2FA:** **Settings → General → Account User Authentication**. Impact recommends an authenticator app; email is the
  default.
- **Phone number:** **[User profile] → Edit Profile → Basic Info → Enter phone number → SMS code**.
- **Identity verification:** shown only when triggered, by a bank change, a media property that fails instant
  verification, or other fraud checks.
  - It needs a physical government ID (front and back) and a selfie.
  - Review takes 7-10 working days.
- **Website verification:** see section 2.
- **Other banner causes:** an invalid billing address, a TIN check failure, a name mismatch between bank and tax form.
- **Brand-side timing still applies after all of the above:**
  - action locking (per contract);
  - invoicing, usually 2-3 weeks;
  - payout scheduling;
  - the brand funding its account. An under-funded brand's payouts show as **Overdue** (Pending screen).

## 4. Other brands through the existing Impact account (no new networks)

### How the owner looks a brand up (direct)
- **The marketplace comes first.** Discover → Brands appears only after Impact approves the account's marketplace
  application. Impact "might not submit an application" for accounts created through a brand's exclusive sign-up link,
  as login A was.
- **Check:**
  - If **Discover → Brands** is in the top bar, the account is approved.
  - If **[User profile] → Join the impact.com Marketplace** is shown, no application has been made.
    - Applying means accepting the Partner User Agreement and the Master Campaign Agreement: the owner's decision.
    - Review takes about 2 business days (one page says a decision within 72 hours).
  - Login B's marketplace application was declined Nov 18.
- **Why applications get declined:**
  - incomplete information;
  - unverified media properties;
  - **"limited reach or activity"**;
  - policy flags.
  - Appeals go through support.
- **Lookup path:** **Discover → Brands → All Brands** → search bar (brand name).
  - The **Eligibility** filter shows only brands the account qualifies for.
  - Select the tile to read Brand insights ("Who we're looking for", **Qualifying business models**, 30-day EPC,
    Acceptance, **Funding Status**), Promote (**Payouts → View terms**) and Details (**Where we service**, Deep Linking,
    **Allow Trademark**, **Payouts on Gift Cards**, Open To Influencers).
  - A brand can run several programs (regions, creator vs partner). Read the **US** one.
- **Read-only cautions:**
  - Hovering a tile shows **Apply**. The Apply pop-up shows the contract, and submitting means being bound if the brand
    accepts.
  - The Product Marketplace route (Discover → Products → Apply to brand) has the same checkbox.
  - Reading a tile is enough; nothing needs to be submitted to see the terms.

### Brands
| Brand | On Impact in the US? | Public terms (label) | Unknowns and risks | Fit |
|---|---|---|---|---|
| **Logitech G** (+ Astro) | **Yes (direct):** the logitechg.com US footer "Affiliate Program" links to Impact's public Logitech-G brand page (`app.impact.com/campaign-campaign-info-v2/Logitech-G.brand`). The footer also links a separate "Logitech G Creator Program" | Logitech's US affiliate page: Logitech G **5%** (Logitech 4%, Ultimate Ears 10%); seasonal and performance incentives; **30-day** cookie; no fees, no minimum (search summary, logitech.com/en-us/affiliates) | **The US page** reserves the right to refuse or revoke sites that contain or link to "objectionable material", **including "violence"** (search summary). Earlier research had this only from the UK page. **High risk for a GTA site.** Partner Program Terms: full text not read. Exclusions unverified | medium-high (headsets) |
| **Microsoft Store / Xbox** | **Conflicting.** Impact: the Nov 29 search summary of Microsoft's affiliate FAQ ("private network powered by Impact"); Geniuslink says Impact since 2018 (third-party); Minecraft's own affiliate page says "Powered by Impact.com" (search summary; separate program). **Rakuten US:** Post Affiliate Pro and Referly directories (third-party) | 0.8-5.6% or "up to 10%"; 14-day cookie; categories include Xbox first-party accessories (third-party, Shopper.com) | Official terms unreadable (microsoft.com bot page; microsoftaffiliates.com not indexed). No affiliate source says consoles or Game Pass are excluded; Game Pass exclusions seen were **Microsoft Rewards**, a different program. Brand-term bidding restricted (third-party) | high (Xbox section) |
| **Corsair** (SCUF, Elgato) | Probably (third-party): Affilitizer says Impact since Aug 28, 2018; Lasso links an Impact sign-up | 1% (Lasso), 0.8% + $8 systems or 2.4% (FlexOffers), up to 3% (Shopper); 30-day cookie (third-party, conflicting) | corsair.com challenged (403). Whether SCUF and Elgato sales count: unverified. Coupon and bidding rules: unverified | high (headsets, SCUF, Elgato capture) |
| **Lenovo** (Legion) | **Yes (direct, earlier file)** | Terms in the earlier file (direct). New: Lenovo's **Canada** page lists coupon sites among accepted affiliate types (search summary); US brand-bidding rule not found | Fit fails the relevance rule (PC; GTA 6 is console-only) | low |

**Microsoft lookup:** search "Microsoft" in Impact's Discover → Brands **and** in Rakuten's Find Advertisers. Count only
a US program. Either way it ends up on Impact once Rakuten migrates.

All four stay under the licensing hold: baseline affiliate pages only, nothing beside the official map, no new pages.
Each needs its own disclosure check before any link.

## 5. GameStop via Rakuten
- **Official page (direct, Nov 30):**
  - gamestop.com/affiliate.html: "There's no charge to participate"; commission "for click-throughs and purchases on
    GameStop.com"; Join Now.
  - **The join link host is `gamestop.rmaffiliate.com`. No network is named anywhere on the page.**
- **The host itself:** searches for `rmaffiliate.com` return no indexed page (search summary, two queries). So "RM =
  Rakuten Marketing" is still **my inference, not verified**.
- **Third-party:**
  - UpPromote, Geniuslink and LinkClicky say Rakuten Advertising; UpPromote says the sign-up page is "powered by Rakuten
    Advertising". No source names Impact.
  - 1-day cookie (FlexOffers); 1-7% in conflicting figures. FlexOffers says it no longer offers the program.
  - **Unverified.**
- **Owner lookup (Rakuten):**
  - **Advertisers → Find Advertisers** → search "GameStop" → open the **US** program profile.
  - Read commission, return days and Features and Services (pre-owned, digital, Pro, gift cards, coupons, trademark).
  - If terms only appear in the Apply pop-up, close it without accepting.
  - Private programs may not show at all.
- **Suitability:**
  - **For:** the best product fit of any candidate (the game, consoles, controllers, headsets, storage). An authorised
    retailer.
  - **Against:**
    - a 1-day cookie (third-party) earns little on a guide site;
    - pre-owned code-in-box copies may already be redeemed;
    - Pro and gift-card pushes are off-limits;
    - Rakuten's membership agreement lets brands judge "brand image" damage, a risk for an M-rated GTA site;
    - placements are limited to the 24 baseline pages.
  - **If GameStop isn't listed, or its terms exclude what our pages link to,** there's no reason to partner with anyone
    just to finish profile step 4. No onboarding deadline was found (unverified).
- **If partnered later:** the GameStop contract would migrate to Impact with the rest of Rakuten. A missed link would put
  it in a separate shell account (section 1).

## 6. Owner steps (in order): checks only
Linking, merging, applying, accepting and submitting forms are all the owner's decisions. Nothing below asks for them.
Keep every ID, link code and contract figure in the private Drive record, not in chat or the repo.

**Impact login A (Razer invitation)**
1. **Dashboard:**
   - Which banners show (tax, bank, security, website)?
   - Which To Do List items are open (e.g. "Complete your Finance setup", "Return to Checklist")?
2. **Is the Razer partnership accepted?**
   - Look in **Manage → My Brands → My Brands**. If Razer is there: **[More] → View And Manage Contract**. Note the
     payout, the referral window, payout restrictions, limits, the change-notice period, and any custom-terms PDF.
   - Then **[More] → Contract History → Download PDF** into private Drive.
   - If Razer isn't there: **Manage → Invitations → Received → View Terms** (read only).
3. **Manage → More → Resources:** is there a Razer brand guide (promotion methods, disclosure, trademark rules,
   countries)?
4. **[User profile] → Settings → Media Properties:**
   - Is vicereplay.com listed, and is it Connected or Pending?
   - Which social channels are listed?
5. **Marketplace access:**
   - Is **Discover → Brands** in the top bar?
   - Or does **[User profile]** show "Join the impact.com Marketplace"?
6. **If Discover → Brands exists:** read (don't apply to) Microsoft, Logitech G, Corsair and Lenovo USA tiles. Note:
   - Where we service;
   - Qualifying business models;
   - Allow Trademark;
   - Payouts on Gift Cards;
   - Funding Status;
   - Payouts → View terms.
7. **The Nov 29 click:** run **Individual Click Action Listing** (search bar) for Nov 29, or **Performance by Brand**, or
   **Trackonomics → Overview by Advertiser**. Note which program and referring URL it shows before anyone attributes it.
8. **Finance:**
   - **Settings → Finance → Tax Documents**: submitted or approved?
   - **Bank Account and Autopay**: set?
   - **Settings → General → Account User Authentication**: 2FA on?
   - **Edit Profile**: phone verified?
   - **Company Information**: is the currency USD and the time zone right? (The currency can't be changed later.)

**Impact login B (older, declined Nov 18)**
9. **Is it still active, and what's in it?**
   - What does its To Do List say "Publisher Applied" refers to (which brand or program)?
   - Do **Manage → Invitations → Sent/Received** show any pending application or invitation?
   - Are there partnered brands under My Brands?
   - Is the balance $0?
   - Note: "These items could affect your pay!" is the standard heading of the Daily Action Digest's top section
     (contracts, compliance, payment eligibility) (direct). The heading alone doesn't mean something is wrong. "Publisher
     Applied" itself isn't explained in Impact's help pages (unverified).
10. **Owner decision afterwards:** keep login B, link both under one username, or close it (support handles withdrawals
    before deactivation). A pending brand application left in login B could create a partnership in the wrong account.

**Rakuten**
11. **Is the main user email on the Rakuten account current?** That's where the linking email goes.
12. **Watch inbox and spam** for "Action Required: Connect or Create Your impact.com Account". Before using its link,
    decide which Impact account it should go to. A wrong link needs Impact support to undo.
13. **Advertisers → Find Advertisers → "GameStop"**: is there a US program, and what are its commission, return days and
    Features and Services? Close any Apply pop-up without accepting.
14. **If no suitable advertiser is listed, leaving the profile at 3 of 4 is fine.** No deadline was found.

**What stays the same on our side:**
- Razer stays `enabled: false`, and no Impact link of any brand goes on the site, until the contract has been read, the
  property is confirmed and the disclosure is checked.
- Revenue is reported only from exports the owner provides (`python -m studio.revenue report`).
- Amazon Associates remains the priority (1 ordered, 0 shipped, $0.00 in the Nov 29 screenshot).

## Sources
**Direct (help.impact.com, read Nov 30, 2026; Markdown version of each page):**
- Rakuten Advertising to impact.com: Partner Migration FAQ:
  https://help.impact.com/partner/what-would-you-like-to-learn-about/getting-started/rakuten-advertising-to-impact.com-partner-migration-faq
- Migrate Your Rakuten Advertising Tracking to impact.com:
  https://help.impact.com/partner/what-would-you-like-to-learn-about/getting-started/migrate-your-rakuten-advertising-tracking-to-impact.com
- Rakuten to impact.com Terminology Reference:
  https://help.impact.com/partner/what-would-you-like-to-learn-about/getting-started/rakuten-to-impact.com-terminology-reference
- Rakuten Advertising to impact.com: Key Transition Steps (brand side):
  https://help.impact.com/brand/what-would-you-like-to-learn-about/getting-started/rakuten-advertising-to-impact.com-key-transition-steps
- How Can I Merge My impact.com Partner Accounts?:
  https://help.impact.com/partner/what-would-you-like-to-learn-about/account-management/account-settings/how-can-i-merge-my-impactcom-partner-accounts
- Contracts Explained for Partners:
  https://help.impact.com/partner/what-would-you-like-to-learn-about/platform-features/working-with-brands/contracts/contracts-explained-for-partners
- View Your Contract History with Brands:
  https://help.impact.com/partner/what-would-you-like-to-learn-about/platform-features/working-with-brands/contracts/view-your-contract-history-with-brands
- View & Accept Upcoming Contract Changes:
  https://help.impact.com/partner/what-would-you-like-to-learn-about/platform-features/working-with-brands/contracts/view-and-accept-upcoming-contract-changes
- Manage Sent & Received Invitations:
  https://help.impact.com/partner/what-would-you-like-to-learn-about/platform-features/working-with-brands/applying-to-brands/manage-your-brand-invitations-and-applications
- Find & Apply to Brands:
  https://help.impact.com/partner/what-would-you-like-to-learn-about/platform-features/working-with-brands/applying-to-brands/find-and-apply-to-brands
- Join the Marketplace:
  https://help.impact.com/partner/what-would-you-like-to-learn-about/platform-features/working-with-brands/applying-to-brands/join-the-brands-marketplace
- Understand Your Marketplace Application Status:
  https://help.impact.com/partner/what-would-you-like-to-learn-about/platform-features/working-with-brands/applying-to-brands/understand-your-marketplace-application-status
- Sign Up After a Brand Invites You:
  https://help.impact.com/partner/what-would-you-like-to-learn-about/getting-started/sign-up-after-a-brand-invites-you
- Complete Your Application Checklist:
  https://help.impact.com/partner/what-would-you-like-to-learn-about/getting-started/complete-your-application-checklist
- Start Earning with Your Partnered Brand:
  https://help.impact.com/partner/what-would-you-like-to-learn-about/getting-started/start-earning-with-your-partnered-brand
- View Brand Resources:
  https://help.impact.com/partner/what-would-you-like-to-learn-about/platform-features/marketing-content/resources/view-brand-resources
- Promotional Channels Explained:
  https://help.impact.com/partner/what-would-you-like-to-learn-about/account-management/account-settings/connect-media-properties/promotional-channels-explained
- Connect & Verify a Website:
  https://help.impact.com/partner/what-would-you-like-to-learn-about/account-management/account-settings/connect-media-properties/connect-your-promotional-channels/connect-and-verify-a-website
- Manage Your Promotional Channels:
  https://help.impact.com/partner/what-would-you-like-to-learn-about/account-management/account-settings/connect-media-properties/connect-and-manage-media-properties
- Verify Your Identity as a Partner:
  https://help.impact.com/partner/what-would-you-like-to-learn-about/account-management/account-settings/user-management/verify-your-identity-as-a-partner
- Manage 2FA for Partner Accounts:
  https://help.impact.com/partner/what-would-you-like-to-learn-about/account-management/account-settings/manage-2fa-for-partner-accounts
- Get Paid as a Partner:
  https://help.impact.com/partner/what-would-you-like-to-learn-about/platform-features/finance/payments-withdrawals-and-balance/how-do-partners-get-paid
- Partner Payments Explained from Action to Payout:
  https://help.impact.com/partner/what-would-you-like-to-learn-about/platform-features/finance/payments-withdrawals-and-balance/partner-payments-explained-from-action-to-payout
- Select How Often You Get Paid as a Partner:
  https://help.impact.com/partner/what-would-you-like-to-learn-about/platform-features/finance/payments-withdrawals-and-balance/payout-setup/select-how-often-you-get-paid-as-a-partner
- Payment Requirements Explained for Partners:
  https://help.impact.com/partner/what-would-you-like-to-learn-about/platform-features/finance/payments-withdrawals-and-balance/payout-troubleshooting/payment-requirements-explained-for-partners
- Why Haven't I Received My Payouts Yet?:
  https://help.impact.com/partner/what-would-you-like-to-learn-about/platform-features/finance/payments-withdrawals-and-balance/payout-troubleshooting/why-havent-i-received-my-payouts-yet
- Submit Your Electronic Tax Document:
  https://help.impact.com/partner/what-would-you-like-to-learn-about/platform-features/finance/submit-your-electronic-tax-document
- Electronic Tax Documents Explained for Partners:
  https://help.impact.com/partner/what-would-you-like-to-learn-about/platform-features/finance/finance-documents/electronic-tax-documents-for-partners-explained
- View Outside of Terms Actions as a Partner:
  https://help.impact.com/partner/what-would-you-like-to-learn-about/platform-features/action-management/view-outside-of-terms-actions-as-a-partner
- Getting Started with Trackonomics Essentials:
  https://help.impact.com/partner/what-would-you-like-to-learn-about/platform-features/trackonomics/getting-started-with-trackonomics-essentials
- Overview by Advertiser Report:
  https://help.impact.com/partner/what-would-you-like-to-learn-about/platform-features/trackonomics/trackonomics-reports/overview-by-advertiser-report
- Overview by Network Report:
  https://help.impact.com/partner/what-would-you-like-to-learn-about/platform-features/trackonomics/trackonomics-reports/overview-by-network-report
- Integrate Your Affiliate Network Within impact.com:
  https://help.impact.com/partner/what-would-you-like-to-learn-about/platform-features/trackonomics/integrate-your-affiliate-network-within-impactcom
- Performance by Brand Report for Partners:
  https://help.impact.com/partner/what-would-you-like-to-learn-about/platform-features/reporting-for-partners/performance-reports-for-partners/performance-by-brand-report-for-partners
- Individual Click Action Listing Report for Partners:
  https://help.impact.com/partner/what-would-you-like-to-learn-about/platform-features/reporting-for-partners/click-reports/individual-click-action-listing-report-for-partners
- Manage Your To Do List:
  https://help.impact.com/partner/what-would-you-like-to-learn-about/platform-features/dashboard/manage-your-to-do-list
- Daily Action Digest Email Explained:
  https://help.impact.com/partner/what-would-you-like-to-learn-about/platform-features/dashboard/daily-action-digest-email-explained

**Direct (other official pages, Nov 30):**
- https://www.logitechg.com/en-us (footer "Affiliate Program" → Impact Logitech-G brand page)
- https://www.gamestop.com/affiliate.html

**Search summaries (official pages not opened):**
- https://rakutenadvertising.com/media-and-press/rakuten-and-impact-com-announce-alliance-to-scale-the-global-partnership-economy/
- https://blog.rakutenadvertising.com/news/strategic-partnership-impact-and-rakuten-advertising/ ("at least two years",
  "auto-join")
- https://logitech.com/en-us/affiliates (5% Logitech G, 30 days, "violence" clause)
- https://logitech.com/en-us/tos/partner-program-terms.html (governing-agreement wording only)
- https://www.minecraft.net/en-us/affiliates ("Powered by Impact.com")
- https://www.lenovo.com/ca/en/affiliate-program/resources (coupon sites accepted, Canada)

**Third-party:**
- https://newengen.com/insights/how-to-migrate-to-impact-2026/ and
  https://newengen.com/insights/rakuten-impact-alliance-what-brands-need-to-know/ (migrated brands)
- https://ppc.land/rakuten-and-impact-com-unite-affiliate-tech-data-and-services-in-new-deal/
- https://geniuslink.com/blog/microsoft-affiliate-program/,
  https://www.postaffiliatepro.com/affiliate-program-directory/microsoft-affiliate-program/,
  https://www.referly.so/affiliate-programs/microsoft, https://shopper.com/partnerships/microsoft-com-affiliate-program,
  https://www.authorityhacker.com/microsoft-affiliate-program-review/
- https://www.affilitizer.com/programs/corsair.com, https://getlasso.co/affiliate/corsair/,
  https://www.flexoffers.com/affiliate-programs/corsair-com-affiliate-program
- https://uppromote.com/affiliate-directory/gamestop/, https://geniuslink.com/blog/gamestop-affiliate-program/,
  https://linkclicky.com/affiliate-program/gamestop/,
  https://www.flexoffers.com/affiliate-programs/gamestop-inc-affiliate-program/

## Update, Nov 30 evening: GameStop is on Rakuten (owner's dashboard screenshot)
Owner's Rakuten Find Advertisers card: "GameStop, Inc.", tagline "GameStop.com - Power to the Players", status Not partnered, **1 Return Days** (Rakuten's referral window: a sale counts only if it happens within 1 day of the click), Located in US, US network. This replaces the earlier inference (join-link host) with first-party evidence from the owner's own dashboard. Still unread: the offer's commission by category, exclusions, promotional rules and any state limits (View offer). Nothing applied for.
