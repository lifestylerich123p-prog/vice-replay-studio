# Vice Replay state (generated 2026-12-15 02:10 AM ET by `python -m studio.brief --save`; do not edit)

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
- next slots: 12-15 08:00 EN gta6-hunting-where [SCHEDULED]; 12-15 12:30 ES gta6-sell-cars-where [SCHEDULED]; 12-15 18:00 EN gta6-fast-travel-skip [SCHEDULED]; 12-15 19:00 ES gta6-sin-doblaje-es [SCHEDULED]; 12-16 08:00 EN gta6-sell-cars-where [AUTO_APPROVED]; 12-16 12:30 ES gta6-sell-jewelry-where [AUTO_APPROVED]
- held (3): 2026-12-16 12:30 PM ES gta6-fishing-pays: Dec 1 direct-read audit: catch-and-release rests on one independent so | 2026-12-18 8:00 AM EN gta6-photo-mode-how: Dec 1 direct-read audit: pause-menu / from-the-prologue / no-weather c | 2026-12-16 7:00 PM ES gta6-photo-mode-how: Dec 1 direct-read audit: pause-menu / from-the-prologue / no-weather c
- reserves: EN 9 / ES 7 eligible (rolling minimum EN 7 / ES 7) [full check Dec 14 14:38 ET]
- weekly targets: week of Dec 14 17 set; last week 4 HIT, 3 MISS, 2 NO BASELINE, 10 PENDING
- unfinished tasks: 0
- recent corrections: site:latest-patch -> Latest patch 1.003.000 = Title Update 930.087.001 ; site:black-friday-wording -> Black Friday guide in the past tense ('When was...; title:gta6-interactive-map-howto-es -> Mapa interactivo de GTA 6: más de 50 lugares 🗺️ #G
- Everygen: 56 credits (read 2026-12-08T20:17Z); additional spending $0
- owner checklist: docs/OWNER-TODO.md (9 numbered items); continuity: docs/CONTINUITY.md section 8
- latest research: content/research/2026-12-01/opportunities-en.md, content/research/2026-12-01/opportunities-es.md
- rule: don't redo finished work (python -m studio.tasks pending); wake-ups: python -m studio.wakeup

## Completed recently (content/learn/ops-alerts.jsonl)

- 2026-12-14T19:12 worker · wakeup Y_xunC3RaAc gta6-game-awards-goty-win es: verified public; comment posted
- 2026-12-14T18:12 worker · wakeup AkMYmj5c4oo gta6-ghost-ship-where: verified public; comment posted
- 2026-12-14T18:07 main · instagram-queue: Instagram Dec 14 (evening drain): Reel https://www.instagram.com/reel/Dg8mFnOhgAb/ posted at 6:05 PM ET (3 of the 4/day cap today); the 6:03 PM first pass ran 2 min before due time and posted 0, re-run at 6:05 posted 1. 
- 2026-12-14T16:55 main · audit-fix: AU2 helicopter (EN Dec 20 8:00 AM, map spot #26): spec fixed by the 5:13 AM helper (6552a75, already in main); EN Short re-rendered here (13.9 s, 1080x1920 + audio, frames checked); studio.vice publish 0 blockers; approv
- 2026-12-14T16:45 main · december-plan: Week 3 check-in (DECEMBER-PLAN.md, fcea408): main-container calls Dec 1-7 15,428 -> Dec 8-14 6,561 (-57%), context read -66%. Week 2 close: ops worker on Sonnet PASS (already permanent); fresh small sessions HOLD (can't 
- 2026-12-14T14:50 worker · inventory: momentum: none to build (3 EN winners vs matched baseline: map-size-scale 4.3x, vercetti-portal 4.7x, silent-hill-hotel 4.4x, all ~1.1k views at 20-24 h, but studio.opportunities lists no READY unbooked follow-up; easter
- 2026-12-14T15:20 main · instagram-queue: Instagram Dec 14 (1 PM drain): Reels https://www.instagram.com/reel/Dg8EagSC4FS/ and https://www.instagram.com/reel/Dg8LecZu3W5/ posted 60 min apart (2 of the 4/day cap); 3 still queued, the next not due until 6:05 PM ET
- 2026-12-14T13:25 main · daily-report: 1:05 PM report (Dec 14, Monday): approvals verify = only the held tattoo ES (y5GdfhrwDvM, private by design); calcheck --live the same one known item; sitecheck --live 323 pages, 102 indexable = 102 in sitemap, live d17e
- 2026-12-14T12:42 worker · wakeup RkxLHrUxR5U gta6-bank-vault-how es: verified public; comment posted
- 2026-12-14T11:20 worker · es-director: ES reserves were 6/7: built the Spanish version of the EN reserve gta6-snap-gun-how-to (same 13/13 directly read quotes ledger; natural Latin American text, ES cards + title, pronounce ok, frames checked, QA no blockers,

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
