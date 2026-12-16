# Vice Replay state (generated 2026-12-16 01:13 PM ET by `python -m studio.brief --save`; do not edit)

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
- next slots: 12-16 18:00 EN gta6-skip-time-sleep [SCHEDULED]; 12-16 19:00 ES gta6-con-amigos-es [SCHEDULED]; 12-17 08:00 EN gta6-map-quiz-places [SCHEDULED]; 12-17 12:30 ES gta6-map-easter-eggs-filter [SCHEDULED]; 12-17 18:00 EN gta6-portal-needs-ps5 [SCHEDULED]; 12-17 19:00 ES gta6-switch-characters-how [SCHEDULED]
- held (3): 2026-12-16 12:30 PM ES gta6-fishing-pays: Dec 1 direct-read audit: catch-and-release rests on one independent so | 2026-12-18 8:00 AM EN gta6-photo-mode-how: Dec 1 direct-read audit: pause-menu / from-the-prologue / no-weather c | 2026-12-16 7:00 PM ES gta6-photo-mode-how: Dec 1 direct-read audit: pause-menu / from-the-prologue / no-weather c
- reserves: EN 7 / ES 7 eligible (rolling minimum EN 7 / ES 7) [full check Dec 16 10:27 ET]
- weekly targets: week of Dec 14 17 set; last week 8 HIT, 5 MISS, 2 NO BASELINE, 4 PENDING
- unfinished tasks: 0
- recent corrections: site:latest-patch -> Latest patch 1.003.000 = Title Update 930.087.001 ; site:black-friday-wording -> Black Friday guide in the past tense ('When was...; title:gta6-interactive-map-howto-es -> Mapa interactivo de GTA 6: más de 50 lugares 🗺️ #G
- Everygen: 56 credits (read 2026-12-08T20:17Z); additional spending $0
- owner checklist: docs/OWNER-TODO.md (9 numbered items); continuity: docs/CONTINUITY.md section 8
- latest research: content/research/2026-12-01/opportunities-en.md, content/research/2026-12-01/opportunities-es.md
- rule: don't redo finished work (python -m studio.tasks pending); wake-ups: python -m studio.wakeup

## Completed recently (content/learn/ops-alerts.jsonl)

- 2026-12-16T13:40 main · instagram-queue: 
- 2026-12-16T12:42 worker · wakeup x8xg-VsTFzY gta6-sell-jewelry-where es: verified public; comment posted
- 2026-12-16T11:15 worker · es-director: ES reserves were 6/7 after the usage-out placements: built the Spanish version of gta6-focus-how-to-raise (17/17 quotes re-read directly, shared ledger, natural Latin American text, pronounce ok, frames checked, QA pass,
- 2026-12-16T08:31 main · usage-out-prep: Owner (Allow-sent message, Dec 16 8:30 AM): pause the 5:13 AM daily helper until the weekly reset to save usage; everything else unchanged. Trigger disabled; reminder set for Sun Dec 20 6:20 AM ET to re-enable it (next h
- 2026-12-16T08:12 worker · wakeup fvh7YL7d4mg gta6-sell-cars-where: verified public; comment posted
- 2026-12-16T05:40 worker · publish-run: MAIN WORK ORDER (usage-out-prep-dec16, 3 Dec 18 Shorts): garage-locations EN 8AM FAILED the evidence standard (the GTABase map page no longer states the Port Gellhorn garage; Game8 alone = reported, blocked even hedged; 
- 2026-12-16T05:55 main · usage-out-prep: Owner Dec 16 decision v56: 72 h upload horizon until the Sun reset (released a908c6a before the night runs; publish-run then scheduled all Dec 17 + Fri 6 PM EN), free Sun Dec 20 slots booked (EN ps5-ssd-install 6 PM, ES 
- 2026-12-16T03:55 worker · publish-run: verified (only held tattoo y5GdfhrwDvM private by design); the upload run took >10 min (re-rendered missing videos of later items) and was finished in the background; uploaded+scheduled EN map-quiz-places NtvmrXs00o8 (De
- 2026-12-16T03:15 worker · nightly-prep: follow-up: the gate test-pass flag was stale after new code landed; ran python -m studio.approvals tests (1088 passed) and re-evaluated: all four Dec 17 Shorts AUTO_APPROVED (map-quiz-places, map-easter-eggs-filter ES, p
- 2026-12-16T02:45 worker · nightly-prep: patchwatch quiet (Dec 8/10 update headlines + stash-bag money exploit patched = nothing our Dec 17 claims state); fact re-checks done+stamped, re-rendered for Dec 17: map-quiz-places EN 8AM, map-easter-eggs-filter ES 12:

## Blockers and holds (content/learn/approved_queue.json, approvals.json)

- HELD ES gta6-fishing-pays (place 2026-12-16 12:30 PM): Dec 1 direct-read audit: catch-and-release rests on one independent source (GTABase) and 'pays nothing' on none; hold until a second direct source or our own gameplay; keeps its number
- HELD EN gta6-photo-mode-how (place 2026-12-18 8:00 AM): Dec 1 direct-read audit: pause-menu / from-the-prologue / no-weather claims single-source (eGamers relays one report); hold until our own gameplay or a second direct source
- HELD ES gta6-photo-mode-how (place 2026-12-16 7:00 PM): Dec 1 direct-read audit: pause-menu / from-the-prologue / no-weather claims single-source (eGamers relays one report); hold until our own gameplay or a second direct source

## Pending

- unfinished tasks: 0
- owner decisions waiting (docs/OWNER-TODO.md): #16 "retitle trivia"; #17 "actualiza el canal"; #18 Repository history cleanup; #19 Where the two tracker demo videos go + the map-directory sub; #20 Impact login alert (security); #22 ~~"storage video public"~~ **DONE Dec 7 ~4:05 PM ET (owner),

## Next actions

- publishing: the slots above publish only if studio/approvals.py passes at the 3:45 AM run (worker); facts re-checked by the 2:04 AM nightly prep
- every scheduled job, its owner session and time: docs/AUTOMATION.md and docs/OPS-JOBS.md
- before research: `python -m studio.sources lookup <words>` (reuse verified claims) and `python -m studio.tasks pending` (don't redo finished work)
