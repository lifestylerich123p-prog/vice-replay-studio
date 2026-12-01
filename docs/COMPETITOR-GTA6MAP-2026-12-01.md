# gta6map.io: competitor audit, comparison and map expansion plan (Dec 1, 2026)

Owner Dec 1: "Our objective is not to clone GTA6Map.io. Our objective is to build a more useful, original and trustworthy
GTA 6 resource that connects interactive tools, gameplay guides and social content." Registry entry:
content/learn/competitor-sites.json.

**Access and basis.** gta6map.io is not on this environment's network allowlist (proxy refusal, tested once; reported to
the owner once). Nothing below was read on the site itself: every finding about it is **S** (a search engine's summary of
the site's own pages, possibly from older snapshots). Where S can't answer (performance, accessibility, ads, mobile
layout, credits page contents), the cell says "not measured", never a guess. To read it directly, the owner would add
`gta6map.io` to the environment's allowed domains; that changes nothing else and is optional.

Not the same site as **gta6maps.io** (with an "s"; audited Nov 29 in docs/COMPETITORS-2026-11-29.md), which publicly
states it isn't affiliated with gta6map.io.

## Audit (S unless marked)

| Area | gta6map.io | vicereplay.com (measured, live + code) |
|---|---|---|
| Map architecture | Interactive map on a **community-made base map**; categories open their own map view with a list below | Leaflet (`js/leaflet.js`, licence included) over **Rockstar's official Leonida map** (`tools/map_tiles.py`); `js/vr-map.js`; pins from `site/map-pins.json` |
| Categories / coverage | 8 groups (collectibles, activities, properties, vehicles, weapons, style, food & drink, local places) + robberies (smash & grabs, banks, fences, ATMs, safes, illegal operations); large counts (e.g. bus stops 276-278, flight stunts 242, stunt jumps 130, random events 105, ATMs ~290, clothing 67, safes 59/40, cards 95/299); **counts disagree between its own pages** | 52 pins, 6 categories (places 12, easter eggs 11, wildlife 9, cars 8, mod shops 7, shops 5), every pin 2+ guides or an official map label, labelled |
| Search / filters | Category pages and list view; search not confirmed | Search incl. regions, category filters, chapter filter |
| Collectible tracking | Not confirmed in summaries (no account or progress feature surfaced) | Mark found / hide found, next unfound, nearest unfound, category %, export/import progress, favourites (browser-local, no account) |
| Vehicle database | Per-vehicle pages: where parked, condition, registration cost, stolen sell value, stats "where known"; standout vehicles 85/169 | 6 vehicle records (ownership guide) |
| Individual location pages | Category pages with "Show on map" per location; per-vehicle pages | Map popups + per-spot share links; no separate URL per location |
| Mobile | not measured | Playwright iPhone 13 / Pixel 7 checks Nov 29; touch targets of overlapping pins < 24 px when zoomed out |
| Multilingual | Pages in Spanish (/es/), Polish, Japanese and more; Spanish coverage looks partial (S) | Full EN + ES pairs with hreflang; Spanish map page, Spanish guides |
| SEO | One indexable page per category with count-led titles ("GTA 6 Safe Locations: All 59 on the Map"), region pages | Guide pages + one map page per language; no per-category or per-location landing pages |
| Monetization | Not visible in summaries (no ads, sponsorship or premium tier found) | Amazon (vicereplay.com only) + Razer (gear pages only), disclosures first; no affiliate links next to the official map (licensing hold) |
| Performance / accessibility | not measured | Lighthouse mobile (lab, Nov 29): map page performance 100 EN / 98 ES, accessibility 96; LCP 1.40 s / 2.03 s; axe-core 0 violations |
| Update frequency | Frequent (counts change between daily snapshots, S) | Daily build; pins added only after verification |
| Trust signals | Terms: "unofficial fan project", info "as is", "compiled from public announcements and reputable reporting"; base map credited on a separate "Map credits" page (contents not seen) | Per-pin verification label, sources per pin, public corrections, directly-read source quotes (Dec 1) |

## What they have that we lack (ranked by player value; most need verified data first)
1. **Coverage at scale** in high-intent categories (collectibles, robberies, vehicles, properties). Our constraint is
   verification, not engineering: pins grow only through 2+ directly read sources, an official label or our gameplay.
2. **Category landing pages** (one indexable page per category, EN + ES) generated from our own pin data.
3. **Vehicle database** with where-to-find, registration and sell value (needs verified numbers; values conflict often).
4. **More languages** (they show Polish, Japanese). Not a priority: our audience is EN + Latin American ES.
5. **Robberies hub** (banks, ATMs, safes, fences in one place). We have the jewelry/fence and ATM guides separately.

## What we have that they don't (keep and lead with it)
- Rockstar's official map as the base (accurate geography) vs a community-drawn base map.
- Per-pin verification labels, public corrections, and sources read directly (studio.sourcecheck).
- A video for 41 of 52 spots (our Shorts), "Today's spot", progress export/import, nearest-unfound and routes.
- Full Spanish pairs written natively, not partial translations.

## Legal and IP (owner Dec 1: public availability is not permission)
- Their terms don't grant any reuse of their data; their base map is someone else's work (credited separately). **We copy
  nothing**: no tiles, images, descriptions, code, icons, category data or counts. Their category names are generic game
  terms; we use our own names and our own counts from our own verified pins.
- No scraping or automated crawling of their site (the host isn't reachable from here anyway); one access test, recorded.
- Our base stays Rockstar's official map. Licensing hold (Take-Two request pending): no new commercial use of the map,
  no affiliate links next to it. Category pages built on the map therefore carry **no affiliate links**.
- Allowed inputs: directly read independent guides (facts, not their text), official pages, open data only where its
  licence allows (docs/OPENDATA-2026-11-29.md), and the owner's own gameplay.

## Research leads from their category list
Ranked by our own demand data (topic backlog, search terms, Dec 1 Spanish research): banks/bank limit (64 mentions),
Kenton's treasures (11), garages (6), safe cracking (3), collectible cards (2, Spanish), weapons by chapter (Spanish).
Six leads verified Dec 1 from independent readable sources (content/research/2026-12-01/audit/lead-*.json; 90/90 quotes
re-checked on the fetched pages), queued as `dec1-lead-*` in content/learn/map-candidates.json:
- READY: Kenton's treasure hunt (how it starts, detector, 7 sets; totals conflict, not stated), store safes how-to (codes
  change per robbery; two fixed codes verified; safe count and payouts conflict/absent), garages (8 buyable, via the Real
  Estate app after Daily Driver; prices conflict inside GTABase, re-check first), Moses' vehicle requests + the free
  Moses' Sultan, BuckMe limit basics ($20,000 cash cap; checking limit grows with the story).
- HOLD: collectible cards (we already have gta6-trading-cards; '480' rests on one source family; Dexerto pins 483).
- Spoilers kept out: Chapter 3+ heist prep, ending-linked savings, bank vaults.

## Map expansion plan (reuse what exists; feature freeze until Dec 7)

**Phase 0, now to Dec 7 (freeze: research, data and factual fixes only).**
- Verification pipeline for new pins: lead → 2 independent quotes found on fetched pages (`studio.sourcecheck`) or an
  official label or owner gameplay → pin with `sources` + label. Already in place for videos; extend the same rule to
  `site/map-pins.json` candidates.
- Prepare data only: verified pins for the strongest leads (treasures, garages, collectible cards if verified).
- Factual fixes continue (today: white fox, Ultimate buggy, helicopter, panther pins corrected).

**Phase 1, Dec 8-14: category landing pages + shareable location links.**
- Generate `/map/<category>/` and `/es/mapa/<categoria>/` from `site/map-pins.json` in `tools/site_guides.py` (static,
  no new framework), only for categories with 5+ verified pins; each page: map zoomed to that category, the verified
  list, verification labels, related Shorts, EN↔ES hreflang. No affiliate links (licensing hold).
- Deep links per pin (`/map/#<pin-id>` already resolves to a spot; add a static, indexable summary per pin only where
  the pin has a video or a guide, to avoid thin pages).
- Regression tests: every generated page has its pair, no cut claim, counts equal the pin data, no affiliate link.

**Phase 2, Dec 15-21: coverage + routes.**
- Add verified pins category by category (target: the 3 strongest leads), each with sources and a label.
- Collectible routes: extend the existing "approximate route" to per-category order (nearest-neighbour, deterministic).
- Mobile: larger touch targets for clustered pins at low zoom (the one accessibility gap measured Nov 29).

**Phase 3, Dec 22 onward: gameplay and depth.**
- Owner gameplay clips (footage intake already exists) upgrade pins to "gameplay-verified" with a short clip.
- Vehicle records grow only with verified where-to-find + registration/sell values (conflicts shown, never averaged).
- Personal checklists: per-category progress already exists; add a printable/local checklist view from the same data.

Every phase: incremental deploys through `studio.release site`, rollback = previous commit, tests first. Publishing
schedules unchanged. $0 spend.
