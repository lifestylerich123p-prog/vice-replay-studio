# Vice Replay dependency register for Mac Maintenance

Owner, Dec 8 2026, "Mac Maintenance: permanent authorization and optimization" (decision `mac-maintenance-dec8`). Mac
Maintenance checks dependencies before it disables, stops or removes a plugin, connector or background service, and it
coordinates with Vice Replay before disabling vidIQ. This page is Vice Replay's answer, with the evidence, and the list
of what Vice Replay needs kept. Vice Replay Cloud Ops wrote it from its cloud container. It changes nothing on the Mac,
and the two departments stay separate (`audio-split-dec8`): findings travel through this repo and the shared Drive
coordination doc, not through session messages.

**How to use it.** Before an account-level change (plugins and connectors are synced to every Claude session on the
account, cloud sessions included), look up the item below. "No Vice Replay dependency" means Vice Replay's code,
scheduled jobs, agents, hooks and job docs do not use it. It says nothing about What If Arena, Elite Vibes or Pedro's
work, which their own controllers answer. When something changes, add a dated line under "Changes made" so Vice Replay
can update its own records (for example `docs/RESEARCH-ACCESS.md`).

## Answers (checked Dec 8, 2026)

| Item | Vice Replay dependency | Evidence | Vice Replay's position |
|---|---|---|---|
| **vidIQ** (connector + 12-skill plugin) | **None in production.** Optional research only. | No reference in `studio/`, `tools/`, `tests/`, `config/` code paths, `.claude/` (agents, commands, hooks), `docs/AUTOMATION.md` or `docs/OPS-JOBS.md` (the job docs the scheduled tasks run from), and none in the 21 enabled scheduled-task prompts reviewed Dec 8. `config/channel.json`: the connected vidIQ login belongs to What If Arena and is never used for Vice Replay analytics. `docs/RESEARCH-ACCESS.md`: 0 credits until Dec 15, then optional keyword research. | **OK to disable** in a reversible trial. Vice Replay has alternatives that already work (YouTube Data API via `studio.learn` and `studio.topicscan`, Search Console via Windsor). What If Arena's own review (its `docs/SYSTEM-REVIEW-2026-11-16.md`) says the chat plugin is not wired into its Python worker, but its controller should confirm. |
| **Superpowers** (15 skills + a SessionStart hook) | **None.** | No reference anywhere in the Vice Replay or What If Arena repos. Vice Replay's skills in use are its own `.claude/commands` plus occasional social-media and Google Workspace skills. | Either may go. See "Superpowers vs Megapowers" below. |
| **Megapowers** (16 skills) | **None.** | Same as above. | Same as above. |
| **AI video editor duplicates** (ManyMotions "AI Video Editor": plugin skills/commands AND a separately connected MCP server whose instructions load at session start; also the ManyMotions Avatar Presenter and Abracadabrax generator) | **None.** | Vice Replay renders with ffmpeg + Pillow (`studio/make_video.py`). `resources/plugins-and-connectors.md` records the video makers as overlapping with the existing pipeline. No reference in What If Arena's source either. | **OK to remove the duplicate** from Vice Replay's side. Before removing, Maintenance confirms that the copy it keeps covers what Elite Vibes or Pedro need. |
| **Ollama** (background service + local models on the Mac) | **None.** | No reference in Vice Replay code. The only mention is `docs/DECEMBER-PLAN.md` "Ollama plan (owner's computer)", status **HOLD** (not a trial, no measurement plan). No reference in What If Arena's source. | **OK to stop the service**, measuring before and after. Keep the models: the held plan (classification/metadata only) could use them later. |
| **Other Mac background services** | **None.** | Vice Replay runs entirely in the cloud: scheduled cloud tasks, GitHub Actions (website monitor) and its cloud sessions. The Mac reaches Vice Replay only through the owner's gameplay recordings in Drive and TikTok posting by hand. | No objection from Vice Replay. Check other businesses first. |

## What Vice Replay needs kept (production dependencies)

Removing any of these at account level would break a running Vice Replay job:

| Keep | Used for | Where |
|---|---|---|
| Gmail connector | read-only affiliate-mail check in the main chat's 1:05 PM report | `docs/OPS-JOBS.md` (affiliate-mail), `docs/AUTOMATION.md` |
| Google Drive + Google Docs connectors | shared coordination doc, Channel Map, gameplay folder | `CLAUDE.md`, `content/owner.md` |
| Windsor.ai connector | Search Console (read-only), TikTok numbers | `docs/OPS-JOBS.md`, `docs/RESEARCH-ACCESS.md` |
| Everygen connector | balance reads + the claim ledger (spending stays $0) | `.claude/settings.json` hook, `studio/everygen_claim.py` |
| Claude Code cloud sessions and scheduled tasks | every routine job | `docs/AUTOMATION.md` |
| GitHub access for the two public repos | state, releases, website deploys | `studio/release.py` |

## Starting-context measurements (Vice Replay's side)

The Mac's figure (104,520 tokens) is Maintenance's to measure there. These figures come from this cloud container on
Dec 8, so Maintenance can line them up with its own. Token counts are estimates (characters ÷ 3.7) and are labelled that way.

| Component | Size | Notes |
|---|---|---|
| `vice-replay-studio/CLAUDE.md` | 30,161 chars, ~8.2K tokens (est.) | Loaded only in sessions that open this repo. Vice Replay's own lever; not trimmed without its own measured trial. |
| Vice Replay SessionStart hooks | `studio.brief` 1,765 chars (~0.5K) + `studio.decisions --brief` 6,493 chars (~1.8K) | The owner asked for these after every restart (Dec 5). |
| Superpowers SessionStart injection | 3,180 chars, ~0.9K tokens (est.), in **every** session on the account | It also tells every session to load skills before any action, which adds context indirectly. |
| Installed skills listed by name in every session | 335 skills from 26 plugins: social-media-skills 106, docker-skills 55, agent-protocols 25, geoai 18, cellcog 16, megapowers 16, superpowers 15, tubealfred-youtube 15, posteverywhere 15, vidiq 12, engram 8, others below 8 | The ones Vice Replay uses are few: its own commands plus occasional social-media and Google Workspace skills. None of docker-skills, geoai, cellcog, tubealfred, posteverywhere, engram, ruflo or audiopod is referenced by Vice Replay. |
| MCP server instructions loaded at start | ManyMotions video editor, Ample Computer, Claude Docs, Gmail, Google Drive/Docs, Gumroad, Abracadabrax, Avatar Presenter, Windsor | Each adds a fixed block per session. Of these, Vice Replay needs only Gmail, Google Drive/Docs and Windsor. |
| Tool schemas loaded at start | vidIQ's video-generation tool is the one connector tool whose full schema is loaded up front in this session (the rest are deferred) | It is one of the longest tool definitions in the session. Exact size can't be measured from inside the session. |

Suggested trial order, each one reversible and measured before and after:
1. Superpowers off (keeps Megapowers).
2. vidIQ off.
3. Duplicate video-editor connector off.
4. Unused large skill plugins off (docker-skills, geoai, posteverywhere), where no business uses them.

Vice Replay takes no part in these trials beyond this answer. It reports a broken job only if one appears.

## Superpowers vs Megapowers (input for Maintenance's choice)

They overlap almost one-for-one:

| Superpowers | Megapowers |
|---|---|
| systematic-debugging | systematic-debugging |
| test-driven-development | test-first-implementation |
| verification-before-completion | verify-and-finish |
| brainstorming, writing-plans | design-and-plan, grill-me |
| requesting-code-review | independent-review |
| subagent-driven-development, dispatching-parallel-agents | orchestrating |
| executing-plans | autonomous-run |
| writing-skills | writing-agent-instructions |
| diagnosing-superpowers | megapowers-doctor |

Only Megapowers has evidence-research, safe-effects, humanizing-prose and mcp-setup. Only Superpowers has the
always-on SessionStart injection.

Vice Replay's input, not a decision: **keep Megapowers, trial-disable Superpowers first.** Superpowers costs about 0.9K
tokens in every session and pushes skill loading. Megapowers adds nothing at session start, and its evidence-research
and safe-effects skills match the evidence and approval gates Vice Replay already enforces. Maintenance decides from its
own measured trial.

## Backup notes from Vice Replay (for the nightly Git bundle and database checks)

- Both Vice Replay repos (`vice-replay-studio`, `vicereplay-site`) are on GitHub. A Mac bundle is a second copy.
- Make the bundle with `git bundle create <file> --all`, so it includes the helper branches (`claude/*`) and the Everygen
  claim ledger branch. Check it with `git bundle verify <file>`.
- A restore test is a clone from the bundle plus `python -m studio.dbsnap check` (SQLite `integrity_check` on
  `database/vice.db`).
- Operational SQLite integrity: `studio/dbsnap.py` is a tested, reusable pattern (`tests/test_dbsnap.py`).
  - Rollback-journal databases: a byte-exact copy taken under a SHARED read lock, which blocks writers from committing
    mid-copy.
  - WAL databases: the SQLite backup API.
  - Then a read-only `integrity_check` on the copy.
- Private values that live outside git (the guard's private denylist) belong only in the encrypted off-site backup,
  never in a plain bundle or a repo.
- Vice Replay reads no Mac backup or disk status, so the Seagate and Time Machine monitoring changes need nothing from
  Vice Replay.

## Cloud-first reference architecture

Vice Replay is the reference for the Cloudflare Mac-off pilot and the Shared Studio Core:

| Priority | What to reuse |
|---|---|
| Overview | `docs/CLOUD-PATTERNS.md` (problem, how it works, what carries over, limits) |
| Reduced Mac dependence | Scheduled cloud tasks plus GitHub Actions. The website monitor runs with no AI session. |
| Lower AI usage | Deterministic jobs; the ops worker on a smaller model; one consolidated report. |
| Reliable task recovery | `studio.runsafe` (checkpoint/recover), `studio.tasks`, `studio.wakeup`, and the gated `studio.release`. |
| AI failover (Dec 13) | `studio.handoff` + `ops-heartbeat` / `handoff-resume` workflows: unfinished work continues in GitHub Actions when the Claude allowance runs out; no Mac needed (docs/AI-ORCHESTRATION.md). |
| Independent audio validation | `docs/AUDIO-DIRECTOR.md`, `config/audio-director.json`, `content/learn/audio-requirements.json`. Mac Maintenance installs no duplicate audio models for Vice Replay. |
| Accuracy | `docs/PATTERN-VISUAL-CONSISTENCY.md` (named-subject / visual check pattern) |

## Changes made (Mac Maintenance adds dated lines here or in the shared Drive doc)

- (none yet)
