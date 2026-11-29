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
The owner chose to post these two directly (Nov 29). The gate path still works for future promos: `python -m
studio.approvals evaluate episodes/<slug>.json --at "<free slot>"`; English slots are booked through Dec 18 and a promo
never displaces an approved, numbered Short.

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
