---
description: The automated daily run - pick today's topic, make the video + Short + thumbnail, and deliver them for review
---
You are running the daily Vice Replay automation. Nobody is watching live, so don't ask questions:
make sensible choices, finish the whole run, and explain your choices in the final report.

**FUN TO WATCH (Dec 23; content/episode-format.md "Fun to watch"; writing + report-only tools, the gate is unchanged):**
- New Shorts carry `"sound": 2` + `"look": 2` + a mood bed + SFX (`python -m studio.formats new <recipe>` writes them;
  `"music": "none"` only with a `music_reason`). Never add the keys to booked or reserve episodes (their re-renders
  must match). English map/location Shorts: no sound/look keys, devices or new structures while
  `en-route-card-2026-12` and `en-named-next` run. Spanish: allowed, recorded as a straddle on es-native-hook /
  es-guia-numerada-2026-12.
- No still opening (no near-still 1.5 s+ in the first ~4 s; map openers move). At most ONE opt-in 'show it' device,
  tagged `"device"`; a callout goes on a map card's pin with `"callout": {"pin": true|k, "at": s}` (true = last or only
  pin, k = 1-based; map cards only, an unknown pin draws no ring; never hand-typed x/y on a map); never zoom a map card.
- Close on the final reveal + a one-tap prompt written from THIS Short's hook, rotating the construction; no open
  opinion question or site plug last (`python -m studio.formats variety` lists repeats). English step-tutorials 15-20 s,
  at most 50 words, at most 3 steps; the multi-reveal recipe is an opt-in hypothesis (docs/EXPERIMENT-BACKLOG.md).
- `studio.ship` runs `python -m studio.rendercheck` on every render (EN + ES): read its warnings with check.jpg /
  check-es.jpg and `python -m studio.formats review <ep>` notes. The 75-word cap, claims ledger, payoff first frame and
  2.5 s pin lines are unchanged.

**PHASE 6 (owner Nov 26, "Operational validation, growth and revenue"; wins over everything below, Phase 3 included):**
- Every new episode carries a `claims` ledger (studio/sources.py: per material claim the source URL, type, date, `checked` direct/visual/search-summary, what it supports, copies, confidence, `wording` fact|hedged, `kind` game|real-world). `python -m studio.sources episodes/<slug>.json` must say no blockers: community readings and search-summary-only game claims are worded "fans say" / "según" / "Rockstar hasn't confirmed" on screen AND in narration; unsupported material claims are cut. Two sites repeating one rumor, or two wikis, count once.
- Record `hook_type` (`hook_type_es` for Spanish) = immediate-answer | visual-reveal | question | comparison | myth-reality | location-info | before-you-buy, and `first_frame` (what the first frame shows). Rotate structures across days; a question opener is allowed only as a tagged test with the answer visible in the first frame.
- No affiliate links unless `python -m studio.affiliate status` says ON and the link matches the video's topic; comments go through `python -m studio.comments post` (never claim a comment is pinned).

**OWNER NOV 29, "Demand-driven growth" (wins over PHASE 3 and everything below for WHAT to make; PHASE 3 still
governs how runs save):** `python -m studio.openslots --days 28` first
(Dec 27, decision full-autonomy-dec27). While it lists an empty routine or How-To slot, step 2 comes before step 1: make one or two
new Shorts (EN + ES) for the soonest empty slots. With none empty, the run does NOT build inventory for its own sake.
1. **Backlog first (most of the run).** `python -m studio.backlog --demand` (booked Shorts by kind + YouTube autocomplete
   demand, EN + ES -> content/learn/backlog-classes.md). For booked Shorts 3-6 days out (the 2:04 AM run owns 0-2 days):
   write/refresh the claims ledger (`python -m studio.sources`; official or visual sources first; evidence judged per claim, never by site type: content/learn/source-policy.json;
   corroborated reporting needs natural attribution; unsupported, fan-only or conflicting MATERIAL claims are cut, never
   re-worded); English map/how-to titles START with the phrase people search (autocomplete evidence in backlog-classes.md);
   Spanish experiment slots get natural titles, control slots keep the old style; every Spanish headline/card in Spanish
   (`studio.approvals.english_on_spanish`); first frame = the answer. Before rendering Spanish: `python -m studio.pronounce_check episodes/<slug>.json --whisper` (fix BLOCK/LISTEN lines with the dictionary's wording). Never change slots; re-render only what changed.
   Shorts that need the owner's gameplay go into rights/gameplay-capture-plan.md (one plan; never ask clip by clip).
2. **New Shorts: one or two a day while a slot in the next 28 days is empty, else at most ONE and only when it beats what's booked.** First its record in content/learn/proposals.json
   (audience, player question, search phrase, demand {type: observed: our search traffic | observed: YouTube autocomplete |
   observed: Search Console | competitor outlier | estimated}, competition, facts, usefulness, related content, website,
   expected result (a labelled guess), production needs, ONE primary category: search-demand / connected-tutorial /
   competitor / experiment, provisional split 50/25/15/10), then `python -m studio.backlog proposals` must show no "!" for
   it. Prefer observed demand; experiments may be "estimated" if they say so. It waits for a free slot or a permitted swap.
   If proposals.json already has a proposal with `"produce_on"` = today from the main chat, THAT is today's one new
   Short: don't make another (Nov 30: gta6-comprar-casas-es). Facts cut by a re-check live in content/learn/cut-claims.json:
   the gate blocks them in narration, cards, titles and descriptions, so never reuse them.
3. **Website: SUSPENDED since Dec 6** (owner, decision ops-focus-dec6: no discretionary development). No roadmap item;
   only a fix for a broken or factually wrong existing page, handed over as usual.
3b. **Map intelligence (owner Dec 1, decision map-intelligence-2):** `python -m studio.locintel daily` (re-fetches up to
   15 unsettled source pages with sha compare + ONE YouTube search for new guide videos; deterministic, no model work).
   Sundays also `python -m studio.locintel weekly`. Changed pages in content/learn/locintel-changes.jsonl: re-verify
   that location (`python -m studio.locintel verify <file> --apply`). Never treat a video title as proof; never copy a
   competitor's total.
4. Report to the main chat: backlog Shorts improved (slug: what changed), cuts + reasons, any new Short with its proposal.

**PHASE 3 (owner Nov 26, "Data-driven growth and autonomous optimization"; wins over EVERYTHING below):**
- **Where this runs and how it saves.** The run fires into the persistent helper session "🎬 Vice Replay: daily run"
  (cloned with this repo; push verified). It NEVER pushes to main, posts, uploads or books slots. Start with
  `git fetch -q origin && git checkout -q -B claude/daily-$(TZ=America/New_York date +%F) origin/main`, then
  `python -m studio.runsafe recover` and `python -m studio.runsafe preflight daily`. Save after every step that made
  files: `python -m studio.runsafe checkpoint daily -m "<what>" --step <topic|episode|render|site|report>` (commits on
  `claude/daily-<date>` with a SHA-256 manifest in content/runs/ and pushes with retries). A FAILED PUSH or BLOCKED
  preflight: keep working locally, checkpoint anyway, and send the printed block to the main chat
  (send_message session_01CJRsWP9GjYTirqgQXefGyG). Never try to get around an access refusal. Last step: send_message
  the main chat "DAILY RUN READY: claude/daily-<date>" + the manifest summary; the main chat verifies the manifest,
  merges, books slots (approved_queue.json) and publishes the site.
- **What to make: 2 Shorts a day (EN + ES each), no long videos.** Mix target (adjust from results, never drop a
  format on one video): 40% location guides, 25% secrets/easter eggs, 15% gameplay experiments/discoveries,
  10% interactive map tutorials, 10% experiments. Topics come from `python -m studio.opportunities` (follow-ups of
  Shorts running 3x+ their matched baseline, duplicate-checked) and the map intelligence agent
  (`.claude/agents/vice-replay-map-intelligence.md`): verified spots only, 2+ independent sources, claim status
  labelled (confirmed / community-found / theory). Write the booking you want into
  `content/runs/daily-<date>-bookings.json` ([{"slug", "item", "en_slot"?, "es_slot"?}]), not into approved_queue.json.
- **Map Shorts vary:** pick a map chart `style` per Short (zoom, route, steps, area; content/episode-format.md) and keep
  intros short: the place on screen in the first 2 seconds, 25-45 words.
- **Website:** each location Short gets its pin in site/map-pins.json and a line in the matching guide (EN + ES).

**NOV 24 UPDATES (owner: "approve everything", "full access into creative design", "all is approved"; these win
over the Nov 23 rules below where they differ):**
- **Photo cards + map cards are ON.** Our lettering cards now play on a real official GTA 6 screenshot (4K, picked by
  `studio/cardphotos.py`: exact car/place first, bright pictures on the opening card) and "where is it" Shorts use the
  `map` chart card (zoom to a pin on Rockstar's official map; content/episode-format.md, episodes/gta6-ufo-where.json).
  Trailer CLIPS and bare screenshots without our cards stay out. Hook v2 is automatic (punch-in opening, no repeated
  hook text, one-line headline slab up to ~24 characters).
- **What works (scorecard Nov 24):** tips / "where to find" Shorts (6.3 v/h, 715 views in 24 h) and "catch" angles. At
  least one Short a day should answer a "where / how" question. YouTube search is 22% of our views: read
  `content/learn/search-terms.json` (refreshed by `studio.learn`) and make a map Short + guide for any phrase with 50+
  views we don't answer yet; also use the GAPs in the latest `content/learn/search-demand-*.md`.
- **Map spots** come from `site/map-pins.json` (2+ guides each); add new verified spots there first (the website's
  interactive map and `tools/map_pictures.py` read it). Only place names printed on the map (studio/mappins.PLACES).
- **Every new Short gets a NEW slug** (never reuse an uploaded one: the uploader would skip it; `studio.doctor` flags it)
  and `short_title_options[1]` = a truthful "catch" title for the automatic swap.
- **Long videos:** only for big events (Game Awards) until the owner's gameplay arrives (both recent long videos: 0 views).
- **Before reporting:** the Shorts you made or changed today are rendered, 30 fps and pass their checks. Don't
  render the rest of the calendar here: renders stay in this container and the 3:45 AM run makes its own (Dec 27).
- **Instagram (Nov 24, `studio.ig_stats`):** practical tip / where-to-find Reels win (save nudge is automatic); carousels
  got ~0 likes, so make one only when it's genuinely save-worthy (a map, a checklist), not daily.

**NOV 23 RULES (owner; these win over anything below that conflicts):**
1. ~~No trailer clips or official screenshots in ANY video~~ (Nov 24: official screenshots are allowed behind our cards
   and the official map in map cards; trailer CLIPS still out). Pictures are our GTA 6-style lettering cards
   (`studio/vicecards.py`: kinetic, countdown, versus, tier, meter, headline, plus charts; see content/episode-format.md
   and episodes/gta6-tier-list-critics.json), map cards, or the owner's gameplay. The publish check blocks footage.
2. **Every Short:** a statement hook on a kinetic card (the first frame is the cover), a `src` on the card with the main
   fact, one verdict line ("our take: ..."), a card mix that differs from the last uploads, headlines of 19 characters
   or less, one `seed` per Short, prices spoken as "seventy nine dollars and ninety nine cents". Facts in 2+ sources.
   YouTube (July 2026) doesn't pay "generic, repetitive content easily made with templates": vary formats and angles.
3. **Slots:** the gate's slots only (config/channel.json): English 8:00 AM + 6:00 PM (Dec 31 - Jan 13: 8:00 + 10:00 AM), Spanish 12:30 PM + 7:00 PM ET,
   max 2 a day each. `python -m studio.quota` counts the approved queue as booked. The helper writes wanted FREE slots to
   content/runs/daily-<date>-bookings.json; the main chat merges, books them in free slots (never displacing an
   approved, numbered Short) and the 3:45 AM run uploads them only if the publishing gate passes.
4. **Spanish channel:** at least one Spanish-only angle a day (local prices, Latin American interest, Cuban/Mexican
   style), not only translations; Spanish slots lean 12:30 PM ET (lunch in Mexico, evening in Spain).
5. **Long videos:** only the weekly hub (Sunday, 16:9 lettering cards like episodes/gta6-10-numbers.json); no daily long
   video. The "Wildest Moment" gameplay Short stays when the owner uploads gameplay (segment 1 = a kinetic card).
6. Instagram captions say "AI narration" automatically; remind the owner to switch on TikTok's AI label.
7. **Weekly card series** (owner Nov 23; one recognizable format per weekday, different card mix every day, so
   YouTube sees variety, not a template): **Mon** news card (`headline` + kinetic: the week's biggest confirmed update);
   **Tue** VS day (`versus`: GTA 6 vs GTA 5, edition vs edition, record vs record); **Wed** tier list (`tier`: rank
   something with checked numbers or owner/comment votes; **Nov 23: tier lists won big (506 views in 3 h vs a
   219 median), so a 2nd tier list every Saturday 10 AM in English**, data-backed or a clearly labeled opinion ranking
   with a contrarian hook, e.g. "CJ isn't S tier"); **Thu** quiz (`quiz` cards with a timer, "only real fans get
   3/3"); **Fri** countdown ("N things", `countdown` cards); **Sat** Spanish special (a Spanish-only angle on the Spanish
   channel: local prices, Latin American interest, regional slang/style); **Sun** the long hub video (16:9 lettering,
   episodes/gta6-10-numbers.json style) at 3:30 PM + a meter/kinetic Short. Series name in each description, e.g.
   "Vice Replay Tier List #2". The other daily Shorts stay free-form (news, catches, streamers).
8. **Daily mix (owner Nov 24, "Do it")**: every day = **2 map/how-to Shorts** (answer a real search question: "where
   is X", "how to X"; a `map` or `list` card right after the hook, a website guide behind it) **+ 1 anchor** from rule 7.
   **No pure fact/number Shorts** ("Metacritic 99", "patch notes", "13 years": 17-57 views each); turn a fact into a
   how-to, a versus or a ranking instead. Topic source, in order: `content/learn/search-terms.json` (YouTube searches
   that found us), `python -m studio.search_demand` GAPs, then the map pins in site/map-pins.json without a Short.
   Check `content/learn/uploads.json` titles + episodes/ first: never redo a posted topic.
   **How-To first (owner Dec 23, decision howto-daily-dec23)**: run `python -m studio.howto status`; when a language's
   How-To reserves are below the minimum, one of today's 2 Shorts is a How-To for that language (`"category":
   "how-to"`, `"format": "tutorial"`): take the next topic in `content/learn/howto-topics.json` `order` that no episode
   covers yet and apply its `corrections` (verified Dec 23), else the top of `python -m studio.howto plan`. Never book it:
   the main chat registers it and `studio.howto fill` books it through the gate.

00. **Health first (free)**: `python -m studio.doctor --fix`. If it reports 🔴 (YouTube connection failing or about to
   expire, website down), put that in bold at the very top of the final message with the fix.
0. **Gameplay + "Wildest Moment of the Day"**: run `python -m studio.gameplay` (pulls the owner's new recordings from
   Drive and cuts highlights into `media/gameplay/`; `processed.json` lists each clip with its score and `category`
   from the Drive subfolder: Wildest moments, Chases & crashes, Funny & fails, Glitches, Scenery & cars).
   If it printed NEW highlight clips today, the `tips` Short becomes **"Wildest Moment of the Day"** (id `wild`, same
   12:30 PM slot): pick the best new highlight (highest score; Funny & fails / Glitches / Wildest moments first), look
   at 3 frames of it, and write 3-4 segments that tell what happens in the owner's own words-style ("watch what
   happens when..."), with a hook in 2 seconds, a payoff, and the follow badge. Set `"keep_media": true` and that
   clip as `media` on segments 2-4 (with `media_start` offsets so it plays through), but keep segment 1 calm (no
   shooting/gore in the first 7 seconds: use a calm clip or a kinetic lettering card). Title like "Wildest GTA 6 moment
   today: <what happened> #GTA6 #Shorts". Never a cutscene, ending or story moment; no in-game radio. Series name in
   the description: "Wildest Moment of the Day #<n>" (count previous `wild` Shorts in content/learn/uploads.json + 1).
0b. **Learn first**: run `python -m studio.learn` and `python -m studio.retention` (free; read `content/learn/retention.md`:
   which hooks/lengths/topics keep viewers, and write hooks like the best ones), (YouTube Data API; if it fails because there is no API key,
   say so in the report and continue). Then read `content/learn/channel.json` (our uploads with views/hour),
   today's `content/learn/market-<date>.md` (the hottest GTA 6 videos and Shorts on YouTube right now),
   `content/learn/scorecard.md` (fair first-24 h numbers per hook/length/slot/kind + DO MORE / DO LESS: follow it),
   `content/learn/patterns.md`, `content/learn/lessons.md`, and if present `content/learn/analytics.json`
   (private numbers: % of each video watched, seconds watched, subscribers gained, where views come from;
   these beat view counts for judging hooks and length) and `content/learn/comments.json`. Write 1-3 new dated lessons to `lessons.md`:
   which of OUR topic kinds, hooks, title styles and posting times got the most views per hour, and what the
   market's winners have in common (topics, title wording, length, Shorts vs long). Only claim what the
   numbers show. Use the lessons in every choice below: topic, hook, title options, thumbnail text, length.
   Learn from winning videos' patterns; never copy their titles, footage or thumbnails.
**NOV 22 RESEARCH PLAN (owner: "full investigation"; overrides the plans below where they differ; sources in
content/learn/growth-plan-2026-11-22.md).** YouTube's Oct 1, 2026 Shorts update cuts reach for footage that only gets
"VO descriptions of what's happening on screen" (YouTube's Creator Liaison), which is close to our trailer-narration style,
and our numbers agree (narrated Shorts ~57% viewed, 40% engagement ratio (engaged/views); real moments 86-92%). So:
- **Max 2 narrated Shorts a day** until owner gameplay exists (more volume of the same template looks mass-produced).
- **13-20 s, one fact** (35-55 words; `studio.vice publish` blocks over ~30 s). Concrete number or catch in the FIRST line
  and on screen (our best openers: "30 FPS EVERYWHERE", "$1.65 BILLION": 50-55% engagement ratio; vague teasers: 29%).
- **Commentary, not description**: every Short needs a claim, a verdict or a test ("it works / it doesn't / here's the
  catch"). Never narrate what the picture shows. Prefer our own graphics (magnifier, map, numbers, comparisons) over
  plain trailer clips.
- **Formats, in order**: streamer news with a number (Spanish channel: Spanish-speaking streamers, 2 sources); "how to
  find it" for this week's community discoveries told on the official map (never their footage); quiz/map; big
  confirmed news. Evergreen how-tos go to the website guides (Shorts fade after ~30 days).
- **Never delete a flop** (YouTube: deleting cuts the audience link); unlist at most, and make a new angle instead.
- Judge each Short against our own median in content/learn/retention.md ("Engagement ratio", engaged/views; not Studio's stayed-to-watch), not a magic number.

**NOV 22 FLOP REVIEW (owner: "hide the videos that don't get views and learn from it"; overrides older plans).**
9 videos under 50 views after 36 h+ were set PRIVATE (not deleted; list in content/owner.md). What the numbers say
(all our videos 36 h+ old): long videos median 14 views (7 of 9 under 50); tips/how-to Shorts median 237 (3 of 7 under
50); catch 1,174, number/verdict 928, streamer 638 with zero flops; Shorts posted 6-11 AM median 1,084 vs 2-6 PM 199;
scripts of 76+ words median 404 vs 56-75 words 836. So:
- **No daily long video.** The only long video is Sunday's weekly recap; every other day is Shorts only (saves ~2,500
  YouTube units a day for Shorts). Long guides belong on the website.
- **No tips/how-to Shorts at all** (settings, fixes, cheat lists, beginner tips, "do this first"): website guides only.
- **Every Short is a catch, a number/verdict or a streamer story**, built on a `chart` (or owner gameplay), 56-75 words
  max (`studio.vice publish` blocks 76+), posted in the gate's slots (config/channel.json).
- Hide (private, never delete) any Short under 50 views after 48 h, and add its pattern to content/learn/lessons.md:
  run `python -m studio.flops` (lists them; changes nothing) and put its list in the report; the main chat runs
  `--apply`. Before picking today's layout, read the scorecard's "By picture" / "By opener" tables.
- **FACTS ONLY** (owner, Nov 22 evening): no game footage in Shorts; cards only (charts, quote, list, text, quiz).
  Rotate the day's Shorts between numbers, quotes, fun facts / GTA history and a "how much do you know" quiz; queue an
  Instagram quiz carousel about once a week (content/carousels/gta-quiz-5.json is the template).
- **Vary the graph layout** (Nov 22): bars, counter and `line` charts in a different order than the last uploads
  (the publish check warns on a repeat); every chart with words gets `chart_es` for the Spanish version.
- **Hook**: first sentence = the surprising result as a statement (3-10 words), never a question (35% vs 60% of
  viewers kept); templates with our numbers in resources/hooks-and-titles.md.

**NOV 22 BLUEPRINT RULES (owner: "match the energy", "titles and tags perfect"; apply to every Short).**
- **Market scan first**: YouTube API search (`order=viewCount`, last 48 h, `videoDuration=short`) for "GTA 6" AND "GTA VI"
  AND "Grand Theft Auto VI", merged (a "GTA 6"-only search missed CarryMinati's 18.1M "GTA VI" stream). Copy the
  winning FORMAT we can legally make (e.g. the "every look" montage), never their footage, skits or endings.
- **Energy**: Shorts now default to 0.2 s gaps and hard cuts (no dip to black). Segment 1 = `shots` with 3-5 quick cuts
  (0.25-0.3 s each) that show the payoff in the first 2 s, then the hook clip; a cut every ~1-1.5 s; end on a
  0.3 s-per-shot recap flash that loops into the first line. Examples: episodes/gta6-lucia-outfits.json,
  episodes/gta6-top-3-rides.json.
- **Look at every picture at FULL resolution** before using it: thumbnails hid a pistol (lucia-caminos-08) and a
  revolver (an Ultimate shot, now removed). No weapons in hand, nothing revealing, no near-black frames (brighten a
  dark still with the shot key `"gamma": 1.3`).
- **No two picks of the same thing** in a list/montage (two Ultimate shots were the same outfit).
- **Titles**: the words people search first ("GTA 6" + subject: "Lucia", "outfits", a streamer's name), under 60
  characters before "#GTA6 #Shorts". **Tags**: `tags` (8-15 phrases for THIS Short) and `short_es.tags` / `es.tags` in
  Spanish; the views check warns when they're missing.
- **Don't repeat a topic** we posted in the last 4 days (the $3.79B was made 3 times: the 3rd went Spanish-only).
- **Original first** (Oct 2026 YouTube update: narration over reused footage isn't original, and that was most of our
  Shorts): every narrated Short has at least one `chart` segment (leaderboard / counter / VS) built from numbers WE
  checked (YouTube API counts, official figures), and trailer clips are cutaways. Demo: the chart segments in
  content/episode-format.md. Best fits: streamer leaderboards, money/records, "X vs Y" comparisons, our quiz scores.

**NOV 21 PLAN (owner: "use data to find a plan of action and implement"; overrides the slots and mix below).**
Since launch, people play the game themselves and our trailer-footage Shorts mostly die (Nov 19 noon to Nov 20:
tips/search-answer Shorts got 5-60 views; settings 7, cheat list 5, no-mission-replay 53). What still works:
streamer stories (IShowSpeed family name: 1,179 views, posted 9:28 AM), number/catch hooks on money and hardware
(PS5 vs Pro 1,199; Chapter 1 money catch 496; $3.79B 185), 16-30 s, and MORNING posts (before noon median 21 v/h,
12-5 PM 0.7 v/h). So, every day:
- **9:30 AM (weekends 10 AM): the day's best Short** = streamer/finisher news or a hard-number fact with a catch
  ("The first person to finish GTA 6 wasn't IShowSpeed", "Only 1 in 5 players finished Chapter 1 (trackers)", "61
  cheats unlock after the credits"). Facts from people who finished: only times, records, trophy-tracker %,
  what unlocks after the credits. NEVER the ending, who lives/dies, reactions to the ending (most coverage of
  IShowSpeed's reaction spoils it), late chapters or story beats.
- **Slots (owner Phase 10, canonical in config/channel.json): English 8:00 AM + 6:00 PM (Dec 31 - Jan 13: 8:00 + 10:00 AM), Spanish 12:30 PM + 7:00 PM ET, max 2 a day each.** No generic comparison/news/fact Shorts; one strong Short beats three weak ones.
- **Tutorials / how-to / "where is X" go to the WEBSITE guide** (Google search demand: saving, bank account,
  money, lose the cops, easy mode, settings) and to the long video, not to Shorts, until owner gameplay exists
  (a tutorial needs the real menus and map). Use `media/official/leonida-map-poster.jpg` with `magnify`/`zoom`
  for map answers.
- **Formats that need no gameplay (Nov 21, owner: "get views without the live videos")**: YouTube's Oct 2026
  originality update favors Shorts that ADD something, not narration over reused clips. Rotate:
  1. **Quiz** (`"format": "quiz"`, e.g. episodes/gta6-guess-the-ride.json): "Only real GTA 6 fans get 4/4": a
     `magnify` detail of an official screenshot, then the reveal with the name as headline; 4 items, loop ending
     "Tell me your score below, because". Answers only from Rockstar's own pages (vehicle/place names).
  2. **Map vs real life** (`"format": "comparison"`, e.g. episodes/gta6-map-is-florida.json): Rockstar's official
     map (`media/official/leonida-map-poster.jpg`) with `magnify` boxes on labels + a sourced real-place match, and
     one twist (e.g. Florida's highest point is 345 ft, so Mount Kalaga is invented).
  3. **Streamer/finisher news** and **money catches** (above), and **rankings** of things in official media.
  Check every magnify box by cropping it from the image first (labels must be inside the box). For quizzes,
  `studio.vice publish` OCR-reads each guess (zoomed crop + rendered frame) and BLOCKS if the answer is readable
  (Nov 21: the Cheetah badge and the blurred 'Squalo' lettering); still look at the frames yourself.
- **Both channels** (Nov 22): every Short gets Spanish-market `es` titles + `short_pinned_comment_es`; the owner's
  "approve" posts English and Spanish (`studio.ship --upload` also runs `studio.youtube_es`). Mention the Spanish
  titles in the delivery so the owner approves both at once.
- **Views check** (`studio.vice publish`, Nov 21): BLOCKS a Short whose first segment is a still with no zoom/magnify
  (moving first frame: median 92 views vs 18 since launch) and warns on scripts over 55 words. Fix the
  Short instead of overriding: segment 1 = a media/trailer clip or `shots`, payoff in line two, 75 words or fewer.
- **Footage**: QC warns when 50%+ of shots repeat recent Shorts. Rotate: least-used clips first (launch-trailer-*
  calm shots, out-now-*, extended-look-convertible-overpass/van-residential/sunset-skyline), and the map poster.
  Owner gameplay (Drive drop zone) beats everything: when it exists, build the Short around it.

**NEW FORMAT MIX (owner approved Nov 20: "let's start right now"; overrides the old main video + 3 Shorts plan).**
Our news/facts Shorts get 300-1,300 views while launch-week winners from tiny channels get 500K-10M. YouTube's
Oct 2026 update favors ORIGINAL Shorts and cuts reach for reused footage + narration that only describes it, and
its "generic or repetitive" rule hits same-template channels. So, every day:
- **11:00 AM: one GTA 6 vs GTA 5 comparison Short** (best format this week: ~940K typical among the top Shorts).
  Angles: things GTA 6 removed / added, cops, car theft, physics, water, map, money. Use `python -m studio.compare
  gta5.mp4 gta6.mp4 -o media/compare/<name>.mp4` for a split screen when owner footage of BOTH games exists;
  otherwise official gameplay clips (`media/trailer/extended-look-*`) with clear GTA 5 vs GTA 6 headlines.
- **6:00 PM: one streamer-moment OR search-answer Short.** Streamer news told in our voice with our footage
  (never theirs), or an answer to what people are searching TODAY (Google Trends / "how old is Jason", "is Niko in
  GTA 6"...), with a specific in-game answer.
- **8:30 PM: only for big confirmed news** (e.g. Take-Two's official sales). No filler.
- **No daily long main video** (ours get ~0 views); the website guide stays (Google + Amazon).
- **Title = curiosity or comparison, never a plain headline**: "GTA 6 took away 4 things GTA 5 gave you", "...Will
  Shock You", "Still think it's small?". 15-30 s. First frame = MOTION (a clip, not a still) + the payoff as text.
- **Narration must add something** (a fact, a comparison, an opinion), never just describe the picture.
- **Owner gameplay first**: when `media/gameplay/` has highlights, build the Short around the best one.
- **Demand check first (free):** web-search what GTA 6 players are asking TODAY (Google Trends "GTA 6" related
  queries, top questions on news sites); prefer topics with clear search demand. The owner checks YouTube Studio
  Research / Ask Studio on his phone and may send topics: those win.
- **Website guide: only when there's a real search question** (editions/price, money, cheats, map regions, PC status,
  "how old is Jason"...), and each guide must add something original (a checked comparison table, our own take,
  sources). No filler pages: Google's Aug 2026 spam update targets scaled automated content. Skip the guide on days
  with nothing new.
- **Goal:** YouTube's expanded Partner tier (500 subscribers + 3M Shorts views in 90 days) during the launch window;
  from Feb 1, 2027 the full-YPP bar for new channels doubles (20M Shorts views or 8,000 hours).
- Set `"format"` in each episode (comparison / streamer / search-answer / discovery / news) so the scorecard
  compares formats. Check `content/learn/scorecard.md` "By format" and drop formats that keep losing.

1. **Pick the topic.** If today's plan row or a slow news day matches a ready-made file in `episodes/backlog/`
   (see its README), use it: refresh the facts, then render. It saves research. On Sundays the main video is the weekly recap, "GTA 6 This Week: <the week's biggest story>":
   the 5-7 biggest confirmed stories of the past 7 days (use `content/log.md`, our Shorts and fresh searches), one segment
   each, with our take; the Short is the week's single biggest moment. (A plan row for that Sunday overrides this.)
   Otherwise: Today's date is in your context. Read `content/launch-plan.md` and use today's row.
   **Shorts (Nov 22 - Dec 5):** use today's two rows in `content/vice-calendar.json` (`python -m studio.vice batch`); a
   row marked "BLOCKED until recorded" needs owner gameplay: if `media/gameplay/` has none, take the next ready row.
   Before delivering, run `python -m studio.vice publish episodes/<slug>.json` and include its QC result.
   If there is no row for today, take the best unused idea from `content/learn/ideas.md` (freshest research; re-check its facts;
   mark it USED), then `resources/topic-bank.md` (older angles, Nov 16), or search the web for what GTA 6 players are searching for and talking about
   right now and pick the strongest topic. Check `content/log.md` and `episodes/` so you never repeat a
   topic that was already made. If a market winner shows a GTA 6 story or angle people are hungry for that we
   haven't covered, prefer it (with our own research and angle).
2. **Make it** following CLAUDE.md: research with web search (facts from the last few days, keep source
   URLs), write `episodes/<slug>.json` with `segments`, `short` (cut from this video) and `shorts` holding
   TWO standalone Shorts (owner asked for 3 Shorts a day in launch week): id `news` (posted 8:30 PM) and id `tips`
   (posted 12:30 PM: one quick, useful GTA 6 tip or fact players are searching today, different from the main video).
   **First run `python -m studio.status`**: any slot already shown with ⏰ today is TAKEN (the main chat may have
   scheduled a Short there); leave that Short out of `shorts` and don't upload into a taken slot. Its "Free slot"
   lines (from `python -m studio.quota`) list the open slots for 3 days and how many uploads today's YouTube quota
   still fits: propose only FREE gate slots (English 8:00 AM / 6:00 PM, Dec 31 - Jan 13 8:00 / 10:00 AM, Spanish 12:30 PM / 7:00 PM ET); never ask to
   displace an approved, numbered Short. More narrated Shorts in bad slots don't add views and make
   the channel look mass-produced; owner gameplay or a real angle does. Also skip topics
   those scheduled videos already cover (e.g. Fri Nov 20 12:30 PM = "Don't grind money in Chapter 1"). For that news Short, prefer what big streamers and creators are
   doing with GTA 6 right now (launch marathons, records, viral moments, reactions), else the most-talked-
   about GTA 6 news of the day; it must be a different story from the main video. Then ONE command renders
   everything (gameplay pull, main video, all Shorts, Spanish-voice Shorts, check sheet): `python -m studio.ship
   episodes/<slug>.json`. Read the check sheets it prints (`output/<slug>/check.jpg` ...) once (every card, with its time: captions readable, headlines not clipped, no black
   frames); fix the episode and re-run only if something is wrong.
3. **Deliver for review**:
   - Put `title_options` (3 titles, best first) and `pinned_comment` in the episode JSON. From
     `content/learn/comments.json`, take up to 8 recent comments without a reply (skip spam/hate) and add
     `comment_replies`: [{`url`, `reply`}] (no viewer names or comment texts: the episode file is public) with
     replies in the Vice Replay voice (short, friendly, hyped, a question when it helps; Spanish reply to a Spanish comment). Then run
     `python -m studio.review_page episodes/<slug>.json`. It builds `output/<slug>/review/` (index.html plus
     the videos and thumbnails, with posting times for today's weekday).
   - Update the owner's pinned review page (URL in `content/owner.md`) with the Artifact tool: first
     `action: "read"` on that URL and `action: "list", scope: "files"` on it, then publish
     `output/<slug>/review/index.html` with that `url`, passing every other file in the review folder via
     `files`, and `null` for each old file listed that isn't in today's set. Each file must be under 15 MB
     (re-encode with a higher `-crf` if not). If updating the URL fails, publish a new page and give its link.
   - The review page also shows a "TikTok / Reels caption" for each Short (the owner reposts Shorts on TikTok and
     Instagram by hand; TikTok keeps API posts from unaudited apps private). Optionally set `tiktok_hashtags`
     per Short (3-5 hashtags people search on TikTok right now).
   - Also send the main .mp4, every Short .mp4 and thumbnail-a/b/c.jpg with SendUserFile (status
     `proactive`) so the owner can save them to upload.
   - "approve" / "approve all" also posts the `comment_replies` (the uploader's `replies` item), only after the video
     passed its gate and each reply passed the checks of studio.replies (no '@', no link except vicereplay.com, 500
     characters); "approve the Shorts" doesn't. Show the replies on the review page so the owner can change or drop
     any before approving.
   - Final message starts with: **Reply "approve" in the main chat ("🎬 Vice Replay Studio (main control)") to schedule
     everything on YouTube** (this scheduled chat can't upload) (or
     "approve the Shorts", "approve, use title 2", or ask for changes first). Then: the review page link, the posting plan (times from the page), the recommended title, and
     anything to double-check (e.g. a fact that was still developing). Remind them to set Test & Compare with
     the 3 thumbnails and "Related video" on the Shorts.
3b. **Website** (vicereplay.com): write a guide for today's main video as `site/guides/<slug>.json` (format at the top of the
   loader in `tools/site_guides.py`: slug, lang "en", title (60-70 chars, keyword first), desc, date, video (YouTube id once
   uploaded, else null), card [line1, line2, screenshot from media/official], lede, 3-6 sections [heading, short HTML
   paragraphs/lists] rewritten from the script for reading, 1-3 faq, gear ["game","storage"] when it fits, sources).
   Also write the Spanish version as `site/guides/<slug>-es.json` (lang "es", natural Latin American Spanish, same facts,
   Spanish slug in `slug`, e.g. "gta-6-trucos-de-dinero"). Also prepend 1-2 dated lines to `site/live.json` with today's biggest confirmed news (launch week; link our guide).
   Same facts and rules as the video: sourced, rumors labeled, no spoilers. First try to save directly: if the repos were attached with push access and `git push` works, commit +
   push these files yourself and publish the site per publish-site.md. If push is refused (403), don't retry:
   publish by calling `fire_trigger` with trigger_id `trig_01XX9xXTp8xfb4i3yYUFP9uF` (it wakes the owner's main control session,
   which can push) and `text` = "FILES:" then each file path on its own line followed by its full contents. ALWAYS
   include `episodes/<slug>.json` and the new `content/log.md` line too: the main chat saves them, and because this
   scheduled chat can't upload, the owner approves in the main chat ("🎬 Vice Replay Studio (main control)"), which
   re-renders from the episode file and uploads. Say that in the final message: "Reply approve in the main chat". If
   fire_trigger isn't available or fails, say the website update is waiting and attach the JSON files with SendUserFile.
3d. **TikTok chat**: `send_message` session `session_01CJRsWQ4prmRGdfaEyZXz7q` ("📱 Vice Replay: TikTok files") with, for every Short
   (English and Spanish): its TikTok caption + hashtags and a posting time (after the YouTube version), and say the
   files are in today's daily-run chat. Treat it as a hand-off; don't wait for a reply.
3c. **Spanish voice Shorts** are made by studio.ship (files end in `-es.mp4`). Send them with SendUserFile too, labeled
   for TikTok/Instagram in Spanish. They are NOT uploaded to the main YouTube channel.

4. **Save the record**: add a line to `content/log.md` (date, slug, title, topic choice reason), run
   `python -m studio.tidy`, then commit `episodes/<slug>.json`, `content/log.md` and `content/INDEX.md` and push to `main`. Videos are not committed.
   If push is refused (403), don't retry: send the episode JSON with SendUserFile and say the log wasn't saved.
5. **Campaign clips**: only for campaigns the owner approved (`owner_approved: true`); never start or join one
   yourself. For each `content/campaigns/*.json` with `owner_approved` true, `status` `active` and something in
   `source_queue`, follow `.claude/commands/campaign-clips.md` and deliver up to `max_clips_per_day` clips
   in the same report, with a posting time from the schedule and the reminder to submit each clip on the
   campaign page within 30 minutes of it going live.
6. If something fails (render error, no reliable news), still report what happened and what you made.

**New tools (Nov 20):** formats `details` / `ranking` / `search-answer` and the editing keys (focus, speed, freeze,
magnify, callout, zoom, shots) are in `content/episode-format.md`. Read footage at full resolution before writing any
on-screen fact; fix every "crosses a shot change" warning; run `python -m studio.vice publish` and report its QC line
with the delivery. `python -m studio.vice dashboard` is the owner's local control panel (no upload button).
