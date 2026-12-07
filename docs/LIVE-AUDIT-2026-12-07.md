# Live audit after the Map v2 release (Dec 7, 2026)

Real-browser audit of vicereplay.com after the Map v2 release. Playwright Chromium emulated iPhone 13, Pixel 7,
iPhone SE, a 1366x900 desktop and a throttled slow-4G Android. This is not Apple Safari: real-device checks are
still open. Test runs never counted as visits: `vr-no-count` was set and the analytics counters were blocked.
Every test used a fresh browser profile, so no real visitor's saved progress was touched. **Nothing was deployed.**

Rerun the audit: `node tools/live_audit.js --base https://vicereplay.com --out <dir> [--only pages,map,progress,pwa,slow]`
(add `--old <url>` for the migration check).

## Deployed version
| Item | Value |
|---|---|
| Live commit (website repo) | `8d5a76d`, 2026-12-07 13:46:19 UTC |
| Receipt | Pages run #311 success 13:46:23 → 13:46:53 UTC; deployment 8349610700 success 13:46:52 UTC |
| Recorded `9bd383b` | Same files as 8d5a76d (`git diff 9bd383b 8d5a76d` is empty). f74b319 added temporary IG images, 8d5a76d removed them |
| Map v2 | Pages run #304, `6d47949`, 12:37:20 UTC |
| Live files vs repo | sha1 identical: `js/vr-map-v2.js`, `sw.js`, `guides/gta-6-map-leonida-places/index.html` |

## Results
Live run: 14:41:57 to 14:50:16 UTC, 77 of 128 checks passed. Map re-run: 15:02 to 15:10 UTC, 36 of 42 (same failures).
Staging is a local build of studio `9eeb96b`.

| Area | Live | Staging (fixed) |
|---|---|---|
| Pages, desktop | 22/22 | 22/22 |
| Pages, phones | 2/44 (menu links 23 px) | 40/44: the gift page's radio buttons sit inside 44 px labels (false alarm); the /gear/ menu was fixed afterwards and measured at 32 px |
| Map, phones | 24/28 (pin popups) | 28/28 |
| Map, desktop | 10/12 (popup close under the panel) | 12/12 |
| Back button | 2/2 | 2/2 |
| Saved progress | 6/9 | 9/9 |
| PWA | 6/6 | not changed |
| Slow 4G | 5/5 | not changed |

## Bugs (repro → fix)
1. **High: phone popups under the map buttons.** At phone size, open the EN or ES map and tap pin 28 (Ledford
   Motorcycle Workshop). The popup's title and × sit under the zoom, full-screen and Layers buttons. Fix: popups open
   below the button row, covered buttons step aside, and popup width is capped to the screen.
2. **High: the laptop Layers panel hides pins.** At 1366x900 the panel (397x451 px) is open by default and covers 37%
   of the 688 px map: 27 of 52 pins are under it and 16 are clickable. At 1280x720 it covers 46% and hides 42 pins.
   A popup's × lands under the panel. Fix: a map narrower than 760 px starts in compact mode (panel behind the
   "Layers & search" button).
3. **Medium: corrupt saved data crashes the map.** Set `vr-map-found` to `null` or broken text, then reload: "Cannot
   convert undefined or null to object" and no pins. Fix: `load()` ignores the wrong shape and keeps unreadable text
   once under `<key>-unreadable`.
4. **Medium: a failed save is silent.** With storage blocked or full, "Mark as found" shows "Found: 1/40" but nothing
   is saved. Fix: a warning on the map links to the progress backup.
5. **Low: small tap targets.** Header menu links are 23 px on phones, and so is the /gear/ menu. Fix: 32 px (the /gear/
   rule ships in the advisor block the builder owns). The ES menu's EN link also gets `hreflang`.
6. **Low, not fixed: layout shift on desktop /progress/** (0.194 EN, 0.178 ES). The dashboard section renders about
   979 ms late, and a font swap adds 0.054. Recommended fix: reserve the dashboard's space.

Minor, not fixed: the "Layers & search (52)" count ignores an active search. About half the pins overlap at the
default phone zoom; the crowd zoom handles taps.

## Performance (lab, one run each)
LCP on slow 4G (Android): home 1288 ms, map EN 688 ms (first marker 1619 ms), map ES 640 ms, progress 584 ms,
category page 640 ms. Normal network: desktop home 948 ms, map 132-140 ms; iPhone home 332 ms, map 80-96 ms.
Transfer at load: home 348 kB in 13 requests, map pages 80-86 kB.

## Progress and PWA
Passed on live:
- progress saved by the pre-v2 site carries over and survives reloads (iPhone and Android)
- export, then import on a new phone
- import merges and never erases
- a bad backup is refused with no changes

The storage-blocked, storage-full and corrupt-data cases failed on live and pass on staging. PWA passed on live
6/6: manifests and icons, the iPhone install hint, offline after one visit, the update prompt (no stale version),
and installed-app navigation in EN and ES. No native app is needed.

## Growth and content
- The /v/ redirect for a Short tied to exactly one pin now opens that pin (`studio/sitelinks.py` `pin_for`):
  45 of 114 Shorts, 39 redirect pages change. Before, 6 of 194 links opened a pin.
- Counts are unchanged: 40 spots plus 12 printed place names = 52 pins.
- No news updates: the only new live-hub lead has a single direct source. The Game Awards results wait for Dec 10
  and verification.
- Licensing hold respected: no affiliate links near the map, no merchant changes.
- Competitor research from Pedro's intel (Dec 7) was reused, not repeated.

## Still open
1. A real iPhone Safari and Android Chrome check after the next release: open the map, tap pin 28, mark it found,
   reload, add to home screen.
2. ~~The fixes reach vicereplay.com only with the next gated site release.~~ Released Dec 7 (owner-authorized):
   site `5d74563`, live audit 125/127, map check 19/19, Short links 90/90. Receipt: `docs/proposals/audit-fixes-RECEIPT.md`.
3. The /progress/ layout shift.

## Recommended next site release
Map fixes (1-4), tap targets and hreflang (5), and the pin deep links. Afterwards run `node tools/map_v2_check.js` and
`node tools/live_audit.js --base https://vicereplay.com --only map,progress,pages`. Expected: map 42/42, progress 9/9,
and pages failing only on the gift-page radio false alarm. Leave the layout-shift fix and new features to a later
release.
