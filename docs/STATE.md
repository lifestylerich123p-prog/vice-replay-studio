# Vice Replay state (generated 2026-12-27 02:05 AM ET by `python -m studio.brief --save`; do not edit)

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
- next slots: 12-27 07:00 EN gta6-ghost-ship-night [SCHEDULED]; 12-27 08:00 EN gta6-christmas-house-where [SCHEDULED]; 12-27 12:00 EN How-To gta6-ps5-transfer-new-ps5 [SCHEDULED]; 12-27 12:30 ES gta6-early-helicopter [SCHEDULED]; 12-27 16:00 ES How-To gta6-ps5-transfer-new-ps5 [SCHEDULED]; 12-27 18:00 EN gta6-ps5-redeem-code [SCHEDULED]
- reserves: EN 8 / ES 12 eligible (rolling minimum EN 7 / ES 7) [quick count, not fully checked: python -m studio.reserve list]
- how-to reserves: EN 7 / ES 7 (minimum 7) [quick count, not fully checked]
- reserve runway (booked + eligible reserves, 3 a day): EN 23.7 days of cover (first gap Jan 19 6:00 PM) / ES 24.7 days of cover (first gap Jan 20 7:00 PM) [quick count]
- backup-checkable (booked + reserves, next 7 days): EN 0/15 (15 unknown), ES 0/15 (15 unknown) [quick count]
- weekly targets: week of Dec 21 17 set; last week 5 HIT, 10 MISS, 2 NO BASELINE, 2 PENDING
- PC status: no change (read 2026-12-27); leads to verify: 2 headline (not facts)
- unfinished tasks: 0
- recent corrections: length-vs-gta5 -> about double or more (60-80 hours against about 32; early-fences-take-marked-bills -> Brian, Donnie (Chapter 1) and Dunk (Chapter 2) buy; answers-page-repeats-corrected-short -> answers built from a corrected Short are left out 
- Everygen: UNVERIFIED (last provider reading 56 on 2026-12-08T20:17Z, 18 d old; plan credits reset on 2026-12-12 since the last reading; python -m studio.credits show); additional spending $0
- owner checklist: docs/OWNER-TODO.md (9 numbered items); continuity: docs/CONTINUITY.md section 8
- latest research: content/research/2026-12-01/opportunities-en.md, content/research/2026-12-01/opportunities-es.md
- WARNING safety rails: private denylist EMPTY: exact private values are NOT checked before commits/pushes (restore ~/.config/vice-replay/denylist.txt or set VR_PRIVATE_DENYLIST_VALUES)
- rule: don't redo finished work (python -m studio.tasks pending); wake-ups: python -m studio.wakeup

## Completed recently (content/learn/ops-alerts.jsonl)

- 2026-12-27T02:10 worker · nightly-prep: Kept short (allowance low). patchwatch: several headlines report a hidden vignette display setting in the current patch (lead only, no booked Short claims affected; another headline is not content). Official watch and PC
- 2026-12-27T02:13 worker · wakeup 1_QYL1boHH8 ps5-controller-tiny-hole es: First 9:00 PM ES Short without GTA 6 (Dec 26) verified public on YouTube (verify already recorded); first comment posted; snapshot 201 videos; no --ig
- 2026-12-27T02:12 worker · wakeup qrNRyig7sZg ps5-controller-tiny-hole: First 9:00 PM EN Short without GTA 6 (Dec 26) verified public on YouTube; first comment posted; snapshot 201 videos; no --ig
- 2026-12-27T00:12 worker · wakeup r2kjlcKyFmU gta6-mod-shops es: 7:00 PM ES Short (Dec 26) verified public on YouTube; first comment posted; snapshot 199 videos; no --ig
- 2026-12-26T23:12 worker · wakeup VIto2W-Xepc gta6-safe-codes-how: 6:00 PM EN Short verified public on YouTube; first comment posted; snapshot 198 videos; no --ig
- 2026-12-26T21:12 worker · wakeup sxAWT2qs2CU gta6-ps5-clips-to-phone es: 4:00 PM ES How-To Short verified public on YouTube; first comment posted; snapshot 197 videos; no --ig
- 2026-12-26T14:40 worker · inventory: momentum: none built. Taking off vs a low median: PC remote play, gyms, hairstyles (hairstyles 9.5x matched baseline) but no READY verified follow-up (its title matches no map-candidates family, noted for the main chat).
- 2026-12-26T18:10 main · daily-report: 1:05 PM report: published videos verified on YouTube (long guide, gyms EN, PC remote play EN, ghost ship ES), site live 14/14 OK, affiliate scan clean, 7-day web traffic read, How-To status and learning, weekly targets p
- 2026-12-26T17:42 worker · wakeup zW8XMSvxGk4 gta6-ghost-ship-where es: 12:30 PM ES Short verified public on YouTube; first comment posted; snapshot 196 videos; no --ig
- 2026-12-26T17:12 worker · wakeup Eb1Lf1h6ml8 gta6-pc-remote-play: 12:00 PM EN How-To Short verified public on YouTube; first comment posted; snapshot 195 videos; no --ig

## Blockers and holds (content/learn/approved_queue.json, approvals.json)


## Pending

- unfinished tasks: 0
- owner decisions waiting (docs/OWNER-TODO.md): #16 ~~"retitle trivia"~~ **DONE Dec 23 ~9:42 PM ET (owner "APPRO; #17 ~~"actualiza el canal"~~ **DONE Dec 23 9:39-9:41 PM ET (same; #18 Repository history cleanup; #19 Where the two tracker demo videos go + the map-directory sub; #20 Impact login alert (security); #22 ~~"storage video public"~~ **DONE Dec 7 ~4:05 PM ET (owner),; #28 TikTok file storage (Dec 23 GitHub scan)

## Next actions

- publishing: the slots above publish only if studio/approvals.py passes at the 3:45 AM run (worker); facts re-checked by the 2:04 AM nightly prep
- every scheduled job, its owner session and time: docs/AUTOMATION.md and docs/OPS-JOBS.md
- before research: `python -m studio.sources lookup <words>` (reuse verified claims) and `python -m studio.tasks pending` (don't redo finished work)
