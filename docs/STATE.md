# Vice Replay state (generated 2026-12-05 02:58 PM ET by `python -m studio.brief --save`; do not edit)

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
- next slots: 12-05 18:00 EN gta6-ufo-where [SCHEDULED]; 12-05 19:00 ES gta6-ufo-where [SCHEDULED]; 12-06 08:00 EN gta6-ps5-ssd-wrong-buy [SCHEDULED]; 12-06 12:30 ES gta6-ps5-pro-worth-it-buy [SCHEDULED]; 12-06 18:00 EN gta6-thrax-location [SCHEDULED]; 12-06 19:00 ES gta6-meditar-lugares-es [SCHEDULED]
- held (7): 2026-12-05 6:00 PM EN gta6-white-fox-where: Dec 1: corrected to the verified location (field with small ponds near | 2026-12-05 6:00 PM EN gta6-black-panther-where: Dec 1 direct-read audit: the Belpoint Island animal is the purple 'Uni | 2026-12-13 12:30 PM ES gta6-black-panther-where: Dec 1 direct-read audit: the Belpoint Island animal is the purple 'Uni | 2026-12-12 8:00 AM EN gta6-ninja-turtles-where: Dec 1 phase 2: location conflicting (Dexerto: water treatment facility ...
- unfinished tasks: 0
- recent corrections: media:map-demo-shoe -> re-recorded from the current site: '(52)', 'guides; claim:gta6-tattoo-shops-where#1,#2 -> held (private, no publish time); pin:early-helicopter -> A Buckingham Maverick on the dock east of the Sher
- Everygen: 56 credits (read 2026-12-02T18:22Z); additional spending $0
- owner checklist: docs/OWNER-TODO.md (7 numbered items); continuity: docs/CONTINUITY.md section 8
- latest research: content/research/2026-12-01/opportunities-en.md, content/research/2026-12-01/opportunities-es.md
- rule: don't redo finished work (python -m studio.tasks pending); wake-ups: python -m studio.wakeup

## Completed recently (content/learn/ops-alerts.jsonl)

- 2026-12-05T14:58 main · helicopter-and-series: Owner (#21): 'Do what you think best'. gta6-early-helicopter booked EN Sun Dec 20 8 AM (verified free, nothing displaced). studio.mapseries: a held Short keeps a placeholder number only while a later member is uploaded (
- 2026-12-05T14:45 worker · inventory: Conservation (until Dec 6 5:59 AM): no policy item due Dec 5-6; next fix_by Dec 7: 3-lugares-secretos-es (ES Dec 9 7PM) and its siblings; held primera-persona-es awaits a readable post-patch source. No new reserve built.
- 2026-12-05T13:17 main · daily-report: 1:05 PM (conservation): verify clean except held ES tattoo (by design); calcheck --live no problems; sitecheck live 0 problems (22 long-title warnings); IG posted 1 Reel (Dgk5EaaSwKq), 6 queued; affiliate mail none in 1d
- 2026-12-05T12:42 worker · wakeup 6HlIW0v_ZnI gta6-ps5-ssd-equivocado-es es: ES 12:30 PM holiday Short (PS5 SSD) verified public on YouTube; comment posted (no --ig). First published holiday Short: measure at 24h/72h per the Christmas plan.
- 2026-12-05T10:30 worker · es-director: Conservation check only (no new research): ES slots Dec 5-8 all filled (ps5-ssd-equivocado, ufo, ps5-pro, meditar-lugares, barber-shop, car-dealership, interactive-map-howto, ghost-ship); Dec 5-6 uploaded+scheduled. Barb
- 2026-12-05T08:12 worker · wakeup 3ZnShxwD4vQ gta6-ultimate-cars-where: EN 8 AM Short verified public on YouTube; comment posted (no --ig).
- 2026-12-05T03:55 worker · publish-run: verify: nothing to fix (held tattoo y5GdfhrwDvM stays private by design). Uploaded+scheduled (scheduled, NOT published): EN ps5-ssd-wrong-buy Dec 6 8AM (yqlYG-kIQgI), ES ps5-pro-worth-it-buy Dec 6 12:30PM (KHXBfzGIfb8), 
- 2026-12-05T02:40 worker · nightly-prep: Patchwatch: Nov 30 patch 930.087.001 (117 fixes) already in patches.json; its first-person fix (stuck in first person after using the phone) flagged gta6-primera-persona-es (ES Dec 6 7PM): its standing-still/aim claims r
- 2026-12-04T19:51 main · compaction-protection: Verified on a real compaction: the hook ran (startup/compact) but printed 20.6 KB, so it was saved to a file with a 2 KB preview and the state brief never reached context. Fixed: state brief first, decisions --brief = on
- 2026-12-04T19:50 main · compaction-protection: Owner Dec 5 (autocompact 400K): decision context-compaction-dec5 (decisions v18); parent-folder SessionStart hook (tools/install_session_hooks.py) so the main chat recovers decisions + brief after every compaction (it ne

## Blockers and holds (content/learn/approved_queue.json, approvals.json)

- BLOCKED EN gta6-early-helicopter (2026-12-20 8:00 AM): gta6-early-helicopter-short.mp4: what it's made of changed since it was rendered: re-render (python -m studio.make_video episodes/gta6-early-helicopter.json --short)
- HELD EN gta6-white-fox-where (place 2026-12-05 6:00 PM): Dec 1: corrected to the verified location (field with small ponds near Emerald Springs), but the English gate needs a map card and Emerald Springs isn't a printed label on Rockstar's map; held until a pin anchor is verified (gameplay, or 2 direct sources naming a printed label). Spanish version stay
- HELD EN gta6-black-panther-where (place 2026-12-05 6:00 PM): Dec 1 direct-read audit: the Belpoint Island animal is the purple 'Unique Panther' (VGC, Dexerto), not the black panther; the Short's premise needs a remake; keeps its series number
- HELD ES gta6-black-panther-where (place 2026-12-13 12:30 PM): Dec 1 direct-read audit: the Belpoint Island animal is the purple 'Unique Panther' (VGC, Dexerto), not the black panther; the Short's premise needs a remake; keeps its series number
- HELD EN gta6-ninja-turtles-where (place 2026-12-12 8:00 AM): Dec 1 phase 2: location conflicting (Dexerto: water treatment facility north of Millport; GTABase: Waning Sands); hold until owner gameplay (Part E) or two explicit sources
- HELD ES gta6-fishing-pays (place 2026-12-16 12:30 PM): Dec 1 direct-read audit: catch-and-release rests on one independent source (GTABase) and 'pays nothing' on none; hold until a second direct source or our own gameplay; keeps its number
- HELD EN gta6-photo-mode-how (place 2026-12-18 8:00 AM): Dec 1 direct-read audit: pause-menu / from-the-prologue / no-weather claims single-source (eGamers relays one report); hold until our own gameplay or a second direct source
- HELD ES gta6-photo-mode-how (place 2026-12-16 7:00 PM): Dec 1 direct-read audit: pause-menu / from-the-prologue / no-weather claims single-source (eGamers relays one report); hold until our own gameplay or a second direct source

## Pending

- unfinished tasks: 0
- owner decisions waiting (docs/OWNER-TODO.md): #16 "retitle trivia"; #17 "actualiza el canal"; #18 Repository history cleanup; #19 Where the two tracker demo videos go + the map-directory sub; #20 Impact login alert (security)

## Next actions

- publishing: the slots above publish only if studio/approvals.py passes at the 3:45 AM run (worker); facts re-checked by the 2:04 AM nightly prep
- every scheduled job, its owner session and time: docs/AUTOMATION.md and docs/OPS-JOBS.md
- before research: `python -m studio.sources lookup <words>` (reuse verified claims) and `python -m studio.tasks pending` (don't redo finished work)
