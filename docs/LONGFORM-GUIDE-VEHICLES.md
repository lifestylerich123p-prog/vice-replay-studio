# Long-form guide #2: vehicles and the Advanced tracker (Tue Dec 15, 7:00 AM ET)

Owner Dec 8 ("Excellent progress"): "Proceed with the vehicles and advanced tracker long-form guide for December 15."
Authority: decision longform-autonomy-dec8 (production needs no per-video approval; publishing only through the
long-form gate). Topic choice and demand: docs/LONGFORM-NEXT.md. Performance bars it is judged against:
docs/LONGFORM-PERFORMANCE.md.

## Package
- Episode: `episodes/gta6-advanced-tracker-guide.json` (12 segments, 16:9, lettering cards + one official-map zoom).
- Title: "GTA 6 Advanced Tracker: How to Keep, Register and Sell Cars" (59 characters). Alternatives:
  "How to Keep Stolen Cars in GTA 6 (Every Tracker)", "GTA 6 Cars: How to Register Advanced Tracker Cars".
- Opens on the answer: no 3-second intro sting (`"intro": false`, new episode option, review-4 carry-over "first word
  within 1 s"); the kinetic hook card carries the title.
- Chapters: the first render lost "What an Advanced tracker does" and "Pay 'n' Spray" (each under 10 s after the
  previous chapter, so YouTube's rule dropped them silently). Fixed by merging: "Three kinds of cars (what Advanced
  does)" and "Moses (Ch 2) and Pay 'n' Spray (Ch 3)", with `"chapter": false` on the short sections; the renderer now
  prints a WARNING for any dropped chapter (`youtube_chapters`, tests/test_chapters.py).
- Description: one line per step, the timing disagreement stated, counted link `/v/vehicles-yt-en/` (first use of that
  path, so its clicks are attributable to this video), sources by name, no affiliate links (licensing hold), no
  sponsor text.
- Pinned-comment text: "Which car are you keeping first? Reply 🚗 with its name (full guide: vicereplay.com/v/vehicles-yt-en/)".
- Playlist: "GTA 6 Map: Where to Find It".
- Thumbnails: A "ADVANCED TRACKER / keep stolen cars" with the badge "GTA 6 · REGISTER & SELL" (review 2: the old badge
  repeated "stolen cars") on an official car-collection screenshot; B "KEEP STOLEN CARS / 3 kinds of cars explained"
  (review 1: "keep any car" overpromised).
- Opening answers the title within the first card: "Short answer for Advanced-tracker cars: any Pay 'n' Spray, after
  Randy's Mamba GT job" (review 2). End card held 1.5 s longer (`"pad": 1.5`) so a 5-second end screen fits.
- Long-guide card subs: 16:9 kinetic cards now show their `sub` line inside the card when `"sub_in_card": true`
  (the names a searcher needs: "then any Pay 'n' Spray registers Advanced-tracker cars", "Vice City Real Estate app"),
  plated above the caption band (tests/test_vicecards.py).

## Claims ledger
22 material claims, every one CORROBORATED (2+ independent sources read directly; `studio.sources`: no blockers).
75 quotes re-read on the live pages Dec 8 (`studio.sourcecheck episode --apply`: 75/75 found; PowerPyx reworded its
advanced-tracker page Dec 7, so its quote was replaced with the current sentence). Reused verified claims
carry `reused_from` (gta6-keep-stolen-car, gta6-car-dealership, gta6-sell-cars-where, gta6-buy-houses). New direct
reads: GTABase tracker + personal-vehicle guides, Shacknews tracker article, PowerPyx advanced-tracker guide,
GamesRadar+ personal vehicles, Game8 impound guide.

Where Advanced-tracker cars are registered (added after review 1): any Pay 'n' Spray, once Randy calls after the
Mamba GT delivery. PowerPyx ("Randy calls you and lets you register Advanced Tracker Cars at any Pay 'n' Spray") and
Shacknews 151427 ("he'll call you in-game to let you know that Pay 'n' Spray locations will now purchase cars with
Advanced trackers ... take it to a Pay 'n' Spray and register it"), both read directly Dec 8; the site guide already
says the same.

Stated as a disagreement (attributed wording): when Advanced-tracker registration opens. PowerPyx: after the Mamba GT,
a Chapter 3 mission. GTABase and Game8: Chapter 4. The on-screen card compares the same thing in all three rows.

Who buys cars (added after review 2): Moses only no-tracker cars in Chapter 2 (6 sources); from Chapter 3 any Pay 'n'
Spray and Randy buy cars too (GTABase "Moses (Chapter 2) Pay 'n' Spray (Chapter 3) Randy (Chapter 3)", GamesRadar+
"Finally in Chapter 3, you'll unlock Randy, who can deal with all kinds of cars regardless of their trackers", eGamers);
Advanced-tracker cars sell at Pay 'n' Sprays after Randy's Mamba GT job (Shacknews 151427 "Pay 'n' Spray locations will
now purchase cars with Advanced trackers", GTABase "If you wish to sell any car with an Advanced Tracker ... complete
Randy's request to steal a Declasse '64 Mamba GT at Leaf Links").

Left out (one source only, or guides conflict): tracker colours; repairing at a gas station before selling; Randy's
location (only PC Gamer, "Randy (high end vehicles) Balsero, Vice City", read Dec 8; GamesRadar+ fences and Randy-cars
pages and the GTABase sell page name no place; games.gg bot-protected); "15 wishlist cars"; the 8-garage count; registration and recovery fees (GamesRadar+ "significant" vs our
site's "small"); Moses' "stolen too close to his garage" rule (cut claim); mod-shop counts; garage prices.

## Independent review history
- Review 1 (render 3, fresh-context reviewer, Dec 8): FAIL. Must-fix: the opening promises "when and where" but the
  video never said WHERE Advanced-tracker cars are registered (recap card gave a place for the other two kinds only).
  Findings also fixed: timing card mixed "Randy's missions" with "registration" (now like with like), impound card
  wording, a speedboat picture behind the Mamba GT card (now a car), "keep any car" thumbnail, "three trackers" chapter
  (only two are trackers), "Driving fast stops it" (ASR heard "Everything fast"; now "Keep driving fast, and it can't").
  Not added: the name of Moses' Chapter 2 mission in seg 3 (no source we read ties registration to it by name).
- Review 2 (render 4, SHA b3818f82..., fresh-context reviewer, Dec 8): FAIL. Review 1's must-fix confirmed fixed and
  consistent (opening -> seg 5 -> recap -> description). New must-fix: the seg 5 card "'64 MAMBA GT / FOR RANDY" sat
  on a generic car-collection photo of an off-road truck, so the card labelled the wrong vehicle. No Mamba GT image
  exists in the official pool, so seg 5 now uses a skyline shot with no single car (vice-city-08). Findings also
  fixed: selling now names the buyers (Moses, any Pay 'n' Spray, Randy) and when Advanced-tracker cars sell (new claim,
  2 direct sources); one wording for the Advanced trigger ("after Randy's Mamba GT") with "in Chapter 3 or 4" in the
  recap; the impound card compares like with like ("Registered car: comes back / Unregistered car: gone if
  destroyed"); the map pin reads "Port Gellhorn area" (placed by town, not the garage spot); headings no longer repeat
  their card text (seg 4, 5, 8, 11); seg 5 chapter title names Pay 'n' Spray; the caption shows "vicereplay.com"
  (narration still says "dot com"); PC Gamer added to the description's source names; thumbnail badge. Kept as is:
  the Pay 'n' Spray locations are not shown (the map pins aren't verified per location; "guides count 19" stays),
  registration cost (sources conflict, see Left out), tracker-removal citations (they support the three-kinds claims),
  "PowerPyx" and "Declasse" pronunciations (the screen shows the spelling at the same moment; re-checked by ASR in review 3, not a human listen).
  Rights: every auto-picked card photo comes from media/official through `studio.cardphotos` (the vetted pool).
- Render 5 (Dec 8, 2:37, SHA 2acb8256...d757): 10 chapters kept, no renderer WARNING, `studio.vice publish` no
  blockers, -14.2 LUFS, 0 silences, 0 black runs.
- Review 3 (render 5, SHA 2acb8256..., fresh-context reviewer, packet only, Dec 8): PASS, no must-fix (scores 4-5 of
  5; recorded with `studio.longform review`). Polish applied in render 6: the cards that name the Mamba GT (seg 1, 9,
  10) now sit on car-free official skylines (vice-city-10/03/15), like seg 5; the seg 9 pill "TRACKED CARS TOO" ->
  "STANDARD TRACKER TOO" (it could be read as Advanced from early Ch 3); the timing card and narration name both guides
  that tie the trigger to the Mamba GT (PowerPyx + Shacknews; Shacknews quote added to claim 11); seg 4 shows "guides
  count 19" instead of a flat "19 PAY 'N' SPRAYS"; seg 2 says who finds you ("THE COPS", claim 2's GTABase quote); the
  first card's sub carries the short answer; chapter times use the first whole second at or after (cut - 0.45 s
  silent pad) instead of floor (review 3: 1:21 and 1:36 landed ~1 s early; `make_video.chapter_ts`, tested).
  Not done (no source or out of scope): registration cost (sources conflict), tracker removal as its own section,
  whether no-tracker cars register at a Pay 'n' Spray after Ch 2, the Port Gellhorn pin label overlap (readable).
  Fallback: render 5 + its review-3 record stay valid for SHA 2acb8256... (episode at commit a1510eef).
- Render 6 (Dec 8, 2:39, SHA dd6b3eb1...b6b8): chapters 0:00 / 0:14 / 0:35 / 0:52 / 1:06 / 1:24 / 1:38 / 1:50 / 2:08 /
  2:22 (each at or just after its cut; the 1:24 chapter starts 0.49 s after the seg 7 cut, inside the next line's
  first words' lead-in), `studio.vice publish` no blockers, -14.2 LUFS, true peak -1.4 dBFS, 0 silences, 0 black runs.
  Every changed card checked on the contact sheets (seg 0, 1, 2, 4, 6, 9, 10).
- Review 4 (render 6, SHA dd6b3eb1..., fresh-context reviewer, packet only, Dec 8): FAIL, one must-fix (recorded with
  `studio.longform review --verdict fail`): the opening card's sub line and the narration name the Mamba GT for 14 s
  over a close-up of a different, specific car (wyman-car-collection-02, also in render 5), the same kind of error as
  review 2. Both earlier failures confirmed fixed; timing presented consistently everywhere. Fixed for render 7: seg 0
  on a car-free official shot (vice-city-01, the Vice City sign). Findings also applied: seg 2 narration says who gets
  the location ("sends your location to the cops", claim 2's GTABase quote, matching the card); seg 9 narration says
  what the card says (Pay 'n' Spray and Randy "also buy cars with a Standard tracker", claim 19); the description's
  timing line names PowerPyx and Shacknews like the card; seg 8 card order follows the narration ("BUY GARAGES." then
  "NO HOUSES."); seg 4's sub removed (it duplicated the caption); seg 7 moved off the Stanier shown in seg 4
  (vice-city-11). Not done: Pay 'n' Spray / Randy locations (no per-location verification; "guides count 19" stays),
  registration cost (sources conflict), what happens to a destroyed registered car (no source), thumbnail wording,
  the sub/caption overlap on seg 5 and 11 (different wording). Prevention: `studio.vehicle_photos` (a blocker in the
  long-form gate; lesson L-named-vehicle-wrong-photo) flags any card or line naming a vehicle over a different
  vehicle's photo, including photos the renderer picked itself.
- Render 7 (Dec 8, 2:40, SHA daac3144...03d4): chapters 0:00 / 0:14 / 0:36 / 0:53 / 1:07 / 1:24 / 1:39 / 1:50 / 2:09 /
  2:24 (each at or just after its cut), `studio.vice publish` no blockers, `studio.vehicle_photos` OK, -14.2 LUFS, true
  peak -1.4 dBFS, captions 5% word error, 0 silences, 0 black runs. Contact sheets checked: seg 0 on the Vice City sign
  (no specific car), seg 2 "drive fast and it can't send your location", seg 7 on a skyline, seg 8 "NO HOUSES." only
  when the narration says it, seg 9 Pay 'n' Spray + Randy. Renders 5 and 6 are not fallbacks (owner Dec 8: never revert
  to a defective render).
- Review 5 (render 7, SHA daac3144..., fresh-context reviewer, packet only, Dec 8; an AI assessment, not a human
  listen): PASS, no must-fix (recorded with `studio.longform review --verdict pass`). Failures 1, 2 and 4 confirmed
  fixed; scores usefulness 4, visual clarity 4, pacing 4, narration-card match 5, consistency 5, title/thumbnail 5,
  compliance 4, audio 5. Polish notes for a later version (not re-rendered, each would need a new review): seg 3 pin
  covers the map's own PORT GELLHORN lettering; no "where is a Pay 'n' Spray / Randy" step; seg 7 card leaves out the
  Scooter Bros app / map > Personal steps the narration gives; seg 0 + 5 small line repeats the caption; ASR heard
  "Declasse" as "to-class" near 0:55 (narration clarity unverified by a human); QC WARN 41% shared stills with
  MIvka1jBpJ0 (same official screenshots, different cards and narration). Rights: all 11 stills are media/official
  (class record rockstar-official-screens) plus the official map; the per-episode provenance list comes from the
  episode JSON, so auto-picked stills (seg 6 vice-city-22, seg 11 car-grotti-cheetah-01) are covered by the class
  record but not listed by name. Gate after the review: `studio.longform check --at "2026-12-15 7:00 AM"` =
  NEEDS_REVIEW only for the fact re-check, which the Dec 13 check-in does (within 2 days of the slot).
- Dec 13 fact re-check (scheduled check-in): 74/76 quotes found. The 2 missing were the same PowerPyx page
  (Dale Mamba walkthrough), re-read fresh: PowerPyx now lists the Mamba GT mission as **Chapter 4** ("After delivering
  around 5 cars for Randy's Wish List and reaching Chapter 4 of the story, he will contact you"), so render 7's line
  "PowerPyx calls that a Chapter 3 mission" and the recap's "in Chapter 3 or 4" no longer match the sources. Render 7
  was NOT uploaded (held). Corrected: seg 6 (PowerPyx, GTABase and Game8 all put it in Chapter 4 but name different
  steps; PowerPyx and Shacknews tie it to the Mamba GT), its card ("MAMBA GT · CH 4"), seg 10 recap ("in Chapter 4"),
  the description's timing line, claims 10 and 12 (new direct quotes; the "first Randy mission is Chapter 3" quote
  stays on claim 9, which is unchanged). Re-check after the edit: 75/75 quotes found, `studio.sources` no blockers.
  The website already said Chapter 4 (gta-6-stolen-cars-guide), so no other asset changed. Render 8 + a new
  fresh-context review are required before the gate can pass.
- Render 8 (Dec 13, SHA 95d98663...8a43, 2:40): chapters 0:00 / 0:14 / 0:36 / 0:53 / 1:07 / 1:24 / 1:39 / 1:50 / 2:10 /
  2:23; `studio.vice publish` no blockers; `studio.vehicle_photos` OK; -14.2 LUFS, true peak -1.4 dBFS, captions 6% word
  error, 0 silences, 0 black runs; QC WARN 41% shared stills with MIvka1jBpJ0 (unchanged).
- Review 6 (render 8, SHA 95d98663..., fresh-context reviewer, packet only, Dec 13; an AI assessment, not a human
  listen): PASS, no must-fix; scores usefulness 4, visual clarity 4, pacing 4, narration-card match 5, consistency 4,
  title/thumbnail 5, compliance 5, audio 5. Earlier failures 1, 2 and 4 confirmed fixed; the rewritten timing is
  consistent in seg 6, the seg 10 recap, the chapters and the description. Polish notes for a later version (each would
  need a new review): seg 6 could say why the video follows the Mamba GT version and run shorter; the opening's big
  lettering could carry the Advanced answer sooner; recap card could add "· CH 4" to the Advanced row; seg 7 card
  "COMES BACK" covers the impound case only; ASR again heard "Declasse" as "to-class" (human listen not done).
- Gate + upload (Dec 13): `studio.approvals factcheck` stamped, `studio.longform check` PASS, `studio.approvals evaluate`
  AUTO_APPROVED, uploaded as 8r0zwaZrGd4 (private, publishAt 2026-12-15T12:00:00Z read back from the API; thumbnail,
  English subtitles and the "GTA 6 Map: Where to Find It" playlist reported ok by the uploader). Second read-back
  (Dec 13, ~12:05 PM ET): private, publishAt 2026-12-15T12:00:00Z, uploadStatus processed, processing succeeded,
  thumbnails available (maxres), in the map playlist at position 25. Note for ad-hoc read-backs: query
  youtube.googleapis.com (as studio code does); www.googleapis.com returned no items for our private videos here. guide-launches.json: videos.long set, car-dealership (6j7fonCRcvc) and buy-houses (8oPQBaq1BQQ)
  moved into shorts, baseline stored (Dec 6-12). Placement /v/vehicles-yt-en/ recorded for 2026-12-15T12:00Z. Owner
  item #25 + queue keys related:vehicles-guide-6, pin:8r0zwaZrGd4.

## Release plan
1. Render, `studio.vice publish`, packet + fresh-context independent review bound to the file's SHA-256
   (`studio.longform review`); fix and re-render until it passes.
2. Sun Dec 13 check-in (scheduled): `studio.approvals factcheck` (facts re-checked within 2 days of the slot),
   `studio.approvals evaluate gta6-advanced-tracker-guide --item main --at "2026-12-15 7:00 AM"`, then the scheduled
   upload (`studio.youtube_upload --approve main --date 2026-12-15 --at "7:00 AM" --title 1`), API read-back, playlist,
   baseline (`studio.guidelaunch --baseline vehicles-guide-2026-12 --end 2026-12-12`), placement record for
   `/v/vehicles-yt-en/`, owner checklist item with the six Related-video links.
3. Tue Dec 15 check-in: verify public, post the comment, set published_at + videos.activated_at, first video readout.
4. Readouts (owner Dec 13: "continue with the planned launch verification and 24-hour, 72-hour and seven-day
   analytics"; nothing new built): once activated_at is set, the 1:05 PM report's step 6b (`studio.guidelaunch --due
   --save`, which calls `studio.videoroute`) records each video checkpoint for the Pacific-time window starting Dec 15:
   24 h = Dec 15-16 (first due Dec 17), 72 h = Dec 15-18 (due Dec 19), 7 d = Dec 15-22 (due Dec 23). YouTube
   Analytics lags about 2 days, so a checkpoint stays "pending" (never 0) until its days are in, then it is saved.
   Page lines come from the Dec 6-12 baseline; money lines only from imported reports, never attributed to the guide.
5. OWNER-TODO #25 automation: re-checked Dec 13, no official method (docs/LONGFORM-GUIDE-SHOPS.md "Re-checked
   Dec 13"); repeat that one-line check at the next long-guide upload.

## Feeder Shorts (Related video, owner action after 7:00 AM ET Dec 15)
Public: How to keep a stolen car (ICl4UfUd3eg), Ultimate Edition cars (3ZnShxwD4vQ), mod shops (EhUFepOB3EA), Paul
Walker's car (ChmiOLulOvo). Scheduled before the guide: car dealership (EN Dec 10 6:00 PM), can you buy houses (EN
Dec 14 8:00 AM); their IDs are added at the Dec 13 check-in. Sell cars (Dec 16) and garages (Dec 18) publish after the
guide and can point to it at upload time only through the owner (no API field).
