# Merchant comparison for the gear pages (Dec 1, 2026)

Monetization specialist, for the main chat. This is a public decision table: commission rates and contract terms are
never written here ("commission terms: private record"). Products are picked for customer value first: availability,
compatibility, returns and warranty, and seller reliability. Commission never decides a pick.

**Scope today:** research and verification only. No page, JSON or builder file was changed; nothing was committed or
published. Cost $0.

## How it was checked

- **Amazon:** amazon.com `/dp/` pages, Dec 1 01:30-01:33 UTC, `curl -A "Mozilla/5.0" --compressed`, no tag (no clicks
  recorded), about 6 s apart. 13 product pages loaded; there were no bot checks.
  - Two untagged searches were used only to find an ASIN. They are not links.
  - "Amazon.com" below means the featured offer was shipped and sold by Amazon.com with Add to Cart.
- **Maker pages read directly on Dec 1:**
  - playstation.com: accessories hub, DualSense, DualSense Edge.
  - xbox.com: Xbox Wireless Controller.
- **Razer facts** come from `content/research/2026-11-30/razer-recommendations.md` (razer.com read directly Dec 1
  00:22-00:37 UTC).
- **Not readable:** direct.playstation.com was unreachable earlier and was not retried.
- **Snapshot only:** availability changes. Prices were not recorded (no typed prices). Nothing here was tested by us.

## Decision table

| Product (edition) | Chosen merchant | Why (availability Dec 1 UTC; compatibility source) | Commission eligibility (words only) |
|---|---|---|---|
| PS5 M.2 SSD: Samsung 990 PRO with Heatsink 1 TB (`/dp/B0BHJGV9WR`) | **Amazon** | Amazon.com, "Only 12 left" (01:32). samsung.com says "PS5 Compatible". PCIe 4.0 NVMe M.2 2280 with heatsink meets Sony's M.2 rules. Free refund/replacement window shown. | qualifying purchase under Amazon's terms; commission terms: private record |
| PS5 M.2 SSD: WD_BLACK SN850P 2 TB (`/dp/B0C47ZX1WB`) | **Amazon, but hold new placements** | **No featured offer** ("See All Buying Options") at 01:32. This is the second check without one (also Nov 30 23:55); it was Amazon.com-sold Nov 30 19:2x. The model is licensed for PS5 (listing). Existing links: see "For the main chat". | same; commission terms: private record |
| Xbox Storage Expansion Card: SanDisk Optimus GX C50 2 TB (`/dp/B0H8YDQQKW`) | **Amazon** | Amazon.com, Add to Cart (01:32). The listing says "Officially licensed for Xbox Series X\|S"; xbox.com supports Storage Expansion Cards. | same; commission terms: private record |
| DualSense wireless controller, Midnight Black (`/dp/B0FY6Y9WZT`) | **Amazon** | Amazon.com, in stock, refund window to Jan 31, 2027 (01:30). Made by Sony for PS5. **Avoid the generic `/dp/B0FY6X2XXY`**: its featured offer was "Amazon Resale" (used). | same; commission terms: private record |
| DualSense, refurbished or pre-owned | **GameStop, later** (links OFF: application pending) | Lower-cost spare with a store guarantee (gamestop-strategy.md). No link until GameStop is approved and verified. | not eligible today (application pending) |
| DualSense Edge, Midnight Black (`/dp/B0DSQQ1P8D`) | **Amazon** (optional pick, never "needed for GTA 6") | Amazon.com, in stock (01:30). Sony's Edge page (read Dec 1): remappable buttons, adjustable triggers and stick sensitivity, quick-swap profiles, DualSense features built in. Sony's GTA VI page: the standard DualSense already gets the haptics and adaptive triggers. | same; commission terms: private record |
| **DualSense - Grand Theft Auto VI Limited Edition** (Sony, Black or White) | **None (no affiliate link)**; mention only, pointing to playstation.com | playstation.com (read Dec 1) sells Black and White limited editions "inspired by Grand Theft Auto VI". Amazon White `/dp/B0HHNZFXL5` had **no featured offer** and Amazon's "recently seen better prices" note (01:30). The Black edition's ASIN wasn't found. Amazon search results also show third-party "GTA 6 custom" controllers, which are not Sony's. | n/a |
| Sony DualSense charging station (`/dp/B08FC6Y4VG`) | **Not Amazon.** Razer Quick Charging Stand for PS5 (advisor, Razer US store); GameStop later for Sony's station | Amazon: no featured offer on Nov 30 or Dec 1 (01:31). Razer stand in stock at razer.com, White and Red (Dec 1 00:23). Razer's chargers warranty is 1 year. The lower-cost route needs no stand: "Charge and play via USB Type-C" (Sony). | Razer: SKU eligibility not checked against the Impact ineligible list; commission terms: private record |
| Xbox Wireless Controller + USB-C cable, Carbon Black (`/dp/B0F1J1JTKP`) | **Amazon** | Amazon.com, "Only 12 left" (01:31). xbox.com (Dec 1): Series X, Series S, Xbox One, Windows 10/11, Android, iOS; AA batteries; 3.5 mm headset jack. | same; commission terms: private record |
| Xbox Rechargeable Battery + USB-C cable (`/dp/B08DFB4889`) | **Amazon** | Amazon.com, "Only 17 left" (01:31). Listed on xbox.com's controller page as an accessory. | same; commission terms: private record |
| Razer Wolverine V3 Pro, **White** (`/dp/B0DS6PZL6Z`) | **Amazon** | Amazon.com, in stock (01:31). Razer: Xbox Series X\|S and PC only, wireless via its USB-A dongle. | same; commission terms: private record |
| Razer Wolverine V3 Pro, **Black** | **Razer** (advisor, US store) | Amazon's featured Black offer was refurbished from a third-party seller (Dec 1 00:29). Razer.com had it new in stock with Razer's 1-year controller warranty. | Razer SKU eligibility unchecked; commission terms: private record |
| PlayStation PULSE wireless headset (`/dp/B0HNMCHPBB`) | **Amazon** | Amazon.com, in stock (01:31). Sony lists PS5, PC and Mac. | same; commission terms: private record |
| Xbox Wireless Headset (`/dp/B0DH689JGY`) | **Amazon** | Amazon.com, in stock (01:32). Xbox lists Series X\|S, Xbox One, Windows PCs and Bluetooth phones. | same; commission terms: private record |
| Razer BlackShark V3 Pro for PlayStation, Black | **Razer** (advisor) | Amazon's Amazon.com offer was down to "Only 1 left"; Razer had it in stock (Dec 1 00:24). PlayStation edition: PS5 and PC, not Xbox (Razer spec). Headset warranty 2 years. White edition: Amazon. | Razer SKU eligibility unchecked; commission terms: private record |
| Wired 3.5 mm headset route (Xbox Stereo Headset) | **No merchant**: xbox.com page, not an affiliate link | No ASIN verified without an Amazon search. The value is the route (it plugs into the controller and needs no batteries), not a store. | n/a |
| GTA VI (code in box), PS5 / Xbox | **Amazon only** | Existing links unchanged (Nov 30 checks). No second store for the game. | same; commission terms: private record |
| PS5 Pro console | **None** | No Amazon.com offer (Nov 30). GameStop's new console was excluded in gamestop-strategy.md. | n/a |
| Capture card | **None yet** | Only an Amazon search exists (mostly unbranded results). No model verified on a maker page. | n/a |

GameStop stays **off** everywhere (Rakuten application pending): no GameStop link on any page.

## Demand behind the gear topics (autocomplete, Dec 1)

Raw data: `content/research/2026-12-01/gear-autocomplete-2026-12-01.json` (Google + YouTube suggest, EN + ES). This is
autocomplete only, not search volume.

- **EN, strong:**
  - gta 6 controller: ps5 / xbox / black / white / pre order / unboxing / review / "where to buy" / amazon. This is
    mostly the Sony GTA VI limited edition.
  - best headset for gta 6: on ps5 / xbox / reddit; "best headphones for gta 6 ps5".
  - best controller for gta 6: xbox / ps5.
  - ps5 pro for gta 6: worth it / "or regular ps5" / fps.
  - gta 6 60 fps: ps5 / ps5 pro.
  - dualsense edge gta 6: "is dualsense edge worth it for gta 6".
  - gta 6 accessories: ps5 / xbox / amazon.
  - what do i need for gta 6: ps5 / "what storage do i need for gta 6".
- **ES:**
  - control para gta 6; control para ps5 gta 6; mando para gta 6.
  - gta 6 control ps5: negro / blanco / amazon / precio / mexico.
  - gta 6 accesorios ps5.
  - gta 6 para ps5 o ps5 pro.
  - que necesito para jugar gta 6.
  - **No suggestions** for "audífonos para gta 6" / "mejores audífonos para gta 6".
- **Correction to the Nov 30 notes:** they removed a "GTA 6 DualSense" search because it suggested "an official GTA 6
  controller exists". The search removal stays right, because it surfaced third-party customs. But Sony **does** sell a
  GTA VI limited-edition DualSense (playstation.com, read Dec 1). It is the main reason behind the "gta 6 controller"
  suggestions.

## For the main chat (not done today)

1. **SN850P:** two checks without a featured offer. Consider swapping the advisor `storage` link in
   site/gear-advisor.json and the first `/es/equipo/` box item (ES_GEAR) to the in-stock Samsung 1 TB
   (`/dp/B0BHJGV9WR`). Re-check on Dec 2-3 first if preferred.
2. **Record today's checks** in content/learn/affiliate-link-status.json:
   - verified_active: B0FY6Y9WZT, B0DSQQ1P8D, B0F1J1JTKP, B08DFB4889, B0DS6PZL6Z.
   - removed / never link: B0FY6X2XXY (used offer), B0HHNZFXL5 (no featured offer, Amazon's high-price note),
     B08FC6Y4VG (no Amazon.com offer).
3. **Planned page edits (not applied; after the wrap-up)**, text only and within the freeze:
   - **/gear/:**
     - one "What's worth buying for GTA 6 (and what isn't)" section;
     - replace the "Play and record better" searches with the verified `/dp/` picks above, split into PS5 and Xbox;
     - a 6-question FAQ in the phrasing above;
     - fix "launch-week orders" (Prime) and "GTA 6 is up to 212 GB" (Sony: clear at least 212 GB on PS5).
   - **/es/equipo/** (ES_GEAR block in tools/site_guides.py): the same in Latin American Spanish, plus the lede fix
     ("Los botones buscan en Amazon.com").
   - Razer stays advisor-only. Do not use "official" in copy next to Razer links.
