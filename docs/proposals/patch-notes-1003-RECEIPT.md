# Editorial release: patch notes 1.003 + expired Black Friday wording (prepared, NOT applied)

**Status:** authorized by the owner on Dec 6. It runs only after Monday's Map v2 and buying-pages releases have each
been independently validated (see the gate below).

**Patch:** `docs/proposals/patch-notes-1003.patch` (v3, Dec 6 evening). It is regenerated on top of the Dec 6
website-audit corrections (main commits `1bf30d4` + `7506201`). It applies cleanly AFTER
`docs/proposals/impl002-buying-pages.patch` (unchanged; it still applies cleanly to the new main). Applying both files in
that order gives exactly the tree that was tested. This is a third release with its own receipt and rollback. It is not
part of the Map v2 release or the buying-pages release.

**v3 vs v2:** the Dec 6 audit release already removed the expired Black Friday lines from both live hubs and rewrote the
deals/ofertas FAQ with explicit December 6 prices, so those hunks are gone from this patch. v3 keeps the 1.003 rewrite,
the "latest patch" lines, the Black Friday guide and Ultimate Edition wording, and the Nov 30 news lines. It also dates
what it changes: live-hub "Last reviewed" (`LIVE_REVIEWED`), the three rewritten update notes (`NOTICE_ON`) and both
patch-notes `modified` are set to 2026-12-07.

Owner, Dec 6: "Authorize the prepared patch-notes editorial release after Monday's Map v2 and buying-pages releases are
independently validated. Include the expired Black Friday wording correction in that editorial release. Recheck current
official update information and download-size claims before deployment. Keep separate receipts and rollback
procedures."

## What it changes (13 lines of source data, no code paths)
- **Patch notes, EN `/guides/gta-6-patch-notes/` and ES `/es/guias/gta-6-notas-del-parche/`:**
  - Rewritten around update **1.003.000 = Title Update 930.087.001 (Nov 30, 2026)**.
  - Covers the fixes players notice, a "stuck on a mission" checklist (Catering Truck restart) and the download size.
  - Keeps 1.002.002 as "the update before it" and keeps the no-60-FPS section.
  - Sets `modified` (dateModified) on both pages.
- **"Latest patch" lines (`tools/site_guides.py`):**
  - The launch checklist, the launch-day survival guide and the ES launch guide notes change from 1.002.002 to 1.003
    (Nov 30). Each note is labelled "Update, Dec 7" / "Actualización, 7 dic" (`NOTICE_ON`); the other notes keep Nov 24.
  - EN and ES live hubs: "Next patch: no date announced. The latest is 1.003 (Nov 30)."
  - New Nov 30 news line about 1.003 on the EN live hub (`site/live.json`) and the ES live hub ("Última noticia: 30 nov").
  - Both live hubs: "Last reviewed" / "Revisado el" = 2026-12-07 (`LIVE_REVIEWED`).
- **Expired Black Friday wording (the rest was fixed in the Dec 6 audit release):**
  - `/guides/gta-6-black-friday/` put in the past tense: "When was…", "ran", "Was GTA 6 on sale…", "What was the best…".
  - `/guides/gta-6-ultimate-edition/`: "prices and deals change during Black Friday week" → "prices and deals change
    often".
  - Not changed: no prices, affiliate links, merchants or tracking IDs are touched.
- **Side effects of the build:** regenerated og/thumbnail images, sitemaps, feeds and search indexes. Related-card
  order shifts on a few pages because modified dates change.

## Dec 6 checks (pre-release)
- **v3 order test (Dec 6 evening):** on a clone at `7506201`, `git apply` buying-pages and then this patch: both clean,
  and the tree is identical to the tested one. The build prints `ok 48`. `studio.sitecheck` with the date set to Dec 7
  reports 0 problems. Dated Dec 6 it reports the 2026-12-07 dates as "in the future", so an early release is blocked.
  The site, guide, verdict, home, stale, sitecheck and monitor tests pass (74 passed).
- Rendered (v3, dated Dec 7): EN title "GTA 6 Update 1.003 Patch Notes (Nov 30): The Fixes That Matter"; ES "GTA 6
  actualización 1.003: notas del parche (30 nov) y qué arregla". dateModified on both pages is 2026-12-07. Both hubs show
  "Last reviewed December 7, 2026" / "Revisado el 7 de diciembre de 2026".
- **v2 order test:** with buying-pages applied first and then this patch on a scratch clone, the build prints `ok 48`.
- **Rendered pages:** each new wording is present and both expired Black Friday lines are gone.
- **Tests:** the site, guide, verdict, home and stale tests pass (88 passed). Full suite on the scratch clone with BOTH patches applied (Dec 6): 774 passed, 40 skipped (the skips need media/output files that a clone doesn't have; main itself: 803 passed, 3 skipped).
- **Evidence (claim level, read directly Dec 6; quotes machine-checked with `studio.sourcecheck quote`, 23 of 23
  found):**
  - VICE (`https://www.vice.com/en/article/gta-6-update-1-003-000-patch-notes/`):
    - Title Update 930.087.001.
    - 1.178 GB PS5 / 2.34 GB Xbox Series X|S.
    - Shown as version 1.003.000 on PS5.
    - Stunt Jump reward.
  - GamesRadar+ (`https://www.gamesradar.com/games/grand-theft-auto/gta-6-update-patch-notes/`):
    - Title Update 930.087.001, about 1.2 GB / 2.3 GB.
    - Fix list: the three missions, the Chapter 2 clock, crashes and audio, phone, GPS, Ultimate Edition content,
      BuckMe, wanted level, wardrobe, stunt jumps, fishing.
    - "100+ fixes".
    - Close the game to update.
  - Dexerto (`https://www.dexerto.com/wikis/gta-6/update-patch-notes/`, reprints Rockstar's notes):
    - The Catering Truck reboot.
    - Xbox frame rate after resuming.
    - The weather wording.
    - The autosave warning.
  - Rockstar Support is not reachable from this environment (error-92). The owner independently verified the Title
    Update ID on Dec 6.
  - Left out on purpose:
    - "Hurricanes": we use Rockstar's wording instead.
    - Rollout waves: the timing comes from a dataminer.
    - Story detail beyond mission names and chapter numbers.

## Gate before deployment (all must pass, else HOLD and report; nothing is deployed)
1. **Map v2 independently validated.**
   - `studio.mapv2_release` logged ACTIVATED.
   - A separate live read-back passes after it: the EN `/guides/gta-6-map-leonida-places/` and ES `/es/guias/mapa-gta-6/`
     return 200 and serve the v2 map.
   - `python -m studio.sitecheck --live` is clean.
   - No open `site-down` / `site-check` issue.
2. **Buying-pages independently validated.**
   - That release's own receipt shows PASS.
   - A separate live read-back passes: both PS5 Pro pages (EN + ES) return 200 with the verdict box; the homepage link
     is present; affiliate destinations are unchanged.
3. **Official update information re-checked on deployment day.**
   - `python -m studio.sourcecheck access support.rockstargames.com www.rockstargames.com`. If Rockstar's support
     article is readable, quote the Title Update ID and the headline fixes from it directly.
   - `python -m studio.patchwatch`. If an update newer than 1.003 / 930.087.001 exists, HOLD: the page would be stale
     again on day one, so re-prepare instead.
4. **Download sizes re-checked.**
   - Re-run `python -m studio.sourcecheck quote <url> "<exact words>" --refresh` for the VICE size quote and the
     GamesRadar size quote. Both must still be found.
   - If either changed, update the numbers in both languages, or HOLD.
5. `git pull --rebase origin main` and `git apply --check docs/proposals/patch-notes-1003.patch`. If it fails, HOLD:
   never hand-merge under time pressure.

## Release steps
1. `git apply docs/proposals/patch-notes-1003.patch`. After gates 3 and 4 pass, set the "Last checked December 6" /
   "Revisado el 6 de diciembre" note in both patch-notes JSONs to the release day. The other dates are already
   2026-12-07: `modified` in both patch-notes JSONs, `LIVE_REVIEWED` and the three `NOTICE_ON` entries in
   `tools/site_guides.py`. If the release happens on another day, change those six dates to the release day too.
2. `python tools/site_guides.py` (expect `ok 48`).
3. Run the full tests. Check the 390 px mobile view of the two patch-notes pages and the two live hubs.
4. Commit with the trailer. Run `python -m studio.release studio`, then `python -m studio.release site`.
5. Read back live:
   - Both patch-notes titles.
   - The "latest update" FAQ answers.
   - The two live hubs: no "Black Friday" in "Coming up"; "Last reviewed" shows the release day; "1.003 (Nov 30)".
   - The Black Friday guide's past-tense wording.
   - `python -m studio.sitecheck --live` runs the Dec 6 audit checks on both hubs and both deals pages.
6. `python -m studio.sitecheck --live`. Record the correction with `studio.facts` (fact-corrections-traced).
7. Write this release's receipt (time, commits in both repos, read-back results) as a dated line in
   `content/learn/guide-launches.json` under `editorial-patch-notes-2026-12`. Report it in the next scheduled report.

## Rollback (this release only; Map v2 and buying-pages stay)
1. Revert this release's commit in vice-replay-studio (`git revert <sha>`).
2. Rebuild (`python tools/site_guides.py`).
3. Run `python -m studio.release studio` and `python -m studio.release site`.
4. Read back the old pages.
5. No force-push and no history rewrite.

## Other assets that name 1.002.002 (`python -m studio.facts impact "1.002.002"`)
- Public EN Short `jVcY1N4bBHU` (Nov 23): accurate when posted and doesn't claim to be the latest. No correction.
- ES episode `gta6-patch-notes-7-fixes` (unpublished): don't publish it as is.
- `KI-6wP_Jhik` (private) and the skipped Nov 25 Instagram carousel: no action.
