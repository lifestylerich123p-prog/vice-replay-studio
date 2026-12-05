# Vice Replay state (generated 2026-12-04 07:51 PM ET by `python -m studio.brief --save`; do not edit)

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
- next slots: 12-05 08:00 EN gta6-ultimate-cars-where [SCHEDULED]; 12-05 12:30 ES gta6-ps5-ssd-equivocado-es [SCHEDULED]; 12-05 18:00 EN gta6-ufo-where [SCHEDULED]; 12-05 19:00 ES gta6-ufo-where [SCHEDULED]; 12-06 08:00 EN gta6-ps5-ssd-wrong-buy [NEEDS_REVIEW]; 12-06 12:30 ES gta6-ps5-pro-worth-it-buy [NEEDS_REVIEW]
- held (8): 2026-12-06 8:00 AM EN gta6-early-helicopter: Dec 4 (owner-approved scoped release pass): SOURCE HOLD CLEARED (PC Ga | 2026-12-05 6:00 PM EN gta6-white-fox-where: Dec 1: corrected to the verified location (field with small ponds near | 2026-12-05 6:00 PM EN gta6-black-panther-where: Dec 1 direct-read audit: the Belpoint Island animal is the purple 'Uni | 2026-12-13 12:30 PM ES gta6-black-panther-where: Dec 1 direct-read audit: the Belpoint Island animal is the purple 'Uni ...
- unfinished tasks: 0
- recent corrections: pin:hunting-brets-first-hunt -> en el extremo norte de Lummox County; media:map-demo-shoe -> re-recorded from the current site: '(52)', 'guides; claim:gta6-tattoo-shops-where#1,#2 -> held (private, no publish time)
- Everygen: 56 credits (read 2026-12-02T18:22Z); additional spending $0
- owner checklist: docs/OWNER-TODO.md (7 numbered items); continuity: docs/CONTINUITY.md section 8
- latest research: content/research/2026-12-01/opportunities-en.md, content/research/2026-12-01/opportunities-es.md
- rule: don't redo finished work (python -m studio.tasks pending); wake-ups: python -m studio.wakeup

## Completed recently (content/learn/ops-alerts.jsonl)

- 2026-12-04T19:51 main · compaction-protection: Verified on a real compaction: the hook ran (startup/compact) but printed 20.6 KB, so it was saved to a file with a 2 KB preview and the state brief never reached context. Fixed: state brief first, decisions --brief = on
- 2026-12-04T19:50 main · compaction-protection: Owner Dec 5 (autocompact 400K): decision context-compaction-dec5 (decisions v18); parent-folder SessionStart hook (tools/install_session_hooks.py) so the main chat recovers decisions + brief after every compaction (it ne
- 2026-12-04T19:12 worker · wakeup 9vkJW_iUlxc gta6-hialeah-balsero-es es: ES 7 PM Short verified public on YouTube; comment posted (no --ig).
- 2026-12-04T18:12 worker · wakeup EhUFepOB3EA gta6-mod-shops: EN 6 PM Short verified public on YouTube; comment posted (no --ig).
- 2026-12-04T14:45 worker · inventory: Conservation: no policy item due before Dec 7 (next: 3-lugares-secretos-es + alligators handled); all registered reserves verify OK; no new reserve built (EN/ES general reserve builds deferred to Dec 6+ per conservation)
- 2026-12-04T13:40 main · daily-report: 1:05 PM (conservation): verify + calcheck clean except held ES tattoo (by design); sitecheck live 0 problems; Remote Play FAQ live; IG posted 2 Reels + regalos carousel; affiliate mail: none; TikTok files for Sat pushed 
- 2026-12-04T12:42 worker · wakeup ebh3EME5HAo gta6-keep-stolen-car es: ES 12:30 PM Short verified public on YouTube; comment posted (no --ig).
- 2026-12-04T10:30 worker · es-director: Conservation check only (no new research): ES slots Dec 4-7 all filled in approved_queue (keep-stolen-car, hialeah, ps5-ssd-equivocado, ufo, ps5-pro, primera-persona, barber-shop, car-dealership); Dec 4-5 uploaded+schedu
- 2026-12-04T08:12 worker · wakeup ICl4UfUd3eg gta6-keep-stolen-car: EN 8 AM Short verified public on YouTube; comment posted (no --ig).
- 2026-12-04T03:55 worker · publish-run: verify: nothing to fix (held tattoo y5GdfhrwDvM stays private by design). Uploaded+scheduled (scheduled, NOT published): EN ultimate-cars Dec 5 8AM (3ZnShxwD4vQ), ES ps5-ssd-equivocado Dec 5 12:30PM (6HlIW0v_ZnI), EN ufo

## Blockers and holds (content/learn/approved_queue.json, approvals.json)

- HELD EN gta6-early-helicopter (place 2026-12-06 8:00 AM): Dec 4 (owner-approved scoped release pass): SOURCE HOLD CLEARED (PC Gamer + VICE read directly, 6/6 quotes machine-checked; episode rewritten to the atomic dock claim, re-rendered, studio.vice publish 0 blockers, gate NEEDS_REVIEW only for the 2-day fact re-check). Still held for SCHEDULING only: ev
- HELD EN gta6-white-fox-where (place 2026-12-05 6:00 PM): Dec 1: corrected to the verified location (field with small ponds near Emerald Springs), but the English gate needs a map card and Emerald Springs isn't a printed label on Rockstar's map; held until a pin anchor is verified (gameplay, or 2 direct sources naming a printed label). Spanish version stay
- HELD EN gta6-black-panther-where (place 2026-12-05 6:00 PM): Dec 1 direct-read audit: the Belpoint Island animal is the purple 'Unique Panther' (VGC, Dexerto), not the black panther; the Short's premise needs a remake; keeps its series number
- HELD ES gta6-black-panther-where (place 2026-12-13 12:30 PM): Dec 1 direct-read audit: the Belpoint Island animal is the purple 'Unique Panther' (VGC, Dexerto), not the black panther; the Short's premise needs a remake; keeps its series number
- HELD EN gta6-ninja-turtles-where (place 2026-12-12 8:00 AM): Dec 1 phase 2: location conflicting (Dexerto: water treatment facility north of Millport; GTABase: Waning Sands); hold until owner gameplay (Part E) or two explicit sources
- HELD ES gta6-fishing-pays (place 2026-12-16 12:30 PM): Dec 1 direct-read audit: catch-and-release rests on one independent source (GTABase) and 'pays nothing' on none; hold until a second direct source or our own gameplay; keeps its number
- HELD EN gta6-photo-mode-how (place 2026-12-18 8:00 AM): Dec 1 direct-read audit: pause-menu / from-the-prologue / no-weather claims single-source (eGamers relays one report); hold until our own gameplay or a second direct source
- HELD ES gta6-photo-mode-how (place 2026-12-16 7:00 PM): Dec 1 direct-read audit: pause-menu / from-the-prologue / no-weather claims single-source (eGamers relays one report); hold until our own gameplay or a second direct source

## Pending

- unfinished tasks: 0
- owner decisions waiting (docs/OWNER-TODO.md): #16 "retitle trivia"; #17 "actualiza el canal"; #18 Repository history cleanup; #19 Where the two tracker demo videos go + the map-directory sub; #20 Impact login alert (security); #21 Helicopter Short (gta6-early-helicopter, map spot #16)

## Next actions

- publishing: the slots above publish only if studio/approvals.py passes at the 3:45 AM run (worker); facts re-checked by the 2:04 AM nightly prep
- every scheduled job, its owner session and time: docs/AUTOMATION.md and docs/OPS-JOBS.md
- before research: `python -m studio.sources lookup <words>` (reuse verified claims) and `python -m studio.tasks pending` (don't redo finished work)
