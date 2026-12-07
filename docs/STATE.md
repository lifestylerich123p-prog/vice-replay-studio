# Vice Replay state (generated 2026-12-07 01:42 PM ET by `python -m studio.brief --save`; do not edit)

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
- next slots: 12-07 18:00 EN gta6-military-base-jets [SCHEDULED]; 12-07 19:00 ES gta6-car-dealership [SCHEDULED]; 12-08 08:00 EN gta6-focus-how-to-raise [SCHEDULED]; 12-08 12:30 ES gta6-interactive-map-howto [SCHEDULED]; 12-08 18:00 EN gta6-atm-robbery-guide [SCHEDULED]; 12-08 19:00 ES gta6-dinero-del-loro-es [SCHEDULED]
- held (5): 2026-12-13 12:30 PM ES gta6-black-panther-where: Dec 1 direct-read audit: the Belpoint Island animal is the purple 'Uni | 2026-12-12 8:00 AM EN gta6-ninja-turtles-where: Dec 1 phase 2: location conflicting (Dexerto: water treatment facility | 2026-12-16 12:30 PM ES gta6-fishing-pays: Dec 1 direct-read audit: catch-and-release rests on one independent so | 2026-12-18 8:00 AM EN gta6-photo-mode-how: Dec 1 direct-read audit: pause-menu / from-the-prologue / no-weather c ...
- unfinished tasks: 0
- recent corrections: site:latest-patch -> Latest patch 1.003.000 = Title Update 930.087.001 ; site:black-friday-wording -> Black Friday guide in the past tense ('When was...; title:gta6-interactive-map-howto-es -> Mapa interactivo de GTA 6: más de 50 lugares 🗺️ #G
- Everygen: 56 credits (read 2026-12-02T18:22Z); additional spending $0
- owner checklist: docs/OWNER-TODO.md (7 numbered items); continuity: docs/CONTINUITY.md section 8
- latest research: content/research/2026-12-01/opportunities-en.md, content/research/2026-12-01/opportunities-es.md
- rule: don't redo finished work (python -m studio.tasks pending); wake-ups: python -m studio.wakeup

## Completed recently (content/learn/ops-alerts.jsonl)

- 2026-12-07T13:25 worker · es-director: URGENT metadata item done before its 12:00 ET Dec 8 deadline: ES title of scheduled gta6-interactive-map-howto (KYdaOJ_yEQA) corrected from "con todos los lugares" to "Mapa interactivo de GTA 6: más de 50 lugares 🗺️ #GTA
- 2026-12-07T12:42 worker · wakeup AIm2QYbVff8 gta6-barber-shop-where es: ES 12:30 PM Short (the barber-shop replacement-candidate that qualified under the source policy) verified public on YouTube; comment posted (no --ig).
- 2026-12-07T10:40 worker · es-director: Dec 7 (continuation-dec7): ES slots filled through Dec 16. Policy items re-read under the current source policy: map-size-scale ES Dec 10 + EN Dec 13 and white-fox ES Dec 11 now clear (5/5 and 24/24 quotes, no blockers) 
- 2026-12-07T08:12 worker · wakeup 9TN_YeuP1Xk gta6-interactive-map-howto: EN 8 AM Short verified public on YouTube; comment posted (no --ig).
- 2026-12-07T09:05 main · live-hub: Live updates page: no new line added. Candidate news: Rockstar gave France's National Library (BnF) a GTA 6 development archive on Dec 3, researchers only from early 2027 (read directly: GamesRadar, citing Le Parisien). 
- 2026-12-07T08:46 main · instagram-queue: IG posted the overdue Christmas carousel '5 gift mistakes' (https://www.instagram.com/p/DgpkY_lIB0E/; sheet checked: text fits, no emoji boxes, links only to vicereplay.com/gifts). Queue: 7 Reels still waiting (4 overdue
- 2026-12-07T13:16 ? · companion-2-live: PASS: Companion 2 live (studio 4dd46ed, site 9bd383b; full suite 844 passed), separate release after companion-1-live. Live: /js/search-en.json 153 answers from 41 pages, /js/search-es.json 118 from 29; /e/answer/ 200; /
- 2026-12-07T13:09 ? · companion-1-live: PASS: Companion 1 live (studio bed5eca, site fa5c403). Live read-back: /site.webmanifest 200 lang en, /es/site.webmanifest 200 lang es; /sw.js 200 with V=c9d0e064f4 = build; /offline/ 200 noindex; icon-192/512 + apple-to
- 2026-12-07T13:02 ? · corrections-live: PASS: corrections release live (studio 5f01d86, site 37d6d39), separate from buying-pages and editorial. Live: money guides EN/ES without 'Veteran Hunted' / 'Bret texts Jason' / catch-and-release; map-size guide with Roc
- 2026-12-07T12:56 ? · editorial-live: PASS: editorial release live (studio a7c0065, site 5f9dc6a). Gates: Map v2 + buying-pages read-backs PASS; patchwatch nothing newer than 1.003; VICE 1.178/2.34 GB + GamesRadar ~1.2/2.3 GB quotes re-read unchanged; Rockst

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
