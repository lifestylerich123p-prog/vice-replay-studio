# Long-form performance: baseline and how each guide is judged (Dec 8, 2026)

Owner Dec 8: "Evaluate long-form performance through watch time, retention, subscriber conversion, website arrivals and
actual monetization results." Everything below is read from YouTube Analytics (English channel, `studio.videoroute`
reporter), the website store (`studio.webcampaigns`, Cloudflare) and imported revenue reports (`studio.revenue`).
Unavailable data is written as unavailable, never as 0.

## Baseline: the 11 public English long videos so far (Nov 16 - Dec 5, Analytics data through Dec 5 PT)
| Measure | Value | Note |
|---|---|---|
| Views | 469 | 297 of them on one launch-moment video (unlock time) |
| Watch time | 152 minutes | 19 s per view on average |
| Retention (average view %, view-weighted) | 35.5 % | 1:40-2:30 videos 26-51 %; the 13:45 trivia video 17.8 % |
| Subscriber conversion | 0 gained, 0 lost (0 per 1,000 views) | no long video has gained a subscriber yet |
| Where views came from | YouTube search 73 %, subscribers 19 %, Related video 3 %, external 2 %, Shorts links 1 % | 455 views with a source |
| Website arrivals from the description links | 1 likely-human click in 7 days (tracker link on the Nov 30 tutorial); the other placements 0 likely human (2-3 raw each, scanners) | `studio.webcampaigns`, likely-human vs raw |
| Monetization | none possible on YouTube: the channel is not in YPP and may not apply while the Take-Two licensing request is unanswered (decision licensing-hold); no affiliate links on YouTube (not a listed Associates property) | site-wide money only from imported reports: Amazon and Impact exports not imported yet = "Not available" |

Per video (views / minutes / average view % / net subscribers): unlock time 297 / 82 / 32 % / 0 · New Zealand trick
106 / 38 / 45 % / 0 · SSD "not enough space" 25 / 6 / 33 % / 0 · tracker tutorial 14 / 10 / 45 % / 0 · trivia 13:45
8 / 9 / 18 % / 0 · ATM robbery 6 / 4 / 44 % / 0 · 3-day unlock 5 / 1 / 26 % / 0 · 12 map secrets 4 / 2 / 51 % / 0 ·
Black Friday 3 / 0 / 29 % / 0 · first week 1 / 0 / 1 % / 0 · twice as long 0.
n = 11, mixed ages (lifetime to date), so this is a baseline, not a comparison at matched ages.

## What it says (pattern, not proof)
- Search is what works for our long videos (73 % of views). Titles that start with the phrase people type are the main
  lever; browse barely shows our long videos yet.
- Retention is fine for 2-minute guides (about a third to a half watched) and poor for the 13:45 format: keep guides
  2-4 minutes, one question per chapter.
- Related video from Shorts has been tiny (15 views) because almost no Short pointed at a long video until Dec 7.
  The shops guide is the first long video with six feeder Shorts (OWNER-TODO #24); the storage video (MIvka1jBpJ0)
  got its Related-video Shorts on Dec 7, after this data window.
- Long videos haven't converted to subscribers or to website visits yet. The money side is closed on YouTube until
  the licensing answer; the website (Amazon on vicereplay.com only) is the only revenue path, and it is measured only
  from imported reports.

## How the shops guide (and the vehicles guide) is judged
At 24 h / 72 h / 7 d from the moment YouTube reports it public (`studio.guidelaunch --due --save` in the 1:05 PM report,
which calls `studio.videoroute`; windows Analytics hasn't finished are "pending"):
| Measure | Read from | Bar to call it better than the baseline |
|---|---|---|
| Watch time | estimatedMinutesWatched | above the baseline's best non-launch video (New Zealand trick: 38 min lifetime) by 7 d |
| Retention | averageViewPercentage | 40 % or more (baseline 35.5 %) |
| Subscriber conversion | subscribersGained - subscribersLost per 1,000 views | any net gain (baseline 0) |
| Shorts -> guide | RELATED_VIDEO detail naming the 6 feeder Shorts + those Shorts' views | any RELATED_VIDEO views from them after OWNER-TODO #24 |
| Search | YT_SEARCH share + search terms | search stays the largest source |
| Website arrivals | guide-page arrivals (guidelaunch page lines) + /v/map-yt-en/ likely-human clicks (shared with the Nov 30 tutorial) | likely-human clicks above the 1-in-7-days baseline |
| Money | `studio.revenue` (imported Amazon / Impact exports only) | reported site-wide, never attributed to a video |
Small numbers are read as small numbers: no verdict on a format from one video (lesson rule), and no claim that the
guide caused a site-wide change without per-path evidence.

Sources: YouTube Analytics reports (channel==MINE, dimensions video and insightTrafficSourceType, Nov 14 - Dec 8, data
through Dec 5 PT); YouTube Data API videos.list (Dec 8); content/learn/web-campaigns.json; `python -m studio.revenue report`
(Dec 8); rights/licensing-requests.json.
