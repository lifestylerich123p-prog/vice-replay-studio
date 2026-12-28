# Vice Replay state (generated 2026-12-28 01:14 PM ET by `python -m studio.brief --save`; do not edit)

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
- next slots: 12-28 16:00 ES How-To gta6-ps5-redeem-code [SCHEDULED]; 12-28 18:00 EN gta6-ps5-usb-make-room [SCHEDULED]; 12-28 19:00 ES gta6-ultimate-cars-where [SCHEDULED]; 12-28 21:00 EN no-GTA-6 ps5-never-unplug-light [SCHEDULED]; 12-28 21:00 ES no-GTA-6 ps5-never-unplug-light [SCHEDULED]; 12-29 07:00 EN gta6-ufo-elevator-night [SCHEDULED]
- reserves: EN 7 / ES 8 eligible (rolling minimum EN 7 / ES 7) [full check Dec 28 10:24 ET]
- how-to reserves: EN 7 / ES 7 (minimum 7) [full check Dec 28 10:24 ET]
- reserve runway (booked + eligible reserves, 3 a day): EN 31.7 days of cover (first gap Jan 29 12:00 PM) / ES 32.3 days of cover (first gap Jan 29 7:00 PM)
- backup-checkable (booked + reserves, next 7 days): EN 5/15 (6 hold, 4 unknown), ES 3/15 (8 hold, 4 unknown)
- weekly targets: week of Dec 28 17 set; last week 6 HIT, 1 MISS, 2 NO BASELINE, 10 PENDING
- PC status: no change (read 2026-12-28)
- unfinished tasks: 0
- recent corrections: launch-numbers-copies-sold -> 32.5 million copies before release (Take-Two, Nov ; dog-island-place -> Dog Island is a nickname and guides disagree on wh; casino-room -> both are locked; GTABase says one little room at t
- Everygen: 465 credits at a provider reading 2026-12-28T01:43Z (17 h old; VERIFIED only if no paid call followed it: python -m studio.credits show); additional spending $0
- owner checklist: docs/OWNER-TODO.md (9 numbered items); continuity: docs/CONTINUITY.md section 8
- latest research: content/research/2026-12-01/opportunities-en.md, content/research/2026-12-01/opportunities-es.md
- WARNING safety rails: private denylist EMPTY: exact private values are NOT checked before commits/pushes (restore ~/.config/vice-replay/denylist.txt or set VR_PRIVATE_DENYLIST_VALUES)
- rule: don't redo finished work (python -m studio.tasks pending); wake-ups: python -m studio.wakeup

## Completed recently (content/learn/ops-alerts.jsonl)

- 2026-12-28T13:14 main · daily-report: 1:05 PM report: all published videos public on YouTube (only the ES tattoo Short held on purpose), 0 open GitHub alerts, site live 0 problems, affiliate scan 0/0 on both channels, Search Console pull OK (through Dec 26),
- 2026-12-28T13:14 main · instagram-queue: nothing due at 1:05 PM (3 posted earlier today: tree effigies, app how-to, whistle); 4 queued, next 6:05 PM after the 6 PM Short (the 4th and last allowed today)
- 2026-12-28T17:42 worker · wakeup BPbcgptYLNQ gta6-black-bear-where es: 12:30 PM ES Short (Dec 28) verified public on YouTube; first comment posted; snapshot 214 videos; no --ig
- 2026-12-28T17:12 worker · wakeup OLq1jiuI8Ss gta6-whistle-how: 12:00 PM EN How-To Short (Dec 28) verified public on YouTube; first comment posted; snapshot 213 videos; no --ig
- 2026-12-28T11:26 worker · es-director: ES calendar OK and booked ahead; ES reserves 8 eligible (minimum 7), ES How-To reserves 7 (minimum 7); no unreplied ES comments. Nothing produced (no filler).
- 2026-12-28T13:12 worker · wakeup tAlIpQe7bBM gta6-tree-effigies-where: 8:00 AM EN Short (Dec 28) verified public on YouTube; first comment posted; snapshot 211 videos; no --ig
- 2026-12-28T04:10 worker · publish-run: verify --fix: no failures (1 Short held private on purpose); Dec 27 slots verified public by wake-ups. Upload tests passed (2498). Scheduled (not yet published), 8 uploads read back private with publishAt = slot (Dec 29)
- 2026-12-28T02:25 worker · nightly-prep release: First release attempt had 1 failed test of 2447 (test name not captured); the rerun on the same code passed and pushed 302d1c86. Possible flaky test, for the main chat to watch.
- 2026-12-28T02:12 worker · nightly-prep: patchwatch: the headlines repeat the hidden vignette setting in the current patch files (datamine, not switchable yet) and a fan PC project; no booked Short mentions vignetting, nothing changed. Official watch and PC STA
- 2026-12-28T02:13 worker · wakeup -hE9rtA42Vw pc-monitor-144hz es: 9:00 PM ES Short without GTA 6 (Dec 27) verified public on YouTube (verify already recorded); first comment posted; snapshot 210 videos; no --ig

## Blockers and holds (content/learn/approved_queue.json, approvals.json)


## Pending

- unfinished tasks: 0
- owner decisions waiting (docs/OWNER-TODO.md): #16 ~~"retitle trivia"~~ **DONE Dec 23 ~9:42 PM ET (owner "APPRO; #17 ~~"actualiza el canal"~~ **DONE Dec 23 9:39-9:41 PM ET (same; #18 Repository history cleanup; #19 Where the two tracker demo videos go + the map-directory sub; #20 Impact login alert (security); #22 ~~"storage video public"~~ **DONE Dec 7 ~4:05 PM ET (owner),; #28 TikTok file storage (Dec 23 GitHub scan)

## Next actions

- publishing: the slots above publish only if studio/approvals.py passes at the 3:45 AM run (worker); facts re-checked by the 2:04 AM nightly prep
- every scheduled job, its owner session and time: docs/AUTOMATION.md and docs/OPS-JOBS.md
- before research: `python -m studio.sources lookup <words>` (reuse verified claims) and `python -m studio.tasks pending` (don't redo finished work)
