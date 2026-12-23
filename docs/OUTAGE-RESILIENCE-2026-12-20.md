# Production and publishing during a Claude allowance outage (investigation, Dec 20, 2026)

Owner Dec 20 (decision `dec20-ops-directive`, part 7): "Investigate how production and scheduled publishing can continue
during Claude allowance outages. Prioritize deterministic local automation for routine operations. Preserve quality,
copyright, cybersecurity and financial protections. No additional spending." This page is the investigation. It
changes nothing by itself. One step needs the owner's decision (where the YouTube keys may live), see "Decision needed".

## What happened (Dec 17-19)
Claude stopped Wed Dec 16 about 2:40 PM ET and returned at the Sun Dec 20 reset. Shorts already uploaded and scheduled
published on time (all 8 on Dec 17-18). All 4 Dec 19 slots were missed (lesson L-silent-worker-outage). The cause is
structural. Every scheduled job is a Claude session, and the 2-day fact re-check rule (unchanged, never weakened) caps
how far ahead a Short can be uploaded. **Any outage longer than about 2 days leaves gaps**, however many reserves we
have.

## Which routine work needs a language model and which doesn't

| Routine work | Today | Needs an LLM? | Deterministic path that already exists |
|---|---|---|---|
| Upload gate-approved Shorts for their slot (3:45 AM) | Claude routine | **No** | `python -m studio.spend upload` (gate evaluate, render check, upload, read-back; publock lease since Dec 20) |
| Fact re-check of booked Shorts within 2 days of the slot (2:04 AM) | Claude routine | **Partly** | `python -m studio.sourcecheck episode <slug> --refresh --apply` re-reads every source and machine-checks every quote. All quotes FOUND = re-checked; anything else = HOLD (stricter than today, never looser) |
| Re-render after a re-check (identical artifact) | Claude routine | No | `studio.reserve restore` (deterministic render, artifact hash compared) |
| Test run for the gate's 36 h tests_ok | Claude routine | No | `python -m pytest` (GitHub Actions `tests.yml` already runs it) |
| First comment on a newly public Short | Claude routine | No | `python -m studio.comments post` from the episode's approved `pinned_comment` |
| Instagram queue (4/day cap) | Claude routine | No | `python -m studio.instagram_upload --queue --drain 4` |
| Publication check (verify public on YouTube) | Claude routine | No | `python -m studio.approvals verify` |
| Website uptime, SSL, links, sitemaps | GitHub Actions | No | already independent of Claude |
| New Shorts (research, scripting, QA judgment) | Claude routine | **Yes** | none: covered by the reserve buffer (below) |
| Comment replies, 1:05 PM report, Spanish director | Claude routines | Yes | pause during an outage (nothing breaks) |

So the publishing chain (re-check, render check, gate, upload, first comment, verify) is already deterministic Python.
Only the *scheduler* is a Claude session. The fix is to give those exact commands a second, non-Claude scheduler.
Production of new Shorts can't be deterministic without lowering quality. The reserve buffer covers it instead: with 7
eligible reserves per language, a deterministic publisher keeps both channels at 2 Shorts a day for 3.5 days; with 10,
5 days. That's why the directive's reserve target and this investigation are the same plan.

## Options compared (no additional spending in any of them)

| | A. GitHub Actions fallback | B. Owner's Mac (launchd) | C. Keep Claude-only, pre-upload |
|---|---|---|---|
| Cost | $0 (public repo, standard runners) | $0 | $0 |
| Runs during a Claude outage | Yes | Yes, if the Mac is awake at night | Covers about 2 days, then gaps |
| YouTube keys stored | GitHub encrypted secrets in a **protected environment** (main branch only, never exposed to fork pull requests) | The Mac's keychain / a local .env (already the owner's machine) | Cloud environment only (as today) |
| Security risk | New credential location; anyone who can push workflow code to main could read them (today: the owner + our sessions, who already hold them) | Lowest new exposure; depends on Mac hygiene (Mac Maintenance) | None new |
| Reliability | Medium for the time of day: GitHub starts this repo's scheduled runs hours late and drops some (measured Dec 23, see "Measured timing" below; the Dec 20 guess here was "minutes at peak"); a run by hand (Run workflow) starts within seconds; schedules stop in repos idle 60 days | Depends on the Mac staying awake and online at 2-4 AM | Proven, but fails in any outage of more than about 2 days |
| Toolchain | Install ffmpeg, Kokoro, Piper, fonts and the HD map per run (cached) | One-time install on the Mac | n/a |
| Departments | Vice Replay Cloud Ops only | Touches Mac Maintenance (`audio-split-dec8`: separate departments) | n/a |

**Recommendation: A, as a fallback only.** It runs only when the Claude run for that night left no log line (the
ops-heartbeat already detects that). It uses the same commands, the same gates and the same publock lease, so it can't
double-upload even if both run. Option B is a good second fallback if the owner prefers keeping keys off GitHub.

## Safeguards the fallback would keep (all unchanged gates)
- The full gate on every item (`studio.approvals evaluate`): facts within 2 days, QA, 1080x1920 + audio, duplicates,
  slot in the future, switch on, tests on the current code. The fallback never edits a claim, never re-words, never
  publishes anything that isn't already AUTO_APPROVED for that slot.
- Fact re-check = machine quote check only. Any quote not FOUND, any source unreachable or any new contradiction ->
  HOLD, reported for Claude's next run. It is stricter than the Claude run, never looser.
- One uploader at a time: `studio.publock` lease on `claude/publish-lock` + stale-checkout refusal (built Dec 20) +
  the postguard duplicate check + YouTube reconciliation before any retry.
- Emergency stop and the per-language pause switches are honoured (they live in the repo).
- No spending possible: no Everygen, no paid API, no billing access in the workflow.
- No new publishing *platform*: the same official YouTube Data API uploads, at the same slots, under the same daily
  caps. TikTok stays manual; Instagram stays within 4/day.

## Decided (owner Dec 22): option A, built
Asked "If Claude is down, which backup publisher should run: GitHub Actions or your Mac?", the owner answered "Do what you think best" (decision `backup-publisher-dec22`). Built the same day: `python -m studio.fallback should-run|run` and `.github/workflows/publish-fallback.yml` (daily 5:50 AM EST, plus three retries since Dec 23: see "Measured timing", protected `publishing` environment, keys as encrypted secrets, publishing job only while the repository variable `PUBLISH_FALLBACK` is `on`). It only runs on a day Claude's publish run left no log line AND took no publish lock (the lock hold is pushed before Claude's first upload, so a run that uploaded and then died before logging keeps it out); its own line is `publish-run-fallback` (needs_owner), so the ops heartbeat still reports Claude's missing run. Reviewed the same day by two independent reviewers (safety + does-it-run); their fixes: lock-history check, fresh ops-alerts from GitHub main, stop if main moves mid-run, upload record read from spend-run.json (spend exits 0 on a failed upload), strict re-check before a reserve is placed, a refused placement leaves reserves.json as it was, timeouts that SIGINT the whole process group (spend releases its lock), upload time under the lock lease, log line written even on a crash, model cache saved after failures. To turn it off: set `PUBLISH_FALLBACK` to `off` or disable the workflow (Actions > publish-fallback > Disable). Not covered by the fallback: first comments, Instagram, comment replies, reports, new Shorts (the reserves cover those days).

Timing limit (Dec 22 independent review): a slot less than 20 minutes away is held, never uploaded late, so a fallback run that still has to upload today's 8:00 AM English Short must reach it by 7:40 AM ET; its `publish-run-fallback` line lists such a Short under held. (On the first outage day that Short is normally already up: Claude's run uploads 48 h ahead. See "Measured timing".) From Dec 29 the gate also needs each claim's quoted pages read again within 2 days (config `fact_reread_gate_from`); the fallback's machine re-check reads them, so nothing changes for it.

## Measured timing (Dec 23, upgrade scan CAL-2 / GHA-2 / GHA-1)
The Dec 20 table said GitHub delays scheduled runs "by minutes at peak". This repo's own run history (read-only
`gh api .../actions/runs`, Dec 1-22) says hours, and some runs never start:
- site-daily (cron 10:41 UTC) started 0.6-2.3 h late on Dec 1-17, then at 16:29, 15:36, 15:51, 19:57 and 17:40 UTC on
  Dec 18-22 (4.9-9.3 h late, 10:36 AM-2:57 PM ET).
- Across all workflows, Dec 18-22, GitHub began 0, 1 and 0 scheduled runs in the 10, 11 and 12 UTC hours (about 70
  cron slots fell in that window).
- ops-heartbeat (3 crons a day) ran about twice a day, 3-9 h late; its morning runs landed at 16:50, 15:57, 16:13 and
  20:20 UTC on Dec 18-21, none on Dec 22. site-functional ran 24 of 32 slots; site-uptime 73 of about 778 (about 9%),
  with a 9.8 h gap on Dec 21.
- Runs started by hand (workflow_dispatch) began their first job 2-11 s after creation (4 runs, Dec 22).
- publish-fallback itself had run once (by hand, Dec 22); its publish job (render, QA, upload) had never run on GitHub.

What that means for the backup (what it realistically saves):
- Claude's 3:45 AM run uploads 48 h ahead, so on the FIRST outage day that day's four slots are normally already
  scheduled on YouTube. A fallback run at any time that day (after 05:30 ET, before midnight ET), even 9 h late,
  uploads the next day's four slots in time.
- If every fallback start of a day is dropped (or fails), the next day's run must upload that day's own Shorts. Starting
  5-9 h late (about 10:30 AM-3 PM ET), it loses the 8:00 AM English slot, loses the 12:30 PM Spanish slot unless it
  starts before about noon, and reliably saves only the 6:00 PM English and 7:00 PM Spanish slots (the gate holds any
  slot under 20 minutes away; nothing is posted late).
- Reaching the 8:00 AM slot on such a day needs a trigger outside GitHub's scheduler: owner decision, $0 either way:
  the owner's Mac running `gh workflow run publish-fallback.yml` at 5:50 AM ET, or a free external cron holding a
  fine-grained token limited to Actions: write on this repo. Not built: it puts a credential or a job on a machine
  outside Vice Replay Cloud Ops.

Changed Dec 23 (no gate, slot, key or publishing rule changed):
- Retries: publish-fallback also starts at 13:20, 16:20 and 19:20 UTC (8:20 AM, 11:20 AM, 2:20 PM EST; an hour later
  in summer time), so at least one run per outage day is likelier. They protect against dropped runs, not lateness.
- `studio.fallback should-run` refuses any start before Claude's publish-run deadline (05:30 ET, read from
  config/operators.json like the ops heartbeat), unless forced by hand: a retry that GitHub starts after midnight ET,
  or an early dispatch, can no longer start before Claude's 05:30 ET deadline (a Claude run still rendering after 05:30 without the lock is the same window as before). A second run on the same day stays a no-op: the
  first run's upload step took the publish lock, and the lock history keeps every later run out.
- Rehearsal: `.github/workflows/fallback-rehearsal.yml` (Sun + Wed 14:40 UTC, and by hand) repeats the publish job's
  setup without keys, renders + QA-checks the next booked English and Spanish Short, re-renders the first reserve per
  language, runs `studio.fallback dryrun --recheck` from GitHub's network, prints the minutes per step and saves the
  model cache the publish job restores (only when complete; GitHub deletes a cache unused for 7 days). Problems open
  ONE issue labelled `backup-rehearsal`. It never uploads, commits or pushes.
- The publish job, the rehearsal and CI install the same hash-locked packages (`requirements-lock.txt`,
  `pip install --require-hashes`; regenerate with pip-compile when requirements.txt changes).
- Local measurement of the rehearsal (Dec 23, Claude's container, models already downloaded, no keys): render EN
  2.0 min, QA 0.2 min, render ES 1.0 min, QA 0.2 min, each reserve re-render 1.5 min, `dryrun --days 4 --recheck`
  0.2 min (109 of 120 quotes found; 3 Shorts would be HELD; it read the container's CACHED pages, so it says nothing about
  the runner, which starts with an empty page cache); 6.6 min in all, plus about 1 min of package install
  (fresh venv, hash-locked). GitHub's runner times come from the first rehearsal run (its run summary and the
  `backup-rehearsal` issue); a cold first run also downloads about 1 GB of voices, speech models and HD pictures.
- First GitHub rehearsal (Dec 23, run 51245526565, cold: no model cache yet): RESULT OK, job 13 min. Checkout 0.6 min,
  ffmpeg 0.2, locked install 0.3; render EN 2.5 min, QA 0.2, render ES 1.1, QA 0.3; test suite with the models 3.6 min
  (1428 passed, 47 skipped); dry-run 0.2; reserve re-render EN 1.7 + QA 0.1, ES 1.8 + QA 0.2; 11.7 min of steps. Model
  cache saved (~468 MB, key publish-models-v2-...). FINDING: from GitHub's network the machine re-check found 95 of 120
  quotes (here 109 of 120), so on an outage starting that night the backup would HOLD all four EN Shorts of Dec 24-25
  and three of the four ES ones (game8.co, videogameschronicle.com, xbox.com pages). The same Game8 page read from
  Claude's container the same hour had both quotes, so the pages most likely refuse or vary for GitHub's runners; the
  dry-run now says which pages could not be read there ("unreadable") versus read without the quote. CONFIRMED by the
  second rehearsal (run 51249223297, warm cache, 12.5 min of steps, green): every missing quote is on a page GitHub's
  runner could not read: game8.co (HTTP 202 challenge), kotaku.com + videogameschronicle.com (bot-protected),
  www.xbox.com (301); no page was read without its quote. Round 2 scan correction: the xbox.com Seagate product page
  is RETIRED (301 without a Location header, an empty app shell, from every network), so it was not a GitHub block;
  the Dec 25 Xbox storage Short now quotes Xbox Wire's 2020 guide for that claim (3/3 quotes found). The real
  GitHub-side blocks are game8.co (87 of 481 quotes in the pipeline on Dec 23), kotaku.com and VGC. HOLD is the
  designed fail-safe (decision backup-publisher-dec22: every quote found, else HELD); any change to that rule is the
  owner's decision.

## Decision needed (owner) - ANSWERED Dec 22, kept for the record
May the fallback store the YouTube EN + ES upload keys (and optionally the Instagram key) as GitHub encrypted secrets
in a protected "publishing" environment of the studio repo, used only by a fallback workflow that runs when the
Claude 3:45 AM run is missing? If no: option B on the Mac, or stay with C and accept gaps after about 2 days. Until
the owner answers, nothing is built that holds or uses keys outside the cloud environment.

## What can be done now without that decision (routine, no keys, no publishing)
1. Keep reserves at 7, then 10, per language (directive part 2): it is the outage buffer either way.
2. Before a known low-allowance week: pause discretionary work first, keep the 2:04 AM and 3:45 AM runs (lesson
   L-silent-worker-outage).
3. A dry-run of the deterministic chain (machine re-check + evaluate, no upload) to confirm it would have covered Dec 19
   from the reserves held then. It can run inside a Claude session first, then inside the fallback once approved.

## Measures
- Slots missed per outage day (Dec 19: 4 of 4). Target with a fallback: 0 while reserves last.
- Reserve days of cover per language = eligible reserves / 2.
- Fallback runs: count, items uploaded, items held (by reason). Any held item is reviewed at Claude's next run.
