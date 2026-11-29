# Website product log (owner master plan, Nov 29, 2026)

One primary product task at a time (owner Part 23). Each entry records the problem, what already existed, the change,
and how it is measured. Business numbers and account details are in the owner's private Drive record, not here
(this repo is public).

## 1. Progress dashboard ("My Vice" working name), v1 — shipped Nov 29
- **Player problem:** a player marking spots on the map had no overview: how far along they are, what's left for their
  chapter, which spots they saved, and no way to keep progress when changing phone or clearing the browser.
- **Already existed (map, browser-only):** mark found, hide found, favourites, found counter, chapter filter, Today's
  spot, next unfound, share link per spot, reset. Nothing was rebuilt.
- **Added:** /progress/ and /es/progreso/ read the SAME browser storage as the map (one progress, not two): found
  count and %, chapter picker (shared with the map), Today's spot (same pick as the map), next spots open for the
  chapter with a Mark found button, progress by category, saved spots, backup download + import (merges, never
  deletes), plain explanation of the browser-storage limits. Links from both map pages, the home menu and the Spanish hub.
- **Benefit:** a second-screen page that works one-handed on a phone; progress survives a device change via the file.
- **Complexity / maintenance:** one static page per language + one 170-line script; pin data comes from
  site/map-pins.json through the shared `pin_meta()` (the map pages stayed byte-identical after the refactor).
- **Rights:** no Rockstar imagery or map tiles on the page; no affiliate links (not a commercial page).
- **Security / privacy:** no account, no server, no network calls (enforced by tests/test_progress.py); the backup is
  a local file; import validates the file and ignores unknown ids.
- **Measured by:** visits to /progress/ and /es/progreso/ once the Cloudflare read token exists (owner item 5). Actions
  inside the page (marks, exports) are NOT measured: that would need custom events, a privacy decision for later.
- **Tested:** Playwright on iPhone 13 and a 1366-px desktop, EN + ES: marks match the map counter, chapter syncs both
  ways, progress survives a full browser restart, export → import into a fresh browser restores the same count, a bad
  file is refused without changing progress, saved spots list, no-JS message, axe-core WCAG 2 A/AA 0 violations.

## Next candidates (ranked; not started; one at a time)
Ranked by repeat use while playing (competitor gaps in docs/COMPETITORS-2026-11-29.md) and by what we can verify.
1. **More trackable spots, category by category** (our 40 vs hundreds elsewhere): only spots with 2+ independent
   guides or first-hand gameplay, labelled; never imported from another site. Depends on research time, no code.
2. **Garage records + garage budget planner** (Vice Garage / Vice Money): needs verified garage names, prices and
   chapter requirements from 2+ sources; build the planner only once at least 5 garages are verified.
3. **Vehicle records** beyond the 6 in site/vehicles.json: acquisition, chapter, registration/tracker facts with
   sources; no invented performance stats; one table/filter on the existing vehicles guide, not thin pages.
4. **Personal notes on saved spots** (browser-only, included in the backup file).
5. **Installable app (PWA)**: the web manifest already exists; a service worker only after a versioned-cache plan
   (no stale guide facts) and an offline test.
