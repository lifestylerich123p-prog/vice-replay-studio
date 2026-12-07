# Usability release (3 site patches): prepared, NOT deployed (Dec 7, 2026)

**Owner request:** Dec 7 "Site release and growth directive" #1 (decision `site-release-growth-dec7`): after the
correction-only release verified live, prepare the three usability improvements as a SEPARATE release.
Deploying it needs the owner's go, then `python -m studio.release site`.

**What it is:** one combined patch, `docs/proposals/usability-release-dec7.patch` (338 lines), made from:
- `map-touch-targets.patch`: 44 px touch targets on phones (receipt: `map-touch-targets-RECEIPT.md`);
- `map-layers-count.patch`: the Layers count (receipt: `map-layers-count-RECEIPT.md`);
- `progress-cls.patch`: progress-page layout stability (receipt: `progress-cls-RECEIPT.md`).

## Checks done (Dec 7, on main 70d821c, after the correction release d8639ec)
- **Applies:** all 3 patches apply cleanly together on current main; the combined patch passes `git apply --check`.
- **Tests:** 44 passed in an isolated worktree:
  - the 3 new test files;
  - `test_sitecheck.py`;
  - `test_build_isolation.py`.
  
  The full suite runs inside the release gate.
- **Preview build:** the site was built into a temporary copy (no git; the real checkout was not touched).
  - Pages that change:
    - EN + ES map guide;
    - ES secrets guide (it embeds the map);
    - EN + ES progress pages;
    - `js/vr-map-v2.js`;
    - sitemap lastmod for those pages.
  - The cut Moses claim: 0 files carry any of its recorded wordings.
  - Not in the patch: the og images and sitemap dates differ only in the preview copy. The copy has no HD photo
    folder (`media/official-hd/` is untracked) and no git history. The real build runs in the real checkout, where
    neither differs.
- **Also ships with it:** 2 landing-page titles held out of the correction release, kept in the site checkout stash
  "held for the next release":
  - `/v/gta6-interactive-map-howto-es/`;
  - `/v/gta6-sell-cars-where/`.

  Both come from the current Short titles.

## Release steps (only after the owner's go)
1. `git apply docs/proposals/usability-release-dec7.patch`.
2. Commit in the studio repo, then `python -m studio.release studio`. The full test suite runs here.
3. `git -C ../vicereplay-site stash pop`: the 2 held landing pages.
4. `python tools/site_guides.py`: build.
5. Check that the site diff holds only the pages listed above.
6. Commit the site.
7. `python -m studio.release site`.
8. Live read-back:
   - each changed page returns 200 and is byte-identical to the commit;
   - phone checks of the map (iPhone 13 / SE, Pixel 7) and of the progress page;
   - test runs never count as visits: `vr-no-count` set, cloudflareinsights and `/e/` blocked, no `/v/` requests.

## Rollback
Revert the site commit and run `python -m studio.release site`. To keep the studio repo in step, revert the studio
commit with a gated release too. No history rewrite.
