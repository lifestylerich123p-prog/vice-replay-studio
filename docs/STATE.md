# Vice Replay state (generated 2026-12-10 01:13 PM ET by `python -m studio.brief --save`; do not edit)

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
- next slots: 12-10 18:00 EN gta6-car-dealership [SCHEDULED]; 12-10 19:00 ES gta6-mercado-pulgas-es [SCHEDULED]; 12-11 08:00 EN gta6-dexter-apartment-map [SCHEDULED]; 12-11 12:30 ES gta6-white-fox-where [SCHEDULED]; 12-11 18:00 EN gta6-skunk-ape-where [SCHEDULED]; 12-11 19:00 ES gta6-giant-crab [SCHEDULED]
- held (6): 2026-12-13 12:30 PM ES gta6-black-panther-where: Dec 1 direct-read audit: the Belpoint Island animal is the purple 'Uni | 2026-12-12 8:00 AM EN gta6-ninja-turtles-where: Dec 1 phase 2: location conflicting (Dexerto: water treatment facility | 2026-12-16 12:30 PM ES gta6-fishing-pays: Dec 1 direct-read audit: catch-and-release rests on one independent so | 2026-12-14 8:00 AM EN gta6-map-spanish-words: Dec 8: the word meanings (balsero = rafter / 1994 rafters; riquezas =  ...
- reserves: EN 9 / ES 7 eligible (rolling minimum EN 7 / ES 7) [full check Dec 10 05:42 ET]
- weekly targets: week of Dec 07 17 set
- unfinished tasks: 0
- recent corrections: site:latest-patch -> Latest patch 1.003.000 = Title Update 930.087.001 ; site:black-friday-wording -> Black Friday guide in the past tense ('When was...; title:gta6-interactive-map-howto-es -> Mapa interactivo de GTA 6: más de 50 lugares 🗺️ #G
- Everygen: 56 credits (read 2026-12-08T20:17Z); additional spending $0
- owner checklist: docs/OWNER-TODO.md (8 numbered items); continuity: docs/CONTINUITY.md section 8
- latest research: content/research/2026-12-01/opportunities-en.md, content/research/2026-12-01/opportunities-es.md
- rule: don't redo finished work (python -m studio.tasks pending); wake-ups: python -m studio.wakeup

## Completed recently (content/learn/ops-alerts.jsonl)

- 2026-12-10T12:42 worker · wakeup _4eMhXE17qU gta6-map-size-scale es: verified public; comment posted
- 2026-12-10T10:50 worker · es-director: ES reserves 7/7 eligible, calendar full; semantic-fixes: sin-doblaje-es ES title -> natural phrase "¿GTA 6 tiene doblaje al español? Voces en inglés #GTA6" + re-rendered + evaluated (NEEDS_REVIEW only for 2-day recheck, 
- 2026-12-10T08:12 worker · wakeup VFz0YZBT7gg gta6-black-bear-where: verified public; comment posted
- 2026-12-10T05:50 main · daily-merge: Merged claude/daily-2026-12-10 (manifest verified, 17 files): sell-jewelry (ES Dec 16) unblocked with direct Game8/GTABase/GamesRadar reads, 14/14 quotes; renders for sell-cars, skip-time-sleep, ghost-ship; QA 0 blockers
- 2026-12-10T03:50 worker · publish-run: verified (only held tattoo y5GdfhrwDvM private by design); uploaded+scheduled EN dexter-apartment-map JnPmmVmyqgo (Dec 11 8AM), ES white-fox-where OGRl6McD_WY (12:30PM), EN skunk-ape-where nklvEI0B65E (6PM), ES giant-cra
- 2026-12-10T02:40 worker · nightly-prep: patchwatch quiet (no new Rockstar patch); fact re-checks done+stamped, re-rendered and AUTO_APPROVED for Dec 11: dexter-apartment-map EN 8AM, white-fox-where ES 12:30, skunk-ape-where EN 6PM, giant-crab ES 7PM; skunk-ape
- 2026-12-09T19:12 worker · wakeup 1vq86-l_KY0 gta6-fuerza-gimnasios-es es: verified public; comment posted
- 2026-12-09T18:12 worker · wakeup KMB747OGgkQ gta6-vintage-stanier: verified public; comment posted
- 2026-12-09T15:30 worker · inventory: momentum: none (winners interactive-map 5.0x, ps5-ssd 9.3x: no READY unbooked follow-up). Held: none due (tracker-promo Dec 19 / early-helicopter Dec 20 later). Reserves: built EN reserve gta6-snap-gun-how-to (candidate 
- 2026-12-09T14:25 main · tiktok-files: Dec 10 TikTok files pushed to tiktok-files (6c9706a): black-bear-where EN, map-size-scale ES (re-rendered: the local copy was a stale 20 s render, upload is 14.8 s), car-dealership EN, mercado-pulgas-es ES; durations mat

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
