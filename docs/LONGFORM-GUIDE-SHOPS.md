# Long-form guide #1: GTA 6 shops (brief)

Owner Dec 8 'Growth phase' asked for long-form educational guides (decision growth-phase-dec8; the long-form hold's
owner-request exception). This is the first one, chosen from data, not taste.

## Why this topic
- YouTube search brought the English channel 12,794 views in 28 days (26% of views); the shoe-store phrase family alone
  ~4,300 ("gta 6 shoe store" 2,324, "shoe store gta 6" 787, "gta 6 shoe shop" 184, "where is the shoe store in gta 6" 69,
  ...; content/learn/search-terms.json).
- The shoe-store Short is the best organic location Short (1,321 views, 105% viewed). Spanish searches point the same
  way ("tiendas de ropa", "dónde comprar ropa / trajes"; the Spanish clothing Short is that channel's best at 329).
- A long guide answers the whole shopping question in one place and can be the Related Video for every shop Short.

## Working title (search phrase first, under 60 characters)
- "GTA 6 shops guide: shoes, clothes, masks and more"
- Spanish (own version later, own narration): "Tiendas en GTA 6: dónde comprar ropa, zapatos y máscaras"

## Structure (horizontal 1920x1080, 3-5 minutes, chapters in the description)
1. 0:00 Payoff first: the map with every shop type pinned (our map card on the official Leonida map), one line on how to
   find any shop yourself (in-game map, Style category).
2. Shoes: Flip Flop House, Key Lento, next to Sunbelt Highway; other shoe stores under Style > Footwear.
3. Clothes: where the first clothing store is and the in-game map category. **Needs a claims ledger first** (the
   clothing Short has none).
4. Masks: the first mask at Chuck's Tackle and Shot east of Jason's house in Key Lento; neck gaiters/bandanas; a mask
   doesn't clear Heat. **Re-check the English wording note** on these claims before reuse (the claims carry "Spanish
   keywords only: the English Short has been ..."; read the ledger and use only what the English sources state).
5. Haircuts: Barnacle Beauties in Key Lento; guides count 18 salons (say "guides count", never an official number).
6. Tattoos: guides count 11 shops; Black Spot (Vice Beach), Blood Sugar (Ambrosia); Electric Fang (Stockyard) is
   Ultimate Edition only.
7. Selling, not buying: stolen jewelry goes to a fence (Dunk in Port Gellhorn early, Yasmani in Little Cuba from
   Chapter 3, best jewelry rating; rates, not exact payouts); pawn shops are for legit collectibles.
8. End: one line to the interactive map at /map (typed path, counted), no affiliate links.

## Rules it must pass
- Every line comes from a claim already verified in an episode ledger (gta6-shoe-store-where, gta6-mask-where,
  gta6-barber-shop-where, gta6-tattoo-shops-where, gta6-sell-jewelry-where) or a new ledger built the same way
  (`python -m studio.sources`, 2+ sources, hedged wording where guides disagree). Fact re-check within 2 days of
  publishing (`python -m studio.approvals factcheck`).
- Visuals: our map cards on Rockstar's official map, our diagrams/lettering cards, owner gameplay if available. No
  trailer clips, no character close-ups, nothing sexualized, no Rockstar logo. Not a compilation of Shorts: new script,
  new cards, chapters.
- Licensing hold: no affiliate links in the video or description, no sponsorship, no YPP application. Description keeps
  the "not affiliated" line.
- Audio: Kokoro af_heart narration + our synthwave theme; autonomous audio approval stays OFF (the audio checks report,
  a person's listen is never claimed).
- `python -m studio.vice publish` must show no blockers.

## Measurement
24 h / 72 h / 7 d / 28 d views, average view duration and search share (studio.growth), plus clicks on /map from its
description (studio.webcampaigns `place`). One long video never proves or kills the format; the next guide is chosen
by the same search data.

## Production record (Dec 8, main chat)
- Episode: `episodes/gta6-shops-guide.json`, 14 segments / 11 chapters, ~410 words, 16:9, render in
  `output/gta6-shops-guide/`. 26 claims, every one confirmed with 2+ directly read sources and machine-verified quotes
  (56/56, `python -m studio.sourcecheck episode gta6-shops-guide --apply`); fact check recorded Dec 8.
- Changed from the plan above because a second direct source was missing: Flip Flop House is named by county
  (Mariana) only, not by street (Sunbelt Highway is in search summaries only); no Stock 305 "Ultimate only" line (one
  direct source); no prices, no store counters, no jewelry "rating" wording (narrowed to Game8/GTABase/GamesRadar's
  "pays high / pays low").
- Added because two direct sources agree: wear style to cover your face (PC Gamer + GamesRadar), fences by chapter
  (Brian and Donnie in Key Lento, Ch. 1; Dunk, Ch. 2; Yasmani, Ch. 3), drop box vs pay on the spot, garage drop-off
  from Chapter 3, clear your wanted level before selling, Style > Footwear map filter, 67 clothing stores in 5 types.
- Conflicts recorded in the ledger: LibertyCity's 68 stores (summary only) vs 67; PC Gamer's extra condition and fee
  for the garage drop-off.
- Render (Dec 8, ~1 AM ET): `output/gta6-shops-guide/gta6-shops-guide.mp4`, 1920x1080, 2:28, -14 LUFS, thumbnails A
  (Stock 305 photo, "where to buy it all") and B (official map, "fence, not pawn shop"), description + tags + chapters.
  The first render used `"music": "none"` and `studio.vice publish` blocked it ("first second is silent": the 3 s
  intro had no sound); the episode now uses the default night theme (our own synthwave, as the ATM guide) and SFX, and
  the publish check shows no blockers. Advice left on purpose: "violence focus" word matches on the shop name "Blood
  Sugar" and on "stolen jewelry" (selling items, no violence shown).
- Shorter than the 3-5 min plan (2:28): every line kept is a two-source fact; it was not padded.
- (Superseded Dec 8 morning) This render was not uploaded: the owner then gave permanent long-form authority (decision
  longform-autonomy-dec8) with automatic publication only through the long-form release gate.

## Dec 8 upgrade + release (decision longform-autonomy-dec8)
- Gate: `studio/longform.py` (called by `studio.approvals evaluate --item main`): release rules (7:00 AM ET long-form
  slot, max 2 a week, never a Shorts slot), facts, licensing (no affiliate/sponsor/promo text, not-affiliated line, no
  affiliate line in the first comment until a written Take-Two answer), render/QA, duplicates, an independent quality
  check bound to the file's SHA-256, tests on the current code.
- Upgrades: chapters renamed without numbers and merged so none is under YouTube's 10 s minimum (the first render's
  description jumped 5 -> 7 -> 8 -> 10 because short chapters were dropped; tattoos had no chapter); an original
  comparison card "WHICH FENCE, WHEN" (Ch 1 Brian + Donnie, Key Lento, pays later / Ch 2 Dunk, Port Gellhorn, low
  rates / Ch 3 Yasmani, Little Cuba, pays now) replaces the plain Chapter 1 card; every row is an existing confirmed
  claim. Description link is the counted `https://vicereplay.com/v/map-yt-en/` (clickable on long videos); the outro
  keeps the typed /map; the appended guide link is /guides/gta-6-shopping-guide/ (live page checked: no Amazon or
  sponsored links).
- Eligible Shorts that can send viewers to the guide (all public, English): shoe store CGAd-LB82d4, clothing stores
  kKtexV69F-Q, mask YlVyesTxTZg, barber WvHbn0jE1Ms, tattoo shops 3BaP7cJUbNI, sell jewelry tvpqPOgIyJY. The bridge is
  YouTube's Related video on each (Studio only: owner-actions queue); a second comment isn't possible (studio.comments
  allows one top-level comment of ours per video).
- Measurement: guide-launches batch `shops-guide-2026-12` (24 h / 72 h / 7 d, studio.videoroute via `studio.guidelaunch
  --due` in the 1:05 PM report): views, watch time, average view %, subscribers per 1,000 views, traffic sources incl.
  RELATED_VIDEO from the 6 Shorts, the Shorts' own views; /v/map-yt-en/ clicks via studio.webcampaigns. Pending windows
  stay pending, never 0; no revenue attribution.

## Shorts -> guide bridge: what can be automated (investigated Dec 8, no new permissions, no workaround of YouTube limits)
| Path | Automatable with our existing access? | What we do |
|---|---|---|
| Related video on a Short (the one link YouTube makes clickable from a Short to a long video) | No: Studio only, no field in the YouTube Data API `videos` resource | One consolidated owner action with the 6 Studio links (`related:shops-guide-6`, `python -m studio.owner_actions`) |
| Link in a Short's description or comment | Not clickable on Shorts (YouTube, Aug 2023: support.google.com/youtube/answer/13748639) | Not used; no second comment on the Shorts either (studio.comments: one top-level comment of ours per video) |
| Cards / end screens on the long video | No public API (Studio only) | Not needed for Shorts -> guide; optional later for guide -> next guide |
| Playlist | Yes (`playlistItems.insert`, already used by the uploader) | The guide joins "GTA 6 Map: Where to Find It", the playlist pinned first on the channel home |
| Long video description links | Yes, clickable on long videos | Counted map link `/v/map-yt-en/` + the shopping guide page + the Spanish channel |
| Website | Yes (our own property, `python -m studio.release site`) | Optional after the video is public: a "watch the video guide" link on /guides/gta-6-shopping-guide/ (no affiliate links on that page) |
| Channel home shelf (`channelSections`) | API exists, but it changes the channel layout the owner set (map playlist first) | Not done; a proposal only if the guide series grows |
Nothing here scrapes YouTube, automates the Studio web UI or uses an unofficial API (decision youtube-official-api-only).

Re-checked Dec 8 (owner: "investigate permitted automation alternatives for those remaining manual actions"):
| Route | Related video on a Short | Pin a comment | Verdict |
|---|---|---|---|
| YouTube Data API v3 (our token) | no field on `videos` | no pin method or "pinned" field on `comments`/`commentThreads` | not possible |
| vidIQ connector (`vidiq_update_video`) | title, description, tags, privacy, publish time only | replies only (`vidiq_reply_to_comment`) | not possible; also a third-party write path (not used) |
| Windsor.ai YouTube connector (write actions listed read-only) | playlist add/remove, video details, upload | reply, moderate, delete only | not possible |
| Studio web UI automation (browser) | possible technically | possible technically | not permitted (official APIs only; it would also need the owner's Google login) |
| Channel trailer for non-subscribers (`channels.update` brandingSettings, official) | n/a (channel page, not Shorts) | n/a | possible, but it changes the channel layout the owner set: proposal only, not done |
So the two items stay one consolidated owner action (docs/OWNER-TODO.md #24); each can't be read back by the API either,
so the owner's "done" is the record and RELATED_VIDEO traffic in the readout is the indirect check.

Re-checked Dec 13 for OWNER-TODO #25 (owner: "Investigate whether item #25 can eventually be automated through an
officially supported method without violating YouTube policies. Do not make unnecessary changes to the working
production system."). Source: the YouTube Data API v3 discovery document, the API's own machine-readable definition of
every resource, field and method, read from youtube.googleapis.com (revision 20261210, i.e. Dec 10, 2026). The HTML
reference on developers.google.com isn't reachable from this session (proxy refusal), so it was not re-read.
| Question | What the official definition shows | Verdict |
|---|---|---|
| Set a Short's Related video | `Video` parts: ageGating, brandPartner, contentDetails, fileDetails, liveStreamingDetails, localizations, monetizationDetails, paidProductPlacementDetails, player, processingDetails, projectDetails, recordingDetails, snippet, statistics, status, suggestions, topicDetails; `snippet` and `status` have no related/linked-video field, and no method anywhere sets one | not automatable |
| Pin our comment | `comments`: delete, insert, list, markAsSpam, setModerationStatus, update; `commentThreads`: insert, list; no pin method and no pinned field on `Comment`/`CommentThread` ("pinned" appears only in Super Chat text for live chat) | not automatable |
| Script the Studio website or app | YouTube's Terms of Service forbid automated access unless YouTube permits it (not re-fetched: youtube.com isn't reachable from the cloud sessions); decision youtube-official-api-only forbids private endpoints, cookies and Studio browser automation; it would also need the owner's Google login inside a session | not permitted |
| Third-party tools (vidIQ, Windsor, others) | they write only through the same Data API (checked Dec 8); a tool that claimed to do more would be using one of the routes above | no official path |

Verdict: there's no officially supported way to automate #25 today, so it stays one consolidated owner action (about
7 minutes per guide) and nothing in production was changed. Owner confirmed Dec 13: keep it a manual owner task, keep
only the read-only check below, never develop unofficial YouTube Studio automation, spend nothing more on this. It can only become automatable if YouTube adds a field
or method to the Data API. Re-check at each new long-guide upload (read-only; it reads the public API definition, not
a quota-counted data call):
`curl -s "https://youtube.googleapis.com/\$discovery/rest?version=v3" | grep -o -i -E 'relatedVideo|linkedVideo|setPinned|isPinned' | wc -l`
It printed 0 on Dec 13. If it ever prints more than 0, read that field's description; wiring it into the uploader is
then a normal change (tests + `studio.release`) under youtube-official-api-only. Side check, no change needed: the
definition says a Short's custom thumbnail should be set only after processing finishes; our uploader sets custom
thumbnails only on long videos (Shorts upload without one), so nothing is affected.

## Independent review history (fresh-context AI reviewer each time, packet only; an AI assessment, not a human listen)
- Review 1 (render SHA d31dae37…): FAIL. Must-fix: the title "GTA 6 Shoe Store and Every Shop" overclaimed; the
  "YASMANI: HIGH RATES" tag was too general (he pays high for jewelry). Fixed: search-led title "GTA 6 Shoe Store,
  Clothes and Masks: Where to Buy Them", "YASMANI: PAYS NOW", fence comparison card, store names in headlines, a
  voice-only respelling of Port Gellhorn (segment `say`, never a lexicon file: that would stale every English render).
- Review 2 (render SHA 29c6c959…): FAIL. Must-fix: the tattoo map beat pinned Blood Sugar Tattoo while the voice
  said Electric Fang is Ultimate Edition only. Fixed: two beats (Blood Sugar pinned in Ambrosia; Electric Fang card
  "STOCKYARD · ULTIMATE EDITION"). Also fixed from its findings: duplicated clothes tag, the garage drop-off and the
  wanted-level rule split into two cards, pinned comment no longer calls jewelry a shop, source labels match their
  pages (+ egamers.io in the summary). "Visit" vs "Type" in the outro was a small-model ASR mishear: medium.en hears
  "Type vicereplay.com slash map"; the review packet now uses medium.en.
- Review 3 (render SHA da0bc740…): PASS, no must-fix (scores 4/4/4/4/4/4/5/5). Its findings drove one bounded final
  polish pass (the next review is final unless it finds a must-fix): "So save your jewelry for him" removed (advice no
  source states; the ledger says Yasmani pays high for jewelry and pays on the spot), "SELL FROM YOUR GARAGE" replaces
  the doubled "Chapter 3" tag, the garage card uses the official safehouse shot and the wanted-level card the Vice City
  night skyline (no more three uses of one storefront), "including" in the description's tattoo line. Checked and not
  changed: Electric Fang = Ultimate Edition only has two independent direct reads (Dexerto + GTABase's map label "Only
  open with the Ultimate Edition"); the official Electric Fang tattoo screenshot is not used (shirtless character,
  posed figures).
- Not fixed (renderer-level, every map card; residuals for a later renderer pass that must not stale booked Shorts):
  map pins/labels sit on the place name at the final zoom, map captions have no backing plate, card "sub" lines don't
  render in 16:9, a 3.2 s title sting before the first word. Shoes stay one named store (Flip Flop House, Mariana
  County): no second shoe store has two direct reads.
- Review 4 (render SHA 53570dfa…, the exact uploaded file): PASS, no must-fix (usefulness 4, visual clarity 4, pacing 4,
  narration/card match 4, consistency 4, title/thumbnail 4, compliance 5, audio 5). Final: no further render.
  Its findings for guide #2 and the renderer (not fixed here): cut the 3.2 s opening sting to 1 s or less; put the place
  in the top label of every map card ("MASKS: KEY LENTO", "DUNK: PORT GELLHORN") because pins cover the map's own name;
  the watermark disappears on the cyan map; show the key spoken tips (mask Wear Style, Ammu-Nation) as on-screen lines;
  give the title topic (shoes) a pinned map card when a second direct read allows it; don't reuse one background in
  the opening and a later card. Electric Fang = Ultimate Edition only rests on two reads (Dexerto page + GTABase map
  label; both are in SOURCES). Whisper heard "Key Lento" as "Quilento" and "Ammu-Nation" as "ammunition": both names are
  already on the pronunciation watchlist (content/learn/audio-requirements.json, status "listen"); an optional human
  listen at 0:57, 1:11 and 1:43.

## Release (Dec 8)
- Long-form gate PASS (`studio.longform check`, review bound to SHA 53570dfa…, tests on the current code) and
  `studio.approvals evaluate gta6-shops-guide --item main` AUTO_APPROVED -> SCHEDULED.
- Uploaded as https://www.youtube.com/watch?v=bE_jtmXjhaY, private with publishAt 2026-12-09 12:00 UTC (7:00 AM ET).
  API read-back: channel Vice Replay, title exact, uploadStatus processed, 2:28, HD, English captions, custom thumbnail,
  16 tags, description with chapters, /v/map-yt-en/ link, Full guide link, 🇪🇸 line and the not-affiliated line, no
  Amazon/sponsor text; in playlist "GTA 6 Map: Where to Find It".
- Measurement: content/learn/guide-launches.json batch shops-guide-2026-12 (baseline stored Dec 7; video id set;
  published_at waits for YouTube to report it public); 24 h / 72 h / 7 d read out by the 1:05 PM report
  (`studio.guidelaunch --due --save`). The link placement is recorded (`studio.webcampaigns`), but /v/map-yt-en/ is
  shared with the Nov 30 tutorial (i8oDacRQUK8): its clicks are both videos together.
- After it goes public: the pinned comment is posted by a one-time 7:25 AM ET check-in (verify public first); owner
  actions `related:shops-guide-6` (6 Shorts' Related video, after 7:00 AM ET) and `pin:bE_jtmXjhaY` are queued.
