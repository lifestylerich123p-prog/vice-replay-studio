# December 2026: finish the machines (Max now, Pro from January if the numbers allow)

Owner, Dec 1: "December's primary mission is to make our businesses sufficiently autonomous and efficient that they
no longer require an expensive AI subscription to operate reliably." Max for December is a **temporary** operating
decision (config/decisions.json `december-max-temporary`), not an authorization to renew indefinitely. Publishing
schedules don't change (EN 8:00 AM + 6:00 PM, ES 12:30 PM + 7:00 PM ET, max 2 a day per channel, gate only). No new paid
tools, subscriptions or API spend. Quality, accuracy, legal, security, privacy and licensing standards are never traded
for usage.

## Baseline (measured Dec 1 with `python -m studio.usage`; content/learn/ai-usage.json)
- Nov 20 - Dec 1 in this container: 384 to 5,498 model calls a day; almost all `claude-opus-5-5` (main session and
  subagents alike); `claude-haiku-5-5` only for a few dozen subagent calls.
- Context re-read per call: **~370k-700k tokens**. Cause: nearly every scheduled job (wake-ups, Instagram, reports,
  nightly runs) fires into ONE long main session, so each routine step re-reads the whole conversation.
- Output: 0.35M-5.8M tokens a day. These are tokens, not dollars (subscription; no per-token bill).
- What If Arena is not measured here (it runs on the owner's computer; its own records and budget stay separate).
- Local models: no Ollama in this cloud container; the owner's "existing local Ollama models" live on the owner's
  computer, so they can only serve jobs that run there (see Week 2).

## The levers, biggest first (each one benchmarked before it's switched; nothing changes publishing)
1. **Routine jobs out of the main session.** Wake-ups, Instagram posts, promo tracking, footage/mail checks and comment
   replies run as fresh, short sessions (`create_new_session_on_fire`) with a tight prompt, instead of re-reading a
   500k-token conversation. Expected: context per call drops by an order of magnitude for those jobs.
2. **Deterministic first.** Jobs that are already pure scripts (`studio.wakeup`, `studio.instagram_upload --queue`,
   `studio.promo track`, `studio.webstats`, `studio.monitor`) need no model reasoning at all: the run is "execute,
   commit if changed, one line". Candidates for GitHub Actions where the credentials allow (site checks already run
   there).
3. **Right-sized models.** Strong model: engineering, hard research, verification audits, architecture, the end-of-day
   judgment calls. Smaller model (`sonnet` / `haiku`): monitoring, classification, metadata, scheduling, reporting
   from script output. Subagents get an explicit model instead of inheriting the strongest one.
4. **No repeated work.** Task ledger (`studio.tasks`), cached reads (`studio.sourcecheck`, pronounce cache), the session
   brief: a completed step costs 0 calls (measured: a completed wake-up = 0 requests, 0.02 s).

## Job inventory and target tier (Week 2 benchmarks decide; "now" = current setting)
| Job | When | Now | Target | Notes |
|---|---|---|---|---|
| Wake-up after each slot (verify + comment + IG) | 4×/day | main session, strong | fresh session, small model or no model | `studio.wakeup` already deterministic |
| Instagram queue posts | ~2-4/day | main session | fresh session, small | script-driven |
| 3:45 AM publishing (gate) | daily | main session, strong | strong (keep) | money/accuracy critical; trim prompt |
| 2:04 AM fact re-checks + replies | daily | main session, strong | strong for fact checks, small for replies | split in two |
| 5:13 AM helper production | daily | helper session, strong | Sonnet trial (Week 3) | quality benchmark on 5 Shorts |
| 10:23 AM Spanish director | daily | main session, strong | fresh session; Sonnet trial | Pro plan: every other day |
| 12:41 PM footage intake + affiliate mail | daily | main session | fresh session, small; silent when nothing new | |
| 1:05 PM owner report | daily | main session, strong | fresh session; scripts compose most of it | `studio.brief`-style generator |
| 4:41 PM tracker promo results | daily until Dec 10 | main session | fresh, small (ends Dec 10) | |
| 9:13 PM comment replies | daily | fresh session | small model | voice-quality spot check |
| Momentum / scout / reviews | weekly/one-off | main session | fresh, Sonnet | |

## Milestones (scheduled check-ins create the reports; nothing switches without a benchmark)
- **Week 1 (Dec 1-7): stabilize.** Production, permanent memory, task recovery, publishing reliability. Usage meter
  live (done Dec 1). Direct-read audit of booked Shorts (done Dec 1). Reserves stocked from the 12 verified topics.
- **Week 2 (Dec 8-14): reduce + local.** Move 3 routine jobs to fresh small sessions as an A/B (same job, old vs new
  for 3 days each): compare outcome correctness (verification result, comment posted, IG posted), failures, context
  per call. Write the Ollama plan for the owner's computer (classification/metadata only; low-risk). Build qualified
  reserves (10+ per channel).
- **Week 3 (Dec 15-21): lower-cost configuration test** without touching publishing: helper and Spanish director on
  Sonnet for 3 days each with the same gates; quality compared on fact-check results, gate pass rate, owner-visible
  errors, retention of the resulting Shorts (n small: marked preliminary).
- **Week 4 (Dec 21-27): seven-day reduced-usage trial** = the planned Pro configuration end to end; daily usage from
  `studio.usage`, interventions counted, every publish verified.
- **Before renewal: end-of-month decision report** (owner's list): Claude usage by project, actual operating expenses,
  verified business revenue, content production efficiency, manual interventions, local AI capabilities, remaining
  technical dependencies, expected performance on Pro, whether Max remains commercially justified.

## Benchmark rule
A job moves to a cheaper tier only if, over its trial window, it has zero accuracy regressions (fact checks, gate
results, published facts), no missed or duplicate posts, and no new owner interventions. Usage savings are reported in
measured tokens per day and per job, never estimated as dollars.

## Results
- Dec 1, first model benchmark (research verification): a Sonnet-class helper verified 6 competitor leads in 6.7 min,
  67 tool calls, ~230k tokens; 90/90 quotes re-verified on the fetched pages by the main chat; it caught conflicts
  (counts, prices) and spoilers on its own. Earlier Opus helpers (same task type, 4-5 episodes each): ~260k-330k tokens,
  11-13 min, all quotes valid. Not yet a fair A/B (different tasks); repeat on the same task type in Week 2 before switching.
- Dec 1 midday, second benchmark (Map Intelligence 2.0, 5 Sonnet-class helpers in parallel): 30 location candidates
  (3 helpers, 181k-243k tokens, 5.3-8.6 min each), competitor audit (189k, 4.7 min), video discovery (119k, 1.2 min,
  ~1,013 YouTube units). Quotes: 244/244 + 24/24 re-found by the main chat. Status accuracy: 1 of 30 over-claimed
  (corroborated with only region precision), caught by the deterministic ceiling rule in studio.locintel; helpers were
  stricter than the evidence in 3. Verdict so far: Sonnet is adequate for quote-backed research when a deterministic
  re-check follows; keep Opus for synthesis and rule design. Same-task A/B still to run in Week 2.

## Dec 1 (afternoon): Week 2 lever started early (owner master directive, conservation mode at owner-reported 67% weekly use)
- Ops worker session `session_01CJRsWQGJvJCLhcnwhfBZM3` (Sonnet; baseline ~94k input tokens per request vs a much larger
  main-chat context) now runs: slot wake-ups (Dec 1 6:10 PM, Dec 2 12:40 / 6:10 / 7:10 PM), the Dec 1 3:10 PM Instagram
  carousel, daily footage intake (12:41 PM), tracker-promo results (4:41 PM, until Dec 10) and the Spanish director (10:23 AM).
- Same gates, same tools, same environment; only the executing session changed. Jobs: docs/OPS-JOBS.md; notes:
  content/learn/ops-alerts.jsonl (surfaced by studio.status in the 1:05 PM report). Affiliate mail stays in main (Gmail).
- Trial measures (Week 1 review, Dec 7): correct outcome per run (yes/no), missed/duplicate posts (must be 0), gate holds
  and their reasons, errors the main chat had to fix later, usage per run (studio.usage). Revert any job that regresses
  (re-create its trigger on the main session with the same job text from docs/OPS-JOBS.md; the Spanish director's full
  rules are in .claude/agents/vice-replay-es-director.md).
- The Spanish director on Sonnet is earlier than the Week 3 plan: compare its first 3 runs (Dec 2-4) with Nov 29-Dec 1
  (fact-check outcomes, gate pass/hold reasons, vice publish blockers) in the Dec 7 review; revert on any accuracy regression.
- **Paused the same afternoon (3:20 PM):** CLAUDE.md lets only the main chat post or push main, and widening that is the
  owner's decision. All jobs are back in the main chat; the owner is asked once in the daily report. The Week 2 plan
  (helpers on their own branches, main merges) remains the compliant way to cut usage without new permissions.
