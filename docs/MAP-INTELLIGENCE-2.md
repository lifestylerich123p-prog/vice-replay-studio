# GTA 6 Map Intelligence System 2.0 (owner Dec 1, 2026)

Owner: "Our objective is to build a reliable, original and useful GTA 6 intelligence platform, not merely another fan
website." Permanent decision: `map-intelligence-2` (config/decisions.json). Builds on what exists; nothing completed
was rebuilt (Nov 29 open-data work, Dec 1 gta6map.io audit, map page, tracker, sourcecheck, facts registry).

## What already existed (reused, not rebuilt)
| Need | Existing piece |
|---|---|
| Interactive map, EN + ES | Leaflet over Rockstar's official map (`tools/map_tiles.py`, `site/assets/vr-map.js`), pins in `site/map-pins.json` |
| Stable ids, saved progress survives updates | `tests/test_pin_ids.py` + `content/learn/pin-ids-snapshot.json`; `old_ids` kept |
| Completion progress, backup/restore | My Vice dashboard: found/hide found, category %, export/import (browser-local, no account) |
| Nearby uncollected, routes, share links | nearest unfound, approximate route, `#pin-id` links, "Today's spot" |
| Search | guide + spot + region search (EN/ES) |
| Video-linked markers | `site/pin-videos.json` (first PUBLIC video per language, checked live) |
| Direct-read evidence | `studio.sourcecheck` (quotes found on fetched pages), `studio.sources` ledgers, `studio.facts` registry |
| Open data | `studio.opendata` (pinned commit, staging only), docs/OPENDATA-2026-11-29.md |

## New today
- **`studio.locintel`**: the central location registry, rebuilt from pins + research location files + claims ledgers +
  lineage + corrections (no second database) -> `content/learn/location-registry.json`. Statuses are re-computed from
  evidence (quotes re-checked on the cached pages; `verify --apply` stamps sha + date), a helper's status is only a
  ceiling, coordinates and mechanics are judged separately. Every field the owner listed: id, EN/ES names, in-game
  name, category, priority, district/region, coordinate system + precision, status, sources, evidence, independent
  origins, last verified, game mode, platform/version (null until recorded), unlock, character, time-dependent,
  price/reward (verified only), guide, EN/ES video, asset licensing, correction history.
- **Source lineage** (`content/learn/source-lineage.json` + `studio.sources.origin_host`): GameMapa and Open GTA 6 Map
  count as GTABase; State of Leonida as GTADB (excluded: reported leaked material).
- **Incremental research**: `python -m studio.locintel daily` (re-fetch up to 15 unsettled source pages, sha compare,
  changes logged; ONE YouTube search for new guide videos, metadata only) and `weekly` (coverage, stale, verify queue),
  run by the 5:13 AM helper (`.claude/commands/daily-video.md` step 3b). Video leads: `content/research/videos-registry.json`.

## Status classes (owner's definitions)
OFFICIAL_CONFIRMED (Rockstar page or a printed label on the official map) · GAMEPLAY_CONFIRMED (our own complete test
record) · INDEPENDENTLY_CORROBORATED (2+ independent origins, quotes found, district or better) · APPROXIMATE (exists,
only the wider area known) · CONFLICTING · COMMUNITY_REPORTED (one source, or guide names from before the Dec 1 standard)
· OUTDATED · UNVERIFIED. **Reliable = the first three.** Targets 100 -> 250 -> 500 -> 1,000 reliable; approximate is
counted apart; leads never count.

## Results, Dec 1
**Inventory reconciled (registry built from evidence):** 82 locations = 52 published pins + 30 new candidates.
**Reliable 38** (OFFICIAL_CONFIRMED 14 + INDEPENDENTLY_CORROBORATED 24), APPROXIMATE 8, CONFLICTING 1, COMMUNITY_REPORTED
35, OUTDATED 0, UNVERIFIED 0. Next target: 100 reliable.
- **Published pins (52):** 14 official (12 printed map places, Mile Zero/military base, alligators via Rockstar's text),
  11 corroborated by direct reads (7 mod shops, UFO, early helicopter, white fox, Barnacle Beauties), 1 conflicting
  (panther), **26 rest on guide names recorded before the Dec 1 direct-read standard** (11 easter eggs, 6 vehicles,
  5 wildlife, 4 shops): they stay on the map as they are (labels unchanged during the freeze) and are the re-verification
  queue (`python -m studio.locintel queue`). No pin was ever "gameplay-confirmed" (no owner test yet).
- **30 candidates investigated (244/244 quotes found on the pages, re-checked by the main chat):**
  INDEPENDENTLY_CORROBORATED 13 (Electric Fang Tattoo, Blood Sugar Tattoo, Callus Capri, WHS Port Gellhorn, Podium Sports
  Ocean Beach, WHS Little Cuba, Whisler Motorsport, Mitchel Auto Center, 7th Avenue Garage, Wyatt Motors, Starlet Motel,
  Hamlet Pawn, Urca de Cinco Torres) · APPROXIMATE 8 (Layin' Ink, Freedom Tattoo, Crosstown Cutz, Kurt's Barber Shop,
  Two Wheel Fury Motorsport, Lowballers Customs, Vice Auto Customs, albino alligator) · COMMUNITY_REPORTED 9 (Pay 'n'
  Spray Key Lento + Downtown, Vice City Pawn, Grassrivers + Bobcat Key hunting spots, legendary deer, Bobcat Dive Site,
  Mount Kalaga BASE jump, Great Barracuda hotspot) · CONFLICTING 0 · UNVERIFIED 0 · OFFICIAL/GAMEPLAY 0.
- Corrections the review caught: the helpers' "verified" was never trusted (statuses re-computed; three classifier
  rules fixed and tested: "Pay 'n' Spray" isn't a price, counts aren't locations, "exists" isn't "where"); Shacknews
  relays Rockstar's Electric Fang blurb (not independent); two Ocean Beach Podium branches (which one is unstated);
  pawn shops buy duplicate cards, stolen loot goes to fences; garage price conflict likely a BuckMe Gold discount
  (one source, so still no price).
- **Content opportunities** (content/learn/map-candidates.json `dec1-loc-*`, ranked): 1) EN "GTA 6 garage locations"
  (3 corroborated garages, no prices; ES already covered), 2) 11 new map pins + shoe/tattoo/mods/garage category pages
  after the freeze, 3) shipwreck location EN+ES only if studio.opportunities shows the sunken-treasure Short took off,
  4) Hamlet Pawn as the "sell duplicate cards" answer in the cards guide. Already covered (no duplicates made):
  sunken treasure, trading cards, Spanish garages, tattoo/shoe/barber/mod-shop Shorts.
- **Owner gameplay:** one grouped list, Part E (E0 menus 5 min settles every count conflict; E1 south Vice City loop
  settles 6 places; E2 Hamlet 3-4; E3 rides along with Part B in Key Lento).

## Competitor maps (direct = read by us; S = search summary only)
| Map | Access | Operator | Base map | Reuse / licence | Data origin | Notable features |
|---|---|---|---|---|---|---|
| GTABase | direct | GTABase.com (small team) | not stated | all rights reserved; no data licence, no terms page found | own team + user screenshots | 6,864 locations, 116 categories, updated Dec 1, free tracking, accounts, 6 languages, ads + VIP $35.99/yr |
| IGN | direct | IGN Entertainment | not stated | reproduction needs permission | not credited | tracking (free account), heatmaps, notes, checklists, ads |
| gta6map.io | S | not stated | community-drawn | "unofficial fan project", info "as is" | "compiled from gameplay" (S) | per-category landing pages (docs/COMPETITOR-GTA6MAP-2026-12-01.md) |
| GameMapa | S | not stated | Rockstar's official map (EN page) | no licence | ~5,063 markers from GTABase "with the owner's permission" (S) | browser-only tracking |
| MapGenie | S | not stated | not stated | not stated | not stated | a GTA 6 map reportedly exists; nothing else found |
Blocked from this environment (recorded once in content/learn/research-access.json, never retried): mapgenie.io,
gamemapa.com, gta6map.io, gtaafterdark.com, sixintelhq.com, gta6maps.io, thegta6map.com, vicecityhispano.com,
map.stateofleonida.net, gta6.guide, vicepulse.org, fbritoferreira.github.io, gtadb.org. Registry:
content/learn/competitor-sites.json. We copy nothing: no tiles, markers, descriptions, counts, icons or code.

## Category counts (current, Dec 1; no count is the in-game total)
| Category | GTABase (direct) | IGN (direct) | gta6map.io (S) | Open GTA 6 Map a1eda8d | Why they differ |
|---|---|---|---|---|---|
| Footwear stores | 17 | 17 | 17 | 17 | agree (17 shoe stores: we verified 4 branches today) |
| Stunt jumps | 130 | 130 | 130 | 130 | agree; don't mix with "397 stunts" (all stunt types) |
| Bus stops | 287 | 287 | 278 (its own subpage: 276) | 276 | two clusters 276-278 vs 287; cause unknown (duplicates or added stops) |
| Fishing spots | 36 | 35 ("Fishing Hotspot") | 35 | 36 | one marker; the repo's 36 is GTABase-derived, not independent |
| Garages | 21 | 17 purchasable + 4 other = 21 | 18 | 19 + 6 safehouses | no shared definition: 8 buyable in the Real Estate app (two guides) vs all garages incl. story/storage |
GTABase and IGN agree in 4 of 5: agreement is not proof of independence. The in-game check (owner test E0) settles what
the game itself counts.

## Open data (fbritoferreira/gta6)
Upstream HEAD still `a1eda8d` (Nov 28), hashes unchanged; geometry files now hashed in the manifest. Roads, coastline,
surface, rails and route shields are traced from Rockstar's printable map: **excluded** (licence carve-out + licensing
hold). Road graph: 458 disconnected pieces (largest 76%): not reliable for routing. Districts are Voronoi estimates.
Locations stay leads (GTABase-derived). Details: docs/OPENDATA-2026-11-29.md "Dec 1 re-check".

## YouTube research
`content/research/videos-registry.json`: 56 videos found Dec 1 (54 post-release; 30 high / 26 medium value), API
metadata only (~1,013 quota units). Chapter timestamps point at tattoo shops (Grand Theft Guides "All 11 Tattoo Shop
Locations"), garages (CROWNED "All 20 Garage Locations"), barbers, Grassrivers/Bobcat Key. Spanish creators: SergiOnC
(map guide with 40 chapters), IRON, Vista Gamer, RoMax and others. Gn6U79uCBZE is pre-release (presentation ideas only).
**No video is proof**: none was watched; titles, descriptions and chapters are leads. Creator footage is never
downloaded or reused; our Shorts stay original (lettering cards, official map, owner gameplay).

## Map expansion implementation plan (website freeze until Dec 7; every step via studio.release site, tests first,
rollback = previous commit)
**Phase 0, now to Dec 7 (data only).** Registry + lineage + verify queue (done). Promote reliable candidates into
`site/map-pins.json` only after Dec 7 with new stable ids; until then they stay in the registry. Re-verify the 26 pins
that rest on guide names (queue: `python -m studio.locintel queue`), priority A first.

**Phase 1, Dec 8-14: verification indicators, category pages, location URLs, better search.**
- Popups and lists show the registry status in plain words (Official / Tested by us / Confirmed by 2+ sources /
  Approximate area (dashed ring) / Sources disagree); counts on pages come from the registry (never a competitor's).
- `/map/<category>/` + `/es/mapa/<categoria>/` for categories with 5+ reliable pins (shoe stores, mod shops, tattoo,
  garages): our text, the list, verification labels, related Shorts, hreflang pairs. No affiliate links on map pages.
- Individual location pages only where a pin has a video or a guide (no thin pages); `#pin-id` links keep working.
- Search: accent-insensitive (NFD fold, so "cochera"/"Cocherá", "Peluquería" match) and typo-tolerant (edit distance 1
  for words of 5+ letters), EN + ES aliases from the registry names.
- Regression tests: every page has its pair; counts = registry; no cut claim; no affiliate link on map pages; saved
  progress ids unchanged.

**Phase 2, Dec 15-21: coverage + mobile.**
- Priority A coverage toward 100 reliable (the 26 re-verifications + new candidates, 2 independent origins each).
- Mobile fullscreen map (Fullscreen API + safe-area CSS), larger touch targets for clustered pins.
- Spoiler filter: pins carry `chapter` / `spoiler`; "Hide chapter 3+" on by default.
- Custom routes: the existing nearest-neighbour route becomes user-editable (pick spots, reorder), straight lines
  labelled "approximate"; **no road routing** until a road graph we may use and that connects exists.

**Phase 3, Dec 22 onward: gameplay depth + offline + corrections.**
- Owner gameplay (footage intake) upgrades pins to GAMEPLAY_CONFIRMED; original screenshots only from our captures.
- Offline: service worker caches the map page, pins JSON and viewed tiles (size budget, versioned cache).
- Player corrections: first a prefilled email link (no data stored by us); a moderated form (e.g. Cloudflare Worker on
  the existing free tier) only with the owner's approval and a privacy review. No accounts; progress stays local.

## Content from verified locations (one fact source, many formats)
A location reaching INDEPENDENTLY_CORROBORATED or better is evaluated once for: EN Short, ES Short (map-first opening),
pin + category page, Instagram carousel page, long walkthrough (owner gameplay), related video. Facts come from the
registry; each format is written for its audience (Spanish written natively). Publishing stays gate-only on the
existing slots; nothing jumps a numbered or approved item.

## Owner gameplay tests
One grouped list: rights/gameplay-test-session.md Part E (added Dec 1).

## Phase 2 (Dec 1, afternoon): re-verification, semantic evidence, corrections
**New evidence rule (owner: "quotation matching is not proof of semantic accuracy").** Every quote now carries a
`support` label: explicit / partial / context / contradicts. Only EXPLICIT quotes count, in the registry
(`studio.locintel`) and in the publishing gate (`studio.sources._seen`). A contradicting quote marks a claim CONFLICTING
unless 2+ independent explicit sources back it (then it's recorded as an outlier). Labels came from independent no-web
audits: location research 244 rows (95 explicit), episode ledgers 222 rows (88 explicit), helper-labelled rows 479
(298 confirmed explicit, 181 downgraded). Bundled claims were split into atomic facts (148 + 49) so each part stands on
its own quotes. Evidence quality is tracked apart from source count.
**Inventory now: reliable 51** (official 14 + corroborated
37), approximate 28, conflicting
4, community-reported 34; 117 locations
(52 pins + 65 candidates). Gameplay-confirmed: 0.
**Pins re-verified: 27 of 27** (26 guide-only + panther) from direct reads; 19 public pin texts corrected (site
8896ed73): Backrooms location (construction site, southeast shore; guides call it the Mushroom Easter egg), buggy garage
(Paradise Garage in Watson Bay per Rockstar's description + 2 guides; "guides disagree" was wrong), Ninja Turtles
(location conflicting: qualified), panther (purple Unique Panther on Belpoint Island, separate from the Leonida Black
Panther), unsupported details removed (prices with one source, "first/closest", directions a guide gave that Rockstar's
printed map contradicts). Guides (easter eggs EN/ES) and vehicles data corrected the same way.
**GTABase vs IGN:** IGN's map runs on MapGenie data (page source: mapType mapgenie); no shared typos or credits with
GTABase; verdict independent-likely (MapGenie's own origin untested: blocked here).
**Videos:** 56 leads, inspection recorded per video: description inspected 56, chapters 41, transcript 0, gameplay 0
(no legitimate way to watch from here; vidIQ watch has 0 credits until Dec 15). None counts as visual evidence.
**Content:** EN "GTA 6 garage locations" Short built (locations only; no prices, no per-garage "you can buy"), booked
EN Dec 18 8 AM, gate pending render. Hamlet Pawn: the card-selling mechanic is corroborated for pawn shops in general;
Hamlet Pawn itself rests on one explicit source, so the site text says "pawn shops". Shipwreck follow-up declined
(sunken-treasure Short 404 views, problem B, not a winner). Staged EN/ES site text: content/staging/dec7/content.json.
**Holds (gate standard applied):** ES tattoo Short (was 7 PM today; private, publish time removed), EN early helicopter
(Dec 6), EN Ninja Turtles (Dec 12); worklist with deadlines: content/learn/semantic-fixes.json.
**Map series:** numbers were stale after the morning's slot moves; renumbered and 21 Shorts re-rendered.

## After adding or renaming pins (Dec 31: five new pins stopped the release three times)

Run these before `python -m studio.release`, on the rebuilt site; each one failed late in the 13-minute full run instead:

1. `python -m studio.locintel build` (registry), then the site build and `python -m studio.sitelinks build`.
2. `python -m studio.audio_names` (free): every printed place name in site/map-pins.json needs a saved voice sample per language.
3. `python -m studio.pageweight`: the Spanish map pages are the tightest.
4. `python -m pytest -q tests/test_audio_names.py tests/test_map_pins.py tests/test_pin_ids.py tests/test_locintel.py tests/test_passport_browser.py tests/test_map_v2_browser.py tests/test_speed_budget.py`
