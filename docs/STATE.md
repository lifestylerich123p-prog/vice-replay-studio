# Vice Replay state (generated 2027-01-01 01:13 PM ET by `python -m studio.brief --save`; do not edit)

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
- next slots: 01-01 14:00 ES gta6-which-one-is-fake [SCHEDULED]; 01-01 15:00 EN gta6-which-one-is-fake [SCHEDULED]; 01-01 16:00 ES How-To gta6-ps5-crash-first-steps [SCHEDULED]; 01-01 18:00 EN gta6-years-until-gta7 [SCHEDULED]; 01-01 19:00 ES gta6-alien-base-where [SCHEDULED]; 01-01 21:00 EN no-GTA-6 pc-laptop-charger-games [SCHEDULED]
- reserves: EN 7 / ES 8 eligible (rolling minimum EN 7 / ES 7) [full check Jan 01 10:23 ET]
- how-to reserves: EN 7 / ES 7 (minimum 7) [full check Jan 01 10:23 ET]
- reserve runway (booked + eligible reserves, 3 a day): EN 36.7 days of cover (first gap Feb 07 6:00 PM) / ES 37.7 days of cover (first gap Feb 08 12:30 PM)
- backup-checkable (booked + reserves, next 7 days): EN 2/13 (9 hold, 2 unknown), ES 3/15 (9 hold, 3 unknown)
- weekly targets: week of Dec 28 17 set; last week 10 HIT, 3 MISS, 2 NO BASELINE, 4 PENDING
- PC status: no change (read 2027-01-01); leads to verify: 1 headline (not facts)
- unfinished tasks: 0
- recent corrections: casino-room -> both are locked; GTABase says one little room at t; chapter-1-money-deadline -> move it before Recalibration, the mission right be; portal-needs-ps5 -> needed for Remote Play; in supported countries (US
- Everygen: UNVERIFIED (last provider reading 465 on 2026-12-28T01:43Z, 5 d old; python -m studio.credits show); additional spending $0
- owner checklist: docs/OWNER-TODO.md (9 numbered items); continuity: docs/CONTINUITY.md section 8
- latest research: content/research/2026-12-01/opportunities-en.md, content/research/2026-12-01/opportunities-es.md
- WARNING safety rails: private denylist EMPTY: exact private values are NOT checked before commits/pushes (restore ~/.config/vice-replay/denylist.txt or set VR_PRIVATE_DENYLIST_VALUES)
- rule: don't redo finished work (python -m studio.tasks pending); wake-ups: python -m studio.wakeup

## Completed recently (content/learn/ops-alerts.jsonl)

- 2027-01-01T13:13 main · daily-report: 1:05 PM report (studio.dailyrun: 23 steps, 0 failed). Calendar and live checks OK; affiliate scan clean; no affiliate mail. Fixed: ES 1010 murals (Jan 3 12:30 PM) was not rendered and one line was slurred (reworded, rend
- 2027-01-01T13:13 main · instagram-queue: Reel posted: Scoop containers (1:04 PM). Next: Jan 2, 8:05 AM; 5 queued.
- 2027-01-01T12:40 worker · slot-check: gta6-scoop-containers en (viqq-LhiK7E): verified public; comment posted; gta6-skip-time-sleep es (54U44FwHb3Q): verified earlier; comment posted; snapshot 257 videos; site: 13 pages up
- 2027-01-01T10:10 main · instagram-queue: Reel posted: Infernus (10:05). Next: containers 12:05.
- 2027-01-01T11:26 worker · es-director: ES calendar OK (the 4 bookings flagged Dec 31 no longer show), no empty slot in the window; ES reserves 8 eligible (minimum 7), ES How-To reserves 7; no unreplied ES comments. Nothing produced (no filler).
- 2027-01-01T10:10 worker · slot-check: gta6-pegassi-infernus-where en (JE2RlZJzAlA): verified public; comment posted; gta6-years-until-gta7 es (PXASbW8Ex04): verified earlier; comment posted; snapshot 255 videos; site: 13 pages up
- 2027-01-01T08:12 main · instagram-queue: Reel posted: golf (8:05). Next: Infernus 10:05, containers 12:05.
- 2027-01-01T08:10 worker · slot-check: gta6-golf-where en (XLPvXajtCnI): verified public; comment posted; snapshot 253 videos; site: 13 pages up
- 2027-01-01T04:05 worker · publish-run: verify --fix: no failures (1 Short held private on purpose). Jan 2: all 12 booked Shorts already uploaded, read back private with a publish time (scheduled, not yet published); nothing new uploaded. HELD within 48 h: non
- 2027-01-01T02:42 main · upload-run: Early run for Jan 2: EN alien base, EN + ES PS5 second beep, ES Satan, ES Infernus uploaded and scheduled; the two held for a 3-day-old fact check were re-checked (every quote found). Two causes fixed: cleanup deleted a 

## Blockers and holds (content/learn/approved_queue.json, approvals.json)


## Pending

- unfinished tasks: 0
- owner decisions waiting (docs/OWNER-TODO.md): #16 ~~"retitle trivia"~~ **DONE Dec 23 ~9:42 PM ET (owner "APPRO; #17 ~~"actualiza el canal"~~ **DONE Dec 23 9:39-9:41 PM ET (same; #18 Repository history cleanup; #19 Where the two tracker demo videos go + the map-directory sub; #20 Impact login alert (security); #22 ~~"storage video public"~~ **DONE Dec 7 ~4:05 PM ET (owner),; #28 TikTok file storage (Dec 23 GitHub scan)

## Next actions

- publishing: the slots above publish only if studio/approvals.py passes at the 3:45 AM run (worker); facts re-checked by the 2:04 AM nightly prep
- every scheduled job, its owner session and time: docs/AUTOMATION.md and docs/OPS-JOBS.md
- before research: `python -m studio.sources lookup <words>` (reuse verified claims) and `python -m studio.tasks pending` (don't redo finished work)
