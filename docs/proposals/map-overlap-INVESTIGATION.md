# Overlapping map pins: investigation and recommendation (Dec 7, 2026)

**Owner request:** Dec 7, Phase 1: "Investigate better handling of overlapping pins without compromising map accuracy."

This is an investigation only. No code changed, and nothing about the map was moved.

## How it was measured
- **Script:** `overlap.js` (session scratchpad).
- **Pages:** the live map pages (5d74563, served locally), EN + ES.
- **Devices:** iPhone 13 and a 1366×768 laptop.
- **Method:**
  - real marker centres at the opening view, scaled to every zoom level;
  - the current tap behaviour (`crowdZoom`): zoomed out, a tap on a pin with a neighbour closer than 24 px zooms in +2,
    up to zoom 4, before a popup opens;
  - pins whose centre is covered by a neighbour drawn on top.

## Findings (52 pins; EN and ES are identical)
| | iPhone 13 (opening zoom 1.05) | Laptop (opening zoom 1.56) |
|---|---|---|
| Pins whose 30 px marker overlaps another | 45 | 39 |
| Pins with their centre covered by a pin drawn on top | 24 | 18 |
| Taps to open a popup from the opening view: 1 / 2 / 3 | 10 / 28 / 14 | 19 / 25 / 8 |
| Still overlapping at zoom 4, where the tap-to-zoom stops | 8 | 6 |
| Still overlapping at the closest zoom (6) | **2** | **2** |

1. **One pin can never be tapped on the map.**
   - The pins: **#24 Rideout Customs** (mod shop) and **#33 Silent Hill hotel (Marbelle Hotel)**.
   - Why: both have exactly the same coordinates. Both are placed at the printed "Crosstown" label, with district
     precision in `content/learn/location-registry.json`. Neither has a finer, sourced position.
   - Result: #24 is always under #33, and it is reachable only through search, the list or its `#anchor` link.
   - Other pins: 15 other pins that share a printed label already carry small display offsets (`dx`/`dy` in
     `site/map-pins.json`). These two don't, so they sit on top of each other.
2. **One pair stays crowded after the tap-to-zoom.** #10 "The NPC who knows it's a game" and #40 Coyote are both in
   Belville, about 12 px apart at zoom 4. Zoom 5-6 separates them, but `crowdZoom` stops at 4, so a tap opens whichever
   pin is on top.
3. **Taps:** the current behaviour keeps every pin at its true position. It costs a second tap for most pins and a
   third tap for 14 on a phone.

## Options
| Option | Accuracy | Solves #24/#33 | Cost | Verdict |
|---|---|---|---|---|
| A. Keep as is (tap zooms first) | exact | no | none | not enough on its own |
| B. Let the tap-to-zoom go to 6 when pins are still crowded at 4 | exact | no | ~2 lines | **yes**, fixes the Belville pair |
| C. "N pins here" chooser: from zoom 4, a tap on pins still closer than 24 px opens a short list (number, name, category, found ✓) instead of the top pin's popup | exact, nothing moves | **yes** | ~40 lines + tests | **yes** |
| D. Spiderfy: fan crowded pins out, with lines back to the true spot | exact (the line points to it) | yes | a plugin or ~60 lines | busy on a phone |
| E. Cluster bubbles with counts | hides each pin's found/unfound colour | yes | plugin | no: it's a redesign |
| F. Add a display offset to #24 or #33 (like the 15 others) | the shown spot moves without new evidence | yes | 1 data line | no: it also feeds thumbnails, IG cards and the fact registry |

## Recommendation
- **One small release, B + C:**
  - zoomed out, the tap keeps zooming first, and now up to zoom 6 while pins are still crowded;
  - from zoom 4, pins that still touch open the "pins here" chooser;
  - the chooser rows are 44 px buttons that open the chosen pin's normal popup, so `#anchor` links, found/saved state
    and progress are unchanged;
  - no pin moves, so map accuracy is untouched.
- **Data check:** add a build test that lists pins with identical display coordinates. #24/#33 would be the known case
  the chooser handles, and a new duplicate would show up at build time.
- **Tests before release:**
  - all 52 pins can be opened by tapping (a browser test);
  - `map_v2_check`;
  - the Layers count;
  - `a11y_check` against `axe-live2` as the baseline.
- **Not started:** this is waiting for the owner's go-ahead. It would be one more site release under the normal
  authorization.
