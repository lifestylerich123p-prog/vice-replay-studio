# Scheduled jobs register (owner Phase 10 #5, audited Nov 26, 2026 9 PM ET)

One list of every scheduled job on the account, what it may do, and the rules it depends on. **When a rule changes
(slots, frequency, approvals, voices, budgets, long-form hold), update every job below that mentions it, in the same
session** (`list_triggers` → `update_trigger`), then update this file. Times are America/New_York; recurring jobs use
`CRON_TZ=America/New_York`, one-shots are stored in UTC (all dates below are EST, UTC-5; DST starts Mar 14, 2027).

**Canonical sources (don't restate numbers elsewhere, point here):**
- Publishing slots and caps: `config/channel.json` `auto_publish` (English 8:00 AM + 6:00 PM, max 2; Dec 31 - Jan 13 10:00 AM instead of 6:00 PM) and
  `auto_publish_es` (Spanish 12:30 PM + 7:00 PM, max 2). Owner Phase 10: slots are opportunities, not quotas.
- Long videos (owner Dec 8, decision longform-autonomy-dec8): `config/channel.json` `auto_publish_longform` (7:00 AM ET,
  max per week there); gate `studio/longform.py` (called by `studio.approvals evaluate --item main`); the long-form hold
  is superseded, so jobs that skipped a long video "while it is on hold" now skip it unless it passed this gate.
- Gate conditions: `studio/approvals.py`. Mix targets: `config/channel.json` `content_mix` (`studio.mix`).
- Money: `studio.credits` (verified balance) + `studio.everygen_claim` (claim before any paid call).

## Ops worker (owner Dec 1 night: permanent decision `ops-worker-authorized`)
Routine jobs run in the ops worker session `session_01CJRsWQGJvJCLhcnwhfBZM3` (cheaper model, same environment, same
standards) with short prompts naming a job in `docs/OPS-JOBS.md`; shared state is the studio repo (pull before, release to
push; `.gitattributes` union-merges the append-only logs). Notes go to `content/learn/ops-alerts.jsonl`, printed by
`studio.status` in the 1:05 PM report (the one daily report). Main chat keeps: the 1:05 PM report + affiliate mail
(Gmail is only here), and every job that pushes the website repo or hosts Instagram media (the worker's request for
website push access was refused, Dec 2), December-plan reviews, complex failures and strategy. The 5:13 AM helper stays on its own branch.

| Worker job | When (ET) | Trigger |
|---|---|---|
| es-director | daily 10:23 AM | trig_01PWrW7N5hSbyZFFaJZTce2Q |
| ~~map-v2-precheck~~ | ended Dec 6; trigger deleted Dec 7 (owner Week 2 directive; no code or test depended on it) | ~~trig_01ERzm86HQC58g8h1thMVQmC~~ |
| footage intake (part 1) | daily 12:41 PM | trig_018C3gcRw3ny2uouZwyB44wj |
| inventory (momentum check since Dec 7 + held Shorts + reserves; locintel paused in the worker) | daily 2:37 PM | trig_01WQ1ad6guJBVceAyxZxB5JB |
| nightly-prep (docs/NIGHTLY-PREP.md; + PC status/leads via patchwatch since Dec 23) | daily 2:04 AM from Dec 3 (main chat Dec 2 only, then it disables itself) | trig_01GQ4pqMSkMCZcU4dYicyuF1 |
| publish-run (docs/PUBLISH-RUN.md) | daily 3:45 AM from Dec 3 (main chat Dec 2 only, then it disables itself) | trig_019EgXm4Lqc6kaafDFWDdcax |
| map-v2-activate | Mon Dec 7 7:37 AM | MAIN chat (pushes the site repo): trig_013c169M5tkQBbdK6HqpEx3y |
| slot-check (docs/OPS-JOBS.md; since Dec 28; replaces the one-shot wake-ups booked every night and the separate 12:41 PM footage intake) | daily 8:10 AM, 10:10 (Dec 30 - Jan 14, for the 10:00 AM test; 6:10 PM again after it), 12:40 (+ footage), 4:10, 7:10, 9:10 PM ET | on the small ops session |
| tracker-promo checkpoints | exact 72 h / 7 d times (Dec 2, 3, 6, 7) | one-shots (fix for the 13.8 h-late 24 h checkpoint) |

## Recurring
| Job | When (ET) | Session | May do | Audit Nov 26 |
|---|---|---|---|---|
| site-uptime (GitHub Actions, no AI session) | planned every 15 min; GitHub really starts it 3-4 times a day (measured Dec 26-29), so `studio.slotcheck` checks the same pages in its fixed runs | GitHub runner | read-only checks of key EN/ES pages, map + progress pages, map scripts, sitemaps, robots (`python -m studio.monitor`); opens ONE `site-down` issue on failure (GitHub emails the owner), closes it on recovery | added Nov 30, first run passed |
| site-daily (GitHub Actions, no AI session) | daily 5:41 AM | GitHub runner | SSL days left, domain expiry (RDAP), sitemap/robots validity, broken internal links/images on every sitemap page, EN/ES pairs (`--mode daily`); ONE `site-check` issue | added Nov 30, first run: SSL 77 d, domain 352 d, 0 problems |
| site-sources (GitHub Actions, no AI session; Dec 23, GitHub scan: lychee) | Mon 4:17 AM EST (09:17 UTC) + by hand (repository owner only) | GitHub runner, no secrets: job `check` read-only token, job `report` issues-only | report-only: lychee v0.24.2 (lychee-action pinned by commit, v2.9.0) fetches every EXTERNAL source link on the built website pages (public site repo, read-only); never fetched: our own site, every affiliate/tracking host (incl. site/affiliates.json), YouTube, social sites, mailto. Broken (404/410/other 4xx, domain gone) and unreachable (5xx, connection, TLS) links per page keep ONE `site-sources` issue open (`tools/site_sources_issue.py` through studio.monitor's issue helper: one comment when the list changes), closed by a clean run; 401/403/429 and timeouts only in the run summary. Broken links never fail the run; a broken check (no output, 0 links, runner network down) turns it red and leaves the issue alone. Never edits the site | added Dec 23; local trial behind the sandbox proxy: 1,170 links (556 unique) on 351 pages, 791 OK, 0 broken, 31 × 403 (unverified), 338 connection failures on hosts the sandbox proxy blocks; the first GitHub run gives the real numbers |
| publish-fallback (GitHub Actions, no AI session; owner Dec 22 'Do what you think best', decision backup-publisher-dec22) | daily 5:50 AM EST (10:50 UTC) + retries 8:20 AM, 11:20 AM, 2:20 PM EST (13:20/16:20/19:20 UTC, Dec 23: upgrade scan CAL-2/GHA-2) + by hand. GitHub starts this repo's scheduled runs hours late and drops some (Dec 18-22: a 10:41 UTC cron started 4.9-9.3 h late; 0-1 scheduled starts a day in 10-13 UTC; site-uptime got ~9% of its slots), so the times are hopes, not promises: on the first outage day it covers the NEXT day's slots (Claude uploads 48 h ahead); after a dropped day it reliably saves only that day's 6 PM EN + 7 PM ES. `should-run` refuses any start before Claude's 05:30 ET deadline unless forced; later runs the same day are no-ops (lock history). Details: docs/OUTAGE-RESILIENCE-2026-12-20.md "Measured timing" | GitHub runner, protected `publishing` environment (YouTube keys as encrypted secrets, main only) | ONLY when Claude's 3:45 AM publish run left no `publish-run` line in ops-alerts.jsonl today (`python -m studio.fallback should-run`; also skips on the emergency stop or a held publish lock): `python -m studio.fallback run` = approvals verify --fix, tests if stale, reserve place for free slots in the horizon, machine fact re-check (every quote found or HELD), `studio.spend upload`, mapseries sync, one `publish-run-fallback` line (needs_owner), then `studio.release studio` | added Dec 22 |
| fallback-rehearsal (GitHub Actions, no AI session; Dec 23, upgrade scan GHA-1/FALLBACK-1) | Sun + Wed 9:40 AM EST (14:40 UTC, a minute no publish-fallback cron uses) + by hand | GitHub runner, NO environment, no secrets, read-only token | Repeats publish-fallback's publish-job setup (ffmpeg, Python, `pip install --require-hashes -r requirements-lock.txt`, model cache) and runs `python -m studio.rehearsal run`: renders + `studio.vice publish` QA on the next booked EN and ES Short, the full test suite WITH the models (`studio.approvals tests`, as the outage run does), `studio.fallback dryrun --days 4 --recheck` (reads only), then `studio.reserve restore` + QA of the first reserve per language (reserves.json put back as it was), minutes per step; then saves the model cache the publish job restores, only when every download is complete (`studio.rehearsal models-ready --fetch`). Never uploads, books, commits or pushes. Problems keep ONE issue labelled `backup-rehearsal` open (closed by the next clean run). After each Sunday run, Claude's side: `python -m studio.rehearsal import-access --run <run id>` writes content/learn/backup-access.json (which hosts GitHub's runner could read; informational backup-checkable signal in `studio.brief` and preflight advice, never a gate) | added Dec 23 |
| tests (GitHub Actions, no AI session) | every push to main, pull requests + by hand (not scheduled) | GitHub runner, read-only token, no secrets | `pytest` with the backup publisher's hash-locked package set, the website build + browser tests, and (Dec 23, upgrade scan round 2 TB-3) two `pytest-clockshift` jobs: the same suite with the clock shifted (+10 days) and (+40 days) ahead (tools/clockshift), so a date that would break a real run turns the commit red weeks early. Never publishes or pushes | clock-shift jobs added Dec 23 |
| backup-keycheck (GitHub Actions, no AI session; Dec 22, after owner step #26) | daily 10:17 AM EST (15:17 UTC) + by hand | GitHub runner: job `keys` in the protected `publishing` environment, job `report` without secrets | Can the backup publisher start? Repository variable PUBLISH_FALLBACK = on, and each YouTube key opens one of our channels with upload + playlist/comment permission (`python -m studio.keycheck`, 2 YouTube units a day, not in quota.json). Never publishes or pushes. Problems keep ONE issue labelled `backup-keys` open (closed by the next clean run) | added Dec 22 |
| trig_019pesiorLpAZ6Nkd8bExXDY nightly prep | daily 2:04 AM | main | patch watch (`studio.patchwatch`; + PC status/leads via patchwatch since Dec 23, decision pc-coverage-dec23: Rockstar's GTA VI buy block + Xbox Store cloud flags, report-only, docs/GTA6-PC-READINESS.md), fact re-checks + claim ledgers for the next 2 days' slots (both channels), applies the Nov 28 growth experiment variant (content/learn/experiments.json, one variable), comment replies; **no uploads** | OK |
| trig_01DpEa4hojQ9uFfxLbMLq7xF autonomous publishing | daily 3:45 AM | main | numbers the map series, re-renders stale videos, runs tests if code changed, uploads ONLY gate-approved Shorts (EN + ES) scheduled for their slot, title swap (Dec 22 fault audit: asks YouTube before any retry of a FAILED/UPLOADING record (`approvals reconcile`), holds a slot under 20 min away, and for slots from config `fact_reread_gate_from` (Dec 29) re-reads the quoted pages first: records only quotes found, never stamps a fact check) | OK (tonight's first real run; untouched) |
| trig_01AQ4TgsmpD4BDUjmTeJxe1n helper daily run | daily 5:13 AM | helper | research + 2 Shorts on branch `claude/daily-<date>`; never pushes main, posts or spends | OK |
| trig_013tmcD9vz8dUNRShCpwjMdk owner report | daily 1:05 PM | main | **Checklist: docs/DAILY-REPORT.md (since Dec 27 the task only points there; change steps in that file)** (Dec 26, owner decision windsor-one-account-dec26: step 6c, the daily TikTok pull, is PAUSED until the owner reconnects TikTok in Windsor; the free plan reads one account, Search Console; TikTok numbers = unavailable, never 0, not a failure) (Dec 23, owner decision howto-daily-dec23: `python -m studio.howto status` (each channel's How-To slot for the next 7 days: booked slug + gate state, gaps, How-To reserves vs the minimum of 7) and `python -m studio.howto learn --save` (published How-To Shorts at matched ages 24 h / 72 h / 7 d vs non-How-To Shorts of the same ages, by topic family, each language alone, n < 5 preliminary, never causal; content/learn/howto-learning.json), report-only; docs/HOWTO.md) (Dec 24: right after it `python -m studio.watchreadout --save` (published Shorts by sound plan silent / bed-on / sound-2, look and How-To length band at matched ages 24 h / 72 h / 7 d + retention.json % viewed / at 7 s / end kept (Spanish: averages only), fair pairs with STRADDLE flags, each language alone, n < 5 preliminary, never causal; offline, report-only; content/learn/watch-readout.json + .md; docs/EXPERIMENT-BACKLOG.md B3/B4) (Dec 23, decision approve-helpful-changes-dec23: Mondays + Thursdays `python -m studio.comment_insights` (~16 units) only when 3,000+ units are left; step 6b's Windsor searchconsole pull covers EVERY page, no page filter, lesson L-search-store-gaps: an uncovered page-day is unavailable, never 0) (Dec 21: `python -m studio.answers refresh` before the website rebuild, for the Ask Vice Replay pages; `python -m studio.fallback dryrun --days 7` once a week (Sundays) for outage days of cover, report-only) (Dec 6, owner: step 2b `python -m studio.affscan --live` across both complete channel inventories incl. hand uploads, `--fix` + one owner line only when a tagged Amazon affiliate link is found; original saved in affiliate_cleanup before the edit, only tagged lines removed, disclosures kept, ambiguous links listed for the owner and never deleted automatically) (Dec 23, GitHub scan: step 6c `python -m studio.reach fetch`, report-only YouTube reach impressions + click-through per video for EN + ES; it prints 'not available yet' until the owner enables the YouTube Reporting API and `python -m studio.reach setup` creates one job per channel, never a new scheduler; Mondays `python -m studio.audiosec audit-lock`, dependency advisories of both hash locks, report-only, studio.doctor warns when it is 8+ days old) (Dec 6, Impl 002.2: step 6b `python -m studio.guidelaunch --due`, buying-pages 7/14/30-day readouts only when one is due) verify published, calendar, learning, merge helper branch, TikTok files, comments, Instagram queue times, website (`studio.sitecheck --live` daily + after each publish, pins/guides/FAQ per verified Short, deal re-check), Mondays gear + monetization research (report-only), studio.growth + experiment results + GROWTH section, merges claude/scout-* branches, `studio.related` related-video checklist (NEW/CHANGED rows only), one owner message (Nov 29 website list: content pages vs /v/ redirects, indexed only if verified, pages with impressions, clicks, visitors/returning (Cloudflare), affiliate clicks/revenue, EN vs ES, best guides, improvements + results; Nov 28 owner list: published + upcoming, inventory per channel, growth/retention, website, affiliate, spending, verified balance, failures + recovery; lean runs) | OK |
| trig_01BDJUjM9FysWFCqmPJsfA4s momentum | **DISABLED Dec 7** (owner Week 2 directive) | fresh | folded into the 2:37 PM inventory job (docs/OPS-JOBS.md step 0); its message to the main chat could not be delivered | rollback below |
| trig_01T8agB7rbk9ewL6C1w314Zr comment replies | **DISABLED Dec 7** (owner Week 2 directive) | fresh | consolidated into the 2:04 AM nightly prep, which answers both channels (docs/NIGHTLY-PREP.md step 2); this run's push was refused | rollback below |
| trig_01MTxMGMgd8nF44C6VxmmFHZ breaking news | every 3 h, Nov 17-30 only | fresh | report-only | OK: owner Phase 10 lets it end Nov 30 |
| trig_01Ruh8nL2kasGH91G3capjhk weekly scout | Sun 11:37 AM | fresh | report-only: studio.growth, xplat, studio.competitors (+ owner's Nov 28 channel list, small outliers, Spanish searches, map-site features); saves to branch claude/scout-<date> and messages main (merged in the 1 PM report), never main/uploads | OK |
| trig_01XX9xXTp8xfb4i3yYUFP9uF website publish | when poked | main | site files only | **fixed**: removed "owner replies approve to upload" |

## Dated main-chat steps booked Dec 27 (decision full-autonomy-dec27)
| When (ET) | What |
|---|---|
| Tue Dec 29 9:12 AM | night 3 upload through the long-form gate (night 2: Sun Dec 27 9:12 AM) |
| Wed Dec 30 10:20 AM | DONE: store pages re-read (deals, PC, where-to-play; EN + ES); ps5pro title test read: inconclusive, title stays, the page got the normal look and a link from the storage guide |
| Mon Jan 4 7:15 PM | one website build after the holiday season: no gift menu link left; the Razer links STAY (contract re-checked Dec 30, gate open until Feb 3) |
| Fri Jan 8 10:20 AM | the three nights at 7 days; decide about one ordinary guide under longform-autonomy-dec8 (more nights need the owner) |
| Mon Jan 11 3:20 PM | beyond-gta6-2026-12: fix the English target once |
| Sat Jan 16 10:20 AM | beyond-gta6-2026-12: first verdict (14 Shorts per language at 7 days) + harm check |
| Fri Feb 5 10:25 AM | en-answer-drawing-2026-12: read the 11 pairs (`python -m studio.openread`) |

The 5:13 AM helper and the 12:41 PM footage intake run every day of the year since Dec 27; the Feb 1 switch-off task is disabled.
After night 3 (Thu Dec 31) the 7:00 AM long-video slot stays empty on purpose until the Jan 8 readout.

## One-shots (pending)
| Job | When (ET) | What | Audit |
|---|---|---|---|
| trig_01F4QYmcmFMh6pZsjZ2up6WC | Fri Nov 27 4:40 AM | cycle check 1: uploads (channel, private + publishAt, titles, duplicates) | OK (tonight's sequence) |
| trig_01PYhhZenEnvS8hLFyykoCiy | Fri Nov 27 6:30 AM | cycle check 2: helper branch, manifest, push | OK |
| trig_01HUshfFyT7iUWuEfeiGJzU3 | Fri Nov 27 8:20 AM | cycle check 3: first public Short, studio.cycle, OPERATIONAL only if all pass | OK |
| trig_01HwqcCiBWsmDf1GXvhrcedE, trig_01Y12eyikzuEkHbm1AWWABPi, trig_01DA4Zoif3McKksZLTW2MtMS, trig_01QBUiWPFjMkMCvh3SFkT61z, trig_01PxX9T56LpC14NtM5xAF7s1 | Fri Nov 27 9:40 AM-3:40 PM | comments via studio.comments + Instagram queue | OK (no affiliate links, never "pinned") |
| trig_01EFwJVu578x8XT6X5HTganb, trig_01PPq42LQyWEMHfkFPyW6vKE | Sat Nov 28 | comment + Reels | OK |
| trig_015mT45FFiKDa4AKJJT6FZdE | Sun Nov 29 4:01 PM | week-one carousel | **fixed**: hub video is on the long-form hold → skip quietly unless it's public |
| trig_01Rox7oBuHUUyMn5REqb1zpx | Mon Nov 30 2:10 PM | Paul Walker Reel | OK |
| trig_01YUGjSYwwnKbKpnPMopZdMC | Tue Dec 1 10:00 AM | ask about Pro mode | **fixed**: plan mode can't change the publishing schedule; content/plans.md updated (it named a deleted job and 3 Shorts/day) |
| trig_01EuQY1hN5ycSRvP1z1FHssQ | Tue Dec 1 3:10 PM | secrets map carousel | OK |
| trig_01KuHzVrZjbVMufPR3rmzKxM | Thu Dec 3 1:41 PM | Spanish one-week review | **fixed**: was going to set `spanish_youtube_paused_until` (pause); now report-only, can't pause |
| trig_01Bq6rDtaQNCaLLSFvH6orAF | Fri Dec 4 2:12 PM | long-form decision | **fixed**: Phase 10 #13 metrics (search impressions/views, CTR, watch time, retention, subs, referrals, costs, demand), whole-life data |
| trig_01DQVQWKrp4LFB2Xcye7HjAa | Sat Dec 5 1:46 PM | 8 AM slot review | **fixed**: compared 8 AM with slots that no longer exist; now 8 AM vs 6 PM, report-only |
| trig_017pWKfYD24hsjkuZvzKyHxE | Sun Dec 6 4:01 PM | Game Awards odds carousel | **fixed**: skip quietly while its long video is on hold |
| trig_01PvFza59EuBJ1Gsm74QXGYM | Tue Dec 8 10:00 AM | Game Awards prep | **fixed**: removed Viral Adam spend + owner-approval ask + 9:30 AM slot; predictions Short only as a gate-passing experiment in a real slot |
| trig_016dqSyTodgJDJEH5he8xubb | Tue Dec 8 10:40 AM | posting-frequency review | **fixed**: was going to edit code/CLAUDE.md for the old 3-a-day plan; now report-only (2 a day vs a 3rd slot, owner decides) |
| trig_01PHr6YJZgTwz5Knn3vo65N5 | Thu Dec 10 11:20 PM | Game Awards results night | **fixed**: posts only if every gate check passes (claims ledger, vice publish, tests, 2+ sources); free voices; Spanish only through its gate; stale quota assumption removed (uploads have their own API bucket) |
| "weekly consolidated report (Sun Dec 20)" (main chat) | Sun Dec 20 8:23 PM | owner Dec 14 weekly directive (decision weekly-growth-dec14): ONE report on publications, audience growth, website, affiliate results, reserves, reliability, next week's priorities; deterministic tools only, full copy private in Drive "Creator HQ" | OK (read-only apart from routine state + release) |

Checked for every job: posting frequency, manual-approval wording, Spanish pause, publishing policy (gate), budget
assumptions (no Everygen spend without a claim; Vice Replay zero-credit first), channel references, deprecated commands,
duplicates, timezone, current business objectives. Report-only jobs (Dec 3, Dec 5, Dec 8 frequency, momentum, scout,
breaking news) can never pause a channel or change frequency/slots.

## Aligned after the Nov 27 cycle was verified (8:35 AM ET)
CLAUDE.md, README.md, studio/quota.py (free slots read the gate config), .claude/commands/daily-video.md,
resources/shorts-tiktok-playbook.md, docs/vice-system.md and content/game-awards-2026.md now all point to the one
schedule in config/channel.json (EN 8:00 AM + 6:00 PM, Dec 31 - Jan 13 8:00 + 10:00 AM; ES 12:30 PM + 7:00 PM, max 2 a day each). The scheduler
(`studio.schedule place`) books new Shorts in free slots and never displaces a numbered map Short or a finished video.
Recurring jobs were renamed "Vice Replay · <time ET> <what it does>" (names only).

## Paused Fri Nov 27 - Mon Nov 30 (owner low on weekly usage: "until Sunday work on your own")
Breaking news (trig_01MTxMGMgd8nF44C6VxmmFHZ, ends Nov 30 anyway), momentum (trig_01BDJUjM9FysWFCqmPJsfA4s) and 9:13 PM
comment replies (trig_01T8agB7rbk9ewL6C1w314Zr) are off; the 2:04 AM run and the 1 PM report cover their work.
trig_01HQkXuqynQDcEhJPVHzDJKL (Mon Nov 30 12:50 PM ET) re-enables momentum + replies. Everything else runs as listed.
**Re-enabled Mon Nov 30 12:51 PM ET**: momentum (next run today 2:47 PM) and 9:13 PM comment replies (next run tonight). The replies
job's prompt now pushes replied.json only through `python -m studio.release studio` (owner Nov 29 push rule). Breaking news
stays off (its window ended Nov 30; owner Phase 10 #12).

## Nov 29 (owner: "Sunday morning operations and corrections")
- **3:45 AM upload = immediate obligations only**: `python -m studio.spend upload --budget-min 20` renders/evaluates/uploads
  Shorts with slots within 48 h; Shorts booked weeks out are skipped (their 2-day re-check isn't due, the gate would hold
  them). The budget stops between items, never mid-upload; running it again resumes, and the registries + duplicate guards
  mean a completed upload is never repeated. Each day's runs: `content/learn/spend-run.json` (uploaded / held / stopped
  before). Optional idle-time renders of later Shorts: `python -m studio.spend regen --budget-min N` (never uploads).
  Nov 29 incident: the run hit a 25-min command limit while re-rendering Dec 14-16 Shorts AFTER all 5 due uploads were
  done (recovered: nothing missed, nothing duplicated); fixed by the above.
- **YouTube's daily limit for new videos** (Jan 1, 2027): the Spanish channel was refused after 10 uploads in 24 h. A full channel
  only waits: `studio.spend upload` holds its remaining Shorts for the next run, goes on with the other channel, and the
  refusal never counts toward the two failures that pause a channel. Keep each channel's new uploads at 9 or fewer a day.
- **Evidence bases** (`studio/sources.py`): official / directly verified gameplay / corroborated reporting (2+ independent
  non-fan outlets) / fan interpretation / conflicting / unverified. Fan-only and conflicting material claims block
  whatever the wording; corroborated reporting needs natural attribution; a hedge is never a way past the gate.
- **First-hand tests** (Nov 29, `studio.sources.first_hand_problems`): evidence `type: "first-hand"` with a `test` record
  (platform, version, date, prerequisites, action, result, footage = a clip logged in rights/gameplay-clips.json as our
  capture, limitations). Only a complete record counts ("directly verified gameplay (first-hand test by Vice Replay)");
  someone else's gameplay video is "gameplay footage reviewed (not our own test)". Any "we tested it / lo probamos"
  wording without a complete record blocks the video (gate) and fails `studio.sitecheck` on the site; the only public
  wording is `tested_line()` ("Tested by Vice Replay on PS5 (version …, date): … Limits: …").
- **Cut claims everywhere** (Nov 29): a phrase in content/learn/cut-claims.json blocks an episode if it appears in its
  narration, cards, titles OR descriptions (the old "advanced tracker can't be removed" was still in two descriptions),
  and `studio.sitecheck` flags it on any built page.
- **Independence** (Nov 29): syndicators (msn, yahoo, aol, flipboard…) count once together; sister outlets (Future: PC
  Gamer/GamesRadar/TechRadar; Valnet: Game Rant/TheGamer/Screen Rant/CBR/DualShockers; Fandom: GameSpot) stay separate
  unless the ledger marks shared reporting (`same_reporting` / `copies`); the gate adds advice to check them. Source registry with access level per source: content/learn/research-sources.json "registry".
- **Knowledge index** (Nov 29): `python -m studio.knowledge` rebuilds content/learn/knowledge.md from the claim ledgers,
  map pins, researched topics and cut claims (vehicles / property / money / map / controls; CONFIRMED vs REPORTED vs
  CONFLICTING vs CUT kept apart). Nothing new is stored. Test records now also need the story chapter and the footage
  timestamp (m:ss).
- **Affiliate disclosure first** (Nov 29): every page with Amazon links gets "As an Amazon Associate I earn from
  qualifying purchases" (Spanish: "Como afiliado de Amazon…") BEFORE the first link (tools/site_guides.py
  `disclose_first`, gear boxes, home deals box); `studio.sitecheck` errors if it's missing and warns if it comes after.
- **Map extras** (Nov 29): each pin links our PUBLIC video about it (`site/pin-videos.json`, rebuilt by `studio.related`
  after a live YouTube privacy check; slugs in map-pins.json `videos`), "Save" favourites and one daily "Today's spot"
  (returning-visitor test; this browser only, no account, no tracking). After `studio.related` changes
  site/pin-videos.json, rebuild + publish the site so newly public videos get linked.
- **Topic readiness** (`topic_readiness`): READY needs an official page or 2+ independent non-fan sites; otherwise
  RESEARCH_REQUIRED, whatever the score (opportunities prints the potential score separately; oppscore uses the same rule).
- **Spanish screen check**: the youtube-es gate blocks English words on a Spanish Short's headlines/cards.

## Dec 7 job optimizations (owner Week 2 directive): rollback
Applied Dec 7 ~5:45 PM ET; nothing else changed (schedules, models, gates and the publishing slots are as before).
- **9:13 PM comment replies** `trig_01T8agB7rbk9ewL6C1w314Zr`: disabled, not deleted; its prompt is kept on the trigger.
  Comment answers on BOTH channels continue in the 2:04 AM nightly prep (step 2; it reported "Comments: 0 EN / 0 ES" on
  Dec 4-7). Rollback: `update_trigger trig_01T8agB7rbk9ewL6C1w314Zr enabled=true` (fresh session, 9:13 PM ET daily).
- **2:47 PM momentum check** `trig_01BDJUjM9FysWFCqmPJsfA4s`: disabled, not deleted; its prompt is kept on the trigger.
  Its check now runs as step 0 of the 2:37 PM inventory job (docs/OPS-JOBS.md). Rollback: `update_trigger
  trig_01BDJUjM9FysWFCqmPJsfA4s enabled=true` and delete step 0 from the inventory section.
- **Inventory trigger** `trig_01WQ1ad6guJBVceAyxZxB5JB`: renamed "Ops · daily 2:37 PM momentum + held Shorts + reserves";
  its prompt can only be edited from the worker's own conversation, and the worker was asked to add "step 0 momentum
  check first" to it. Old prompt (for rollback): `Run job "inventory" from docs/OPS-JOBS.md (held Shorts first, then
  reserves toward 3-7 per language, then python -m studio.locintel daily). One or two items per run, same gate
  standards; results to one line in content/learn/ops-alerts.jsonl.`
- **map-v2-precheck** `trig_01ERzm86HQC58g8h1thMVQmC`: deleted (its Dec 2-6 window ended; it would have fired again on
  Dec 6, 2027). Dependency check: no code, test, config or other trigger referenced it, only docs. Recreate (not
  expected): worker session, cron `CRON_TZ=America/New_York 17 11 6 12 *`, prompt `Run job "map-v2-precheck" from
  docs/OPS-JOBS.md (only on Dec 2-6, 2026; on any other date do nothing). ...`.
- **Monitoring**: the Dec 8 nightly prep must report comment counts for both channels; the Dec 8 2:37 PM inventory line
  must carry the momentum verdict; neither disabled trigger may fire. A main-chat check-in at 4:20 PM ET Dec 8 reads
  ops-alerts.jsonl + list_triggers and re-enables a disabled job at once if its work was not done.
