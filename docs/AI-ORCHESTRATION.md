# AI operator handoff and failover (owner Dec 13, decision `ai-orchestration-dec13`)

Goal: when one AI runs out of allowance, becomes unavailable or loses connectivity, another authorized operator
continues its unfinished task from the last checkpoint: no lost progress, no repeated step, no duplicate spend or
upload. Vice Replay is the reference implementation; it reuses the git-branch lock (`studio/everygen_claim.py`,
CLOUD-PATTERNS 1.4) and the task ledger idea (`studio/tasks.py`, 2.2) instead of adding a service.

## How it works (`studio/handoff.py`, config `config/operators.json`, tests `tests/test_handoff.py`)

| Piece | What it guarantees |
|---|---|
| One ledger (`handoff.jsonl` on branch `claude/handoff-ledger`) | Every claim, step, failure and release is a commit pushed without force; a race has one winner, the loser re-reads. Unreachable remote = no claim (fails closed). |
| Fencing lease | A claim takes lease = previous + 1; only the current holder can write. An operator that crashed keeps the lease until it expires (20 min), then another takes over and the old holder's late writes are refused. |
| Checkpoints | Steps are written strictly in order with their output and output hash; a done step is never run again. |
| Side-effect keys | A step that has an outside effect records a key once; a second write with the same key is refused. |
| Routing (`route`) | Eligible operators for the next step, by state, availability (status rows with a reset time), shared allowance pool, capabilities, permissions, environment, cost tier and past failures; each exclusion has a reason. |
| Shared pools | All Claude sessions draw on one plan (`claude-plan`): when one is exhausted, all are. A subscription is never treated as API credit. |
| Money | Only free operators are routed (deterministic, included subscription, free tier). Paid ones (Everygen, invideo) and Workers AI are never routed; a stale or missing balance blocks any metered operator. |
| Failures | A permission failure is never retried by the same operator; an optional step no one can do is skipped by a local runner and recorded. |
| Heartbeat (`heartbeat`, workflow `ops-heartbeat.yml`, twice a day) | No AI. Opens one GitHub issue when an expected scheduled job left no log line by its deadline (the gap behind the Dec 12 silent outage) and dispatches `handoff-resume.yml` for stalled auto-resume tasks. |
| Recovery (`handoff-resume.yml`) | GitHub Actions continues the task as `github-actions` (deterministic steps) and `github-models` (GitHub Models with the job token, free tier, paid usage off), then `verify` recomputes every deterministic step independently. |

Commands: `python -m studio.handoff status | route <task> | run <task> --as <op> | resume <task> | mark <op> --state
exhausted --until <time> | verify <task> --out <file> | heartbeat [--issue --dispatch]`. Non-Claude agents read
`AGENTS.md` (Codex, Antigravity) / `GEMINI.md`: continue routed handoff tasks only; never publish, post, upload,
spend or push to main.

## What actually connects today (checked Dec 13; "unverified" = docs host blocked from the cloud container)

| System | Works with what we have? | Role in the handoff |
|---|---|---|
| Claude Code CLI + Claude Code on the web | Yes; one plan allowance (5-hour + weekly windows) shared by every session; no API reports the remaining allowance | `claude-main`, `claude-ops-worker` (pool `claude-plan`) |
| GitHub Actions | Yes, free on this public repo | `github-actions`: deterministic steps, heartbeat, recovery |
| GitHub Models | Endpoint reachable with the workflow token (`models: read`), but in 3 live runs it answered HTTP 200 "OK" instead of a completion: NOT working yet; failures are recorded and the optional AI step skipped | `github-models`: small AI steps (once fixed) |
| claude-code-action | Needs `CLAUDE_CODE_OAUTH_TOKEN` from `claude setup-token`; uses the SAME exhausted allowance, so it is no failover | not routed |
| Codex cloud / codex-action | Codex cloud is started from ChatGPT on the repo (`@codex` on GitHub); no task-creation API found; codex-action needs an OpenAI API key (paid) | `codex-cloud`: needs owner setup; reads `AGENTS.md` |
| ChatGPT / ChatGPT Work / Pedro | Browser apps (developer-mode MCP connectors); no API to hand a task to them | advisory (research input, never authority) |
| Gemini CLI / Antigravity | Gemini CLI reads `GEMINI.md`, runs headless; `run-gemini-cli` action needs a Gemini API key (a no-billing AI Studio key is free, unverified limits); free individual access moved to Antigravity (June 2026) | `gemini-actions`, `antigravity-mac`: need owner setup |
| Claude Duet | Exists; shares the Claude plan limits; no API | advisory, same pool |
| A2A protocol | v1.0 under the Linux Foundation, but none of the tools above is confirmed to speak it | not used; the git ledger is the hand-off format |
| Google Drive | Connector in Claude sessions only | coordination notes (Creator HQ) |
| Everygen / invideo | MCP with OAuth, paid credits/plan | never routed (claim-before-spend stays) |
| Cloudflare Workers AI / AI Gateway | Free neuron allowance, but owner rule: no Workers AI token | excluded |
| Groq | Free tier without a card, needs a key, rate limits unverified | `groq`: needs owner setup |

## Live pilot (Dec 13): results

Evidence: `content/learn/handoff-pilot-2026-12-13.json` (run links, timelines, independent verification).

| Test | Result |
|---|---|
| Interruption recovery | 3/3 live: Claude exhausted after step 2, GitHub Actions continued at step 3, every step recomputed independently and matched |
| Automatic detection | The no-AI heartbeat found the stalled task and dispatched recovery by itself (and opened issue #5 for the real Dec 12 missed jobs) |
| Concurrent claims | Live: 3 simultaneous claims from 3 clones, exactly 1 won |
| Duplicate execution | Live: stale-lease and duplicate step writes refused, nothing written |
| Unavailable provider / shared allowance | Live: both Claude sessions excluded while the plan was exhausted; only free operators routed |
| Stale balance, permission failure | Unit tests (no metered operator is live by design); failed AI step not retried |
| Free AI step (GitHub Models) | Not working yet (HTTP 200 "OK"); does not affect the deterministic failover |
| Cost | $0 |

## Owner steps that would add operators (each optional, none costs money)

1. Gemini: create an AI Studio key on a project with no billing, save it as repository secret `GEMINI_API_KEY`, then
   set `gemini-actions` to `active` in config/operators.json.
2. Groq: create a free key and save it as secret `GROQ_API_KEY`; set `groq` to `active`.
3. Codex: connect this repository in ChatGPT's Codex once; it then follows `AGENTS.md`.
None is needed for the pilot: GitHub Actions + GitHub Models already recover without the owner's Mac or Claude.

## Carry-over (What If Arena, Elite Vibes Only, CardHunter AI)

Copy `studio/handoff.py` (standard library + git only), write that project's `config/operators.json`, and its own
`pilot_spec` (the task steps). Keep a separate ledger branch per project. Reuse unchanged: the lease and step rules,
the money rule (free operators only), the heartbeat with that project's expected jobs. Not to copy: the operator
list itself (each project has its own accounts and permissions).

## Limits

- The ledger needs the git remote; offline means no claim (by design).
- Claude's remaining allowance cannot be read by software; exhaustion is recorded when a run fails with a limit
  error or an operator marks it (`mark`), so detection is after the fact.
- GitHub Models free limits are small and may change; heavy AI steps still need a Claude session.
- Production jobs (publishing, uploads) are not routed through the handoff during the pilot.
