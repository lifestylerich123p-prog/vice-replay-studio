# High-intent guide refresh: Amazon-relevant angles folded into existing pages (2026-11-30)

Monetization specialist, for the main chat. Owner goal (Nov 30): Amazon Associates is the top revenue priority; earn
legitimate qualifying sales by improving the existing high-intent guides, not with new or thin pages. Website feature
freeze until Dec 7: text, sections, FAQ, product picks and sources only. $0 spent. Nothing committed, pushed or
published: the site was rebuilt locally into `../vicereplay-site` for the checks (28 built files changed, uncommitted).

## 0. Demand: why these pages

Search Console via Windsor, read-only (`content/learn/searchconsole-2026-11-30.json`, 28 days, last day Nov 28, partial):

| Page | Clicks | Impressions | Avg position | Query evidence |
|---|---|---|---|---|
| /guides/gta-6-ps5-pro-worth-it/ | 1 | 194 | 11.5 | Nov 26 pull: "is ps5 pro worth it for gta 6" 26 impr (pos 8.3), "is the ps5 pro worth it for gta 6" 9, "gta 6 ps5 pro" 9, "ps5 pro worth it for gta 6" 5, "ps5 pro fps gta 6" 4, "gta 6 fps on ps5 pro" 3 |
| /guides/gta-6-gift-guide/ | 1 | 117 | 11.2 | "gta6 gifts", "gta vi gift(s)", "how to gift someone gta6" (docs/GIFT-GUIDE-REFRESH.md) |
| storage pages (EN/ES) | 0 | under 5 each | - | autocomplete only (`search-demand-2026-11-30.md`): "gta 6 xbox" (EN score 30, ES 27), "gta 6 how many gb" 28 |

No autocomplete row for "headset", "audífonos", "SSD", "expansion card" or "under $50" (EN or ES). So the headset,
budget and "worth buying" angles have **no measured demand of their own**: they went into the two pages that do have
impressions (PS5 Pro, gift guide) as sections/FAQ, not into new pages.

Affiliate performance (clicks, ordered, shipped, returned, earnings by tracking ID): **unavailable** (no Associates
Central export imported). Nothing here estimates revenue.

## 1. What was read, and how

`curl -sL --max-time 25 -A "Mozilla/5.0"` (plus `--compressed` for amazon.com, whose pages arrive gzipped), Nov 30
23:51-23:59 UTC. No tag on any request, no clicks recorded, no Amazon search pages requested.

| Host | Result | Used for |
|---|---|---|
| www.playstation.com | **direct**: M.2 SSD guide, USB extended storage, PS5 Pro, PS5 (consoles), GTA VI features page, DualSense, PULSE wireless headset, model-number page | every PS5 rule below |
| www.playstation.com disc-drive accessory URL | 404 (wrong URL guess) | nothing; disc-drive facts come from the PS5 consoles page footnote instead |
| www.xbox.com | **direct**: Series X and Series S consoles/specs, accessories hub, Xbox Wireless Headset, Xbox Stereo Headset, Xbox Wireless Controller | Xbox storage sizes, card/USB support, headsets |
| support.xbox.com | loads (200) but only a 1 KB app shell; article text comes from content.support.xboxlive.com | **not readable here** (one try) |
| www.samsung.com | **direct**: 990 PRO w/ Heatsink 2 TB and 1 TB product pages ("PS5 Compatible") | Samsung compatibility |
| www.westerndigital.com | redirects to www.sandisk.com, **blocked by the proxy** (one try, not retried) | nothing: SN850P compatibility rests on the Amazon listing's "Officially Licensed ... for PS5" + Sony's rules |
| www.amazon.com /dp/ | 11 product pages loaded; first try on 2 of them got Amazon's "continue shopping" interstitial and loaded on the single retry | product checks in section 3 |

## 2. Per angle

### A. Best compatible PS5 storage upgrades
- **Search question**: "best SSD for GTA 6 PS5", "gta 6 how many gb", "how to make room for GTA 6".
- **Pages that now answer it**: /guides/gta-6-best-ssd/ + /es/guias/mejor-ssd-gta-6/ (main), /guides/gta-6-storage/ +
  /es/guias/espacio-gta-6/ (free fixes first, then the upgrade), PS5 Pro pages (section "Keeping your PS5?").
- **Official facts used (playstation.com, direct, Nov 30)**: "PCI-Express Gen4x4 supported M.2 NVMe SSD (Key M)",
  Socket 3; "250 GB - 8 TB"; 2230/2242/2260/2280/22110; size including heatsink "Width: up to 25 mm", "Thickness: up to
  11.25 mm (up to 8.0 mm from above the board, up to 2.45 mm from below the board)"; "5,500MB/s or faster is
  recommended"; "M.2 SATA SSDs aren't supported"; "Do not use an M.2 SSD without a heat-dissipation mechanism"; built-in
  heatsink: "we recommend against adding any additional heatsinks"; "the PS5 console does not support HMB"; SIE "cannot
  guarantee that all M.2 SSD devices meeting the described specifications will work". Model groups CFI-1000 and
  CFI-2000/7000; the page's embedded video is titled "Add an M.2 SSD to a PS5 (CFI-2000 "Slim" and CFI-7000 "Pro" model
  groups)". GTA VI page: "clearing a minimum of 212GB of storage space on your PlayStation 5" (so the pages no longer say
  "reportedly about 210 GB" for PS5). USB page: "PlayStation 5 games can't be played directly from USB extended
  storage", PS4 games can; "SuperSpeed USB 5 Gbps or later", "250 GB minimum, 8 TB maximum", no hub, one drive at a time.
- **Products**: kept WD_BLACK SN850P 2 TB `/dp/B0C47ZX1WB` (exact model WDBBYV0020BNC-WRSN, "Officially Licensed ...
  for PS5", heatsink). **Availability caveat**: at 23:55 UTC it had **no featured offer** ("See All Buying Options",
  Amazon "high price" note); earlier the same day it was In Stock sold by Amazon.com. Kept as the licensed pick; re-check
  within 72 h. **Added** Samsung 990 PRO with Heatsink 1 TB `/dp/B0BHJGV9WR` (MZ-V9P1T0CW): in stock, shipped and sold
  by Amazon.com (23:58 UTC); samsung.com says "PS5 Compatible"; PCIe 4.0 NVMe M.2 2280 with heatsink matches Sony's rules.
  Gives a 1 TB size and a second brand with an Amazon.com offer.
- **Rejected**: Samsung 990 PRO 2 TB `/dp/B0BHJJ9Y77` (no heatsink: Sony requires one; not a plug-in pick as sold);
  Samsung 990 PRO w/ Heatsink 2 TB `/dp/B0BHJDY57J` (featured offer from a third-party seller at check time);
  SN850P 1 TB `/dp/B0C48B3RGL` (exact model, but no featured offer at check time: nothing gained over the 2 TB);
  the "External USB drive (to park games)" search on /guides/gta-6-storage/ (bot check, never verifiable: **removed**;
  the page now states Sony's USB rules instead); unbranded "optimized for PS5" drives seen in Amazon's related items
  (no maker compatibility statement read).
- **Removed text**: "Black Friday tip" section on /guides/gta-6-best-ssd/ ("Storage is one of the most discounted
  things on Black Friday ... compare prices then"): a sale claim that expired with Cyber Monday. Desc no longer says
  "Black Friday 2026 tips".

### B. Xbox storage expansion options
- **Search question**: "gta 6 xbox" (size), "will GTA 6 fit on Series S", "Xbox expansion card for GTA 6".
- **Pages**: /guides/gta-6-xbox-storage-size/ + /es/guias/gta-6-xbox-almacenamiento/; short pointers on the PS5 SSD
  pages and the gift guide.
- **Official facts (xbox.com, direct, Nov 30)**: Series X internal 1 TB (Carbon Black, Digital Edition) or 2 TB
  (Galaxy Black Special Edition); Series S 512 GB or 1 TB, all-digital ("Disc-based games are not compatible");
  "Support for Storage Expansion Cards for Xbox Series X|S which match internal storage performance (sold separately)"
  ("available in various sizes"); "Support for USB 3.1 external HDD"; FAQ: "products with the Designed for XBOX badge
  are supported by XBOX". The line "USB stores but can't play Series X|S-optimized games" still rests on the Xbox Wire
  primer + Seagate FAQ already cited on the page (support.xbox.com **not readable here**; news.xbox.com not re-read).
- **Products**: kept SanDisk Optimus GX C50 2 TB `/dp/B0H8YDQQKW` ("Officially licensed for Xbox Series X|S"; shipped
  and sold by Amazon.com, add to cart, delivery dates, 23:55 UTC).
- **Rejected**: Seagate Storage Expansion Card 512 GB `/dp/B09BJYFJ6G` ("Currently unavailable", 23:59 UTC); a
  lower-capacity official card could not be found by product page alone (Amazon searches cause bot checks, so no search);
  adapters/enclosures in Amazon's related items ("Expansion Card Adapter ... M.2 2230 NVMe to CFexpress B",
  "External Hard Drive Box For Xbox Series X/S, Storage Expansion Card", an unbranded "Storage Expansion Card ... With
  1TB NVMe SSD"): not the card Xbox lists, so the pages now tell readers to skip them; Seagate 5 TB Game Drive for Xbox
  (USB HDD, archive only): relevant as a "park games" drive but not opened; not needed for the GTA 6 question.

### C. PS5 vs PS5 Pro purchase comparison
- **Search question**: "is ps5 pro worth it for gta 6" (the page's top query).
- **Pages**: /guides/gta-6-ps5-pro-worth-it/ + /es/guias/ps5-pro-gta-6-vale-la-pena/: new "PS5 vs PS5 Pro for GTA 6:
  side by side" table (existing table style), new "Keeping your PS5?" section, 4 new FAQs each. The first lines still
  answer the question ("best place to play, but no 60 FPS").
- **Official facts (playstation.com, direct)**: PS5 Pro "2TB of storage" (footnote: part reserved for system software);
  PSSR "super sharp image clarity on your 4K TV"; PS5 Pro FAQ: "PS5 Pro uses the DualSense wireless controller", "fully
  compatible with audio devices in the same way that your PS5 console is"; PS5 consoles page: "PS5 console - 1TB",
  "PS5 Digital Edition - 825GB"; GTA VI page: "PS5 Pro Enhanced", "improved clarity through PlayStation Spectral Super
  Resolution (PSSR) and ray-traced shadows. Compatible display required". 30 FPS and the 1440p/near-4K figures stay
  attributed to Rockstar and Digital Foundry as reported (unchanged sources). No hardware was tested by us.
- **Products**: the PS5 Pro link was an Amazon **search** (`/s?k=PS5+Pro`, bot check twice, never verifiable): **replaced**
  by the exact listing `/dp/B0DGY63Z2H` "PlayStation 5 Pro Console" (2 TB SSD in box; "Disc Drive for PS5 Consoles not
  included"). **Availability: no featured offer at 23:56 UTC** (other sellers only), so the link text says "check who
  sells it and the price before you buy". Re-check within 72 h; if it stays without a featured offer for a week,
  consider dropping the console link (the page's value is the verdict, not the console sale).
- Also fixed: the Spanish FAQ said GTA 6 is "unos 210 GB según los datos de la PlayStation Store" (210 GB is the Xbox
  Store figure): now "PlayStation pide liberar al menos 212 GB". Malformed `/dp/...&tag=` links in the JSON cleaned
  (the builder already repaired them, so readers never saw a broken link).
- **Rejected**: a "disc drive" product link (the boxed GTA 6 is a code, so it isn't a GTA 6 purchase; Sony's footnote
  scopes its drive to the Digital Edition CFI-2000/2100 groups and doesn't mention the Pro, so we make no Pro disc-drive
  claim); a PS5 Pro + GTA VI bundle (seen only as Amazon variation names, not opened).

### D. Affordable gaming headsets
- **Search question**: none measured; folded into the gift guide (117 impr) and the PS5 Pro "Keeping your PS5?" list.
- **Official facts (direct)**: DualSense page: "connecting a headset to the 3.5mm jack"; Xbox Stereo Headset page:
  "Connect directly to the XBOX Wireless Controller through the 3.5mm audio jack, no batteries required", "For use with
  XBOX Series X|S, XBOX One, and Windows 10/11 devices with a 3.5mm jack"; Xbox Wireless Headset: "compatible with XBOX
  Series X|S, XBOX One, Windows PCs, and mobile devices with Bluetooth"; PULSE wireless headset: "on your PS5®, PC, or
  Mac® desktop setup", PlayStation Link + Bluetooth; Sony's GTA VI page names the "PlayStation Pulse wireless headset".
- **Products**: kept PULSE `/dp/B0HNMCHPBB` and Xbox Wireless Headset `/dp/B0DH689JGY` (both In Stock, shipped and sold
  by Amazon.com, 23:56 UTC), now also linked in context in the gift guide's headset section. The lower-cost route is
  described as "a wired headset with a 3.5 mm plug into the controller", with Microsoft's Xbox Stereo Headset linked to
  **xbox.com (not an affiliate link)**.
- **Rejected**: an Amazon link for the Xbox Stereo Headset (no ASIN found on product pages; finding it needs an Amazon
  search = bot check); third-party budget wired headsets (no product page checked; no maker compatibility read); the
  mixed "gaming headset PS5 Xbox" search (still on the /gear/ advisor from earlier; not added anywhere new).

### E. Budget accessories ("under $50")
- **Not used as written.** Reasons: (1) Amazon's rule and ours: no prices typed by us; a price ceiling such as
  "under $50" is a price claim that goes stale the moment Amazon's price moves, and we can't show Amazon's live price
  without the Product Advertising API; (2) the honest, durable version of the idea is a compatibility route that costs
  less by nature, not a number. So the pages say "lower-cost route" / "la opción más económica" for the wired-headset
  route and "smaller (1 TB)" for storage, and "Amazon shows the current price" next to every product line.
- "Stopgap without tools: a USB drive" (best-ssd/mejor-ssd) covers the low-cost storage angle with Sony's rules and no
  product link.

### F. "Worth buying vs unnecessary" for GTA 6
- **Pages**: PS5 Pro EN/ES "Keeping your PS5? What's worth buying (and what isn't)"; gift guide "What not to buy"
  (two new rows).
- Worth it **if** the problem exists: storage when the drive is full (212 GB, Sony), a headset for late play.
- Not needed: a 120 Hz screen just for GTA 6 (30 FPS target, as reported from Rockstar), a disc drive (the boxed copy is a
  download code: Amazon listings "no disc is included"; Rockstar sells "Code in Box"), a special controller (Sony's GTA VI
  page: DualSense haptics and adaptive triggers), Xbox adapter kits that hold a separate M.2 SSD (not the card Xbox lists).

## 3. Amazon product checks (Nov 30, UTC)

| ASIN | Exact title (short) | Compatibility source | Availability at check | Decision |
|---|---|---|---|---|
| B0C47ZX1WB | WD_BLACK 2TB SN850P ... Officially Licensed ... PS5 ... heatsink | listing + Sony rules (WD/SanDisk site blocked) | 23:55 no featured offer | keep, re-check 72 h |
| B0C48B3RGL | WD_BLACK 1TB SN850P ... PS5 | same | 23:57 no featured offer | not added |
| B0BHJGV9WR | Samsung SSD 990 PRO with Heatsink 1TB | samsung.com "PS5 Compatible" | 23:58 in stock, Amazon.com | **added** |
| B0BHJDY57J | Samsung 990 PRO w/ Heatsink 2TB | samsung.com "PS5 Compatible" | 23:58 third-party featured seller | not added |
| B0BHJJ9Y77 | Samsung 990 PRO 2TB (no heatsink) | Sony requires a heatsink | 23:58 in stock | rejected |
| B0H8YDQQKW | SanDisk Optimus GX C50 2TB Storage Expansion Card for Xbox | listing "Officially licensed" + xbox.com | 23:55 Amazon.com, add to cart | keep |
| B09BJYFJ6G | Seagate Storage Expansion Card 512 GB | listing | 23:59 Currently unavailable | not added |
| B0DGY63Z2H | PlayStation 5 Pro Console | listing + playstation.com | 23:56 no featured offer | **added** (replaces search) |
| B0HNMCHPBB | PlayStation PULSE Wireless Headset | playstation.com | 23:56 In Stock, Amazon.com | keep |
| B0DH689JGY | XBOX Wireless Gaming Headset | xbox.com | 23:56 In Stock, Amazon.com | keep |
| B0H6K49W6Y | GTA VI Xbox Series X\|S (Code in Box) | listing | 23:57 In Stock, Amazon.com | keep |
| B0H6K928WL | GTA VI PS5 (Code in Box) | listing (US/Canada PS account) | 23:57 in stock, featured offer from a third-party seller | keep (link unchanged; note for re-check) |

All recorded in `content/learn/affiliate-link-status.json`; compatibility lines for the new products in
`content/affiliate.json` `compat` ("storage" extended, new "console").

## 4. Changes per page (all `modified` 2026-11-30; these pages' content changed today)

| Page | Changes |
|---|---|
| /guides/gta-6-ps5-pro-worth-it/ | desc; lede note; PS5 vs PS5 Pro table; "Who should upgrade": exact PS5 Pro listing, 4K-TV caveat; "Keeping your PS5?" worth/not-needed list (SN850P 2 TB, Samsung 1 TB, PULSE); storage FAQ uses Sony's 212 GB; +4 FAQs; +7 sources |
| /es/guias/ps5-pro-gta-6-vale-la-pena/ | same in Latin American Spanish; wrong "210 GB según PlayStation Store" fixed; stale "publicadas esta semana" dropped |
| /guides/gta-6-gift-guide/ | storage: the three exact drives in context; headset: PS5/Xbox picks + wired 3.5 mm route (Xbox Stereo Headset on xbox.com, not affiliate); "What not to buy": Xbox adapter kits, disc drive; +1 FAQ; +6 sources |
| /guides/gta-6-best-ssd/ + /es/guias/mejor-ssd-gta-6/ | 212 GB from Sony (no "reportedly 210"); full Sony rules (size/heatsink/HMB/SATA/model groups); 1 TB vs 2 TB with exact drives; new USB stopgap section; Designed for Xbox; Black Friday section removed (EN); FAQ rewritten (+2 each); sources now official (GTABoom/Forbes/Tom's Hardware dropped because their claims are now sourced to Sony) |
| /guides/gta-6-xbox-storage-size/ + /es/guias/gta-6-xbox-almacenamiento/ | 1 TB Series S and 2 TB Series X; Xbox spec-sheet quote; buying checklist (Designed for Xbox / officially licensed) + "skip adapter kits"; availability line; +2 FAQs (boxed copy on Series S, which card); +2 sources |
| /guides/gta-6-storage/ + /es/guias/espacio-gta-6/ (tools/site_guides.py) | meta date and `modified` 2026-11-30; PS4/Xbox One play-from-USB tip; Sony USB rules; PS5 heatsink is required (was "recommends"); Designed for Xbox; links to the SSD/Xbox guides; unverifiable USB-drive search removed; +1 FAQ each; official sources added |
| /es/equipo/ (ES_GEAR products) | + Samsung 990 PRO w/ Heatsink 1 TB, + "Control inalámbrico de Xbox" (search, verified relevant earlier today); sitemap lastmod 2026-11-22 -> 2026-11-30 |
| ES_GEAR translation pairs | the two current STORAGE labels were showing **in English** on every Spanish storage box; now Spanish. Side effect: also fixes /es/guias/ofertas-gta-6/ and /es/guias/guia-lanzamiento-gta-6/ (labels only; their `modified` dates left alone) |

Not changed: English /gear/ (its product buttons are hand-written HTML in the site repo, not built from GEAR); GEAR and
STORAGE tables (they feed other pages); titles; card images; the map, tracker and any What If Arena file.

## 5. Problems found outside this scope (for the main chat)

| Priority | Problem | Where | Fix |
|---|---|---|---|
| P1 | /gear/ still has the Xbox card search that surfaces unofficial adapters (status file: "incompatible") and the unverifiable PS5 SSD search | vicereplay-site `gear/index.html` (hand-written) | text-only swap to `/dp/B0H8YDQQKW` and `/dp/B0C47ZX1WB` |
| P1 | /guides/gta-6-black-friday/ desc: "checked November 20: the PS5 DualSense and the Pulse Elite headset are on sale"; it is shown in the auto "Related guides" box on the PS5 Pro page and the gift guide (pre-existing) | site/guides/gta-6-black-friday.json `desc` | neutral desc (no sale claim) or archive the page |
| P2 | SN850P 2 TB and PS5 Pro listings had no featured offer at 23:55 UTC | affiliate-link-status.json | re-check Dec 2-3; if still none, swap the PS5 storage pick to the in-stock Samsung 1 TB in STORAGE |
| P2 | GTA VI PS5 listing's featured offer came from a third-party seller at check time | /dp/B0H6K928WL | re-check; no change needed while the listing is the right product |
| P3 | Spanish pages' source list heading is "Sources" (English) | `sources()` in tools/site_guides.py (code: after the freeze) | Spanish heading |
| P3 | /es/equipo/ lede says the buttons "buscan en Amazon.com"; most now open exact listings | tools/site_guides.py `page("es/equipo/"...)` | one-line text fix |

## 6. Proposals that would need a new page (owner decision, after the licensing hold)

None is recommended now: no angle has its own measured demand, and new affiliate pages are on hold
(rights/licensing-requests.json). If Search Console later shows impressions for these, the candidates would be:
1. "Best headset for GTA 6 on PS5 and Xbox" (EN only; console-matched, wired vs wireless, maker compatibility only).
   Trigger: 50+ impressions/28 d on headset queries landing on the gift guide or PS5 Pro page.
2. "PS5 Pro vs PS5 for GTA 6" as its own page: **don't**: it would cannibalize the PS5 Pro page (position 11.5);
   the comparison now lives there.

## 7. Validation (Dec 1 00:0x UTC)

- `python tools/site_guides.py`: built, exit 0 ("ok 48").
- `python -m studio.sitecheck`: **0 problems**, 23 warnings (all pre-existing: /e/* meta descriptions, long titles of other
  pages, uncommitted site checkout = this build).
- `python -m studio.site_stale`: 0 stale phrases, 0 freshness warnings.
- `pytest tests/test_sitecheck.py tests/test_site_stale.py tests/test_gear_advisor.py tests/test_phase6.py
  tests/test_public_counts.py tests/test_sitelinks.py tests/test_revenue.py`: 60 passed (`tests/test_affiliate*.py`
  doesn't exist). Full suite with paid keys blanked: 540 passed. The full run rewrote `database/vice.db` (00:12 UTC);
  left as is, not restored (other chats commit in this checkout).
- Rule audit of the 10 edited built pages: every amazon.com link tagged `vicereplay-20` and `rel` sponsored; disclosure
  before the first Amazon link on all 10; no typed prices (`affiliate.PRICE`), no "we tested"; `affiliate.placement(...)`
  with topic = title + description passes all nine on the PS5 Pro (EN/ES), gift guide and /es/equipo/ (the Spanish PS5
  Pro page failed relevance/compat before this change). Only Amazon searches left on edited pages: the DualSense and Xbox
  controller searches in the gift guide's shared gear box and on /es/equipo/.
- Built side effects: "Related guides" cards on other pages pick up the new descriptions (automatic word match).

## 8. Next

| Step | Who | When |
|---|---|---|
| Review the diff, commit, `python -m studio.release site` | main chat | now |
| Re-check B0C47ZX1WB, B0DGY63Z2H, B0H6K928WL featured offers | us | Dec 2-3 |
| PS5 Pro page position/CTR after the refresh (same 28-day window, no causal claim) | 1 PM report | Dec 7 |
| Export Associates Central report (clicks/ordered/shipped/returned/earnings by tracking ID) | owner | any time; until then performance is "unavailable" |
