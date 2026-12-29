# Vice Replay state (generated 2026-12-29 02:05 AM ET by `python -m studio.brief --save`; do not edit)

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
- next slots: 12-29 07:00 EN gta6-ufo-elevator-night [SCHEDULED]; 12-29 08:00 EN gta6-bravado-banshee-where [SCHEDULED]; 12-29 12:00 EN How-To gta6-ps5-ssd-to-new-ps5 [SCHEDULED]; 12-29 12:30 ES gta6-moses-sultan-free [SCHEDULED]; 12-29 16:00 ES How-To gta6-correr-controles-es [SCHEDULED]; 12-29 18:00 EN gta6-ps5-backup-usb [SCHEDULED]
- reserves: EN 7 / ES 8 eligible (rolling minimum EN 7 / ES 7) [full check Dec 28 14:38 ET]
- how-to reserves: EN 7 / ES 7 (minimum 7) [full check Dec 28 14:38 ET]
- reserve runway (booked + eligible reserves, 3 a day): EN 33 days of cover (first gap Jan 31 8:00 AM) / ES 34.3 days of cover (first gap Feb 01 4:00 PM)
- backup-checkable (booked + reserves, next 7 days): EN 5/18 (9 hold, 4 unknown), ES 3/18 (10 hold, 5 unknown)
- weekly targets: week of Dec 28 17 set; last week 6 HIT, 1 MISS, 2 NO BASELINE, 10 PENDING
- PC status: no change (read 2026-12-29); leads to verify: 7 headline (not facts)
- unfinished tasks: 0
- recent corrections: launch-numbers-copies-sold -> 32.5 million copies before release (Take-Two, Nov ; dog-island-place -> Dog Island is a nickname and guides disagree on wh; casino-room -> both are locked; GTABase says one little room at t
- Everygen: UNVERIFIED (last provider reading 465 on 2026-12-28T01:43Z, 29 h old; python -m studio.credits show); additional spending $0
- owner checklist: docs/OWNER-TODO.md (9 numbered items); continuity: docs/CONTINUITY.md section 8
- latest research: content/research/2026-12-01/opportunities-en.md, content/research/2026-12-01/opportunities-es.md
- WARNING safety rails: private denylist EMPTY: exact private values are NOT checked before commits/pushes (restore ~/.config/vice-replay/denylist.txt or set VR_PRIVATE_DENYLIST_VALUES)
- rule: don't redo finished work (python -m studio.tasks pending); wake-ups: python -m studio.wakeup

## Completed recently (content/learn/ops-alerts.jsonl)

- 2026-12-29T02:12 worker · nightly-prep: patchwatch QUIET: headlines repeat the hidden vignette setting; one outlet says no 1.004 is confirmed and the Dec 8 patch is still the latest. No booked claim affected. Official watch and PC STATUS QUIET. Facts re-checke
- 2026-12-28T21:10 worker · slot-check: ps5-never-unplug-light en (Bs1dTYeUpfY): verified public; comment posted; ps5-never-unplug-light es (wdY10WkQ-xY): verified earlier; comment posted; snapshot 219 videos
- 2026-12-28T19:10 worker · slot-check: gta6-ultimate-cars-where es (MJzcaiTy1sU): verified public; comment posted; snapshot 217 videos
- 2026-12-28T23:12 worker · wakeup 3FQaYxlmSqI gta6-ps5-usb-make-room: 6:00 PM EN Short (Dec 28) verified public on YouTube; first comment posted; snapshot 216 videos; no --ig
- 2026-12-28T21:12 worker · wakeup wyCahWRRKsA gta6-ps5-redeem-code es: 4:00 PM ES How-To Short (Dec 28) verified public on YouTube; first comment posted; snapshot 215 videos; no --ig
- 2026-12-28T14:42 worker · inventory: momentum: none built. Winners: interactive map 6.5x, tree effigies 3.6x, Christmas house 8.8x (no ready follow-up); redeem code 6.1x and PS5 transfer 5.1x (their two READY hardware topics are already episodes). Held: non
- 2026-12-28T13:14 main · daily-report: 1:05 PM report: all published videos public on YouTube (only the ES tattoo Short held on purpose), 0 open GitHub alerts, site live 0 problems, affiliate scan 0/0 on both channels, Search Console pull OK (through Dec 26),
- 2026-12-28T13:14 main · instagram-queue: nothing due at 1:05 PM (3 posted earlier today: tree effigies, app how-to, whistle); 4 queued, next 6:05 PM after the 6 PM Short (the 4th and last allowed today)
- 2026-12-28T17:42 worker · wakeup BPbcgptYLNQ gta6-black-bear-where es: 12:30 PM ES Short (Dec 28) verified public on YouTube; first comment posted; snapshot 214 videos; no --ig
- 2026-12-28T17:12 worker · wakeup OLq1jiuI8Ss gta6-whistle-how: 12:00 PM EN How-To Short (Dec 28) verified public on YouTube; first comment posted; snapshot 213 videos; no --ig

## Blockers and holds (content/learn/approved_queue.json, approvals.json)


## Pending

- unfinished tasks: 0
- owner decisions waiting (docs/OWNER-TODO.md): #16 ~~"retitle trivia"~~ **DONE Dec 23 ~9:42 PM ET (owner "APPRO; #17 ~~"actualiza el canal"~~ **DONE Dec 23 9:39-9:41 PM ET (same; #18 Repository history cleanup; #19 Where the two tracker demo videos go + the map-directory sub; #20 Impact login alert (security); #22 ~~"storage video public"~~ **DONE Dec 7 ~4:05 PM ET (owner),; #28 TikTok file storage (Dec 23 GitHub scan)

## Next actions

- publishing: the slots above publish only if studio/approvals.py passes at the 3:45 AM run (worker); facts re-checked by the 2:04 AM nightly prep
- every scheduled job, its owner session and time: docs/AUTOMATION.md and docs/OPS-JOBS.md
- before research: `python -m studio.sources lookup <words>` (reuse verified claims) and `python -m studio.tasks pending` (don't redo finished work)
