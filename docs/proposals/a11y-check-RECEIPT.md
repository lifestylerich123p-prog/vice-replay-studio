# Free accessibility scan: `tools/a11y_check.js` (Dec 7, 2026)

**Owner request:** Dec 7, Phase 1: "Improve accessibility testing using existing or free lightweight tools."

This is a studio tool, not a site change. It runs by hand against a local build, and the site isn't touched.

## What it is
- **axe-core 4.14.1:** an open-source accessibility checker (MPL-2.0, no dependencies), run through the Playwright
  Chromium that is already installed.
  - Rules: WCAG 2.0, 2.1 and 2.2, levels A + AA (`wcag2a`, `wcag2aa`, `wcag21a`, `wcag21aa`, `wcag22aa`).
  - This includes SC 2.5.8, target size.
- **What it scans:** 12 key pages on an iPhone 13 profile and on a 1366×900 desktop, 32 scans in all:
  - home;
  - both maps;
  - both progress pages;
  - `/gear/` and `/es/equipo/`;
  - the gift guide;
  - `/links/`;
  - the ATM guide;
  - `/offline/`.
- **Extra map states:** both maps are scanned again with the Layers panel open, and again with a pin popup opened from
  its direct link. The popup scan uses `#vice-city` on a fresh page, the way a visitor arrives from a Short.
- **Cost:** $0. Nothing is added to the repo. axe-core is installed once outside it:
  `npm install --no-save --prefix ~/.cache/vice-replay/a11y axe-core@4.14.1`.

```
node tools/a11y_check.js --base http://127.0.0.1:PORT --out DIR [--baseline OLD/result.json] [--axe PATH]
```

- **Exit codes:**
  - `0`: no serious or critical violation. With `--baseline`: none the baseline doesn't already have.
  - `1`: at least one.
  - `2`: axe-core isn't installed. The scan did not run, and it is never reported as a pass.
- **Test runs never count as visits:**
  - `vr-no-count` is set;
  - the Cloudflare beacon and the `/e/` counters are blocked;
  - any `/v/` request is aborted and reported as a problem.
- **Tests:** `tests/test_a11y_check.py` (5 tests) covers:
  - the no-count safety rules;
  - the WCAG tags;
  - both languages and the map states;
  - nothing installed in the repo;
  - a missing axe-core gives exit 2, "NOT run".

## Live baseline (site 5d74563, served locally)
- **Pages without violations:** no rule fails on any page except the two maps.
- **The only rule that fails:** `target-size` (serious). It fails 10 times, on 163 nodes in all:
  - **Map pins** (`div[title=…]`): 33 on a phone and 22 on a desktop at the opening view, 19 with the desktop Layers
    panel open, and 1 in the popup state. Pins are 30 px circles that touch when zoomed out.
  - **Phone Layers-panel checkboxes:** 7 nodes (EN) and 6 nodes (ES), 13 px boxes in 20 px rows.

## With the Dec 7 patches (site-g)
- **Result:** PASS against the baseline. `target-size` is left on 150 nodes in 8 scans, and all of them are map pins.
- **Checkboxes:** fixed by `map-touch-targets.patch` (44 px whole-row labels).

## Why the pins stay flagged, and what is next
- **The WCAG exceptions:** WCAG 2.5.8 allows small targets when:
  - the same function is available another way that meets the size (the *equivalent* exception);
  - or the size is *essential* to the information.
- **How that fits our pins:**
  - Each pin can also be reached through the search box, the pin list under the map and its `#anchor` link.
  - A pin's position is the information itself.
  - axe can't judge either exception, so it keeps reporting the pins.
- **The real usability issue:** crowding. One pin can't be tapped at any zoom. Investigation and recommendation:
  `docs/proposals/map-overlap-INVESTIGATION.md`.
- **Baseline kept in the repo:** `docs/proposals/a11y-baseline-5d74563.json`, the scan of the deployed version. Pass it
  as `--baseline` for the next site release, so a new violation fails the check.
