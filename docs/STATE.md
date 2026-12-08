# Vice Replay state (generated 2026-12-08 01:11 PM ET by `python -m studio.brief --save`; do not edit)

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
- next slots: 12-08 18:00 EN gta6-atm-robbery-guide [SCHEDULED]; 12-08 19:00 ES gta6-dinero-del-loro-es [SCHEDULED]; 12-09 08:00 EN gta6-bank-vault-how [SCHEDULED]; 12-09 12:30 ES gta6-nombres-espanol-mapa-es [SCHEDULED]; 12-09 18:00 EN gta6-vintage-stanier [SCHEDULED]; 12-09 19:00 ES gta6-fuerza-gimnasios-es [SCHEDULED]
- held (6): 2026-12-13 12:30 PM ES gta6-black-panther-where: Dec 1 direct-read audit: the Belpoint Island animal is the purple 'Uni | 2026-12-12 8:00 AM EN gta6-ninja-turtles-where: Dec 1 phase 2: location conflicting (Dexerto: water treatment facility | 2026-12-16 12:30 PM ES gta6-fishing-pays: Dec 1 direct-read audit: catch-and-release rests on one independent so | 2026-12-14 8:00 AM EN gta6-map-spanish-words: Dec 8: the word meanings (balsero = rafter / 1994 rafters; riquezas =  ...
- reserves: EN 8 / ES 8 eligible (rolling minimum EN 7 / ES 7)
- weekly targets: week of Dec 07 17 set
- unfinished tasks: 0
- recent corrections: site:latest-patch -> Latest patch 1.003.000 = Title Update 930.087.001 ; site:black-friday-wording -> Black Friday guide in the past tense ('When was...; title:gta6-interactive-map-howto-es -> Mapa interactivo de GTA 6: más de 50 lugares 🗺️ #G
- Everygen: 56 credits (read 2026-12-02T18:22Z); additional spending $0
- owner checklist: docs/OWNER-TODO.md (8 numbered items); continuity: docs/CONTINUITY.md section 8
- latest research: content/research/2026-12-01/opportunities-en.md, content/research/2026-12-01/opportunities-es.md
- rule: don't redo finished work (python -m studio.tasks pending); wake-ups: python -m studio.wakeup

## Completed recently (content/learn/ops-alerts.jsonl)

- 2026-12-08T12:42 worker · wakeup KYdaOJ_yEQA gta6-interactive-map-howto es: verified public; comment posted
- 2026-12-08T10:45 worker · es-director: ES titles due Dec 9-10 (map-size-scale, mercado-pulgas) already natural, marked FIXED; registered ES reserve gta6-bank-vault-how:es (READY dec7-es-bancos, ledger reused, pronounce ok) -> ES reserves 6/7 (EN 6/7); no more
- 2026-12-08T08:12 worker · wakeup LO_CoEgjwQU gta6-focus-how-to-raise: verified public; comment posted
- 2026-12-08T04:55 worker · publish-run: verified; uploaded+scheduled EN bank-vault-how EvXCsH-n8vc (Dec 9 8AM), ES nombres-espanol-mapa-es lXLnT5SN06Q (12:30PM), EN vintage-stanier KMB747OGgkQ (6PM), ES fuerza-gimnasios-es 1vq86-l_KY0 (7PM); wake-ups booked; t
- 2026-12-08T02:50 worker · nightly-prep: Patchwatch: money-glitch / graphics headlines do not touch our claims (parrot cash, bank vault) = quiet. Dec 9 slots re-checked (sourcecheck all quotes found, no blockers), re-rendered, AUTO_APPROVED: bank-vault-how EN 8
- 2026-12-07T20:56 main · overnight-order: Owner Dec 7-8 overnight order recorded (decision overnight-autonomy-dec7, v41). Calendar: every EN+ES slot booked through Dec 15; unbooked gate-qualified reserves 2 EN + 2 ES (min 3, target 7). Instagram: 2 overdue + 2 d
- 2026-12-07T20:55 main · affiliate-mail: Gmail (from:impact.com OR razer OR from:amazon.com, newer_than:2d): no threads. studio.affiliate status: Razer gate PASS (/gear/, /es/equipo/ only); Rakuten/GameStop/Newegg discontinued, SteelSeries closed. Nothing to ch
- 2026-12-07T19:12 worker · wakeup b-qtu45Pnf0 gta6-car-dealership es: ES 7 PM Short verified public on YouTube; comment posted (no --ig).
- 2026-12-07T18:12 worker · wakeup xvdv_rsJNEM gta6-military-base-jets: EN 6 PM Short (map spot #14) verified public on YouTube; comment posted (no --ig).
- 2026-12-07T18:20 main · week2-directive: Week 2 (owner Dec 7): jobs optimized (9:13 PM replies + 2:47 PM momentum DISABLED, rollback in docs/AUTOMATION.md; map-v2-precheck deleted; check-in Dec 8 4:20 PM ET). Experiments reviewed (docs/DECEMBER-PLAN.md): ops wo

## Blockers and holds (content/learn/approved_queue.json, approvals.json)

- BLOCKED EN gta6-early-helicopter (2026-12-20 8:00 AM): gta6-early-helicopter-short.mp4: what it's made of changed since it was rendered: re-render (python -m studio.make_video episodes/gta6-early-helicopter.json --short)
- HELD ES gta6-black-panther-where (place 2026-12-13 12:30 PM): Dec 1 direct-read audit: the Belpoint Island animal is the purple 'Unique Panther' (VGC, Dexerto), not the black panther; the Short's premise needs a remake; keeps its series number
- HELD EN gta6-ninja-turtles-where (place 2026-12-12 8:00 AM): Dec 1 phase 2: location conflicting (Dexerto: water treatment facility north of Millport; GTABase: Waning Sands); hold until owner gameplay (Part E) or two explicit sources
- HELD ES gta6-fishing-pays (place 2026-12-16 12:30 PM): Dec 1 direct-read audit: catch-and-release rests on one independent source (GTABase) and 'pays nothing' on none; hold until a second direct source or our own gameplay; keeps its number
- HELD EN gta6-map-spanish-words (place 2026-12-14 8:00 AM): Dec 8: the word meanings (balsero = rafter / 1994 rafters; riquezas = riches; abismo = abyss) rest on search summaries only; every dictionary/reference host is proxy-refused and no readable gaming article states them. The meanings are the payoff, so no rewording; slot given to reserve gta6-buy-house
- HELD EN gta6-photo-mode-how (place 2026-12-18 8:00 AM): Dec 1 direct-read audit: pause-menu / from-the-prologue / no-weather claims single-source (eGamers relays one report); hold until our own gameplay or a second direct source
- HELD ES gta6-photo-mode-how (place 2026-12-16 7:00 PM): Dec 1 direct-read audit: pause-menu / from-the-prologue / no-weather claims single-source (eGamers relays one report); hold until our own gameplay or a second direct source

## Pending

- unfinished tasks: 0
- owner decisions waiting (docs/OWNER-TODO.md): #16 "retitle trivia"; #17 "actualiza el canal"; #18 Repository history cleanup; #19 Where the two tracker demo videos go + the map-directory sub; #20 Impact login alert (security); #22 ~~"storage video public"~~ **DONE Dec 7 ~4:05 PM ET (owner),

## Next actions

- publishing: the slots above publish only if studio/approvals.py passes at the 3:45 AM run (worker); facts re-checked by the 2:04 AM nightly prep
- every scheduled job, its owner session and time: docs/AUTOMATION.md and docs/OPS-JOBS.md
- before research: `python -m studio.sources lookup <words>` (reuse verified claims) and `python -m studio.tasks pending` (don't redo finished work)
