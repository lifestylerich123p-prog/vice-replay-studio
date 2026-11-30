# Amazon affiliate link verification (2026-11-30)

Monetization specialist, for the main chat. Read-only: nothing in `site/`, `tools/`, config or the built site was
changed; nothing committed or published; no purchases, sign-ups or new arrangements. Data: `affiliate-link-verification.json`.

## How it was checked

- `curl -sL --max-time 30 -A "Mozilla/5.0"`, **never with `tag=`** (no affiliate click records). 40 requests to
  www.amazon.com, 4-20 s apart; 7 to www.playstation.com, 4 to www.xbox.com, 2 to support.xbox.com. 19:22-19:35 UTC.
- Amazon answered **18 of 30 search requests with a bot-check page** (interstitial proof-of-work). Logged as blocked,
  retried at most once, never solved or bypassed. All 9 product pages and the Prime page loaded normally.
- Availability is a snapshot. Prices, ratings, ranks and "only N left" text were seen but are not recorded for use.
- Clicks / ordered / shipped / returned / earnings: **unavailable** (no Associates Central export). Nothing estimated.

## Inventory

22 unique Amazon URLs, 131 placements, 26 pages (24 with affiliate links + 2 privacy pages). 2 `/dp/` product links,
17 searches, 3 others (`/tryprimefree`, `/deals`, Amazon privacy notice). Every affiliate link has `rel` with `sponsored`; no
shorteners or `/v/` redirects to Amazon.

## Per link

| # | Link (placements) | Pages | Verified | Seen | Recommendation |
|---|---|---|---|---|---|
| 1 | `/dp/B0H6K928WL` (12) | /, /links/, /gear/, gift guide, launch checklist, physical edition, ultimate edition, vs-gta-5, black-friday, /es/equipo/, /es/guias/precio-gta-6/ | **yes** | "Grand Theft Auto VI - PlayStation 5 (Code in Box)", In Stock, ships/sold by Amazon.com. Listing: code only, no disc; PS account **US or Canada**; **non-returnable**; "a single-player experience" | **keep** |
| 2 | `/dp/B0H6K49W6Y` (10) | same minus / and /links/ | **yes** | "Grand Theft Auto VI - Xbox Series X\|S (Code in Box)", In Stock, Amazon.com; code only; non-returnable; no region line | **keep** |
| 3 | `s?k=PS5 compatible 2TB NVMe SSD with heatsink` (25) | 18 pages EN+ES | **blocked** (2 tries) | - | **replace** with `/dp/B0C47ZX1WB` on the gift guide + storage/launch guides; a search may stay on the /gear/ advisor next to Sony's rules (P1) |
| 4 | `/tryprimefree` (22) | every gear box | **yes** | "Start your free 30-day trial" | keep; change "fast delivery on all of the above" to "on eligible items" (P3) |
| 5 | `s?k=Xbox Series X S storage expansion card 2TB` (16) | 16 pages EN+ES | **blocked** (2 tries) | sibling query (#9) shows unofficial adapters | **replace** with `/dp/B0H8YDQQKW` (P1) |
| 6 | `s?k=gaming headset PS5 Xbox` (8) | /gear/, /es/equipo/, best-settings, black-friday, deals, gift guide | yes (retry) | sponsored Turtle Beach at the top; PS5-only and Xbox variants mixed | gift guide: **replace** with 2 console-matched links (#accessories 3 + 5); /gear/ may keep it with the "check your console" line (P2) |
| 7 | `s?k=PS5 DualSense controller` (6) | /gear/, /es/equipo/, best-settings, black-friday, deals, gift guide | yes | official DualSense 1st, Edge 2nd, then accessories | keep (see accessories 1 before switching to `/dp/`) |
| 8 | `s?k=PS5 DualSense wireless controller` (5) | /, /links/, /gear/, /es/equipo/, black-friday | yes (retry) | official DualSense first; third-party lookalikes from #4 | keep; merge with #7 into one query (P3) |
| 9 | `s?k=Xbox Series X S storage expansion card` (4) | /gear/, /es/equipo/, xbox-storage-size, /es/guias/gta-6-xbox-almacenamiento/ | yes (retry) | 1 SanDisk C50 2TB, 2 unbranded "card with 1TB NVMe", **3-5 M.2 2230 enclosures / CFexpress adapters**, 6-8 USB drives; Seagate only at #11 | **replace** with `/dp/B0H8YDQQKW`: the results contradict our own "only the official card plays Series X\|S games" (P1) |
| 10 | `s?k=PlayStation Pulse Elite wireless headset` (3) | /, /links/, black-friday | yes (retry) | **no new Pulse Elite in the first 16 results** (Pulse Explore earbuds 1st, PULSE Wireless Headset 2nd); only refurbished/renewed Pulse Elite seen | **remove as outdated**; replace with `/dp/B0HNMCHPBB` (source: `tools/site_guides.py` DEALS, `content/affiliate.json` sets.deals) (P1) |
| 11 | `s?k=external hard drive USB 3 for Xbox Series X` (2) | /gear/, /es/equipo/ | **blocked** (2 tries) | - | keep pending (P3) |
| 12 | `s?k=external SSD USB 3.2 for PS5` (2) | /gear/, /es/equipo/ | yes (retry) | Lexar ES3, Samsung T7/T9, SanDisk Extreme, Buffalo: all USB 3.2 | keep (fits Sony's USB rule; label already says store-not-play) |
| 13 | `s?k=Xbox Wireless Controller` (2) | /gear/, /es/equipo/ | yes | Microsoft controllers 1-6 | keep |
| 14 | `s?k=Xbox Series X storage expansion card` (2) | best-ssd, /es/guias/mejor-ssd-gta-6/ | **blocked** (1 try, budget) | - | **replace** with `/dp/B0H8YDQQKW` (same intent as #9) (P1) |
| 15 | `s?k=PS5 compatible NVMe SSD with heatsink` (2) | /gear/, /es/equipo/ | **blocked** (1 try) | - | keep on advisor or switch to `/dp/B0C47ZX1WB` (P3) |
| 16 | `s?k=PS5 Pro` (2) | ps5-pro-worth-it, /es/guias/ps5-pro-gta-6-vale-la-pena/ | **blocked** (2 tries) | - | keep pending; re-check next session (P3) |
| 17 | Amazon privacy notice (2) | /privacy/, /es/privacidad/ | not fetched (untagged, not affiliate) | - | keep |
| 18 | `/deals` (2) | /, /links/ | not fetched (budget) | label "Amazon's full Black Friday sale" | **remove from Dec 1**: the sale label expires with Cyber Monday (today), and a store-wide deals page isn't a GTA 6 product (relevance rule). /links/ heading "Black Friday deals on Amazon" goes too (P1) |
| 19 | `s?k=external hard drive for PS5 Xbox 2TB` (1) | gta-6-storage | **blocked** (1 try) | - | keep pending; label "to park games" matches Sony (P3) |
| 20 | `s?k=capture card PS5 1080p` (1) | /gear/ | yes | 8 HDMI-USB capture cards, mostly unbranded | keep on /gear/ only; not a gift-guide item (P3) |
| 21 | `s?k=capture card 4K60 PS5` (1) | /es/equipo/ | yes | similar | align EN/ES queries (P3) |
| 22 | `s?k=GTA 6 DualSense controller` (1, label "Check stock") | black-friday | yes (retry) | #2 is **"G. T. A. 6 Custom PS-5 Controller Wireless for Play-Station 5 Console"** (third party) | **remove**: it implies an official GTA 6 controller and surfaces an unofficial one; use the plain DualSense link (P1) |

## Maker compatibility (direct reads today)

- **PS5 M.2** ([playstation.com](https://www.playstation.com/en-us/support/hardware/ps5-install-m2-ssd/)): "PCI-Express
  Gen4x4 supported M.2 NVMe SSD (Key M)", "250 GB - 8 TB", form factor 2230-22110, width up to 25 mm, thickness up to
  11.25 mm, "5,500MB/s or faster is recommended", "Do not use an M.2 SSD without a heat-dissipation mechanism", no M.2 SATA.
- **PS5 USB** ([playstation.com](https://www.playstation.com/en-us/support/hardware/ps5-extended-storage/)): "PlayStation 5
  games can't be played directly from USB extended storage"; "SuperSpeed USB 5 Gbps or later"; 250 GB-8 TB; no hub.
- **GTA VI on PS5** ([playstation.com/GTAVIfeatures](https://www.playstation.com/GTAVIfeatures/)): "clearing a minimum of
  212GB of storage space on your PlayStation 5"; "Remote Play supported"; "PS5 and PS Portal cloud streaming supported only
  with Premium subscription"; "PS5 Pro Enhanced"; names "DualSense Edge wireless controller, PlayStation Pulse wireless
  headset, Pulse Elevate Wireless speakers". **New: Sony states 212 GB directly**, so PS5 storage pages can drop "reportedly".
- **DualSense** ([playstation.com](https://www.playstation.com/en-us/accessories/dualsense-wireless-controller/)): "The
  innovative new controller for PS5"; also PC/Mac/iOS/Android via USB-C or Bluetooth.
- **Xbox Wireless Controller** ([xbox.com](https://www.xbox.com/en-US/accessories/controllers/xbox-wireless-controller)):
  "Quickly pair with, play on, and switch between devices including Xbox Series X|S, Xbox One, Windows PC, Android, and iOS".
- **Xbox Wireless Headset** ([xbox.com](https://www.xbox.com/en-US/accessories/headsets/xbox-wireless-headset)): "compatible
  with Xbox Series X|S, Xbox One, Windows PCs, and mobile devices with Bluetooth".
- **Xbox storage** ([xbox.com Series X](https://www.xbox.com/en-US/consoles/xbox-series-x)): "Support for Storage Expansion
  Cards for Xbox Series X|S which match internal storage performance (sold separately). Support for USB 3.1 external HDD".
- **Not read**: support.xbox.com storage article (the page is a script app; its text loads from
  content.support.xboxlive.com, not an approved host). The "USB stores but can't play Series X|S games" line on our Xbox
  pages still rests on earlier search summaries / Xbox Wire.

## Official accessories (max 8) with Amazon check

| # | Product | Official compatibility | Amazon ASIN / title seen | Availability | Use |
|---|---|---|---|---|---|
| 1 | DualSense (Sony) | PS5 (+PC/Mac/mobile) | B0FY6X2XXY "PlayStation DualSense Wireless Controller - for PS5, PC, MAC & Mobile" | In Stock, but featured offer **"Sold by Amazon Resale"** | don't link this ASIN; keep the search, or pick a colour ASIN with a new Amazon.com offer (B0FY6Y9WZT / B0FY6VF3Q5 seen in search, not opened) |
| 2 | Xbox Wireless Controller (Microsoft) | Series X\|S, Xbox One, PC, iOS, Android | **B0F1J1JTKP** "XBOX Wireless Gaming Controller + USB-C Cable \| Carbon Black" (EP2-29943) | In Stock, Amazon.com | add (gift guide has no Xbox controller) |
| 3 | PlayStation PULSE Wireless Headset (Sony) | PS5, PC, Mac (PS Link) + Bluetooth ([page](https://www.playstation.com/en-us/accessories/pulse-wireless-headset/)) | **B0HNMCHPBB** "PlayStation PULSE Wireless Headset" | In Stock, Amazon.com | PS5 headset pick; replaces Pulse Elite |
| 4 | PULSE Elite (Sony) | PS5, PC, Mac via included PS Link adapter; Portal | not found new (first 16 results) | - | outdated for our links |
| 5 | Xbox Wireless Headset (Microsoft) | Series X\|S, Xbox One, Windows, Bluetooth mobile | **B0DH689JGY** "XBOX Wireless Gaming Headset \| Carbon Black" (TLL-00020) | In Stock, Amazon.com | Xbox headset pick |
| 6 | WD_BLACK SN850P 2TB for PS5 | Listing: "Officially licensed M.2 SSD for PlayStation 5"; M.2 2280, PCIe Gen4, up to 7,300MB/s, PS5 heatsink: meets every Sony rule | **B0C47ZX1WB** (WDBBYV0020BNC-WRSN) | In Stock, ships/sold by Amazon.com | PS5 storage pick |
| 7 | SanDisk Optimus GX C50 2TB (Xbox card) | Listing: "Officially licensed for Xbox Series X\|S"; Xbox: expansion cards match internal SSD | **B0H8YDQQKW** (SDCEOGN-2T00-GNAGX) | In Stock, ships/sold by Amazon.com | Xbox storage pick |
| 8 | PlayStation Portal (Sony) | needs a PS5 + PS account, Wi-Fi 5 Mbps min (15 recommended); GTA VI: "Remote Play supported" | **B0CJT5DJ16** "PlayStation 5 Portal Remote Player" | In Stock, Amazon.com | optional gift for PS5 owners, requirements stated |

Maker pages for #6/#7 (sandisk.com) aren't approved hosts: compatibility rests on the listing's "officially licensed" text
plus the console makers' rules above. Seagate's Xbox card was only seen at 512 GB (B09BJYFJ6G, not opened).

## Recommended gift-guide changes (main chat; `/guides/gta-6-gift-guide/` only, no new page)

Current box: 2 game `/dp/`, PS5 SSD search, Xbox card search, DualSense search, headset search, Prime.

1. **Game**: keep both `/dp/`. Add the buyer facts the listings state: code in box, no disc; **non-returnable**; PS5 code
   needs a PlayStation account registered to the US or Canada (Amazon PS5 listing). Don't add a region claim for Xbox.
2. **Storage**: PS5 -> `/dp/B0C47ZX1WB` ("WD_BLACK SN850P 2TB for PS5, officially licensed", compat: Sony M.2 page);
   Xbox -> `/dp/B0H8YDQQKW` ("SanDisk Optimus GX C50 2TB Storage Expansion Card", compat: xbox.com Series X page). Cite
   Sony's "minimum of 212GB" for PS5.
3. **Controllers**: keep the DualSense search (or a verified new-offer ASIN); **add** Xbox `/dp/B0F1J1JTKP`.
4. **Headsets**: replace the mixed search with PS5 `/dp/B0HNMCHPBB` and Xbox `/dp/B0DH689JGY`, each labelled with its console.
5. **Optional**: PlayStation Portal `/dp/B0CJT5DJ16` for PS5 owners ("needs your PS5 on Wi-Fi"; GTA VI Remote Play per Sony).
6. Before adding links: `content/affiliate.json` `compat` needs lines for the new products (placement rule 5); run
   `python -m studio.affiliate status` + `affiliate.placement(...)`; check the page's imagery against the licensing hold
   (content/legal.md, case by case). Labels without prices, ratings or "only N left".

Spanish labels when the same `/dp/` links reach Spanish pages (Amazon EE. UU.): "SSD WD_BLACK SN850P de 2 TB (licencia
oficial para PS5)", "Tarjeta de expansión SanDisk Optimus GX C50 de 2 TB (Xbox Series X|S)", "Control inalámbrico de Xbox",
"Audífonos inalámbricos PlayStation PULSE (PS5)", "Audífonos inalámbricos Xbox".

## Site-wide fixes found (main chat)

| Priority | Fix | Where |
|---|---|---|
| P1 | Remove `/deals` "Black Friday sale" + /links/ heading from Dec 1 | `tools/site_guides.py` DEALS, `deals_html` |
| P1 | Replace the Pulse Elite search with `/dp/B0HNMCHPBB` | DEALS + `content/affiliate.json` sets.deals |
| P1 | Remove the "GTA 6 DualSense controller" search | `site/guides/gta-6-black-friday.json` |
| P1 | Xbox card searches (#5, #9, #14) -> `/dp/B0H8YDQQKW` | affiliate.json sets.storage, ES_GEAR, gear-advisor, guide JSONs |
| P2 | PS5 SSD search on guides -> `/dp/B0C47ZX1WB` | same |
| P2 | Typed list prices on pages with Amazon links ($79.99/$99.99; "about $300 at Best Buy", an ended deal) | gta-6-deals, black-friday, launch-checklist, physical-edition, ultimate-edition, vs-gta-5, /es/guias/ofertas-gta-6/, /es/guias/precio-gta-6/ |
| P3 | "we earn" -> "I earn" in the /links/ deals box; Prime sub-label | `deals_html`, DEALS |
| P3 | Re-check blocked searches #11, #15, #16, #19 next session | - |

## Spanish parity

- 8 Spanish pages carry Amazon links (/es/equipo/ + 7 guides). **Labels are Spanish on all 8**, and on all 8 the standard
  sentence "Como afiliado de Amazon, gano una comisión por las compras que cumplen los requisitos (As an Amazon Associate I
  earn from qualifying purchases)" comes before the first Amazon link.
- `/es/guias/ofertas-gta-6/` (and `/es/acerca/`, no links) also has a non-standard line, "como Asociado de Amazon ganamos
  con las compras que califican": replace with the standard sentence.
- The outdated links (Pulse Elite, GTA 6 DualSense, /deals) are English-only. The storage searches being replaced appear
  on 7 Spanish pages. Capture-card queries differ (ES 4K60 vs EN 1080p).

## Owner

Nothing needed for these fixes. Optional: open the 4 blocked searches (#11, #15, #16, #19) once in a browser, and export an
Associates Central report (clicks/ordered/shipped/earnings by tracking ID) so performance can be measured, never estimated.
