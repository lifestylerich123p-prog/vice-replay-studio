# Backups and restore (owner Nov 30: "GitHub repositories alone must not be treated as complete production backups")

Report-only audit, Dec 1, 2026 (1:35 PM maintenance run). Proposals below are for the owner: nothing here was set up
without approval.

## Where each asset lives

| Asset | Copies | Restorable? | Gap |
|---|---|---|---|
| Studio code, config, episodes, content/learn state (queue, approvals, task ledger, registries) | GitHub (public repo, every push via studio.release) + this container | **Yes**: restore test below | Single remote; public repo means private items can't live here (by design) |
| database/vice.db (SQLite, 1 file) | GitHub (tracked) + container | **Yes** (integrity ok from a clone) | Same remote as above |
| Official media used in videos (media/official 175, media/trailer 32) | GitHub + container; originals on rockstargames.com | Yes | none |
| media/official-hd (4K originals, 195 MB) | container only (git-ignored) | Re-downloadable from Rockstar's official downloads page | Re-download takes manual work; low risk |
| Voice lines (media/voice 137 files incl. paid Everygen lines; media/voice-local 101) | GitHub + container | Yes | Paid lines are only in GitHub: a 2nd copy would protect money already spent |
| Renders (output/, 3.7 GB) | container only (git-ignored) | Published/scheduled: on YouTube. Unpublished: regenerable from episodes + media (~1-2 min each, $0 local voices) | Regeneration needs this pipeline; fine |
| Owner gameplay (media/gameplay/raw, 6 folders) | Owner's Drive "Vice Replay Gameplay" (originals) + container copy | Yes, from Drive | none (Drive is the master) |
| content/revenue/*.json (private earnings snapshots) | container only (git-ignored on purpose: public repo) | **No** if the container is lost | **Gap** |
| Private business record (Drive doc "Vice Replay — website business record (private)") | Owner's Google Drive | Yes (Drive) | Drive's own version history only |
| vicereplay.com build | GitHub (site repo) + live host | Yes, and regenerable from the studio repo (tools/site_guides.py) | none |
| Secrets: YouTube OAuth refresh tokens, Cloudflare/API keys | environment variables / network secrets of the Claude environment | Not from GitHub (by design); re-issued by the owner if lost (tools/youtube_auth.py) | Owner keeps them in the Google/Cloudflare accounts; no file copy should exist |
| Private denylist (~/.config/vice-replay/denylist.txt) | container only | **No** | **Gap** (small file; contents private) |
| Source page cache (output/source-cache) | container only | Regenerable by re-fetching (studio.sourcecheck); stamps/sha are in git | none |

## Restore test (Dec 1, 1:56 PM ET): PASSED
Fresh `git clone --depth 1` of origin (commit 5d49305) into a temp directory, never the live checkout:
- clone: 14 s; all checks below ran in well under a minute
- `PRAGMA integrity_check` on database/vice.db: **ok**
- every JSON under content/learn (recursive) and config: **94 files, 0 errors**
- `python -m studio.brief` from the clone: ran; showed the next slots (EN jewelry 6 PM, Dec 2 four slots) and all 9 holds
- `pytest tests/test_autonomy.py` in the clone: **7 passed**
- approved_queue.json, approvals.json, task-ledger.json: **identical** to the live checkout
- **Not restorable from GitHub:** unpublished renders (regenerable), media/official-hd (re-downloadable), content/revenue
  snapshots, the private denylist, environment secrets/tokens.
The temp directory was deleted afterwards.

## Font-dependent tests (run locally with the site checkout present)
`pytest tests/test_walkthrough.py -rs`: 16 passed; `test_thumbnail_uses_our_ui_only` **ran and passed** (not skipped).
GitHub "tests" workflow: latest run in progress on 5d49305 at check time; the two before it were cancelled because newer
pushes superseded them; last completed run (17:41 UTC) green.

## Disk (Dec 1)
18 GB free of the allowance (doctor: 18.4 GB); output/ 3.7 GB (largest: output/opendata 691 MB), media/ 430 MB. Nothing over
budget; nothing deleted.

## Proposals for the owner ($0, not done)
1. **Weekly private copy to Drive**: once a week, copy content/revenue/*.json and the private denylist into the owner's
   private Drive folder (Creator HQ) through the existing Drive connector, as a new dated file each time (no overwrite).
   Covers the two gaps that GitHub can't hold because the repos are public.
2. **Paid voice lines second copy**: one-time upload of media/voice/*es* paid Everygen lines to the same private Drive
   folder (money already spent; GitHub is their only copy today).
3. Keep secrets out of files entirely (current practice); if a token is lost, re-issue it from the account.
