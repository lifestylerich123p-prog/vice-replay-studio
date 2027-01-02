# Vice Replay state (generated 2027-01-02 02:05 AM ET by `python -m studio.brief --save`; do not edit)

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
- next slots: 01-02 08:00 EN gta6-alien-base-where [SCHEDULED]; 01-02 10:00 EN gta6-1010-murals-trigger [SCHEDULED]; 01-02 10:00 ES gta6-hourglass-missions [SCHEDULED]; 01-02 11:15 ES ps-plus-december-claim [SCHEDULED]; 01-02 12:00 EN How-To gta6-trunk-outfits-how [SCHEDULED]; 01-02 12:30 ES gta6-pegassi-infernus-where [SCHEDULED]
- reserves: EN 7 / ES 8 eligible (rolling minimum EN 7 / ES 7) [full check Jan 01 14:37 ET]
- how-to reserves: EN 7 / ES 7 (minimum 7) [full check Jan 01 14:37 ET]
- reserve runway (booked + eligible reserves, 3 a day): EN 36.7 days of cover (first gap Feb 07 6:00 PM) / ES 37 days of cover (first gap Feb 08 12:30 PM)
- backup-checkable (booked + reserves, next 7 days): EN 1/15 (11 hold, 3 unknown), ES 2/15 (10 hold, 3 unknown)
- weekly targets: week of Dec 28 17 set; last week 10 HIT, 3 MISS, 2 NO BASELINE, 4 PENDING
- PC status: no change (read 2027-01-02); leads to verify: 6 headline (not facts)
- unfinished tasks: 0
- recent corrections: casino-room -> both are locked; GTABase says one little room at t; chapter-1-money-deadline -> move it before Recalibration, the mission right be; portal-needs-ps5 -> needed for Remote Play; in supported countries (US
- Everygen: UNVERIFIED (last provider reading 465 on 2026-12-28T01:43Z, 5 d old; python -m studio.credits show); additional spending $0
- owner checklist: docs/OWNER-TODO.md (9 numbered items); continuity: docs/CONTINUITY.md section 8
- latest research: content/research/2026-12-01/opportunities-en.md, content/research/2026-12-01/opportunities-es.md
- WARNING safety rails: private denylist EMPTY: exact private values are NOT checked before commits/pushes (restore ~/.config/vice-replay/denylist.txt or set VR_PRIVATE_DENYLIST_VALUES)
- rule: don't redo finished work (python -m studio.tasks pending); wake-ups: python -m studio.wakeup

## Completed recently (content/learn/ops-alerts.jsonl)

- 2027-01-02T02:12 worker · nightly-prep: patchwatch: one more relationship-timer nerf article (reports only, nothing from Rockstar). PC STATUS and official watch QUIET. Facts re-checked for Jan 4: 5 episodes stamped, 0 held, 0 cut. 1 EN comment on the crash tip
- 2027-01-01T21:10 worker · slot-check: pc-laptop-charger-games es (lzqc-YNV7B4): verified public; comment posted; pc-laptop-charger-games en (q71cn9haeIs): verified earlier; comment posted; snapshot 264 videos; site: 13 pages up
- 2027-01-01T21:07 main · upload-run: Sunday Jan 3: 16 of 17 Shorts scheduled and read back from YouTube (EN 8, ES 8, right times). ps5-controller-white-lights EN 9 PM waits for the new daily allowance: the 3:45 AM run uploads it. PS Plus Shorts read back: E
- 2027-01-01T19:10 worker · slot-check: gta6-years-until-gta7 en (9HRDtftfNNE): verified public; comment posted; gta6-alien-base-where es (zh1x-g2fvnY): verified earlier; comment posted; snapshot 262 videos; site: 13 pages up
- 2027-01-01T16:10 worker · slot-check: gta6-which-one-is-fake es (yczNJGicEqo): verified public; comment posted; gta6-which-one-is-fake en (T_JSwfqiBJ8): verified earlier; comment posted; gta6-ps5-crash-first-steps es (fHMgJTg3xdE): verified earlier; comment 
- 2027-01-01T14:24 main · upload-run: Spanish failure count set back from 1 to 0: the one counted failure (2:07 PM) was YouTube's daily upload limit, which is not a fault. Review of the limit code: no serious finding; the backup's alert now names waiting Sho
- 2027-01-01T14:40 worker · inventory: momentum: none built (laptop password 5.1x has no READY follow-up). openslots: no empty slot in the window. Held: none to fix. Reserves EN 7 / ES 8, How-To 7/7 (at or above minimum): nothing produced.
- 2027-01-01T14:09 main · upload-run: Uploaded and scheduled: PS Plus December (EN Jan 2 4:30 PM, ES Jan 2 11:15 AM), PS5 console sharing (EN Jan 3 12 PM). ES 1010 murals (Jan 3 12:30 PM) refused: the Spanish channel reached YouTube's daily limit (10 uploads
- 2027-01-01T14:09 main · channel-home: Home pages of both channels set from config/channel-home.json and read back: secrets and PS5 help rows added, old rows taken off (playlists and videos kept), PS5 playlists renamed; both channel descriptions updated and r
- 2027-01-01T13:13 main · daily-report: 1:05 PM report (studio.dailyrun: 23 steps, 0 failed). Calendar and live checks OK; affiliate scan clean; no affiliate mail. Fixed: ES 1010 murals (Jan 3 12:30 PM) was not rendered and one line was slurred (reworded, rend

## Blockers and holds (content/learn/approved_queue.json, approvals.json)


## Pending

- unfinished tasks: 0
- owner decisions waiting (docs/OWNER-TODO.md): #16 ~~"retitle trivia"~~ **DONE Dec 23 ~9:42 PM ET (owner "APPRO; #17 ~~"actualiza el canal"~~ **DONE Dec 23 9:39-9:41 PM ET (same; #18 Repository history cleanup; #19 Where the two tracker demo videos go + the map-directory sub; #20 Impact login alert (security); #22 ~~"storage video public"~~ **DONE Dec 7 ~4:05 PM ET (owner),; #28 TikTok file storage (Dec 23 GitHub scan)

## Next actions

- publishing: the slots above publish only if studio/approvals.py passes at the 3:45 AM run (worker); facts re-checked by the 2:04 AM nightly prep
- every scheduled job, its owner session and time: docs/AUTOMATION.md and docs/OPS-JOBS.md
- before research: `python -m studio.sources lookup <words>` (reuse verified claims) and `python -m studio.tasks pending` (don't redo finished work)
