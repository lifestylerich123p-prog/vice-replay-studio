# Vice Replay state (generated 2026-12-09 01:15 PM ET by `python -m studio.brief --save`; do not edit)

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
- next slots: 12-09 18:00 EN gta6-vintage-stanier [SCHEDULED]; 12-09 19:00 ES gta6-fuerza-gimnasios-es [SCHEDULED]; 12-10 08:00 EN gta6-black-bear-where [SCHEDULED]; 12-10 12:30 ES gta6-map-size-scale [SCHEDULED]; 12-10 18:00 EN gta6-car-dealership [SCHEDULED]; 12-10 19:00 ES gta6-mercado-pulgas-es [SCHEDULED]
- held (6): 2026-12-13 12:30 PM ES gta6-black-panther-where: Dec 1 direct-read audit: the Belpoint Island animal is the purple 'Uni | 2026-12-12 8:00 AM EN gta6-ninja-turtles-where: Dec 1 phase 2: location conflicting (Dexerto: water treatment facility | 2026-12-16 12:30 PM ES gta6-fishing-pays: Dec 1 direct-read audit: catch-and-release rests on one independent so | 2026-12-14 8:00 AM EN gta6-map-spanish-words: Dec 8: the word meanings (balsero = rafter / 1994 rafters; riquezas =  ...
- reserves: EN 6 / ES 6 eligible (rolling minimum EN 7 / ES 7)  BELOW MINIMUM: EN needs 1, ES needs 1 [full check Dec 09 10:23 ET]
- weekly targets: week of Dec 07 17 set
- unfinished tasks: 0
- recent corrections: site:latest-patch -> Latest patch 1.003.000 = Title Update 930.087.001 ; site:black-friday-wording -> Black Friday guide in the past tense ('When was...; title:gta6-interactive-map-howto-es -> Mapa interactivo de GTA 6: más de 50 lugares 🗺️ #G
- Everygen: 56 credits (read 2026-12-08T20:17Z); additional spending $0
- owner checklist: docs/OWNER-TODO.md (8 numbered items); continuity: docs/CONTINUITY.md section 8
- latest research: content/research/2026-12-01/opportunities-en.md, content/research/2026-12-01/opportunities-es.md
- rule: don't redo finished work (python -m studio.tasks pending); wake-ups: python -m studio.wakeup

## Completed recently (content/learn/ops-alerts.jsonl)

- 2026-12-09T12:42 worker · wakeup lXLnT5SN06Q gta6-nombres-espanol-mapa-es es: verified public; comment posted
- 2026-12-09T10:50 worker · es-director: ES reserves eligible 8 (brief) / 6 (reserve list), calendar full; semantic-fixes: ES titles white-fox, skunk-ape, vercetti-portal already natural (main), skip-time-sleep title changed to natural phrase + re-rendered + ev
- 2026-12-09T08:12 worker · wakeup EvXCsH-n8vc gta6-bank-vault-how: verified public; comment posted
- 2026-12-09T03:50 worker · publish-run: verified (only held tattoo y5GdfhrwDvM private by design); uploaded+scheduled EN black-bear-where VFz0YZBT7gg (Dec 10 8AM), ES map-size-scale _4eMhXE17qU (12:30PM), EN car-dealership 6j7fonCRcvc (6PM), ES mercado-pulgas-
- 2026-12-09T02:25 worker · nightly-prep: patchwatch quiet (only Online/leak headlines + non-Rockstar items, nothing changes our claims); fact re-checks done+stamped: black-bear-where EN Dec 10, car-dealership EN Dec 10, map-size-scale ES Dec 10, mercado-pulgas 
- 2026-12-08T19:12 worker · wakeup CIfW98SSsJI gta6-dinero-del-loro-es es: verified public; comment posted
- 2026-12-08T18:50 worker · wakeup WIjcIcp3jn4 gta6-atm-robbery-guide: verified public; comment posted
- 2026-12-08T16:22 main · job-optimizations-check: job optimizations verified Dec 8: nightly-prep logged comment counts EN 0 / ES 0 (replies step ran); inventory logged 'momentum: none'; the retired 9:13 PM replies and 2:47 PM momentum scheduled tasks are still disabled 
- 2026-12-08T16:35 main · growth-monetization: Dec 8 growth directive released (studio 65be43c, site ccb3877, live-verified): / and /es/ hreflang pair + sitecheck rule; ES popular list + map categories on both hubs; gift-guide match-your-console quick pick (baseline 
- 2026-12-08T15:07 main · upgrades: Dec 8 upgrade pass (studio eae13b52 + site 8292a3b9 released, live-verified): patch-notes guides EN+ES now cover update 1.003.001 (4 sources) + live hubs; new patch-lag check (studio.site_stale.patch_version_warnings, al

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
