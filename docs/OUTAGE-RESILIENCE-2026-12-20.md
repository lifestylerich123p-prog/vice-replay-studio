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
| Reliability | High; GitHub can delay scheduled runs by minutes at peak, and disables schedules in repos idle 60 days | Depends on the Mac staying awake and online at 2-4 AM | Proven, but fails in any outage of more than about 2 days |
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
Asked "If Claude is down, which backup publisher should run: GitHub Actions or your Mac?", the owner answered "Do what you think best" (decision `backup-publisher-dec22`). Built the same day: `python -m studio.fallback should-run|run` and `.github/workflows/publish-fallback.yml` (daily 5:50 AM EST, protected `publishing` environment, keys as encrypted secrets, publishing job only while the repository variable `PUBLISH_FALLBACK` is `on`). It only runs on a day Claude's publish run left no log line AND took no publish lock (the lock hold is pushed before Claude's first upload, so a run that uploaded and then died before logging keeps it out); its own line is `publish-run-fallback` (needs_owner), so the ops heartbeat still reports Claude's missing run. Reviewed the same day by two independent reviewers (safety + does-it-run); their fixes: lock-history check, fresh ops-alerts from GitHub main, stop if main moves mid-run, upload record read from spend-run.json (spend exits 0 on a failed upload), strict re-check before a reserve is placed, a refused placement leaves reserves.json as it was, timeouts that SIGINT the whole process group (spend releases its lock), upload time under the lock lease, log line written even on a crash, model cache saved after failures. To turn it off: set `PUBLISH_FALLBACK` to `off` or disable the workflow (Actions > publish-fallback > Disable). Not covered by the fallback: first comments, Instagram, comment replies, reports, new Shorts (the reserves cover those days).

Timing limit (Dec 22 independent review): a slot less than 20 minutes away is held, never uploaded late, so the fallback (5:50 AM EST) must reach the 8:00 AM English upload by 7:40 AM ET; its `publish-run-fallback` line lists such a Short under held. From Dec 29 the gate also needs each claim's quoted pages read again within 2 days (config `fact_reread_gate_from`); the fallback's machine re-check reads them, so nothing changes for it.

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
