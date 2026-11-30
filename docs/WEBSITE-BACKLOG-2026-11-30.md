# vicereplay.com: inventory, gap check and ranked backlog (Nov 30, 2026)

Read-only audit and plan. This file is the only change: nothing was edited, committed, pushed, deployed, posted or
spent. Inputs: the docs and data files named in each table, `tools/site_guides.py`, `site/assets/*.js`, the built site
in `/home/user/vicereplay-site`, and free web search for competitors.

Labels: **repo** = read from these repositories today. **search summary** = a search engine's summary of a page we
didn't open. Competitor hosts are still unreachable from this environment (docs/COMPETITORS-2026-11-29.md), so every
competitor fact below is a search summary. Snapshots conflict on counts (for example, GTABase's map is shown at 192,
958 and 6,511 locations), and conflicts are left visible. Visits are arrivals, not people. Autocomplete "scores" rank
popularity and are not search volumes.

## 0. Findings to act on first (repo)

| # | Finding | Evidence | Fix (owner of the fix) |
|---|---|---|---|
| F1 | **The roadmap is stale, and the 5:13 AM helper builds its top "todo" row.** Rows 3 and 5 are done and rows 4, 6 and 7 are partly done, but all are still marked "todo", so the helper could rebuild working features | BreadcrumbList is on 43 guide pages and VideoObject on 6 (`page()`, `video_ld()`). The tracker has per-category %, "what's left" and JSON export/import (`progress_page()`, `vr-progress.js`). Vehicles: 6 records (`vehicle_table()`). Images: the Nov 29 audit counts 148 images, all with width/height and alt, and fonts are self-hosted | Main chat updates the row statuses in docs/WEBSITE-ROADMAP.md, then adds this backlog's top 3 as new rows |
| F2 | **The pin-id test reads the wrong key.** `tests/test_pin_ids.py` collects `p.get("old")`, but the data and the build use `old_ids` (`pin_meta()`, `tests/test_map_pins.py`). The first renamed pin would fail this test even with correct data. Worse, someone could "fix" it by adding `old`, which the build ignores, and players' saved links and progress would break | `tests/test_pin_ids.py` line 14 vs `tools/site_guides.py` `pin_meta()` | One-line test fix. Also keep a single id snapshot: `site/pin-ids.json` and `content/learn/pin-ids-snapshot.json` hold the same 52 ids and are checked by two different tests |
| F3 | **The privacy assessment lists 6 feature counts, but the code sends 11.** Since commit 392a7fa, `uncompleted`, `guide`, `export`, `import` and `route` are also sent (`studio/sitelinks.py` EVENTS, `vr-map.js`). The doc's own rule is "re-assess before adding any new event". The public /privacy/ text is worded generally ("for example") and is still accurate | docs/PRIVACY-FEATURE-COUNTS.md table; `/e/` folders in the built site | Add the 5 events to the assessment table: names only, no ids. Their privacy properties are unchanged |
| F4 | **The search-demand "COVERED" verdict is keyword overlap, not an answer check.** Examples: "gta 6 price" is marked covered by /guides/gta-6-trophies/, and "where is it set" by /guides/gta-6-best-settings/. 13 rows in the Spanish list are "covered" by English pages, including the top Spanish query "gta 6 cuando sale" (score 47) | content/learn/search-demand-2026-11-30.md | `studio/search_demand.py`: count a page only if it's in the same language and its title/H1 matches. Until then, treat COVERED as unverified |
| F5 | **The tracker isn't in the site menu.** The top nav is News / Map / Guides / Gear / YouTube in both languages. /progress/ is reachable only from the map, home, /links/ and the typed /track path | `page()` menu strings | Backlog #5 |
| F6 | **The chapter selector offers 1-7 with no source for the chapter count.** No guide or claim in the repo states how many chapters there are. The highest chapter in our data is 5 | `progress_page()`: `range(1, 8)` | Source the count (a claims ledger entry), or offer only the chapters our data uses plus "later" |

## 1. Inventory (what exists today)

| Area | What exists (repo) | Gaps |
|---|---|---|
| Architecture | Static site. `tools/site_guides.py` (1,985 lines) builds `/home/user/vicereplay-site` from `site/*.json` + `site/guides/*.json` (56 JSON guides: 33 EN, 23 ES) plus guides written inline in the script. JS: `vr-map.js` 20.7 KB, `vr-progress.js` 14.5 KB, `gear-advisor.js` 3.9 KB, Leaflet 1.9.4 self-hosted. No server, no database | Some guides live inline in the script and others in JSON, so there are two content paths |
| Pages | sitemap.xml has 83 URLs (51 EN, 32 ES); sitemap-es.xml has the 32 ES URLs (28 guides + /es/, equipo, acerca, progreso). The built site holds 267 index.html files: those pages, 167 `/v/` redirects (noindex) and 12 `/e/` counters (disallowed in robots) | 15 EN guides have no ES pair: 7 are player guides (best-settings, characters, map-size, radio-stations, trophies, ultimate-edition, vs-gta-5), 3 are commercial (black-friday, gift-guide, physical-edition) and 5 are archive/news. One ES page has no EN twin: precio-gta-6 |
| Interactive map | Rockstar's official Leonida map: 970 tiles, 7.7 MB. 52 pins in 6 categories: 40 spots to find (each in 2+ guides) and 12 place names printed on the map. Search covers names, aliases (33 pins) and region. Category filters, hide found, saved only, chapter filter, "nearest unfound", a 5-spot straight-line route (labelled "not road directions"), Today's spot, permanent `#id` share links, our public video per spot (`site/pin-videos.json`), a guide link (`PIN_GUIDES`: 3 entries), an evidence label per spot (official / reported by 2+ guides / unconfirmed; first-hand only with a test record), fullscreen, collapsible legend on phones. EN and ES | Coverage: 40 trackable spots vs hundreds to thousands at competitors. Pin `src` holds source names only (no URL, no date). Chapter is read by regex from the English text (10 pins). No spoiler field. No personal notes. No district filter |
| Progress tracker ("My Vice", working name; no public branding until the owner checks the name) | /progress/ + /es/progreso/ share the map's storage: `vr-map-found`, `vr-map-saved`, `vr-map-chapter`, plus `vr-track-vehicles`. Shows: chapter, found count and %, per-category % and what's left, next spots for your chapter, saved spots, 6 vehicles with "owned" toggles, completion table (map spots + vehicles only; says it isn't the game's 100%), share (numbers only), JSON backup and import (merges, never deletes; old ids map to current ids), keep-screen-on (Wake Lock), cross-tab refresh, a 3-step how-to | Browser-only: no cross-device sync. No reminder to back up. No storage-persistence request. Not in the nav. Collectibles, activities, missions and trophies are listed as "not tracked yet" |
| Mobile (Nov 29 audit) | No horizontal scroll on iPhone 13, Pixel 7 or desktop. Lighthouse mobile 96-100 on 5 key pages, LCP under 2.5 s (lab). Phone popup covers ~25% of the screen. axe-core 0 violations. Tracker controls ≥ 44 px | Map: overlapping pins below 24 px at the zoomed-out view (accepted). Nav wraps and has no Progress or Search entry |
| Hosting / deploy | GitHub Pages, custom domain (CNAME), `.nojekyll`. Pushed only by `python -m studio.release site` (sync → full tests → studio.guard scan → artifact checks → push) plus git hooks. GitHub Actions: `site-uptime.yml` (every 15 min) and `site-daily.yml`. content/learn/monitor.json (Nov 30 12:27 UTC): 13 pages HTTP 200, 0 problems; SSL and domain days "unavailable" from that runner (name resolution / proxy) | No HSTS/CSP (Pages can't set headers). "Enforce HTTPS" unconfirmed (OWNER-TODO 7g). SSL expiry not yet measured |
| Analytics | Cloudflare Web Analytics (cookieless). content/learn/web-daily.json, exact ET days Nov 21-29: 250 page views, 171 visits. Most landings: / 61, /links/ 20, black-friday 10, contact 9, map guide 9 (32 page views). /progress/ 8 page views, /es/progreso/ 6. All Spanish pages: 22 page views, 11 landings. Feature counts live since Nov 29 ~5:55 PM ET (no event rows yet in the stored days). "Don't count my visits" switch on /privacy/ | Unique and returning visitors unavailable by design. Tracker use is not yet measurable. F3 |
| Search visibility | Search Console (28 days to Nov 27): 608 impressions, 26 clicks, 16 pages with impressions, **0 Spanish**. Top: ps5-pro-worth-it 194 impressions / 1 click / position 11.5; home 112 / 18; gift guide 111 / 1; unlock-time 82 / 0; characters 53 / 0 / 7.9. Canonicals, reciprocal hreflang, IndexNow and FAQPage all in place | Spanish indexing unknown (URL inspection is owner-only). F4 |
| Affiliate | `site/affiliates.json`: Amazon enabled (site only, disclosure first, enforced). Razer off (promo terms unverified), Newegg on hold, SteelSeries closed. Associates snapshot (Nov 29): 40 clicks, 1 ordered, 0 shipped, $0.00 | Licensing hold: no new affiliate pages and no links next to the map. **An ES pair of an affiliate guide would be a new affiliate page** |
| Asset provenance | Map tiles from Rockstar's official poster. Official screenshots on cards. AI backgrounds for banners on pages with affiliate links (`rights: ai-backgrounds`). `rights/registry.json`, `rights/provenance.json`, `rights/licensing-requests.json` (Take-Two request sent Nov 29; follow-up check Dec 17) | No NEW commercial use of the map, screenshots or artwork until a written answer |
| Security / privacy | No accounts or cookies. Progress never leaves the browser. youtube-nocookie embeds, self-hosted fonts and Leaflet. Secrets scan and denylist outside git | No security headers (see Hosting). Privacy and terms pages exist in English only; the ES footer links to them |
| Backup / recovery | Both repos are on GitHub (site: 234 commits; studio: 1,025). The whole site rebuilds from the studio repo | No written rollback runbook (revert vicereplay-site, or rebuild from a studio commit). GitHub is the single host for source and site. Players' progress exists only in their browsers (the JSON backup is their only copy). Duplicate id snapshots (F2) |
| EN/ES consistency | Map, tracker, pins (`en`/`es` per pin), vehicles, cheats and the main hubs are bilingual. Hreflang is reciprocal and enforced by `studio.sitecheck` | 15 EN-only guides; no ES privacy/terms; ES menu has no Progreso (EN menu has no Progress) |

## 2. Owner's roadmap vs what exists

Data column: **ready** = verified data in the repo; **partial** = some records; **none** = building it would mean
inventing gameplay facts.

| Pri | Item | Status | Where / note | Verified data |
|---|---|---|---|---|
| A | Unified player dashboard | EXISTS | /progress/, /es/progreso/ (`progress_page()`, `vr-progress.js`) | ready (pins, vehicles) |
| A | Improved interactive map | EXISTS (coverage PARTIAL) | `interactive_map()`, `vr-map.js`: 40 spots + 12 labels | partial: 6 'verified' map-candidates not yet pinned |
| A | Persistent progress tracking | PARTIAL | localStorage + JSON backup/import; no sync, persistence request or reminder | ready (no game data needed) |
| A | Chapter-based unlock explorer | PARTIAL | chapter select hides later spots and vehicles; no "what unlocks in chapter N" view | partial: 10 pins + 5 vehicles carry a chapter |
| A | Spoiler-safe filtering | PARTIAL | chapter numbers only; editorial no-spoiler rule; no per-record spoiler class | partial (field missing) |
| A | Garage and vehicle budget calculator | MISSING | GameMapa has one (search summary) | **none**: `vehicles.json` deliberately carries no prices |
| A | Unified website search | PARTIAL | card filter on /guides/ and /es/; separate map search (roadmap #1 todo) | ready |
| A | Shareable location links | EXISTS | `#id` per pin, Copy link, `old_ids` resolve, two tests | ready |
| A | Guide and video integration | PARTIAL | video per pin, VideoObject, `PIN_GUIDES` only 3 entries, no "on the map" link from guides | ready |
| A | Mobile-first navigation | PARTIAL | responsive, audited; no Progress/Search in nav | n/a |
| B | Vehicle collection manager | PARTIAL | 6 vehicles with "owned" toggles in the tracker | partial (6 records, 2+ sources each) |
| B | Gameplay session planner | MISSING | Today's spot + nearest unfound are the seeds | ready for a route-style planner; **none** for durations |
| B | Multi-stop collection route planner | PARTIAL | "Route: 5 nearby", straight line | ready |
| B | Trophy / 100% completion assistant | MISSING | tracker says "not tracked yet"; trophies guide has no list | none in repo |
| B | Missable mission warnings | MISSING | sources conflict (section 3) | none |
| B | Store and business finder | PARTIAL | 5 shop + 7 mod-shop pins; shoe/clothing guides EN+ES without a map | partial (clothing-stores and barber-shops candidates: 4 sources each, not pinned) |
| B | Money-making comparison tools | PARTIAL | make-money guide EN/ES (sections, no comparison) | partial (payouts vary by source) |
| B | Achievement checklists | MISSING | as trophy assistant | none |
| B | PWA installation | PARTIAL | `site.webmanifest`: start_url "/", one 192 px icon, outdated description; no service worker | n/a |
| B | Offline guides and progress backup | PARTIAL | backup EXISTS (JSON); offline MISSING | n/a |
| C | Radio/music explorer | PARTIAL | radio stations + hosts guide, EN only | partial (stations); none (song lists: RESEARCH_REQUIRED) |
| C | Wildlife database | PARTIAL | 9 'wild' pins, hunting in make-money | partial |
| C | Character explorer | PARTIAL | characters guide (no spoilers) | partial; spoiler + artwork risk |
| C | GTA 6 vs real Miami | PARTIAL | Balsero, Sahara Arena, La Perle and Spanish-name pins; real-Miami video | partial (real-world facts need 2+ outlets: `studio.sources` kind real-world) |
| C | Community discovery submissions | MISSING | contact email only | n/a (moderation needed) |
| C | Moderated corrections | PARTIAL | internal: `content/learn/cut-claims.json`, `site-changes.jsonl`, `studio.sitecheck`; no public log | ready (our own change log) |
| C | Printable planners/trackers | MISSING | none | ready (pins) |

## 3. Competitor scan (feature level, all search summaries)

Builds on docs/COMPETITORS-2026-11-29.md (GTABase, GameMapa, ProgressBar, Leonida Tool, GTA6Maps); that file's
details aren't repeated here. Nothing was copied.

| Site | What players get | Weak or missing |
|---|---|---|
| GTABase (EN + **ES**/DE/IT/PT) | Largest map (snapshots conflict: 192 / 958 / 6,511 locations); free tracking, sync with a free account; VIP tier; vehicle database with compare; achievements list incl. a Spanish page; 100% checklist (one ES snapshot still says "coming soon") | Ads on the free tier; sync needs an account; no route planner; spoiler handling limited to the missions list |
| GTA6Gang | Not found in searches | Not inspected |
| GameMapa | Official poster base layer, many single-purpose trackers, garage spend calculator, playtime calculator | No Spanish; AdSense |
| IGN maps | No GTA 6 map or wiki found (only an archived GTA 5 wiki). A French Dexerto piece reports a Map Genie GTA 6 map, and VidaExtra (ES) embeds a MapGenie-made map | Not inspected |
| PowerPyx | GTA 6 wiki hub: trophy guide and roadmap (55 trophies, ~200 h, 4/10), 100% checklist, collectibles database. Flags one possibly missable trophy (a Chapter 1 meditation); an eGamers roundup says nothing is permanently missable (**conflict**) | No interactive map or tracker found |
| PC Gamer / GamesRadar | Map-charting and car-list articles (largely pre-launch snapshots); location explainers | No interactive tool found |
| "All Things GTA" | No site by that name found. allthings.how (not confirmed to be the same site) explains the in-game Collections page: 18 cards, 89 WAiNK scans, 8 exploration entries | Not inspected |
| GTA Club / GTA Atlas | Neither name found. GTABoss (gtaboss.gg) shows a map and a vehicle database (790+, possibly GTA Online) | Not inspected |
| Leonida Tool | Per-vehicle pages with sources and verification status (Nov 29) | Barely indexed |
| Others surfaced | timesaver.gg: 23 "verified" places in 8 layers, rule "two independent guides", browser save, tied to a paid boosting service (closest to our editorial model). Push Square, VGC, Shacknews, Mobalytics: walkthrough hubs with collectible checklists (works in progress). State of Leonida: community map (~1,600 markers, pre-launch) | Mostly checklists, few tools |
| Spanish-language | GTABase ES (map, money guide, achievements list, 100% checklist); VidaExtra (MapGenie-made interactive map, cheats); LevelUp (cheat list); Red Bull ES/CL (cheats, gameplay); Noping (55 achievements, says 15 hidden); Vandal (pre-launch guide hub promising a full 100% guide after launch); Millenium (guide hub) | **No Spanish route planner, no Spanish no-account tracker with backup, no Spanish evidence labels per spot, no Spanish video-per-spot link** found |

Open ground across competitors: route/session planning; a spoiler class per record; evidence per spot (only GTA6Maps,
GameMapa, Leonida Tool and timesaver show any); our own video per spot; Spanish tools outside GTABase; no-account
cross-device progress (everyone else uses accounts).

**Underserved Spanish searches** (Google/Bing MX autocomplete Nov 30 in search-demand-2026-11-30.md, plus our
YouTube ES phrase checks in content/learn/es-search-phrases.json):
- "gta 6 a cuantos fps ira" (10) and "gta 6 mejoras graficas" (10): no ES settings page (EN best-settings has no ES pair).
- "gta 6 online tendra crossplay" (13): ES online page exists; add a crossplay answer only if sourced.
- "gta 6 mapa interactivo" (25) and "mapa oficial" (18): we have the page, but 0 ES impressions, so this is a ranking problem, not a missing page.
- "gta 6 tienda de zapatos", "tatuajes" and "vender joyas" (YouTube ES phrases): the store finder (backlog #4) should be bilingual.
- "gta 6 g wagon" (10): a vehicle record only if 2+ sources.
- Avoid: "apk", "descargar", "beta", "cyberleek" (scams/leaks) and "como sacar el final bueno" (story spoiler).

## 4. Ranked backlog (top 20)

Rank ≈ usefulness × data readiness × search evidence ÷ (cost × risk). Cost: S = one helper run, M = 2-4 runs,
L = more. Evidence: **SD** = search-demand-2026-11-30.md (autocomplete rank score), **SC** = Search Console Nov 29
pull, **YT** = content/learn/search-terms.json (YouTube searches that reached our videos, Nov 1-29), **ESP** =
es-search-phrases.json, **CF** = web-daily.json. "Return" = expected value for returning visitors (not measurable
yet: no returning-visitor data).

| # | Item | Status | User value | Verified data | Search evidence | Return | Cost | Risk | First step in this codebase |
|---|---|---|---|---|---|---|---|---|---|
| 1 ★ | **Unified site search (EN/ES)**: one box over guides, map spots (names, aliases, regions) and vehicles; results open the guide or `map#id` | PARTIAL | High | ready: `site/guides/*.json`, inline `GUIDES`/`GUIDES_ES`, `site/map-pins.json`, `site/vehicles.json` | roadmap #1; SC queries are specific (ps5 pro, gift); YT "shoe store" ~4.5k views; on-site benefit, not ranking | Med | S-M | Low. Static JSON and no query logging (a new count would need F3's re-assessment) | `tools/site_guides.py`: new `search_index(lang)` after the guide loop writes `js/search-en.json` and `js/search-es.json`; extend `SEARCH_JS` (line ~1223) to lazy-load it and list spot/vehicle hits under the cards; a test that every pin id and every sitemap guide is in the index |
| 2 ★ | **Spanish pairs for player guides with demand**: best-settings, radio-stations, map-size, trophies, characters, plus an ES privacy summary | PARTIAL | High for the ES audience | ready (EN JSONs carry sources), but every fact re-checked before translating | SD-ES gaps "a cuantos fps ira" 10, "mejoras graficas" 10; "gta 6 radio stations" EN 28; SC 0 ES impressions | Low-Med | S per page | Low. **No `gear` key on ES pairs** (best-settings carries `gear`, ultimate-edition carries `game`; a new affiliate page is blocked by the hold). Skip black-friday/gift-guide/physical-edition | New `site/guides/<es-slug>.json` per page (with no `gear`), plus `"pair"` on the EN JSON (e.g. `gta-6-best-settings.json`); ES privacy summary via a new `page("es/privacidad/", ...)`; ES footer link in `page()` |
| 3 ★ | **Guide ↔ map ↔ video links**: every pin that a guide really answers links to it, and every such guide gets "📍 On the map" links | PARTIAL | Med-High | ready: pin `videos`, `site/pin-videos.json`, guide JSONs | internal links / session depth (roadmap #2 rationale); guides are the top SC pages | Med | S | Low (links only, no new facts) | Move `PIN_GUIDES` (`tools/site_guides.py` line 102) into an optional `pages: {en, es}` field per pin in `site/map-pins.json`, read in `interactive_map()`; in the guide loop (lines ~1200-1215) append map links for pins that list the guide; a test in `tests/test_map_pins.py` that every `pages` target exists |
| 4 | **Store & services finder**: shops, mod shops, barbers, tattoo, fences, sell points on one category map with a list, EN/ES | PARTIAL | High | partial: 12 pins ready; `map-candidates.json` clothing-stores (verified, 4 sources, place names) and barber-shops (4 sources) not pinned | YT ~4.5k views from "shoe store" searches; ESP tienda de zapatos / tatuajes / vender joyas | Med | S (map) + M (pins) | Low-Med. Keep these pages affiliate-free (they are today); one hub, not one page per shop; `at` must be a printed label or grid cell | Add a section containing `<!--MAP:shops,mods-->` to `site/guides/gta-6-clothing-stores.json` and `tiendas-de-ropa-gta-6.json` (the mechanism already serves `secretos-gta-6`); then pin the candidates with new ids in `site/pin-ids.json` and the snapshot |
| 5 | **Mobile-first navigation**: Progress/Progreso (and Search after #1) in the menu; optional bottom bar on map and tracker pages | PARTIAL | Med-High | n/a | none | High | S | Low (re-check no overflow at 320 px) | `page()` menu strings in `tools/site_guides.py` (lines ~289-293) |
| 6 | **Progress durability, still no accounts**: storage-persistence request, "last backup" reminder, copy/paste progress code (ids only), cross-tab refresh on the map too | PARTIAL | High for players | ready | none | High | S | Low. All on the device; the code carries spot ids only, and the page says so | `site/assets/vr-progress.js`: `navigator.storage.persist()` after the first mark, a backup reminder after 10 new marks, text code import/export (backup v3); add the `storage` listener to `vr-map.js`; extend `tests/test_progress.py` |
| 7 | **Record hygiene (enabler for 8, 9, 12, 14)**: explicit `chapter`, `spoiler` and `evidence` (URL, checked date, class) on pins; F2 test fix | PARTIAL | Indirect | partial (10 chapters; URLs exist in candidates and claims ledgers) | n/a | n/a | S | Low | Fix `tests/test_pin_ids.py` (`old` → `old_ids`); make `pin_meta()` prefer an explicit `chapter` over the regex; see section 5 |
| 8 | **Map coverage from verified candidates**: fishing, hunting, safehouses/garages, clothing, barbers | PARTIAL | Very high (gap #1 of Nov 29) | partial: 6 `verified` candidates with 4-6 sources | SD "gta 6 map" 36 EN / 32 ES, "mapa interactivo" 25; CF map guide is the most-viewed guide (32 page views) | High | M | Med. 2+ independent guides each; Open GTA 6 Map stays a lead source only; positions as label/grid | `content/learn/map-candidates.json` → new pins in `site/map-pins.json` (a new `activities` category if needed) + `site/pin-ids.json` + snapshot |
| 9 | **Chapter unlock explorer + spoiler-safe toggle** | PARTIAL | High | partial (after #7) | SD "how many chapters" 20 (partly covered) | Med-High | S-M | Med (spoilers): chapter numbers only, no mission names; F6 | `progress_page()`: an "Unlocks by chapter" list from explicit `chapter`; `vr-map.js`: a "hide story-linked spots" toggle reading `spoiler` |
| 10 | **Route & session planner**: pick a start spot, a category and 3/5/8 stops; "tonight's route" on the tracker and in the backup | PARTIAL | Med-High; no competitor has one | ready (pins, chapter, `when` on 2 pins) | none | High | M | Low. Keep "straight line, not roads"; never invent durations | Route code in `site/assets/vr-map.js` (the "nearest unfound" / route block); render the list in `vr-progress.js` |
| 11 | **Public corrections log + "report a problem" per spot** | PARTIAL | Med (trust; ProgressBar has one) | ready: `content/learn/site-changes.jsonl`, `cut-claims.json` | none | Low | S | Low. mailto only, no form, nothing stored | `page("corrections/")` + ES pair built from `site-changes.jsonl` (factual changes only); a mailto link in the map popup with the pin id in the subject. **Owner:** confirm the inbox is read |
| 12 | **Money methods compared** (unlock chapter, risk, sources; numbers only where 2+ agree) | PARTIAL | High | partial (payouts conflict) | SD "how to make money" 30, "money glitch" 22, "bank vault" 15; ES "dinero invertido" 18 (all partly covered) | Low-Med | S-M | Med. Conflicting figures, patches (`studio.patchwatch`), no exploit how-tos | A comparison table section in `site/guides/gta-6-make-money.json` + `como-ganar-dinero-gta-6.json` |
| 13 | **Radio explorer**: ES stations page first; song list only from an official tracklist | PARTIAL | Med | partial (stations/hosts, 4 sources); song list none | SD "radio stations" 28, "radio songs list" 16 GAP, "v rock" 18/20 | Low | S / M | Low-Med. Text only, never audio or embeds (Content ID rule) | ES pair of `site/guides/gta-6-radio-stations.json`; a tracklist topic in `content/learn/research-sources.json` before any song list |
| 14 | **Vehicle collection manager**: more sourced records, filter by category | PARTIAL | Med | partial (6 records) | SD "impound" 18 (covered); ES "g wagon" 10 GAP | Med | M | Med. No stats or prices; maintenance load | `site/vehicles.json` (2+ sources per field, "not reported" kept); a category filter in `vehicle_table()` |
| 15 | **PWA install + offline shell** (map, tracker, visited guides) | PARTIAL | Med (phone companion) | n/a | none | High | M | Med. A stale cache could hide corrections: network-first HTML, versioned cache, tiles cached only as viewed | `write_feeds_404_manifest()` (`tools/site_guides.py` line ~1697): 512 px + maskable icons, scope, shortcuts (Map, Progress), current description; then a minimal `sw.js` |
| 16 | **Personal notes on spots** (local only) | NEW | Med (competitor gap #4) | ready | none | High | S-M | Low. Notes stay on the device, never shared or counted, included in the backup | `vr-map.js` popup "📝 Note" under a new local key; include notes in the `vr-progress.js` backup |
| 17 | **Printable checklist** (by category, ☐ boxes, no map image) | NEW | Low-Med | ready | none | Low | S | Low (print only, never sold) | `@media print` rules in `progress_page()`'s style block |
| 18 | **GTA 6 vs real Miami (ES first)**: one hub, not a page per place | PARTIAL | Med for ES | partial (`miami-*` candidates; real-world facts need 2+ outlets) | SD-ES "gta 6 mapa" 32; Spanish-name places already produced as Shorts | Low | M | Med (real-world claims) | A section in `site/guides/mapa-gta-6.json` with `<!--MAP:places-->` and counterpart lines only where sourced |
| 19 | **Wildlife layer split + hunting spots** | PARTIAL | Med | partial (9 pins; hunting-spots verified) | YT "gta 6 alligator" 56 | Med | M | Low-Med (thin pages: keep it a layer) | Split the `wild` category in `site/map-pins.json` `cats` (animals vs mysteries); pin hunting-spots |
| 20 | **Trophy / 100% / achievement checklist + missable warnings** | NEW | High | **none** in repo | no trophy terms in SD top 60; every big competitor has one | High | M-L | High. Hidden trophies are spoilers; missables conflict across sources; ongoing maintenance | Research only: an official trophy list read directly (playstation.com/xbox.com are official hosts in `studio.sources`; playstation.com is blocked here) into `research-sources.json`. No site change until then |

**Not now:**
- **Garage & vehicle budget calculator**: no sourced prices, so it would invent numbers.
- **Character explorer**: story spoilers, plus official character art under the hold.
- **Community submissions**: needs the owner (moderation inbox, rights to submitted screenshots, privacy text).
- **Account sync**: decision `website-helpful-not-thin` says no registration without a demonstrated need.
- **Ads or a supporter tier**: hold.
- **Per-spot landing pages**: thin-content risk. Only a top-searched spot earns its own guide (the shoe-store model).

### Why the top 3 are "implement now"
1. **Unified search** reuses data that's already verified and bilingual, needs no new facts, accounts or tracking,
   and was the owner's roadmap #1. Visitors arrive with specific questions (SC, YT), and today they must know whether
   the answer is a guide or a map spot.
2. **Spanish pairs** are the cheapest real lever on the 0-impression Spanish side. The EN pages and their sources
   exist; autocomplete shows Spanish settings/fps questions with no Spanish page. The only trap, adding affiliate gear
   to a new page, is avoided by leaving out `gear`.
3. **Guide ↔ map ↔ video links** turn the three things we already have (52 pins, 56+ guides, a video for most pins)
   into one connected companion at S cost, with no new claims. They also move `PIN_GUIDES` into the data where
   section 5 wants it.

Do F2 (the one-line test fix) before any of them: all three touch pins.

### Needs the owner
- **Licensing:** anything that is new commercial use (new affiliate pages, links next to the map, ads, a supporter
  tier, selling printables) waits for Take-Two's written answer.
- **Research hosts:** allowing gtabase.com, playstation.com etc. (OWNER-TODO item 1) would turn "search summary"
  into "page read" for #20 and the competitor scan.
- **Search Console:** submit sitemap-es.xml and run URL inspection for Spanish pages (docs/SEARCH-CONSOLE-STEPS.md).
- **Security:** confirm "Enforce HTTPS" (OWNER-TODO 7g). Security headers would need a Cloudflare proxy (a DNS change).
- **Inbox:** confirm the inbox for corrections (#11). Community submissions need an owner decision.
- **Branding:** check the name before any public "My Vice" branding.

## 5. Knowledge database: extend, don't fork

Today the same facts live in five shapes:

| File | Shape (repo) | Strength | Weakness |
|---|---|---|---|
| `site/map-pins.json` | `id, cat, at, src[names], en{t,d,when}, es{…}, videos, aliases, dx/dy, old_ids, first_hand` | stable ids, bilingual | sources are names only (no URL or date); chapter lives in prose; no spoiler class |
| `site/vehicles.json` | `id, name, category{en,es}, acquisition, chapter, location, registration, tracker, sources[[name,url]], status, checked, videos, pin` | per-field "not reported", URLs, checked date | its own schema; links to pins by a `pin` field |
| Episode `claims` (`studio/sources.py`) | `claim, keywords, evidence[{url,type,published,checked,supports,copies}], confidence, wording, kind` | the strongest evidence rules (independence, inspected vs search summary, first-hand test records) | per video, not per place or vehicle |
| `content/learn/research-sources.json` | `registry[{name,url,class,independence_group,author,published,checked,access,limitations}]`, `topics{…}` | source-level independence and access | not linked from records |
| `content/learn/map-candidates.json` | `key, family, status, claim_status, title_en/es, search, sources["name: url"], place, grid` | pipeline status, search phrases | free-text sources; not the pin id space |

**One record model (an envelope, added to the existing files; no new database):**
```
{ "id": "giant-crab",                       // unchanged; bare id = localStorage key and #link
  "type": "spot|place|vehicle|shop|...",    // pins: derived from cat; vehicles: "vehicle"
  "en": {"t","d","when"}, "es": {...}, "aliases": [...],
  "cat": "wild", "at": "Gullet Marsh", "dx", "dy",          // verified location (label/grid)
  "chapter": 2 | null, "platform_notes": {...} | null,
  "spoiler": "none|chapter|story",
  "related": ["vehicle:grotti-cheetah-95", "guide:gta-6-stolen-cars-guide"],
  "evidence": [{"source": "<research-sources registry name>", "url", "checked": "direct|visual|search-summary",
                "type": "official|first-hand|guide|...", "supports", "date"}],
  "evidence_class": "official|first-hand|cross-checked|search-summary|unconfirmed",   // computed, not typed
  "last_verified": "2026-11-28", "limitations": "approximate area; guides disagree on ...",
  "assets": [{"file", "rights_id"}],        // → rights/registry.json
  "pages": {"en": "/guides/...", "es": "/es/guias/..."}, "videos": [...],
  "old_ids": [...], "history": [{"date", "change"}] }
```

**Migration (each step keeps every published id and passes `tests/test_pin_ids.py` + `tests/test_map_pins.py`):**
1. **Fix and dedupe the id guard:** `old_ids` in `test_pin_ids.py`. Keep one snapshot, or assert that
   `site/pin-ids.json` equals the learn snapshot.
2. **Additive fields on pins:** explicit `chapter` (the 10 regex hits), `spoiler`, `pages` (replaces `PIN_GUIDES`),
   `last_verified`, `limitations`, `evidence[]` (URLs from map-candidates and episode claims). `pin_meta()` prefers the
   explicit fields and falls back to today's behaviour. `src` stays as the display list until every pin has
   `evidence`.
3. **Evidence class from one rulebook:** compute `vs` / `evidence_class` with `studio.sources` (independence,
   inspected vs search summary, first-hand test record) instead of `len(src) >= 2`. Add a test that every
   `evidence.source` exists in the research-sources registry.
4. **Vehicles join the envelope:** `type: "vehicle"`, `pin` → `related: ["pin:<id>"]`, sources → `evidence[]`. Ids
   stay (`vr-track-vehicles` keys by them). Typed references (`pin:`, `vehicle:`, `guide:`, `video:`) are used only
   inside `related`; storage keeps bare ids.
5. **Candidates as records:** map-candidates entries become records with `status: "candidate"` (never rendered).
   Promotion = assign a new stable id, append it to the id snapshot, set `status: "published"`.
6. **One generated read-only index:** `js/kb-<lang>.json`, built by `tools/site_guides.py` for search (#1), the
   tracker and the chapter explorer. Nothing is hand-edited there. Episode `claims` may cite `record: "pin:<id>"` so a
   fact-check that cuts a claim also flags the record (it joins `cut-claims.json` / `studio.sitecheck`).

Never: import other sites' data; fill a field by guessing ("not reported" / `null` stays); change an id.

## Sources used for section 3 (all search summaries; none opened)
GTABase https://www.gtabase.com/es/gta-6/mapa/ , https://www.gtabase.com/es/gta-6/achievements ,
https://www.gtabase.com/es/articulos/gta-6/gta-6-100-guia-de-completacion-interactiva-lista-de-verificacion ·
PowerPyx https://www.powerpyx.com/gta-6-grand-theft-auto-vi/ · eGamers https://egamers.io/?p=130298 ·
KeenGamer https://www.keengamer.com/articles/guides/gta-6-trophy-guide-platinum-roadmap-all-55-trophies/ ·
VidaExtra https://www.vidaextra.com/guias-y-trucos/mapa-interactivo-gta-6-todas-ubicaciones-coches-coleccionables-carreras-armas-para-completar-100 ·
Dexerto FR https://www.dexerto.fr/gta/gta-6-carte-interactive-1664364/ · timesaver.gg https://timesaver.gg/tools/gta-6/map ·
GTABoss https://www.gtaboss.gg/gta-6/map · allthings.how https://allthings.how/?p=360536 ·
PC Gamer https://www.pcgamer.com/games/grand-theft-auto/gta6-map · GamesRadar https://www.gamesradar.com/gta-6-map ·
Push Square https://www.pushsquare.com/guides/gta-6-guide · VGC https://www.videogameschronicle.com/guide/grand-theft-auto-6-complete-walkthrough-hub/ ·
Noping https://noping.com/es/blog/logros-gta-6 · LevelUp https://www.levelup.com/noticias/lista-completa-con-todos-los-cheats-oficiales-de-gta-6-como-desbloquear-e-introducir-los-trucos-para-conseguir-municion-infinita-dinero-y-mucho-mas/ ·
Vandal https://vandal.elespanol.com/guias/guia-grand-theft-auto-vi-trucos-consejos-y-secretos · Millenium https://www.millenium.gg/juegos/juego-90/guias
