# Vice Replay state (generated 2026-12-13 04:58 PM ET by `python -m studio.brief --save`; do not edit)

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
- next slots: 12-13 18:00 EN gta6-map-size-scale [SCHEDULED]; 12-13 19:00 ES gta6-hunting-where [SCHEDULED]; 12-14 08:00 EN gta6-buy-houses [SCHEDULED]; 12-14 12:30 ES gta6-bank-vault-how [SCHEDULED]; 12-14 18:00 EN gta6-ghost-ship-where [SCHEDULED]; 12-14 19:00 ES gta6-game-awards-goty-win [SCHEDULED]
- held (5): 2026-12-13 12:30 PM ES gta6-black-panther-where: Dec 1 direct-read audit: the Belpoint Island animal is the purple 'Uni | 2026-12-16 12:30 PM ES gta6-fishing-pays: Dec 1 direct-read audit: catch-and-release rests on one independent so | 2026-12-14 8:00 AM EN gta6-map-spanish-words: Dec 8: the word meanings (balsero = rafter / 1994 rafters; riquezas =  | 2026-12-18 8:00 AM EN gta6-photo-mode-how: Dec 1 direct-read audit: pause-menu / from-the-prologue / no-weather c ...
- reserves: EN 9 / ES 7 eligible (rolling minimum EN 7 / ES 7) [full check Dec 13 16:45 ET]
- weekly targets: week of Dec 07 17 set
- unfinished tasks: 0
- recent corrections: site:latest-patch -> Latest patch 1.003.000 = Title Update 930.087.001 ; site:black-friday-wording -> Black Friday guide in the past tense ('When was...; title:gta6-interactive-map-howto-es -> Mapa interactivo de GTA 6: más de 50 lugares 🗺️ #G
- Everygen: 56 credits (read 2026-12-08T20:17Z); additional spending $0
- owner checklist: docs/OWNER-TODO.md (9 numbered items); continuity: docs/CONTINUITY.md section 8
- latest research: content/research/2026-12-01/opportunities-en.md, content/research/2026-12-01/opportunities-es.md
- rule: don't redo finished work (python -m studio.tasks pending); wake-ups: python -m studio.wakeup

## Completed recently (content/learn/ops-alerts.jsonl)

- 2026-12-13T17:10 main · report 1:05 PM Dec 13: merged claude/daily-2026-12-13 (helper branched before the Dec 12 merge; JSON conflicts merged key by key, QC db rows combined, quota kept ours); doctor: Dec 19 EN has two PlayStation gift tutorials and no map Short (map
- 2026-12-13T16:58 main · instagram drain: posted Reels Dg44r7YCLHD, Dg5e-s_uhwe, Dg54yaAy2_e (4/4 cap reached with Dg4xovDBBNm); one drain run exited after posting because GitHub Pages took 9 min to deploy the temporary video copy (tool waits 5 min); leftover r/
- 2026-12-13T16:50 worker · inventory: momentum: none (no Short at 3x+ matched baseline, no READY follow-up). Held: none due (tracker-promo Dec 19 / early-helicopter Dec 20 BLOCKED, fix_by later). Reserves EN 9 / ES 7 eligible (min 7/7): no production needed 
- 2026-12-13T12:42 worker · wakeup zapDsfFlt4s gta6-relacion-jason-lucia-es es: verified public; comment posted
- 2026-12-13T11:55 worker · es-director: ES reserves 7/7 eligible (min 7), calendar full; sell-cars-where ES: no Dec 13 scout result arrived, applied the editorial fallback (carros in title, narration, cards, description, tags; owner Dec 7 fallback, recorded as
- 2026-12-13T08:12 worker · wakeup txzA3kZageg gta6-vercetti-portal: verified public; comment posted
- 2026-12-13T06:55 worker · publish-run: RUN LATE (worker outage, see nightly-prep line): verified (only held tattoo y5GdfhrwDvM private by design); uploaded+scheduled EN buy-houses 8oPQBaq1BQQ (Dec 14 8AM), ES bank-vault-how RkxLHrUxR5U (12:30PM), EN ghost-shi
- 2026-12-13T06:45 worker · nightly-prep: RUN LATE: the worker was down ~20 h (Dec 12 ~8:10 AM to Dec 13 6:26 AM ET); missed Dec 12 es-director, footage-mail, inventory (all low-priority, no due items; reserves EN 9 / ES 8) and the Dec 13 2:04 AM prep + 3:45 AM 
- 2026-12-13T06:56 main · instagram drain: posted Reel Dg4xovDBBNm (overdue Dec 12 item); 4 still queued, drain continues with 60-min spacing within the 4/day cap
- 2026-12-13T06:55 main · report 1:05 PM Dec 12 (late): trigger reached the main chat ~17 h late; no ops-worker job logged after Dec 12 8:12 AM and worker runs from at least Dec 12 7:10 PM ET ended with 'usage limit reached' until the 6 AM ET weekly reset (missed: Dec 12 12:3

## Blockers and holds (content/learn/approved_queue.json, approvals.json)

- BLOCKED EN gta6-early-helicopter (2026-12-20 8:00 AM): gta6-early-helicopter-short.mp4: what it's made of changed since it was rendered: re-render (python -m studio.make_video episodes/gta6-early-helicopter.json --short)
- HELD ES gta6-black-panther-where (place 2026-12-13 12:30 PM): Dec 1 direct-read audit: the Belpoint Island animal is the purple 'Unique Panther' (VGC, Dexerto), not the black panther; the Short's premise needs a remake; keeps its series number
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
