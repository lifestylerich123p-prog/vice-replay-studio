# Why YouTube sends almost no website visits (investigation, Dec 20, 2026)

Owner Dec 20 (decision `dec20-ops-directive`, part 4): "Investigate why YouTube sent only 2 site visits. Improve
relevant calls to action and affiliate conversion tracking." Read-only investigation; numbers from
`python -m studio.funnel`, `python -m studio.webcampaigns` and the YouTube Data API, read Dec 20.

## What the data says (week Dec 13-19, ET)
- Website: 147 visits, 227 page views. YouTube: **2 visits with a YouTube referrer + 1 tap on a counted /v/ link** from
  a video or channel page. Instagram's bio link alone: 17 likely-human taps in its first 7 days.
- Every YouTube link placement since Nov 29 (channel descriptions EN + ES, long-tutorial descriptions, Shorts
  descriptions, the vehicles guide's pinned comment): **0-1 likely-human clicks each**. Their 2-5 "raw" hits are
  link-preview scanners (`studio.webquality`), not people.
- On-site affiliate clicks: Amazon 0, Razer 0 out of 31 buying-guide page views (our own count via /e/aff/ and
  /e/affrz/, live on /gear/, /es/equipo/, the deals and gift guides: checked in the page source today, so this 0 is
  measured, not a broken counter). Amazon's side (clicks, ordered, earnings) is not available until a report export
  is imported (`python -m studio.revenue report`).

## Why (structural, not a broken link)
1. **Shorts can't send traffic.** Links in Shorts descriptions and comments aren't clickable, and almost all our
   YouTube views are Shorts. The only tap out of a Short is **Related video**, which can only point to another
   YouTube video and is set in YouTube Studio by hand (no API).
2. **The videos that can carry clickable links have tiny audiences.** The English long guides with counted links have
   46 views (progress tracker tutorial i8oDacRQUK8), 5 (shops guide bE_jtmXjhaY) and 5 (vehicles guide 8r0zwaZrGd4);
   the Spanish tutorial dsulSfhR5TY has 6. Even a good click rate on 60 views is about 1 visit.
3. **Channel description links are rarely seen.** Viewers reach the About text far less often than the header links
   under the channel name. Those header links are set only in YouTube Studio (owner, OWNER-TODO #7, still open).
4. **Buying pages get views but no clicks yet.** 31 views of affiliate guides and 0 clicks in a week is too small a
   sample to judge (n < 100). It's also a sign the picks aren't what visitors came for (they came for the map and
   tracker).

## What improves it, ordered by expected effect (all within the current rules)
| # | Step | Who | Why |
|---|---|---|---|
| 1 | Related video on the highest-view Shorts -> the matching long guide (OWNER-TODO #6) | owner, YouTube Studio, ~1 min each | the only tap out of a Short; turns Shorts views into long-guide views, which carry clickable links |
| 2 | Channel header links EN + ES to counted paths (OWNER-TODO #7) | owner, ~3 min | header links are visible on every channel visit; descriptions aren't |
| 3 | English rare-car locations long guide (in production, long-form gate, 7:00 AM ET) with a counted /v/ link in the description + our first comment, and Related video from the Jugular and Toros Shorts to it | us + owner (Related video) | a guide people search for, fed by Shorts that already rank on the same search phrases |
| 4 | Spoken/on-screen typed path test ("every spot: vicereplay.com/map") on map Shorts, never in every Short | us, AFTER the route-card experiment (no second English format change during that test) | typed paths /map and /mapa are counted; measures whether a Short mention moves visits at all |
| 5 | Affiliate tracking: import the Amazon Associates report each week (owner exports it; `studio.revenue report`). Optional: separate Amazon tracking IDs per placement (gear, deals, gift guide), created by the owner in Associates Central | owner + us | today we see our click count but not Amazon's clicks or orders, so a working page and a dead one look the same |

Not proposed (rules): no affiliate links on new pages or next to the map (licensing hold), no website mention in every
Short, no paid promotion, no link in a Shorts description presented as clickable.

## How we measure it
`python -m studio.funnel` weekly: YouTube-referrer visits + counted /v/ taps (target: above 10 a week once #1-#3 are
in place), likely-human only, taps never called people. Each new placement is logged with
`python -m studio.webcampaigns place` and read at 24 h / 72 h / 7 d.
