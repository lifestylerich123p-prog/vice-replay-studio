# Vice Replay state (generated 2026-12-30 01:13 PM ET by `python -m studio.brief --save`; do not edit)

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
- next slots: 12-30 14:00 ES gta6-stolen-car-price-ladder [SCHEDULED]; 12-30 15:00 EN gta6-day-length-real-life [SCHEDULED]; 12-30 16:00 ES How-To gta6-ps5-ssd-to-new-ps5 [SCHEDULED]; 12-30 18:00 EN gta6-ps5-clips-to-phone [SCHEDULED]; 12-30 19:00 ES gta6-tree-effigies-where [SCHEDULED]; 12-30 21:00 EN no-GTA-6 ps5-performance-mode-default [SCHEDULED]
- reserves: EN 7 / ES 8 eligible (rolling minimum EN 7 / ES 7) [full check Dec 30 10:23 ET]
- how-to reserves: EN 7 / ES 7 (minimum 7) [full check Dec 30 10:23 ET]
- reserve runway (booked + eligible reserves, 3 a day): EN 31 days of cover (first gap Jan 31 8:00 AM) / ES 33.3 days of cover (first gap Feb 01 7:00 PM)
- backup-checkable (booked + reserves, next 7 days): EN 3/15 (9 hold, 3 unknown), ES 3/15 (8 hold, 4 unknown)
- weekly targets: week of Dec 28 17 set; last week 10 HIT, 3 MISS, 2 NO BASELINE, 4 PENDING
- PC status: no change (read 2026-12-30); leads to verify: 4 headline (not facts)
- unfinished tasks: 0
- recent corrections: dog-island-place -> Dog Island is a nickname and guides disagree on wh; casino-room -> both are locked; GTABase says one little room at t; chapter-1-money-deadline -> move it before Recalibration, the mission right be
- Everygen: UNVERIFIED (last provider reading 465 on 2026-12-28T01:43Z, 3 d old; python -m studio.credits show); additional spending $0
- owner checklist: docs/OWNER-TODO.md (9 numbered items); continuity: docs/CONTINUITY.md section 8
- latest research: content/research/2026-12-01/opportunities-en.md, content/research/2026-12-01/opportunities-es.md
- WARNING safety rails: private denylist EMPTY: exact private values are NOT checked before commits/pushes (restore ~/.config/vice-replay/denylist.txt or set VR_PRIVATE_DENYLIST_VALUES)
- rule: don't redo finished work (python -m studio.tasks pending); wake-ups: python -m studio.wakeup

## Completed recently (content/learn/ops-alerts.jsonl)

- 2026-12-30T13:13 main · daily-report: 1:05 PM report (studio.dailyrun: 24 steps, 0 failed): all published videos public; affiliate, site and calendar checks clean; no affiliate mail. Fixed: webstats had stored Dec 29 as 0 page views (real 116) after an incom
- 2026-12-30T12:40 worker · slot-check: gta6-hurricane-unlock en (QhyNCfIb63M): verified public; comment posted; gta6-bravado-banshee-where es (Iwyd6Dnjn-w): verified earlier; comment posted; snapshot 232 videos; site: 13 pages up
- 2026-12-30T11:25 worker · es-director: ES calendar OK, no empty slot in the window; ES reserves 8 eligible (minimum 7), ES How-To reserves 7; no unreplied ES comments. Nothing produced (no filler).
- 2026-12-30T10:10 worker · slot-check: gta6-day-length-real-life es (9d_oyHxgkUg): verified public; comment posted; snapshot 230 videos; site: 13 pages up
- 2026-12-30T08:10 worker · slot-check: gta6-red-hulk-where en (0UYk7ixcHVw): verified public; comment posted; snapshot 229 videos; site: 13 pages up
- 2026-12-30T05:19 main · helper-merge: claude/daily-2026-12-30 merged (manifest verified). Map size vs Red Dead 2 (EN Jan 3, ES Dec 31): kept; GamesRadar+ and PC Gamer share an owner, but the figure has two origins that are both Rockstar speaking (the studio 
- 2026-12-30T04:05 worker · publish-run: verify --fix: no failures (1 Short held private on purpose). Dec 31: all 13 booked videos read back private with a publish time (scheduled, not yet published); this run uploaded 2 (laptop password EN 8 AM uMX56lT5TKo, PS
- 2026-12-30T02:27 main · test-week: Night log Dec 29-30. Changed: new guide pair (points of no return + missable missions, with each mission's name on the map), site search file 2 KB smaller, likes per 1,000 views in the test-week page, own 3D scenes that 
- 2026-12-30T02:27 main · patch-lead: Relationship-system lead checked: every report (VICE, Beebom, OpenCritic and others) goes back to one dataminer; not in the patch notes, not confirmed by Rockstar. Our public ES Short, the Jan 24 EN Short and the guides 
- 2026-12-30T02:14 worker · nightly-prep: patchwatch: LEAD for main chat (headlines only, unverified): RockstarINTEL, Beebom, TwistedVoxel report the current patch silently changed (nerfed) the Jason and Lucia relationship system; touches public ES Short gta6-re

## Blockers and holds (content/learn/approved_queue.json, approvals.json)


## Pending

- unfinished tasks: 0
- owner decisions waiting (docs/OWNER-TODO.md): #16 ~~"retitle trivia"~~ **DONE Dec 23 ~9:42 PM ET (owner "APPRO; #17 ~~"actualiza el canal"~~ **DONE Dec 23 9:39-9:41 PM ET (same; #18 Repository history cleanup; #19 Where the two tracker demo videos go + the map-directory sub; #20 Impact login alert (security); #22 ~~"storage video public"~~ **DONE Dec 7 ~4:05 PM ET (owner),; #28 TikTok file storage (Dec 23 GitHub scan)

## Next actions

- publishing: the slots above publish only if studio/approvals.py passes at the 3:45 AM run (worker); facts re-checked by the 2:04 AM nightly prep
- every scheduled job, its owner session and time: docs/AUTOMATION.md and docs/OPS-JOBS.md
- before research: `python -m studio.sources lookup <words>` (reuse verified claims) and `python -m studio.tasks pending` (don't redo finished work)
