# Razer product recommendations for the gear pages (read Dec 1, 2026 UTC)

Monetization specialist, for the main chat. Research only: nothing in `site/`, `tools/`, config or the built site was
changed, nothing committed or published, no logins, no applications, no links created. **No Razer or Impact tracking
URL was requested** (no fake clicks). Amazon pages were read without any tag. Program terms are not in this file (they
live in the owner's private record); this note holds only public product, store and policy facts.

Scope: Razer goes **only** on the existing gear pages (`/gear/` and `/es/equipo/`, advisor in `site/gear-advisor.json`)
and **only** where it gives a reader real value over the Amazon pick already there (compatibility, warranty,
availability). Amazon stays the first pick wherever it has the exact edition new, in stock and sold by Amazon.com.

## How it was checked

- `curl -sL --max-time 25 -A "Mozilla/5.0"` on www.razer.com (US store), Dec 1 00:22-00:37 UTC (Nov 30, 7:22-7:37 PM
  ET): product pages, shipping guide, returns policy, warranty policy, store list. Stock was read from the page's own
  product data (`stockLevelStatus`) and the schema.org `availability` tag; wording is quoted exactly as rendered
  (badge wording comes from image alt text and is labelled as such).
- 17 www.amazon.com `/dp/` product pages, Dec 1 00:29-00:34 UTC, 4-6 s apart, no tag, no search pages. All loaded; no bot
  check. Each Amazon listing was matched to Razer's part number printed on it.
- Availability is a **snapshot**. Prices were seen but are not recorded (site rule: no typed prices). Nothing here was
  tested by us.

## Store facts that apply to every product

| Topic | What the official page says | Source (read Dec 1) |
|---|---|---|
| US store delivery | The US store's delivery-country list is the US only. Razer's store list has no store delivering to Mexico or Latin America (Spain has its own store). | https://www.razer.com/choose-location (store data on the page) |
| Address limits | "We do not ship to Freight Forwarders, P.O. Boxes, Army Post Office (APO), Fleet Post Office (FPO) and Diplomatic Post Office (DPO) addresses." No state exclusions listed, so Florida street addresses are not excluded by the store. | https://www.razer.com/shipping-guide |
| Returns (Razer.com) | "For eligible products, you have up to 14 calendar days from the date you received your item(s) to initiate a return." Items must have "no visible signs of wear or use"; with the pre-paid label "a return shipping fee will be deducted from your refund amount". | https://www.razer.com/legal/returns-refunds |
| Warranty | "Razer Headsets, Earphones and Earbuds 2 years"; "Razer Controllers and Chargers 1 year"; "Razer Iskur V2 3 years". "This Limited Warranty is only valid in the country where originally purchased." Valid proof of purchase = "A dated sales receipt from an authorized Razer Dealer or Reseller". "Refurbished products not purchased from Razer.com will have a 90 day warranty period." | https://www.razer.com/warranty |
| Product pages | Headset pages: "Get up to 2 years of warranty"; controller and mobile pages: "Get up to 1 year of warranty"; all: "Purchase directly from RazerStore and get 14 days risk-free returns." | each product page below |
| Amazon returns (same night) | Every in-stock Amazon.com offer below showed "FREE refund/replacement until Jan 31, 2027" (holiday window). | each /dp/ page below |
| Authorized resellers | Razer's reseller list (store-finder) loads by script and could not be read, so whether a given Amazon seller is an authorized Razer reseller is **unverified**. | https://www.razer.com/store-finder |

What that means for a reader: Amazon usually wins on return window and often on price at the moment; Razer.com wins when
Amazon has no new, Amazon-sold, in-stock offer of the exact edition, or when Amazon's featured offer is refurbished from
a third-party seller (Razer's warranty for refurbished units not bought from Razer.com is 90 days). Readers outside the
US can't get the US store's delivery, and the warranty is tied to the country of purchase.

## Ranked shortlist

Tier A = add (real availability or warranty advantage today). Tier B = optional second store link, Amazon stays first
(same edition in stock at Amazon). Tier C = don't add now. "SKU eligibility: owner must check the ineligible list"
applies to **every** product below.

| # | Product (edition) | Razer part no. | Tier | Why |
|---|---|---|---|---|
| 1 | Razer Wolverine V3 Pro (Xbox Series X\|S & PC), Black | RZ06-05200100-R3U1 | **A** | Amazon's featured offer on the Black listing was **Refurbished, third-party seller**; Razer.com has it new in stock |
| 2 | Razer Quick Charging Stand for PS5 (DualSense), White / Red | RC21-01900100-R3U1 / RC21-01900300-R3U1 | **A** | Amazon: Black "Temporarily out of stock", White "Usually ships within 7 to 12 days", Red no featured offer; Razer.com in stock |
| 3 | Razer BlackShark V3 Pro for PlayStation and PC, Black | RZ04-05400500-R3UA | **A** | Amazon (sold by Amazon.com) "Only 1 left in stock"; Razer.com in stock |
| 4 | Razer Kaira X for Xbox (2021), White (wired 3.5 mm) | RZ04-03970300-R3U1 | **A** | Amazon White listing "Currently unavailable"; Razer.com in stock; budget wired Xbox option |
| 5 | Razer BlackShark V3 Pro for XBOX and PC, Black / White | RZ04-05400300-R3U1 / RZ04-05400400-R3U1 | B | Razer's spec lists Xbox **and** PS5/PS4 (useful in two-console homes); Amazon has the same edition in stock |
| 6 | Razer BlackShark V3 X HyperSpeed for PlayStation and PC / for XBOX and PC, Black | RZ04-05420400-R3UA / RZ04-05420200-R3U1 | B | lower-cost wireless editions; both in stock at both stores |
| 7 | Razer Universal Quick Charging Stand for Xbox, Aqua Shift | RC21-01750700-R3U1 | B | only colour on the US store; Amazon has the same colour in stock |
| 8 | Razer Wolverine V3 Tournament Edition (wired, Xbox & PC), Black | RZ06-05210100-R3U1 | B | wired Xbox option, in stock at Razer; Amazon listing not checked |
| 9 | Razer Raiju V3 Pro (PS5 & PC), Black | RZ06-05580100-R3UA | C | Amazon.com has the same SKU in stock; Razer's FAQ: no haptic feedback, can't wake the PS5. DualSense stays the pick |
| 10 | Razer Wolverine V4 Pro (Xbox & PC) | RZ06-06060100-R3U1 | C (hold) | page says "compatible with both Xbox and PC" but its platform field reads "PC"; Xbox models not named on the page |
| 11 | Razer BlackShark V2 X (wired 3.5 mm, PC model) | RZ04-03240100-R3U1 | C | Razer's own page contradicts itself on PS5/Xbox; Amazon.com has it in stock |
| 12 | Razer Kishi V3 / V3 Pro; gaming chairs (Iskur V2 X) | - | C | not a GTA 6 console need (see "Not recommended") |

## Per product

### 1. Razer Wolverine V3 Pro (Black): Xbox Series X|S and PC. Tier A

- **Compatibility** (https://www.razer.com/console-controllers/razer-wolverine-v3-pro): "Officially licensed by Xbox,
  play like the world's best on console and PC"; badge alt text "Design for XBOX logo"; FAQ: "the Razer Wolverine V3 Pro
  is a fully wireless controller on Xbox Series X, Xbox Series S and when used with PC. The controller comes with a USB-A
  dongle for wireless connectivity and a 10ft cable". Spec "Platform": "PC & Xbox Series X|S". No PlayStation support.
- **Razer.com US**: Black, White and Esports Green Edition all in stock (Dec 1, 00:22 UTC).
- **Warranty**: controllers 1 year (warranty page; product page "Get up to 1 year of warranty").
- **Amazon**: https://www.amazon.com/dp/B0DN3YJXG2 (part no. RZ06-05200100-R3U1 on the listing): "Only 2 left in
  stock"; featured offer **Condition: Refurbished - Excellent**, ships from Amazon, sold by a third-party seller; no new
  featured offer at 00:29 UTC. White: https://www.amazon.com/dp/B0DS6PZL6Z (RZ06-05200200-R3U1), In Stock, shipper/seller
  Amazon.com.
- **Value**: a reader who wants the Black controller new gets it from Razer.com with the full 1-year warranty instead of
  a refurbished unit (90-day Razer warranty when not bought from Razer.com). For White, Amazon stays first.
- **Placement**: advisor `controller_xbox` (EN `/gear/`, ES `/es/equipo/`), second merchant after the Xbox Wireless
  Controller. EN label: "Razer Wolverine V3 Pro (Xbox Series X|S and PC), Razer US store". ES label: "Razer Wolverine V3
  Pro (Xbox Series X|S y PC), tienda de Razer en EE. UU. (solo envíos dentro de EE. UU.)". Caveat line: needs its USB
  dongle for wireless; not for PlayStation.
- SKU eligibility: owner must check the ineligible list.

### 2. Razer Quick Charging Stand for PS5 (White or Red). Tier A

- **Compatibility** (https://www.razer.com/console-accessories/razer-quick-charging-stand-for-playstation-5): product
  summary "Quick Charging Stand for PS5™ DualSense™ Wireless Controller"; "a design and stable build that perfectly seats
  the PS5™ DualSense™ wireless controller"; "Simply hook up the charging stand to your PS5™ console, PC, or compatible wall
  plugs (sold separately)". **No "officially licensed" wording** on the page; DualSense Edge not mentioned (don't claim
  it).
- **Razer.com US**: White and Red in stock (Dec 1, 00:23 UTC); no other colours in the US store's data.
- **Warranty**: "Razer Controllers and Chargers 1 year" (warranty page).
- **Amazon**: Black https://www.amazon.com/dp/B09KYGQFHV (RC21-01900200-R3U1) "Temporarily out of stock" / "No featured
  offers available"; White https://www.amazon.com/dp/B09KYJ1VWZ (RC21-01900100-R3U1) "Usually ships within 7 to 12
  days", shipper/seller Amazon.com; Red https://www.amazon.com/dp/B09KYF3Z29 (RC21-01900300-R3U1) no featured offer ("See
  All Buying Options"); White https://www.amazon.com/dp/B0CQ8WZS9T (RC21-01900100-R3M1) "Currently unavailable".
- **Value**: availability before the holidays; it pairs with the DualSense pick already in the advisor.
- **Placement**: advisor `controller_ps` as an add-on line under the DualSense (or a small charging line if the main chat
  prefers; no new page). EN: "Razer Quick Charging Stand for PS5 (DualSense), Razer US store". ES: "Base de carga rápida
  Razer para PS5 (DualSense), tienda de Razer en EE. UU. (solo envíos dentro de EE. UU.)". Amazon White can sit next to
  it with its shipping-time caveat.
- SKU eligibility: owner must check the ineligible list.

### 3. Razer BlackShark V3 Pro for PlayStation and PC (Black). Tier A

- **Compatibility** (https://www.razer.com/console-headsets/razer-blackshark-v3-pro-for-playstation): badge alt text
  "playstation official licensed product logo."; spec for this edition: Compatibility "PS5™ | PC, Mac | Smartphones,
  tablets, and handheld gaming devices with Bluetooth audio capability or USB-A port"; Platform "PlayStation"; connection
  "2.4 GHz Wireless / Bluetooth / 3.5 mm". FAQ: "Using the included USB-A to USB-C cable, plug the USB-C side directly into
  the HyperSpeed Wireless Gen-2 dongle. Then, plug the USB-A side directly into your PS5™ console." Page caution: "The
  packed USB-C to 3.5mm audio jack cable is not licensed by Sony Interactive Entertainment LLC. Type-C of the packed USB-C
  to 3.5mm audio jack cable must not be plugged directly into PS5 console/DualSense controller." **No Xbox support** in
  this edition's spec.
- Note: the same page also sells the standard "Razer BlackShark V3 Pro" (RZ04-05400100-R3U1) and the Xbox edition, so a
  store-front link is an easy wrong buy; only a product deep link to this edition is useful.
- **Razer.com US**: Black and White (RZ04-05400600-R3UA) in stock (Dec 1, 00:24 UTC).
- **Warranty**: 2 years (warranty page: headsets).
- **Amazon**: Black https://www.amazon.com/dp/B0FC1R9KRL (RZ04-05400500-R3UA) "Only 1 left in stock", shipper/seller
  Amazon.com; White https://www.amazon.com/dp/B0FC1NMTN5 (RZ04-05400600-R3UA) In Stock, Amazon.com.
- **Value**: availability of the Black edition (Amazon down to its last unit). For White, Amazon stays first.
- **Placement**: advisor `headset` (PS5 / PS5 Pro readers). EN label names the edition "for PlayStation and PC"; ES:
  "Razer BlackShark V3 Pro para PlayStation y PC, tienda de Razer en EE. UU. (solo envíos dentro de EE. UU.)". Next to
  Amazon's PULSE pick, not instead of it. PS5 Pro: say nothing beyond "PS5" (Razer's pages don't mention PS5 Pro).
- SKU eligibility: owner must check the ineligible list.

### 4. Razer Kaira X for Xbox (2021), White (wired 3.5 mm). Tier A

- **Compatibility** (https://www.razer.com/console-headsets/razer-kaira-x-for-xbox): title "Xbox Series X|S Headset -
  Razer Kaira X for Xbox"; summary "Wired Xbox Headset with Crystal-Clear Voice and Audio for Xbox Series X|S"; spec
  Compatibility "Xbox, PC, Mac, Nintendo Switch and Mobile Devices", connection "Direct to Xbox / PC via 3.5mm
  Connection"; "*Xbox One Stereo Adapter may be required, purchased separately". **PlayStation is not listed** (don't
  claim it). No "Designed for Xbox" badge text found on the US page.
- **Razer.com US**: White in stock (Dec 1, 00:26 UTC); it is the only colour in the US store's data.
- **Warranty**: 2 years (headsets; product page "Get up to 2 years of warranty").
- **Amazon**: https://www.amazon.com/dp/B09DHNKWRN (RZ04-03970300-R3U1) "Currently unavailable".
- **Value**: a budget, wired Xbox headset that Amazon can't supply in this edition right now.
- **Placement**: advisor `headset` (Xbox Series X|S readers), after the Xbox Wireless Headset. EN: "Razer Kaira X for
  Xbox (wired), Razer US store"; ES: "Razer Kaira X para Xbox (con cable), tienda de Razer en EE. UU. (solo envíos dentro
  de EE. UU.)".
- Other Kaira models: Kaira Pro for PlayStation and Kaira Pro HyperSpeed return **404** on the US store; the Kaira Pro
  for Xbox page has no buyable product data. Not candidates.
- SKU eligibility: owner must check the ineligible list.

### 5. Razer BlackShark V3 Pro for XBOX and PC. Tier B

- **Compatibility** (https://www.razer.com/console-headsets/razer-blackshark-v3-pro-for-xbox): badge alt text "official
  designed for Xbox"; spec Compatibility "Xbox Series X|S, Xbox One X, Xbox One | PS5™, PS4™ | PC, Mac | Smartphones,
  tablets, and handheld gaming devices with Bluetooth audio capability or USB-A port"; FAQ: "Ensure that the switch on
  your Razer HyperSpeed Wireless Gen-2 dongle is toggled to "XBOX" for use on your XBOX console ... Toggle your dongle to
  "USB" if you would like to connect the headset to PC or PlayStation."
- **Razer.com US**: Black and White in stock (Dec 1, 00:24 UTC). **Warranty**: 2 years.
- **Amazon**: https://www.amazon.com/dp/B0F3QKLDLM (RZ04-05400300-R3U1) In Stock, shipper/seller Amazon.com.
- **Value**: compatibility (one headset for a home with both consoles, per Razer's spec) is real, but Amazon has the same
  edition, so Razer adds no availability advantage. Optional second store link; label must say "switch the dongle to USB
  for PlayStation".
- SKU eligibility: owner must check the ineligible list.

### 6. Razer BlackShark V3 X HyperSpeed (PlayStation edition / Xbox edition). Tier B

- **Compatibility**: PS page https://www.razer.com/console-headsets/razer-blackshark-v3-x-hyperspeed-for-playstation
  (badge alt "playstation official licensed product logo."; "for PlayStation and PC" spec: "PS5™, PS4™ | PC, Mac | ...
  Bluetooth audio capability or USB-C port"; connection "2.4 GHz Wireless / Bluetooth"). Xbox page
  https://www.razer.com/console-headsets/razer-blackshark-v3-x-hyperspeed-for-xbox (badge alt "official designed for
  Xbox"; "for XBOX and PC" spec: "Xbox Series X|S, Xbox One X, Xbox One | PS5™, PS4™ | PC, Mac | ..."; FAQ: "3 modes of
  connectivity; 2.4GHz wireless via the USB Dongle, Bluetooth 5.3 mode, and USB").
- **Razer.com US**: both editions in stock (Dec 1, 00:24 UTC). **Warranty**: 2 years.
- **Amazon**: PS https://www.amazon.com/dp/B0FDPM6DWH (RZ04-05420400-R3UA) and Xbox https://www.amazon.com/dp/B0FDNTH3CV
  (RZ04-05420200-R3U1): both In Stock, shipper/seller Amazon.com.
- **Value**: none over Amazon today. Keep as optional only.
- SKU eligibility: owner must check the ineligible list.

### 7. Razer Universal Quick Charging Stand for Xbox (Aqua Shift). Tier B

- **Compatibility** (https://www.razer.com/console-accessories/razer-universal-quick-charging-stand-for-xbox): badge alt
  "designed for xbox logo"; FAQ: "compatible with 1st-party Microsoft controllers for Xbox One and Xbox Series X|S
  (excluding the Xbox Elite Controller Series 2 controller)"; "incompatible with the Razer Wolverine V2 line of
  controllers". (It doesn't say it fits the Wolverine V3 Pro: don't pair them.)
- **Razer.com US**: Aqua Shift only, in stock (Dec 1, 00:23 UTC). **Warranty**: chargers 1 year.
- **Amazon**: https://www.amazon.com/dp/B0C9L25J5S (RC21-01750700-R3U1) In Stock, shipper/seller Amazon.com. (Velocity
  Green https://www.amazon.com/dp/B0BT1XQ4K3: "Currently unavailable".)
- **Value**: none over Amazon for this colour. Optional, under `controller_xbox`.
- SKU eligibility: owner must check the ineligible list.

### 8. Razer Wolverine V3 Tournament Edition (wired). Tier B

- https://www.razer.com/console-controllers/razer-wolverine-v3-tournament-edition: "Officially licensed by Xbox, perform
  like the pros on Xbox and PC"; badge alt "Design for XBOX logo"; spec Platform "PC & Xbox Series X|S"; Connectivity
  "Wired". Black and White in stock (Dec 1, 00:23 UTC). Warranty 1 year. Amazon listing not checked (no verified /dp/).
- Only worth adding if the main chat wants a wired Xbox option; check Amazon first.
- SKU eligibility: owner must check the ineligible list.

### 9. Razer Raiju V3 Pro (PS5 & PC). Tier C

- https://www.razer.com/console-controllers/razer-raiju-v3-pro-for-ps5: "OFFICIALLY LICENSED FOR PLAYSTATION® 5"; "an
  officially licensed PlayStation™ peripheral compatible with PC"; FAQ: "Does the Raiju V3 Pro have haptic feedback? No."
  and "Can the Raiju V3 Pro wake the PS5 from sleep? No. The PlayStation 5 only allows its DualSense controller to wake
  up the system from sleep." Black, White, Esports Green in stock (Dec 1, 00:23 UTC). Warranty 1 year.
- Amazon https://www.amazon.com/dp/B0FNDGHM92 (RZ06-05580100-R3UA): In Stock, shipper/seller Amazon.com.
- No Razer advantage; the existing advisor label ("look for Raiju V3 Pro for PS5") should either go or carry the two
  FAQ caveats. The Raiju V3 Pro Signature Edition is a limited edition showing "Notify Me" (not buyable).

### 10-11. Hold

- **Wolverine V4 Pro** (https://www.razer.com/console-controllers/razer-wolverine-v4-pro): "Designed for Xbox and
  optimized for PC gaming"; badge alt "DESIGNED FOR XBOX logo"; FAQ: "compatible with both Xbox and PC"; spec Platform
  reads "PC" only. In stock. Hold until a Razer spec or support page names the Xbox consoles.
- **BlackShark V2 X** (https://www.razer.com/gaming-headsets/razer-blackshark-v2-x): body says "PC. Mac. PS5. Xbox.
  Nintendo Switch. Steam Deck. Mobile." and the FAQ says "compatible with PC, Mac, PlayStation, Xbox, Nintendo Switch,
  Steam Deck, and mobile devices using its 3.5 mm audio connection", but the spec table says "PC, Mac, PS4, Xbox One, and
  mobile devices". Contradictory; Amazon https://www.amazon.com/dp/B086PKMZ21 (RZ04-03240100-R3U1) In Stock, Amazon.com.
  No Razer link.

## Not recommended now

- **Kishi V3 / V3 Pro** (https://www.razer.com/mobile-controllers/razer-kishi-v3, .../razer-kishi-v3-pro): phone
  controllers; the page shows a PS Remote Play logo with "third-party hardware and services may be required", and the FAQ
  names Xbox Cloud Gaming, GeForce Now, Razer PC Remote Play and Steam Link. Our own guide says GTA 6 cloud play is on
  Xbox consoles only, and no PlayStation licence wording appears. Not a gear-page fit.
- **Gaming chairs** (Iskur V2 X, https://www.razer.com/gaming-chairs/razer-iskur-v2-x): not console- or GTA 6-specific,
  mixed stock signals on the page (schema says in stock; the fabric variants in the data say out of stock), and the
  advisor has no chair category. Facts if it ever comes up: 3-year limited warranty, free upgrade to 5 years through an
  extended warranty program "exclusive for Razer.com"; chairs have their own return section. Low priority.
- Store-front (home page) links with a "look for ..." label: weak value (the reader must search and can pick the wrong
  edition). Tier A only makes sense with product deep links.

## Spanish pages (/es/equipo/)

- Razer's US store delivers to US addresses only, and no Razer store serves Mexico or Latin America; the warranty is
  valid in the country of purchase. So every Razer line on `/es/equipo/` says "tienda de Razer en EE. UU. (solo envíos
  dentro de EE. UU.)". Location is never inferred from language (owner Nov 29).
- Whether the program pays on Razer's Spain store is unknown; don't link it unless the owner confirms it in Impact.

## Activation checklist (owner, before any Razer link goes live)

1. **SKU eligibility**: check every part number above against the program's ineligible-SKU list in Impact. Any SKU on
   it stays off.
2. **Property and method**: confirm vicereplay.com is an approved media property and that content-website links are an
   allowed promotional method.
3. **Stand-down policy**: read it in full (Impact brand page / contract).
4. **Deep links**: create each product link in Impact's **Create-a-Link** for the exact edition page listed above.
   Never hand-build or edit a tracking URL. The main chat pastes them into `site/affiliates.json` /
   `site/gear-advisor.json`.
5. **Assets**: approved marketing assets only. We use plain text links: no Razer images, logos or badges.
6. **Where**: website only (`/gear/`, `/es/equipo/`). No Razer links on YouTube, Instagram, TikTok, emails or PDFs.
   Licensing hold: no affiliate links next to the Leonida map or official artwork; no new affiliate pages.
7. **Region**: confirm the program's countries cover US buyers (Florida) and which Razer store it pays on.
8. **Copy rules**: disclosure before the links (already in `site/affiliates.json`); no prices, coupons or discount codes,
   no sale or "% off" wording, no "official partner", no "tested by us" ("Tested by us? No" stays).
9. **Re-check on go-live day**: availability at both stores. Tier A rests on Amazon's stock today; if Amazon gets a new,
   Amazon-sold, in-stock offer of the same edition, the reason lapses and the Razer line is re-evaluated. Then every 3
   days like the deal pages.
10. **Measurement**: Razer only from Impact exports (`studio.revenue import-impact`), Amazon only from Associates reports.
    Nothing is estimated.

## Hosts that couldn't be read

- affiliate-program.amazon.com: refused by this environment's proxy (HTTP 403); Amazon fee-table facts are search
  summaries only (kept out of this file).
- www.razer.com/store-finder: loads by script; the authorized-reseller list isn't in the page HTML.
- mysupport.razer.com: not needed (warranty read on www.razer.com/warranty).
- No Amazon bot checks this time (17 product pages, 0 retries).
