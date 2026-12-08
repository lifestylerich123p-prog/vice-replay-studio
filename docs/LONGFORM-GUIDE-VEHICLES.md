# Long-form guide #2: vehicles and the Advanced tracker (Tue Dec 15, 7:00 AM ET)

Owner Dec 8 ("Excellent progress"): "Proceed with the vehicles and advanced tracker long-form guide for December 15."
Authority: decision longform-autonomy-dec8 (production needs no per-video approval; publishing only through the
long-form gate). Topic choice and demand: docs/LONGFORM-NEXT.md. Performance bars it is judged against:
docs/LONGFORM-PERFORMANCE.md.

## Package
- Episode: `episodes/gta6-advanced-tracker-guide.json` (12 segments, 16:9, lettering cards + one official-map zoom).
- Title: "GTA 6 Advanced Tracker: How to Keep, Register and Sell Cars" (59 characters). Alternatives:
  "How to Keep Stolen Cars in GTA 6 (All 3 Trackers)", "GTA 6 Cars: How to Register Advanced Tracker Cars".
- Opens on the answer: no 3-second intro sting (`"intro": false`, new episode option, review-4 carry-over "first word
  within 1 s"); the kinetic hook card carries the title.
- Chapters: the first render lost "What an Advanced tracker does" and "Pay 'n' Spray" (each under 10 s after the
  previous chapter, so YouTube's rule dropped them silently). Fixed by merging: "Three trackers (and what Advanced
  does)" and "Moses (Ch 2) and Pay 'n' Spray (Ch 3)", with `"chapter": false` on the short sections; the renderer now
  prints a WARNING for any dropped chapter (`youtube_chapters`, tests/test_chapters.py).
- Description: one line per step, the timing disagreement stated, counted link `/v/vehicles-yt-en/` (first use of that
  path, so its clicks are attributable to this video), sources by name, no affiliate links (licensing hold), no
  sponsor text.
- Pinned-comment text: "Which car are you keeping first? Reply 🚗 with its name (full guide: vicereplay.com/v/vehicles-yt-en/)".
- Playlist: "GTA 6 Map: Where to Find It".
- Thumbnails: A "ADVANCED TRACKER / how to keep any car" on an official car-collection screenshot; B "KEEP ANY CAR /
  3 trackers explained".

## Claims ledger
20 material claims, every one CORROBORATED (2+ independent sources read directly; `studio.sources`: no blockers).
67 quotes re-read on the live pages Dec 8 (`studio.sourcecheck episode --apply`: 67/67 found). Reused verified claims
carry `reused_from` (gta6-keep-stolen-car, gta6-car-dealership, gta6-sell-cars-where, gta6-buy-houses). New direct
reads: GTABase tracker + personal-vehicle guides, Shacknews tracker article, PowerPyx advanced-tracker guide,
GamesRadar+ personal vehicles, Game8 impound guide.

Stated as a disagreement (attributed wording): when Advanced-tracker registration opens. PowerPyx: Randy's missions,
the first in Chapter 3. GTABase and Game8: Chapter 4.

Left out (one source only, or guides conflict): tracker colours; repairing at a gas station before selling; Randy's
location; "15 wishlist cars"; the 8-garage count; registration and recovery fees (GamesRadar+ "significant" vs our
site's "small"); Moses' "stolen too close to his garage" rule (cut claim); mod-shop counts; garage prices.

## Release plan
1. Render, `studio.vice publish`, packet + fresh-context independent review bound to the file's SHA-256
   (`studio.longform review`); fix and re-render until it passes.
2. Sun Dec 13 check-in (scheduled): `studio.approvals factcheck` (facts re-checked within 2 days of the slot),
   `studio.approvals evaluate gta6-advanced-tracker-guide --item main --at "2026-12-15 7:00 AM"`, then the scheduled
   upload (`studio.youtube_upload --approve main --date 2026-12-15 --at "7:00 AM" --title 1`), API read-back, playlist,
   baseline (`studio.guidelaunch --baseline vehicles-guide-2026-12 --end 2026-12-12`), placement record for
   `/v/vehicles-yt-en/`, owner checklist item with the six Related-video links.
3. Tue Dec 15 check-in: verify public, post the comment, set published_at + videos.activated_at, first video readout.

## Feeder Shorts (Related video, owner action after 7:00 AM ET Dec 15)
Public: How to keep a stolen car (ICl4UfUd3eg), Ultimate Edition cars (3ZnShxwD4vQ), mod shops (EhUFepOB3EA), Paul
Walker's car (ChmiOLulOvo). Scheduled before the guide: car dealership (EN Dec 10 6:00 PM), can you buy houses (EN
Dec 14 8:00 AM); their IDs are added at the Dec 13 check-in. Sell cars (Dec 16) and garages (Dec 18) publish after the
guide and can point to it at upload time only through the owner (no API field).
