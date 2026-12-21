# Vice Replay state (generated 2026-12-21 05:52 AM ET by `python -m studio.brief --save`; do not edit)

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
- EN auto-publish: on, max 2/day
- ES auto-publish: on, max 2/day
- next slots: 12-21 08:00 EN gta6-4-secrets [SCHEDULED]; 12-21 12:30 ES gta6-portal-necesita-ps5-es [SCHEDULED]; 12-21 18:00 EN gta6-gift-digital-playstation [SCHEDULED]; 12-21 19:00 ES gta6-regalar-digital-playstation-es [SCHEDULED]; 12-22 08:00 EN gta6-scuba-gear-where [SCHEDULED]; 12-22 12:30 ES gta6-fast-travel-skip [SCHEDULED]
- reserves: EN 8 / ES 1 eligible (rolling minimum EN 7 / ES 7)  BELOW MINIMUM: ES needs 6 [full check Dec 21 02:08 ET]
- weekly targets: week of Dec 21 17 set
- unfinished tasks: 0
- recent corrections: site:black-friday-wording -> Black Friday guide in the past tense ('When was...; title:gta6-interactive-map-howto-es -> Mapa interactivo de GTA 6: más de 50 lugares 🗺️ #G; thrax-chapter -> Guides disagree: Chapter 3 (GTABase) or Chapter 4 
- Everygen: 56 credits (read 2026-12-08T20:17Z); additional spending $0
- owner checklist: docs/OWNER-TODO.md (9 numbered items); continuity: docs/CONTINUITY.md section 8
- latest research: content/research/2026-12-01/opportunities-en.md, content/research/2026-12-01/opportunities-es.md
- rule: don't redo finished work (python -m studio.tasks pending); wake-ups: python -m studio.wakeup

## Completed recently (content/learn/ops-alerts.jsonl)

- 2026-12-21T05:58 main · weekly-targets: 
- 2026-12-21T05:53 main · helper-merge: 
- 2026-12-21T03:58 worker · publish-run: verify: only the held tattoo ES is not public by design. Uploaded+scheduled Dec 22: EN 8AM scuba-gear-where jFMmXKz9piE; ES 12:30 fast-travel-skip L8ifiNZt5Jc; EN 6PM ps5-save-clip S_R8CQMxDLw; ES 7PM snap-gun-how-to Bg5
- 2026-12-21T02:40 worker · nightly-prep: patchwatch QUIET (1.003.001 already covered; Gizmo Times mission-fix headlines are not new Rockstar patches). Re-checked direct: fast-travel-skip ES (15/15), ps5-save-clip EN+ES (8/8 official), snap-gun-how-to ES (13/13)
- 2026-12-20T20:32 main · weekly-report: 
- 2026-12-20T19:11 worker · wakeup W-UrZVaDJeg gta6-ps5-usb-make-room es: verified public; first comment posted
- 2026-12-20T18:25 worker · inventory: momentum: none (opportunities: no Short 3x+ matched baseline; status shows helicopter 853 views early but not matched). Held: none new. ES reserve gta6-ps5-clips-to-phone:es re-evaluated and re-registered (restore re-ren
- 2026-12-20T16:35 main · instagram-queue: 1:05 PM report drain: posted https://www.instagram.com/reel/DhLhDrGTuj9/ (snap gun Short, public on YouTube Dec 18); then stopped at the 4/4 daily cap (DhKzAx8h1nX, DhK6T95AYLw, DhLBnMVTAoY, DhLhDrGTuj9 today); 3 Reels s
- 2026-12-20T12:41 worker · wakeup xI_hc5yorkc gta6-ps5-ssd-install es: verified public; first comment posted
- 2026-12-20T12:20 worker · es-director: clips-to-phone ES restored+re-checked (official PS App pages, 12/12 quotes)+Piper check+frames read+gate AUTO_APPROVED, re-registered as ES reserve; save-clip ES re-checked (8/8 quotes), numbered title (Guia #1), booked 

## Blockers and holds (content/learn/approved_queue.json, approvals.json)


## Pending

- unfinished tasks: 0
- owner decisions waiting (docs/OWNER-TODO.md): #16 "retitle trivia"; #17 "actualiza el canal"; #18 Repository history cleanup; #19 Where the two tracker demo videos go + the map-directory sub; #20 Impact login alert (security); #22 ~~"storage video public"~~ **DONE Dec 7 ~4:05 PM ET (owner),

## Next actions

- publishing: the slots above publish only if studio/approvals.py passes at the 3:45 AM run (worker); facts re-checked by the 2:04 AM nightly prep
- every scheduled job, its owner session and time: docs/AUTOMATION.md and docs/OPS-JOBS.md
- before research: `python -m studio.sources lookup <words>` (reuse verified claims) and `python -m studio.tasks pending` (don't redo finished work)
