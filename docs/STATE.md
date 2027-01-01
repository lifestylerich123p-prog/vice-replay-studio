# Vice Replay state (generated 2027-01-01 02:05 AM ET by `python -m studio.brief --save`; do not edit)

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
- next slots: 01-01 08:00 EN gta6-golf-where [SCHEDULED]; 01-01 10:00 EN gta6-pegassi-infernus-where [SCHEDULED]; 01-01 10:00 ES gta6-years-until-gta7 [SCHEDULED]; 01-01 12:00 EN How-To gta6-scoop-containers [SCHEDULED]; 01-01 12:30 ES gta6-skip-time-sleep [SCHEDULED]; 01-01 14:00 ES gta6-which-one-is-fake [SCHEDULED]
- reserves: EN 7 / ES 8 eligible (rolling minimum EN 7 / ES 7) [full check Dec 31 14:38 ET]
- how-to reserves: EN 7 / ES 7 (minimum 7) [full check Dec 31 14:38 ET]
- reserve runway (booked + eligible reserves, 3 a day): EN 34 days of cover (first gap Feb 04 8:00 AM) / ES 36.7 days of cover (first gap Feb 06 7:00 PM)
- backup-checkable (booked + reserves, next 7 days): EN 2/16 (11 hold, 3 unknown), ES 4/17 (9 hold, 4 unknown)
- weekly targets: week of Dec 28 17 set; last week 10 HIT, 3 MISS, 2 NO BASELINE, 4 PENDING
- PC status: no change (read 2027-01-01); leads to verify: 1 headline (not facts)
- unfinished tasks: 0
- recent corrections: dog-island-place -> Dog Island is a nickname and guides disagree on wh; casino-room -> both are locked; GTABase says one little room at t; chapter-1-money-deadline -> move it before Recalibration, the mission right be
- Everygen: UNVERIFIED (last provider reading 465 on 2026-12-28T01:43Z, 4 d old; python -m studio.credits show); additional spending $0
- owner checklist: docs/OWNER-TODO.md (9 numbered items); continuity: docs/CONTINUITY.md section 8
- latest research: content/research/2026-12-01/opportunities-en.md, content/research/2026-12-01/opportunities-es.md
- WARNING safety rails: private denylist EMPTY: exact private values are NOT checked before commits/pushes (restore ~/.config/vice-replay/denylist.txt or set VR_PRIVATE_DENYLIST_VALUES)
- rule: don't redo finished work (python -m studio.tasks pending); wake-ups: python -m studio.wakeup

## Completed recently (content/learn/ops-alerts.jsonl)

- 2027-01-01T02:13 worker · nightly-prep: patchwatch: only repeats of the relationship-timer reports (dataminer claims, nothing from Rockstar). PC STATUS and official watch QUIET. Facts re-checked for Jan 3: 10 episodes stamped, 0 held, 0 cut (GTABase reworded i
- 2026-12-31T21:10 worker · slot-check: ps4-controller-on-ps5 es (YTUtUgJBzpc): verified public; comment posted; ps4-controller-on-ps5 en (kfYIOVOZX1w): verified earlier; comment posted; snapshot 252 videos; site: 13 pages up
- 2026-12-31T19:11 worker · slot-check: gta6-red-balloon-elevator en (8KY1r84LaNs): verified public; comment posted; gta6-laptop-password-garage es (mnHAtLdtc2Q): verified earlier; comment posted; snapshot 250 videos; site: 13 pages up
- 2026-12-31T16:10 worker · slot-check: gta6-map-vs-red-dead-2 es (Ns1weMaesxE): verified public; comment posted; gta6-stolen-car-price-ladder en (mK-TslTeANg): verified earlier; comment posted; gta6-guardar-dinero-banco-es es (80a_93foJt0): verified earlier; 
- 2026-12-31T15:13 main · instagram-queue: 3 Reels posted Dec 31 (1:06, 2:09 and 3:13 PM ET); nothing else due today, 3 queued for Jan 1. The background drain was stopped by its 2-hour limit while waiting between posts; no half post, the last one was sent by a ne
- 2026-12-31T14:45 worker · inventory: momentum: none built (winners incl. laptop password 10.7x have no unused READY follow-up). openslots: no empty slot in the window. Held: none to fix. Reserves EN 7 / ES 8, How-To 7/7 (at or above minimum): nothing produc
- 2026-12-31T13:15 main · daily-report: 1:05 PM report (studio.dailyrun: 25 steps, 1 failed: expreadout crashed on the test week's per-Short slots; fixed with a test, reading saved). All published videos public (ES tattoo Short held on purpose). calcheck false
- 2026-12-31T12:40 worker · slot-check: gta6-ps5-crash-first-steps en (hhYi6G3Tp1U): verified public; comment posted; gta6-pc-remote-play es (PnMvpb46dnc): verified earlier; comment posted; snapshot 245 videos; site: 13 pages up
- 2026-12-31T11:32 worker · es-director calcheck: For the main chat: calcheck reports 4 EN bookings the gate will hold (marked trial but booked at 6 PM after the test week): gta6-white-fox-ponds-where Jan 28, gta6-swamp-alligator-where Jan 29, gta6-coyote-where Jan 30, 
- 2026-12-31T11:26 worker · es-director: Full check: ES reserves 8 eligible and How-To reserves EN 7 / ES 7 (at or above minimum; the quick count at session start showed lower). ES calendar booked ahead; no unreplied ES comments. Nothing produced. Only READY Sp

## Blockers and holds (content/learn/approved_queue.json, approvals.json)


## Pending

- unfinished tasks: 0
- owner decisions waiting (docs/OWNER-TODO.md): #16 ~~"retitle trivia"~~ **DONE Dec 23 ~9:42 PM ET (owner "APPRO; #17 ~~"actualiza el canal"~~ **DONE Dec 23 9:39-9:41 PM ET (same; #18 Repository history cleanup; #19 Where the two tracker demo videos go + the map-directory sub; #20 Impact login alert (security); #22 ~~"storage video public"~~ **DONE Dec 7 ~4:05 PM ET (owner),; #28 TikTok file storage (Dec 23 GitHub scan)

## Next actions

- publishing: the slots above publish only if studio/approvals.py passes at the 3:45 AM run (worker); facts re-checked by the 2:04 AM nightly prep
- every scheduled job, its owner session and time: docs/AUTOMATION.md and docs/OPS-JOBS.md
- before research: `python -m studio.sources lookup <words>` (reuse verified claims) and `python -m studio.tasks pending` (don't redo finished work)
