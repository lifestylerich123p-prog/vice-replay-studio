# Amazon Associates requirements, report retrieval, Samsung 990 PRO check (Dec 1, 2026)

Monetization specialist, research only. No page, JSON or builder file was changed. Nothing was committed, applied for,
accepted or bought. No affiliate or tracking URL was requested: the one Amazon request was an untagged `/dp/` page.
Cost $0.

## How it was checked

| Host | Result (Dec 1, 12:30-12:40 UTC) | Used for |
|---|---|---|
| affiliate-program.amazon.com | **refused by the proxy** (403, "no rule or network setting allows this host") | Amazon quotes below are search summaries of these official URLs |
| webservices.amazon.com, affiliate.amazon.com, affiliate-program.amazon.co.uk, programa-de-afiliados.amazon.com.mx | refused | (not used) |
| web.archive.org, archive.org | refused | (no archived copy of Amazon's pages could be read) |
| developer.impact.com, integrations.impact.com, api.impact.com, app.impact.com | refused | Impact API reference not read directly |
| semiconductor.samsung.com, download.semiconductor.samsung.com | refused | Samsung datasheet only through search summaries |
| m.media-amazon.com, images-na.ssl-images-amazon.com | refused (connection test only) | (no images wanted) |
| www.amazon.com | OK: 1 untagged request, `/dp/B0BHJGV9WR`, 12:34:45 UTC, no bot check | item 3 |
| www.playstation.com | OK, read directly 12:35-12:37 UTC | item 3, gear draft |
| www.samsung.com | OK, read directly 12:35 UTC | item 3 |
| help.impact.com | OK, read directly 12:33 UTC | item 2 |

Labels used below:
- **direct**: we read the page ourselves today.
- **search-summary (official URL)**: a web-search summary or snippet of Amazon's own page. We could not open the page.
- **secondary**: a third-party site quoting or summarizing Amazon (ConductAtlas, forums, blogs). It is weaker than a
  search summary of the official page.

Exact Amazon wording can differ from what is quoted here. The owner can confirm any clause in Associates Central:
Help > Operating Agreement / Program Policies.

Two pages contained text addressed to AI agents: help.impact.com's "Agent Instructions" footer and a search-result
title. Both were treated as page data, and neither was acted on.

---

## 1. Amazon Associates requirements that affect us

### (a) Content suitability: does a fan site about a Mature-rated game raise an issue?

**Clause (Program Policies, Enrollment and Eligibility, "Unsuitable Sites"):**

> "Your Site will not be eligible for inclusion in the Associates Program, and you cannot include any Special Links or
> Product Advertising Content on it, if your Site is unsuitable."
>
> Unsuitable sites include those that: "(a) promote or contain sexually explicit or obscene materials; (b) promote
> violence or contain violent materials or promote, endorse or incite potentially dangerous or harmful acts; ... are
> directed toward children or knowingly collect, use, or disclose personal information from children under 13 years of
> age" ... "We will determine suitability at our sole discretion."

- **Sources:**
  - https://affiliate-program.amazon.com/help/operating/policies (page shows "Updated: April 14, 2026").
  - Read Dec 1, 2026, as a **search summary of the official URL** for the eligibility sentence and "sole discretion".
  - The (a)/(b) item wording is **secondary**: ConductAtlas provision records CA-P-064458 / CA-P-064460, and a forum
    quote of the same section.
- **Older version:** the 2021 India agreement has the shorter form "(b) promote violence or contain violent materials"
  (https://affiliate-program.amazon.in/gp/associates/agreement, search summary).
- **Reapplying (search summary, same page):** after an unsuitable-content rejection you can reapply once the issue is
  fixed. After a rejection for any other reason, or a termination for a violation, you need Amazon's advance
  authorization.

**What it means for us** (our reading; Amazon decides at its sole discretion):
- The rule applies to the whole **Site**, meaning all of vicereplay.com, not only the pages with links.
- No video-game or age-rating exemption appears in any text we could read.
- **Points in our favor:**
  - The account is active, and vicereplay.com is the listed property (owner-confirmed).
  - Amazon sells GTA VI itself; we link its PS5 and Xbox listings (B0H6K928WL, B0H6K49W6Y).
  - Our rules already keep out sexualized images, guns, character close-ups and gore.
- **Exposure:**
  - Crime-mechanic guides: ATM robbery, stolen cars, masks.
  - Official screenshots of in-game crime.
  - These are game mechanics, but Amazon's wording ("violent materials", "dangerous or harmful acts") is broad.
- **When it matters:** the account review that follows the third qualifying sale (item e). That is when Amazon looks at
  the site.
- **Trust risk:** low to medium. The worst case is a rejection at review, which forfeits the tracking ID's links.
- **Mitigations (us, no cost, mostly already in place):**
  - Every crime guide says "in GTA 6" in its title and lede, and none gives real-world instructions.
  - Weapon-focused or gory images stay off every page, affiliate pages above all.
  - No sexual content.
  - Nothing aimed at under-13s. The site already shows the ESRB "M (17+)" rating on the gift guide.
- **Priority:** P2 (watch). **Who:** us. No owner action is needed unless Amazon raises it.

### (b) Property listing for YouTube / Instagram

**Clauses (Application Review Process help page):**

> "Your social network page or group must be established, with a substantive number of organic followers/likes (in most
> cases, at least 500)."
>
> Accepted: "Facebook (including open group pages and fan pages, but excluding personal pages), Instagram, Twitter,
> YouTube, Tik Tok and Twitch.tv".
>
> "Your application must clearly list your social media page's exact URL (do not list the social network URL only)."
>
> "you may not apply with a social media page where either your posts or the number of followers/subscribers are hidden
> from non-followers."
>
> "All Sites must have robust original content (even when advertising is removed) – a good rule of thumb is at least 10
> posts."

- **Source:** https://affiliate-program.amazon.com/help/node/topic/G8TW5AE9XL2VX9VM, read Dec 1, 2026, **search summary
  of the official URL**.
- **Regional version (Australia):** keep your websites, social channels and apps updated in Associates Central, add the
  full profile URL, and include a Tracking ID in links posted on the properties you listed. This is AU-specific; the US
  page wasn't readable
  (https://affiliate-program.amazon.com.au/help/node/topic/G5CHSDWVK9JWVXRK, search summary).

**Where we stand:**
- English YouTube: 15 subscribers (Nov 29 measurement, register).
- Spanish YouTube: 0 subscribers.
- Instagram: follower count not verified here.
- vicereplay.com is the only listed property (owner).
- `python -m studio.affiliate status` today: youtube-en, youtube-es and instagram links **OFF (unverified)**; vicereplay.com ON.

**Next step:**
- Keep affiliate links off YouTube and Instagram. Descriptions may link to vicereplay.com/gear, which is a plain link to
  our own site.
- Listing the English channel now would probably fail "established ... at least 500".
- **Owner:** when the English channel passes about 500 subscribers, check the website list in Associates Central and add
  the exact channel URL. Until then, nothing changes.
- **Trust risk:** high if we linked from an unlisted property (link outside the agreement). **Priority:** P1 (keep OFF).

### (c) Disclosure wording

**Clauses:**
- **Operating Agreement (search summary of the official URL):** the Associate must clearly and prominently state "As an
  Amazon Associate I earn from qualifying purchases." (or a substantially similar statement previously allowed). The
  statement goes on the Site, or on any other location where Amazon authorizes the display of Program Content.
  - Apart from that disclosure and legally required communications, Associates may not publicly discuss the agreement.
  - Source: https://affiliate-program.amazon.com/help/operating/agreement, read Dec 1, 2026.
  - One copy in the search results shows "Updated" October 15, 2025, so the current date is unconfirmed.
- **Help page "Why do I have to identify myself as an Associate? How should I do this on social media?" (search summary
  of the official URL):**
  - "For social media user-generated content, this statement must be associated with your account."
  - A clear disclosure "could be as simple as '(paid link)', '#ad', or '#CommissionsEarned'", alongside the FTC's
    guidance.
  - Source: https://affiliate-program.amazon.com/help/node/topic/GHQNZAU6669EZS98 (also GPXFHVYZMTGPUMPE), read Dec 1,
    2026.

**Where we stand:**
- English: the exact sentence, at the top of each link block and in the footer. `studio.sitecheck` checks that it comes
  before the first link.
- Spanish: the Spanish sentence plus the exact English sentence in parentheses, which satisfies "the following
  statement".
- Razer: its own disclosure line on /gear/ and /es/equipo/.
- **No change needed.** If YouTube is ever listed: put the sentence in the first lines of the description, keep a
  "(paid link)"-style label next to each link, and say it out loud when a product is recommended on screen.
- **Priority:** P1 (maintain). **Who:** us.

### (d) Price display rules

**Clauses (Program Policies):**

> "your Site may only show prices and availability if: (a) we serve the link in which that price and availability data
> are displayed, or (b) you obtain Product pricing and availability data via Creators API or PA API"

- Source: https://affiliate-program.amazon.com/help/operating/policies, read Dec 1, 2026, search summary of the
  official URL.

Related rules:
- With API data you need a date/time stamp next to the price, plus "Product prices and availability are accurate as of
  the date/time indicated and are subject to change." Secondary: ConductAtlas CA-P-064575 / CA-P-064577.
- Showing other retailers' prices requires Amazon's lowest new price (and lowest used price, where provided).
- No price tracking or price alerts without Amazon's agreement.
- **Customer reviews or star ratings only through Creators API / PA API.**
- Product images: you may store a link to an image for up to 24 hours, but not the image itself. Secondary:
  ConductAtlas CA-P-064569.
- Creators API access needs "at least 10 qualifying sales in the past 30 days" (search summary).

**What it means for us:**
- We have no API access (0 shipped sales, owner-reported), so **no typed prices, no availability lines, no Amazon star
  ratings and no Amazon images**. This matches `content/learn/affiliate-link-status.json` "rules".
- New detail from today: the product page showed a low-stock line ("Only ... left in stock - order soon"). **Never copy
  stock counts or "order soon" onto the site.** It is availability data, and as text it would be fake scarcity.
- Samsung's own page shows prices and a star rating. Those are Samsung's data, not Amazon's, but we still don't quote
  them (site rule).
- **Priority:** P1 (maintain). **Who:** us.

### (e) The 180-day / 3-qualifying-sales rule

**Clauses:**
- **Application Review Process (search summary of the official URL):**
  > "After you sign up, our Associates team will check your application once you've driven qualified sales (we require at
  > least three within the first 180 days). Please note that personal orders do not qualify." ... "Once you have referred
  > three qualifying sales, we'll evaluate your application within a day or two" ... "we aren't able to reassess an
  > application once it's been rejected."
  - Source: https://affiliate-program.amazon.com/help/node/topic/G8TW5AE9XL2VX9VM, read Dec 1, 2026.
- **Account Dormancy (search summary of the official URL):** "your application can be withdrawn if there were not enough
  qualifying sales for 180 days after your application was submitted". Amazon is "unable to reinstate your account or
  Associates ID after it's been rejected".
  - Source: https://affiliate-program.amazon.com/help/node/topic/G7MJTPEP9NC3YKMG.
- **Separate rule, April 14, 2026 update ("What's Changed", search summary of the official URL):** "added 180-day time
  limit requirement that products must be shipped to, streamed or downloaded by, and paid for by the customer to qualify
  for commission".
  - Source: https://affiliate-program.amazon.com/help/operating/compare.
  - The same update says onsite commission applies only to direct qualifying purchases of the same ASIN variant as the
    linked product page (it appears to concern onsite/Influencer commission; not verified).
- **Disputed:** one third-party site says the 180 days run from approval, not from application. Amazon's own wording
  says "after your application was submitted".

**Where we stand (real numbers):**
- Owner-reported Nov 29: 40 clicks, 1 ordered, 0 shipped, $0.00.
- Owner-reported Nov 30 night: 41 clicks month to date.
- **Verified platform records: none.** No Associates export has been imported.
- **Sign-up date: not reported, so the 180-day deadline is unknown.**
- Qualifying sales are counted on shipped orders, so the "1 ordered" doesn't count yet, and the rules say personal
  orders never count.

**Next step:**
- **Owner:** read the sign-up date in Associates Central and export the Earnings, Orders and Tracking ID Summary reports
  (docs/AMAZON-REPORT-IMPORT.md).
- **Us:** import them with `python -m studio.revenue import`. Report "unavailable" until then, and never estimate sales.
- **Trust risk:** the account closes if 3 shipped sales don't arrive in time. A new account would need new tags on every
  link.
- **Priority:** P1.

### Other clauses we already follow (search summary of the official URL / secondary)
- Special Links "can only be used on approved websites and are not permitted to be used in emails, offline promotions
  or in any offline manner" (printed material, e-books). Policies page, search summary. Our rule: no links in
  emails/PDFs/offline.

---

## 2. Can reports be retrieved without the owner? (nothing set up today)

### Amazon Associates
**Finding: we found no reporting API for a normal Associates account.**

What exists:
- **Associates Central reports, by hand** (help page "How to Download Reports", search summary of the official URL):
  - Downloadable as Excel (.xlsx), CSV (as .txt) or XML, with a chosen date range.
  - Report types: Earnings, Orders, Link-Type, Daily Trends, Tracking ID Summary.
  - "Reports are updated every 24 hours." The Consolidated Summary of Earnings "cannot be downloaded at this time".
  - Sources: https://affiliate-program.amazon.com/help/node/topic/GF4ZWWG8EYT5TNR2 and
    https://affiliate-program.amazon.com/help/node/topic/G9JHP7AM9XQZREQR.
- **Creators API** (successor to PA-API 5; Amazon's docs say PA-API is deprecated May 15, 2026; search summary):
  - Product catalog data only: GetItems, OffersV2 and similar.
  - Needs Associates enrollment plus at least 10 qualifying sales in the past 30 days.
  - No earnings or report endpoint appeared in its docs' search results.
  - Source: https://affiliate-program.amazon.com/creatorsapi/docs/.
- **"Reporting API" on developer.amazon.com:** that is for Appstore / Mobile Associates (apps), not website Associates.
  Not applicable.

Rejected option: automated login to Associates Central (scraping).
- It would need the owner's full login and 2FA, which also reach payment and tax settings. That is the opposite of
  least privilege.
- Amazon's Conditions of Use bar robots and data-mining tools (secondary summary).
- **Not recommended.**

**Recommended (least privilege):**
- **Owner:** once a week, export Earnings, Orders and Tracking ID Summary (CSV) into the private Drive folder "Creator
  HQ". This takes about 2 minutes.
- **Us:** the 1 PM report reads only that file, through the Drive connector used read-only, and runs
  `python -m studio.revenue import`.
- The raw file never enters git (content/revenue/raw/ and the ledger are git-ignored).
- This keeps one short owner step. Today it can't be zero.
- Re-check if Amazon adds a reporting endpoint to the Creators API docs. The owner can look in Associates Central >
  Tools.

### Impact (Razer)
**Finding: yes. The Impact Partner API can return reports with read-only, scoped credentials.**

From help.impact.com, read directly Dec 1, 2026:
- **Who can create a token:** "Account users with the *Account Administrator* or *Implementation Specialist* roles can
  view account credentials and enable API access."
  (https://help.impact.com/other/reference-documentation/api-access-tokens/create-an-api-access-token)
- **Path:** partner token = Settings > Technical > API > Create Access Token > Setup, Contact, Scopes. Credentials =
  Account SID + Auth Token, used with basic authentication ("Our scoped access tokens only support basic
  authentication").
- **Least privilege:**
  - "If your integration only needs to retrieve data, grant access to the API using only the GET method."
  - "Avoid enabling POST, PUT, or DELETE methods unless your integration explicitly requires them."
  - Up to 20 active scoped tokens per account. A deactivated token returns 403. Impact recommends rotating about once a
    quarter.
  - Source: https://help.impact.com/other/reference-documentation/api-access-tokens/scoped-tokens-best-practices
- **Legacy tokens** (created before April 2025; another page says scoped tokens launched in June 2025) "grant broad
  access across all customer-facing APIs". Don't use the legacy read-only token, because it covers every endpoint.
  (https://help.impact.com/other/reference-documentation/api-access-tokens/migrate-to-scoped-tokens)
- **Reports:**
  - "Not every report on impact.com can be retrieved via API." Each report in the List Reports response has an
    `ApiAccessible` flag.
  - The partner example is "Action Listing" (`ps_a_action_listing`, `ApiRunUri /Mediapartners/<AccountSID>/Reports/...`,
    plus a `DeferredApiRunUri .../ReportExport/...`).
  - Source: https://help.impact.com/other/reference-documentation/check-a-reports-api-availability
- Not read directly (host refused): the Partner API reference at integrations.impact.com (Reports, Actions endpoints).
  Search summaries agree on the base path `https://api.impact.com/Mediapartners/{AccountSID}`.

**Recommended (least privilege), owner decision, nothing set up:**
1. **Owner:** create one scoped token, named for example "VR reports read-only". Give it only GET scopes on the report
   endpoints (List Reports, run/export a report and download its result). Use the latest API version and no write
   scopes.
2. **Credential storage:** never in chat, the repo or env files.
   - Save it as a network secret for the host `api.impact.com` through the secure credential form (basic auth: Account
     SID / Auth Token). The proxy then injects it, and no session ever sees the value.
   - api.impact.com is refused by the proxy today. Saving a credential for that host also allows it, so no separate
     network change is needed.
3. **Us:**
   - First call List Reports and keep only the reports with `ApiAccessible: true`.
   - Pull the action/click listing daily into `studio.revenue` (import-impact). Treat commission figures as private;
     the ledger stays git-ignored.
4. **Fallback:** if no needed report is API-accessible, the owner exports CSV from Impact (same as Amazon).

- **Trust risk:** low with GET-only scopes, since the token can't change the account or the payment details.
- **Priority:** P3. With 1 tracked Impact click and $0 (owner, Nov 29), automation saves little until there is
  activity.

---

## 3. Samsung 990 PRO: is `B0BHJGV9WR` the heatsink model?

**Answer: yes. `B0BHJGV9WR` is the Samsung 990 PRO *with Heatsink*, 1 TB, model MZ-V9P1T0CW. It meets Sony's M.2
rules, and Samsung lists it as "PS5 Compatible". The current links are correct.**

Evidence:
- **Amazon, untagged `https://www.amazon.com/dp/B0BHJGV9WR`, read directly Dec 1, 2026 12:34:45 UTC (no bot check):**
  - Title: "Samsung SSD 990 PRO with Heatsink 1TB, NVMe M.2, Up to 7,450MB/s | NVMe Internal Solid State Hard Drive
    best for PlayStation 5 (PS5 SSD) Console Expansion (MZ-V9P1T0CW)".
  - Variation map on the page: style "990 PRO w/ Heatsink", capacity "1TB".
  - Bullet: "990 PRO with Heatsink is a perfect fit for PlayStation 5, desktops, laptops that meet the PCI-SIG D8
    standard".
  - Specs: Digital Storage Capacity 1 TB; Form Factor M.2 (2280); Compatible Devices include "Playstation® 5".
  - Featured offer: "Ships from: Amazon.com Sold by: Amazon.com", with a low-stock line. That is a snapshot and is
    never quoted on the site.
  - Listing data error: the same spec table also says "Hard Disk Form Factor 2.5 inches", which contradicts M.2 (2280).
    Rely on Samsung's page and the title, and don't repeat the listing's spec table.
- **Same variation map, other ASINs** (not loaded today):

  | ASIN | Style | Capacity | Use for PS5? |
  |---|---|---|---|
  | **B0BHJGV9WR** | 990 PRO w/ Heatsink | 1 TB | **yes (linked)** |
  | B0BHJDY57J | 990 PRO w/ Heatsink | 2 TB | yes in principle. Nov 30 check: featured offer from a third-party seller, so not linked (affiliate-link-status.json). Re-check before any use |
  | B0CHHFR1LG | 990 PRO w/ Heatsink | 4 TB | yes in principle. Not checked |
  | B0BHJF2VRN / B0BHJJ9Y77 / B0CHGT1KFJ | 990 PRO (no heatsink) | 1 / 2 / 4 TB | **no**: Sony requires a heatsink or heat-transfer sheet. Never link these as PS5 storage |

- **Samsung US, read directly Dec 1, 2026 12:35 UTC:**
  - https://www.samsung.com/us/memory-storage/nvme-ssd/990-pro-w-heatsink-pcie-4-0-nvme-ssd-1tb-sku-mz-v9p1t0cw/ :
    "1TB PCIe 4.0 NVMe™ M.2 SSD 990 PRO w/ Heatsink | 7,450MB/s Read | 6,900MB/s Write | PS5 Compatible", model
    "MZ-V9P1T0 / MZ-V9P1T0CW".
  - The 2 TB page (…-2tb-sku-mz-v9p2t0cw/) says the same, with "MZ-V9P2T0 / MZ-V9P2T0CW".
  - So the "CW" suffix marks the heatsink version: **MZ-V9P2T0CW = 2 TB with heatsink**. On Amazon that is
    B0BHJDY57J, per Amazon's variation label. The ASIN-to-model mapping for 2 TB wasn't read on its own page today.
- **Size (search summary only):** Samsung's datasheet gives the heatsink model as 80.0 x 24.3 x 8.2 mm.
  - Source: https://download.semiconductor.samsung.com/resources/data-sheet/Samsung_NVMe_SSD_990_PRO_with_Heatsink_Datasheet_Rev_2.0_10129695053410.pdf
    (host refused; figures via search).
  - Within Sony's 25 mm width and 11.25 mm thickness. Sony's above/below-the-board split couldn't be checked from the
    summary, so the site keeps "Samsung lists it as PS5 compatible" rather than our own fit claim.

**Sony's requirements, read directly Dec 1, 2026 12:35 UTC**
(https://www.playstation.com/en-us/support/hardware/ps5-install-m2-ssd/. The URL in the brief, `.../ps5-m2-ssd-faq/`,
returns 404.):

| Requirement | Sony's text |
|---|---|
| Interface | "PCI-Express Gen4x4 supported M.2 NVMe SSD (Key M)" |
| Storage space | "250 GB - 8 TB" |
| Form factor | "2230, 2242, 2260, 2280, 22110" |
| Size incl. heat-dissipation mechanism | "Width: up to 25 mm"; "Length: 30/42/60/80/110 mm"; "Thickness: up to 11.25 mm (up to 8.0 mm from above the board, up to 2.45 mm from below the board)" |
| Sequential read | "5,500MB/s or faster is recommended" |
| Socket | "Socket 3 (Key M)" |
| Heatsink | "Using an M.2 SSD with your PS5 console requires effective heat dissipation with a cooling structure, such as a heatsink and a heat transfer sheet." "Do not use an M.2 SSD without a heat-dissipation mechanism, such as a heat sink or heat transfer sheet." |
| Not supported | "M.2 SATA SSDs aren't supported." |
| No guarantee | "SIE cannot guarantee that all M.2 SSD devices meeting the described specifications will work with your console" |
| PS5 Pro | Install steps are grouped as "CFI-2000/7000 model group". The page's video is titled "Add an M.2 SSD to a PS5 (CFI-2000 "Slim" and CFI-7000 "Pro" model groups)" and says "The M.2 SSD heatsink must be attached before installing." |

Also read directly:
- **PS5 USB extended storage** (https://www.playstation.com/en-us/support/hardware/ps5-extended-storage/):
  - "SuperSpeed USB 5 Gbps or later."
  - "250 GB minimum, 8 TB maximum capacity."
  - "You can't connect the drive through a USB hub."
  - "PlayStation®5 games can't be played directly from USB extended storage".
- **GTA VI on PlayStation** (https://www.playstation.com/en-us/games/grand-theft-auto-vi/):
  - "Get ready by clearing a minimum of 212GB of storage space on your PlayStation 5."
  - "The game is not playable on PlayStation 4."
  - "PS5 Pro Enhanced ... PSSR and ray-traced shadows. Compatible display required."
  - "Vibration function and trigger effect supported (DualSense wireless controller)".

**Suggested `compat` text** for content/affiliate.json `compat.storage` (main chat, not applied):

> "Samsung 990 PRO with Heatsink 1 TB (B0BHJGV9WR = MZ-V9P1T0CW; Amazon title + variation map read Dec 1 12:34 UTC;
> Samsung US page 'PS5 Compatible', read Dec 1) meets Sony's M.2 rules (PCIe Gen4x4 NVMe, M.2 2280, heatsink; Sony M.2
> page read Dec 1; PS5 Pro = CFI-7000 group). Never link the no-heatsink 990 PRO ASINs (B0BHJF2VRN, B0BHJJ9Y77,
> B0CHGT1KFJ) as PS5 storage."

### For the main chat (not done here)
1. The 990 PRO ASIN needs no change. Record today's check in content/learn/affiliate-link-status.json (B0BHJGV9WR:
   Dec 1 12:34 UTC, Amazon.com ships and sells, heatsink model confirmed).
2. WD_BLACK SN850P (B0C47ZX1WB) has had no featured offer at two checks (merchant-comparison.md). It is still built
   into 5 pages: the gift guide, gta-6-ps5-pro-worth-it, ps5-pro-gta-6-vale-la-pena, gta-6-best-ssd and mejor-ssd-gta-6.
   Swap it for B0BHJGV9WR, or re-check first (buying-guides-improvements.md).
3. Never quote stock counts, prices or star ratings from either page.
