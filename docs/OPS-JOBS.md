# Routine ops jobs (owner Dec 1 master directive)

> **Conservation mode (owner Dec 2, decision resource-conservation-dec2):** every job does its required step and stops; if there's nothing new, end with one ops-alerts line and no analysis. No broad audits, no extra reports, no long-form production, no re-renders without a failing check. Hard problems go to the Fable consultant only through docs/FABLE.md.

**AUTHORIZED (owner Dec 1 night, permanent decision `ops-worker-authorized`).** The ops worker runs the jobs below with the
same standards as the main chat. Shared state = the studio repo (decision registry, approvals/upload registries, task
ledger, credits, emergency stop): `git pull --rebase` before every job (`git pull --rebase=merges origin main` while an unpushed local merge commit exists: plain `--rebase` flattens it and replays the merged branch's commits, lesson L-rebase-flattens-merge), push only with `python -m studio.release`. One
executor per job (each trigger exists once); `studio.tasks`, `studio.postguard` and the upload registries stop duplicates.
Routine failures: recover once (re-run, reserve, rollback); a second failure or anything outside this sheet: one line in
ops-alerts.jsonl for the main chat. Never: additional spending, new contracts, account-level changes, unresolved legal risk.

**Website repo (Dec 2):** the worker's request to attach vicereplay-site with push access was refused by its permission
check, so jobs that PUSH the website or host Instagram media run in the main chat: wake-ups with `ig`, `ig-queue`,
`map-v2-activate`, site publishes. Read-only jobs that only need a copy of the site (map-v2-precheck) may make a
read-only clone of the PUBLIC repo: `test -d ../vicereplay-site || git clone --depth 1
https://github.com/lifestylerich123p-prog/vicereplay-site ../vicereplay-site` (never commit or push from it; if the clone
is refused too, log it and stop). Never retry add_repo or work around a refusal another way.


The main chat is the supervisor; these jobs run in the dedicated ops worker session (small model, short context) so a
routine run doesn't re-read the main conversation. Same tools, same gates, same permissions: only the executing session
changed. One job = one executor (task ledger + studio.postguard prevent duplicates). Every job starts with
`cd <vice-replay-studio checkout> && git pull -q --rebase origin main` and ends, only if git status shows changes, with
`git add content/learn && python -m studio.release studio`. Anything the owner must know: one JSON line in
content/learn/ops-alerts.jsonl `{"at", "job", "by", "what", "needs_owner"}` ("by": "worker" or "main", so the daily report
shows who did each operation) (the 1:05 PM daily report reads it). Never message
the owner directly except the urgent cases named below. A job that fails twice: log it to ops-alerts.jsonl and stop.

## slot-check [footage]  (six fixed runs a day since Dec 28, owner: "run on leess credits but but work even better than now")
One command, nothing else: `python -m studio.slotcheck --by worker` (12:40 PM run: add `--footage`, it does the daily intake
too), one foreground call with timeout 600000 (normally under 2 minutes). Cut off by that limit = the tests had to run again: run the
same command once more in the background (timeout 3600000); it finishes and pushes what is left. It pulls, finds every Short whose slot passed 8 minutes to 30 hours ago and that isn't confirmed public or has no first
comment yet, runs studio.wakeup for each, reads the views once, checks that the website's key pages answer (Dec 29:
GitHub's 15-minute check really starts 3-4 times a day), writes the ops-alerts line, commits and releases.
- "SITE DOWN" or "site: check failed": run it once more; the same answer again = one ops-alerts line, needs_owner true, stop.
- Exit 0 (also "nothing due; site: … pages up"): stop. Reply with the printed lines only.
- "REFUSED" or "release stopped": run it once more; the same answer again = one ops-alerts line for the main chat, stop.
- "NOT PUBLIC": `python -m studio.approvals verify --fix` once, read YouTube's fields (never re-upload, never delete), log it.
- "footage: NEW": follow "footage-mail" part 1 below for the new recordings.
Don't read other files first and don't analyse. Nothing is booked per video any more: a missed run is caught by the next one.

## wakeup <video_id> <slug> [es|ig]  (by hand only, or a slot with a Reel in the main chat)
`python -m studio.wakeup <video_id> --slug <slug>` + `--lang es` for Spanish, or with `IG_USER_ID=17841454790873754 ...
--ig` when the slot also has a Reel. It skips work already done (task ledger) and does one post-publication check. If it
prints NOT PUBLIC: `python -m studio.approvals verify --fix`, read YouTube's fields (never re-upload, never delete); log the
cause + action to ops-alerts.jsonl (needs_owner only if it can't be fixed safely).

## ig-queue [carousel spec]
If a carousel spec is given: `python -m studio.ig_cards <spec>` (output/ isn't committed). Then
`IG_USER_ID=17841454790873754 python -m studio.instagram_upload --queue` (max 4 posts/day; it posts one due item; run it
again only if another item is due and the day's count allows). Log the posted link to ops-alerts.jsonl (needs_owner false).
**Spacing + catch-up (Dec 7, owner Week 2 directive):** posts are at least 60 minutes apart (`IG_MIN_GAP_MIN`, measured
from the account's latest post and the queue's latest `posted_at`); `--queue --drain 4` posts up to 4 due items in one
run, waiting out each gap (run it as a background command, timeout 7200000). The 1:05 PM report runs the drain. Why the
Dec 5-7 backlog happened: conservation mode (Dec 2) left the 1:05 PM report as the only Instagram run and it posted ONE
item a day while about 3 arrive (2 EN Shorts + ~1 carousel); worker wake-ups can't post Instagram (media hosting needs a
site-repo push). Duplicate guard unchanged: `postguard.instagram_duplicate` checks the caption key against the account.

## guide-reread (main chat, with the 1:05 PM report; since Dec 24)
`python -m studio.site_stale` ends with a REREAD line: the guides nobody has re-read for 21+ days, oldest first (4 shown).
Re-read the oldest one or two a day against current sources (EN + its Spanish pair together), fix what changed (`modified`),
set `"rechecked": "YYYY-MM-DD"` even when nothing changed, log corrections in content/learn/corrections-log.jsonl. Why: on
Dec 24 a first re-read of the launch-week guides found about 150 lines to correct (lesson L-launch-week-pages-not-reread).

## Agent runs: which one, and when an extra reviewer is worth it (Dec 28, owner: fewer credits, better work)
- **Saved runs** in `.claude/workflows/` (small agent types, bad input refused, "no answer" is never a pass): `vr-review`
  (`{items: [{name, what}], checks: ["..."]}`: independent review, serious findings re-checked once) and `vr-facts`
  (`{claims: [{id, claim}]}`: exact quotes from opened pages; a lead, the claims ledger and the gate still decide). Start with
  Workflow `{name: "vr-review", args}`, or `{scriptPath}` where the name isn't known. Write a new script only when neither fits, always with
  `agentType`: without it an agent starts at about 87k tokens (539 of our runs did), a small one at 20-25k.
- **Yes, one reviewer**: publishing-gate, upload or security code; a new page template; map, tracker, home page or shared CSS;
  the claims and the Spanish wording of a new script. **No extra reviewer**: renames, schedule moves, data, price or date lines,
  a guide on an existing template, a re-render with unchanged text: the tests and gates are the check.
- At most 2 rounds. A serious fault left after round 2 = hold the work and say so. Every review a gate or an owner decision
  requires stays, including the independent check of a long video's exact file.
- **Scripts, before they render** (main chat, once per new batch of 8 or more, not daily): `python -m studio.scriptsheet --from <day>
  --to <day>`, then `vr-review` with one item per language file and the checks it prints; fix only with words already in that episode's
  ledger, re-render, then the same command with `--mark` (a script comes back only when its words change).
- 4 or more renders in one go: one `vr-checker` reads all the check sheets and names the faulty tiles; the chat opens only those.
- **Website**: `python -m studio.sitegate` (`--all` for every tool) = one pass/fail line per browser check on the local copy, full
  output in files; run it after a template, script, CSS, map or tracker change, fix, repeat until green, then release.
- Cost per type and start size: `python -m studio.usage --agents`.
- Main chat: delete finished tasks from the task list, and don't load a large skill there for one job (it is loaded again after every
  condensing); give it to a small agent or read the one part needed.

## footage-mail (part 1 runs inside the 12:40 PM slot-check; the main chat's 1:05 PM report does the mail)
1. `python -m studio.gameplay` then `python -m studio.footage_intake`. "no recordings" / all "skip ... already taken in":
   stop this part silently. New recordings: follow rights/gameplay-test-session.md "Sending the recordings" (draft test
   records only from what frames/notes show; first-hand evidence only when studio.sources first_hand_problems is empty;
   never modify originals); log a summary line.
2. Affiliate mail: NOT in the ops worker (no Gmail there). See job affiliate-mail below.

## tracker-promo (one-shots at each promo's 24 h / 72 h / 7 d age + 10 min, until Dec 7)
`IG_USER_ID=17841454790873754 python -m studio.promo track episodes/gta6-tracker-promo.json`, `python -m
studio.webcampaigns`, `python -m studio.webquality`. For each checkpoint reached in this run, one line in ops-alerts.jsonl
(English and Spanish apart; missing data "unavailable", never 0; no winner on n=1; one next experiment tied to a
number). **TikTok numbers are PAUSED since Dec 26** (decision windsor-one-account-dec26: Windsor keeps only Search
Console until the owner reconnects TikTok): write "TikTok: paused by the owner", no pull, never 0. Before that: they need the Windsor MAIN connector, which only the main chat has (the Social Media connector was
disabled account-wide Dec 6; never re-add it): write "TikTok: recorded by the main chat" instead of guessing. The
main chat's 1:05 PM report pulls TikTok once a day (step 6c, restored Dec 6 after conservation mode had dropped it
Dec 3, which lost the 72 h TikTok checkpoints); a checkpoint reached after 1:05 PM is read by a main-chat send_later.
`promo track` marks a checkpoint MISSED when the first reading is more than half its age late (never back-filled). Dec 1 fix: the old daily 4:41 PM run reached the
Spanish 24 h checkpoint 13.8 h late (posts go up at other times); exact-time one-shots keep each checkpoint within
~10 minutes.

> **Owner Dec 6, decision ops-focus-dec6:** operations only. Discretionary development, website roadmap items, new
> tools/features, new experiments and new research assignments are suspended; publishing, the gates, held-Short
> fixes, reserves and the existing experiments continue. Competitive strategy and commercially sensitive research stay
> private (the main chat stores them in Drive "Creator HQ"; never commit them to the public repos). Escalate only
> genuine blockers, release failures or owner decisions.

## es-director (daily 10:23 AM ET)
Work as `.claude/agents/vice-replay-es-director.md` with its rules unchanged (performance from `python -m studio.growth
--lang es`; one Spanish YouTube research search; backlog in map-candidates.json es_backlog; keep the Spanish line-up 21 days
ahead (`python -m studio.openslots --lang es`; 7 reserves are no reason to stop while a slot is empty) only with verified topics through the gate: claims ledger with EXPLICIT quotes (studio.sources), Piper voice +
`python -m studio.pronounce_check <ep> --whisper`, `python -m studio.make_video <ep> --short --es`, frames checked,
book first (approved_queue.json `"es"`, or, for a registered reserve, `python -m studio.reserve place <slug> --lang es --slot "<date> <time>"`), then
`python -m studio.approvals evaluate <ep> --platform youtube-es --at "<date> <time>"` only at the slot it holds; evaluate an
unbooked reserve at `python -m studio.reserve parking <slug> --lang es` (Dec 23 (round 2 review): at any other slot under
45 days the evaluate is a dry run that writes nothing and exits 1); never filler; no paid voices).
Also read content/learn/semantic-fixes.json and do the Spanish items due soonest, and keep at least 3 (target 7)
gate-qualified Spanish Shorts in reserve (not booked), produced only from verified topics. Results -> ops-alerts.jsonl (one line).
**Owner Dec 20 (decision dec20-ops-directive):** (a) reserves back to 7, then toward 10 Spanish Shorts; (b) Dec 22-26
coverage first: fill the open Spanish slots (check `python -m studio.calcheck`; on Dec 20 at 8 AM the open ES slots were Dec 24
12:30 PM + 7:00 PM, Dec 25 7:00 PM, Dec 26 12:30 PM + 7:00 PM) only with gate-qualified Shorts, never filler; (c) numbered
Spanish guides (experiment es-guia-numerada-2026-12 in content/learn/experiments.json): every NEW Spanish tutorial/how-to
Short gets "(Guía #n)" at the END of its title (search phrase first), the row goes into content/learn/guias-es.json when
it is booked; published Shorts are never retitled for it. The Spanish tattoo Short stays held.
**Spanish How-Tos (owner Dec 23, decision howto-daily-dec23, permanent; docs/HOWTO.md):** one Spanish How-To Short a day at
the Spanish How-To slot (`auto_publish_es.howto_slots` in config/channel.json, on top of the 2 routine Spanish slots).
Each run: `python -m studio.howto status` (How-To slots + Spanish How-To reserves vs the minimum of 7); when below,
produce one Spanish How-To first (`python -m studio.howto plan --lang es`: a natural Latin American Spanish search
phrase, "Cómo ..." first, `"category": "how-to"` in the episode, "(Guía #n)" at the end per the experiment above, Piper +
pronunciation check, gate standards as any reserve, `studio.reserve register <slug> --lang es`), then
`python -m studio.howto fill --days 3 --lang es` (books eligible Spanish How-To reserves into free How-To slots through
`studio.reserve place`; never displaces a booking). A Spanish How-To is its OWN Short for Spanish speakers, not a
re-voiced English one; never filler.
**Calendar full + evidence library: see "Shared policy (EN + ES directors)" below.** **Saturday report (Dec 5, ops-alerts line):** accomplished / blocked / learned / how to need fewer Claude resources (reuse evidence,
smaller runs, reserves built once).

## Shared policy (EN + ES directors, owner Dec 2)
**When no publishing slot needs filling** never produce a video just to look busy. Work the highest-priority READY item, then the
next, in this order: (1) verified reserves toward 3 per language, then 7 (evergreen, strong evidence, cheap); (2) fact review of the
next 3-5 booked Shorts + due items in semantic-fixes.json (`studio.sourcecheck episode <slug> --apply`, `studio.sources`);
(3) competitors + search demand (`studio.competitors`, `studio.backlog --demand`, `studio.topicscan`); (4) analysis of published
Shorts at 24 h/72 h/7 d (`studio.growth --lang <l>`, `studio.xplat`) and hook/title/retention improvements; (5) website guides for
that audience + YouTube-to-site conversion (`studio.funnel`, `studio.sitelinks`); (6) original opportunities (`studio.oppscore`).
The budget is a RESOURCE CONTROL, not a cap on output: keep going while budget remains and another high-priority item is ready;
stop when the run's budget is reached, nothing useful is left, or a real dependency blocks. Deliverables first; documentation and
status lines only when they change what another run does. Slots: EN 8:00 AM / 6:00 PM (Dec 31 - Jan 13: 8:00 / 10:00 AM), ES 12:30 PM / 7:00 PM ET; $0 extra spend.
**Evidence library:** the claims ledgers in episodes/*.json ARE the shared library. Before researching a fact run
`python -m studio.sources lookup <word> [word...]` (verified claims: URL, exact quote, verification date, scope, independent-source
count). Reuse only when the claim's scope matches the new line; new evidence only through `studio.sourcecheck` (quotes
machine-checked, never typed "direct"); sources must be independent (source-lineage.json).
**Before declaring a site inaccessible** (lesson L-source-access-assumed): `python -m studio.sourcecheck access <host>` and
content/learn/research-access.json; read with `sourcecheck grep/quote` on readable hosts (gtabase, powerpyx, game8, dexerto,
egamers, gamesradar, vgc, pcgamer, kotaku). Never retry a proxy-refused or bot-protected host or work around it; hold the claim
only when no readable host states it. Standards never drop for access.
**Reserves (durable, both languages):** `python -m studio.reserve register <slug> --lang es|en` records a produced, gate-qualified,
unbooked Short in content/learn/reserves.json (episode hash, claims/evidence state, review record, assets, render command, artifact
hash; no video files in git). `studio.reserve list` shows health (private/historical uploads never count). After a container reset
nothing needs doing: `place` restores and evaluates the reserve itself (never restore by hand as a refill step; a hand `restore` that
comes out different keeps the registered record, Dec 23). Renders are NOT byte-identical across environments, so the exact new
artifact is always re-evaluated by the gate at the slot. Replace a held/failed item with `python -m studio.reserve place <slug> --lang es --replace
<held-slug>`: verify, restore if needed, re-check quotes (one retry), take that exact slot, evaluate that exact artifact at that
slot (AUTO_APPROVED, or only waiting for the 2-day fact recheck), ONE atomic queue write, read-back, journal in
content/learn/reserve-journal.jsonl; interrupted runs re-run safely. Targets: 3 then 7 qualified reserves per language; EN and ES keep
separate records, slots, budgets and publishing authority.
**PC topics (owner Dec 23, decision pc-coverage-dec23; both directors):** GTA 6 on PC is researched and scored like any topic (`studio.oppscore` family `platform`), allowed formats only (how-to / where-to / explainer): "how to play GTA 6 on PC" / "cómo jugar en PC con Remote Play" from your own console is allowed; piracy, unofficial ports, emulators, downloads/keys and "sin consola" / "gratis" (free copy, no console) intents never are, in titles, descriptions, tags, comments or the site (`studio.topicscan` SKIP, backlog `never_promote`); no generic PC news Shorts, no affiliate links during the licensing hold.
**Held items:** each carries a `fix_by`; the 2:37 PM inventory run replaces one still unfixed on that date with a qualified reserve
(`studio.reserve place --replace`), never a hedge past the gate. Owner involvement: none. A full calendar has no free slot: clear the failing item's
lang slot in approved_queue.json first, then `place` the reserve (it lands in the freed slot). Reserves are producible episodes with a
proposal in proposals.json, claims with no blockers, a render and a passing `approvals evaluate` (only the 2-day fact-window review
remains until placed); renders live in output/ (not committed): `place` restores and re-evaluates them itself. Evaluate an unbooked
reserve only at its parking slot (`python -m studio.reserve parking <slug> --lang en|es` prints the command: a gate slot 45+ days
ahead), never at a real near slot: the 2-a-day cap counts every AUTO_APPROVED record of a day, booked or not (Dec 21: an unbooked
reserve approved on a booked day held both booked Shorts; Dec 23 upgrade scan CAP-1).

## map-v2-precheck (daily 11:17 AM ET, Dec 2-6 only) — ENDED; trigger deleted Dec 7 (owner Week 2 directive)
`python -m studio.mapv2_release precheck` (5-15 min: full suite reuse, map tests, staging builds on/off, site check,
browser checks on an iPhone viewport incl. saved progress, axe-core accessibility, script hosts + secrets scan). It
publishes nothing and logs a blocker itself. Commit content/learn (map-v2-release.json) with the job's normal release.
A FAIL that a small, safe code fix clears (e.g. a test expectation, an a11y label) may be fixed in this session only
through the normal release gates; anything bigger: leave it logged for the main chat.

## map-v2-activate (Mon Dec 7, 7:37 AM ET, one shot)
`python -m studio.mapv2_release activate`. It refuses before Dec 7, re-runs every mandatory check, backs up the live
site (commit + tar.gz read back), switches config/map-v2.json on, rebuilds, releases studio + site, waits up to 15 min
for both map pages (EN + ES) to serve v2 and every category page to answer 200; any failure before the push keeps
today's site, any failure after it restores today's site. It logs ACTIVATED / BLOCKED / ROLLED_BACK itself. Never
force it, never edit the switch by hand, never retry more than once the same day (a second failure = leave it for the
main chat's 1:05 PM report, which sees it in studio.status).

## affiliate-mail (MAIN CHAT ONLY, inside the 1:05 PM report; studio.status reminds it)
Read-only, Gmail connector: search `(from:impact.com OR razer OR from:amazon.com) newer_than:2d`; never click links, never reply, never copy IDs/codes/financial details into the
   repos. Razer contract/terms notice -> append {date, what, resolved:false} to merchants.razer.contract.notices,
   rebuild (python tools/site_guides.py) and publish (python -m studio.release site); the activation gate turns links off;
   log needs_owner true. Rakuten/GameStop: discontinued permanently (owner Dec 1), ignore their mail. Also `python -m studio.affiliate
   status` (Razer contract re-check reminder at 28+ days -> log needs_owner true). Mondays also `python -m studio.linkhealth` and `python -m studio.audiosec audit-lock` (dependency advisories, report-only).
   In the main chat, owner-facing results go straight into the 1:05 PM report (no separate message unless urgent).

## nightly-prep (daily 2:04 AM ET, from Dec 3)
Follow docs/NIGHTLY-PREP.md exactly (patch watch, fact re-checks with explicit sources, experiments, comment replies on
both channels, no uploads).

## publish-run (daily 3:45 AM ET, from Dec 3)
The full autonomous publishing run: follow docs/PUBLISH-RUN.md exactly (verify, fact re-checks with explicit direct
sources, studio.spend upload, mapseries sync, wake-ups booked on THIS session with create_trigger, read-back, release).
Its owner summary goes into ops-alerts.jsonl (the 1:05 PM report is the one daily message).

## inventory (daily 2:37 PM ET): momentum check + held Shorts + reserves
0) **Momentum check first** (owner Dec 7 Week 2 directive: the separate 2:47 PM momentum run is folded into this job; its
trigger trig_01BDJUjM9FysWFCqmPJsfA4s is disabled, rollback in docs/AUTOMATION.md): `python -m studio.status` +
`python -m studio.opportunities`. If a Short is 3x+ its matched baseline AND the list has a "ready" verified follow-up
that is not already an episode in episodes/ or booked in approved_queue.json, that follow-up is this run's first item:
same gate standards as a reserve (claims ledger, voice, render, frames, `studio.approvals evaluate`), placed only into a
FREE slot with `python -m studio.schedule place <slug> --lang en --priority followup` (never displacing an approved or
numbered Short), and the ops-alerts line starts "MOMENTUM: <title> at <n> views/hour (<x>x baseline); follow-up <slug>
<booked slot | held: why>". Otherwise the run's ops-alerts line includes "momentum: none". Never more than one
follow-up per run, never a re-cut of the same video.
1) content/learn/semantic-fixes.json + `python -m studio.approvals status`: take the held/blocked items with the nearest
slot (both languages; the Spanish director also works on ES items, check the task ledger first): fix the claim with a
source that EXPLICITLY states it (studio.sources), or cut the claim (cut-claims.json) and re-render, or drop the Short
and fill its slot with a qualified reserve via `python -m studio.schedule place`. 2) Reserves: keep a **rolling minimum
of 7** (owner Dec 8 'Growth phase'; number in config/channel.json `reserve_minimum`) gate-qualified Shorts per language
not yet booked; `python -m studio.reserve list --check` prints the count and exits 1 below it (ops-alerts line
"RESERVES BELOW MINIMUM: EN n / ES n" when it fails; since Dec 23 it also exits 1 when the How-To reserves are below
their own minimum: the `how-to reserves: ...` line it prints says which, so name routine vs How-To in the alert). Refill from the format verdict in docs/DECEMBER-PLAN.md
("Growth phase"): formats the analytics favour first (`python -m studio.oppscore` READY topics; claims ledger, voice,
render, frames checked, `studio.approvals evaluate`). One or two items per run; never filler; never invent locations.
**Empty slots come first (Dec 27, decision full-autonomy-dec27):** `python -m studio.openslots` lists every empty slot of the next
21 days (nothing looked past tomorrow before, and evenings were empty from Jan 13). Soonest empty routine slot first: book an
eligible non-How-To reserve there while that language keeps its minimum of 7 (`python -m studio.reserve place <slug> --lang en|es
--slot "<date> <time>"`; `studio.howto fill` for How-To slots). When reserves are at the minimum, this run's one or two items are NEW Shorts for the soonest
empty slots, even with 7 in reserve. No READY topic: verify one RESEARCH_REQUIRED topic or recurring question (2+ sources) into
map-candidates.json instead. The ops-alerts line names every routine or How-To slot still empty within 7 days. An empty slot is
better than weak content; caps and gates never move.
**Owner Dec 20 (decision dec20-ops-directive):** reserves to 7, then toward 10 per language, English first; Dec 22-26
coverage before anything else (open English slots on Dec 20 8 AM: Dec 23 8:00 AM, Dec 24 8:00 AM + 6:00 PM, Dec 25 6:00 PM,
Dec 26 8:00 AM + 6:00 PM; a map/location Short each morning when a verified one exists). A re-check that only rewrites
the evidence stamps no longer makes the OTHER language's record stale (content hash, Dec 20), and a local render whose hash
differs from a consistent record still counts as eligible (renders are NOT byte-identical across environments; Dec 23
upgrade scan RESERVE-1): don't re-render, re-evaluate and re-register healthy reserves as a refill step (`place` restores
and evaluates the exact new file at the slot). Re-register only after a real content change or when `list` shows FIX;
`list` also prints each language's days of cover and first empty slot.
2a) **Daily video without GTA 6** (owner Dec 24, decision brand-lanes-dec24): one a day per channel at the last slot of the day
(`lane_slots` in config/channel.json). The 3:45 AM run uploads it with the others (same gate, facts re-checked within 2 days of
its slot); it has its own cap and never uses a GTA 6 place. Booking: `python -m studio.schedule place <slug> --lang en|es --kind
lane`. No subscriber alert, no Instagram Reel. Nothing ready = the slot stays empty; never put a GTA 6 Short or a reserve there.
   Dec 27: when `studio.openslots` shows an empty slot "without GTA 6" and held items and GTA 6 gaps are done, make at most ONE such
   Short per run (EN + ES; studio/lanes.py, content/episode-format.md): facts from the maker's own page in both languages or two
   independent pages, pictures from tools/art/backgrounds.json (a topic that needs a new drawing goes to the main chat).
2b) **How-To reserves + How-To slots** (owner Dec 23, decision howto-daily-dec23, permanent; docs/HOWTO.md): each channel
publishes ONE dedicated How-To Short a day at its How-To slot (`howto_slots` in config/channel.json), on top of the 2
routine slots. Keep **>= 7 eligible, unbooked How-To reserves per language** (config `howto.reserve_minimum`; they count
toward the 7 above too). `python -m studio.howto status --check` exits 1 on an empty How-To slot within 3 days or
How-To reserves below the minimum (ops-alerts line "HOWTO: EN n/7 reserves, ES n/7; gaps <dates>"). When a language is
below: this run's first production item (after a momentum follow-up) is a NEW How-To for that language, picked with
`python -m studio.howto plan --lang en|es` (READY first; RESEARCH_REQUIRED only after the research step), with
`"category": "how-to"` in the episode, recorded with `python -m studio.oppscore record <key> <slug> --lang en|es`, and the
same gate standards as any reserve (claims ledger, voice, render, frames, `studio.reserve register`). Then
`python -m studio.howto fill --days 3`: it books the best eligible How-To reserve into each FREE How-To slot through
`studio.reserve place` (the exact file evaluated at the exact slot; never displaces a booking; one family not two days
running when another is available) and reports each slot booked / held with the reason. A How-To slot whose Short fails
a check stays EMPTY: never a non-How-To, never weaker content.
3) `python -m studio.locintel daily` (toward 100 reliable map locations; never upgrade a status without explicit sources). **Paused in the worker since Dec 7** (statuses flipped between containers
because each container can read different source pages; ops-alerts Dec 7 4:30 PM): it resumes here once quote_verified
stamps are committed from one environment, so every container classifies alike.
