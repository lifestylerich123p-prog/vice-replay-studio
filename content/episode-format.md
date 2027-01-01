# Episode format (read before writing an episode JSON)

Moved out of CLAUDE.md so runs that don't write episodes don't load it. Every rule here still applies.

**Write** `episodes/<slug>.json` following `episodes/gta6-3-days.json`:
   - `segments`: 6-9 segments, 25-45 words each, about 2-4 minutes in total. Each has a short `headline`
     (2-4 words, shown on screen), a `chapter` name, the narration `text`, and an optional `media`
     (a clip or screenshot path in `media/`; leave null for a generated neon background).
     YouTube drops a chapter that starts under 10 s after the previous one (the render prints a WARNING):
     give the earlier segment a combined name and set `"chapter": false` on the short one (Dec 8).
   - Segment 1 is the hook: state the payoff in the first 10 seconds. No "hey guys, welcome back".
   - The last segment asks a specific question for the comments, then asks people to subscribe.
   - Title options for automatic swaps: `title_options` (3, main video), `short_title_options` (2-3, main Short) and
     `title_options` (2-3) inside each `shorts` item. Option 1 is posted; option 2 is swapped in if it underperforms.
   - `short`: 3-5 segments, under 55 seconds of narration total: the Short cut from this video. Also set
     `short_title` (under 60 chars, ideally 40 or less before the hashtags, ends with ONE topic emoji then #GTA6 #Shorts,
     e.g. "GTA 6 has a giant crab: here's where 🦀 #GTA6 #Shorts"; Nov 24 market: top GTA 6 Shorts with an emoji had a
     +34% median views/h, "vs" comparisons 2x, a "?" in the title -32%; a catch in brackets "(most people miss this)"
     matches our best hook type) and `short_description` (1-2 sentences).
   - `shorts`: extra standalone Shorts, a list of `{"id", "title", "description", "hashtags", "segments"}`
     (same segment format, 2-4 segments, 20-45 seconds). The daily run adds one news Short here.
   - Shorts get far more views than long videos on this channel. Short segment 1 must hook in the first
     2 seconds (a number, a name, a surprise), and its `headline` doubles as the Short's cover text.
   - `thumbnail`: `line1` (1-2 words, white), `line2` (2-3 words, pink slab), `tag` (2-4 words), `image`
     (the best screenshot for it). The render makes thumbnail-a/b/c.jpg with different pictures for
     YouTube Studio's Test & Compare (up to 3 thumbnails per video).
     Nov 23: add `"variants": [{line1, line2, tag, image}, {...}]` so B and C test different IDEAS (a big number,
     a contrast) instead of the same words on new pictures; `"image": "vice:2"` = our Vice City set. Rebuild only the
     thumbnails with `python -m studio.thumbs episodes/<slug>.json`.
     Thumbnail text must not repeat the title word for word.
   - Every Short's last segment automatically shows a "FOLLOW FOR DAILY GTA 6" badge (Spanish: "SÍGUENOS: GTA 6 A
     DIARIO"); subscribers are the channel's bottleneck for monetization. Set `"follow_cta": false` to turn it off; `"cta"` / `"cta_es"` replace its text with a promise (series parts: "PART 2 TOMORROW: FOLLOW" / "PARTE 2 MAÑANA: SÍGUENOS"; keep it under ~26 characters).
   - Hook (Nov 22 data): the FIRST sentence is a statement of the surprising result, 3-10 words, never a question
     (questions first kept 35% of viewers vs 60%); templates in resources/hooks-and-titles.md. `studio.vice publish`
     blocks a question opener.
   - **Payoff in the first frame** (Nov 24 independent review: our openings held a static card ~3 s before the answer
     showed): when segment 1 is a `kinetic` hook and segment 2 is a map / tier / list / versus / bars / counter / meter
     card, the renderer opens on segment 2's FINISHED picture (the pinned map, the filled board) with the hook lettering
     slammed on top, no captions or tag repeating it; segment 2 then starts close to the pin instead of zooming out to
     the whole state. So: write the hook as 2 short lines (≤ 8 words) and make segment 2 the answer card. Turn it off
     with `"payoff": false` on segment 1 (or `"payoff_hook": false` on the episode), e.g. for a quiz.
   - One text layer per idea: a tag that repeats the card's own lettering is dropped, and hook captions are dropped
     when half the spoken words are already on the hook card. Keep `sub` lines for something NEW (they're now white,
     bigger, on a plate). Before writing a new topic, search `content/learn/uploads.json` titles + `episodes/` for it
     (Nov 24: cheats, mission replay and Dog Island had been drafted again by mistake).
   - End on a whole sentence, never cut off on "because" / "porque" (Jan 1, 2027: outside viewers took the loop for a
     broken video; `studio.preflight` blocks it). A loop is fine only when the sentence is complete.
   - `pinned_comment`: one question for the comments that's easy to answer (pick-one or a number), posted and
     pinned by the owner right after upload.
   - Spanish channel (Vice Replay en Español, Nov 22): `short_es.title` / each Short's `es.title` in the Spanish-market
     style (one key word in CAPS + one emoji, e.g. "El PRIMERO en terminar GTA 6 NO fue IShowSpeed 😳 #GTA6 #Shorts"),
     plus `short_pinned_comment_es` (and `pinned_comment_es` inside `shorts` items): an easy Spanish question.
     For Spanish streamer stories (IlloJuan, Rubius, TheGrefg, Ibai...) see content/learn/market-es-*.md.
   - **Use the words people type (Dec 30)**: search brings 24% of the English and 86% of the Spanish views, so before
     writing a title or tags ask YouTube's autocomplete for the topic and put a phrase it returns near the start:
     `python -c "from studio.topicscan import suggest; print(suggest('gta 6 carro blindado','es'))"`. It shows that a
     phrase is typed, not how often; GTA 5 results don't count; the video must answer the phrase. Spelling variants go in
     the tags ("athol street art"). A computer video names the PC, laptop or Windows (gate). Audit + the 44 titles
     changed: content/learn/title-search-audit.json (read Feb 10).
   - Titles and tags (Nov 22, owner: "check titles and tags are perfect"): the title leads with the words people
     search ("GTA 6" + the subject: "GTA 6: Lucia's 8 outfits...", a streamer's name first for streamer stories),
     under 60 characters before "#GTA6 #Shorts". `tags`: 8-15 search phrases for THIS topic, most specific first
     ("GTA 6 Lucia", "GTA 6 outfits", "Vintage Vice City Pack"), on the episode or per item in `shorts`; Spanish ones
     in `short_es.tags` / each Short's `es.tags` ("outfits de Lucia", "GTA 6 español"). The uploaders add the channel
     basics themselves (studio.youtube_upload.clean_tags, 500-character limit). Before Nov 22, Short-only episodes
     uploaded with NO tags; `python -m studio.retag` fixes videos already up (content/learn/retag.json).
   - Spanish (free extra audience): every segment (main and Shorts) also gets `text_es` (natural Latin American
     Spanish, same meaning, similar length; keep names like GTA 6, Vice City, Kai Cenat as they are). Add `es`
     {`title`, `description`} for the main video, `short_es` for the main Short, and `es` inside each `shorts`
     item. The uploader adds them as YouTube's Spanish title/description and Spanish subtitles.
   - Affiliate links (Amazon, `content/affiliate.json`) are added to the main video's description automatically with
     the required disclosure. Set `affiliate` to pick sets: ["storage","game"] (default; downloads, launch, news),
     ["storage","gear"] (guides, tips, gameplay), or [] for none (e.g. sensitive news). Never claim we used or
     reviewed a product, and never put affiliate links in a way that hides the disclosure.
   - The gear page is https://vicereplay.com/gear/ (repo vicereplay-site). Mention "vicereplay.com/gear" in Short
     descriptions and pinned comments when the topic is storage or gear.
   - Links in Shorts descriptions aren't clickable, so Shorts send people to the long video: end the main Short's
     `short_description` with "Full video on the channel ⬇️" and remind the owner to set "Related video". The long
     video carries the affiliate links (description + pinned comment, added automatically).
   - On download/storage/gear/launch topics, the long video's last or second-to-last segment may add ONE natural line
     like "If you're short on space, I put storage links in the description." Never more than once, never pushy.
   - Playlists are automatic (main -> "GTA 6 News & Guides", Short -> "GTA 6 Shorts", news Short -> "GTA 6
     Streamer & Breaking News"); set `playlist` on an item only to override.
   - Write narration for the ear: short sentences, spell numbers the way they should be spoken
     when it matters ("212 gigabytes"), no emoji, no markdown.

## Fun to watch (Dec 23)

What the Dec 23 review of our renders found (proxies, not proof of cause): openers that sit still for seconds, card
cuts that don't read as a change, and dead air in music-off Shorts (~15-16% of 50 ms frames digitally silent vs
0.3-1.1% with the bed). The QC rules, `studio.vice publish` and the gate are unchanged; everything below is writing
guidance plus report-only tools.

- **Sound + look keys.** A NEW Short carries `"sound": 2` (voice levelled before the bed, tonal hits on reveals, bed
  starting on a bar line) and `"look": 2` (no countdown slab that only repeats "STEP n"; neutral photo rotation and
  pink/cyan tint alternation that changes the colour, not the brightness, so cuts read), plus the mood bed + SFX (`python -m studio.formats new` writes them:
  `bright` for tutorials, `night` for locations). `"music": "none"` / `"sfx": false` only with a `music_reason`.
  A new Short also carries `"recipe_version": 2` (written by `studio.formats new`; set it by hand in a hand-written
  episode): the Dec 23 targets below, and the look-2 scenery rotation skips the people/vehicle shots
  (cardphotos.SCENERY_SKIP), and (Dec 24) the narration is pinned to the picture's timeline, so it stays within 0.03 s
  of its captions (`python -m studio.stemcheck <mp4>` measures it). Without the keys an episode renders exactly as before; adding them to a booked or reserve
  file means a re-render, every check again and a new gate evaluation of the exact file (the Dec 23 upgrade, decision
  approve-helpful-changes-dec23), never a quiet edit.
  - **English map/location Shorts** (location-intro, map-challenge, multi-reveal, category location): no
    sound/look keys, no 'show it' devices and no new structures while `en-route-card-2026-12` and `en-named-next`
    run (the scaffold keeps `"music": "none"` with a `music_reason`).
  - **Spanish**: allowed. The change date and renderer code hash are recorded as a straddle note on `es-native-hook`
    and `es-guia-numerada-2026-12`; readouts drop or flag pairs rendered on both sides (the code hash is in
    `<video>.watch.json` and the render's `.inputs.json` "engine"; a render without that record reads "engine unknown":
    made before Dec 23, never count it as a new-engine render). Spanish location openers stay as they are until
    es-native-hook is read.
- **No still opening.** Target: no near-still stretch of 1.5 s or more (freezedetect -40 dB) starting in the first
  ~4 s. A map-first opener must move (pin, route, steps); location-intro's full-bleed photo opener is exempt.
- **Show it, once (opt-in).** At most ONE device per Short, tagged `"device": "<name>"`: a `callout` ring on a map
  card's own pin (`"callout": {"pin": true, "at": 0.5, "label": "THE SHOP"}`: `true` = the last or only pin, a number
  = that pin, 1-based; the renderer places the ring on the pin and shows it no earlier than the camera stops; map cards
  only, an unknown pin draws no ring; never hand-typed x/y on a map card, they miss the pin), a WRONG/RIGHT `versus`
  step in a how-to, or a `meter`. Never `zoom` a map card: it crops the official-map credit and source line.
- **Openers** (Jan 1, 2027, outside viewers + our own 72 h medians: big two-line lettering ~1,035 views, lists 191):
  card 1 = two lines of big lettering that NAME the thing ("ADVANCED TRACKER?" / "TAKE IT OFF HERE"), something moving in the
  first second, never a table, list or diagram. Backgrounds: the place or thing the line talks about, or our own drawing;
  not the same skyline, pool, jet or round tower again. No card may appear empty while its lettering waits.
- **Closers.** Close on the final reveal, then ONE real question a player can answer in a word, from THAT Short
  ("How much was your fee?", "¿Qué carro te salió a ti?"). Rotate the construction (a number, a name, which one, a ✅/😭 reply);
  not "comment yes" (read as begging), no unfinished sentence, no site plug as the last line. The voice and the card ask the
  same thing. `python -m studio.formats variety --lang en|es` lists closers and first cards used 3+ times in the newest 12
  booked Shorts.
- **Name the button and the thing** (same review): "don't stop pressing" without the button's name sent viewers away.
- **Spanish that sounds spoken**: "solo vale la pena si vas lejos" (not "solo vale para viajes largos"), "Sáltate el viaje:
  $100" (not "Salto de $100"), "sin hub" (not "sin concentrador"), "el que te compra lo robado" (not "perista"), "¿Ya lo
  probaste?" (not "¿Lo probaste?"), "deja presionado arriba en la cruceta" (not "mantén arriba en la cruceta").
- **Step tutorial (English).** 15-20 s, at most 50 words, at most 3 countdown steps (a longer task becomes a connected
  set). These targets apply to episodes written since Dec 23 (`"recipe_version": 2`, which `studio.formats new`
  writes); an older file upgraded to `"look": 2` keeps 22-29 s / 55-75 words in `formats check` and are
  never re-cut. Card 1 = kinetic hook stating the RESULT on card 2's finished picture; card 2 = the map steps only when every
  stop is a printed map label, otherwise ONE finished-result picture (a single-row result card) rather than a
  multi-row list (a soft preference, `review` notes it); an optional catch card after ~5 s (`--catch`, from the
  claims ledger); the closer. Spanish keeps 22-29 s / 55-75 words until `es-guia-numerada-2026-12` is read. Evidence,
  honestly: the length argument holds (our English how-tos at 20+ s kept ~56% vs ~69% for all Shorts at that
  length); "how-tos are our worst type" did not survive re-classification.
- **Multi-reveal (opt-in hypothesis).** `python -m studio.formats new multi-reveal <slug> --title "..." --finds
  "Place|label;Place|label" --payoff "..." [--es-only]`: 15-19 s, at most 50 words, 4-6 cards (hook promising the
  set on find #1's map, find #1 pinned by ~3.5 s, find #2 revealed at ~6-10 s, last payoff ~11-13 s, closer),
  pin lines of 2.5 s or more, tagged `"structure": "multi-reveal"`. Every find comes from the claims ledger with 2+
  sources (`python -m studio.sources lookup` first) and the grouping passes the duplicate check. Pre-registration,
  cap and fair-pair plan: docs/EXPERIMENT-BACKLOG.md; English waits for the route-card / named-next readouts.
- **Check the render.** `studio.ship` runs `python -m studio.rendercheck` on every render (English and Spanish) and
  writes `<video>.watch.json` (motion per card, still opening, visible cuts, dead air, bed level, code hash); read
  its WARNINGS next to check.jpg / check-es.jpg. `python -m studio.formats review <ep>` prints the same advice as
  notes. All report-only.
- Unchanged: the 75-word cap, the claims ledger, payoff in the first frame, pin lines of 2.5 s or more, one-tap
  prompts, natural Spanish lines.

## Our own 3D miniatures (Dec 29, owner: "new types of images ... own creations using available resources")
Toy-like scenes modelled by our own code and lit like a photo set: `tools/art3d/mini.py` (scenes, camera, lights) and
`tools/art3d/items.py` (car, garage, crab, slot machine, ATM, watch, house ...). Free, offline, no downloaded models.
- Set up once per container, OUTSIDE the studio's Python: `python3 -m venv <scratch>/b3d && <scratch>/b3d/bin/pip install bpy`
  (about 1.1 GB). Preview in seconds: `<scratch>/b3d/bin/python tools/art3d/mini.py <scene> out.jpg --samples 12 --scale 30`.
  Final: `... mini.py <scene> media/art/mini-<scene>.jpg --samples 40 --scale 150` (about a minute; not while a video renders).
- In a card: `"bg": "photo:media/art/mini-<scene>.jpg"`, `"band": "top"`, `"card_photos": false`. Subject between 29 % and
  65 % of the height: the headline sits above, the captions below.
- **Moving** (Dec 30): `"moving": true` in the card (both languages) plays the loop `media/art/mini-<scene>.mp4` instead of the still.
  Make it with the same command and an .mp4 name: `mini.py <scene> media/art/mini-<scene>.mp4 --samples 12 --scale 67` (3 s loop,
  45 frames, about 4 minutes on all cores, one at a time). What moves is written in the scene: `moves(build, pivot, how)`,
  `glows(material, how)`; the first and last frame must meet. No loop file = the render stops, it never falls back to a still.
  Look at several frames of every finished loop before a video uses it (Dec 30: the crab's claw tips floated off in the first one).
- Use them when no safe official picture shows what the line says (never a different car, animal or shop behind a line that
  names one). "Pick one" videos: `items.grid` = four numbered miniatures in the first frame.
- They illustrate; they are never evidence and never look like the game: no brand, logo, game character likeness, gun or copied
  game design. The description says "Our own 3D drawings, not game footage" / "Dibujos 3D nuestros, no son imágenes del juego".
- Real photos: Library of Congress, National Park Service and Wikimedia were blocked by this machine's network on Dec 29; read
  and quote each licence page before the first photo. Free model packs exist on npm (Kenney/Quaternius CC0, repacked by
  others); ours are preferred.

## Videos that aren't about GTA 6 (Dec 24, decision brand-lanes-dec24)
`"lane": "console"` or `"lane": "computer"` marks a short fix or how-to about the viewer's console or computer
(`studio/lanes.py`; words, tags, playlist and badge per lane in config/channel.json `lanes`). Same gate, plus:
- The title names its own subject (PS5, controller, PC ...). No GTA 6, Rockstar, Vice City or Leonida in any public word.
- Pictures: our own drawings only, `"bg": "photo:media/art/<name>.jpg"` (names in tools/art/backgrounds.json; draw a new one
  with `node tools/art/draw.js <list.json> <folder>`). Words for brands, never a logo, a copied menu screen or a photo.
- One a day per channel at its own time (`lane_slots` in config/channel.json), nowhere else: `python -m studio.schedule place
  <slug> --lang en|es --kind lane`. They don't count as reserves and `studio.howto fill` never picks them; an empty slot is
  better than weak content. Never the same topic once with GTA 6 in the title and once without.
- Facts: the maker's own page in both languages, or two independent pages we opened. The first line is a statement with the
  answer in the first frame; each Short adds one thing people often miss.
- `"not_affiliated": {"en": "...", "es": "..."}` replaces the lane's list of brands when a video names others.
- Mods: content/mods-rules.md first (rules and safety only; links only to our own or official pages).

## Formats and editing tools (added Nov 20)

Formats that work (scorecard + competitor research): `"format"` = `news`, `tips/discovery`, `comparison` (GTA 5 vs 6),
`search-answer` (answer a question people search), `details` (a detail read off official/owner footage, magnified),
`ranking` (our own countdown of things shown in authorized footage: rankings are a confirmed trend on 7 of 11
competitor channels), `quiz` (guess from a magnified detail, then reveal; answers from Rockstar's pages; see
episodes/gta6-guess-the-ride.json) and map comparisons (`comparison` on the official Leonida map, see
episodes/gta6-map-is-florida.json). Add `"series"` ("A: Moments", "B: Rankings", "C: Details"/"C: Tested",
"Explained", "Quiz") for the scorecard.

Per-segment keys (all optional) in `short` / `segments`:
- `media_start` (s) and `keep_media: true` (keep this picture even when owner gameplay exists); `"use_gameplay": false`
  on the episode keeps every chosen picture.
- `focus`: 0 (left) .. 1 (right), or [x, y]: which part of a 16:9 clip the vertical crop keeps.
- `speed`: 0.5-0.8 honest slow motion for short clips.
- `freeze`: {"at": s} plays to that point (seconds after media_start, before speed) and holds the frame.
- `magnify`: {"box": [x0, y0, x1, y1], "width": 0.6-0.86, "y": 0.30-0.34} shows that box of the full-resolution frame
  large over the blurred shot (HUD, signs, small details). Keep it between the headline (top 30%) and captions (62%+).
- `callout`: {"x", "y", "r", "at", "label"?} a pink/cyan ring on screen (output coordinates 0-1: for a spot on a
  photo or list card; check it in a frame grab). On a `map` card use `{"pin": true | k, "at": s, "label"?, "r"?}`
  instead (Dec 23): the renderer puts the ring on the card's own pin with the same view maths that draws the pin
  (`true` = the last or only pin, `k` = pin k, 1-based, e.g. a stop of a `steps` card) and shows it at `at` or when the
  camera stops on the pin, whichever is later. Map cards only: an unknown pin, a pin number the card doesn't have or a
  non-map card draws no ring (the render prints a warning). Never type x/y for a map pin: the camera crops and zooms
  the map, so a typed position misses it.
- `zoom`: {"x", "y", "to": 1.3-1.6, "at", "dur"} smooth punch-in toward a point.
- `shots`: [{"media", "start", "speed"?, "focus"?, "dur"?}, ...] cuts between several clips inside one segment (pacing).
- `map` chart (Nov 24, owner approved the official map in videos): `{"type": "map", "at": "Cottonmouth Lake", "label":
  "Skunk Ape · night", "n": 2}` zooms Rockstar's official map from the whole state to that spot and pulses a pin
  (`at` = a place printed on the map, see studio/mappins.PLACES, or a grid cell; `dx`/`dy` nudge it). For "where is X"
  Shorts; the spot must be in site/map-pins.json (2+ guides). Example: episodes/gta6-ufo-where.json.
  **Timing (Dec 7 audit, guidance, renderer unchanged)**: the pin appears at about 55% of the segment, so write a
  map-zoom line of at least 2.5 s where the pin must be read (a 2.0 s line showed it for only 0.63 s);
  docs/TIMING-AUDIT-2026-12-07.md. The caption, narration and picture sync checks stay as they are.
  **Map styles (Phase 3, Nov 26: don't make every map Short look the same)**: add `"style"` to the map chart.
  `"zoom"` (default, above) · `"route"`: `{"style": "route", "from": "Vice City", "at": "Key Lento", "via": [...],
  "label": "Shoe store", "n": 3}` traces a line from a place viewers know, then pushes in (a direction, not a road
  route) · `"steps"`: `{"style": "steps", "steps": [{"at": "Vice Beach", "label": "Get the boat"}, {"at": "Key
  Lento", "label": "Dive here"}]}` numbered stops one by one (how-tos, tutorials) · `"area"`: `{"style": "area",
  "at": "Cottonmouth Lake", "r": 0.025, "label": "Search here"}` a pulsing search circle: use it whenever guides give
  only an area or disagree (honest, instead of a precise-looking pin). Rotate styles across the week; keep intros
  short (the place on screen in the first 2 s, 25-45 words). Lines under about 2.5 s spoken need a gentle zoom
  (`"to": 0.4`): from the whole map to `0.2` in under a second flickers (14 flashes in one second, blocked by the
  gate's flashing check, Dec 26). On a named shop's card set `bg` yourself: the automatic picture can be another shop's front.
- **Recipes (Dec 7, owner "move beyond repetitive map animations")**: `python -m studio.formats new <recipe> <slug>
  --title ...` scaffolds the card order, `python -m studio.formats check episodes/<slug>.json` checks it (the gate
  stays the only blocker). `step-tutorial` (English 15-20 s / at most 50 words / at most 3 steps since Dec 23, Spanish
  22-29 s; at most 75 words like every Short: kinetic answer on card 2's finished picture, a `countdown` card
  per step, one-tap close; pilot episodes/gta6-bank-vault-how.json; see "Fun to watch" below), `location-intro` (17-29 s: the place's own
  official screenshot full-bleed under one line of lettering, `"payoff": false` on card 1, then a `route` map and one
  detail card), `map-challenge` (15-25 s: a 3-option `quiz` "Where is X?", then the `area` reveal, then the prompt).
  `proof-demo` (20-29 s, owner Dec 7 'Post-deployment growth priorities'): a real demonstration on OUR OWN pictures
  (media/hardware/ or media/gameplay/): a WRONG/RIGHT `versus` on the photo (the mistake or practical question), one
  numbered step per photo, the finished result on screen (`"result": true`), then the prompt; pilot
  episodes/gta6-ps5-ssd-install.json was planned on the owner's photos (OWNER-TODO #23, optional since Dec 8). Card
  photo backgrounds now go through the rights gate like footage.
  `diagram-demo` (20-29 s, owner Dec 7 handoff review #6: an original diagram version when photos are missing): every
  step on OUR OWN drawings (`{"type": "diagram", "img": "media/diagrams/<set>/<name>-en.png", "n": 3, "of": 4}`, made by
  `python -m studio.diagrams <set>`, rights entry `vice-replay-diagrams`), `"card_photos": false`, a result card, then
  the prompt. Drawings show only the manufacturer's published steps: no logos, trade dress, console photos or game
  images, and every drawing carries the ILLUSTRATION tag; the description says they are illustrations, not photos.
  The review scores it as explaining, never as proof. Lettering never uses emoji (Anton has no emoji glyphs:
  `formats.check` blocks them). Pilot: episodes/gta6-ps5-ssd-install.json (EN + ES).
- **Creative standard (owner Dec 7, decision post-deploy-growth-dec7 #2)**: before booking a Short run
  `python -m studio.formats review episodes/<slug>.json`: immediate attention (first line <= 12 words on a real picture,
  a payoff picture, a quiz or a versus), a useful answer (an answer card within ~8 s), visual proof (>= 60% of cards on a
  real picture, map or gameplay), an original demonstration (our own capture or our own map work), sustained interest
  (no card over ~6 s, never 4+ identical cards in a row), a satisfying conclusion (a result or recap before the prompt,
  not a plug). Report-only proxies, never a view prediction; the gate stays the only blocker. `python -m studio.formats
  variety --lang en|es` lists the next booked Shorts' visual template (first card + background) and flags 3+ in a row:
  give the next free slot a different recipe so the channel keeps one identity across several formats.
- `chart` (Nov 22): our own animated graphic as the segment's picture (studio/charts.py), e.g.
  `{"type": "bars", "items": [["IShowSpeed, launch", 68.7], ["CarryMinati", 18.1]], "unit": "M", "highlight": 0,
  "note": "YouTube view counts, Nov 22"}` (a leaderboard that grows, max 6 rows) or `{"type": "counter", "value": 3.79,
  "prefix": "$", "unit": "B", "label": "...", "vs": {...}}` (a number that counts up, optionally VS a second one).
  YouTube's Oct 2026 update ranks ORIGINAL Shorts higher and says narration over reused footage isn't original:
  build the Short around our charts/data and use trailer footage as 1-2 s cutaways, not the whole video.
  Write the number the way the chart shows it ("sixty eight point seven million" for 68.7M).
  `{"type": "line", "items": [["GTA 3\n2001", 95], ["GTA 5\n2013", 86], ["GTA 6\n2026", 80]], "prefix": "$",
  "floor": 70, "note": "...; axis starts at $70"}` (Nov 22): a trend that draws itself left to right, max 8 points, a
  second label line (year) after "\n"; use it for anything over time (prices, views per day, player counts).
  `floor` starts the bars/axis above 0: say so in the `note`. Long notes shrink to fit.
  `{"type": "quote", "text": "exact words, short", "pink": ["key words"], "who": "Rockstar, to IGN (Nov 22)"}`
  (Nov 22): a quote card. The words appear one by one, `pink` words light up, then who said it. Use it for Rockstar
  interviews and streamer stories (what a streamer SAID, from a reliable source), where there are no numbers to chart
  and the streamer's footage is off-limits. Quote exactly and briefly (one or two sentences); name the outlet.
  - **FACTS ONLY (owner, Nov 22 evening: "not the ones with footage, facts with a strong hook")**: a Short is built
    only from our own cards; no trailer clips or official screenshots, not even as cutaways (`studio.vice publish`
    blocks them; owner gameplay is fine; since Nov 23 no waivers and no trailer images in long videos either). Cards:
    `bars`, `counter`, `line`, `quote`, plus `{"type": "text", "text": "Darts, or a better game?", "pink": [...],
    "sub": "..."}` (a big statement: the hook or the closing question), `{"type": "list", "title": "IN GTA 6?",
    "items": [["Pool", "IN"], ["Darts", "CUT"]]}` (a checklist; IN/YES/SÍ/REAL tags cyan, the rest pink) and
    `{"type": "quiz", "tag": "1/3", "q": "Who voiced Tommy Vercetti?", "options": ["Al Pacino", "Ray Liotta", "Robert De
    Niro"], "answer": 1}` (the question with a countdown; repeat it with `"reveal": true` in the next segment for the
    answer). Formats: fun facts, GTA history, "how much do you know" quizzes (see episodes/gta-history-quiz.json),
    numbers, Rockstar/streamer quotes. Quiz rules: every answer checked in 2+ sources, wrong options plausible but
    invented, never a real alternative title; vary which letter is right.
  - **GTA 6-style lettering cards** (owner Nov 23: "lettering and more modern style ... GTA 6 style";
    studio/vicecards.py): they play on our animated Vice City set (sunset sky, striped sun, palm silhouettes, a neon
    grid floor that scrolls), with neon chrome lettering that punches in. Lead new Shorts with these:
    `{"type": "kinetic", "lines": ["VICE CITY", "IS B TIER"], "pink": ["B TIER"], "sub": "..."}` (1-4 big lines, one at a
    time: the hook and the closing question; in 16:9 the `sub` line is skipped unless `"sub_in_card": true`, which
    holds it inside the card above the captions: use it in long guides for the names a searcher needs, Dec 8), `{"type": "countdown", "n": 2, "of": 4, "label": "Bigfoot is real",
    "sub": "..."}` (listicle items: "4 secrets", "5 things"), `{"type": "versus", "a": ["GTA 5", "32 HOURS"], "b":
    ["GTA 6", "80 HOURS"], "winner": "b"}` (VS / this-or-that; the winner lights up at 60%), `{"type": "tier", "title":
    "...", "rows": [["S", ["GTA 6 · 99"]], ["A", []]], "static": ["B"]}` (fill one row per segment; `static` rows were
    filled earlier), `{"type": "meter", "value": 99, "max": 100, "label": "Metacritic", "sub": "..."}` (a gauge
    that fills while the number counts up: scores, percentages) and `{"type": "headline", "kicker": "PLAYERS REPORT", "text": "...", "ticker": "..."}` (news; put
    REPORTEDLY / LEAK in the kicker for anything unconfirmed). Use one `seed` per Short (same sky in every segment).
    Any older chart can add `"bg": "vice"`. Research behind it (Nov 23): animate only the key words, change the card
    every 2-4 s, tier lists / countdown listicles / quizzes / VS drive comments (examples: episodes/
    gta6-tier-list-critics.json, gta6-4-secrets.json).
  - **Spanish chart text** (Nov 22): a chart with a `label`, `note` or VS label needs `chart_es` on the same segment (the
    same chart with Spanish words); Spanish renders switch numbers to 3.790,5 style by themselves. Without it the
    Spanish Short shows English words (the publish check warns).
  - **Vary the layout** (Nov 22): the first four graph Shorts were all counter > bars > counter > clip. Mix the order
    (open on bars or a line, a clip cutaway in the middle); the publish check warns when a Short repeats the picture
    order of one of the last 4 uploads.

Footage rules learned Nov 20: read every sign/number/HUD value at FULL resolution before writing it (a thumbnail showed
"5/9" where the frame said "5/6"); official clips contain internal cuts and UI moments (the strip-mall clip opens on a
blurred weapon wheel), so the renderer warns "crosses a shot change": fix it with media_start/speed/freeze/shots.
A "real life matches" line is welcome when it's sourced (2+ reliable sources, exact wording: "in two years", not a
looser "in the last two years"). Captions are timed to the narration automatically (speech-aligned). Caption style "animated" (owner approved
Nov 21; config/channel.json `caption_style`): groups of 3 words pop in, the spoken word bounces in cyan, and English
number words show as pink digits ("fifty two hours" -> 52 HOURS, "ninety eight percent" -> 98%), so keep writing
numbers as words for the voice. Spanish captions keep their words as written.
Before delivering or uploading: `python -m studio.vice publish episodes/<slug>.json` must show no blockers.
With `"shorts"` it gates every Short (and a legacy `"short"`) on its own render and text in one run, plus one
rights/facts check of the main video, with blockers prefixed by the Short id or `main` (`news: ...`, `main: ...`);
no temporary single-Short episodes needed.

AI graphics (Everygen, cleared in `rights/registry.json` as `ai-backgrounds`, Vice Replay only, never on campaign clips):
- `assets/ai-backgrounds/*.jpg` (16:9): thumbnail/card backgrounds by theme: news-skyline, rankings-podium, money-cash,
  racing-night-street, police-wanted, tested-lab, details-magnifier, deals-gear, swamp-nature, night-streets. Use them
  as a thumbnail `image` or a segment `media` only for graphics (lists, prices, rankings), never as "gameplay".
- `assets/ai-backgrounds/ig/*-4x5.jpg` (1080x1350): Instagram carousel/image post backgrounds.
- `assets/intro/sting.mp4`: the long video's 3-second intro (neon flythrough + wordmark + title, made automatically;
  falls back to the still card if the file is missing). Shorts have no intro: they open on the hook. Long guides can
  skip it with `"intro": false` (Dec 8, long-form review: first spoken word within 1 s; the kinetic hook card shows the title).
- vicereplay.com uses them too (built by `tools/site_guides.py`): homepage hero = the sting (plays once, then holds;
  skipped for reduced-motion/data-saver), banners on /guides/ (news-skyline), /es/ (swamp-nature), /links/
  (night-streets) and /gear/ (deals-gear), and picture cards from each guide's share image (og/t/).

**Latino sound (Nov 24, owner: "the video itself has to have that Latino way")**: `"mood": "latino"` plays our own
dembow/reggaeton beat (studio/sound.py `dembow`, Content-ID safe) instead of synthwave; use it on Spanish-channel Miami
Latino Shorts. `"music_level"` (default 0.16) and `"music_duck"` (default 6) make the music louder / duck less: 0.5 / 2.5
puts the beat ~8 dB under the voice, clearly heard on a phone.

