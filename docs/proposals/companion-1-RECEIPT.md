# Companion increment 1: installable app (released Dec 7, live read-back PASS)

**Status:** owner, Dec 6, "VICE REPLAY — COMPANION APP EXPANSION" #1 (decision `companion-app-dec6`). This is the
**4th separate release on Mon Dec 7**. It runs only after Map v2, buying-pages and editorial v3 have each passed their
own live read-backs. It is not part of any of them.

**Patch:** `docs/proposals/companion-1.patch` (commit "Companion 1: installable app layer…", written on top of main
`6e951ad`). Files: new `studio/siteapp.py` and `tests/test_siteapp.py`; `tools/site_guides.py` (calls the layer after
the build; the old bare manifest writer is removed); `studio/sitelinks.py` (2 new counts);
`docs/PRIVACY-FEATURE-COUNTS.md`.

## Tested Dec 6
- **Companion branch:** full suite 825 passed, 8 skipped. Browser check (Chromium, 390 px) 14/14:
  - installable with no installability errors; EN and ES manifests;
  - a visited page opens offline with a notice; an unvisited page shows /offline/;
  - Spanish app bar with 48 px targets; only `vr-*` caches; nothing from `/e/` or `/v/` cached; `/e/` still reaches
    the server;
  - the update prompt waits for a tap; the off switch leaves 0 registrations and 0 caches.
- **Order test:** on origin/main `3c6002d`, the patches were applied in this order:
  `impl002-buying-pages.patch` → `patch-notes-1003.patch` → `companion-1.patch` (`git apply --3way`).
  All three applied cleanly. The combined build with `VR_MAP_V2=1`:
  - build `ok 48`, app layer on 99 pages; 83 targeted tests passed;
  - browser check 14/14; both map pages controlled, 104 markers, 0 errors;
  - sitecheck: the layer adds 0 problems. The 10 "lastmod in the future 2026-12-07" come from editorial v3's own
    dates and are valid from Monday.

## What visitors get
- **Install as an app:**
  - EN app starts at `/`, ES app at `/es/`; every page links its own language's manifest.
  - Icons come from the channel's own logo (`assets/brand/profile-picture-800.png`); no Rockstar art.
  - An install button on `/`, `/es/`, `/progress/` and `/es/progreso/`, only where the browser offers one.
  - An iPhone "Add to Home Screen" hint.
- **Offline copies:** pages you visited open without a connection, with a notice. Other pages show `/offline/`
  (noindex).
- **Updates wait:** a "New version · Update" prompt appears; the page never reloads silently.
- **App bar:** Back / Home / Map / Progress, shown only when the site runs as an installed app.

**Unchanged:** URLs, sitemaps, hreflang, affiliate links, merchants and tracking IDs, and saved progress (localStorage
is untouched; the worker uses Cache Storage only).

## Worker rules (`/sw.js`, version = hash of the app shell)
- **Handles:** same-origin GET only.
- **Never intercepts:**
  - `/e/` (counters) and `/v/` (campaign redirects);
  - `/sw.js` itself;
  - range requests and video.
- **Order:** network first for pages and js/css/json/images; cache first only for fonts and icons.
- **Limits:**
  - pages 40, files 150;
  - keeps only complete same-site 200s without `no-store`.

## Gate (all required, in order)
1. `content/learn/map-v2-release.json` shows ACTIVATED and its live read-back passed.
2. The buying-pages read-back passed.
3. The editorial v3 read-back passed (its receipt).
4. The site checkout is clean.
5. `git apply --check --3way docs/proposals/companion-1.patch` is clean.

## Steps
1. In vice-replay-studio: `git pull --rebase origin main`, then `git apply --3way docs/proposals/companion-1.patch`.
2. Full tests with blank keys must pass. Then commit.
3. `python tools/site_guides.py` must print "app layer added to N pages" and `ok 48`.
4. `python -m studio.sitecheck` must show 0 problems.
5. `python -m studio.release studio`, then `python -m studio.release site`.
6. **Live read-backs** (after Pages deploys):
   - Manifests:
     - `/site.webmanifest`: 200, `lang` en.
     - `/es/site.webmanifest`: 200, `lang` es.
   - Worker and offline page:
     - `/sw.js`: 200, its `var V="…"` matches the build.
     - `/offline/`: 200, noindex.
   - Files and pages:
     - `/icons/icon-192.png`, `icon-512.png` and `apple-touch-icon.png`: 200 PNG.
     - The script tag is on `/`, `/es/` and both map pages.
     - `/e/install/` and `/e/standalone/`: 200.
   - Then:
     - `python -m studio.sitecheck --live` shows 0 problems;
     - a browser check on the live site: installable, controlled after reload, a visited page opens offline.

**Result, Mon Dec 7:** released (studio `bed5eca`, site `fa5c403`; full suite 843 passed, 3 skipped). Every
live read-back in step 6 passed: manifests EN/ES, `/sw.js` version = build (`c9d0e064f4`), `/offline/` noindex, icons, script
tag on 4 pages, `/e/` counters 200, `sitecheck --live` 0 problems, live browser check PASS (controlled after reload, visited
page offline, unvisited page shows the offline page, 0 JS errors). Record: ops-alerts `companion-1-live`.

## Rollback
1. Set `APP_ENABLED = False` in `studio/siteapp.py`.
2. Build, then release studio + site.

On their next load, visitors get a `/sw.js` that deletes the `vr-*` caches and unregisters itself, and the pages drop
the script (tested: 0 registrations, 0 caches).

**Do not just revert the commit:** without `/sw.js` the old worker stays installed. Ship the off switch first; revert
later if wanted.

## Measurement
- `python -m studio.webstats` picks up `/e/install/` and `/e/standalone/` automatically. Both count at most once per
  visit and switch off with "don't count my visits".
- Cloudflare gives no unique or returning visitors, so `standalone` (visits opened from the home screen) is the
  repeat-use signal. It is never reported as people.
- First readout: Dec 14 (7 days).
