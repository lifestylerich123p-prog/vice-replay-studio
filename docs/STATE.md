# Vice Replay state (generated 2026-12-30 02:06 AM ET by `python -m studio.brief --save`; do not edit)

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
- EN auto-publish: on, max 2/day + 1 How-To at 12:00 PM + 1 without GTA 6 at 9:00 PM
- ES auto-publish: on, max 2/day + 1 How-To at 4:00 PM + 1 without GTA 6 at 9:00 PM
- next slots: 12-30 08:00 EN gta6-red-hulk-where [SCHEDULED]; 12-30 10:00 ES gta6-day-length-real-life [SCHEDULED]; 12-30 12:00 EN How-To gta6-hurricane-unlock [SCHEDULED]; 12-30 12:30 ES gta6-bravado-banshee-where [SCHEDULED]; 12-30 14:00 ES gta6-stolen-car-price-ladder [SCHEDULED]; 12-30 15:00 EN gta6-day-length-real-life [SCHEDULED]
- reserves: EN 7 / ES 8 eligible (rolling minimum EN 7 / ES 7) [full check Dec 29 14:37 ET]
- how-to reserves: EN 7 / ES 7 (minimum 7) [full check Dec 29 14:37 ET]
- reserve runway (booked + eligible reserves, 3 a day): EN 31.3 days of cover (first gap Jan 30 10:00 AM) / ES 33.3 days of cover (first gap Feb 01 4:00 PM)
- backup-checkable (booked + reserves, next 7 days): EN 3/17 (11 hold, 3 unknown), ES 3/15 (8 hold, 4 unknown)
- weekly targets: week of Dec 28 17 set; last week 6 HIT, 1 MISS, 2 NO BASELINE, 10 PENDING
- PC status: no change (read 2026-12-30); leads to verify: 4 headline (not facts)
- unfinished tasks: 0
- recent corrections: launch-numbers-copies-sold -> 32.5 million copies before release (Take-Two, Nov ; dog-island-place -> Dog Island is a nickname and guides disagree on wh; casino-room -> both are locked; GTABase says one little room at t
- Everygen: UNVERIFIED (last provider reading 465 on 2026-12-28T01:43Z, 2 d old; python -m studio.credits show); additional spending $0
- owner checklist: docs/OWNER-TODO.md (9 numbered items); continuity: docs/CONTINUITY.md section 8
- latest research: content/research/2026-12-01/opportunities-en.md, content/research/2026-12-01/opportunities-es.md
- WARNING safety rails: private denylist EMPTY: exact private values are NOT checked before commits/pushes (restore ~/.config/vice-replay/denylist.txt or set VR_PRIVATE_DENYLIST_VALUES)
- rule: don't redo finished work (python -m studio.tasks pending); wake-ups: python -m studio.wakeup

## Completed recently (content/learn/ops-alerts.jsonl)

- 2026-12-30T02:14 worker · nightly-prep: patchwatch: LEAD for main chat (headlines only, unverified): RockstarINTEL, Beebom, TwistedVoxel report the current patch silently changed (nerfed) the Jason and Lucia relationship system; touches public ES Short gta6-re
- 2026-12-29T21:10 worker · slot-check: ps5-controller-to-pc en (KMfBsmD9R5E): verified public; comment posted; ps5-controller-to-pc es (tUE366pqrYQ): verified earlier; comment posted; snapshot 228 videos; site: 13 pages up
- 2026-12-29T19:10 worker · slot-check: gta6-scuba-gear-where es (yQelvepZ2Wc): verified public; comment posted; snapshot 226 videos; site: 13 pages up
- 2026-12-29T18:10 worker · slot-check: gta6-ps5-backup-usb en (VFzpZZ3vu_4): verified public; comment posted; snapshot 225 videos; site: 13 pages up
- 2026-12-29T18:09 main · instagram-queue: posted https://www.instagram.com/reel/DhjOMaWBZj6/ (PS5 backup to USB); 3 today; 3 queued, next Dec 30 8:05 AM ET
- 2026-12-29T16:10 worker · slot-check: gta6-correr-controles-es es (NGWkWNdUGNk): verified public; comment posted; snapshot 224 videos
- 2026-12-29T14:41 worker · inventory: momentum: none built (winners have no unused READY follow-up). openslots: no empty slot in the 21-day window. Held: none to fix. Reserves EN 7 / ES 8, How-To 7/7 (at or above minimum, under the stretch aim of 10): nothin
- 2026-12-29T14:14 main · instagram-queue: 2 posted: https://www.instagram.com/reel/DhisSodBkmZ/ (Bravado Banshee) and https://www.instagram.com/reel/DhizYJPBnLM/ (M.2 SSD to new PS5); 4 queued, next 6:05 PM ET
- 2026-12-29T13:15 main · daily-report: 1:05 PM report (studio.dailyrun: 21 steps, 0 failed): all published videos public on YouTube (only the ES tattoo Short held on purpose); issue 11 (weekly source links): the PlayStation automatic-updates page moved from /
- 2026-12-29T12:40 worker · slot-check: gta6-ps5-ssd-to-new-ps5 en (FRxN6rBTp-0): verified public; comment posted; gta6-moses-sultan-free es (j-BR0-XG6Rw): verified earlier; comment posted; snapshot 223 videos

## Blockers and holds (content/learn/approved_queue.json, approvals.json)


## Pending

- unfinished tasks: 0
- owner decisions waiting (docs/OWNER-TODO.md): #16 ~~"retitle trivia"~~ **DONE Dec 23 ~9:42 PM ET (owner "APPRO; #17 ~~"actualiza el canal"~~ **DONE Dec 23 9:39-9:41 PM ET (same; #18 Repository history cleanup; #19 Where the two tracker demo videos go + the map-directory sub; #20 Impact login alert (security); #22 ~~"storage video public"~~ **DONE Dec 7 ~4:05 PM ET (owner),; #28 TikTok file storage (Dec 23 GitHub scan)

## Next actions

- publishing: the slots above publish only if studio/approvals.py passes at the 3:45 AM run (worker); facts re-checked by the 2:04 AM nightly prep
- every scheduled job, its owner session and time: docs/AUTOMATION.md and docs/OPS-JOBS.md
- before research: `python -m studio.sources lookup <words>` (reuse verified claims) and `python -m studio.tasks pending` (don't redo finished work)
