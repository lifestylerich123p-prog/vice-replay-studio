# Why our tracked video links have 0 likely-human clicks (Nov 30, 2026)

Owner, Nov 30 ("RESEARCH ACCESS AND GROWTH CORRECTIONS" #6): investigate why tracked video links generated zero
likely-human clicks. Data: content/learn/web-daily.json (Cloudflare, per-minute rows), `python -m studio.webquality`,
`python -m studio.webcampaigns`. Visits are arrivals, not people; correlation only.

## What the data shows
- 137 per-minute rows touch our short links or social landing pages; **79 (58%) look automated**: they arrive within
  a minute of a link being placed, from the same few desktop clients (Chrome on Windows, Pakistan/Belgium/US), often
  2-3 hits in the same minute on several links at once. That is link scanning (platform previews, safety checks,
  crawlers), not viewers.
- Every tracked YouTube placement (channel description links, the two long tutorials' description links, the Short
  links) is at **0 likely human / 2-3 raw** at 24 h.
- Real arrivals do exist elsewhere: Google search sent 46 visits in the last 7 complete days, and Instagram's in-app
  browser opened /links/ at spaced-out times from US phones (bio link), which looks human.

## Why (ranked by evidence)
1. **Shorts links aren't clickable.** YouTube removed clickable links from Shorts descriptions and comments (2023), so
   the `/v/<slug>/` link under a Short can only be typed by hand. Almost all our views are Shorts, so this alone
   explains most of the zero. The one clickable element on a Short is **Related video** (owner-only in Studio; 23 rows
   waiting in content/learn/related-videos.md).
2. **The clickable placements have almost no audience.** Long-video description links are clickable, but the English
   tracker tutorial had 4 views at 6 h and the Spanish one 0; the English channel has 15 subscribers, so channel-page
   links are seen by very few people.
3. **Instagram captions aren't clickable** (bio link only); TikTok has no website link yet.
4. **Automated hits hide the small real signal** in raw counts, which is why we report likely-human separately.

## What we do about it (no new features; uses what exists)
- Owner checklist item 1 (Related video on Shorts, tracker promos first) and item 2 (channel links): the only
  clickable routes from Shorts (docs/OWNER-TODO.md).
- Short links stay in descriptions only where a viewer can type them: short typed paths (/map, /mapa, /track,
  /progreso) are already counted; spoken/on-screen mentions only in tutorials, never in every Short.
- Search is the channel that already works: the 12 new guides target questions people type (measured with
  `python -m studio.guidelaunch`).
- Re-check at 72 h and 7 d: if Related video is set and still 0 likely-human clicks, the next suspect is the
  long tutorials' reach, not the links.
