# 44 px map touch targets on phones: proposed site patch (Dec 7, 2026; NOT deployed)

**Owner request:** Dec 7, Phase 1: "Increase frequently used mobile map touch targets toward 44 px without obstructing
the map." The patch is ready off `main`. Deploying it needs the owner's release authorization and
`python -m studio.release site`.

- **Patch:** `docs/proposals/map-touch-targets.patch` (133 lines).
- **Files:**
  - `tools/site_guides.py`: CSS inside `@media (pointer:coarse)` only;
  - `site/assets/vr-map-v2.js`: the popup buttons sit in one `.vract` row;
  - `tests/test_map_touch_targets.py` (new, 6 tests).
- **Independent:** it applies alone or with the other two Dec 7 patches.
- **Mouse and laptop:** sizes are unchanged. Every rule is inside the coarse-pointer block, and a test checks this.

## What changes on a phone
| Control | Live (5d74563) | Patch |
|---|---|---|
| Zoom + / − | 30 × 30 | **44 × 44** |
| Popup close × | 24 × 24 | **44 × 44** (the glyph stays the same size) |
| "Layers & search" button | 28 px tall | **44 px** |
| Popup buttons (Mark as found, Copy link, Save) | 32 px tall | **44 px** |
| Search box, "Today's spot", Next unfound / Nearest / Route | 26-33 px tall | **44 px** |
| Layer and filter rows (Places, Easter eggs, … Hide found, Favourites) | 284 × 20, 13 px box | **142 × 44** whole-row label, 20 px box, two rows per line (one ES row wraps to 49 px) |

**Popup buttons stay in view.**
- **The problem on live:** on short phones, long popups scroll and hid their buttons below the fold. Popups
  with the buttons below the fold, of 52:
  - iPhone 13: 28 (EN) and 25 (ES);
  - iPhone SE: 37 (EN) and 38 (ES).
- **The fix:** the action row now sticks to the bottom of a scrolling popup, with a soft edge above it. With the patch,
  0 popups hide their buttons on any device: iPhone 13, iPhone SE, Pixel 7 and laptop, EN + ES.

## Does it cover the map? (`targets.js`, closed panel, the view after load)
| Device | Map area under controls: live → patch | Pins under controls |
|---|---|---|
| iPhone 13 EN | 7.9% → 9.4% | 0 |
| iPhone 13 ES | 8.5% → 10.0% | 0 |
| Pixel 7 EN | 5.9% → 7.0% | 0 |
| iPhone SE EN | 11.5% → 13.7% | 0 |
| Laptop 1366×768 | 2.9% → 2.9% | 0 |

- **Closed Layers panel:** it stays 44 px tall. The bigger button replaces the panel's padding.
- **Popup ×:** a tap on its inner corner still closes the popup. It never covers the popup buttons or the map controls.

## Trade-off: the open Layers panel on small phones
- **Rejected version:** 44 px layer rows in one column pushed "Next unfound" 153 px below the panel fold on an iPhone 13.
- **Patch:** the six layer rows sit two to a line, so the open panel grows only ~12 px. Position of "Next unfound"
  against the panel fold:

| Phone | Live | Patch |
|---|---|---|
| iPhone 13 | 38 px above the fold | 21 px below the fold: its top half is visible, so a small scroll in the panel |
| Pixel 7 | visible | visible (91 px above) |
| iPhone SE | already 23 px below | 87 px below |

- **Screenshots** (iPhone 13, EN + ES) were checked by eye: labels are readable, and the ES "Coches, barcos y aviones"
  row wraps cleanly.

## Checks on the final build (site-g, all three patches; the touch patch alone gives the same sizes)
- **`tools/a11y_check.js`** (axe-core 4.14.1, WCAG 2.0-2.2 A/AA, 32 scans): **PASS**, with no violation that the live
  baseline doesn't already have.
  - The phone Layers-panel target-size failures are gone: 7 (EN) + 6 (ES) checkbox nodes → 0.
  - What is left is only the map pins (see `docs/proposals/map-overlap-INVESTIGATION.md`).
- **`tools/map_v2_check.js`:** 19/19.
- **Layers count:** 32/32.
- **WCAG 2.5.8 spacing check:** 7/7 pages pass.
- **Existing tests:** map and progress tests 79 passed, 3 skipped.
- **Unchanged:**
  - saved progress;
  - storage keys;
  - pin ids;
  - `#anchor` direct links (the a11y scan opens `#vice-city` on a fresh page each time);
  - the offline page and service worker.

## Rollback
`git revert` the site commit, then `python -m studio.release site`.
