# Live-audit fixes: site release receipt (Dec 7, 2026, live read-back PASS)

**Authorization:** owner, Dec 7, "VICE REPLAY — WEBSITE DEPLOYMENT AUTHORIZATION". The scope was exactly these five fixes,
with no other features and no untested changes:
- mobile map pin popups;
- a compact Layers panel on laptops;
- safe progress saving and recovery;
- larger menu touch targets;
- direct links from Shorts to map pins.

The fixes come from `docs/LIVE-AUDIT-2026-12-07.md`. The timing audit is closed (`docs/TIMING-AUDIT-2026-12-07.md`):
the renderer was not changed and no booked Short was rebuilt.

## What was deployed
- **Site:** `5d7456398d638a66e725100ece80ac56fadacff4` (committed 16:14:32 UTC), built from studio `29734c7`.
- **Size:** 141 files, +278/-193. Every changed file belongs to one of the five fixes.
- **The files:**
  - `js/vr-map-v2.js`:
    - popups placed clear of the controls;
    - the compact Layers panel (`compact = phone || map width < 760`);
    - `load()` ignores saved data of the wrong shape and keeps unreadable text once under `<key>-unreadable`;
    - `save()` reports failure and shows a one-time warning that links to /progress/ or /es/progreso/.
  - The 3 map pages: compact-panel CSS.
  - 99 pages: menu links 32 px tall.
  - 39 `/v/` redirect pages: the pin `#anchor` (`studio/sitelinks.py` `pin_for`).
  - Spanish pages: the `hreflang="en"` link.
- **Maintenance work in between:** the ops worker pushed `4185fce` during the studio release. It was rebased in with
  `pull --rebase`, with no force push. The site remote did not change between the build and the push.

## Release gates (`python -m studio.release site`, 16:14:40 UTC)
```
[PASS] decisions: v32 sha d3a526b655c4
[PASS] committed: no uncommitted code changes
[PASS] site-committed: every built file is committed
[PASS] sync:  * branch            main       -> FETCH_HEAD
[PASS] tests: passing run on this exact code (last 36 h)      (studio 29734c7: 871 passed)
[PASS] security: clean (private denylist: 5 entries)
[PASS] verify: 0 problem(s), 31 warning(s)                    (same 31 warnings as the previous live version)
[PASS] push: origin/main = 5d745639
```
- **GitHub Pages:** build #312 succeeded (16:14:41-16:15:14 UTC).
- **Live read-back:** the sha1 of the live files matches the repo for all 7 checked files: the map script, both map
  pages, a menu page and 3 `/v/` pages.

## Copy of the previous live version (kept)
- **Tag:** `live-before-audit-fixes-2026-12-07`, on `8d5a76d` in the site repo (local tag; the commit is also in GitHub
  history).
- **Archive:** `vicereplay-site-live-8d5a76d.tar.gz` in the session scratchpad. It was restored and served again after
  the release for the progress test below, so it is usable.

## Browser checks before the release (local, on the exact build)
- Map + progress: 50/50.
- Pages + PWA: 70/72. The 2 failures were the gift-page radios: 13 px inputs inside 44 px `label.vrgopt` rows, so the
  label is the tap target.

## Live browser audit after the release (vicereplay.com; Playwright Chromium; iPhone 13, Pixel 7, laptop/desktop)
Test runs never count as visits:
- `vr-no-count` is set;
- the Cloudflare beacon and the `/e/` counters are blocked;
- `/v/` pages are served from the deployed files and never requested on the live site.

| Area | Baseline (live, 14:42 UTC) | After the release |
|---|---|---|
| `tools/live_audit.js` (all sections) | 77/128 | **125/127** (the 2 failures are the gift-page radios above) |
| Pages, desktop / phones | 22/22, 2/44 | 22/22, 42/44 |
| Map: phones / desktop / back navigation (pinch zoom, tap, search, filters, EN/ES switch, console) | 24/28, 10/12, 2/2 | 28/28, 12/12, 2/2 |
| Progress (incl. storage blocked, storage full, corrupt data) | 6/9 | **9/9**, with progress created on the previous live version (`--old` = 8d5a76d) |
| PWA (manifests, install hint, offline, update prompt, installed EN/ES) | 6/6 | 6/6 |
| Slow 4G (Android) | 5/5 | 5/5 |
| `tools/map_v2_check.js` (popups clear on phone/small phone/desktop, wrong-shape storage, failed-save warning, desktop panel, copy link, console) | n/a | **19/19** |
| Short → pin links, iPhone + desktop, 45 `/v/` pages | 6 of 194 links opened a pin | **90/90** land correctly: 88 open the right pin with the × usable and no console errors; `gta6-sell-jewelry-where` opens its guide section `#selling-stolen-jewelry` by design (not a pin) |
| Laptop Layers panel, EN + ES at 1280×720, 1366×768, 1920×1080 | panel covered pins | **6/6**: closed by default (2% of the map), 0 of 52 pins under controls, opens and closes, zoom buttons + keyboard `+` + drag all move the map |

The 1920 px desktop also gets the compact panel: the map column is 688 px wide on every screen size.

## Touch targets (WCAG 2.2 and platform guidance), measured on live
- **WCAG 2.2 SC 2.5.8 (AA, 24 × 24 CSS px):** **pass** on every checked phone page:
  - pages: `/es/`, both map pages, both progress pages, `/gear/`, the gift guide;
  - method: every target under 24 px passes either the spacing exception (a 24 px circle that touches no other target)
    or the inline-text exception;
  - content inside closed "What's left" panels is not counted, because it isn't shown.
- **SC 2.5.5 (AAA, 44 × 44), Apple HIG (44 pt) and Material (48 dp): not met** by the most-used map controls on
  phones:

| Control | Size |
|---|---|
| Popup close × | 24 × 24 |
| Zoom buttons | 30 × 30 |
| Layers & search toggle (phone) | 28 px tall |
| Popup buttons (Mark as found, Copy link, Save) | 32 px tall |
| Menu links | 32 px tall |

- **Conclusion:** 32 px is enough for AA, but not for the controls people tap again and again on a phone. The next site
  release should enlarge the hit areas of ×, zoom, Layers and the popup buttons to 44 px. Padding or an invisible hit
  area does this without changing the look. That change was not in this release's scope and was not tested here.

## Rollback (not needed: no critical regression)
1. `git revert 5d74563` in the site repo.
2. `python -m studio.release site`.

The copy of the previous version is tagged `live-before-audit-fixes-2026-12-07` (8d5a76d).

## Still open
1. **Phone tap targets:** the 44 px hit areas above.
2. **Layout shift on /progress/:** CLS 0.194 (EN) and 0.178 (ES), lab runs.
3. **Overlapping pins:** 25 of 52 pins overlap at the zoomed-out view. A tap zooms in first, which is the designed
   behaviour.
4. **Layers count:** it ignores the search filter.
5. **Real devices:** no real iPhone Safari or Android Chrome check yet; every check above used Chromium emulation.
   - The owner needs one minute on a phone: open the map, tap pin 28, Mark as found, reload, Add to Home Screen.
6. **Accessibility scan:** `axe-core` is not installed locally, so `map_v2_check` skipped the automated scan.
