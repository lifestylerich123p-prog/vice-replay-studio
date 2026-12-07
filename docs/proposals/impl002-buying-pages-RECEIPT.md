# Buying-pages release (Impl 002.2): receipt

**Status:** released Mon Dec 7, 2026, after the Map v2 release passed its own live read-back (07:40 AM ET, ops-alerts
`map-v2-live` PASS). This is the second of the three separate Dec 7 releases. Editorial (patch notes 1.003) follows only
after this one passes its own live read-back.

**Patch:** `docs/proposals/impl002-buying-pages.patch` (v3), applied with `git apply` on top of `b10265c`. No conflicts,
no hand edits.

## What changed
- **PS5 Pro guide, EN `/guides/gta-6-ps5-pro-worth-it/` and ES `/es/guias/ps5-pro-gta-6-vale-la-pena/`:** a verdict box at
  the top (answer first, then in-page jump links to the sections that back it). Jump links only; no new outbound link.
- **Homepage:** one internal text link to `/guides/gta-6-ps5-pro-worth-it/` in the guide list, after storage
  (`HOME_GUIDE_LINKS` in `tools/site_guides.py`).
- **`/links/` (bio page):** the gift guide and PS5 Pro buttons moved up under "Latest", out of the Amazon box.
- **Not changed:** no new merchant, tracking ID, affiliate link or typed price. Amazon and Razer destinations are the same.
  Nothing next to the map (licensing hold).

## Checks before release (all PASS)
- **Tests:** `tests/test_verdict_box.py` + `tests/test_home_guide_links.py`, 8 passed. The full suite runs inside
  `studio.release`.
- **Build:** `python tools/site_guides.py`. The site diff is 5 files (the two guides, `/`, `/links/`, `sitemap.xml`).
- **Affiliate destinations identical:** every outbound affiliate link on the built site before and after, compared by
  page and destination. Before = after, byte for byte: 26 pages, 165 links.
- **Phone, 390 px** (EN guide, ES guide, `/`, `/links/`):
  - Every page returns 200 with no horizontal overflow.
  - Both verdict boxes are present and every jump resolves to an id on the page. Tap targets are 36 px tall.
  - The affiliate disclosure is present above the first affiliate link on both guides.
  - The homepage PS5 Pro link is present.

## Live read-back (after release)
- Both PS5 Pro pages return 200 and serve the verdict box.
- The homepage link is present.
- The live affiliate destinations match the snapshot.
- `python -m studio.sitecheck --live` passes.

The result is written as an ops-alerts line (`buying-pages-live`) and in `content/learn/guide-launches.json`
(`buying-pages-2026-12`: `published_at` and `release`).

## Measuring
`content/learn/guide-launches.json` `buying-pages-2026-12` holds the 7 / 14 / 30-day readouts (Dec 14 / Dec 21 / Jan 6),
reported in the 1:05 PM report when due (`python -m studio.guidelaunch --due`). Earnings come only from imported reports.
Never claim success from deployment or traffic alone.

## Rollback (this release only; Map v2 stays)
1. `git revert <studio sha>` in vice-replay-studio.
2. Rebuild: `python tools/site_guides.py`.
3. Commit the site repo.
4. `python -m studio.release studio`, then `python -m studio.release site`.
5. Read back both guides, `/` and `/links/`.

No force-push and no history rewrite.
