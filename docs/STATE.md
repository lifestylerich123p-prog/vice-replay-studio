# Vice Replay state (generated 2026-12-22 02:05 AM ET by `python -m studio.brief --save`; do not edit)

Recovery after a restart or context compaction: `python -m studio.decisions --brief && python -m studio.brief`
(the SessionStart hook runs both). Nothing below grants a permission: permissions, spending limits, security rules
and quality gates live only in these files and code gates, never in conversation history:

- standing owner decisions (versioned): config/decisions.json -> python -m studio.decisions --brief
- publishing switch, slots, daily limits: config/channel.json (auto_publish, auto_publish_es)
- publishing gate, 10 conditions: studio/approvals.py (+ studio.vice publish QA)
- duplicate-post guard: studio/postguard.py + content/learn/uploads*.json + approvals.json states
- spending ($0) and paid-call claims: config/budgets.json + studio/everygen_claim.py (PreToolUse hook)
- security: pushes and secrets: python -m studio.release (tests, studio.guard, checks) + .githooks
- source rules for every claim: content/learn/source-policy.json -> studio.sources
- bookings and holds: content/learn/approved_queue.json
- owner decisions waiting: docs/OWNER-TODO.md

## Now

- emergency stop: off
- EN auto-publish: on, max 2/day
- ES auto-publish: on, max 2/day
- next slots: 12-22 08:00 EN gta6-scuba-gear-where [SCHEDULED]; 12-22 12:30 ES gta6-fast-travel-skip [SCHEDULED]; 12-22 18:00 EN gta6-ps5-save-clip [SCHEDULED]; 12-22 19:00 ES gta6-snap-gun-how-to [SCHEDULED]; 12-23 08:00 EN gta6-ocelot-jugular-where [NEEDS_REVIEW]; 12-23 12:30 ES gta6-ps5-save-clip [AUTO_APPROVED]
- reserves: EN 14 / ES 8 eligible (rolling minimum EN 7 / ES 7) [full check Dec 21 21:20 ET]
- weekly targets: week of Dec 21 17 set; last week 2 HIT, 5 MISS, 2 NO BASELINE, 10 PENDING
- unfinished tasks: 0
- recent corrections: site:black-friday-wording -> Black Friday guide in the past tense ('When was...; title:gta6-interactive-map-howto-es -> Mapa interactivo de GTA 6: más de 50 lugares 🗺️ #G; thrax-chapter -> Guides disagree: Chapter 3 (GTABase) or Chapter 4 
- Everygen: 56 credits (read 2026-12-08T20:17Z); additional spending $0
- owner checklist: docs/OWNER-TODO.md (9 numbered items); continuity: docs/CONTINUITY.md section 8
- latest research: content/research/2026-12-01/opportunities-en.md, content/research/2026-12-01/opportunities-es.md
- rule: don't redo finished work (python -m studio.tasks pending); wake-ups: python -m studio.wakeup

## Completed recently (content/learn/ops-alerts.jsonl)

- 2026-12-21T19:11 worker · wakeup EAfZC3IUkDY gta6-regalar-digital-playstation-es es: verified public; first comment posted
- 2026-12-21T18:22 main · instagram-queue: 
- 2026-12-21T18:11 worker · wakeup OUEzOTD0zSI gta6-gift-digital-playstation: verified public; first comment posted
- 2026-12-21T14:40 worker · inventory: momentum: none (studio.opportunities: no Short 3x+ matched baseline). Held: none. Reserves EN 8 / ES 7 (min 7/7 met; target 10 under the Dec 21 directive is the main chats call). No new reserve built this run: nothing re
- 2026-12-21T13:14 main · tiktok-files: 
- 2026-12-21T13:14 main · instagram-queue: 
- 2026-12-21T13:20 worker · es-director: Added a Spanish version to the verified EN reserve gta6-whistle-how (6 segments, Piper, whisper pronunciation re-worded 2 lines, 20/20 quotes re-read, frames read, vice publish OK, gate evaluated at far slot Dec 26) and 
- 2026-12-21T12:42 worker · wakeup XUMQmczQixE gta6-portal-necesita-ps5-es es: verified public; first comment posted
- 2026-12-21T09:08 main · es-reserves: 
- 2026-12-21T08:12 worker · wakeup ntwA5pjSZwg gta6-4-secrets: verified public; first comment posted

## Blockers and holds (content/learn/approved_queue.json, approvals.json)


## Pending

- unfinished tasks: 0
- owner decisions waiting (docs/OWNER-TODO.md): #16 "retitle trivia"; #17 "actualiza el canal"; #18 Repository history cleanup; #19 Where the two tracker demo videos go + the map-directory sub; #20 Impact login alert (security); #22 ~~"storage video public"~~ **DONE Dec 7 ~4:05 PM ET (owner),

## Next actions

- publishing: the slots above publish only if studio/approvals.py passes at the 3:45 AM run (worker); facts re-checked by the 2:04 AM nightly prep
- every scheduled job, its owner session and time: docs/AUTOMATION.md and docs/OPS-JOBS.md
- before research: `python -m studio.sources lookup <words>` (reuse verified claims) and `python -m studio.tasks pending` (don't redo finished work)
