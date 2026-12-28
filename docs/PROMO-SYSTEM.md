# Website promo videos (studio/promo.py), Nov 29, 2026

Owner directive "Tracker promotion and website growth upgrade". One reusable system that films the REAL website.

## How it works
- `python -m studio.promo render episodes/gta6-tracker-promo.json [--lang en|es]` renders + runs QA; `qa` re-runs QA;
  `formats` lists the reusable formats and the backlog.
- `tools/promo_render.js` (Playwright, already installed) films the page at 360x640 CSS px x DPR 3 = native 1080x1920,
  30 fps, frame by frame: time is the frame number, the page clock is frozen, the site's own transitions are off, the
  camera is a transform recomputed from live element positions. Taps are real clicks; the counter animates numbers the
  page itself reports. No upscaling, no paid generator.
- Template (`TEMPLATES` in studio/promo.py): beats with camera target/zoom/keys, highlight, real actions. Words per
  language live in the episode (`promo.en` / `promo.es`): narration lines, captions, stamps, counter labels, end card,
  spoken-only respellings (`say`, e.g. Spanish "Vice Replay" -> "Váis Riplei").
- Voices: free local Kokoro (EN) / Piper (ES). Piper adds random noise per take, so each new line gets up to 3 takes
  and Whisper keeps the clearest; takes are cached by text hash in `media/voice-local/<slug>/<lang>/` (rights:
  kokoro-voice / piper-voice, never Everygen) so re-renders are reproducible.
- Audio: narration ducks the theme (sidechain), SFX on taps/beat changes/end card, two-pass loudnorm -15 LUFS / -1.5 dBTP.
- Output lands in the gate's layout (`output/<slug>/<slug>-short[-es].mp4`, `.txt`, `.timings.json`, render manifest);
  `studio.make_video` refuses promo episodes so the card renderer never redoes them.

## Automated QA (all must pass)
format 1080x1920 h264 30 fps, length 15-20 s (ES 21), loudness -15 +/-1 LUFS, true peak <= -1 dBTP, no black frames, no
frozen picture outside the end card, end card <= 3.4 s, a real tap within 0.6 s + picture change, every overlay inside
the Shorts safe zone (y 288-1248 px, clear of the right-hand buttons), smallest overlay text >= 36 px and framed site
text >= 42 px, >= 5 real interactions with counts read from the page, on-screen language, filmed page language, no
"100% / official / complete the game / endorsed" wording, not-affiliated line, destination exists in the build + live
200 + right language, narration word error <= 15% (Whisper small), brand pronunciation on the voice track, brand in
the final mix (warning + human listen if missed), Spanish "sin cuenta"/"cincuenta" homophone.

## Results (Nov 29)
- EN 18.19 s, ES 19.22 s, both -15.0 LUFS; true peak -1.5 / -2.8 dBTP; every check PASS; narration error 2% / 0%.
- Render time ~55 s per language on this machine; cost $0 (no API calls, no credits).
- Independent human listening is still recommended for the Spanish brand name (Whisper's spelling of a non-dictionary
  word drifts in a music mix; the voice-track check passes).

## Publishing
The owner chose to post these two directly (Nov 29). The gate path still works for future promos: book the free slot
in approved_queue.json first, then `python -m studio.approvals evaluate episodes/<slug>.json --at "<booked slot>"`
(Dec 23 (round 2 review): at a slot under 45 days that the promo doesn't hold, the evaluate is a dry run that writes
nothing; a registered reserve can instead be booked with `python -m studio.reserve place <slug> --lang en --slot "<slot>"`).
A promo never displaces an approved, numbered Short.

## Measurement
Shorts description links aren't clickable: clickable routes are profile links (/v/channel-progress/, /v/ig/, /v/tt/,
Spanish description /v/canal-es-*), Related video, and the typed URL on the end card. Visits per path are counted by
Cloudflare once its read token exists (docs/WEBSITE-ANALYTICS.md); until then "not measurable yet". Tracker starts and
return visits are NOT measurable with cookieless page counts; collecting them needs a privacy assessment and the
owner's decision first. Per-video YouTube metrics (engaged views, % viewed, avg duration, viewed vs swiped) come from
studio.growth / Studio, kept separately per language. A winner is named only with 2+ promos per arm per language and
7+ days each (episode `experiment`).

## Formats backlog
`python -m studio.promo formats`: tracker tour (done), map demo, location tracking, vehicles, chapter filter, secrets
guide, feature update, tutorial (e.g. impound), weekly verified discoveries. Each must be useful on its own.

## Second pass (Nov 29, owner: targeted improvements; everything is posted MANUALLY by the owner)
- Openings: EN "FREE GTA 6 PROGRESS TRACKER", ES "CONTROLA TU PROGRESO EN GTA 6 GRATIS" (a no-break space keeps
  "GTA 6" on one line); a small `vicereplay.com` watermark on every frame (top-left, inside the safe zone).
- Caption band sized by its own text; the camera keeps each framed control just below it; the counter steps aside in the
  chapter beat. New QA: "controls visible" (every tapped control fully on screen and not under the caption band,
  counter, subtitle or watermark at the moment it's tapped) and "highlights visible".
- Platform files (`--platform youtube|instagram`): "Link in bio" only where our profile link is ACTIVE. Checked Nov 29:
  Instagram website field = vicereplay.com/links (Graph API); TikTok bio has no website (Windsor bio_description;
  TikTok needs 1,000 followers or a business account); YouTube Shorts have no bio link. YouTube + TikTok use
  `<slug>-short[-es].mp4`, Instagram uses `<slug>-short[-es]-ig.mp4`.
- The Instagram bio page (/links/) now leads with the tracker (EN + ES) and the map. `/v/ig/` now forwards to /links/
  (counted path + utm): the owner points Instagram's website field to https://vicereplay.com/v/ig/ to make bio taps
  measurable.
- Tracking: `python -m studio.promo track episodes/gta6-tracker-promo.json` finds the posts (YouTube by title on both
  channels, Instagram by caption; TikTok via `--record` from the read-only Windsor connector), stores 24 h / 72 h / 7 d
  checkpoints with the actual age in content/learn/promo-tracking.json. A daily scheduled check (4:41 PM ET) runs it
  and messages the owner only when a checkpoint is reached; it switches itself off after the 7 d readings or Dec 10.
  Website visits stay "unavailable" until the Cloudflare read token exists.

## The "app" template: how the whole site works (Dec 28)
`"template": "app"` in an episode (first one: `episodes/gta6-app-how-it-works.json`) films several real pages in one take:
search on the home page, the pin on the map, Mark as found, the tracker's city, the chapter filter. `tools/app_render.js`
taps the site build itself and stops if a page does not answer a tap; the FOUND stamp is drawn only after the mark is saved.
The new window in the city is shown going from dark to lit by giving the saved mark back while the tracker is open, the way
the site hears a map open in another tab. QA also needs the tracker to count exactly one more spot, one more lit window and
the description's `/v/` page in the site build. Build and release that page BEFORE posting.
Render: `python -m studio.promo render episodes/<slug>.json --lang en --platform youtube|instagram` (about 90 s each).
