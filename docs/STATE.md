# Vice Replay state (generated 2026-12-16 02:13 AM ET by `python -m studio.brief --save`; do not edit)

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
- next slots: 12-16 08:00 EN gta6-sell-cars-where [SCHEDULED]; 12-16 12:30 ES gta6-sell-jewelry-where [SCHEDULED]; 12-16 18:00 EN gta6-skip-time-sleep [SCHEDULED]; 12-16 19:00 ES gta6-con-amigos-es [SCHEDULED]; 12-17 08:00 EN gta6-map-quiz-places [NEEDS_REVIEW]; 12-17 12:30 ES gta6-map-easter-eggs-filter [NEEDS_REVIEW]
- held (3): 2026-12-16 12:30 PM ES gta6-fishing-pays: Dec 1 direct-read audit: catch-and-release rests on one independent so | 2026-12-18 8:00 AM EN gta6-photo-mode-how: Dec 1 direct-read audit: pause-menu / from-the-prologue / no-weather c | 2026-12-16 7:00 PM ES gta6-photo-mode-how: Dec 1 direct-read audit: pause-menu / from-the-prologue / no-weather c
- reserves: EN 9 / ES 7 eligible (rolling minimum EN 7 / ES 7) [full check Dec 15 14:37 ET]
- weekly targets: week of Dec 14 17 set; last week 4 HIT, 3 MISS, 2 NO BASELINE, 10 PENDING
- unfinished tasks: 0
- recent corrections: site:latest-patch -> Latest patch 1.003.000 = Title Update 930.087.001 ; site:black-friday-wording -> Black Friday guide in the past tense ('When was...; title:gta6-interactive-map-howto-es -> Mapa interactivo de GTA 6: más de 50 lugares 🗺️ #G
- Everygen: 56 credits (read 2026-12-08T20:17Z); additional spending $0
- owner checklist: docs/OWNER-TODO.md (9 numbered items); continuity: docs/CONTINUITY.md section 8
- latest research: content/research/2026-12-01/opportunities-en.md, content/research/2026-12-01/opportunities-es.md
- rule: don't redo finished work (python -m studio.tasks pending); wake-ups: python -m studio.wakeup

## Completed recently (content/learn/ops-alerts.jsonl)

- 2026-12-15T19:12 worker · wakeup 50RIu7Upgvk gta6-sin-doblaje-es es: verified public; comment posted
- 2026-12-15T18:12 main · instagram-queue: Evening drain: 1 Reel posted (https://www.instagram.com/reel/Dg_Ld0ftgeh/, gta6-fast-travel-skip); 2 today total (cap 4). 2 queued, next Dec 16 08:05 ET.
- 2026-12-15T18:12 worker · wakeup SvfJV_165WU gta6-fast-travel-skip: verified public; comment posted
- 2026-12-15T14:50 worker · inventory: momentum: none to build (4 EN winners vs matched baseline: buy-houses 6.4x, vercetti-portal 3.6x, silent-hill-hotel 3.4x, map-size-scale 3.3x; studio.opportunities lists no READY unbooked follow-up). Held: only gta6-trac
- 2026-12-15T13:25 main · daily-report: 1:05 PM report (Dec 15, Tuesday): approvals verify = only the held tattoo ES (y5GdfhrwDvM, private by design); calcheck --live the same one known item; sitecheck --live 0 problems (27 title-length warnings); affscan --li
- 2026-12-15T13:20 main · affiliate-mail: Gmail read-only (from:impact.com OR razer OR from:amazon.com) newer_than:1d -rakuten: 0 threads; nothing to record.
- 2026-12-15T12:42 worker · wakeup IK-laHLQJ_I gta6-sell-cars-where es: verified public; comment posted
- 2026-12-15T11:00 worker · es-director: ES reserves 7/7 eligible, calendar full; semantic-fixes: fast-travel-skip ES title -> natural phrase (taxi + RydeMe) + pronounce ok + re-rendered + evaluated (NEEDS_REVIEW only for the 2-day recheck, Dec 22 12:30 PM); re
- 2026-12-15T08:12 worker · wakeup VNb02-qFeWU gta6-hunting-where: verified public; comment posted
- 2026-12-15T07:32 main · vehicles-guide-check: Vehicles long guide 8r0zwaZrGd4 PUBLISHED 7:00 AM ET (approvals verify, read back from YouTube). Comment posted + confirmed on YouTube (lc=UgyQ-24pSxrMxPExV0J4AaABAg). guide-launches vehicles-guide-2026-12: published_at 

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
