# Dec 7 map release (behind `VR_MAP_V2`)

Website feature freeze until Dec 7. Everything below is built **only** when the build runs with `VR_MAP_V2=1`. With the
flag unset or `0`, `tools/site_guides.py` builds today's site byte for byte (tested: the whole build, not just the map
pages, equals a build of main's code). Nothing here is published; the main chat reviews and merges.
Plan: docs/MAP-INTELLIGENCE-2.md "Map expansion implementation plan", Phase 1 (+ the Phase 2 mobile items).

## Automatic switch-on (owner Dec 1: "I should not need to remind you on December 7")
`python -m studio.mapv2_release activate` runs Mon Dec 7, 7:37 AM ET in the ops worker (docs/OPS-JOBS.md
map-v2-activate). Until then `python -m studio.mapv2_release precheck` runs every day at 11:17 AM ET (Dec 2-6). First precheck Dec 1, 2:55 PM ET: READY (all 9 checks passed; axe: 12 pages, no critical/serious issue). Mandatory
checks (all must pass; any failure keeps today's site and logs the blocker to content/learn/ops-alerts.jsonl):
regression (full suite + the map tests with no hidden skips), staging builds on/off with EN + ES category pages,
factual accuracy (studio.sitecheck: no new problem on the v2 build: cut claims, links, EN/ES pairs), saved progress (a
backup exported on today's map imports into v2), mobile usability (tools/map_v2_check.js on an iPhone 13 viewport),
accessibility (axe-core 4.10.2 WCAG 2.1 A/AA via tools/map_v2_axe.js: no critical/serious issue that today's map pages
don't already have), security (no new third-party script host, secrets scan), then a backup (site commit + tar.gz read
back) before the switch. After the push: both map pages must serve v2 and every category page 200 within 15 min, or
the switch goes back off and today's site is republished (ROLLED_BACK). The switch is `config/map-v2.json` "enabled"
(VR_MAP_V2 in the environment still overrides it for tests/staging). studio.status shows the state in the 1:05 PM report.

## Turn it on by hand (only if the automatic run can't)
Run `python -m studio.mapv2_release activate` (never flip `config/map-v2.json` by hand: the checks and the backup come with the command) and read the result in content/learn/map-v2-release.json.
A one-off `VR_MAP_V2=1 python tools/site_guides.py` is for staging only: the daily runs rebuild the site and would
switch it back. `tests/test_map_v2_unit.py` refuses a default-on flag before Dec 7 (freeze guard).

## Rollback
Set the default back to `""` (or build with `VR_MAP_V2=0`), rebuild, release; or revert the commit that flipped it.
Saved progress needs no rollback: v2 reads and writes exactly the same browser storage as today.

## What's behind the flag
1. **Verification labels** (EN + ES) on every popup and every map list row, from `content/learn/location-registry.json`
   `status` only: Official · Tested by us · Confirmed by 2+ sources · Approximate area · Sources disagree · Reported by
   guides, not yet re-checked (plus Outdated / Not verified yet for the two statuses with 0 pins today). The old
   guide-count label ("Reported by 2+ guides") is not shown in v2. Pins whose registry precision is `district` say "The
   pin marks the district, not the exact spot." **Approximate pins** (status APPROXIMATE or precision region/unknown) get
   a dashed ring, a dashed dot and "(approximate area)" in the marker title. With main's registry (Dec 1 Phase 2 data)
   5 published pins are APPROXIMATE (egg tower, '95 Cheetah, Flip Flop House, Chuck's Tackle, The Inked Mermaid).
2. **Category pages** `/map/<category>/` + `/es/mapa/<categoria>/` for map categories with 5+ reliable *published* pins
   (OFFICIAL / GAMEPLAY / CORROBORATED). With main's data (5 of 6 qualify; shops has 1): places 12/12
   (`/map/places/`, `/es/mapa/lugares/`), mod shops 7/7 (`/map/mod-shops/`, `/es/mapa/talleres-de-tuneo/`), easter eggs
   5/11 (`/map/easter-eggs/`, `/es/mapa/easter-eggs/`), wildlife 5/9 (`/map/wildlife/`, `/es/mapa/fauna/`), vehicles 5/8
   (`/map/vehicles/`, `/es/mapa/vehiculos/`). The count line names exactly the labels the list carries
   ("5 of 11 easter eggs confirmed. Labels: Confirmed by 2+ sources (5) · Approximate area (1) · ..."); unconfirmed pins
   are listed under "Not confirmed yet". Our own text, every pin with its label, district, sources and a `#pin-id` map link, "open the map with only this
   layer" (`?layer=`), our videos only where `site/pin-videos.json` has a public id (and the pin lists episode
   `videos`), canonical + hreflang EN/ES/x-default, BreadcrumbList, in both sitemaps (ES in `sitemap-es.xml`), in the
   search index, linked from the map pages ("Map categories: ..."). No affiliate links, no images (licensing hold).
   Text for all 6 categories is ready (`studio/mapv2.py` CATEGORY_TEXT); a page appears by itself once a category
   reaches 5 reliable published pins.
3. **Search**: one matcher, `site/assets/vr-fold.js`, used by the map's search box, the guide-list filter and the
   universal search: accent-insensitive (NFD; "peluqueria" finds "Peluquería", "Cocherá" = "cochera"), partial words,
   every word must match (any order), filler words ignored (gta, 6, the, de, la...), one typo (insert, delete,
   substitute, swap neighbours) for query words of 5+ letters (the universal search allowed 4+ before). Map pins and
   the search index also carry the registry's EN + ES names. Python mirror: `studio/mapv2.py` (fold, e1, match).
4. **Copy link** in every popup: Clipboard API; when it's missing or refused, a selected text box with the link appears
   in the popup (and the old copy command is tried). `#pin-id` links and old ids keep working unchanged.
5. **Mobile**: a full-screen button beside the zoom buttons (Fullscreen API; CSS full screen where the API is missing or
   refused, e.g. iPhone Safari; Esc and the browser's exit both leave it; safe-area insets). Zoomed out, pin dots are
   24 px (were 18), popup buttons 32 px, legend toggle 28 px. A tap on pins that sit on top of each other zooms in
   (+2, up to zoom 4) instead of opening whichever pin is on top; after that the covered pin is tappable itself.
6. **Progress**: localStorage keys (`vr-map-found`, `vr-map-hide-found`, `vr-map-saved`, `vr-map-chapter`), pin ids,
   pin numbers, the progress dashboard and the backup format are unchanged.

Files: `tools/site_guides.py` (flag + wiring; every change is under `if MAP_V2`), `studio/mapv2.py` (labels,
categories, page HTML, search mirror, script rewrites), `site/assets/vr-map-v2.js` (fork of `vr-map.js`, which stays
byte-identical for production), `site/assets/vr-fold.js`, `tools/map_v2_check.js` (browser checks), tests below.

## Tests
`python3 -m pytest -q tests/test_map_v2_unit.py tests/test_map_v2_build.py tests/test_map_v2_browser.py`
- `test_map_v2_unit.py` (21, < 1 s): matcher cases through the Python mirror AND the shipped JS (Node, no browser),
  labels never stronger than the status, category rule (5 reliable published pins; candidates don't count), page body
  (no affiliate, no images, videos only when public), script rewrites valid JS, flag default off before Dec 7,
  `vr-map.js` unchanged since the fork (sha256), privacy (same fixed event names, same storage calls, no fetch).
- `test_map_v2_build.py` (16): builds the site three times in parallel into temp copies of the vicereplay-site
  checkout (`tests/_mapv2_site.py`): main's code (`git merge-base HEAD main`, or `VR_BASELINE_REF`), this code with
  `VR_MAP_V2=0`, and with `=1`. (a) flag off = main, byte for byte, whole site; (b) flag on: pages for exactly the
  qualifying categories, pairs + hreflang + canonical, counts = registry, labels = registry, sitemaps, no affiliate
  link on any map page, no cut claim, every internal link resolves; (6) ids/numbers/keys identical on and off.
- `test_map_v2_browser.py` (11): Playwright + Chromium, iPhone 13 viewport, `python3 -m http.server` on the flag-on and
  flag-off builds: popups show the label (EN + ES), accent/typo search, fullscreen (API + CSS fallback + Esc), tap
  targets >= 24 px with a hit test, crowded-pin tap, copy link + fallback, `#pin-id` links, dashed ring on every
  approximate pin (a synthetic copy only if the data has none), a backup exported on today's site imports into v2
  (3 found spots, counter 3/40), no console errors or failed requests.
  Skips cleanly without node/playwright/chromium. **axe-core is not installed locally: no automated accessibility scan.**
- Runtime: about 2 min for the three files (the three parallel builds dominate). `VR_SKIP_SITE_BUILDS=1` skips the
  build and browser tests; `VR_KEEP_BUILDS=1` keeps the temp builds; `VR_SITE_SEED` points at another site checkout.

Results (Dec 1, branch rebased on main 2f2998b, so the baseline is main itself): the three files **48 passed,
0 skipped** (83 s); full suite `python3 -m pytest -q tests` (paid keys blanked) **682 passed, 13 skipped** (259 s; the
13 skips are existing checks of the built live site, which isn't next to a worktree checkout). Note: the existing suite
rewrites `database/vice.db` and `rights/provenance.json` in a worktree (no music files there); those side effects were
reverted, not committed.

## Staging
`/tmp/vr-map-v2-staging` (VR_MAP_V2=1 build of a copy of the site checkout). Serve:
`python3 -m http.server 8803 --directory /tmp/vr-map-v2-staging` -> http://127.0.0.1:8803/guides/gta-6-map-leonida-places/
Phone screenshots (iPhone 13 viewport) with a popup open: `_review/map-en-iphone.png` (Capri Classic: Confirmed by 2+
sources), `_review/map-es-iphone.png` (Torre del huevo: Zona aproximada); `_review/approximate-pin-iphone.png` (the
dashed ring on the egg tower); `_review/result.json` (every browser check). Re-run:
`node tools/map_v2_check.js --base http://127.0.0.1:8803 --out /tmp/vr-map-v2-staging/_review`.

## Known gaps
- Category pages follow the map's 6 layers. Shoe stores, tattoo, garages (plan) need the reliable candidates promoted
  to pins with new stable ids, which the plan puts after Dec 7; a "shops" page appears by itself at 5 reliable shops.
- The staging build was seeded from the live checkout (`/home/user/vicereplay-site`, built from slightly older data);
  every page the builder makes is regenerated, hand-made pages (home, gear) come from that copy.
- `vr-map-v2.js` is a fork: a fix to `vr-map.js` before the release must be ported (the sha256 test fails until it is).
  After the release, fold v2 back into `vr-map.js` and drop the flag.
- No marker clustering: zoomed out on a phone, 25 of 52 pins are partly covered by a neighbour; the tap-to-zoom handles
  it, but there are no cluster count bubbles.
- The crowded-pin tap swaps Leaflet's internal `_openPopup` click handler (Leaflet 1.9.4 is self-hosted, so it can't
  change under us); if Leaflet is upgraded, re-run the browser test.
- No individual location pages (plan Phase 1 item "only where a pin has a video or a guide") and no spoiler filter.
- Accessibility: no axe-core scan (not installed); tap targets and hit tests are checked, screen-reader text was not.
- `studio.sitecheck`, `studio.monitor` and the sitemap counts in reports will see 10 new URLs after the release
  (5 categories x EN/ES with today's data).
