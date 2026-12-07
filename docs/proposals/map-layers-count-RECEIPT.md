# Layers count during a search: proposed site patch (Dec 7, 2026; NOT deployed)

**Owner request:** Dec 7, "Successful release and growth phase", Phase 1: "Correct the Layers count during active
searches." The patch is ready off `main`. Deploying it needs the owner's release authorization and
`python -m studio.release site`.

- **Patch:** `docs/proposals/map-layers-count.patch` (108 lines).
- **Files:**
  - `site/assets/vr-map-v2.js`;
  - `tests/test_map_layers_count.py` (new).
- **Independent:** it applies alone or with the other two Dec 7 patches (`git apply --check`, both ways).

## The bug (live site 5d74563)
- The panel button always said "☰ Layers & search (52)".
- That stayed true even when a search or a layer filter showed fewer pins. Examples:
  - "crab" showed 1 pin;
  - "zzqqxx" showed 0 pins;
  - with the first layer off, 40 pins were shown.

## The fix
- `layersLabel(shown)` returns "(52)" when every pin is shown and "(n/52)" when fewer are shown.
- `refresh()` already walks every pin, so it now counts the pins on the map and updates the button.
- Nothing else changes:
  - saved progress;
  - storage keys;
  - pin ids;
  - `#anchor` links;
  - the service worker.

## Browser check (`layers.js`; iPhone 13 + 1366×768 laptop; EN + ES)
Steps checked:
- search "crab";
- search "tattoo";
- a search with no match;
- clearing the search;
- turning the first layer off and on;
- the label still fits its button.

| Build | Result |
|---|---|
| Live baseline (5d74563, served locally) | **16/32**: every search and filter step fails |
| Patch alone | **32/32** |
| All three Dec 7 patches together (site-g) | **32/32** |

Also on the stacked build:
- `tools/map_v2_check.js`: 19/19.
- The existing map and progress tests: 79 passed, 3 skipped.

Test runs never count as visits:
- `vr-no-count` is set;
- the beacon and `/e/` are blocked;
- no `/v/` path is requested.

## Rollback
`git revert` the site commit, then `python -m studio.release site`.
