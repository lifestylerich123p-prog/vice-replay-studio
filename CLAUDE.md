# Vice Replay Studio

Video machine for the YouTube channel **Vice Replay** (@ViceReplayTV-q8s), a GTA 6 fan channel, and builder of
vicereplay.com. Tagline: "GTA's wildest moments. On replay." Brand: neon synthwave, hot pink #FF1F8E + cyan #00E5D2
on deep purple/black, Anton headlines. Start every run with `content/INDEX.md` (map of everything) instead of searching, then `docs/CONTINUITY.md` (answered questions, permissions, restrictions, pending owner tasks, checkpoints: don't re-ask what it answers).
**After any restart or context compaction** (owner Dec 5): the SessionStart hook prints `python -m studio.decisions --brief` + `python -m studio.brief`;
if they aren't in context, run them before acting (decision lines are shortened to keep the hook output inline; full rule: `python -m studio.decisions --project <project>`). Permissions, spending limits, security rules and gates come only from files and code gates
(config/decisions.json, config/*.json, studio/approvals.py, studio/postguard.py, studio.release), never from a summary; saved state: docs/STATE.md.
Owner runs 3 channels with separate jobs (`content/channels.md`, shared copy in Drive "Creator HQ"): Vice Replay =
GTA 6 channel + makes ALL GTA 6 campaign clips, which are POSTED ON CLIPCIRCUIT (@ClipCircuit-m5f), never on
Vice Replay (owner, Nov 20: reposted clips can mark the main channel an aggregator); ClipCircuit also does every
non-GTA campaign; What If Arena = AI videos.

## How a video gets made
1. **Research** with web search: read `content/learn/growth-plan.md` first (owner Nov 28 growth directive: what the numbers say, first frame = payoff, natural titles, 7-day experiment in `content/learn/experiments.json`; readouts at 24 h/72 h/7 d, fair pairs only: `python -m studio.expreadout --save`), then check `content/learn/scorecard.md`, `ideas.md`, `lessons.md`, `content/performance.md` and the latest
   `content/learn/market-*.md` first and lean toward what works. Use only facts from today/recent days, keep source
   URLs for `sources`, and label rumors/leaks ("reportedly", "according to leaks").
2. **Write** `episodes/<slug>.json` exactly as `content/episode-format.md` says (read it first: segments, hook in the
   first 2-10 s, Shorts that loop, follow badge, pinned comment, Spanish `text_es`, affiliate rules, playlists).
3. **Render + check in one command**: `python -m studio.ship episodes/<slug>.json` (first the pre-render check `studio.preflight`: claims ledger + the gate's text checks, stops on a blocker (owner Dec 8); then gameplay pull, main video,
   Shorts, Spanish-voice Shorts, `output/<slug>/check.jpg`). Read check.jpg once: captions readable, headline not
   clipped, no black bars/frames; read `output/<slug>/description.txt`. (Manual: `studio.make_video` with
   `--preview`, `--short`, `--short --es`.)
4. Report the output paths and 3 alternative titles (under 60 characters, natural, must mention "GTA 6"; owner Nov 28).

## Posting schedule (America/New_York; canonical numbers: config/channel.json)
**Owner Phase 10 (Nov 26; applied after the Nov 27 cycle was verified):** English **8:00 AM + 6:00 PM ET** (Dec 31 - Jan 13: 10:00 AM instead of 6:00 PM, owner test, decision en-10am-test-dec29), Spanish
**12:30 PM + 7:00 PM ET**, **max 2 routine automatic Shorts per channel per day**, only through the publishing gate
(`config/channel.json` `auto_publish` / `auto_publish_es`: change numbers there, don't restate them elsewhere). Slots are
opportunities, not quotas: never publish weak content to fill one. **Test week** Dec 30 - Jan 3 (owner Dec 29, decision test-week-dec29): up to 2 (from Jan 2: 5, owner Jan 1) extra Shorts a day per channel at `trial_week` times, only new kinds marked `"trial"`; views checker `python -m studio.trial`. **Daily How-To slot** (owner Dec 23, decision howto-daily-dec23,
permanent): each channel also has ONE dedicated How-To slot a day (`howto_slots` in config/channel.json) on top of the 2 routine slots: only
category "how-to" Shorts, every gate check, an empty slot rather than weak content; >= 7 How-To reserves per language
(`python -m studio.howto status|plan|fill|learn`, docs/HOWTO.md; the Dec 8 review saw no sign a 3rd Short adds views;
`studio.howto learn` compares routine Shorts before/after the How-To slot began and How-Tos vs other Shorts, matched ages). Pre-gate exceptions already booked may stay if they pass every check; one big verified event (Game Awards
results) may get a timely post through the same checks (docs/AUTOMATION.md). Upload early, scheduled (3:45 AM run).
Why: Nov 22-24 data put morning Shorts far ahead of afternoon/evening; Nov 26 map cards 46.6 views/h vs versus 4.0.
**What to make** (owner Nov 24-26 + Phase 10): map/location and how-to Shorts first; every day has at least one map
Short (`studio.doctor` warns); tier lists/quizzes only as experiments; no new generic news/fact/versus/headline Shorts
(parked ones in approved_queue.json `paused`); map/how-to titles START with the search phrase ("GTA 6 giant crab
location + password 🦀"); map Shorts are a numbered series per channel (`python -m studio.mapseries`: `number` before
rendering a new spot, `sync` after uploads; English playlist "GTA 6 Map: Where to Find It" pinned first on the channel
home); one-tap comment prompts ("Found it? Reply ✅ — or 😭"); follow-ups to a taking-off Short via
`studio.opportunities`, booked in FREE slots (never displace an approved, numbered Short); every map Short also goes to
the TikTok files. **Long videos** (owner Dec 8, decision longform-autonomy-dec8): produced autonomously as useful searchable
guides/tutorials (never compilations of Shorts); they publish automatically only through the long-form gate
(`python -m studio.longform check|review|status`, then `studio.approvals evaluate <ep> --item main --at "<date> 7:00 AM"`:
facts, licensing, QA, independent quality check on the exact file), 7:00 AM ET, never in a Shorts slot. Long videos on the game's own clock (`"renderer": "nightwalk"`, our own drawings, owner Dec 24 decision night-pilots-dec24, three tests): `python -m studio.nightwalk plan|shots|render episodes/<slug>.json`. Instagram: owner cap 4 posts/day. Reviews (all
report-only): Dec 3 Spanish week, Dec 5 slot test, Dec 8 frequency.

**Phase 3 (owner Nov 26, "Data-driven growth and autonomous optimization")**: both channels stay autonomous through
the gate. Mix targets live in config/channel.json `content_mix` (`studio.mix`; Phase 10, while there's no licensed
gameplay: 35% location / 25% numbered secrets / 20% map tutorials / 10% map-scale / 10% experiments; adjust from results,
never drop a format on one video, never invent discoveries to hit a share). Follow-ups only via
`studio.opportunities` (3x+ matched baseline, duplicate-checked, verified) and the map intelligence agent
(`.claude/agents/vice-replay-map-intelligence.md`, candidates in content/learn/map-candidates.json). Money:
`studio.credits` (verified balance or UNVERIFIED, never an estimate as fact). The 5 AM run saves through `studio.runsafe`
on its own branch; the main chat merges. Sensitive topics carry `claim_status` (confirmed / community-found / theory /
hypothetical / fiction). Details: docs/OPERATIONS.md "Phase 3 tools".

**Phase 6-7 (owner Nov 26)**: comments only via `python -m studio.comments post` (channel/public/duplicate/affiliate checks + read-back; never say "pinned"). Affiliate links only through `studio/affiliate.py` (`python -m studio.affiliate status|plan`): account confirmed by the owner, but each PROPERTY must be listed in Associates Central (vicereplay.com yes; YouTube EN/ES + Instagram unverified = no links there), relevant to the video/page, disclosure first, no typed prices, direct amazon.com links only. Website merchants: `site/affiliates.json` (Amazon ON; Razer/Impact ON since Dec 1 (owner verified the active contract and authorized conditional activation) ONLY on /gear/ + /es/equipo/ and only while `python -m studio.affiliate status` shows the Razer gate PASS, which switches it off automatically; never hand-build a tracking URL); earnings only from imported exports (`python -m studio.revenue report`). Every Short needs a `claims` ledger from Nov 30 (`python -m studio.sources`: direct vs search-summary, independence, hedged wording) and `hook_type`/`first_frame`. `python -m studio.cycle` is the one-table check of the autonomous cycle. Lacy campaign clips stay public until the pool pays out (content/campaigns/lacy-gta6.json). No subscriptions, credit purchases or paid ads.

**Nov 28 (owner: "next development phase", a profitable GTA 6 media business)**: research sources go in
`content/learn/research-sources.json` by tier (official / independent testing / secondary / speculation) with what we
actually read; never present secondary reporting as first-hand testing. `python -m studio.patchwatch` (2:04 AM run)
flags new GTA 6 patch headlines and the booked Shorts/guides to re-check. `python -m studio.schedule swap <a> <b> --lang
en|es --why "..."` repositions two unpublished, non-numbered, not-yet-approved items (time-sensitive or commercial
windows), logged in `content/learn/schedule-log.jsonl`. `studio.growth` shows per-channel patterns by category and
length at matched ages (each language on its own; n < 5 = preliminary). The 5 AM helper's daily item from
`docs/WEBSITE-ROADMAP.md` is suspended since Dec 6 (decision ops-focus-dec6). Gameplay clips: `rights/gameplay-clips.json` (source, owner, location, edition, date,
version, resolution, rights, which unpublished Shorts each clip upgrades); shot list `rights/gameplay-shot-list.md`.
Owner-only Search Console steps: `docs/SEARCH-CONSOLE-STEPS.md`. **Topic choice**: `python -m studio.oppscore` ranks unproduced topics per language (owner weights in config
`opportunity_weights`; missing data = n/a, never zero; duplicates flagged COVERED; verification/rights are gates):
research the top RESEARCH_REQUIRED topics, produce the top READY ones. Swaps need `--kind` + `--evidence` (max 2 per
language per 7 days, one move per item per week).
**Growth loop** (owner Nov 28: Research -> Score -> Verify -> Produce -> Publish -> Measure -> Learn): the 5 AM helper
and the Spanish director run `python -m studio.topicscan` (YouTube suggestions EN/ES + our comments + competitor-comment
questions -> `content/learn/topic-backlog.json`; spoilers, leaks, news and drug topics filtered; RECURRING = 2+ days or
sources) and move verified recurring questions into map-candidates.json; before producing a scored topic, run
`python -m studio.oppscore record <key> <slug> --lang en|es`; the 1 PM report runs `python -m studio.oppscore evaluate`
(per language, n >= 8 before any accuracy claim; weights change only on sustained evidence) and lists new recurring
questions. Topics flagged `explore` fill the ~10% experimental share.

## Rules for this channel
- **Footage**: everything in `media/` is used as backgrounds. Allowed: official Rockstar screenshots
  (`media/official/`, 184 incl. 37 Ultimate Edition shots of cars/shops/style, named by place/character/car, incl. vintage-* and `leonida-map-poster.jpg`, Rockstar's
  official map: use `magnify`/`zoom` for "where is X" Shorts), silent official clips (`media/trailer/launch-trailer-*`,
  `extended-look-*`: real gameplay from Rockstar's "An Extended Look", and `out-now-*`: 3 short clean shots from the
  Nov 19 "Out Now" video; its club/close-up/logo shots are excluded), and the owner's own gameplay (`media/gameplay/`, pulled from the Drive folder in
  `content/owner.md` by `python -m studio.gameplay`, not committed). Never other creators' videos, never a whole
  trailer, clip audio always dropped; narration adds real commentary. Pick `media` per segment by filename and rotate.
  Keep strip-club or sexualized images out (list of excluded shots in owner.md). New official media:
  rockstargames.com/VI/downloads, add only after viewing each. **Exact images first** (owner Nov 24): when a title or
  line names a car, place or character, use THAT official screenshot (`studio.cardphotos.exact`); Rockstar's pack was
  last updated Nov 4, 2026 and is all in media/official (Dec 21: + 6 cropped postcards from the Nov 18 Artwork pack and 3
  GTA VI site images, explicit use only: cardphotos `EXPLICIT_ONLY`; 6 shots with guns or a revealing pose never go in videos:
  `NOT_IN_VIDEO`); never other people's images. **Map spots** (owner Nov 24): `studio.mappins` pins numbered spots on Rockstar's
  official map by place name or the map's grid ("G7"): `pinned_map` for site pages/thumbnails, carousel `map` pages
  (studio/ig_cards.py), the `map` chart card in Shorts (zoom to a pin); pins live in `site/map-pins.json` (interactive map
  on /guides/gta-6-map-leonida-places/ + /es/guias/mapa-gta-6/; `tools/map_tiles.py`, `tools/map_pictures.py`); only
  labels printed on the map; locations from 2+ guides, disagreements stated.
- **Lettering cards + real pictures** (owner Nov 22-23: "lettering and more modern style", no trailer imaging; Nov 24
  after the views drop, "Approve everything for good of the channel"): Shorts, long videos and Reels are our lettering
  cards (charts, quote, list, tier, versus, quiz) with a strong statement hook, or the owner's gameplay. Since Nov 24
  every card plays on a real GTA 6 picture: an official screenshot from the vetted places/cars pool, exact-name match
  first (`studio/cardphotos.py`, config `card_photos`), slow zoom, darkened under the lettering; map spots use the
  official map (`studio/mappins.py`). Still NOT allowed: trailer CLIPS, bare screenshots without our cards, character
  close-ups, guns, revealing poses (`studio.vice publish` blocks non-card footage segments).
- **Videos that aren't about GTA 6** (owner Dec 24, decision brand-lanes-dec24): console and computer fixes with `"lane"` in the
  episode (`studio/lanes.py`; how: content/episode-format.md). Own drawings only, no GTA 6 in any public word. ONE a day per
  channel at its own time (`lane_slots` in config/channel.json, last of the day; `python -m studio.schedule place <slug> --lang
  en|es --kind lane`), no subscriber alert, not on Instagram; only one marked `"trial"` may use a test-week time until Jan 3; the GTA 6 slots, caps and reserves are untouched. Mods:
  content/mods-rules.md. The day
  GTA 6 comes to PC or goes online: `python -m studio.kits pc|online` (official facts only).
- **Owner gameplay first**: Shorts automatically use the newest gameplay highlights when they exist (`"keep_media":
  true` keeps a segment's own picture; `"use_gameplay": false` turns it off); at 30+ highlights `studio.tidy`
  retires most stock footage (keeps a core for site cards, thumbnails, character news).
- **No official GTA 6 music** (radio, trailer songs, score): Content ID. Game sound only from the owner's gameplay
  recorded with radio/music off. Audio is our generated synthwave theme + SFX (content/learn/audio-requirements.json);
  `"music": "none"` / `"sfx": false` only with a `music_reason` (e.g. owner gameplay carrying its own game sound). New
  Shorts carry `"sound": 2` + `"look": 2` (Dec 23 fun-to-watch upgrade, content/episode-format.md "Fun to watch"; not
  English map/location Shorts while en-route-card-2026-12 / en-named-next run).
- **Cheap**: free Kokoro voice (English `af_heart`, grade A, owner Nov 22; set in config/channel.json `voice`); no paid
  APIs unless the owner says so. **Spanish narration: the free local Piper voice** (since Nov 26; owner Nov 30:
  improve it, don't replace it). Existing Viral Adam lines (`audio_es`) may be reused; a NEW paid line needs the
  owner's explicit yes (decision `vice-replay-zero-spend`, config/decisions.json); Kokoro `em_alex` is the fallback.
- **Everygen: claim before you spend** (owner Nov 24, after two chats made the same voice twice: "that double
  spending can't happen again, so both chats must work together"): EVERY paid Everygen call (voice, image, video,
  find_clips) starts with `python -m studio.everygen_claim claim <job> --credits N --what "..." --balance-now B --episode <slug> --asset "..."
  --purpose production|experiment|research|development --justify "why not a free local tool" [--content "<exact text or
  prompt>" --model m]` (job e.g. `voice:<slug>:es`; Vice Replay has NO paid budget: any exception needs the owner's words
  in `--authorization`; identical assets are refused, redos capped at 1 per asset, `done` needs `--balance` and
  reconciles; buying credits/changing the plan is always blocked; policy in config/budgets.json `everygen_policy`;
  attribution of every past credit: content/learn/everygen-attribution.json). It claims the job on GitHub (branch `claude/everygen-ledger`, one winner even if two chats try at
  once) and refuses if the other chat holds it, already did it, or the voice already exists on any branch: then don't
  spend, use theirs. Afterwards `... done <job> --credits N --balance B`; `... list` shows every chat's claims. A hook
  in `.claude/settings.json` blocks paid Everygen calls without a fresh claim (active from each chat's next start).
  Handing a job to another chat = say so in a message and never make it yourself; a redo of a glitched line uses
  `--again "why"`.
- **Footage law** (details: `content/legal.md`): Rockstar's fan policy allows posting the owner's gameplay with real
  commentary; monetization is tolerated, not licensed. Never post isolated cutscenes, endings/big story moments,
  standalone in-game TV/comedy shows, or anything from leaked copies. YouTube ads: no graphic violence in the first
  7 seconds (make_video keeps openings calm automatically) and no violence/gore montages as the focus.
  **Licensing request to Take-Two SENT Nov 29, awaiting answer** (rights/licensing-requests.json; permission NOT granted;
  never send a duplicate): until a written answer is saved, no NEW commercial use of official screenshots, artwork or the
  Leonida map (no new affiliate pages, no affiliate links next to the map, no YPP application or paid/sponsored posts);
  existing content is reviewed case by case, not taken down (audit: content/legal.md).
- **Not official**: no Rockstar logos; descriptions keep the "not affiliated" line. No story spoilers in titles or
  thumbnails. Every video needs a real angle; no near-identical/mass-produced videos (demonetization).
- **Publishing = the automatic gate** (owner Nov 26, "Autonomous publishing authorization update", replacing per-video
  approval for the ENGLISH channel): a Short publishes automatically at its slot (times: config/channel.json, max 2 a day)
  ONLY when `studio/approvals.py` passes all 10 conditions (facts in 2+ sources re-checked within 2 days:
  `python -m studio.approvals factcheck`; `studio.vice publish` QA; 1080x1920 + audio; final title/description; no
  duplicate; map/location/tutorial or marked experiment; test suite passed on the current code; switch on; slot in the
  future). States RESEARCHED → VERIFIED → PRODUCED → RENDERED → QA_PASSED → AUTO_APPROVED → SCHEDULED → PUBLISHED;
  BLOCKED / NEEDS_REVIEW are held and reported. The approval is bound to the content fingerprint: any change = evaluate
  again. A failed upload is reconciled with YouTube before any retry; 2 failures in a row pause it
  (`python -m studio.approvals pause "why"` / `resume`). The 3:45 AM run does it (`python -m studio.spend upload`); the
  1 PM report verifies on YouTube before calling anything published (`python -m studio.approvals verify`). Spanish
  YouTube auto-publishes only through its own gate (`youtube-es`, see "Spanish channel"); TikTok (owner posts by hand) and Instagram keep their arrangements. Never
  bypass a check to make a slot; contact the owner for repeated failures, conflicting sources, spending, strategy
  changes, copyright/account issues. Uploads go to their own API bucket (1 unit, 100/day) since 2026, not 1,600 units. **Backup publisher** (owner Dec 22, decision backup-publisher-dec22): GitHub Actions `publish-fallback` (5:50 AM EST) runs the same chain (`python -m studio.fallback run`) ONLY when Claude's 3:45 AM run left no `publish-run` line today; machine fact re-check (every quote found, else HELD); keys in the protected `publishing` environment.
- **Pushing (owner Nov 29, public repos)**: push only with `python -m studio.release studio|site` (sync -> full tests -> studio.guard security scan of files + unpushed commits -> artifact checks -> push; any failure stops everything after it). Git hooks (`.githooks`, enabled at session start by tools/install_hooks.sh) block commits/pushes with credentials, personal emails, labelled account IDs, private files; exact private values live only in the private denylist outside git (~/.config/vice-replay/denylist.txt or VR_PRIVATE_DENYLIST_VALUES). Never put a real account number, offer ID or email in a test, not even hashed.
- **Several chats**: the main control chat AND the ops worker session (owner Dec 1 permanent decision
  `ops-worker-authorized`; jobs in docs/OPS-JOBS.md, one executor per job, same standards) post and push; other helper
  chats work on their own `claude/...` branch and never post. `git pull --rebase origin main` before every commit. Details and the
  duplicate-post guard (studio/postguard.py): `content/owner.md`.
- **Standing approvals** (details and dates in `content/owner.md`): breaking-news runs are REPORT-ONLY since Nov 26
  (news Shorts aren't in the 2-a-day map plan); comment auto-replies (`auto-replies.md`, `python -m studio.replies`); any
  time-limited approval written there. Nothing else is posted without asking.
- **Momentum** (`momentum.md`, daily): one follow-up Short with something new when a Short takes off; owner approves
  in the main chat. **Website**: daily guide (+ Spanish) via `site/` + `tools/site_guides.py`, published from the main
  chat (`/publish-site`); scheduled runs can't push, they hand files over with fire_trigger. **Keep the site current** (owner Nov 24: "monitor so this doesn't happen"): a line in `site/live.json` every day, deal prices re-checked every 3 days (`DEALS_CHECKED` in tools/site_guides.py), deal pages carry `expires`; `python -m studio.site_stale` must show 0 stale / 0 old (the site build and `studio.doctor` warn too). **Fact-checks reach the site** (owner Nov 28): when a fact-check cuts a claim from a video, add its key phrase to `content/learn/cut-claims.json`; `python -m studio.sitecheck` (daily in the 1 PM report) flags it anywhere on vicereplay.com until the page is fixed. **Search traffic**: every Sunday run `python -m studio.search_demand` (Google + Bing autocomplete vs our pages) and turn the top checkable GAPs into guides (2+ sources, no spoilers, no leaks). **YouTube searches that find us**
(`content/learn/search-terms.json`, refreshed by `studio.learn`): any phrase with 50+ views that no Short/guide answers
gets a "where/how" map Short + guide (Nov 24: 'gta 6 shoe store' alone brought ~4,000 views to a clip that never
said where the store is).
- **Instagram** (@vice.replaytv, owner approved Nov 19): every uploaded Short and about one carousel/image a day go
  out through `content/learn/reels_queue.json` (max 4 posts/day; campaign clips paused since Meta's Nov 19 ad flag);
  how: `.claude/commands/instagram.md`.
- **Spanish channel** ("Vice Replay en Español", UCWPnqYqYu9_CLsJ8Bk1MPgQ): since Nov 26 (owner: "Vice Replay en
  Español — Autonomous Growth Directive") its OWN autonomous GTA 6 channel for Spanish speakers, not a translated copy:
  director `.claude/agents/vice-replay-es-director.md`, plan + diagnosis `docs/ES-RECOVERY.md` (12 videos/40 views:
  wrong topics; secrets, easter eggs, "dónde está" and Miami/Latino angles instead), market
  `content/learn/market-es-<date>.md`, daily director run 10:23 AM ET. 2 Spanish Shorts a day max at 12:30 PM and
  7:00 PM ET (test slots), booked as `"es"` slots in approved_queue.json, published automatically ONLY through the gate
  on platform `youtube-es` (Spanish render + Spanish title, facts, QA, duplicates; `studio.youtube_es` refuses any token
  that isn't the Spanish channel). Free local Piper voice (`voice_es` piper:es_MX-claude-high; pronunciation dictionary content/learn/pronunciation-es.json, checked before every Spanish render with `python -m studio.pronounce_check <ep> --whisper`); Everygen Viral Adam only
  for proven winners with a claim. Winners-only rule OFF. Titles (owner Nov 28): natural Latin American Spanish search phrases that mention "GTA 6" ("Dónde vender carros robados en GTA 6"), no required CAPS word, max one hashtag; the old CAPS + emoji style is the experiment control (content/learn/experiments.json);
  registry `content/learn/uploads-es.json`.
- **TikTok**: the owner posts by hand; Shorts go to the "📱 Vice Replay: TikTok files" chat (see owner.md;
  `studio.ship --tiktok` pushes them to the `tiktok-files` branch).
- **Campaigns** (Whop/Content Rewards): only campaigns with `owner_approved: true` (set only when the owner approves
  in chat), only GTA 6 (any other campaign goes to ClipCircuit: add it to the Campaign inbox in content/channels.md), only footage from where the campaign says, every rule in `content/campaigns/<name>.json`
  (length, credit, hashtags, platforms), original audio, no Vice Replay music, `max_clips_per_day`. Tools:
  `studio/clip.py` (free) or Everygen (paid; spend credits only after a cost estimate and the owner's yes). Every
  delivery says: submit each clip within 30 minutes of posting. When the owner says they posted one, schedule a
  send_later reminder 20 minutes later, since reminders can arrive late ("Submit <clip> on the <campaign> page
  now: about 10 minutes left in the 30-minute window") and log it in `content/campaigns/tracker.md`.
- **Streamer/creator news** performs best: our voice, graphics and footage; never a streamer's footage (outside
  approved campaigns); only what reliable sources say they said or did.
- **Website traffic** (owner Nov 29, "Website traffic, audience conversion and revenue"; docs/TRAFFIC-2026-11-29.md): `python -m studio.webstats` (Cloudflare, read-only key as a network secret; ET days, today PARTIAL, sampling only from Cloudflare's sampleInterval; visits are arrivals, never people; unique/returning visitors unavailable), `python -m studio.webcampaigns` (every new website link placement gets `place <path> --at ... --where ...`; 24 h/72 h/7 d clicks), `python -m studio.funnel` (visits -> buying guides -> Amazon clicks/ordered/shipped/earnings; ordered is never earnings). Promotion links use the counted paths from `python -m studio.sitelinks campaigns` (`/v/<topic>-<platform>/`, `/v/test-*` for owner checks, typed `/map` `/mapa` `/track` `/progreso` for spoken/on-screen mentions); never a website mention in every Short. Long tutorials filmed from the site: `python -m studio.walkthrough` (desktop + phone segments; owner posts them; thumbnail `studio.tutorial_thumb`). Instagram Story: `python -m studio.igstory` (owner adds the link sticker in the app, the API can't; `/v/tracker-igs/`, apart from bio `/v/ig/`). Business scorecard: `python -m studio.outcomes`. Open map data = leads only (`studio.opendata`, docs/OPENDATA-2026-11-29.md). Analytics Engine: evaluated, not deployed (docs/ANALYTICS-ENGINE-EVALUATION.md).
- **One source policy** (owner Dec 2 + clarification): content/learn/source-policy.json is the single authority for which sources count (code: studio.sources; gates, nightly prep, research and directors all use it). Evidence is judged per claim, never by website category; hedged wording never makes unsupported content publishable. Never restate it elsewhere.
- **Source access + evidence reuse** (owner Dec 2, lesson L-source-access-assumed; both workers): before calling a site inaccessible run `python -m studio.sourcecheck access <host>` (research-access.json lists readable hosts); look up verified claims with `python -m studio.sources lookup <words>` before researching again; full policy incl. the calendar-full work order: docs/OPS-JOBS.md "Shared policy (EN + ES directors)".
- **Lessons** (owner Nov 29, "continuous learning"): before research, scripting, editing, scheduling, publishing, website or promotion work run `python -m studio.lessons brief <area>` and follow it. Every significant failure or failed experiment goes into `content/learn/lessons.json` (`python -m studio.lessons add ...`: what happened, expected, evidence, root cause confirmed/suspected, correction, the test/code/gate/process that prevents it, how it's measured); the same problem again = `python -m studio.lessons repeat <id> --evidence ...` (reopens it until the prevention is strengthened). tests/test_lessons.py fails if a lesson's check disappears; `python -m studio.lessons` = learning metrics. One underperforming video never proves a format fails. Analytics: platforms open new links automatically (`python -m studio.webquality`): report likely-human next to raw, never raw clicks as people.
- **Learning**: `python -m studio.learn` (our numbers + hottest GTA 6 videos; YouTube API key in the environment);
  lessons in `content/learn/lessons.md`. `/stats` logs Studio screenshots into `content/performance.md`.
  `python -m studio.flops` = 48 h flop review (Shorts under 50 views: main chat sets them private, never deletes).
  `python -m studio.comment_insights` (owner Nov 26 "learn from comments"): themes + questions from the top comments
  on the hottest GTA 6 videos and ours (content/learn/comment-insights-<date>.md; Mon + Thu in the 1 PM checklist).
- **Quota = posting + replies** (owner, Nov 22 night: "every posting credit must be used posting or answering
  comments"): no subtitle files on Shorts (`shorts_subtitles` in config/channel.json), keep reads lean. Nightly: 2:04 AM
  ET fact re-checks + comment answers on both channels (`studio.replies list` / `list --es`); 3:45 AM ET
  `python -m studio.spend upload` puts gate-approved Shorts from `content/learn/approved_queue.json` up early, scheduled
  for their slots. Every scheduled job is listed in docs/AUTOMATION.md. Book each new Short in approved_queue.json first, then evaluate it at that slot.
- **Status**: `python -m studio.status` = one screen (health, YouTube schedule + views, free slots + quota, Instagram
  posted/next, campaigns + clip views); use it for "how are we doing?". `python -m studio.quota`: YouTube units left
  today (learned limit, resets 3 AM ET) and free posting slots for 3 days (the gate's slots from config/channel.json).
- **Website monitoring** (owner Nov 30): GitHub Actions run `python -m studio.monitor` every 15 min on paper, 3-4 times a day in practice (uptime; `studio.slotcheck` checks the same pages in its fixed runs) and daily (SSL, domain, links, sitemaps, EN/ES pairs), opening ONE GitHub issue (`site-down` / `site-check`) on failure and closing it on recovery; the 1 PM report reads open issues + content/learn/monitor.json. YouTube Studio-only steps: `python -m studio.owner_actions`; channel permissions: `python -m studio.ytcaps`; thumbnails only via `python -m studio.thumbnail_ops`.
- **Health**: `python -m studio.doctor` (free) checks the YouTube connection (no 7-day expiry since the Google app was
  published Nov 22), missing pinned
  comments (`--fix` posts approved ones), the website and disk. After reconnecting YouTube, write today's date to
  `content/learn/youtube_connected.txt`.
- **Fewer credits, better work** (owner Dec 28, decision fewer-credits-dec28; measured: docs/DECEMBER-PLAN.md): one command
  over many (`studio.slotcheck` after slots, `studio.dailyrun` for the report); subagents only with a specific deliverable,
  smallest fitting type (`vr-checker` read-only checks, `vr-researcher` web research; a default agent starts with 86k tokens),
  few, told how many calls they may use; saved runs `vr-review` / `vr-facts` and when a reviewer is worth it: docs/OPS-JOBS.md
  "Agent runs"; long outputs go to a file, only the needed lines into the chat. No check is dropped.
- **Lean runs**: `python -m studio.radar` (free) first in breaking-news runs (QUIET = stop). Don't re-read big files
  or re-render without a reason. End every run that changed anything with `python -m studio.tidy`. New files go where
  the README's table says; finished one-off files go to `content/archive/`.

## System upgrades (Nov 20; details in docs/vice-system.md)
- `python -m studio.vice <audit|discover|scan|publish|...>`: rights gate (default deny, `rights/registry.json`), QC
  (black/frozen frames, loudness, captions vs speech, repost fingerprints, facts), channel/token check, 14-day plan
  (`content/vice-calendar.json`). **Run `studio.vice publish episodes/<slug>.json` before any upload; it must show no
  blockers.** Owner rule: check all facts right before posting.
- New formats/effects (details, ranking, magnifier, callouts, zoom, freeze, shots) are in `content/episode-format.md`.
- Shared Channel Map (all chats): https://docs.google.com/document/d/1t4jj7h1Pnodnys_SAeS7V5xLIVY0Ryls7g23E1mquJs
  edited in place (Google Docs connector). Everygen: 981 top-up credits expire Feb 17; 500 plan credits reset monthly
  (next Dec 12); split What If Arena ~690 / ClipCircuit ~150 / Vice Replay ~150; log every spend there.

## Reference pack
Before writing an episode, read `resources/shorts-tiktok-playbook.md` and `resources/hooks-and-titles.md`.
When no topic is planned, pick an angle from `resources/topic-bank.md` and research it fresh.
The channel rules in this file win over anything in `resources/`.
