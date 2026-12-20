# Vice Replay state (generated 2026-12-20 07:03 AM ET by `python -m studio.brief --save`; do not edit)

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
- next slots: 12-20 08:00 EN gta6-early-helicopter [SCHEDULED]; 12-20 12:30 ES gta6-ps5-ssd-install [SCHEDULED]; 12-20 18:00 EN gta6-ps5-ssd-install [SCHEDULED]; 12-20 19:00 ES gta6-ps5-usb-make-room [SCHEDULED]; 12-21 08:00 EN gta6-4-secrets [SCHEDULED]; 12-21 12:30 ES gta6-portal-necesita-ps5-es [SCHEDULED]
- reserves: EN 6 / ES 5 eligible (rolling minimum EN 7 / ES 7)  BELOW MINIMUM: EN needs 1, ES needs 2 [full check Dec 20 06:54 ET]
- weekly targets: week of Dec 14 17 set; last week 8 HIT, 5 MISS, 2 NO BASELINE, 4 PENDING
- unfinished tasks: 0
- recent corrections: site:latest-patch -> Latest patch 1.003.000 = Title Update 930.087.001 ; site:black-friday-wording -> Black Friday guide in the past tense ('When was...; title:gta6-interactive-map-howto-es -> Mapa interactivo de GTA 6: más de 50 lugares 🗺️ #G
- Everygen: 56 credits (read 2026-12-08T20:17Z); additional spending $0
- owner checklist: docs/OWNER-TODO.md (9 numbered items); continuity: docs/CONTINUITY.md section 8
- latest research: content/research/2026-12-01/opportunities-en.md, content/research/2026-12-01/opportunities-es.md
- rule: don't redo finished work (python -m studio.tasks pending); wake-ups: python -m studio.wakeup

## Completed recently (content/learn/ops-alerts.jsonl)

- 2026-12-20T07:10 main · publish-run: 
- 2026-12-20T07:12 main · reserves: 
- 2026-12-20T07:10 main · tiktok-files: 
- 2026-12-20T07:05 main · nightly-prep: 
- 2026-12-20T07:00 main+worker · publish-run: 
- 2026-12-20T06:45 main · usage-out-recovery: 
- 2026-12-16T14:50 worker · inventory: momentum: none to build (winners buy-houses 6.4x, vercetti-portal 3.6x, silent-hill 3.4x, map-size 3.3x; no READY unbooked follow-up). Held: none real; the BLOCKED gta6-tracker-promo Dec 19 8AM entry is stale (promo alre
- 2026-12-16T13:45 main · daily-report: 
- 2026-12-16T13:40 main · instagram-queue: 
- 2026-12-16T12:42 worker · wakeup x8xg-VsTFzY gta6-sell-jewelry-where es: verified public; comment posted

## Blockers and holds (content/learn/approved_queue.json, approvals.json)


## Pending

- unfinished tasks: 0
- owner decisions waiting (docs/OWNER-TODO.md): #16 "retitle trivia"; #17 "actualiza el canal"; #18 Repository history cleanup; #19 Where the two tracker demo videos go + the map-directory sub; #20 Impact login alert (security); #22 ~~"storage video public"~~ **DONE Dec 7 ~4:05 PM ET (owner),

## Next actions

- publishing: the slots above publish only if studio/approvals.py passes at the 3:45 AM run (worker); facts re-checked by the 2:04 AM nightly prep
- every scheduled job, its owner session and time: docs/AUTOMATION.md and docs/OPS-JOBS.md
- before research: `python -m studio.sources lookup <words>` (reuse verified claims) and `python -m studio.tasks pending` (don't redo finished work)
