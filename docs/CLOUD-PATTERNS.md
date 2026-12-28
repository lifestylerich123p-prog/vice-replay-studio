# Cloud operations patterns (Vice Replay Studio)

This page lists the techniques this studio uses to run a daily media operation from cloud Claude Code sessions, so
other departments can reuse the ideas. Each entry gives the problem, how it works here (with the file that does it),
what carries over, and its limits or the lesson behind it. Everything below already exists and is in use.

**Status: documentation only. Nothing here was migrated, changed or re-run to write it.** It does not describe the
Maintenance department's cloud experiments or its heavy-run window; where our docs point to them, this page says so.

## The setup in brief
- Sessions run in short-lived cloud containers with a fresh clone; anything not committed can be gone at the next run.
- Roles: a main control session (supervisor: hard problems, the one daily report, jobs that need connectors or website
  push), an ops worker session on a cheaper model (routine jobs by name, `docs/OPS-JOBS.md`), a daily helper session
  that writes only to its own branch, and fresh one-off sessions for report-only jobs. GitHub Actions runs CI and
  website monitoring with no AI session. The repo is public: state, rules and logs live in it; secrets never do.

## 1. Remote execution

### 1.1 The repo is the shared state
- **Problem.** Each session has its own container and its own copy of the files. Nothing else is shared.
- **Here.** Every job starts with `git pull --rebase` and ends, only if something changed, with
  `python -m studio.release studio` (`docs/OPS-JOBS.md`). Queues, approvals, the task ledger, upload registries, the
  emergency stop and the decision registry are JSON files under `content/learn/` and `config/`. Append-only logs
  (`content/learn/*.jsonl`) use `merge=union` in `.gitattributes`, so two sessions adding lines don't conflict. Reuse:
  no database or message bus to run, and git gives history and an audit trail.
- **Limits.** Concurrent edits to one JSON file still conflict: twice a pull with `--autostash` left conflict markers
  that `git add -A` staged (`L-autostash-conflict-markers`, still open); `.githooks/pre-commit` now refuses them. Plain
  `--rebase` flattens an unpushed local merge, so jobs use `--rebase=merges` then (`L-rebase-flattens-merge`).

### 1.2 Supervisor plus worker, one executor per job
- **Problem.** Routine jobs run inside the long main conversation re-read a large context every time.
- **Here.** Routine jobs run in an ops worker session with the same tools, gates and permissions (decision
  `ops-worker-authorized`, `config/decisions.json`). Each job exists once in the scheduler; `studio/tasks.py`,
  `studio/postguard.py` and the upload registries stop duplicates. A job reports one JSON line
  `{at, job, by, what, needs_owner}` in `content/learn/ops-alerts.jsonl`, which `studio.status` prints in the single
  daily report. A routine failure is recovered once; a second failure is logged and the job stops. Reuse: a cheap
  executor for runbook steps, a stronger supervisor for judgment, joined by one log file.
- **Limits.** Sessions reach different things: mail and one analytics connector exist only in the main session, and the
  worker's request for push access to the website repo was refused, so those jobs stay there. Widening who may post is
  the owner's call (`L-helper-posting-scope`). Read-only jobs may use a shallow clone of a public repo, never commit.

### 1.3 Helper runs save to their own branch with a manifest
- **Problem.** On Nov 26 the daily run fired into a fresh session with no repo attached; every push got 403 and the work
  could be lost with the container (`studio/runsafe.py` docstring).
- **Here.** `studio/runsafe.py`. `preflight` checks read and push (`git ls-remote`, `git push --dry-run`) without
  changing anything. `checkpoint` commits on `claude/<run>-<date>`, writes `content/runs/<run>-<date>.json` with a
  SHA-256 per file and pushes; network errors retry after 2, 4, 8 and 16 s, an auth refusal is not retried and is
  recorded as BLOCKED. `recover` pushes earlier run branches that never reached GitHub; the main session reviews with
  `inbox` and `merge` (no fast-forward; refuses if a file differs from its manifest hash). The run now fires into a
  persistent helper session that has the repo. Reuse: unattended work lands as reviewable files, not a transcript.
- **Limits.** Fresh scheduled sessions must request push access up front (`L-scout-push-refused`). A refusal is
  reported, never worked around.

### 1.4 A cross-session lock on a git branch
- **Problem.** Two sessions paid for the same generated voice line in the same minute (`L-everygen-double-spend`); a
  written rule did not stop it.
- **Here.** `studio/everygen_claim.py`. The ledger is one file on a dedicated branch. A claim is a commit built on the
  ledger head and pushed without force, so when two sessions claim at once the remote accepts one; the other re-reads,
  sees the claim and stops (up to 8 rounds). An unreachable remote means no claim and no spend (fails closed). A
  `PreToolUse` hook in `.claude/settings.json` (`onFailure: block`) blocks every paid tool call unless this session
  holds a claim from the last 60 minutes; a stale claim can be taken over after 3 hours; billing tools are always
  blocked. Race test: `tests/test_everygen_claim.py::test_race_exactly_one_wins`.
- **Reuse and limits.** "Only one of N agents may do X" with nothing but a git remote. Needs the remote; only tools
  named in the hook's matcher are guarded.

### 1.5 Ask the system of record before acting
- `studio/postguard.py` reads the committed upload registry on every remote branch and the platform's own upload list
  (scheduled and private included) before posting; for Instagram, the account's latest posts and today's real count.
  It came from a video uploaded twice (`L-duplicate-upload`). Reuse: check the platform, not a cache.

### 1.6 Operator handoff between AIs (Dec 13)
- **Problem.** On Dec 12 the ops worker hit the weekly plan limit and its jobs stopped silently for ~22 hours; the
  main session draws on the same allowance, so "another Claude session" was no failover.
- **Here.** `studio/handoff.py` (docs/AI-ORCHESTRATION.md): the 1.4 git-branch lock extended with fencing leases,
  ordered checkpoints, side-effect keys, shared allowance pools and routing to free operators (GitHub Actions,
  GitHub Models). `ops-heartbeat.yml` flags a scheduled job with no log line by its deadline and dispatches
  `handoff-resume.yml` for stalled tasks. Tests: `tests/test_handoff.py` (exhaustion, crash takeover, concurrent
  claims, unavailable provider, stale balance, permission failure, duplicate effect).
- **Reuse and limits.** Needs only git and Actions; remaining Claude allowance is not readable, so exhaustion is
  detected when a run fails or is marked.

## 2. Scheduling

### 2.1 One register, thin triggers, reversible changes
- **Problem.** Prompts stored on a scheduler drift from the rules they were written under.
- **Here.** `docs/AUTOMATION.md` lists every job with its time, session, what it may do and an audit note. When a rule
  changes, every job that mentions it is updated in the same session, then the register; numbers live once in config
  (`config/channel.json` slots and caps). The Nov 26 audit checked each job for frequency, approval wording, budget
  assumptions, deprecated commands, duplicates and timezone, and fixed several; report-only jobs can never pause a
  channel or change slots. Worker triggers say only `Run job "<name>" from docs/OPS-JOBS.md`; the steps live in git
  (`docs/OPS-JOBS.md`, `docs/PUBLISH-RUN.md`, `docs/NIGHTLY-PREP.md`). The Dec 7 consolidation disabled jobs instead of
  deleting them, wrote down each rollback, confirmed nothing depended on a job before deleting it, and booked a check-in
  to re-enable a job at once if its work was not done.
- **Reuse and limits.** A job change is a reviewed commit with a rollback. The register is kept by hand, and one
  trigger's prompt could only be edited from the worker's own conversation.

### 2.2 A durable task ledger: skip, resume, back off
- **Problem.** A follow-up check repeated work that had finished minutes earlier.
- **Here.** `studio/tasks.py` keeps `content/learn/task-ledger.json` (atomic writes). A task done with the same input
  hash is skipped; one "running" for more than 90 minutes counts as interrupted and resumes from its checkpoint; a
  failed one waits 5, 10, 20 then 40 minutes, up to 4 attempts; an unfinished dependency means wait, and
  `next_runnable` picks the next allowed task. `studio/wakeup.py` makes each post-publication step a task, so a repeat
  run makes no API calls (`tests/test_autonomy.py`). Reuse: idempotent jobs without a job server.
- **Time budgets.** The 3:45 AM run hit its command timeout re-rendering videos due weeks later
  (`L-worker-timeout-spend`). `studio/spend.py` now handles only slots within 48 hours and stops starting new items
  after `--budget-min` (default 20 minutes; the command limit is about 25), never mid-upload; a re-run resumes.

### 2.3 Exact-time one-shots; late is recorded as late
- **Problem.** A daily poll reached a 24-hour checkpoint 13.8 hours late (`docs/OPS-JOBS.md`, tracker-promo).
- **Here.** One-shot triggers fire at each checkpoint's exact time plus 10 minutes; a reading more than half its age
  late is marked MISSED, never back-filled. The publish run books one wake-up per slot and lists existing triggers
  first, so no slot gets two. Recurring jobs use `CRON_TZ=America/New_York`; one-shots are stored in UTC; weekdays in
  reports come from code, not typing (`L-weekday-by-hand`).

## 3. Deployment

### 3.1 One gated push path, one release at a time
- **Problem.** A test was pushed without the fix it tests; the suite had run on uncommitted files
  (`L-release-untested-commit`).
- **Here.** `studio/release.py` is the only way to push (decision `push-through-release`). In order: decision registry
  valid, no uncommitted code, sync with the remote, fast-forward the sibling site checkout if clean, tests, security
  scan, artifact checks (tracked JSON parses, Python compiles; for the site, `studio.sitecheck` 0 problems), push, then
  confirm the remote branch points at the pushed commit. The first failure stops everything after it; a crashing check
  counts as failed; pushes are never forced. A kernel file lock (`fcntl.flock`) allows one release per machine and
  never goes stale after a crash; across machines the later unforced push is refused.
- **Lessons.** `L-site-release-uncommitted` (PASS printed while built pages sat uncommitted) and
  `L-stale-site-checkout` (a stale sibling checkout failed tests the live site passes) each added a step. CI
  (`.github/workflows/tests.yml`) re-runs the suite in a clean runner on every push; a red run there went unnoticed for
  about 5 hours (`L-ci-red-unnoticed`), so the end-of-day health check now reads the Actions results.

### 3.2 Test results bound to a code hash
- `studio/approvals.py` records the last run in `content/learn/tests_status.json` with a hash of the Python files in
  `studio/` and `tools/`. A push touching code, tests, hooks or config runs the full suite; a data- or docs-only push
  may reuse a passing run on identical code from the last 36 hours. A test run fails if it changed the sibling website
  checkout. Reuse: skip redundant runs safely, never across a code change.

### 3.3 Switch, backup, read-back, automatic rollback
- `studio/mapv2_release.py activate` ran a dated website release unattended: refuse before the date, re-run every
  mandatory check, back up the live site, flip one config switch (`config/map-v2.json`), release both repos, wait up to
  15 minutes for both language versions to serve. A failure before the push keeps the current site; after it, restores
  it. Never retried more than once a day (`docs/OPS-JOBS.md`). Lesson `L-release-state-test`: a test that asserted the
  pre-release switch state caused a rollback; it now checks both positions. Reuse: a written failure path on each side
  of the point of no return.

## 4. Recovery

### 4.1 State lives in files; every session start prints it
- **Problem.** A context compaction or restart loses what the conversation knew.
- **Here.** A `SessionStart` hook in `.claude/settings.json` runs `tools/install_hooks.sh`, `python -m studio.brief` and
  `python -m studio.decisions --brief`; `tools/install_session_hooks.py` adds the same hook for sessions rooted above
  the repo. The brief is local and deterministic (no API calls): emergency stop, publishing switches, next slots,
  holds, unfinished tasks, recent corrections. Permissions, limits and gates come only from files and code gates
  (decision `context-compaction-dec5`); `python -m studio.brief --save` rewrites `docs/STATE.md`. The decisions block
  stays under 6,500 characters: as rules grow each line gets shorter (to a floor) instead of the output growing, and
  state prints first so a truncated preview keeps it (`tests/test_state_recovery.py`).
- **Reuse.** Any agent can recover by reading files, if the files are complete and the brief stays small.

### 4.2 Versioned decisions with enforcement pointers
- `config/decisions.json` and `studio/decisions.py`: each rule has an id, project, start date, source and the path that
  enforces it; `--check` fails if that path disappears. An edit without a version bump changes the hash and the release
  refuses to push. Only rules sourced to the owner are accepted. `docs/CONTINUITY.md` section 1 is generated from it.
  Reuse: written policy that cannot silently drift from the code that enforces it.

### 4.3 Records instead of large files; rebuild and compare
- **Problem.** Rendered videos are too large for git and vanish with the container.
- **Here.** `studio/reserve.py` commits a small record per ready video (`content/learn/reserves.json`): episode hash,
  evidence state, assets, render command, artifact SHA-256. `restore` re-renders and records whether the hash matched.
  `place` verifies, restores if missing, re-checks facts, takes the slot, evaluates that exact file at that slot, then
  makes one atomic queue write and a read-back, journaling each phase in `content/learn/reserve-journal.jsonl`, so an
  interrupted run can simply run again. `docs/BACKUPS.md` records a restore test from a fresh clone.
- **Limits.** The module calls renders deterministic, but `docs/OPS-JOBS.md` notes they are not byte-identical across
  fresh environments, so the gate always re-evaluates the new file.

### 4.4 Fingerprinted approvals, reconcile before retry, one emergency stop
- `studio/approvals.py`. `spec_hash` binds an approval to the content: any change to the script, cards, sources,
  description, pinned comment or a voice file means evaluate again (per language, only that language's inputs plus
  shared facts). After a failed or timed-out upload the platform is asked first (`reconcile`): found means record it,
  not found means the same checked package may be sent once. Two failures in a row switch that channel's
  auto-publishing off with the reason (`upload_result`). Nothing is re-uploaded automatically
  (`no-automatic-reupload`); "published" means the platform reports it public (`published-means-public`).
- `studio/safety.py`: `write_json` writes a temp file in the same folder, fsyncs, then `os.replace`s. One committed stop
  switch (`python -m studio.safety stop "why"`) is checked by every posting path; per-channel pauses stay separate.

### 4.5 Lessons with enforced checks
- `content/learn/lessons.json` and `studio/lessons.py`: each lesson records what happened, the root cause (confirmed or
  suspected), the correction and its prevention (a test, code guard, gate or process step). `tests/test_lessons.py`
  fails if a named check disappears; a repeat reopens the lesson; `python -m studio.lessons brief <area>` is read before
  work in that area. Reuse: post-mortems that cannot quietly stop applying.

## 5. Resource management

### 5.1 Cheapest capable tool first
- Decision `master-autonomy-efficiency`: deterministic code, then cached verified results, existing assets, local
  models, smaller models; strong models only for architecture, hard factual conflicts and security. Conservation mode
  (`docs/OPS-JOBS.md`): a job with nothing new ends with one log line and no analysis. A specialist session takes work
  only through a task file (`docs/FABLE.md`), never through chat messages that load context it does not need.

### 5.2 Measure (never present an estimate as fact) and prune on a schedule
- `studio/usage.py` sums the usage blocks in local transcripts by day, model and kind (main or subagent), drops
  messages written twice, and reports tokens, not money. Account-level usage comes only from the owner's readings, with
  threshold bands and lists of deferred and continuing work (`content/learn/usage-budget.json`). Paid-provider
  balances show as verified (with read time) or UNVERIFIED and are reconciled against the claim ledger
  (`studio/credits.py`). `studio/quota.py` logs every call the uploader makes, learns the usable daily API limit
  (raised by clean days, pinned by a "quota used up" error), keeps a 500-unit margin for runs in other containers, and
  sets a priority order for when units run short.
- `studio/tidy.py`: uploaded renders are deleted after 2 days, other renders after 7; upload receipts are kept;
  third-party API data is deleted after 30 days per the provider's policy; `content/INDEX.md` is rebuilt so runs read
  one map instead of searching. `studio/doctor.py` warns under 5 GB free disk and fails under 2 GB.

### 5.3 Heavy tools in an isolated, pinned environment
- `studio/audiosec.py`: heavy audio-review models run in a virtual environment outside the repo (under the user's cache
  dir), so they cannot break production rendering. `lock` pins exact versions with PyPI hashes
  (`config/audio-venv.lock`, `pip --require-hashes`) and model-file hashes; `verify` fails on drift; `audit` runs
  pip-audit with accepted risks kept in config; `offline` loads the models with hub-offline flags and every proxy
  pointed at a closed local port, proving no network is needed; `clean` deletes only regenerable temp audio and refuses
  folders holding test evidence. Peak RAM is about 4 GB (`docs/AUDIO-DIRECTOR.md`), so heavy evaluations stay out of
  the daily jobs and go through Maintenance's heavy-run window, which this page does not cover.

### 5.4 Deterministic monitoring, one issue per problem
- `studio/monitor.py` (standard library, read-only GETs, no secrets) runs in GitHub Actions:
  `.github/workflows/site-uptime.yml` every 15 minutes at :07/:22/:37/:52, `site-daily.yml` (certificate and domain
  expiry, links, sitemaps, language pairs) and `site-functional.yml` (a headless browser every 6 hours). Their token
  can only read code and write issues; each has a concurrency group and a timeout. One open issue per label, opened on
  failure and closed with a comment on recovery, so the owner gets one alert email, not one per run. Critical failures
  exit 1; warnings do not (decision `monitoring-deterministic`, `tests/test_monitor.py`). No AI time is spent.

## 6. Security and credential separation
- **Three scan points** (`studio/guard.py`): pre-commit (staged names and added lines, plus unresolved conflict
  markers) with commit-msg (the message, Dec 27), pre-push (every commit in the range, message and author emails
  included) and the release gate (every tracked file plus unpushed commits). Patterns cover common credential formats,
  personal email domains, labelled account numbers, financial numbers, correspondence and sensitive file names.
  Findings print masked; a reviewed example line can carry `guard:allow`. Exact private values live in a denylist
  outside git (a file under the user's config dir or an environment variable). A fresh clone does not carry hook
  config, so `tools/install_hooks.sh` sets `core.hooksPath` at each session start.
- **Secrets** are environment secrets of the cloud environment, never files; if lost, the owner re-issues them
  (`docs/BACKUPS.md`). The second-language uploader refuses a token whose channel is not the registered one
  (`studio/youtube_es.py`).
- **Departments don't share credentials or machines.** Keys held on another department's machine stay there; results
  come back as files through the repo or the shared coordination doc (decision `audio-split-dec8`).

## Reusable checklist (no code needed)
- Pick one shared, versioned store (a git repo works) and treat everything else as cache.
- Start every job with a pull; end with one gated push that refuses on uncommitted code, failing tests, a secret-scan
  finding or a failed artifact check, and reads back the remote afterwards.
- Give each scheduled job exactly one executor, keep a register of all jobs and what each may do, and keep trigger
  prompts to one line that names a runbook section in the repo.
- Record each task with an input fingerprint; skip done work, resume interrupted work, back off on failures.
- Set time budgets below the hard limit and stop between items, never inside one.
- Before an irreversible action, and after any timeout, ask the platform (not a local copy); pause after 2 failures.
- Bind approvals to a hash of the exact content; any change means re-approval.
- Keep rules, limits and state in files that a start-of-session hook prints as a small, size-capped brief.
- Where two agents could spend twice, use a lock the remote enforces (an unforced push to a ledger branch).
- Log one structured line per job result and read them in one daily report.
- Turn each incident into a lesson that names its enforcing test or gate, and fail CI if that check disappears.
- Run uptime checks as plain scheduled scripts that open one issue and close it on recovery.

## For Maintenance: what may carry over to What If Arena and Elite Vibes (owner Dec 8 'Growth phase')
Written for Maintenance's evaluation. Vice Replay changes nothing in either business and has no access to their
machines, credentials or data; everything below is a candidate with the condition that decides it. **Workers AI:** the
owner's dedicated Workers AI token belongs to Maintenance's isolated shared-infrastructure evaluation. Vice Replay never
requests, stores or uses it, and its own Cloudflare production setup (website DNS/proxy and a read-only analytics key)
is not modified or migrated.

What we know of each business comes only from records we can read: What If Arena runs a live worker app on the owner's
Mac with fixed publishing slots, a local database and an archive, deploys only after a backup of its live folder, and
tests with every paid key blanked (its own CLAUDE.md). Elite Vibes makes laptop and travel-packing videos
(docs/AUDIO-DIRECTOR.md); we know nothing about its tooling, so its column says what to check first.

| Pattern (section) | Carries over when | What If Arena | Elite Vibes |
|---|---|---|---|
| One gated push path with a code-hash test record (3.1, 3.2) | there is a repo and a test suite | likely fit: it already requires tests + backup before deploy; the hash binding closes "tests passed on older code" | check: is there a repo and tests? |
| Switch, backup, read-back, automatic rollback (3.3) | a live config or folder is changed by automation | already practised (backup of the live folder); the read-back + auto-rollback step is the addition | applies to any scheduled publisher |
| Versioned decisions file + session-start brief (4.1, 4.2) | more than one session or agent acts on owner rules | fit: owner rules today live in CLAUDE.md prose | fit if agents run it |
| Durable task ledger: skip done, resume, back off (2.2) | jobs can be interrupted or re-run | fit for its worker jobs; must not touch the live database's own queue | check |
| Fingerprinted approvals + reconcile with the platform before any retry + one emergency stop (4.4) | anything is published automatically | strong fit (it publishes on fixed slots) | strong fit if it publishes automatically |
| Records instead of large files; rebuild and compare (4.3) | containers are short-lived | low value on a persistent Mac disk; useful only for cloud runs | check |
| Lock on a git branch for one-winner claims (1.4) | two sessions can spend or post the same thing | fit only if two sessions share a paid tool | check |
| Deterministic monitoring with one issue per problem (5.4) | there is a public endpoint to watch | only if it has a website or webhook | check |
| Cheapest capable tool first; measure, never estimate as fact (5.1, 5.2) | always | fit ($0 development policy already) | fit |
| Heavy tools in an isolated, pinned environment (5.3) | ML/audio tools with large dependencies | the evaluation Maintenance is already running | same |
| Lessons with enforced checks (4.5) | incidents repeat | fit | fit |

Results Maintenance can reuse without re-running them: the Analytics Engine evaluation was done as a local simulation
with no billing and not deployed (docs/ANALYTICS-ENGINE-EVALUATION.md); website monitoring runs as plain GitHub Actions
scripts with no AI session (`python -m studio.monitor`); the release tool's failure behaviour is covered by tests
(tests/test_release_site.py, tests/test_build_isolation.py). Nothing here asks Maintenance to change its experiments; it is input for its decision.

### Added Dec 8 (owner 'Growth and monetization directive'): proven patterns, each with the file that implements it
Each one is running in Vice Replay production and covered by tests; none needs a paid service or new infrastructure.

| Pattern | What it fixes | Where (Vice Replay) | Carries over when |
|---|---|---|---|
| Pre-render check that calls the publishing gate's OWN text checks (no copy of the rules) and refuses to render on a blocker; every run is logged so the first-try rate is measurable | late rejections after an expensive render (our first-pass approval was 60%); a separate rule copy would drift from the gate | `studio/preflight.py`, `studio/ship.py` (`--skip-preflight WHY` is logged), `tests/test_preflight.py` | any pipeline where a render or generation costs time or money before a gate judges it |
| First-pass metric that excludes process holds (missing slot, stale test run) so it measures content quality only | a metric that blames content for scheduling noise | `studio/lessons.py` `first_pass_approval`, `PROCESS_HOLDS` | there is an approval history |
| Missing data is "n/a", never 0, in every report and score | an unreported number read as a real zero (e.g. "0 views" from a failed fetch) | `studio/outcomes.py`, `studio/opportunities.py` | always |
| Cached heavy checks are labelled with their age in the session brief ("[full check Dec 08 15:00 ET]") instead of re-run at every start | slow session starts vs. silently stale numbers | `studio/reserve.py` `brief_line` | a start-up brief shows counts from an expensive check |
| Search-engine ping only for URLs whose sitemap `lastmod` changed since the last accepted submission | re-submitting unchanged pages (rate limits, noise) | `studio/indexnow.py` | there is a public website with a sitemap |
| Version-lag guard: pages that state a "latest version" are flagged when a newer one is recorded | outdated "latest patch" claims staying live | `studio/site_stale.py` `patch_version_warnings` | content states a current version or price |
| Health check confirms a finished branch is actually merged (`git merge-base --is-ancestor`) before calling it done | work reported done but never on main | `studio/doctor.py` | more than one session or branch writes to one repo |

Readout rule that goes with all of them: compare at matched ages (24 h / 72 h / 7 d), one language or channel at a time,
n < 5 = preliminary (`studio/expreadout.py`, `studio/growth.py`).

## What we did not build / known gaps
- No database or lock service. Coordination rides on git; concurrent edits to one JSON file still need hand merges.
- The release lock covers one machine; across machines we rely on the remote refusing an unforced push.
- Renders are rebuilt from records but are not byte-identical across containers; safety comes from re-evaluation.
- Containers can read different web sources: one evidence job gave different results per container and is paused in
  the worker until verification stamps are committed from one environment (`docs/OPS-JOBS.md`, inventory step 3).
- Nothing compares the hand-kept job register with the live scheduler. Since Dec 13 the `ops-heartbeat` workflow
  flags a scheduled AI job that left no log line by its deadline (1.6); it cannot see why the job did not run.
- One remote holds code and state. Private records that cannot go in a public repo, and the private denylist, exist
  only in the container; the backup proposals in `docs/BACKUPS.md` were not adopted. Where the denylist is not
  configured, exact private values are not checked (pattern checks still run).
- Account-level AI usage is owner-reported (no programmatic access); `studio/usage.py` sees only one container.
- Some docs drift: the daily table in `README.md` predates later schedule changes, and the quota and parallel-render
  fields in `config/budgets.json` have no reader in code (only `everygen_policy` does). `docs/AUTOMATION.md` applies.
- The worker cannot push the website repo and lacks some connectors, so those jobs depend on the main session.
