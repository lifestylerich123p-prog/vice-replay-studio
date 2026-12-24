# Vice Replay state (generated 2026-12-24 02:07 AM ET by `python -m studio.brief --save`; do not edit)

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
- next slots: 12-24 08:00 EN gta6-pegassi-toros-where [SCHEDULED]; 12-24 12:00 EN How-To gta6-jewelry-store-rob-how [AUTO_APPROVED]; 12-24 12:30 ES gta6-ps5-screenshot [SCHEDULED]; 12-24 16:00 ES How-To gta6-jewelry-store-rob-how [AUTO_APPROVED]; 12-24 18:00 EN gta6-secret-radio-posters [SCHEDULED]; 12-24 19:00 ES gta6-ocelot-jugular-es [SCHEDULED]
- reserves: EN 10 / ES 12 eligible (rolling minimum EN 7 / ES 7) [full check Dec 23 23:41 ET]
- how-to reserves: EN 10 / ES 8 (minimum 7) [full check Dec 23 23:41 ET]
- reserve runway (booked + eligible reserves, 3 a day): EN 9.7 days of cover (first gap Jan 02 6:00 PM) / ES 10.3 days of cover (first gap Jan 03 4:00 PM)
- backup-checkable (booked + reserves, next 7 days): EN 0/19 (19 unknown), ES 0/19 (1 hold, 18 unknown)
- weekly targets: week of Dec 21 17 set; last week 5 HIT, 10 MISS, 2 NO BASELINE, 2 PENDING
- PC status: no change (read 2026-12-24); leads to verify: 2 headline (not facts)
- unfinished tasks: 0
- recent corrections: site:black-friday-wording -> Black Friday guide in the past tense ('When was...; title:gta6-interactive-map-howto-es -> Mapa interactivo de GTA 6: más de 50 lugares 🗺️ #G; thrax-chapter -> Guides disagree: Chapter 3 (GTABase) or Chapter 4 
- Everygen: UNVERIFIED (last provider reading 56 on 2026-12-08T20:17Z, 15 d old; plan credits reset on 2026-12-12 since the last reading; python -m studio.credits show); additional spending $0
- owner checklist: docs/OWNER-TODO.md (9 numbered items); continuity: docs/CONTINUITY.md section 8
- latest research: content/research/2026-12-01/opportunities-en.md, content/research/2026-12-01/opportunities-es.md
- WARNING safety rails: private denylist EMPTY: exact private values are NOT checked before commits/pushes (restore ~/.config/vice-replay/denylist.txt or set VR_PRIVATE_DENYLIST_VALUES)
- rule: don't redo finished work (python -m studio.tasks pending); wake-ups: python -m studio.wakeup

## Completed recently (content/learn/ops-alerts.jsonl)

- 2026-12-23T19:11 worker · wakeup i901utRriAk gta6-focus-how-to-raise es: verified public; first comment posted
- 2026-12-23T18:11 worker · wakeup 8S8uTKjHBv8 gta6-ps5-screenshot: verified public; first comment posted
- 2026-12-23T14:40 worker · inventory: momentum: none (ssd-install EN 7.7x baseline at 24h, but no READY follow-up in the hardware family: needs new research by the map intelligence agent). Held: none. Reserves EN 13 / ES 12 eligible, cover to Jan 7: nothing 
- 2026-12-23T12:41 worker · wakeup VxL5gzzwovA gta6-ps5-save-clip es: verified public; first comment posted
- 2026-12-23T11:45 worker · es-director: ES reserves 7/7, covered through Jan 3. Re-checked, re-rendered, frames read and re-registered contenedores-scoop-es (GTA Base renumbered the Millport entry #368 to #366; quote updated, claim corroborated, no cut) and 3-
- 2026-12-23T08:11 worker · wakeup Av7I7s4uOlk gta6-ocelot-jugular-where: verified public; first comment posted
- 2026-12-23T04:05 worker · publish-run: verify: only the held tattoo ES is not public by design. Tests run by spend (code changed). Uploaded+scheduled Dec 24: EN 8AM pegassi-toros-where awOx3dEkSpQ; ES 12:30 ps5-screenshot 47b24g2QMa0; EN 6PM secret-radio-post
- 2026-12-23T02:15 worker · nightly-prep: patchwatch QUIET (1.003.001 covered; Gizmo Times fixes are not new Rockstar patches). Re-checked Dec 24 directly and stamped: pegassi-toros-where 15/15, ps5-screenshot 12/12, ocelot-jugular-es 18/18; secret-radio-posters
- 2026-12-22T19:11 worker · wakeup Bg5xj3Lcfj0 gta6-snap-gun-how-to es: verified public; first comment posted
- 2026-12-22T18:11 worker · wakeup S_R8CQMxDLw gta6-ps5-save-clip: verified public; first comment posted

## Blockers and holds (content/learn/approved_queue.json, approvals.json)


## Pending

- unfinished tasks: 0
- owner decisions waiting (docs/OWNER-TODO.md): #16 ~~"retitle trivia"~~ **DONE Dec 23 ~9:42 PM ET (owner "APPRO; #17 ~~"actualiza el canal"~~ **DONE Dec 23 9:39-9:41 PM ET (same; #18 Repository history cleanup; #19 Where the two tracker demo videos go + the map-directory sub; #20 Impact login alert (security); #22 ~~"storage video public"~~ **DONE Dec 7 ~4:05 PM ET (owner),; #28 TikTok file storage (Dec 23 GitHub scan)

## Next actions

- publishing: the slots above publish only if studio/approvals.py passes at the 3:45 AM run (worker); facts re-checked by the 2:04 AM nightly prep
- every scheduled job, its owner session and time: docs/AUTOMATION.md and docs/OPS-JOBS.md
- before research: `python -m studio.sources lookup <words>` (reuse verified claims) and `python -m studio.tasks pending` (don't redo finished work)
