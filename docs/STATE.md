# Vice Replay state (generated 2026-12-09 02:05 AM ET by `python -m studio.brief --save`; do not edit)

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
- next slots: 12-09 08:00 EN gta6-bank-vault-how [SCHEDULED]; 12-09 12:30 ES gta6-nombres-espanol-mapa-es [SCHEDULED]; 12-09 18:00 EN gta6-vintage-stanier [SCHEDULED]; 12-09 19:00 ES gta6-fuerza-gimnasios-es [SCHEDULED]; 12-10 08:00 EN gta6-black-bear-where [NEEDS_REVIEW]; 12-10 12:30 ES gta6-map-size-scale [NEEDS_REVIEW]
- held (6): 2026-12-13 12:30 PM ES gta6-black-panther-where: Dec 1 direct-read audit: the Belpoint Island animal is the purple 'Uni | 2026-12-12 8:00 AM EN gta6-ninja-turtles-where: Dec 1 phase 2: location conflicting (Dexerto: water treatment facility | 2026-12-16 12:30 PM ES gta6-fishing-pays: Dec 1 direct-read audit: catch-and-release rests on one independent so | 2026-12-14 8:00 AM EN gta6-map-spanish-words: Dec 8: the word meanings (balsero = rafter / 1994 rafters; riquezas =  ...
- reserves: EN 8 / ES 7 eligible (rolling minimum EN 7 / ES 7) [full check Dec 08 15:33 ET]
- weekly targets: week of Dec 07 17 set
- unfinished tasks: 0
- recent corrections: site:latest-patch -> Latest patch 1.003.000 = Title Update 930.087.001 ; site:black-friday-wording -> Black Friday guide in the past tense ('When was...; title:gta6-interactive-map-howto-es -> Mapa interactivo de GTA 6: más de 50 lugares 🗺️ #G
- Everygen: 56 credits (read 2026-12-08T20:17Z); additional spending $0
- owner checklist: docs/OWNER-TODO.md (8 numbered items); continuity: docs/CONTINUITY.md section 8
- latest research: content/research/2026-12-01/opportunities-en.md, content/research/2026-12-01/opportunities-es.md
- rule: don't redo finished work (python -m studio.tasks pending); wake-ups: python -m studio.wakeup

## Completed recently (content/learn/ops-alerts.jsonl)

- 2026-12-08T19:12 worker · wakeup CIfW98SSsJI gta6-dinero-del-loro-es es: verified public; comment posted
- 2026-12-08T18:50 worker · wakeup WIjcIcp3jn4 gta6-atm-robbery-guide: verified public; comment posted
- 2026-12-08T16:22 main · job-optimizations-check: job optimizations verified Dec 8: nightly-prep logged comment counts EN 0 / ES 0 (replies step ran); inventory logged 'momentum: none'; the retired 9:13 PM replies and 2:47 PM momentum scheduled tasks are still disabled 
- 2026-12-08T16:35 main · growth-monetization: Dec 8 growth directive released (studio 65be43c, site ccb3877, live-verified): / and /es/ hreflang pair + sitecheck rule; ES popular list + map categories on both hubs; gift-guide match-your-console quick pick (baseline 
- 2026-12-08T15:07 main · upgrades: Dec 8 upgrade pass (studio eae13b52 + site 8292a3b9 released, live-verified): patch-notes guides EN+ES now cover update 1.003.001 (4 sources) + live hubs; new patch-lag check (studio.site_stale.patch_version_warnings, al
- 2026-12-08T14:50 worker · inventory: momentum: none (winners interactive-map 5.4x and ps5-ssd 10x have no READY unbooked follow-up; opportunities READY none). Held items: ninja-turtles EN Dec 12 and black-panther ES Dec 13 already replaced in the queue (xbo
- 2026-12-08T14:35 main · instagram: Instagram Dec 8: Reels DgsnJmbBX8K (13:05) + DgsuPG_oTsz (14:08) posted; drain fix (after a spacing gap it waits the measured remainder, not 60 min; test added); 3rd Reel due ~15:08 within cap 4 + 60-min spacing; remaini
- 2026-12-08T14:35 main · amazon-recovery: Amazon recovery live (site 125059f, verified 14:10 ET): quick answer+pick on 10 storage/gear pages, on-page affiliate click count from Dec 9, funnel in studio.funnel, launch batch amazon-recovery-2026-12-08 (72 h Dec 11,
- 2026-12-08T14:35 main · longform-check: Long-form (Analytics thru Dec 5, lifetime, preliminary): ATM guide 6 views (2 search) / 4 min / 43.6% viewed / +0 subs; map-secrets 4 views (2 search) / 2 min / 51.1% / +0 subs; CTR + website referrals unavailable; $0 sp
- 2026-12-08T14:25 main · daily-report: 1:05 PM report (Dec 8): approvals verify = only the held tattoo ES (by design); calcheck --live no problems; sitecheck --live 0 problems/31 warnings; affscan --live 0 tagged/0 ambiguous; Gmail affiliate: no threads. Wind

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
