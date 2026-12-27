# Vice Replay state (generated 2026-12-27 01:15 PM ET by `python -m studio.brief --save`; do not edit)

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
- next slots: 12-27 16:00 ES How-To gta6-ps5-transfer-new-ps5 [SCHEDULED]; 12-27 18:00 EN gta6-ps5-redeem-code [SCHEDULED]; 12-27 19:00 ES gta6-military-base-jets [SCHEDULED]; 12-27 21:00 EN no-GTA-6 pc-monitor-144hz [SCHEDULED]; 12-27 21:00 ES no-GTA-6 pc-monitor-144hz [SCHEDULED]; 12-28 08:00 EN gta6-tree-effigies-where [SCHEDULED]
- reserves: EN 7 / ES 8 eligible (rolling minimum EN 7 / ES 7) [full check Dec 27 10:23 ET]
- how-to reserves: EN 7 / ES 7 (minimum 7) [full check Dec 27 10:23 ET]
- reserve runway (booked + eligible reserves, 3 a day): EN 29.7 days of cover (first gap Jan 26 12:00 PM) / ES 30.7 days of cover (first gap Jan 27 12:30 PM)
- backup-checkable (booked + reserves, next 7 days): EN 0/15 (15 unknown), ES 0/15 (15 unknown)
- weekly targets: week of Dec 21 17 set; last week 5 HIT, 10 MISS, 2 NO BASELINE, 2 PENDING
- PC status: no change (read 2026-12-27); leads to verify: 2 headline (not facts)
- unfinished tasks: 1
    failed: comment:-R2NAebuYKw
- recent corrections: early-fences-take-marked-bills -> Brian, Donnie (Chapter 1) and Dunk (Chapter 2) buy; answers-page-repeats-corrected-short -> answers built from a corrected Short are left out ; ps5-system-update-in-start-guide -> PlayStation's page lists 26.08-14.42.00 on Dec 27;
- Everygen: UNVERIFIED (last provider reading 56 on 2026-12-08T20:17Z, 19 d old; plan credits reset on 2026-12-12 since the last reading; python -m studio.credits show); additional spending $0
- owner checklist: docs/OWNER-TODO.md (9 numbered items); continuity: docs/CONTINUITY.md section 8
- latest research: content/research/2026-12-01/opportunities-en.md, content/research/2026-12-01/opportunities-es.md
- WARNING safety rails: private denylist EMPTY: exact private values are NOT checked before commits/pushes (restore ~/.config/vice-replay/denylist.txt or set VR_PRIVATE_DENYLIST_VALUES)
- rule: don't redo finished work (python -m studio.tasks pending); wake-ups: python -m studio.wakeup

## Completed recently (content/learn/ops-alerts.jsonl)

- 2026-12-27T13:15 main · daily-report: 1:05 PM report: all published videos public on YouTube (only the ES tattoo Short held on purpose), site live 14/14 OK, affiliate scan 0/0, Search Console pull OK (through Dec 25), TikTok files for Dec 28 prepared, launch
- 2026-12-27T13:15 main · instagram-queue: 1 Reel posted (https://www.instagram.com/reel/DhdiPGaKIEF/, PS5 transfer EN); 4 queued, next after the 6 PM Short
- 2026-12-27T17:43 worker · wakeup -R2NAebuYKw gta6-early-helicopter es: 12:30 PM ES Short (Dec 27) verified public; snapshot 205; no --ig. Comment step failed inside studio.wakeup (video id starting with a dash is read as an option, studio/wakeup.py line 148); posted right after with studio.
- 2026-12-27T17:12 worker · wakeup 0ZY26nA439I gta6-ps5-transfer-new-ps5: 12:00 PM EN How-To Short (Dec 27) verified public on YouTube; first comment posted; snapshot 204 videos; no --ig
- 2026-12-27T11:30 worker · es-director: ES calendar OK and booked ahead; ES reserves 8 eligible (above the minimum of 7, under the stretch aim of 10), ES How-To reserves 7 (at minimum); no unreplied ES comments. Nothing produced this run. Next READY Spanish to
- 2026-12-27T13:12 worker · wakeup 7QHToyG-LBI gta6-christmas-house-where: 8:00 AM EN Short (Dec 27) verified public on YouTube; first comment posted; snapshot 203 videos; no --ig
- 2026-12-27T10:39 main · helper-merge: 5:13 AM helper branch claude/daily-2026-12-27 merged: Sunday location review + topic scan, 7 checked renders reported (0 blockers, files stay in the helper's container), no new Short due today.
- 2026-12-27T03:55 worker · publish-run: Dec 28 videos (8) were uploaded by the main chat (112e2702) and match approvals as SCHEDULED (not yet published); nothing uploaded again. verify --fix: no failures; only calcheck note is the Dec 1 ES Short held private o
- 2026-12-27T02:10 worker · nightly-prep: Kept short (allowance low). patchwatch: several headlines report a hidden vignette display setting in the current patch (lead only, no booked Short claims affected; another headline is not content). Official watch and PC
- 2026-12-27T02:13 worker · wakeup 1_QYL1boHH8 ps5-controller-tiny-hole es: First 9:00 PM ES Short without GTA 6 (Dec 26) verified public on YouTube (verify already recorded); first comment posted; snapshot 201 videos; no --ig

## Blockers and holds (content/learn/approved_queue.json, approvals.json)


## Pending

- unfinished tasks: 1; failed: comment:-R2NAebuYKw
- owner decisions waiting (docs/OWNER-TODO.md): #16 ~~"retitle trivia"~~ **DONE Dec 23 ~9:42 PM ET (owner "APPRO; #17 ~~"actualiza el canal"~~ **DONE Dec 23 9:39-9:41 PM ET (same; #18 Repository history cleanup; #19 Where the two tracker demo videos go + the map-directory sub; #20 Impact login alert (security); #22 ~~"storage video public"~~ **DONE Dec 7 ~4:05 PM ET (owner),; #28 TikTok file storage (Dec 23 GitHub scan)

## Next actions

- publishing: the slots above publish only if studio/approvals.py passes at the 3:45 AM run (worker); facts re-checked by the 2:04 AM nightly prep
- every scheduled job, its owner session and time: docs/AUTOMATION.md and docs/OPS-JOBS.md
- before research: `python -m studio.sources lookup <words>` (reuse verified claims) and `python -m studio.tasks pending` (don't redo finished work)
