# Routine ops jobs (owner Dec 1 master directive)

**PAUSED for the ops worker (Dec 1, 3:20 PM ET).** CLAUDE.md "Several chats": only the main control chat posts (YouTube,
Instagram, comments, site); helper chats work on their own `claude/...` branch and never post. Letting the worker post or
push main is a publishing-permission change, which the master directive reserves for the owner. Until the owner says
yes, EVERY job below runs in the main chat (same text, same tools); the worker session stays idle. The first worker run
(Instagram carousel, 3:10 PM) failed safely (no website checkout, nothing posted); the main chat posted it.


The main chat is the supervisor; these jobs run in the dedicated ops worker session (small model, short context) so a
routine run doesn't re-read the main conversation. Same tools, same gates, same permissions: only the executing session
changed. One job = one executor (task ledger + studio.postguard prevent duplicates). Every job starts with
`cd <vice-replay-studio checkout> && git pull -q --rebase origin main` and ends, only if git status shows changes, with
`git add content/learn && python -m studio.release studio`. Anything the owner must know: one JSON line in
content/learn/ops-alerts.jsonl `{"at", "job", "what", "needs_owner"}` (the 1:05 PM daily report reads it). Never message
the owner directly except the urgent cases named below. A job that fails twice: log it to ops-alerts.jsonl and stop.

## wakeup <video_id> <slug> [es|ig]
`python -m studio.wakeup <video_id> --slug <slug>` + `--lang es` for Spanish, or with `IG_USER_ID=17841454790873754 ...
--ig` when the slot also has a Reel. It skips work already done (task ledger) and does one post-publication check. If it
prints NOT PUBLIC: `python -m studio.approvals verify --fix`, read YouTube's fields (never re-upload, never delete); log the
cause + action to ops-alerts.jsonl (needs_owner only if it can't be fixed safely).

## ig-queue [carousel spec]
If a carousel spec is given: `python -m studio.ig_cards <spec>` (output/ isn't committed). Then
`IG_USER_ID=17841454790873754 python -m studio.instagram_upload --queue` (max 4 posts/day; it posts one due item; run it
again only if another item is due and the day's count allows). Log the posted link to ops-alerts.jsonl (needs_owner false).

## footage-mail (daily 12:41 PM ET, ops worker: part 1 only)
1. `python -m studio.gameplay` then `python -m studio.footage_intake`. "no recordings" / all "skip ... already taken in":
   stop this part silently. New recordings: follow rights/gameplay-test-session.md "Sending the recordings" (draft test
   records only from what frames/notes show; first-hand evidence only when studio.sources first_hand_problems is empty;
   never modify originals); log a summary line.
2. Affiliate mail: NOT in the ops worker (no Gmail there). See job affiliate-mail below.

## tracker-promo (daily 4:41 PM ET, until Dec 10)
`IG_USER_ID=17841454790873754 python -m studio.promo track episodes/gta6-tracker-promo.json`, `python -m
studio.webcampaigns`, `python -m studio.webquality`. If a 24 h / 72 h / 7 d checkpoint was reached in this run, log the
numbers (English and Spanish apart; missing data "unavailable", never 0; no winner on n=1) to ops-alerts.jsonl. After
Dec 10 or when every promo has its 7 d checkpoint, log "tracker-promo finished" (the main chat disables the job).

## es-director (daily 10:23 AM ET)
Work as `.claude/agents/vice-replay-es-director.md` with its rules unchanged (performance from `python -m studio.growth
--lang es`; one Spanish YouTube research search; backlog in map-candidates.json es_backlog; keep the Spanish line-up 5 days
ahead only with verified topics through the gate: claims ledger with EXPLICIT quotes (studio.sources), Piper voice +
`python -m studio.pronounce_check <ep> --whisper`, `python -m studio.make_video <ep> --short --es`, frames checked,
`python -m studio.approvals evaluate <ep> --platform youtube-es --at "<date> <time>"`; never filler; no paid voices).
Also read content/learn/semantic-fixes.json and do the Spanish items due soonest. Results -> ops-alerts.jsonl (one line).

## map-v2-precheck (daily 11:17 AM ET, Dec 2-6 only; trig_0174PS8exd7exxytDy7x8Kbo, main chat)
`python -m studio.mapv2_release precheck` (5-15 min: full suite reuse, map tests, staging builds on/off, site check,
browser checks on an iPhone viewport incl. saved progress, axe-core accessibility, script hosts + secrets scan). It
publishes nothing and logs a blocker itself. Commit content/learn (map-v2-release.json) with the job's normal release.
A FAIL that a small, safe code fix clears (e.g. a test expectation, an a11y label) may be fixed in this session only
through the normal release gates; anything bigger: leave it logged for the main chat.

## map-v2-activate (Mon Dec 7, 7:37 AM ET, one shot; trig_01JpPWECTtSuQ8b6dGp1HHoV, main chat)
`python -m studio.mapv2_release activate`. It refuses before Dec 7, re-runs every mandatory check, backs up the live
site (commit + tar.gz read back), switches config/map-v2.json on, rebuilds, releases studio + site, waits up to 15 min
for both map pages (EN + ES) to serve v2 and every category page to answer 200; any failure before the push keeps
today's site, any failure after it restores today's site. It logs ACTIVATED / BLOCKED / ROLLED_BACK itself. Never
force it, never edit the switch by hand, never retry more than once the same day (a second failure = leave it for the
main chat's 1:05 PM report, which sees it in studio.status).

## affiliate-mail (MAIN CHAT ONLY, inside the 1:05 PM report; studio.status reminds it)
Read-only, Gmail connector: search `(from:rakutenadvertising.com OR from:impact.com OR gamestop OR razer
   OR from:amazon.com) newer_than:2d`; never click links, never reply, never copy IDs/codes/financial details into the
   repos. GameStop decision (approve/decline) -> set site/affiliates.json merchants.gamestop status (no IDs/rates) and log
   needs_owner true. Razer contract/terms notice -> append {date, what, resolved:false} to merchants.razer.contract.notices,
   rebuild (python tools/site_guides.py) and publish (python -m studio.release site); the activation gate turns links off;
   log needs_owner true. Rakuten "connect Impact account" mail -> log needs_owner true. Also `python -m studio.affiliate
   status` (Razer contract re-check reminder at 28+ days -> log needs_owner true). Mondays also `python -m studio.linkhealth`.
   In the main chat, owner-facing results go straight into the 1:05 PM report (no separate message unless urgent).
