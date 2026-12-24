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

## Implemented Dec 23, 2026 (B + C; owner: "APPROVE ANY CHANGE THAT WILL HELP THE CHANNEL", decision approve-helpful-changes-dec23)
- **No pin moved.** `site/map-pins.json` is unchanged; the built pin data is byte-identical (EN + ES).
- **B** (`site/assets/vr-map-v2.js` `crowdTap`): zoomed out, a tap on a crowded pin zooms to the level where that pin
  has 24 px of room (up to zoom 6), never less than before (+2, up to 4). Pins that never separate go to zoom 4.
- **C** (`chooser`): from zoom 4, a pin still closer than 24 px to others opens a "pins here: choose one" /
  "pines aquí: elige uno" list: number badge in the pin's colour, name, layer, ✓ found, ★ saved. Every row is a 44 px
  button and opens that pin's normal popup. `#anchor` links, found/saved state and the counter are untouched.
- **Build test:** `studio/mapoverlap.py` (the site build uses its `display_xy`, so the test checks what the map shows)
  lists pairs still closer than 24 px at zoom 6; the build prints them; `tests/test_map_overlap.py` fails on a NEW pair
  or a stale KNOWN one. KNOWN today: #24/#33 (Crosstown) and #10/#53 (Belville; the Ocelot Jugular pin was added after
  this investigation with the same district position). `python -m studio.mapoverlap` shows the list.
- **Measured (57 pins, phone 390x844, from the opening view; `tools/map_v2_check.js --all-pins`):**

| | Before | After |
|---|---|---|
| Pins a tap can open | 54 / 57 (#10, #24, #40 opened another pin) | **57 / 57** (EN + ES) |
| Taps to a popup: 1 / 2 / 3 / 4 | 11 / 30 / 13 / 0 | 11 / 35 / 9 / 2 (#24, #33: 3 taps + a chooser row) |
| Through the chooser | - | #10, #24, #33, #40, #53 |
| Pins panned to (under a map button or off-screen) | 19 | the same 19: B adds none |

- **Browser checks** (`tools/map_v2_check.js`, run by `tests/test_map_v2_browser.py`): `crowded-pin-tap` (now follows
  the chooser), new `pins-here-chooser` and `tap-zoom-past-4` (#2/#41: 17.8 px apart at zoom 4, 25.7 px after one
  more tap, each opens its own popup); `--all-pins` adds the every-pin check above. Not run: `a11y_check` (axe-core is
  not installed in this environment).
