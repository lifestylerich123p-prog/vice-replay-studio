# GameStop product strategy for the existing gear pages (prepared Nov 30, 2026; links OFF)

Monetization specialist, for the main chat and the owner. **Research only.** Nothing was applied for, joined or
accepted, no account was opened, no link or tracking URL was made, and nothing was bought. Cost: $0. GameStop links stay
**OFF**: the application at Rakuten is pending (site/affiliates.json `merchants.gamestop`). No repo file other than this
note was changed.

**No GameStop offer terms appear here.** The repos are public, so commission rates, the referral window, adjustment rules
and IDs live only in the owner's private Drive record. Wherever a decision depends on them, this note says
**"commission comparison: private record"**. The decisions below rest on customer value, compatibility and availability
first. The commission comparison only breaks ties, and no product is picked because it pays more.

## Bottom line

- **GameStop is a second option, not a replacement.** Amazon stays the primary link everywhere it is today. It stays the
  only merchant for storage, the game and the PS5 Pro console.
- **GameStop adds something real in three places:**
  1. **Refurbished and pre-owned controllers** (DualSense, Xbox Wireless Controller). This is a cheaper spare controller,
     backed by GameStop's pre-owned guarantee and exchange window. Amazon's listings we use sell new units.
  2. **Sony's DualSense charging station.** On Nov 30, Amazon's listing had no Amazon.com offer, only "See All Buying
     Options". GameStop listed it new and pre-owned.
  3. **A refurbished PULSE Elite headset.** Sony still lists the PULSE Elite. Amazon showed no new unit on Nov 30, only
     refurbished or renewed ones (affiliate-link-verification.md). GameStop lists both new and refurbished.
- **New items** (new DualSense, Xbox controller, PULSE headset, Xbox headset) appear at both stores with similar
  availability. For these, GameStop is at most a "US store, in-store pickup" alternative on /gear/. Amazon keeps the
  default slot. Amazon's sold-by-Amazon.com listings showed a longer holiday return window, while GameStop doesn't
  refund opened new accessories.
- **Pages:**
  - Pages that get GameStop: `/gear/` and `/es/equipo/` (the advisor), plus sections 3 and 4 of
    `/guides/gta-6-gift-guide/` (English only; there is no Spanish gift guide).
  - Pages that don't: the PS5 Pro pages, the storage guides, deals, Black Friday, launch, edition, `/links/`, the home
    page and the map pages.
- **Spanish:** only `/es/equipo/`, labelled **"GameStop (solo EE. UU.)"**, because GameStop ships only to the US.
  Spanish guides keep amazon.com only.
- **Traffic, for scale.** Page views Nov 18-30 (Cloudflare, content/learn/web-daily.json; Nov 30 partial):
  - /gear/ 4, /es/equipo/ 4, gift guide 2;
  - /guides/gta-6-ps5-pro-worth-it/ 5, Spanish PS5 Pro page 0;
  - SSD guides 0;
  - whole site: 431 page views and 286 visits; US 152 of 284 visits in the country lists.

  No revenue is estimated or projected. Earnings stay "unavailable" until the owner exports a report.

## How this was checked (Nov 30, 2026, about 7:00-7:35 PM ET)

- `curl -sL -A "Mozilla/5.0"` through the session proxy, a few seconds apart. **No affiliate tag or tracking link was
  used**, so no click was recorded anywhere.
- **Evidence labels:**
  - **direct**: I read the page today;
  - **search summary**: a search engine's summary of the official page;
  - **inferred**: my reading of direct evidence;
  - **unverified**.
- **gamestop.com (about 22 requests):**
  - Product pages load server-side with structured data (schema.org offers: condition, availability, return days,
    US-only shipping).
  - The visible "Currently Unavailable" text is page-template text that appears on every page, so **the structured
    data's availability is the signal used**. It does differ between pages: the PS5 SSD showed OutOfStock.
  - It reflects online stock at the time of the read, not store stock.
- **www.amazon.com (18 requests):**
  - The first 4 requests got the "Continue shopping" bot page (a browser-style user agent). With the plain agent,
    every product page and 2 searches loaded.
  - Prices were seen and not recorded here (no typed prices in public files).
- **playstation.com (8) and xbox.com (4)** were read directly for compatibility.
- **Not readable:**
  - affiliate-program.amazon.com and gamestop-cs.freshdesk.com: no connection through the proxy;
  - direct.playstation.com and www.turtlebeach.com: no connection;
  - gamestop.com/refurbished: 404.
  - Each was tried once.

## Product groups: GameStop vs Amazon

Amazon's fee category comes from each listing's own category path (direct). The rate per category comes from Amazon's
public fee table (search summary; see the Amazon Associates entry in content/monetization/register.json).

| # | Product (official compatibility, direct) | GameStop, Nov 30 (direct) | Amazon, Nov 30 (direct) | Customer value | Decision | Commission |
|---|---|---|---|---|---|---|
| 1 | **DualSense wireless controller**: "the innovative new controller for PS5"; PS5 Pro "uses the DualSense" (playstation.com) | new, refurbished, pre-owned; new + refurbished in stock online | B0FY6Y9WZT (Midnight Black) and B0FY6VF3Q5 (Cosmic Red): in stock, shipped and sold by Amazon.com; category Video Games > PS5 > Accessories > Controllers | new: similar at both; returns better at Amazon for gifts | Amazon stays default. GameStop **new** only as a pickup alternative on /gear/ | private record |
| 2 | **DualSense, refurbished / pre-owned** (same compatibility) | refurbished and pre-owned offers on the same page; pre-owned guarantee block; structured data: 15-day return on the refurbished offer, 7 on pre-owned | Amazon's featured offer on the generic ASIN (B0FY6X2XXY) was "Amazon Resale" (Nov 30 note); renewed units vary by seller | **cheaper spare controller with a store guarantee and exchange window**; stick-wear risk on used units | **GameStop: yes** (gift guide section 3, /gear/, /es/equipo/) | private record |
| 3 | **DualSense Edge**: "Pro controller for PS5"; PS5 Pro "compatible with ... the DualSense Edge" (playstation.com) | new + refurbished, both in stock online | B0DSQQ1P8D (Midnight Black): in stock, Amazon.com; Video Games > PS5 > Accessories > Controllers | premium; our PS5 Pro page says a special controller **isn't needed** for GTA 6 | **Phase 2, /gear/ only**, with the "not needed for GTA 6" line; never on the PS5 Pro pages | private record |
| 4 | **Xbox Wireless Controller**: "Compatible with Xbox Series X, Xbox Series S, Xbox One, Windows 10/11, Android, and iOS"; AA batteries (xbox.com) | new (Carbon Black), pre-owned, refurbished; "Refurb Color Mix" page refurbished, in stock online | B0F1J1JTKP (Carbon Black): in stock (low-stock note), Amazon.com; Video Games > Xbox One > Accessories > Controllers | new: Amazon's price was lower at the read | Amazon stays default; GameStop new not needed | private record |
| 5 | **Xbox Wireless Controller, refurbished / pre-owned** (same) | as above, same guarantee block | renewed units vary by seller | cheaper spare | **GameStop: yes** (gift guide section 3, /gear/, /es/equipo/) | private record |
| 6 | **Sony DualSense charging station**: PlayStation's DualSense page describes it ("Dock up to two DualSense wireless controllers"); the Edge page says the Edge is "Compatible with the DualSense charging station" | new + pre-owned, in stock online | B08FC6Y4VG: **no Amazon.com offer, "See All Buying Options"** (third-party sellers only) | GameStop sells it directly; Amazon depends on third-party sellers | **GameStop: yes, new only** (gift guide section 3 add-on, /gear/) | private record |
| 7 | **Xbox Rechargeable Battery + USB-C Cable**: "Works with Xbox Wireless Controllers with USB-C port" (xbox.com) | new in stock online; pre-owned also listed | B08DFB4889: in stock (low-stock note), Amazon.com; Video Games > Legacy Systems > Xbox > Accessories | Amazon's price was lower at the read; **never a pre-owned battery** (worn cells; GameStop's protection plan excludes batteries) | Amazon only (add only if the gift guide's Xbox line needs it) | private record |
| 8 | **PlayStation PULSE Wireless Headset**: tuned for PS5 3D audio, PlayStation Link + Bluetooth (playstation.com) | new, in stock online | B0HNMCHPBB: in stock, Amazon.com; Video Games > PS5 > Accessories | similar price; Amazon better on returns | Amazon stays; GameStop new optional on /gear/ only | private record |
| 9 | **PULSE Elite, refurbished**: Sony page live; PlayStation Link for "PS5 console, PC, Mac and PlayStation Portal", USB adapter included (playstation.com) | new offer in stock online; **refurbished option shown on the condition selector, but its stock isn't in the structured data** | no new unit seen Nov 30 (only refurbished/renewed in search) | large saving vs new for the same Sony headset | **GameStop: yes, if the refurbished unit is in stock on activation day** (gift guide section 4, /gear/, /es/equipo/) | private record |
| 10 | **Xbox Wireless Headset**: "compatible with Xbox Series X\|S, Xbox One, Windows PCs, and mobile devices with Bluetooth" (xbox.com) | new, in stock online; no refurbished seen | B0DH689JGY: in stock, Amazon.com; Video Games > Xbox One > Accessories > Headsets | Amazon's price was lower at the read | **Amazon only** | private record |
| 11 | **PlayStation Portal**: plays games installed on your PS5; needs the PS5 (playstation.com) | "GameStop Certified Refurbished", in stock online; the page template carries a "Clearance and Final Sale" label (unclear whether it applies) | B0CJT5DJ16: in stock, Amazon.com; Video Games > PS5 > Accessories | final sale = no refund | **Parked**: not on our pages today; revisit only if the gift guide adds Remote Play | private record |
| 12 | **PS5 Pro console** | new: excluded (commission comparison: private record); a refurbished "PS5 Pro 2TB" listing was priced **above** the new console on the condition selector | B0DGY63Z2H: **no Amazon.com offer**, "See All Buying Options" | poor at both today | **No GameStop.** The main chat may re-check the existing Amazon PS5 Pro link (customer value) | private record |
| 13 | **Storage** (WD_BLACK SN850P 2 TB for PS5; SanDisk Optimus GX C50 2 TB for Xbox) | SN850P: **OutOfStock**, priced above Amazon's listing; C50 not checked | both in stock, Amazon.com; category Electronics > Computers & Accessories > Data Storage | Amazon better | **Amazon only** | private record |
| 14 | **GTA 6 (code in box)** | not re-checked | B0H6K928WL / B0H6K49W6Y (Nov 30 note) | same product | **Amazon only** (no second store for the game) | private record |
| 15 | **Turtle Beach Recon 70** (wired, listed by GameStop for PS5/Xbox/Switch/PC) | refurbished, in stock online | not checked | cheap wired option | **Excluded**: the maker's page wasn't readable, and a retailer's compatibility line isn't enough | - |

**Not in scope:**
- GameStop Pro memberships and gift cards: never promoted.
- Digital subscriptions: parked until GTA 6 Online's requirements are official.
- Clothing and collectibles: the gift guide keeps its non-affiliate Rockstar Store line.
- GameStop "exclusive design" controllers: skip. Some themes, such as a Miami design, could read as an official GTA
  tie-in, and their exclusion status is unknown.

## GameStop customer-value facts (direct, Nov 30)

- **Return policy** (gamestop.com/fullreturnpolicy):
  - New unopened products: 15 days (30 for Pro members).
  - Pre-owned: full refund within 7 days. Defective pre-owned items can be exchanged within 15 days (30 for Pros).
  - **Opened new hardware, software and accessories are non-returnable** (only defective exchanges within the window).
  - Online orders return free in store, or by mail with a fee. Shipped console returns carry a higher fee.
  - Orders to PR/HI/AK can be returned in store only.
  - The policy page doesn't name refurbished gaming items. It only covers "Refurbished Tech (phones and other smart
    devices)".
- **Refurbished and pre-owned product pages** show a "Pre-Owned Guarantee":
  - "traded in, carefully tested, and is guaranteed to work properly";
  - money back within 7 days; exchanges within 15 days (30 for Pros); may lack the original box.
  - **Conflict:** the structured data on refurbished offers says a 15-day return. Site copy must say "check GameStop's
    return terms for refurbished items" and never state a number.
- **Product Replacement Plan** (gamestop.com/warranty): a paid, optional plan, not a free warranty. It excludes batteries
  and use outside the US. We don't mention or promote it.
- **Region:**
  - Every product page's structured data ships to the **US only**, with US returns.
  - Product pages offer in-store pickup and same-day delivery where available.
  - Controller and headset pages note lithium-battery shipping limits.
- **Amazon, for comparison:**
  - The sold-by-Amazon.com listings we read showed an extended holiday refund/replacement window. The date varies by item
    and season, so the site doesn't type it.
  - Amazon.com ships some items abroad. The Spanish pages already say "revisa el envío y el precio final".

## Where each one goes (when activated)

| Page | Today (Amazon) | GameStop addition | Label draft (no prices) |
|---|---|---|---|
| `/gear/` advisor: `controller_ps` | DualSense search | refurbished/pre-owned DualSense; Sony charging station (new); optional new DualSense (pickup) | "DualSense, refurbished or pre-owned (GameStop, US)" / "DualSense charging station by Sony (GameStop, US)" |
| `/gear/` advisor: `controller_xbox` | Xbox controller search (+ Razer, off) | refurbished/pre-owned Xbox Wireless Controller | "Xbox Wireless Controller, refurbished or pre-owned (GameStop, US)" |
| `/gear/` advisor: `headset` | mixed search (+ Razer, off) | refurbished PULSE Elite (PS5, PC, Mac, PS Portal; Sony) | "PULSE Elite headset for PS5, refurbished (GameStop, US)" |
| `/gear/` phase 2 | - | refurbished DualSense Edge, labelled optional | "DualSense Edge, refurbished (GameStop, US): optional, not needed for GTA 6" |
| `/es/equipo/` advisor (same 3 categories) | Amazon searches / `/dp/` | the same three, Spanish labels | "Control DualSense reacondicionado o usado (GameStop, solo EE. UU.)", "Base de carga DualSense de Sony (GameStop, solo EE. UU.)", "Control inalámbrico de Xbox reacondicionado o usado (GameStop, solo EE. UU.)", "Audífonos PULSE Elite para PS5, reacondicionados (GameStop, solo EE. UU.)" + one line: "GameStop envía solo dentro de Estados Unidos." |
| `/guides/gta-6-gift-guide/` section 3, "A second controller" | text only (gear box has the DualSense search) | one sentence: "A refurbished controller is the lower-cost spare; check the store's return terms." + refurbished DualSense, refurbished Xbox controller, Sony charging station | same EN labels |
| `/guides/gta-6-gift-guide/` section 4, "A headset" | PULSE + Xbox headset `/dp/` | refurbished PULSE Elite as a PS5 "lower-cost route" line | same EN label |
| PS5 Pro EN/ES, storage guides, Xbox storage EN/ES, deals, Black Friday, launch, edition pages, `/links/`, home | unchanged | **none** | - |

- **Disclosure first.** The advisor already opens with a general line ("Vice Replay may earn a commission ...") plus
  Amazon's sentence. The gift guide's gear box is Amazon-only, so any section holding a GameStop link needs the general
  sentence **above** that link (EN and ES wording as in site/affiliates.json `razer.disclosure_*`), unless GameStop's
  terms require other wording.
- **Licensing hold.** All the target pages are in the 24-page baseline (rights/licensing-requests.json). Their cards use
  our AI illustrations, and none shows the Leonida map or links near it. No new page is needed.
- **Labels:**
  - Name the condition ("refurbished", "pre-owned") and "GameStop, US".
  - No prices, "deal", "sale", "lowest", ratings or stock counts.
  - Never "we tested", "GameStop recommends" or "official partner".
  - No GameStop logo and no product images.
  - `rel="sponsored noopener"`.
- **Off-site:** none. Not on YouTube, Instagram, emails or PDFs (unlisted properties), and never next to the map.
  **Best Buy stays excluded.**

## Activation checklist

**Owner (Rakuten dashboard; only the owner logs in, accepts or applies):**
1. GameStop shows as approved/active for vicereplay.com (not just "pending").
2. Read the offer's **SKU exclusion list**:
   - are refurbished/pre-owned controllers and headsets commissionable, and in which bucket;
   - are "exclusive design" controllers, clearance/final-sale items, marketplace sellers, digital codes, Pro memberships,
     gift cards and trade-in credit excluded?
   - Put the answers in the private record.
3. Read the **promotional restrictions**:
   - is content-site promotion allowed?
   - trademark/brand-name rules (may we write "GameStop" in a label?);
   - price, deal and coupon language;
   - required disclosure wording;
   - deep links allowed?
   - social/video use (we keep it off anyway);
   - paid search (we don't use it).
4. Check that the properties on file are vicereplay.com only. YouTube and Instagram stay off.
5. Countries: confirm US-only, and whether a purchase by a non-US visitor on the US store counts.
6. Create the product deep links in Rakuten's own link tool, one per product and condition. Never hand-build a URL.
   - Optional sub-ID: a page code such as `gear-en`, `equipo-es` or `gift-en`. Never personal data. Rakuten's sub-ID
     parameter is reportedly `u1` (search summary).
7. Tax/payment form status: the owner's decision. It isn't assumed done.
8. Rakuten is moving publishers to impact.com (rakuten-advertisers.md). Existing links keep working, but the link host
   may change. Tell the main chat if it does.

**Main chat (repo; only after 1-5 are done and the owner confirms):**
- Before going live, change site/affiliates.json `gamestop`:
  - `links_allowed`/`enabled`;
  - `link_domains`;
  - remove the Rakuten host from `unapproved_link_hosts` only for GameStop links;
  - one link per product with its condition and a `checked` date;
  - EN/ES disclosure.
  - Never put rates or IDs in the file.
- Add a GameStop activation gate like `affiliate.razer_gate`: approval + exclusions read + restrictions read + owner OK.
  `merchant_link()` today sends every non-Razer merchant to one store-front `tracking_url`, which is wrong for product
  links.
- Add `compat` lines (content/affiliate.json or the advisor data) citing the official pages below for every product
  linked.
- **Activation-day re-read** of each GameStop product page:
  - the condition offered;
  - in stock online;
  - return days for that condition;
  - no final-sale/clearance flag.
  - Drop any product that fails, with no substitute picked by commission.
- `python -m studio.sitecheck` must pass, and `python -m studio.affiliate status` must show GameStop's state.

## Measurement plan

- **Four numbers, never merged:**
  1. **clicks**: the network's count; raw, not people (link previews and bots inflate it);
  2. **orders** (sales reported);
  3. **shipped/locked vs returned/cancelled**: a GameStop commission stays **pending** until the network's adjustment
     period ends (length: private record);
  4. **commission paid/approved.**
  - "Ordered" is never earnings.
  - Amazon: Associates Central exports via `python -m studio.revenue import`.
  - GameStop: the owner's Rakuten report export (clicks, sales, commissions by sub-ID/page).
  - The main chat needs a Rakuten import (`studio.revenue` supports Amazon and Impact today). Until then, record the
    owner's export as a dated snapshot, never a guess.
- **Attribution windows differ, so compare carefully.**
  - Amazon credits carts filled within 24 hours of a click, if ordered within about 90 days (search summary of Amazon's
    help).
  - GameStop's referral window and other terms: private record (measure GameStop clicks and orders on their own).
  - So a GameStop click that converts two days later shows as 0 for us. Don't compare conversion rates across the two
    without saying so.
- **Readouts:**
  - 7 days and 30 days after activation: clicks and orders per page and per product group (controllers refurbished,
    charging station, headset refurbished);
  - after the adjustment period: commissions.
  - Report **"unavailable"** when no export exists.
  - **No conclusion below 30 clicks** per merchant per product group; at today's traffic that may take months.
- **Keep/remove rule:**
  - Remove a GameStop line if it goes out of stock twice at re-checks, or a reader reports a problem.
  - Remove it if the exclusion list turns out to cover it.
  - Or remove it after 12 weeks with clicks but zero orders, so the box isn't cluttered.
  - Never remove an Amazon `/dp/` link to make room.
- **1 PM report line:** "GameStop: OFF (pending)" until it's enabled. After that: clicks, orders, pending and approved
  commission from the latest export, with its date.

## Open questions (unverified)

- **Amazon fee category for gaming headsets.**
  - Listings sit under "Video Games" (direct), but the fee table also has a "Headphones" category (search summary).
  - The Associates earnings report's category column will show which applies on the first real order.
  - Storage listings sit under Computers & Accessories (direct). Their rate category is inferred, not confirmed.
- **Refurbished returns at GameStop.** Product structured data (15 days) and the guarantee block (7-day refund,
  15/30-day exchange) differ, and the policy page doesn't name refurbished gaming items. Re-read at activation.
- **Refurbished PULSE Elite stock.** The condition selector shows it; the structured data doesn't.
- **Amazon's two buy-box gaps** (PS5 Pro console, Sony charging station) are snapshots. The PS5 Pro one affects an
  existing Amazon link on the PS5 Pro pages. That's a customer-value check for the main chat, not a GameStop task.

## Sources (read Nov 30, 2026)

**Official compatibility (direct):**
- https://www.playstation.com/en-us/accessories/dualsense-wireless-controller/
- https://www.playstation.com/en-us/accessories/dualsense-edge-wireless-controller/
- https://www.playstation.com/en-us/accessories/pulse-wireless-headset/
- https://www.playstation.com/en-us/accessories/pulse-elite-wireless-headset/
- https://www.playstation.com/en-us/accessories/playstation-portal-remote-player/
- https://www.playstation.com/en-us/ps5/ps5-pro/ (FAQ: DualSense, DualSense Edge and audio devices work with PS5 Pro)
- https://www.xbox.com/en-US/accessories/controllers/xbox-wireless-controller
- https://www.xbox.com/en-US/accessories/headsets/xbox-wireless-headset
- https://www.xbox.com/en-US/accessories/batteries-chargers/play-and-charge-kit

**GameStop (direct; product pages are public catalog pages, not affiliate links):**
- Return policy: https://www.gamestop.com/fullreturnpolicy
- Product Replacement Plan: https://www.gamestop.com/warranty
- DualSense: https://www.gamestop.com/gaming-accessories/controllers/playstation-5/products/sony-dualsense-wireless-controller-for-playstation-5/11106262.html
- DualSense Edge: https://www.gamestop.com/gaming-accessories/controllers/playstation-5/products/sony-dualsense-edge-wireless-controller-for-playstation-5---midnight-black/20019590.html
- Xbox controller:
  - https://www.gamestop.com/gaming-accessories/controllers/xbox-series-x%7Cs/products/microsoft-xbox-wireless-controller-for-xbox-series-x-s-xbox-one-and-windows-devices---carbon-black/224736.html
  - refurbished: https://www.gamestop.com/gaming-accessories/controllers/xbox-series-x|s/products/microsoft-xbox-series-x-s-wireless-controller---refurb-color-mix/391919.html
- Charging station: https://www.gamestop.com/gaming-accessories/chargers-cables/playstation-5/products/sony-playstation-5-dualsense-charging-station/11106283.html
- Xbox battery: https://www.gamestop.com/gaming-accessories/controllers/products/microsoft-xbox-series-x-play-and-charge-kit/224742.html
- PULSE: https://www.gamestop.com/gaming-accessories/gaming-headsets/playstation-5/products/sony-pulse-wireless-gaming-headset-for-playstation-5---midnight-black/20038680.html
- PULSE Elite: https://www.gamestop.com/gaming-accessories/gaming-headsets/playstation-5/products/sony-pulse-elite-wireless-gaming-headset-for-playstation-5/402800.html
- Xbox headset: https://www.gamestop.com/gaming-accessories/gaming-headsets/xbox-series-x|s/products/microsoft-xbox-wireless-headset-xbox-series-x-s-xbox-one-and-windows-devices/20016062.html
- Portal (refurbished): https://www.gamestop.com/consoles-hardware/playstation-5/consoles/products/sony-playstation-portal-remote-player-for-playstation-5---gamestop-certified-refurbished/424570.html
- PS5 Pro 2TB: https://www.gamestop.com/consoles-hardware/playstation-5/consoles/products/sony-playstation-5-pro-console-2tb/416577.html
- SN850P: https://www.gamestop.com/pc-gaming/pc-components/memory/products/sandisk-wd_black-2tb-sn850p-ssd-game-drive-with-heatsink-for-playstation-5/20036443.html
- Recon 70: https://www.gamestop.com/gaming-accessories/gaming-headsets/playstation-5/products/turtle-beach-recon-70-wired-gaming-headset-for-playstation-5---white/422394.html

**Amazon product pages (direct, no tag):**
- https://www.amazon.com/dp/B0FY6Y9WZT, /dp/B0FY6VF3Q5 (DualSense)
- /dp/B0DSQQ1P8D (DualSense Edge)
- /dp/B0F1J1JTKP (Xbox controller)
- /dp/B08FC6Y4VG (Sony charging station)
- /dp/B08DFB4889 (Xbox battery)
- /dp/B0HNMCHPBB (PULSE)
- /dp/B0DH689JGY (Xbox headset)
- /dp/B0CJT5DJ16 (Portal)
- /dp/B0DGY63Z2H (PS5 Pro)
- /dp/B0C47ZX1WB (SN850P)
- /dp/B0H8YDQQKW (C50)

**Amazon program (search summary; affiliate-program.amazon.com not reachable):**
- fee table: https://affiliate-program.amazon.com/help/node/topic/GRXPHT8U84RAYDXZ
- 24-hour / cart rule: https://affiliate-program.amazon.com/help/node/topic/G9SMD8TQHFJ7728F

**Rakuten (search summary):**
- sub-ID `u1` (Rakuten help attachment, third-party docs): https://pubhelp.rakutenadvertising.com/hc/en-us/article_attachments/22236363033357
- impact.com migration: see rakuten-advertisers.md (same folder)

**Repo data:**
- content/learn/web-daily.json (traffic)
- rights/licensing-requests.json (baseline pages)
- site/affiliates.json, site/gear-advisor.json, content/affiliate.json
- affiliate-link-verification.md (Nov 30 Amazon checks)
