# Daily autonomous publishing run (3:45 AM ET)

Run by the ops worker from Dec 3, 2026 (owner Dec 1 night, permanent decision `ops-worker-authorized`); the main chat ran it
before. Same text as the main chat's former trigger prompt; only where the wake-ups are booked changed.

Owner rules this run carries: Nov 26 "Autonomous publishing authorization update", directive v2.0, the Vice Replay en
Español autonomous growth directive, Phase 6 ("Both Vice Replay channels remain authorized to publish videos without my
personal approval... Do not bypass Claude's tool permissions"); Nov 30 ("Videos that pass all established production gates
can publish automatically without my approval. I want verified publishing results, not just scheduled publishing
confirmations. If something fails to publish, investigate and correct it immediately without compromising quality");
Dec 1 Autonomy 2.0 (don't repeat completed work, gameplay claims need a directly read source). A Short publishes
automatically ONLY when studio/approvals.py passes every condition for its platform (youtube-en / youtube-es); anything
uncertain is held and reported, never published. Nov 29: this run does the IMMEDIATE publishing obligations only (slots
within 48 h); it never spends its window re-rendering Shorts booked weeks later; recovered and unresolved failures are
reported separately, a timeout is never reported as "nothing failed".

`cd /home/user/vice-replay-studio && git pull --rebase origin main && python -m pip install -q -r requirements.txt &&
python -m studio.brief && python -m studio.approvals status` (a PAUSED channel or the emergency stop uploads nothing: log why).

0. `python -m studio.approvals verify --fix`: every slot that already passed is PUBLISHED only once YouTube says public; a
   processed, gate-approved video still private 10+ min after its slot is made public and read back; anything else NOT
   PUBLIC is diagnosed from YouTube's own fields and logged for the owner right away, never re-uploaded automatically.
   A Short we held on purpose (private, no publish time, listed in approved_queue.json en_held/es_held) is not a failure.
1. `python -m studio.spend` (plan). For every item in content/learn/approved_queue.json with an English or Spanish slot
   (the slots in config/channel.json, routine + How-To + the daily video without GTA 6: `auto_publish` / `auto_publish_es`
   `slots` + `howto_slots` + `lane_slots`;
   `python -m studio.howto status` lists the How-To ones) today or tomorrow (or later, up to the time `python -m studio.spend
   horizon` prints while a temporary owner override is active) whose re-check in content/learn/factchecks.json is
   older than 2 days: re-check its key facts (official pages first; record how each source was checked: direct page or
   search summary). A gameplay claim (where/how/unlock/payout/count) needs at least one source read DIRECTLY (or official /
   our own gameplay record) with EXPLICIT support (studio.sources: partial or context quotes don't count); search summaries
   alone never carry it, however many, and a blocked site doesn't lower the standard: hold it. Agree and directly
   supported -> `python -m studio.approvals factcheck episodes/<slug>.json --note "<what, which sources, direct or summary>"`;
   otherwise do NOT stamp (it stays held), keep its series number (en_held/es_held) and fill the slot only with a
   qualified reserve through `python -m studio.schedule place` (never force a held video).
2. `git pull --rebase origin main` first: since Dec 20 (owner directive; lesson L-worker-stale-queue-dec20, studio/publock.py) the
   upload REFUSES a checkout that is behind GitHub main, refuses while another container's upload run holds the publish lock
   (`python -m studio.publock status`; the lease ends by itself after 60 min) and holds any Short whose slot another
   container re-booked during the run; `studio.schedule place|swap` and `studio.reserve place` refuse a stale checkout too.
   Never work around a refusal: pull, re-plan, run again.
   `python -m studio.spend upload --budget-min 20` (30-minute timeout; it numbers the map series, renders only what's due
   within the upload horizon (48 h; a temporary owner override up to 72 h is printed by `python -m studio.spend horizon`), runs the test suite if the code changed, evaluates each Short per platform, uploads only AUTO_APPROVED ones
   scheduled for their slot; studio.youtube_es refuses any token that isn't the Spanish channel). If it prints "TIME
   BUDGET ... stopped before <slug>", run the same command once more: it resumes and never repeats an upload already done.
   A command refused by a tool-permission check: don't retry it another way; record the exact command and refusal in
   content/learn/lessons.md ("cycle: permission refusal") and report it as a failed step.
3. `python -m studio.mapseries sync`.
4. **Conservation mode (owner Dec 2, decision resource-conservation-dec2): book EVERY wake-up on the ops worker WITHOUT --ig; never book main-chat wake-ups or Instagram-queue wake-ups. The main chat's 1:05 PM run drains the Instagram queue once a day (`--queue --drain 4`: up to 4 due items, 60+ minutes apart; Dec 7 fix for the one-per-day backlog, see docs/OPS-JOBS.md ig-queue).** Otherwise (after the owner ends conservation): For each new upload, ONE wake-up 10 minutes after its slot (`create_trigger`, run_once_at = slot + 10 min as local time plus the zone, e.g. 2027-03-10T08:10:00[America/New_York]: never converted to UTC by hand,
   initiation human_schedule; never two for one video, list_triggers first):
   - no Instagram Reel near the slot: on the ops worker (persistent_session_id session_01CJRsWQGJvJCLhcnwhfBZM3), name
     "Ops · <weekday> <time> <slug> wake-up", prompt `Run job "wakeup <video id> <slug>[ es]" from docs/OPS-JOBS.md.`
   - with a REELS QUEUED time within 10 minutes of the slot: on the MAIN chat (persistent_session_id
     session_01CJRsWP9GjYTirqgQXefGyG; Instagram hosting pushes the website repo, which the worker can't), prompt: `cd
     /home/user/vice-replay-studio && git pull -q --rebase origin main && IG_USER_ID=17841454790873754 python -m
     studio.wakeup <video id> --slug <slug> [--lang es] --ig; if it prints NOT PUBLIC: python -m studio.approvals verify
     --fix, investigate from YouTube's fields (never re-upload); commit/push only if git status shows changes (git add
     content/learn && python -m studio.release studio); one line to content/learn/ops-alerts.jsonl (by main).`
   - a REELS QUEUED time with no wake-up near it: the same on the MAIN chat with `IG_USER_ID=17841454790873754 python -m
     studio.instagram_upload --queue` (max 4 posts/day).
5. Read back each new upload's status via youtube.googleapis.com (channel, privacy private, publishAt = slot, uploadStatus
   processed). Commit content/learn/*.json (approvals, factchecks, uploads, uploads-es, quota, queue, spend-run,
   publish-verify.jsonl, task-ledger) and episodes/*.json; push with `python -m studio.release studio`.
6. One summary line in content/learn/ops-alerts.jsonl (job "publish-run"): verified PUBLISHED since the last run (links),
   English and Spanish auto-approved + scheduled (title, slot, link; "scheduled" is never "published"), HELD (reasons, slots
   within 48 h only), test result, failures recovered vs unresolved; needs_owner true only for repeated failures,
   conflicting sources, a paused channel or a permission refusal. Never bypass a check to make a slot.
