# Vice Replay state (generated 2026-12-28 02:05 AM ET by `python -m studio.brief --save`; do not edit)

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
- next slots: 12-28 08:00 EN gta6-tree-effigies-where [SCHEDULED]; 12-28 12:00 EN How-To gta6-whistle-how [SCHEDULED]; 12-28 12:30 ES gta6-black-bear-where [SCHEDULED]; 12-28 16:00 ES How-To gta6-ps5-redeem-code [SCHEDULED]; 12-28 18:00 EN gta6-ps5-usb-make-room [SCHEDULED]; 12-28 19:00 ES gta6-ultimate-cars-where [SCHEDULED]
- reserves: EN 7 / ES 8 eligible (rolling minimum EN 7 / ES 7) [full check Dec 27 14:37 ET]
- how-to reserves: EN 7 / ES 7 (minimum 7) [full check Dec 27 14:37 ET]
- reserve runway (booked + eligible reserves, 3 a day): EN 32.3 days of cover (first gap Jan 29 12:00 PM) / ES 32.7 days of cover (first gap Jan 29 7:00 PM)
- backup-checkable (booked + reserves, next 7 days): EN 7/18 (7 hold, 4 unknown), ES 4/18 (10 hold, 4 unknown)
- weekly targets: week of Dec 28 NOT SET (python -m studio.targets set)
- PC status: no change (read 2026-12-28); leads to verify: 3 headline (not facts)
- unfinished tasks: 0
- recent corrections: launch-numbers-copies-sold -> 32.5 million copies before release (Take-Two, Nov ; dog-island-place -> Dog Island is a nickname and guides disagree on wh; casino-room -> both are locked; GTABase says one little room at t
- Everygen: 465 credits at a provider reading 2026-12-28T01:43Z (5 h old; VERIFIED only if no paid call followed it: python -m studio.credits show); additional spending $0
- owner checklist: docs/OWNER-TODO.md (9 numbered items); continuity: docs/CONTINUITY.md section 8
- latest research: content/research/2026-12-01/opportunities-en.md, content/research/2026-12-01/opportunities-es.md
- WARNING safety rails: private denylist EMPTY: exact private values are NOT checked before commits/pushes (restore ~/.config/vice-replay/denylist.txt or set VR_PRIVATE_DENYLIST_VALUES)
- rule: don't redo finished work (python -m studio.tasks pending); wake-ups: python -m studio.wakeup

## Completed recently (content/learn/ops-alerts.jsonl)

- 2026-12-28T02:12 worker · nightly-prep: patchwatch: the headlines repeat the hidden vignette setting in the current patch files (datamine, not switchable yet) and a fan PC project; no booked Short mentions vignetting, nothing changed. Official watch and PC STA
- 2026-12-28T02:13 worker · wakeup -hE9rtA42Vw pc-monitor-144hz es: 9:00 PM ES Short without GTA 6 (Dec 27) verified public on YouTube (verify already recorded); first comment posted; snapshot 210 videos; no --ig
- 2026-12-28T02:12 worker · wakeup DmEhs4KStow pc-monitor-144hz: 9:00 PM EN Short without GTA 6 (Dec 27) verified public on YouTube; first comment posted; snapshot 210 videos; no --ig
- 2026-12-28T00:12 worker · wakeup e_2XL4G07AU gta6-military-base-jets es: 7:00 PM ES Short (Dec 27) verified public on YouTube; first comment posted; snapshot 208 videos; no --ig
- 2026-12-27T23:12 worker · wakeup JgXxmJOxfkg gta6-ps5-redeem-code: 6:00 PM EN Short (Dec 27) verified public on YouTube; first comment posted; snapshot 207 videos; no --ig
- 2026-12-27T21:12 worker · wakeup -e6qWUUSASM gta6-ps5-transfer-new-ps5 es: 4:00 PM ES How-To Short (Dec 27) verified public on YouTube; first comment posted by the wake-up (dash-id fix works); snapshot 206 videos; no --ig
- 2026-12-27T14:42 worker · inventory: momentum: none built. Winners: Christmas house 16.3x (no ready follow-up), PC remote play 8.9x (its two READY hardware topics, PS5 transfer and crash first steps, are already episodes), hairstyles 9.5x (none). Held: none
- 2026-12-27T13:15 main · daily-report: 1:05 PM report: all published videos public on YouTube (only the ES tattoo Short held on purpose), site live 14/14 OK, affiliate scan 0/0, Search Console pull OK (through Dec 25), TikTok files for Dec 28 prepared, launch
- 2026-12-27T13:15 main · instagram-queue: 1 Reel posted (https://www.instagram.com/reel/DhdiPGaKIEF/, PS5 transfer EN); 4 queued, next after the 6 PM Short
- 2026-12-27T17:43 worker · wakeup -R2NAebuYKw gta6-early-helicopter es: 12:30 PM ES Short (Dec 27) verified public; snapshot 205; no --ig. Comment step failed inside studio.wakeup (video id starting with a dash is read as an option, studio/wakeup.py line 148); posted right after with studio.

## Blockers and holds (content/learn/approved_queue.json, approvals.json)


## Pending

- unfinished tasks: 0
- owner decisions waiting (docs/OWNER-TODO.md): #16 ~~"retitle trivia"~~ **DONE Dec 23 ~9:42 PM ET (owner "APPRO; #17 ~~"actualiza el canal"~~ **DONE Dec 23 9:39-9:41 PM ET (same; #18 Repository history cleanup; #19 Where the two tracker demo videos go + the map-directory sub; #20 Impact login alert (security); #22 ~~"storage video public"~~ **DONE Dec 7 ~4:05 PM ET (owner),; #28 TikTok file storage (Dec 23 GitHub scan)

## Next actions

- publishing: the slots above publish only if studio/approvals.py passes at the 3:45 AM run (worker); facts re-checked by the 2:04 AM nightly prep
- every scheduled job, its owner session and time: docs/AUTOMATION.md and docs/OPS-JOBS.md
- before research: `python -m studio.sources lookup <words>` (reuse verified claims) and `python -m studio.tasks pending` (don't redo finished work)
