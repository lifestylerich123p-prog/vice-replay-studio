# Progress page layout shift: proposed site patch (Dec 7, 2026; NOT deployed)

**Owner request:** Dec 7, Phase 1: "Reduce progress-page layout shift below 0.1." The patch is ready off `main`.
Deploying it needs the owner's release authorization and `python -m studio.release site`.

- **Patch:** `docs/proposals/progress-cls.patch` (105 lines).
- **Files:**
  - `tools/site_guides.py`;
  - `tests/test_progress_cls.py` (new, 4 tests).
- **Independent:** it applies alone or with the other two Dec 7 patches.

## Cause
- On `/progress/` and `/es/progreso/`, the static page draws first.
- When `/js/vr-progress.js` arrives, the dashboard (`#vr-me`) fills in and pushes the rest of the page down.
- How we measured it:
  - The live audit's lab number was CLS 0.194 (EN) and 0.178 (ES).
  - We reproduced it locally by delaying the script by 400 ms and by 1500 ms, as on a slow phone.

## The fix
- **Before the dashboard:** a 3-line inline script (`PROGRESS_HOLD`) adds `vrme-pre` to `#vr-me`.
- **What `vrme-pre` does:** it reserves the dashboard's space with
  `#vr-me.vrme-pre:not(.vrme-on)::before{height:100vh}`.
- **When the dashboard draws:** it adds `vrme-on`, and the placeholder disappears in the same frame.
- **If the script never runs** (blocked, offline without cache, an error): the hold is released on `load`, so the page is
  never left blank.
- **The hold itself:** it reads no storage and makes no network request. A test checks this.

## Results (`cls.js`; 12 profiles: iPhone 13, Pixel 7, desktop × EN/ES × new/returning visitor)
| Build | Script delayed 400 ms | Script delayed 1500 ms |
|---|---|---|
| Live baseline | worst **0.194**: desktop EN 0.194, ES 0.178 | worst **0.194**: also Pixel 7 EN 0.088 |
| Patch | worst **0.008** | worst **0.008**: Pixel 7 EN 0.007, ES 0.001 |
| All three patches together | 0.008 | 0.008 |

Other checks:
- **Fallback:** with the script blocked, the hold is released on load and the static page shows (`fallback.js`).
- **Progress preservation** (`tools/live_audit.js` progress section, on the stacked build): **9/9**. The 9 checks:
  - progress made on the previous live version (`--old`) is kept;
  - pre-v2 migration;
  - a bad backup file is refused without changes;
  - storage blocked;
  - storage full;
  - corrupt saved data does not crash;
  - the slow-4G Android progress page.
- **No storage changes:** storage keys and the data format are unchanged. The service worker needs no version bump,
  because navigations are network-first.

## Rollback
`git revert` the site commit, then `python -m studio.release site`.
