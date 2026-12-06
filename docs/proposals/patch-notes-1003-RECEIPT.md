# Patch-notes correction for Title Update 1.003 (prepared, NOT applied)

Prepared Dec 6, 2026 (owner: "Prepare the existing patch-notes page correction for the next authorized editorial
release. Keep Monday's Map v2 and buying-pages releases separate."). Patch: `docs/proposals/patch-notes-1003.patch`
(applies cleanly to main as of Dec 6). It is NOT part of the Dec 7 Map v2 release or the buying-pages release.

## What it changes
- `site/guides/gta-6-patch-notes.json` (EN `/guides/gta-6-patch-notes/`) and `site/guides/gta-6-notas-del-parche.json`
  (ES `/es/guias/gta-6-notas-del-parche/`): rewritten around update **1.003.000 = Title Update 930.087.001 (Nov 30,
  2026)**. Covers the fixes players notice, a "stuck on a mission" checklist (Catering Truck restart) and the download
  size. The 1.002.002 fixes are kept as "the update before it", and the no-60-FPS section is kept. Sets `modified`
  to the release day.
- `tools/site_guides.py`: the five "latest patch is 1.002.002" lines now say 1.003 (Nov 30). They are on the launch
  checklist, the launch-day survival guide, the ES launch guide, and the EN and ES live hubs.
- The site build also regenerates og/thumbnail images, sitemaps, feeds and search indexes. Related-card order changes
  on about 6 pages because the guide's modified date changes. That is expected.

## Evidence (claim level, read directly Dec 6; quotes machine-checked with `studio.sourcecheck quote`)
Three independent pages were read directly. Rockstar Support itself is not reachable from this environment (error-92).
The owner independently verified the Title Update ID on Dec 6.
- VICE (`https://www.vice.com/en/article/gta-6-update-1-003-000-patch-notes/`)
  - Title Update 930.087.001.
  - 1.178 GB on PS5 and 2.34 GB on Xbox Series X|S.
  - Shown as version 1.003.000 on PS5.
  - Stunt Jump reward.
- GamesRadar+ (`https://www.gamesradar.com/games/grand-theft-auto/gta-6-update-patch-notes/`)
  - Title Update 930.087.001, about 1.2 GB / 2.3 GB.
  - "just corrects a few existing issues".
  - Missions named: Missing Tourists, It's a Date, Catering Truck.
  - Chapter 2 time of day.
  - Crashes, black screens and audio.
  - First person after using the phone.
  - GPS.
  - Ultimate Edition content.
  - BuckMe interest.
  - Wanted level without witnesses.
  - Wardrobe.
  - Stunt jumps.
  - Fishing.
  - "100+ fixes".
  - Close the game to update.
- Dexerto (`https://www.dexerto.com/wikis/gta-6/update-patch-notes/`, reprints Rockstar's notes)
  - Rebooting resolves Catering Truck.
  - Xbox frame rate after resuming.
  - Weather stuck or changing very rapidly.
  - "unable to autosave" warning.

Result: 23 of 23 quotes found on the pages.

Left out on purpose:
- "Hurricanes": VICE's intro mentions them, but Rockstar's wording is weather stuck or changing very rapidly. We use
  Rockstar's wording.
- PS5 rollout waves: these come from a dataminer.
- Story detail beyond mission names and chapter numbers.

## Other assets that name 1.002.002 (`python -m studio.facts impact "1.002.002"`)
- Public EN Short `jVcY1N4bBHU` (Nov 23, "7 fixes"): accurate when published and it doesn't claim to be the latest.
  No correction is needed. An optional dated pointer line in its description is an owner decision.
- `episodes/gta6-patch-notes-7-fixes.json` ES (unpublished): don't publish it as is.
- `KI-6wP_Jhik` (private) and the skipped Nov 25 Instagram carousel: no action.

## Noticed, not in this patch (separate accuracy item)
- The EN and ES live hubs still show "Black Friday until Nov 30" in "Coming up".
- The last line in `site/live.json` is dated Nov 30.

## Release steps (only after the editorial release is authorized)
1. Re-check the facts if the release is more than 2 days after Dec 6. Re-run the quote checks:
   `python -m studio.sourcecheck quote <url> "<exact words>" --refresh` for the quotes above.
   Then check `python -m studio.patchwatch` for anything newer than 1.003.
2. `git pull --rebase origin main`, then `git apply docs/proposals/patch-notes-1003.patch`.
3. Set `modified` and the "Last checked" / "Revisado" note in both JSONs to the release day.
4. `python tools/site_guides.py` (expect `ok 48`). Check both pages and the five changed lines.
5. Commit with the trailer. Run `python -m studio.release studio`, then `python -m studio.release site`.
6. Read back the live pages (titles and the "latest" FAQ answers). Run `python -m studio.sitecheck`.
   Append the correction with `studio.facts` (fact-corrections-traced).
7. Rollback: revert the release commit in each repo and release again (no force-push, no history rewrite).
