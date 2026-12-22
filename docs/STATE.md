# Vice Replay state (generated 2026-12-22 01:17 PM ET by `python -m studio.brief --save`; do not edit)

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
- next slots: 12-22 18:00 EN gta6-ps5-save-clip [SCHEDULED]; 12-22 19:00 ES gta6-snap-gun-how-to [SCHEDULED]; 12-23 08:00 EN gta6-ocelot-jugular-where [SCHEDULED]; 12-23 12:30 ES gta6-ps5-save-clip [SCHEDULED]; 12-23 18:00 EN gta6-ps5-screenshot [SCHEDULED]; 12-23 19:00 ES gta6-focus-how-to-raise [SCHEDULED]
- reserves: EN 13 / ES 8 eligible (rolling minimum EN 7 / ES 7) [full check Dec 22 12:50 ET]
- weekly targets: week of Dec 21 17 set; last week 2 HIT, 5 MISS, 2 NO BASELINE, 10 PENDING
- unfinished tasks: 0
- recent corrections: site:black-friday-wording -> Black Friday guide in the past tense ('When was...; title:gta6-interactive-map-howto-es -> Mapa interactivo de GTA 6: más de 50 lugares 🗺️ #G; thrax-chapter -> Guides disagree: Chapter 3 (GTABase) or Chapter 4 
- Everygen: 56 credits (read 2026-12-08T20:17Z); additional spending $0
- owner checklist: docs/OWNER-TODO.md (9 numbered items); continuity: docs/CONTINUITY.md section 8
- latest research: content/research/2026-12-01/opportunities-en.md, content/research/2026-12-01/opportunities-es.md
- WARNING safety rails: private denylist EMPTY: exact private values are NOT checked before commits/pushes (restore ~/.config/vice-replay/denylist.txt or set VR_PRIVATE_DENYLIST_VALUES)
- rule: don't redo finished work (python -m studio.tasks pending); wake-ups: python -m studio.wakeup

## Completed recently (content/learn/ops-alerts.jsonl)

- 2026-12-22T13:16 main · tiktok-files: 
- 2026-12-22T13:24 main · instagram-queue: 
- 2026-12-22T12:43 worker · security-guard: The release guard now warns the private denylist is unchecked in the worker container (0 entries): pattern checks pass, but exact private values are not compared on pushes. Restore ~/.config/vice-replay/denylist.txt or s
- 2026-12-22T12:41 worker · wakeup L8ifiNZt5Jc gta6-fast-travel-skip es: verified public; first comment posted
- 2026-12-22T11:45 worker · es-director: ES coverage filled through Dec 27 (main). ES reserves 6 -> 8 eligible: restored + re-checked directly + frames read + re-registered primera-persona-es (9/9 quotes), black-bear-where (11/11), comprar-casas-es (10/10; one 
- 2026-12-22T08:11 worker · wakeup jFMmXKz9piE gta6-scuba-gear-where: verified public; first comment posted
- 2026-12-22T04:00 worker · publish-run: verify: only the held tattoo ES is not public by design. Uploaded+scheduled Dec 23: EN 8AM ocelot-jugular-where Av7I7s4uOlk; ES 12:30 ps5-save-clip VxL5gzzwovA; EN 6PM ps5-screenshot 8S8uTKjHBv8; ES 7PM focus-how-to-rais
- 2026-12-22T02:15 worker · nightly-prep: patchwatch QUIET (1.003.001 already covered; mission-fix headlines are not new Rockstar patches). Re-checked directly and stamped the four Dec 23 Shorts: ocelot-jugular-where 18/18, ps5-save-clip 8/8, ps5-screenshot 12/1
- 2026-12-21T19:11 worker · wakeup EAfZC3IUkDY gta6-regalar-digital-playstation-es es: verified public; first comment posted
- 2026-12-21T18:22 main · instagram-queue: 

## Blockers and holds (content/learn/approved_queue.json, approvals.json)


## Pending

- unfinished tasks: 0
- owner decisions waiting (docs/OWNER-TODO.md): #16 "retitle trivia"; #17 "actualiza el canal"; #18 Repository history cleanup; #19 Where the two tracker demo videos go + the map-directory sub; #20 Impact login alert (security); #22 ~~"storage video public"~~ **DONE Dec 7 ~4:05 PM ET (owner),

## Next actions

- publishing: the slots above publish only if studio/approvals.py passes at the 3:45 AM run (worker); facts re-checked by the 2:04 AM nightly prep
- every scheduled job, its owner session and time: docs/AUTOMATION.md and docs/OPS-JOBS.md
- before research: `python -m studio.sources lookup <words>` (reuse verified claims) and `python -m studio.tasks pending` (don't redo finished work)
