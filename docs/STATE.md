# Vice Replay state (generated 2026-12-14 01:21 PM ET by `python -m studio.brief --save`; do not edit)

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
- next slots: 12-14 18:00 EN gta6-ghost-ship-where [SCHEDULED]; 12-14 19:00 ES gta6-game-awards-goty-win [SCHEDULED]; 12-15 08:00 EN gta6-hunting-where [SCHEDULED]; 12-15 12:30 ES gta6-sell-cars-where [SCHEDULED]; 12-15 18:00 EN gta6-fast-travel-skip [SCHEDULED]; 12-15 19:00 ES gta6-sin-doblaje-es [SCHEDULED]
- held (4): 2026-12-16 12:30 PM ES gta6-fishing-pays: Dec 1 direct-read audit: catch-and-release rests on one independent so | 2026-12-14 8:00 AM EN gta6-map-spanish-words: Dec 8: the word meanings (balsero = rafter / 1994 rafters; riquezas =  | 2026-12-18 8:00 AM EN gta6-photo-mode-how: Dec 1 direct-read audit: pause-menu / from-the-prologue / no-weather c | 2026-12-16 7:00 PM ES gta6-photo-mode-how: Dec 1 direct-read audit: pause-menu / from-the-prologue / no-weather c
- reserves: EN 9 / ES 7 eligible (rolling minimum EN 7 / ES 7) [full check Dec 14 10:28 ET]
- weekly targets: week of Dec 14 17 set; last week 4 HIT, 3 MISS, 2 NO BASELINE, 10 PENDING
- unfinished tasks: 0
- recent corrections: site:latest-patch -> Latest patch 1.003.000 = Title Update 930.087.001 ; site:black-friday-wording -> Black Friday guide in the past tense ('When was...; title:gta6-interactive-map-howto-es -> Mapa interactivo de GTA 6: más de 50 lugares 🗺️ #G
- Everygen: 56 credits (read 2026-12-08T20:17Z); additional spending $0
- owner checklist: docs/OWNER-TODO.md (9 numbered items); continuity: docs/CONTINUITY.md section 8
- latest research: content/research/2026-12-01/opportunities-en.md, content/research/2026-12-01/opportunities-es.md
- rule: don't redo finished work (python -m studio.tasks pending); wake-ups: python -m studio.wakeup

## Completed recently (content/learn/ops-alerts.jsonl)

- 2026-12-14T13:25 main · daily-report: 1:05 PM report (Dec 14, Monday): approvals verify = only the held tattoo ES (y5GdfhrwDvM, private by design); calcheck --live the same one known item; sitecheck --live 323 pages, 102 indexable = 102 in sitemap, live d17e
- 2026-12-14T12:42 worker · wakeup RkxLHrUxR5U gta6-bank-vault-how es: verified public; comment posted
- 2026-12-14T11:20 worker · es-director: ES reserves were 6/7: built the Spanish version of the EN reserve gta6-snap-gun-how-to (same 13/13 directly read quotes ledger; natural Latin American text, ES cards + title, pronounce ok, frames checked, QA no blockers,
- 2026-12-14T09:29 main · traffic spikes dec1+dec6: Traffic spike breakdown: Dec 6 (134 page views) = ChatGPT's site audit, 114 loads from Chrome/macOS 1:55-2:05 PM ET; Dec 1 (118) = unidentified crawler, ~85 single-page loads 4:52-5:00 PM ET, not our tools. Without both,
- 2026-12-14T09:20 main · audit dec14: ChatGPT independent health audit (08:53 ET) verified finding by finding: 52 pins, CI pass, Dec 15 bookings, rights holds CONFIRMED; FIXED: map source-confidence wording ('2+ independent sources agree' / 'cross-checked', 
- 2026-12-14T08:12 worker · wakeup 8oPQBaq1BQQ gta6-buy-houses: verified public; comment posted
- 2026-12-14T04:30 worker · publish-run: follow-up: mapseries number (sell-jewelry-where ES Dec 16 is now spot #45, episode renumbered) + ES re-rendered and evaluated (NEEDS_REVIEW only for the 2-day recheck, done in the Dec 15 prep); black-panther-where episod
- 2026-12-14T03:50 worker · publish-run: verified (only held tattoo y5GdfhrwDvM private by design); uploaded+scheduled EN hunting-where VNb02-qFeWU (Dec 15 8AM), ES sell-cars-where IK-laHLQJ_I (12:30PM), EN fast-travel-skip SvfJV_165WU (6PM), ES sin-doblaje-es 
- 2026-12-14T02:40 worker · nightly-prep: patchwatch quiet (1.003.001 / Dec 8 headlines = patch already in patches.json; no claim in the Dec 15 slots touched); fact re-checks done+stamped, re-rendered and AUTO_APPROVED for Dec 15: hunting-where EN 8AM, sell-cars
- 2026-12-13T22:05 main · reserve check: ES reserves 6/7 (below minimum by 1): gta6-portal-necesita-ps5-es (Dec 19 12:30 PM ES) was edited by the Dec 13 helper (card lines shortened) after registration -> next inventory run: re-evaluate, re-render, re-register 

## Blockers and holds (content/learn/approved_queue.json, approvals.json)

- BLOCKED EN gta6-early-helicopter (2026-12-20 8:00 AM): gta6-early-helicopter-short.mp4: what it's made of changed since it was rendered: re-render (python -m studio.make_video episodes/gta6-early-helicopter.json --short)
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
