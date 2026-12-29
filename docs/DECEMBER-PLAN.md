# December 2026: finish the machines (Max now, Pro from January if the numbers allow)

Owner, Dec 1: "December's primary mission is to make our businesses sufficiently autonomous and efficient that they
no longer require an expensive AI subscription to operate reliably." Max for December is a **temporary** operating
decision (config/decisions.json `december-max-temporary`), not an authorization to renew indefinitely. Publishing
schedules don't change (EN 8:00 AM + 6:00 PM, ES 12:30 PM + 7:00 PM ET, max 2 a day per channel, gate only). No new paid
tools, subscriptions or API spend. Quality, accuracy, legal, security, privacy and licensing standards are never traded
for usage.

## Baseline (measured Dec 1 with `python -m studio.usage`; content/learn/ai-usage.json)
- Nov 20 - Dec 1 in this container: 384 to 5,498 model calls a day; almost all `claude-opus-5-5` (main session and
  subagents alike); `claude-haiku-5-5` only for a few dozen subagent calls.
- Context re-read per call: **~370k-700k tokens**. Cause: nearly every scheduled job (wake-ups, Instagram, reports,
  nightly runs) fires into ONE long main session, so each routine step re-reads the whole conversation.
- Output: 0.35M-5.8M tokens a day. These are tokens, not dollars (subscription; no per-token bill).
- What If Arena is not measured here (it runs on the owner's computer; its own records and budget stay separate).
- Local models: no Ollama in this cloud container; the owner's "existing local Ollama models" live on the owner's
  computer, so they can only serve jobs that run there (see Week 2).

## The levers, biggest first (each one benchmarked before it's switched; nothing changes publishing)
1. **Routine jobs out of the main session.** Wake-ups, Instagram posts, promo tracking, footage/mail checks and comment
   replies run as fresh, short sessions (`create_new_session_on_fire`) with a tight prompt, instead of re-reading a
   500k-token conversation. Expected: context per call drops by an order of magnitude for those jobs.
2. **Deterministic first.** Jobs that are already pure scripts (`studio.wakeup`, `studio.instagram_upload --queue`,
   `studio.promo track`, `studio.webstats`, `studio.monitor`) need no model reasoning at all: the run is "execute,
   commit if changed, one line". Candidates for GitHub Actions where the credentials allow (site checks already run
   there).
3. **Right-sized models.** Strong model: engineering, hard research, verification audits, architecture, the end-of-day
   judgment calls. Smaller model (`sonnet` / `haiku`): monitoring, classification, metadata, scheduling, reporting
   from script output. Subagents get an explicit model instead of inheriting the strongest one.
4. **No repeated work.** Task ledger (`studio.tasks`), cached reads (`studio.sourcecheck`, pronounce cache), the session
   brief: a completed step costs 0 calls (measured: a completed wake-up = 0 requests, 0.02 s).

## Job inventory and target tier (Week 2 benchmarks decide; "now" = current setting)
| Job | When | Now | Target | Notes |
|---|---|---|---|---|
| Wake-up after each slot (verify + comment + IG) | 4×/day | main session, strong | fresh session, small model or no model | `studio.wakeup` already deterministic |
| Instagram queue posts | ~2-4/day | main session | fresh session, small | script-driven |
| 3:45 AM publishing (gate) | daily | main session, strong | strong (keep) | money/accuracy critical; trim prompt |
| 2:04 AM fact re-checks + replies | daily | main session, strong | strong for fact checks, small for replies | split in two |
| 5:13 AM helper production | daily | helper session, strong | Sonnet trial (Week 3) | quality benchmark on 5 Shorts |
| 10:23 AM Spanish director | daily | main session, strong | fresh session; Sonnet trial | Pro plan: every other day |
| 12:41 PM footage intake + affiliate mail | daily | main session | fresh session, small; silent when nothing new | |
| 1:05 PM owner report | daily | main session, strong | fresh session; scripts compose most of it | `studio.brief`-style generator |
| 4:41 PM tracker promo results | daily until Dec 10 | main session | fresh, small (ends Dec 10) | |
| 9:13 PM comment replies | daily | fresh session | small model | voice-quality spot check |
| Momentum / scout / reviews | weekly/one-off | main session | fresh, Sonnet | |

## Milestones (scheduled check-ins create the reports; nothing switches without a benchmark)
- **Week 1 (Dec 1-7): stabilize.** Production, permanent memory, task recovery, publishing reliability. Usage meter
  live (done Dec 1). Direct-read audit of booked Shorts (done Dec 1). Reserves stocked from the 12 verified topics.
- **Week 2 (Dec 8-14): reduce + local.** Move 3 routine jobs to fresh small sessions as an A/B (same job, old vs new
  for 3 days each): compare outcome correctness (verification result, comment posted, IG posted), failures, context
  per call. Write the Ollama plan for the owner's computer (classification/metadata only; low-risk). Build qualified
  reserves (10+ per channel).
  - Week 2 held Dec 6 (ops-focus-dec6). Owner Dec 7 Week 2 directive §4: resume only trials with a valid measurement
    plan, clear success criteria and no unresolved blocker; see "Week 2 experiments review" under Results.
- **Week 3 (Dec 15-21): lower-cost configuration test** without touching publishing: helper and Spanish director on
  Sonnet for 3 days each with the same gates; quality compared on fact-check results, gate pass rate, owner-visible
  errors, retention of the resulting Shorts (n small: marked preliminary).
- **Week 4 (Dec 21-27): seven-day reduced-usage trial** = the planned Pro configuration end to end; daily usage from
  `studio.usage`, interventions counted, every publish verified.
- **Before renewal: end-of-month decision report** (owner's list): Claude usage by project, actual operating expenses,
  verified business revenue, content production efficiency, manual interventions, local AI capabilities, remaining
  technical dependencies, expected performance on Pro, whether Max remains commercially justified.

## Benchmark rule
A job moves to a cheaper tier only if, over its trial window, it has zero accuracy regressions (fact checks, gate
results, published facts), no missed or duplicate posts, and no new owner interventions. Usage savings are reported in
measured tokens per day and per job, never estimated as dollars.

## Results
- Dec 1, first model benchmark (research verification): a Sonnet-class helper verified 6 competitor leads in 6.7 min,
  67 tool calls, ~230k tokens; 90/90 quotes re-verified on the fetched pages by the main chat; it caught conflicts
  (counts, prices) and spoilers on its own. Earlier Opus helpers (same task type, 4-5 episodes each): ~260k-330k tokens,
  11-13 min, all quotes valid. Not yet a fair A/B (different tasks); repeat on the same task type in Week 2 before switching.
- Dec 1 midday, second benchmark (Map Intelligence 2.0, 5 Sonnet-class helpers in parallel): 30 location candidates
  (3 helpers, 181k-243k tokens, 5.3-8.6 min each), competitor audit (189k, 4.7 min), video discovery (119k, 1.2 min,
  ~1,013 YouTube units). Quotes: 244/244 + 24/24 re-found by the main chat. Status accuracy: 1 of 30 over-claimed
  (corroborated with only region precision), caught by the deterministic ceiling rule in studio.locintel; helpers were
  stricter than the evidence in 3. Verdict so far: Sonnet is adequate for quote-backed research when a deterministic
  re-check follows; keep Opus for synthesis and rule design. Same-task A/B still to run in Week 2.

### Week 1 review (Dec 7, measurement only; ops-focus-dec6 in force, nothing switched)
- **Usage, this container (main chat + its subagents), Dec 1-7** (`studio.usage --days 7`, saved to
  content/learn/ai-usage.json; Dec 7 partial): 12,902 calls, 13,133,142 output tokens, 4.06B context
  tokens read. By day (calls): Dec 1 4,895 (2,352 subagent) | Dec 2 782 | Dec 3 74 | Dec 4 210 | Dec 5 268 (conservation
  mode) | Dec 6 2,764 | Dec 7 3,909 (owner directive days). Context per call ~260k on Dec 6-7 vs ~370k on Dec 1. The ops
  worker, helper and fresh sessions run in other containers and are not in these numbers (their own figures below).
- **Publishing reliability Dec 1-7** (`studio.approvals verify` + content/learn/publish-verify.jsonl): English 13 of 13
  due slots public; Spanish 13 of 14 public, the 14th (Dec 1 7 PM tattoo, y5GdfhrwDvM) private on purpose since Dec 1.
  Missed by failure: 0. Duplicates: 0. Late: none flagged (minute-level lateness is not measured). Tonight's EN 6 PM and
  ES 7 PM were still scheduled at review time. Held for content reasons: 5 (black panther ES Dec 13, Ninja Turtles EN
  Dec 12, fishing ES Dec 16, photo mode EN Dec 18, +1), each with a recorded reason in the brief.
- **Task recovery**: `studio.tasks pending` = 0 unfinished tasks. **Brief**: current (docs/STATE.md).
- **Reserves** (`studio.reserve list`): English 2 qualified (gift-digital-playstation, portal-needs-ps5), Spanish 2
  (regalar-digital-playstation-es, portal-necesita-ps5-es): both below the 3 target. Two English records show FIX
  (ps5-ssd-wrong-buy is already uploaded, so it never counts; xbox-storage-know-first is booked Dec 12 and the gate
  re-evaluates it at its slot).
- **Ops worker trial (Dec 1 measures)**: every wake-up verified public, 0 missed or duplicate posts. One error class the
  main chat fixed later: location-registry statuses flipped between containers (unreadable sources), found by the worker,
  restored, fixed in main (studio d7f8dde keep_when_unreadable). Model as served: Sonnet 5.5 (a little Haiku 5.5).
  Session totals so far: 380k output tokens, 347M context read. Its context has grown to ~0.70M tokens per request (vs
  ~94k on Dec 1), so even a one-line acknowledgement now reads ~1.4M tokens.

### Scheduled-jobs redundancy check (Dec 7, REPORT ONLY: no trigger, model or schedule changed)
Compared: list_triggers (enabled, 27) vs docs/OPS-JOBS.md + docs/AUTOMATION.md. Fresh-session models as served (last
run's modelUsage): 9:13 PM replies, 2:47 PM momentum and the Sunday scout all ran on claude-fable-5-2 (trigger model
unset = default). Proposals (each needs the owner's go-ahead):
1. **Delete the 9:13 PM comment replies** (trig_01T8agB7rbk9ewL6C1w314Zr, fresh session): the 2:04 AM nightly prep
   already answers comments on both channels (docs/NIGHTLY-PREP.md step 2), and this job's push is refused (its last
   run: "no push access"), so its replied.json never reaches main. studio.replies skips answered threads, so nothing is
   answered twice today; the waste is the run itself. Saving: ~0.73M context + ~3.5k output tokens per day
   (~5.1M context per week).
2. **Merge the 2:47 PM momentum check into the 2:37 PM ops inventory job, then delete it** (trig_01BDJUjM9FysWFCqmPJsfA4s,
   fresh session): its only output is a send_message to the main chat, which scheduled sessions can't deliver (Dec 7),
   so its verdict ("no momentum follow-up needed") is read by nobody; the 5:13 AM helper already runs studio.opportunities.
   Merged form: one deterministic `python -m studio.opportunities` line in ops-alerts.jsonl, read by the 1:05 PM report.
   Saving: ~0.45M context + ~1.8k output tokens per day (~3.2M context per week).
3. **Delete map-v2-precheck** (trig_01ERzm86HQC58g8h1thMVQmC): its Dec 2-6 window is over, but it is still enabled and
   would fire again on Dec 6, 2027. Saving: none now; prevents a stray run.
Keep: the 1:05 PM report, 2:04 AM nightly prep, 3:45 AM publish run, 10:23 AM Spanish director, 12:41 PM footage intake,
2:37 PM inventory, 5:13 AM helper, the per-slot wake-ups and today's 4:35 PM Instagram catch-up (one-shots), the Dec 8 reviews (frequency, long-form, Game
Awards re-check), Game Awards night, the Take-Two follow-up, the December Week 3/4/end-of-month runs (gated on
ops-focus-dec6) and the Sunday scout (weekly; read in the Monday report; a lighter model is a Week 3 candidate, held).
The website publish hand-off (trig_01XX9xXTp8xfb4i3yYUFP9uF) is poke-only and has never fired: no cost; keep.
Applied now without a trigger change: the main chat sends the ops worker only messages it must act on and batches
the rest into the files it reads at job start (each FYI costs it ~1.4M context tokens).

### Week 2 experiments review (Dec 7, owner Week 2 directive §4; decision week2-ops-growth-dec7)
Test per trial: authorized before, measurement plan, success criterion (the benchmark rule above), no open blocker.
Nothing new is registered here.
| Trial | Verdict | Why (evidence) |
|---|---|---|
| Ops worker runs routine jobs on Sonnet (since Dec 2) | CONTINUE | Plan + criterion exist; Week 1: every wake-up verified public, 0 missed, 0 duplicates; one error class (locintel status flips) fixed in main, locintel paused in the worker until stamps come from one environment. Readout Dec 14. |
| Spanish director on Sonnet (worker, since Dec 2) | CONTINUE, underpowered | Only 2 production runs (Dec 2, Dec 7); Dec 3-6 were check-only (conservation). One process error Dec 2 ("source unreachable" was wrong) caught before anything published (lesson L-source-access-assumed); 0 published accuracy regressions, 0 missed ES slots by failure. Decide at the Dec 14 check-in with n stated; revert on any accuracy regression. |
| Same-task Sonnet vs Opus research A/B | RESUMED, armed | Plan from the Dec 1 benchmarks (quotes re-verified by main, status accuracy, minutes, tokens). Runs on the NEXT real research-verification task only; no task is created for it. |
| 3 routine jobs to fresh small sessions (A/B) | HOLD | Unresolved blocker: fresh scheduled sessions can't push and their send_message to main isn't delivered (9:13 PM replies run "no push access"; 2:47 PM momentum verdict never arrived; both disabled Dec 7). The ops worker already gives the usage cut. Revisit only if that blocker is solved. |
| Ollama plan (owner's computer) | HOLD | Needs the owner's computer; no measurement plan; not a trial. |
| Reserves 10+ per channel | not an experiment | Stays the inventory rule (3 minimum, toward 7 per language): EN 2 / ES 2 on Dec 7. |
| Week 3 items (helper/director on Sonnet, Dec 15-21) | judged Dec 14 | See "Week 3 check-in (Dec 14)" below: director PASS (already on Sonnet); 5:13 AM helper NOT STARTED (blocker). |
Content experiments (content/learn/experiments.json) keep their own rules: running ones continue (es-term-localizador,
site-ps5pro-title, hardware-bridge-2026-12 with the wrong-SSD Short recorded apart and unconfirmed; en-howto-connected-set
booked Dec 15-18); the 9 held Dec 7 stay HOLD, because their restart needs 3+ matched-age snapshots a day for a week and
content/learn/history.jsonl had 1, 0, 0, 1, 1 a day Dec 2-6 and 6 on Dec 7, so the earliest restart is Dec 14, one
experiment at a time.

### Follow-ups from the SSD and map Shorts (Dec 7 evening ET; owner 'Continued operations', decision continued-ops-dec8)
- **Evidence (matched ages, content/learn/history.jsonl):** EN wrong-SSD Short 889 views at 24 h against an EN median
  of 82 at 24 h (n=10 Shorts with a bracketed 24 h point: preliminary), 908 at about 61 h (flattened). EN
  interactive-map Short 436 at about 11 h (its 24 h point is Dec 8 8 AM ET). ES SSD Short 15 views at about 2.5 days:
  one Spanish hardware Short, which never proves a format fails. ES map Short publishes Dec 8 12:30 PM ET.
- **Selection:** English follow-ups are diagram-based console how-tos on PlayStation's own published steps, opening
  on the mistake as WRONG/RIGHT (the wrong-SSD pattern), made as reserves: USB extended storage (EN + ES), save recent
  gameplay (EN + ES; it fits the channel's "wildest moments" promise), back up to USB (EN only: the es-mx page's erase
  sentence differs from en-us). Spanish keeps hardware a minority and leans on locations and secrets.
- **Second batch, same night (capture series):** PS5 clips to your phone through PlayStation App auto-upload (EN + ES;
  under 3 minutes, not 4K, 14 days in the app) and screenshots (EN + ES; Take Screenshot, Screenshot Format HDR on a
  compatible display, up to 15 recent captures in the create menu). Every claim quotes the en-us and es-mx pages
  (machine-checked); the backup Short gained the en-gb copy of its page as a second official source (the gate needs 2).
- **Hooks:** the gate's QA refused question openings ("Need room for GTA 6?", "Missed a wild GTA 6 moment?"): our own
  data has questions first keeping 35% vs 60% for statements. All five openings are now statements with the payoff in
  the first line (e.g. "Park your PS5 games on a USB drive to make room for GTA 6"); tests/test_formats.py keeps it.
- **Reserves (owner: three to seven per language):** registered Dec 8 with `studio.reserve register` after contact
  sheets were read and 1080x1920 + AAC probed: **EN 8** (gift, portal, SSD install, USB, save clip, backup, phone,
  screenshot) and **ES 7** (regalar, portal, SSD install, USB, save clip, phone, screenshot); `python -m studio.reserve
  list` shows all OK. Each is NEEDS_REVIEW only on the 2-day fact window, so it is re-checked before it takes a slot.
- **Not used as a Spanish reserve:** gta6-primera-persona-es stays on its Dec 5 source hold (the Nov 30 patch changed
  first-person behaviour; no readable post-patch source yet).
- **Not yet measurable:** 72 h points and retention (Analytics lags; under 10 views reads as unavailable, never 0).
  Checkpoints: EN map 24 h Dec 8 8 AM, wrong-SSD 72 h Dec 9 8 AM, ES map 24 h Dec 9 12:30 PM ET; the scheduled
  check-ins read them, and hooks or selection change only on those readings.
- **Monetization:** only the USB Short points to the free storage checklist on vicereplay.com (disclosure, no links in
  the Short, none near the map); the clip and backup Shorts carry no site link. No revenue is inferred from views or
  clicks.

### Growth phase: format verdict from actual analytics (Dec 8 ~11 PM ET; owner 'Growth phase', decision growth-phase-dec8)
Data: `python -m studio.growth` at 2026-12-08 03:57 UTC (public Shorts 48 h+, matched ages from history.jsonl; n<5 =
preliminary; one video never decides a format). Reserves stay at a rolling minimum of 7 per language
(`python -m studio.reserve list --check`); refills follow this verdict.

**English** (77 Shorts; channel median 245 views at 72 h):

| format | n | 72 h median | % viewed | verdict |
|---|---|---|---|---|
| location / "where is" | 15 | 329.5 | 85.0 | **MORE**: first choice for new production, search-phrase titles |
| clustered series vs standalone | 27 / 50 | 286.5 / 194 | 77.9 / 63.7 | **MORE series**: follow-ups join an existing cluster |
| secrets | 4 | 296 | 74.0 | keep (preliminary) |
| ranking | 9 | 233 | 81.9 | keep inside the experiment share (high % viewed, views below median) |
| experimental | 32 | 171 | 62.7 | **less**: the ~10% explore share only |
| hardware how-to | 2 | 136 (wrong-SSD 908 at ~61 h) | 60.8 | keep and measure: the 5 new reserves go out interleaved, never two in a row; verdict at n>=5 |
| news / patch / sales | weakest list, 12-31 views | | | stop (already no new generic news) |

YouTube search brought 12,794 of the channel's views in 28 days (26%); the shoe-store phrase family alone ~4,300. Long-form
guide #1 is therefore search-led (shops, below). Subscriber conversion is the weakest metric (16 subscribers, ~0 per
1,000 engaged views): packaging stays series playlists + one-tap prompts; no per-video subscribe asks added.

**Spanish** (30 Shorts; median 29 views at 72 h; decided on its own numbers):
- Search is 619 of ~726 Spanish views in 28 days (85%); the Shorts feed 12%. The Spanish channel is a search channel:
  natural "dónde / cómo" titles matter more than feed hooks.
- location n=7, median 38 (72 h 58) vs experimental n=14, median 5.5: **more** search-led location and how-to Shorts
  (ropa 329, backrooms 108, zapatos 69, Hialeah 59).
- streamer news (about 6 Shorts, 0-1 views each): **stop**.
- hardware (SSD 15 views at ~2.5 days, n=1): keep as a minority; the 4 Spanish hardware reserves take at most one in four
  Spanish slots.
- searches with no Short yet ("gta 6 mejores tiendas de ropa", "dónde comprar trajes": 3-4 views each) are small; a site
  section first, a Short only if they grow.

**Website** (Cloudflare estimate, 7 complete days Nov 30-Dec 6): 422 page views / 278 visits, +97% visits on the week
before; 68 of 97 short-link views look like platforms checking links (not viewers). Google 14 visits. Top landings: gift
guide 22, GTA 6 vs GTA 5 21, /es/guias/robar-cajeros-gta-6/ 21, jewelry 13. All four top landings already link to the
map (checked in the site build; jewelry deep-links to pins). The map pages had ~77 page views (EN 61, ES 16; includes
our own browser checks, which Cloudflare can't separate) but only 16 arrivals from outside, and tool use is tiny
(filter 2, mark 1, reset 1). So the map's bottleneck is outside arrivals, not links or features: map work goes to
bringing searchers to it (the shops long guide and map Shorts point to /map), and no new map feature is built until
arrivals-to-use can be read on real visitors.

**Instagram**: Reels median 5 likes (n=42) vs carousels 1 (n=8); views/reach unavailable (Meta permission
instagram_manage_insights not granted). Reels first; carousels only for map/location topics.

**Allocation until the next verdict** (Dec 15, or when a preliminary row reaches n>=5): English Shorts ~60% location /
map, ~20% hardware how-to, ~10% secrets / tutorials, ~10% explore; Spanish ~70% search-led location / how-to, at most
20% hardware, ~10% explore. Guidance inside config `content_mix`, not a change to it (that needs sustained evidence).

**Topic scorer fix**: `studio.oppscore` offered vehicle-ownership, garages and Spanish safehouses as READY although
episodes exist (lesson L-oppscore-false-ready). Singular stems + per-language `covered_by` fixed it (test
tests/test_oppscore.py). Only genuine gap left READY: safehouses in English (an English take on gta6-comprar-casas-es).

**Long-form educational guides** (owner-requested Dec 8, so the long-form hold's owner-request exception applies): guide
#1 is search-led, "GTA 6 shops: where to buy shoes, clothes, masks and jewelry", brief in docs/LONGFORM-GUIDE-SHOPS.md.
Built only from claims already verified in those Shorts' ledgers, our map cards and diagrams; no affiliate links
(licensing hold); never a compilation of Shorts.

### Weekly growth targets + effort split (Dec 8 ~12:30 AM ET; owner "Growth-phase strategy accepted", decision growth-allocation-dec8)

Tool: `python -m studio.targets` (fetch / set / review; store content/learn/weekly-targets.json; tests/test_targets.py).
Weeks run Monday-Sunday. Baseline = the latest COMPLETE 7 days each source has (never a partial week scaled up); target =
ceil(baseline x (1 + rate)), at least baseline + min_step (config/channel.json `weekly_targets`). Quality lines are floors
(the week's new Shorts at least match the channel's own median at the same age). Money lines come only from imported
network reports. The 1:05 PM report fetches daily, reviews + sets on Mondays and re-scores on Wednesdays (Analytics lag).

Week of Dec 7-13 (set Dec 8 ~12:30 AM ET):

| Area | Line | Baseline (window) | Target |
|---|---|---|---|
| acquisition | EN YouTube views | 5,642 (Nov 29-Dec 5) | 5,925 (+5%: EN fell from 8,349 the week before; stop the decline) |
| acquisition | EN views from YouTube search | 1,832 | 2,016 (+10%) |
| acquisition | EN net subscribers | 0 | +2 |
| acquisition | ES YouTube views | 653 | 751 (+15%: ES grew from 213) |
| acquisition | ES views from YouTube search | 552 | 635 |
| acquisition | ES net subscribers | 0 | +1 |
| acquisition | Instagram followers (end of week) | 39 (Dec 7 reading) | 41 |
| quality | EN Shorts of the week: median views at 72 h / % viewed | channel medians 245 / 68.5% | at least the same |
| quality | ES Shorts of the week: median views at 72 h / % viewed | 29 / 56.2% | at least the same |
| website | arrivals from outside sites (search, social, video, links) | 41 (Nov 30-Dec 6) | 48 |
| website | arrivals from search engines | 20 | 24 |
| website | arrivals landing on the map pages (EN + ES) | 16 | 20 |
| website | Spanish page views | 82 | 91 |
| monetization | Amazon items shipped / earnings | no imported Associates report covers any week | no target until one is imported (OWNER-TODO #1); clicks are never revenue |
| long-form | shops guide rendered + QA-passed | - | done by Sun Dec 13 |
| infrastructure | site stayed up (no failed uptime run, no site-down issue) | - | yes |

Effort split (config/channel.json `effort_allocation`): about 40% audience acquisition, 25% content quality and retention,
20% website traffic and monetization, 10% long-form, 5% infrastructure. `studio.targets review` prints a report-only
suggestion (move 5 points from an area that hit every scored line to the one that missed most; needs 2+ scored lines per
area); the split changes only with 2+ weeks of the same evidence, recorded here.

What each area works on this week: acquisition = English location series + follow-ups of the strongest formats, Spanish
"donde / como" search Shorts, Instagram Reels first; quality = statement hooks, payoff in the first frame, retention checks
on every render; website = search-led guide improvements on the pages that already get outside arrivals (no new map
features until real-visitor data); long-form = the shops guide; infrastructure = keep releases and monitors green only.

### Week 3 check-in (Dec 14 ~4:30 PM ET; scheduled check-in, decision weekly-growth-dec14: no new infrastructure without need)
**Main-container usage, measured** (`python -m studio.usage --days 14 --save`; this container's sessions only, the ops
worker's own usage is not in this file):
| Week | Calls | Output tokens | Context read | Context per call |
|---|---|---|---|---|
| Dec 1-7 | 15,428 | 15.76M | 4,667M | ~303K |
| Dec 8-14 (Dec 14 partial) | 6,561 | 5.49M | 1,565M | ~239K |
Calls -57%, context read -66%. Spikes: Dec 1 (4,895 calls), Dec 6-8 (2,764 / 6,435 / 4,643: owner directives Dec 6-8
built the site, map and long-form work); quiet days Dec 9-12 (6-189 calls). The main chat's daily report is the largest
remaining driver.

**Week 2 close (benchmark rule):**
- Ops worker routine jobs on Sonnet: **PASS**. Dec 8-14: 22 wake-ups all verified public, 8 publish runs verified,
  7 nightly-prep, 6 inventory, 6 Spanish-director runs; 0 missed or duplicate posts; 0 accuracy regressions; 0 owner
  interventions. One ~20 h worker outage (Dec 12 ~8 AM to Dec 13 6:26 AM ET) was infrastructure, recovered without the
  owner. Already permanent (decision ops-worker-authorized): no trigger changed.
- Fresh small sessions: **HOLD**, blocker unchanged (fresh scheduled sessions can't push; their send_message to main
  isn't delivered).

**Week 3 test:**
- Spanish director on Sonnet (ops worker since Dec 2): **PASS**, n = 6 production runs Dec 8-14 (n = 8 since Dec 2);
  ES reserves 7/7 (rebuilt from 6/7 on Dec 14); 0 published accuracy regressions; 0 ES slots missed by failure. No change
  needed: it already runs on Sonnet.
- 5:13 AM helper on Sonnet: **NOT STARTED**. Its trigger is bound to a persistent Opus session, and a persistent
  session keeps its own model, so changing the trigger's model has no effect. A Sonnet trial needs a new session, which
  is new infrastructure; weekly-growth-dec14 and session-efficiency-dec7 rule that out without demonstrated need.
  Offered to the owner in the weekly report.

**Week 4 Pro-mode configuration (draft; only passed changes are applied, and none is new):**
| Job | Now | Week 4 | Basis |
|---|---|---|---|
| Ops worker jobs (wake-ups, publish run, nightly prep, inventory, footage intake) | Sonnet, ops worker | unchanged | PASS Week 2; permanent |
| Spanish director | Sonnet, ops worker | unchanged | PASS Week 3 |
| Main chat 1:05 PM report + releases | Opus, main | unchanged | no trial; largest driver, kept lean |
| 5:13 AM helper | Opus, persistent session | unchanged unless the owner picks a candidate | no passed trial |
| Sunday scout | fresh session, default model | unchanged unless the owner picks a candidate | no passed trial |
Candidates for the owner (not auto-applied, no passed trial): (a) pause the 5:13 AM helper, since the inventory job
already keeps reserves at 7, reverting if either language stays below 7 for 2 days; (b) set the Sunday scout's model to
Sonnet (a fresh-session trigger, so the change would take effect). No trigger, model or schedule was changed today.

### Week 4 check-in (Dec 20 ~4:35 PM ET; scheduled check-in) — Week 4 trial held (ops-focus-dec6)
Nothing applied: decision ops-focus-dec6 keeps the December cost-trial weeks 2-4 suspended and the owner has not
resumed them (the Dec 20 directive asks for deterministic local automation and no extra spending, not the Pro-mode
trial). No trigger's model, frequency or session mode changed; the Week 4 draft table below stays a draft.
**Main-container usage, measured** (`python -m studio.usage --days 21 --save`; this container's sessions only, the ops
worker's own usage is not in this file):
| Week | Calls | Output tokens | Context read | Context per call |
|---|---|---|---|---|
| Dec 1-7 | 15,428 | 15.76M | 4,667M | ~308K |
| Dec 8-14 | 6,561 | 5.49M | 1,565M | ~244K |
| Dec 15-20 (Dec 16 + Dec 20 only) | 2,612 | 2.06M | 633M | ~246K |
Dec 15 and Dec 17-19: **unavailable** (not 0): the allowance ran out Dec 16-19 and the container was replaced, so those
days' transcripts are not here. Dec 20 (2,508 calls, 475 of them subagents) = the resumption day: two owner directives,
13 bookings, 5 new reserves, the long guide's second independent review, the daily report.
**Fix found by this check:** the save replaced the 29 stored days with the 2 days a fresh container can see;
`studio.usage --save` now merges (stored days kept; a day seen in both keeps the fuller count; tests/test_usage.py).

### End-of-month decision report (Dec 28, 4:17 PM ET check-in; evidence only, missing data = unavailable)
**The seven-day Pro-mode trial (Week 4) never ran** (held by ops-focus-dec6), so how the system behaves on Claude Pro is
**unavailable**. What follows is measured use, two natural tests (quiet days, and the days the allowance ran out) and the
official plan pages.

**1. Claude usage** (`python -m studio.usage --days 30 --save`; content/learn/ai-usage.json; this container only, main chat
plus its subagents; Monday weeks; tokens, never dollars)
**Corrected Dec 28, evening: the first version of this table was too high.** The meter counted one answer several times (the
log repeats it on every line). Days whose logs still exist were recounted: the real figures are 1.9 to 3.4 times lower. Older
days can't be recounted, so they stand as "at most" and must not be compared with the recounted week.
| Week | Days measured | Calls | Output tokens | Context read | Verified posts | Calls per post |
|---|---|---|---|---|---|---|
| Nov 30 - Dec 6 | 7 (old count) | at most 14,491 | at most 15.5M | at most 5,110M | 27 | unavailable |
| Dec 7 - 13 | 7 (old count) | at most 12,410 | at most 11.2M | at most 3,025M | 29 | unavailable |
| Dec 14 - 20 | 3 (Dec 15, 17, 18, 19 unavailable) | unavailable as a week | unavailable | unavailable | 25 | unavailable |
| Dec 21 - 27 | 7 (recounted) | 25,146 | 29.4M | 5,363M | 42 | 599 |
- Dec 21-27: subagents made 19,596 of the 25,146 calls (78%). A day averaged 3,592 calls, 766M context, 4.2M output.
- The posts are the ones YouTube reported public (publish-verify.jsonl). Calls per post is not a cost per post: the week of
  Dec 21 also made the videos now booked through late January and rebuilt much of the website.
- Quiet days Dec 9-11 (daily report, Instagram, merges; no building): at most 155 calls, 37M context, 0.10M output a day in
  this container (old count), with 13 of 13 due videos public.
- Ops worker (Sonnet) and 5:13 AM helper (Opus) run elsewhere. Their own session records show 779M and 344M context read,
  0.79M and 0.53M output; the period those records cover isn't stated. What If Arena and ClipCircuit: unavailable here.
- Share of the account's weekly allowance: unavailable (last owner readings: 67% on Dec 1, 79% on Dec 2).

**2. Expenses**: additional spending decided for Vice Replay: $0. Everygen credits used by Vice Replay since Nov 30: 0
(claim ledger). The shared Everygen account
shows 409 more purchased credits than on Dec 8 (465 against 56), not bought by this chat; buyer and price unavailable. No
bill is on record for the Claude subscription, Everygen, the domain or hosting: amounts unavailable.
**3. Verified revenue**: kept in the private business record, not here.
**4. Production**: Dec 1-28, 1 uploaded video kept private for content (Spanish tattoo Short) and 8 more language versions
held before upload because a fact or place wasn't confirmed (approved_queue.json); 4 slots missed (Dec 19, allowance
outage; the four videos went out Dec 21). Gate records today: 139 published, 14 scheduled, 2 blocked, 207 not yet approved
(194 booked or spare, most waiting for later checks such as the 2-day fact re-check; 13 old records without a slot).
**5. Manual interventions**: lessons recorded (= a fault someone had to fix), by Monday week from Nov 30: 22, 17, 7, 34, 5
(one day). Owner decisions recorded: 41, 23, 4, 11, 1. Minutes of owner time: unavailable.
**6. Runs without Claude**: rendering, both narrator voices, the publishing gate, uploads, comments and Instagram tools are
plain scripts; GitHub Actions runs site checks, tests and the backup publisher. Ollama: not set up here, nothing uses it.
**7. Still needs Claude**: starting the daily jobs, the 2-day fact re-check when a source blocks GitHub (the backup
publisher could check only 5 of 15 English and 3 of 15 Spanish videos in the 7 days counted on Dec 28), new scripts,
reviews, comment replies and fixing faults.
**8. Expected on Pro**: unavailable as a measurement, and nothing here shows that Pro is enough.
- The shared allowance ran out twice in December: Dec 12 about 8 AM ET (about 22 hours, right after the quiet days; no slot
  missed, the videos were already uploaded) and Dec 16 to 20 (4 slots missed).
- Calls in this container don't predict it: Dec 13-16 had at most 1,540 recorded (Dec 15 missing) and ran out on day 4;
  Dec 20-26 had 24,246 and no outage is logged. All projects share one allowance and only this container is measured.
- The quiet days had 4 to 5 videos; today's schedule is 8 Shorts a day, and the worker and helper did most of that work.
- Videos are booked to late January, but only the next 1 to 2 days are on YouTube at any time: if Claude stops, slots go
  empty after about 2 days.
- Official pages (read Dec 28): Pro $20 a month, Max $100 (5x Pro, per five hours and per week), Ultra $200 (the former Max
  20x; 10x Pro per week). Opus and scheduled tasks are included in Pro. No absolute limits are published.
**9. Recommendation**: income doesn't justify Max yet, but don't switch blind. Run the missing test first, on the current
plan, from one weekly reset to the next (Sunday): pause building, keep every daily job and all 8 Shorts a day. The owner
reads the usage page at the start and the end (Claude can't see it), and the other projects count too. Pro only if the week
used clearly less than Pro's share: 20% of Max, or 10% of Ultra; the five-hour limit stays untested. If the renewal comes
first, moving to Pro is a reversible test with a real chance of missed videos: check the usage page Tuesday and Thursday,
and go back the same day if the limit is reached or a daily job didn't run. Paid usage credits stay off. The owner decides;
nothing was changed.
**Owner's answer (Dec 28, 5:52 PM ET):** "for now we continue to greate the system on pro until it can run on leess credits
but but work even better than now". Reading: keep building, with lower Claude use as the goal; no plan or billing change by
Claude (decision fewer-credits-dec28).

### Fewer credits, better work (started Dec 28; measured, not promised)
Where the use goes (Dec 21-28, corrected meter and the sessions' own records):
| What | Measured before | Change |
|---|---|---|
| Subagents | about three quarters of all calls; a default agent starts with 86k tokens before its first word (tool, plugin and skill lists), Explore 65k, an agent limited to Read/Grep/Glob 20k | agents with a short tool list (`.claude/agents/vr-checker.md`, `vr-researcher.md`), fewer of them, a stated limit of calls |
| Check after each slot | 8 one-shots a day, about 5 calls each, in a session holding about 451k tokens | `studio.slotcheck`: 6 fixed runs, one command each, in a small session (first real run Dec 28 7:10 PM: public, commented, recorded and pushed in one turn; that session holds about 130k tokens); the old one-shots and the separate footage check are switched off |
| 1:05 PM report | about 25 commands one by one in the main chat | `studio.dailyrun`: one command, about 9 KB of result; full outputs on disk |
| Big default agents | 539 of our runs used the default type (start 87k); small types start at 20-25k (`studio.usage --agents`) | saved runs `vr-review` and `vr-facts` that only start small types; `omitClaudeMd`, `maxTurns` and evidence rules in both agents |
| Render check picture | 4 frames, 152 px wide, small lettering unreadable | one 378 px tile per card plus the first frame: costs more to read (about 2,700 against 240 tokens), finds faults before upload |
| Website browser checks | a dozen tools, started one by one, long printouts | `studio.sitegate`: one line per check, 11 of 11 passed on its first run in 4 min 20 s (default set shorter) |
| The meter | counted answers several times | one answer = one call (tests/test_usage.py) |

**Research Dec 28 evening** (owner: "search online for new ideas how to implement the Opus 5.6 high ultracode ... and implement
them"): 45 ideas from the official docs, engineering posts and practice, each re-opened at its source and compared with this repo
by a sceptic: 11 to do, 13 later, 21 dropped. Built: saved small runs, agent limits and evidence rules, cost per agent type, readable
check sheets, one website command, when a reviewer is worth it. First real use: the saved review found 10 true faults in this
very work with 3 small agents (253k tokens; our big review runs of Dec 21-24 read 100M+ of context). Parked, with the condition:
- medium effort for researchers: only after a fixed exam (known true and cut claims) shows no cut claim comes back confirmed;
- routine jobs out of the big main chat: after the small slot-check session has a proven full day;
- first-frame critique before rendering: next search, tested with fair pairs in content/learn/experiments.json;
- path-scoped rule files, 1 h agent cache, agent memory: no proven gain here.

**Script review** (Dec 28 night): `studio.scriptsheet` + saved run `vr-review`. 64 booked scripts read by 3 small agents (268k
tokens): 24 unclear lines, 9 serious, among them a door code no viewer could work out and a way in that is closed on the second
visit. 14 Shorts corrected from evidence already in their ledgers, before upload. This improves clarity; more views are not proven.
Second set the same night (Dec 30 - Jan 1 and Jan 10-14): 64 more scripts, 3 agents, 356k tokens, 22 findings held, 2 disproved, 17 more
Shorts corrected. Five of the 31 kept an old voice-only line (`say_es`); `studio.preflight` now names those before a render.

**Second search** (Dec 28 night; 6 small agents, 518k tokens; 19 ideas, each source re-opened, 4 kept). Measured first: the main chat
condenses itself at about 366k tokens and starts again at about 197k, 16 times on Dec 28, so more than half of every window is start-up
material (tool list about 62k, instructions, plugin lists, skills loaded earlier, summary). Done:
- `skillListingBudgetFraction` 0.003 and `workflowSizeGuideline` small in the parent folder's settings (tools/install_session_hooks.py;
  the repo's own settings file is not read there). Measure: the skill list was 28,592 characters and is 19,841 since the setting (-31%, read Dec 28 11 PM); agents per workflow, median start size.
- finished tasks are deleted from the chat's task list: 81 entries came back every few steps, now only the open ones.
- optional for the owner: unused plugins and connectors off (docs/OWNER-TODO.md).
Rejected on our own numbers: condensing earlier (the restart alone is 195k), shorter command output (a second call to read the rest costs
more), medium effort for status commands (they publish), a smaller window for the two directors (they start at 89k). Waiting: the
"small tool output" text for researchers, only after the fixed exam (its own source reports slightly lower research scores).

Same checks, same gates, same slots. Read the effect with `python -m studio.usage --days 7` each Sunday against Dec 21-27
(recounted), next to posts confirmed public and faults; other work in the week changes the total too.

## Dec 1 (afternoon): Week 2 lever started early (owner master directive, conservation mode at owner-reported 67% weekly use)
- Ops worker session `session_01CJRsWQGJvJCLhcnwhfBZM3` (Sonnet; baseline ~94k input tokens per request vs a much larger
  main-chat context) now runs: slot wake-ups (Dec 1 6:10 PM, Dec 2 12:40 / 6:10 / 7:10 PM), the Dec 1 3:10 PM Instagram
  carousel, daily footage intake (12:41 PM), tracker-promo results (4:41 PM, until Dec 10) and the Spanish director (10:23 AM).
- Same gates, same tools, same environment; only the executing session changed. Jobs: docs/OPS-JOBS.md; notes:
  content/learn/ops-alerts.jsonl (surfaced by studio.status in the 1:05 PM report). Affiliate mail stays in main (Gmail).
- Trial measures (Week 1 review, Dec 7): correct outcome per run (yes/no), missed/duplicate posts (must be 0), gate holds
  and their reasons, errors the main chat had to fix later, usage per run (studio.usage). Revert any job that regresses
  (re-create its trigger on the main session with the same job text from docs/OPS-JOBS.md; the Spanish director's full
  rules are in .claude/agents/vice-replay-es-director.md).
- The Spanish director on Sonnet is earlier than the Week 3 plan: compare its first 3 runs (Dec 2-4) with Nov 29-Dec 1
  (fact-check outcomes, gate pass/hold reasons, vice publish blockers) in the Dec 7 review; revert on any accuracy regression.
- **Paused the same afternoon (3:20 PM):** CLAUDE.md lets only the main chat post or push main, and widening that is the
  owner's decision. All jobs are back in the main chat; the owner is asked once in the daily report. The Week 2 plan
  (helpers on their own branches, main merges) remains the compliant way to cut usage without new permissions.

## Dec 29: is 6:00 PM the wrong hour for English? (asked the owner; nothing changed until they answer)
`studio.growth` now compares posting hours on map Shorts only: last 28 days, median views at 24 h: 870 at 8:00 AM (n=11) vs
235 at 6:00 PM (n=13); luck alone about 2%. Two weeks' test if the owner says yes: the second routine Short at 10:00 AM instead
of 6:00 PM (config/channel.json `auto_publish.slots` + the unpublished 6:00 PM bookings of those days, same order so map numbers
stay right). 10:00 AM is untested; why morning: Nov 22-24 and this table. Read with the same table after 14 days.
