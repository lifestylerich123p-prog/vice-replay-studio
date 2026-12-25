# Vice Replay state (generated 2026-12-25 12:54 PM ET by `python -m studio.brief --save`; do not edit)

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
- next slots: 12-25 16:00 ES How-To gta6-style-magazines-how [SCHEDULED]; 12-25 18:00 EN gta6-moses-sultan-free [SCHEDULED]; 12-25 19:00 ES gta6-pegassi-toros-es [SCHEDULED]; 12-26 07:00 EN gta6-rare-car-locations-guide [SCHEDULED]; 12-26 08:00 EN gta6-gyms-free-cheapest [SCHEDULED]; 12-26 12:00 EN How-To gta6-pc-remote-play [SCHEDULED]
- reserves: EN 8 / ES 12 eligible (rolling minimum EN 7 / ES 7) [full check Dec 25 12:06 ET]
- how-to reserves: EN 7 / ES 7 (minimum 7) [full check Dec 25 12:06 ET]
- reserve runway (booked + eligible reserves, 3 a day): EN 21.3 days of cover (first gap Jan 16 8:00 AM) / ES 23 days of cover (first gap Jan 17 4:00 PM)
- backup-checkable (booked + reserves, next 7 days): EN 0/15 (15 unknown), ES 0/15 (15 unknown)
- weekly targets: week of Dec 21 17 set; last week 5 HIT, 10 MISS, 2 NO BASELINE, 2 PENDING
- PC status: no change (read 2026-12-25); leads to verify: 6 headline (not facts)
- unfinished tasks: 0
- recent corrections: length-vs-gta5 -> about double or more (60-80 hours against about 32; early-fences-take-marked-bills -> Brian, Donnie (Chapter 1) and Dunk (Chapter 2) buy; answers-page-repeats-corrected-short -> answers built from a corrected Short are left out 
- Everygen: UNVERIFIED (last provider reading 56 on 2026-12-08T20:17Z, 17 d old; plan credits reset on 2026-12-12 since the last reading; python -m studio.credits show); additional spending $0
- owner checklist: docs/OWNER-TODO.md (9 numbered items); continuity: docs/CONTINUITY.md section 8
- latest research: content/research/2026-12-01/opportunities-en.md, content/research/2026-12-01/opportunities-es.md
- WARNING safety rails: private denylist EMPTY: exact private values are NOT checked before commits/pushes (restore ~/.config/vice-replay/denylist.txt or set VR_PRIVATE_DENYLIST_VALUES)
- rule: don't redo finished work (python -m studio.tasks pending); wake-ups: python -m studio.wakeup

## Completed recently (content/learn/ops-alerts.jsonl)

- 2026-12-25T12:54 main · daily-report: 1:05 PM report: published videos verified on YouTube (EN hairstyles and Xbox storage, ES Christmas house), site 422 pages 0 problems, affiliate scan clean, patchwatch QUIET. studio.growth crashed on a Short without a vie
- 2026-12-25T11:30 worker · es-director: ES reserves above target and ES How-To reserves at minimum; calendar booked ahead (incl. the new 9 PM lane): nothing produced (no filler).
- 2026-12-25T08:11 worker · wakeup Qciehvj31BE gta6-xbox-storage-know-first: verified public; first comment posted
- 2026-12-25T04:05 worker · publish-run: verify: no NOT PUBLIC lines. Uploaded+scheduled Dec 26 (gate-approved): gyms EN 8AM JLoGycc8gUY; pc-remote-play How-To EN 12PM Eb1Lf1h6ml8; ghost-ship ES 12:30 zW8XMSvxGk4; ps5-clips-to-phone How-To ES 4PM sxAWT2qs2CU; s
- 2026-12-25T02:10 worker · nightly-prep: patchwatch QUIET (1.003.001 already covered; the glitch article is not a Rockstar patch). All Dec 26 items were stamped Dec 24 (within 2 days): nothing re-checked. No unreplied comments on either channel.
- 2026-12-24T19:11 worker · wakeup 0xRtGN_YZik gta6-ocelot-jugular-es es: verified public; first comment posted
- 2026-12-24T18:11 worker · wakeup yIIm8_Cu-Uw gta6-secret-radio-posters: verified public; first comment posted
- 2026-12-24T16:25 worker · release-blocked: studio.release fails in the worker container: 2 tests in tests/test_piper_align.py (aligned Piper path imports piper_tts, installed module is piper). Nothing pushed; main chat told. Risk: the 3:45 AM publish-run holds up
- 2026-12-24T16:11 worker · wakeup TRVtuQwV4nw gta6-jewelry-store-rob-how es: verified public (first ES How-To); first comment posted
- 2026-12-24T15:20 main · instagram-queue: Pegassi Toros and jewelry store Reels posted today (both public on YouTube first). The queue stopped once on an expired YouTube sign-in; tokens now renew after 50 minutes (test added). Next: secret radio posters after it

## Blockers and holds (content/learn/approved_queue.json, approvals.json)


## Pending

- unfinished tasks: 0
- owner decisions waiting (docs/OWNER-TODO.md): #16 ~~"retitle trivia"~~ **DONE Dec 23 ~9:42 PM ET (owner "APPRO; #17 ~~"actualiza el canal"~~ **DONE Dec 23 9:39-9:41 PM ET (same; #18 Repository history cleanup; #19 Where the two tracker demo videos go + the map-directory sub; #20 Impact login alert (security); #22 ~~"storage video public"~~ **DONE Dec 7 ~4:05 PM ET (owner),; #28 TikTok file storage (Dec 23 GitHub scan)

## Next actions

- publishing: the slots above publish only if studio/approvals.py passes at the 3:45 AM run (worker); facts re-checked by the 2:04 AM nightly prep
- every scheduled job, its owner session and time: docs/AUTOMATION.md and docs/OPS-JOBS.md
- before research: `python -m studio.sources lookup <words>` (reuse verified claims) and `python -m studio.tasks pending` (don't redo finished work)
