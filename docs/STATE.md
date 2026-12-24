# Vice Replay state (generated 2026-12-24 01:15 PM ET by `python -m studio.brief --save`; do not edit)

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
- EN auto-publish: on, max 2/day + 1 How-To at 12:00 PM
- ES auto-publish: on, max 2/day + 1 How-To at 4:00 PM
- next slots: 12-24 16:00 ES How-To gta6-jewelry-store-rob-how [SCHEDULED]; 12-24 18:00 EN gta6-secret-radio-posters [SCHEDULED]; 12-24 19:00 ES gta6-ocelot-jugular-es [SCHEDULED]; 12-25 08:00 EN gta6-xbox-storage-know-first [SCHEDULED]; 12-25 12:00 EN How-To gta6-style-magazines-how [SCHEDULED]; 12-25 12:30 ES gta6-christmas-house-where [SCHEDULED]
- reserves: EN 13 / ES 14 eligible (rolling minimum EN 7 / ES 7) [full check Dec 24 06:31 ET]
- how-to reserves: EN 12 / ES 9 (minimum 7) [full check Dec 24 06:31 ET]
- reserve runway (booked + eligible reserves, 3 a day): EN 10.7 days of cover (first gap Jan 04 12:00 PM) / ES 11.7 days of cover (first gap Jan 05 12:30 PM)
- backup-checkable (booked + reserves, next 7 days): EN 0/15 (15 unknown), ES 0/15 (1 hold, 14 unknown)
- weekly targets: week of Dec 21 17 set; last week 5 HIT, 10 MISS, 2 NO BASELINE, 2 PENDING
- PC status: no change (read 2026-12-24); leads to verify: 2 headline (not facts)
- unfinished tasks: 0
- recent corrections: length-vs-gta5 -> about double or more (60-80 hours against about 32; early-fences-take-marked-bills -> Brian, Donnie (Chapter 1) and Dunk (Chapter 2) buy; answers-page-repeats-corrected-short -> answers built from a corrected Short are left out 
- Everygen: UNVERIFIED (last provider reading 56 on 2026-12-08T20:17Z, 16 d old; plan credits reset on 2026-12-12 since the last reading; python -m studio.credits show); additional spending $0
- owner checklist: docs/OWNER-TODO.md (9 numbered items); continuity: docs/CONTINUITY.md section 8
- latest research: content/research/2026-12-01/opportunities-en.md, content/research/2026-12-01/opportunities-es.md
- WARNING safety rails: private denylist EMPTY: exact private values are NOT checked before commits/pushes (restore ~/.config/vice-replay/denylist.txt or set VR_PRIVATE_DENYLIST_VALUES)
- rule: don't redo finished work (python -m studio.tasks pending); wake-ups: python -m studio.wakeup

## Completed recently (content/learn/ops-alerts.jsonl)

- 2026-12-24T12:41 worker · wakeup 47b24g2QMa0 gta6-ps5-screenshot es: verified public; first comment posted
- 2026-12-24T12:11 worker · wakeup vDO2HxGrJeQ gta6-jewelry-store-rob-how: verified public (first How-To slot); first comment posted
- 2026-12-24T11:30 worker · es-director: ES reserves 14 eligible (target 10 met), ES How-To reserves 9 (min 7); calendar booked ahead: nothing produced (no filler). Backup check still shows 1 ES hold, unchanged.
- 2026-12-24T08:11 worker · wakeup awOx3dEkSpQ gta6-pegassi-toros-where: verified public; first comment posted
- 2026-12-24T07:30 main · long-guide upload: gta6-rare-car-locations-guide: 72/72 quotes found on a fresh read (PowerPyx answered on a retry after an expired-certificate error), re-render byte-identical to the independently reviewed file (01f59c0f), long-form gate 
- 2026-12-24T04:10 worker · publish-run: verify: no NOT PUBLIC lines. PowerPyx reachable again: moses-sultan-free and skip-time-sleep re-checked and stamped. Uploaded+scheduled, all gate-approved: Dec 24 How-To jewelry EN 12PM vDO2HxGrJeQ, ES 4PM TRVtuQwV4nw; D
- 2026-12-24T02:40 main · booking: gta6-christmas-house-where booked ES Dec 25 12:30 PM and EN Dec 27 8:00 AM (seasonal swaps: skip-time-sleep ES and golf-where EN moved to Jan 1). The Spanish file passed an independent review tonight: render, evaluate an
- 2026-12-24T02:25 main · nightly-prep follow-up: PowerPyx is not down: one of its servers sends an EXPIRED certificate (curl error 60), about half of requests; retry the same URL and a healthy server answers (never turn certificate checks off). moses-sultan-free EN 14/
- 2026-12-24T02:20 worker · nightly-prep: patchwatch QUIET (930.087.001 is the already covered 1.003.000). Re-checked Dec 25: pegassi-toros-es (15/15) and xbox-storage-know-first (4/4) stamped. NOT stamped, held for now: skip-time-sleep ES (PowerPyx timed out; V
- 2026-12-23T19:11 worker · wakeup i901utRriAk gta6-focus-how-to-raise es: verified public; first comment posted

## Blockers and holds (content/learn/approved_queue.json, approvals.json)


## Pending

- unfinished tasks: 0
- owner decisions waiting (docs/OWNER-TODO.md): #16 ~~"retitle trivia"~~ **DONE Dec 23 ~9:42 PM ET (owner "APPRO; #17 ~~"actualiza el canal"~~ **DONE Dec 23 9:39-9:41 PM ET (same; #18 Repository history cleanup; #19 Where the two tracker demo videos go + the map-directory sub; #20 Impact login alert (security); #22 ~~"storage video public"~~ **DONE Dec 7 ~4:05 PM ET (owner),; #28 TikTok file storage (Dec 23 GitHub scan)

## Next actions

- publishing: the slots above publish only if studio/approvals.py passes at the 3:45 AM run (worker); facts re-checked by the 2:04 AM nightly prep
- every scheduled job, its owner session and time: docs/AUTOMATION.md and docs/OPS-JOBS.md
- before research: `python -m studio.sources lookup <words>` (reuse verified claims) and `python -m studio.tasks pending` (don't redo finished work)
