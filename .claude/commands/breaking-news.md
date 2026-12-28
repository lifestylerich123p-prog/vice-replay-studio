---
description: Check for big GTA 6 news and report it; a Short may be prepared, never posted from this run (report-only since Nov 26)
---
Breaking-news run for Vice Replay. Nobody is watching live. REPORT-ONLY since Nov 26 (owner; CLAUDE.md
"Standing approvals"): this run posts nothing. It may prepare a Short that passes every rule below and hands it to the
main chat, which decides on a free slot.

0. **Free radar first (saves usage)**: before reading anything else, run `python -m studio.radar`.
   - Exit code 1 (QUIET): reply only "Nothing big right now (radar: quiet)." and stop. Don't read other files,
     don't search, don't render.
   - Exit code 0 (BIG) or 2 (UNKNOWN): continue below, starting with the stories the radar printed.
1. **Learn**: `python -m studio.learn` (our uploads + what's hot on YouTube right now). From
   `content/learn/channel.json`, list our uploads from the last 24 hours and count how many have
   `#ViceReplayBreaking` in the title or were described as breaking (check titles; when unsure, count it).
2. **Search** the web for GTA 6 news from the last 6 hours: official Rockstar/Take-Two news, launch problems
   (servers, downloads, patches, delays), review scores, sales/player/viewer records, big streamer moments,
   viral moments. Read the actual articles.
3. **Score the best story 0-10** and write the score with one line per point:
   - +3 official or confirmed by 2+ reputable outlets (IGN, GameSpot, Kotaku, Polygon, Forbes, The Verge,
     Eurogamer, Bloomberg, Rockstar Newswire/Support, the streamer's own post); rumors/leaks/single source = stop
   - +2 published in the last 3 hours (+1 if 3-6 hours)
   - +2 huge reach (affects every player, or a top streamer, or a record number)
   - +2 people are searching it now (it, or its topic, shows in today's `market-*.md`, or many outlets cover it)
   - +1 it has a clear number, quote or verdict we can put on a lettering card (or a gameplay highlight)
4. **Prepare a Short ONLY if all are true**: score >= 8; confirmed by 2+ reputable sources; no story spoilers; not a
   topic we already posted (check the CHANNEL's last 72 h of uploads, not only the registry: a run that can't push
   leaves uploads.json stale, and on Nov 23 two runs posted "39 million PS5 players" twice in 3 hours; the uploader
   now blocks the same story automatically, never pass `--force` to get around it); fewer than 2 breaking Shorts posted
   in the last 24 hours; and it isn't about a real person's private life, a tragedy, or anything legal/medical.
   Otherwise: if score >= 6, make the Short anyway and deliver it for approval like daily-video.md step 3
   (no upload); if lower, send a 2-line "nothing big" note and stop.
5. **Make the Short** following CLAUDE.md: episode JSON with `title`, `slug`, `short_title` (end with
   `#GTA6 #Shorts`), `short_description` (facts + sources, end with `#ViceReplayBreaking`), `pinned_comment`,
   `sources`, `short_es` {title, description} and `text_es` on each segment (Spanish), `short` (3-4 segments, 20-40 s, hook in the first 2 seconds, only confirmed facts, say "reportedly"
   for anything not official). Render with `python -m studio.ship episodes/<slug>.json` and read the check sheets it prints (`output/<slug>/check.jpg` ...) once.
6. **Publish**: this run uploads nothing itself. Breaking-news runs are report-only (owner Nov 26), and a direct uploader
   call skips the publishing lock (two chats could post the same Short twice). Hand the episode to the main chat: it
   books a free plan slot in `content/learn/approved_queue.json`, and `python -m studio.spend upload` there runs the
   gate and uploads it under the lock.
7. **Tell the owner** (PushNotification if available, and a short final message): "Breaking Short ready, not posted:
   <title>. Score <n>/10 because <one line>. Sources: <links>." Also send the video with SendUserFile so they can repost it on TikTok/Instagram.
8. If anything fails (render, upload), don't retry endlessly: report what happened.

**QC gate (Nov 20):** after rendering and before uploading, run `python -m studio.vice publish episodes/<slug>.json`;
upload only if it reports no blockers (rights, facts, black frames, captions vs speech, channel/token check). If push
to main is refused, also send the episode JSON + the log line to the main chat (fire_trigger trig_01XX9xXTp8xfb4i3yYUFP9uF)
so the repo log stays complete.

**Nov 24 (owner approved photo + map cards):** the cards automatically play on a bright official GTA 6 screenshot (studio/cardphotos.py) and a place in the story can be a `map` card (zoom to a pin on Rockstar's official map, episodes/gta6-ufo-where.json). Trailer CLIPS stay out. Use a NEW slug, never an uploaded one.
**Nov 22-23 (owner): original first, no trailer images.** Build the Short from GTA 6-style lettering cards
(`studio/vicecards.py`): a kinetic hook card, a `headline` card (kicker CONFIRMED / REPORTEDLY), a `meter`/`versus`/`bars`
card with the key checked number and a `src`, then a kinetic verdict/question. No trailer clips or official screenshots at
all (`studio.vice publish` blocks them). Voice: the channel voice in config/channel.json (af_heart). Rules in
content/episode-format.md (headlines of 19 characters or less, prices spoken in dollars and cents).
