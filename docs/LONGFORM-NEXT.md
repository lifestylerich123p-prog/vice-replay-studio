# Next long-form guide after the shops guide (research, Dec 8 2026)

Decision basis: owner Dec 8 (decision longform-autonomy-dec8): long videos are produced autonomously as useful,
searchable guides inside the channel strategy and publish only through the long-form gate (`python -m studio.longform`).
This note picks the second guide from audience demand and our own performance. Numbers are read from our files and the
YouTube API on Dec 8; nothing below is an estimate presented as a measurement.

## What our long videos actually did (YouTube Data API, public view counts, Dec 8)
| Video | Length | Published | Views |
|---|---|---|---|
| Unlock time in every time zone | 2:27 | Nov 17 | 297 |
| New Zealand trick | 1:42 | Nov 17 | 106 |
| Not enough space / SSD | 1:58 | Nov 19 | 25 |
| Trivia, 50 facts (13:45) | 13:45 | Nov 25 | 8 |
| ATM robbery step by step | 1:51 | Nov 26 | 6 |
| 12 secrets on the official map | 2:21 | Nov 27 | 4 |
| six others (first week, Black Friday, length, beginner tips...) | 1:36-2:13 | Nov 16-22 | 0-8 |

Reading: the only long videos with real views were tied to the launch moment (unlock time, NZ trick); evergreen
tutorials got almost nothing from browse. A long guide has to be the *destination* of Shorts that already pull
(Related video, playlist, pinned comment wording) and match a phrase people type. That is why the shops guide leads
with "GTA 6 Shoe Store" (2,324 + 787 views from those two search phrases alone, content/learn/search-terms.json).
n = 13 videos, so this is a pattern, not a proof.

## Candidates scored on demand + our performance
| Cluster | Audience demand (our data) | Our Shorts in the cluster (views at age) | Risks |
|---|---|---|---|
| **Vehicles: keep, register, trackers, mod, sell** | Top recurring YouTube suggestion in topic-backlog.json: "gta 6 how to remove advanced tracker" (5 days, 10 hits); also "how to drift" (5 days, 10), "unlock advanced tracker" (5 days); oppscore `vehicle-ownership` EN score 80 (search 0.8), the highest EN score | Ultimate Edition cars 1,361 at 72 h (EN 72 h median 245 = 5.6x); mod shops 351 at 86 h; Paul Walker car 303; keep a stolen car 136 at 96 h; car dealership + sell cars Shorts booked (Dec 10 / Dec 16 per LONGFORM-PILOT-VEHICLES.md) | Sources disagree on when advanced-tracker registration unlocks (Randy's Mamba GT, Chapter 3, vs Chapter 4 / 15 Wish List cars at game8): the video must state the disagreement. The Moses "too close to his garage" line is in cut-claims.json: don't use it |
| Money: ATMs, banks, jewelry | "earn money", "rob big banks", "rob jewelry store", "into vaults" (5 days each) | bank vault + sell jewelry Shorts; our ATM long tutorial: 6 views | ad-safety (robbery/violence early), "cartel heist" is a story mission (spoiler), the ATM long video already underperformed |
| Safehouses / property | oppscore READY but search 0.45 | "Can you buy houses" Short booked | low search signal |

## Recommendation: the vehicles guide is next
- Working title (search phrase first, under 60): **"GTA 6 Advanced Tracker: How to Keep, Register and Sell Cars"**
  (59). Alternatives: "GTA 6 Cars Guide: Remove the Tracker, Mod and Sell" (50) · "GTA 6 Vehicle Ownership:
  Everything You Need to Know" (52, the pilot's title).
- Start from the Nov 29 pilot package (episodes/drafts/gta6-vehicle-ownership-guide.json: 10 chapters, claims ledger,
  thumbnails). Its old hold (Dec 4 review + gameplay clips) belonged to the superseded long-form hold; the Dec 8 rule
  needs original visual explanations, which our cards + official Ultimate Edition car screenshots + the official map
  give (the shops guide is the same format).
- Changes before production: lead with the tracker answer (the biggest question), a "which tracker / what to do" card,
  the chapter disagreement said aloud, Moses line re-checked against cut-claims.json, `python -m studio.sources`
  re-run (every claim re-read within 2 days of the slot), counted link to /guides/gta-6-stolen-cars-guide/
  (`/v/<topic>-yt-en/`), playlist "GTA 6 Map: Where to Find It".
- Carry over from the shops guide's final review (review 4, docs/LONGFORM-GUIDE-SHOPS.md): first narrated word
  within 1 s (no 3.2 s sting), the place name in every map card's top label, key spoken tips also as on-screen lines,
  no background reused between the opening and a later card. Check these before the independent review.
- Slot: 7:00 AM ET, Tue Dec 15 (one week after the shops guide so its 72 h checkpoint on Dec 12 is clean, and the day
  before the EN sell-cars Short so that Short can point at it). Gate: `python -m studio.longform check`, a fresh
  independent review of the exact file, then `studio.approvals evaluate --item main`.
- Feeder Shorts for its Related video (owner action after upload): Ultimate Edition cars, mod shops, keep a stolen
  car, Paul Walker car, car dealership, sell cars.
- Judge it at 24 h / 72 h / 7 d on Related-video and search traffic and watch time (studio.guidelaunch), not on browse
  views, against the shops guide.

Sources: content/learn/search-terms.json (Nov 10-Dec 8), content/learn/topic-backlog.json, content/learn/growth-audit.json
(Dec 8), `python -m studio.oppscore`, `python -m studio.sources lookup advanced tracker`, YouTube Data API videos.list (Dec 8).
