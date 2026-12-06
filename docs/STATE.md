# Vice Replay state (generated 2026-12-06 01:17 PM ET by `python -m studio.brief --save`; do not edit)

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
- next slots: 12-06 18:00 EN gta6-thrax-location [SCHEDULED]; 12-06 19:00 ES gta6-meditar-lugares-es [SCHEDULED]; 12-07 08:00 EN gta6-interactive-map-howto [SCHEDULED]; 12-07 12:30 ES gta6-barber-shop-where [SCHEDULED]; 12-07 18:00 EN gta6-military-base-jets [SCHEDULED]; 12-07 19:00 ES gta6-car-dealership [SCHEDULED]
- held (5): 2026-12-13 12:30 PM ES gta6-black-panther-where: Dec 1 direct-read audit: the Belpoint Island animal is the purple 'Uni | 2026-12-12 8:00 AM EN gta6-ninja-turtles-where: Dec 1 phase 2: location conflicting (Dexerto: water treatment facility | 2026-12-16 12:30 PM ES gta6-fishing-pays: Dec 1 direct-read audit: catch-and-release rests on one independent so | 2026-12-18 8:00 AM EN gta6-photo-mode-how: Dec 1 direct-read audit: pause-menu / from-the-prologue / no-weather c ...
- unfinished tasks: 0
- recent corrections: claim:gta6-tattoo-shops-where#1,#2 -> held (private, no publish time); pin:early-helicopter -> A Buckingham Maverick on the dock east of the Sher; claim:gta6-install-size -> PlayStation says to clear at least 212 GB on a PS5
- Everygen: 56 credits (read 2026-12-02T18:22Z); additional spending $0
- owner checklist: docs/OWNER-TODO.md (7 numbered items); continuity: docs/CONTINUITY.md section 8
- latest research: content/research/2026-12-01/opportunities-en.md, content/research/2026-12-01/opportunities-es.md
- rule: don't redo finished work (python -m studio.tasks pending); wake-ups: python -m studio.wakeup

## Completed recently (content/learn/ops-alerts.jsonl)

- 2026-12-06T12:42 worker · wakeup KHXBfzGIfb8 gta6-ps5-pro-worth-it-buy es: ES 12:30 PM Short verified public on YouTube; comment posted (no --ig).
- 2026-12-06T11:40 worker · map-v2-precheck: PRECHECK READY for Dec 7: all checks PASS (regression, map tests 78 passed, staging builds EN+ES, site check, saved progress 3/3, mobile 12 checks, axe-core, script hosts + secrets). Published nothing. Activation stays w
- 2026-12-06T10:30 worker · es-director: Check only (conservation default): no free ES slot in the next 14 days (Dec 13 12:30 PM already refilled); ES Dec 6-8 slots filled and uploaded/gated. Reserve hash FIX flags (fuerza, loro, relacion, holiday) are the expe
- 2026-12-06T08:53 main · project-isolation: SAFEGUARD SUCCESS: a What If Arena deploy instruction (deploy-scope-907c753: exclude 19 test files, send package hash to maintenance, keep publisher paused) arrived in the Vice Replay main chat. Not executed: no record o
- 2026-12-06T08:12 worker · wakeup yqlYG-kIQgI gta6-ps5-ssd-wrong-buy: EN 8 AM holiday Short (PS5 SSD) verified public on YouTube; comment posted (no --ig).
- 2026-12-06T13:40 main · impl002.1: Impl 002.1: map v2 precheck READY (authority = owner Dec 1 words; Monday 7:37 AM activation stands); map-size claims read directly (VGC, PC Gamer, Dexerto), no site correction needed; bear payout already removed Dec 1; m
- 2026-12-06T08:35 main · impl002-package1: Map-series placeholder regression fixed + released 3499e0da (military-base-jets #14, booked #15-#28, doctor green; lesson L-mapseries-placeholder-retroactive). Impl 002 package 1: affiliate inventory (24 pages/160 Amazon
- 2026-12-06T05:34 main · helper-handoff-dec6: Helper branch claude/daily-2026-12-06 ready (backlog Dec 9-10: 3-lugares-secretos ES, map-size-scale EN+ES re-rendered with 2 claims cut, vintage-stanier, black-bear). Merge in the 1:05 PM report and review there: (1) Be
- 2026-12-06T03:55 worker · publish-run: verify: nothing to fix (held tattoo y5GdfhrwDvM stays private by design). Uploaded+scheduled (scheduled, NOT published): EN interactive-map-howto Dec 7 8AM (9TN_YeuP1Xk), ES barber-shop Dec 7 12:30PM (AIm2QYbVff8), EN mi
- 2026-12-06T02:50 worker · nightly-prep: Patchwatch: only Nov 30 patch write-ups (already in patches.json) = quiet. Dec 7 slots re-checked, re-rendered (new mapseries numbering, jets = spot #14 confirmed), AUTO_APPROVED: interactive-map-howto EN 8AM, barber-sho

## Blockers and holds (content/learn/approved_queue.json, approvals.json)

- BLOCKED EN gta6-early-helicopter (2026-12-20 8:00 AM): gta6-early-helicopter-short.mp4: what it's made of changed since it was rendered: re-render (python -m studio.make_video episodes/gta6-early-helicopter.json --short)
- HELD ES gta6-black-panther-where (place 2026-12-13 12:30 PM): Dec 1 direct-read audit: the Belpoint Island animal is the purple 'Unique Panther' (VGC, Dexerto), not the black panther; the Short's premise needs a remake; keeps its series number
- HELD EN gta6-ninja-turtles-where (place 2026-12-12 8:00 AM): Dec 1 phase 2: location conflicting (Dexerto: water treatment facility north of Millport; GTABase: Waning Sands); hold until owner gameplay (Part E) or two explicit sources
- HELD ES gta6-fishing-pays (place 2026-12-16 12:30 PM): Dec 1 direct-read audit: catch-and-release rests on one independent source (GTABase) and 'pays nothing' on none; hold until a second direct source or our own gameplay; keeps its number
- HELD EN gta6-photo-mode-how (place 2026-12-18 8:00 AM): Dec 1 direct-read audit: pause-menu / from-the-prologue / no-weather claims single-source (eGamers relays one report); hold until our own gameplay or a second direct source
- HELD ES gta6-photo-mode-how (place 2026-12-16 7:00 PM): Dec 1 direct-read audit: pause-menu / from-the-prologue / no-weather claims single-source (eGamers relays one report); hold until our own gameplay or a second direct source

## Pending

- unfinished tasks: 0
- owner decisions waiting (docs/OWNER-TODO.md): #16 "retitle trivia"; #17 "actualiza el canal"; #18 Repository history cleanup; #19 Where the two tracker demo videos go + the map-directory sub; #20 Impact login alert (security); #22 "storage video public" (Impl 002.3 #3, Dec 6; owner: will do

## Next actions

- publishing: the slots above publish only if studio/approvals.py passes at the 3:45 AM run (worker); facts re-checked by the 2:04 AM nightly prep
- every scheduled job, its owner session and time: docs/AUTOMATION.md and docs/OPS-JOBS.md
- before research: `python -m studio.sources lookup <words>` (reuse verified claims) and `python -m studio.tasks pending` (don't redo finished work)
