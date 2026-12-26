# Vice Replay state (generated 2026-12-26 08:24 AM ET by `python -m studio.brief --save`; do not edit)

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
- next slots: 12-26 12:00 EN How-To gta6-pc-remote-play [SCHEDULED]; 12-26 12:30 ES gta6-ghost-ship-where [SCHEDULED]; 12-26 16:00 ES How-To gta6-ps5-clips-to-phone [SCHEDULED]; 12-26 18:00 EN gta6-safe-codes-how [SCHEDULED]; 12-26 19:00 ES gta6-mod-shops [SCHEDULED]; 12-26 21:00 EN no-GTA-6 ps5-controller-tiny-hole [SCHEDULED]
- reserves: EN 8 / ES 12 eligible (rolling minimum EN 7 / ES 7) [quick count, not fully checked: python -m studio.reserve list]
- how-to reserves: EN 7 / ES 7 (minimum 7) [quick count, not fully checked]
- reserve runway (booked + eligible reserves, 3 a day): EN 20.7 days of cover (first gap Jan 16 8:00 AM) / ES 22.3 days of cover (first gap Jan 17 4:00 PM) [quick count]
- backup-checkable (booked + reserves, next 7 days): EN 0/15 (15 unknown), ES 0/15 (15 unknown) [quick count]
- weekly targets: week of Dec 21 17 set; last week 5 HIT, 10 MISS, 2 NO BASELINE, 2 PENDING
- PC status: no change (read 2026-12-26); leads to verify: 5 headline (not facts)
- unfinished tasks: 0
- recent corrections: length-vs-gta5 -> about double or more (60-80 hours against about 32; early-fences-take-marked-bills -> Brian, Donnie (Chapter 1) and Dunk (Chapter 2) buy; answers-page-repeats-corrected-short -> answers built from a corrected Short are left out 
- Everygen: UNVERIFIED (last provider reading 56 on 2026-12-08T20:17Z, 18 d old; plan credits reset on 2026-12-12 since the last reading; python -m studio.credits show); additional spending $0
- owner checklist: docs/OWNER-TODO.md (9 numbered items); continuity: docs/CONTINUITY.md section 8
- latest research: content/research/2026-12-01/opportunities-en.md, content/research/2026-12-01/opportunities-es.md
- WARNING safety rails: private denylist EMPTY: exact private values are NOT checked before commits/pushes (restore ~/.config/vice-replay/denylist.txt or set VR_PRIVATE_DENYLIST_VALUES)
- rule: don't redo finished work (python -m studio.tasks pending); wake-ups: python -m studio.wakeup

## Completed recently (content/learn/ops-alerts.jsonl)

- 2026-12-26T08:35 main · Windsor account choice (owner): Owner chose: Search Console stays, TikTok deselected for now (decision windsor-one-account-dec26, v73). Search Console reads work again: 25 rows stored, covered through Dec 24 (may still be partial). TikTok numbers = una
- 2026-12-26T07:20 main · long guide public check xHZ5LRaZkkw gta6-rare-car-locations-guide: Public on YouTube at its 7:00 AM ET slot (verified); first comment posted and read back; readouts 24 h / 72 h / 7 d set up as guide-launches batch rare-cars-video-2026-12 with a stored baseline. Owner step added (Studio 
- 2026-12-26T05:55 main · website after-Christmas switch: Deals pages EN+ES re-read and dated Dec 26 (GTA 6 still $79.99 in both official stores), gift-card line on both live pages, seasonal wording and the Spanish gift page title changed; live and read back, IndexNow accepted.
- 2026-12-26T04:06 worker · publish-run: verify --fix: no failures (1 Short held private on purpose); Dec 25 slots already verified public by wake-ups. Scheduled (not yet published), 10 uploads read back private with publishAt = slot: EN Dec 26 9 PM qrNRyig7sZg
- 2026-12-26T02:15 worker · nightly-prep: patchwatch QUIET (install-issues article is not a Rockstar patch). Official watch QUIET. PC STATUS official read Dec 26: PS5 and Series X|S only, QUIET. Leads for main chat only, headlines not facts: Take-Two SixM tradem
- 2026-12-26T00:11 worker · wakeup SVPp8FmF0Bg gta6-pegassi-toros-es es: 7:00 PM ES Short verified public on YouTube; first comment posted; snapshot 192 videos; no --ig
- 2026-12-25T18:15 main · instagram-queue: Third Reel of the day posted after the 6 PM Short was confirmed public on YouTube: https://www.instagram.com/reel/DhY7uUkqDla/ (3 of max 4 today). 3 Shorts still queued for Dec 26, first at 8:05 AM ET.
- 2026-12-25T23:12 worker · wakeup UeajED2G6kU gta6-moses-sultan-free: 6:00 PM EN Short verified public on YouTube; first comment posted; snapshot 191 videos; no --ig
- 2026-12-25T16:11 worker · wakeup eX17Isbu4jg gta6-style-magazines-how es: verified public; first comment posted
- 2026-12-25T14:26 main · instagram-queue: 2 Reels posted today, an hour apart: Xbox storage and the next queued one (both public on YouTube first). 4 still queued, the next one after 6:05 PM ET; at most 2 more today (limit 4 a day).

## Blockers and holds (content/learn/approved_queue.json, approvals.json)


## Pending

- unfinished tasks: 0
- owner decisions waiting (docs/OWNER-TODO.md): #16 ~~"retitle trivia"~~ **DONE Dec 23 ~9:42 PM ET (owner "APPRO; #17 ~~"actualiza el canal"~~ **DONE Dec 23 9:39-9:41 PM ET (same; #18 Repository history cleanup; #19 Where the two tracker demo videos go + the map-directory sub; #20 Impact login alert (security); #22 ~~"storage video public"~~ **DONE Dec 7 ~4:05 PM ET (owner),; #28 TikTok file storage (Dec 23 GitHub scan)

## Next actions

- publishing: the slots above publish only if studio/approvals.py passes at the 3:45 AM run (worker); facts re-checked by the 2:04 AM nightly prep
- every scheduled job, its owner session and time: docs/AUTOMATION.md and docs/OPS-JOBS.md
- before research: `python -m studio.sources lookup <words>` (reuse verified claims) and `python -m studio.tasks pending` (don't redo finished work)
