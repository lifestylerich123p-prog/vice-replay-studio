# If Claude's weekly usage runs out before Sunday (Dec 16-20, 2026)

Owner Dec 16: "PREPARE EVERYTHING IN CASE WE RUN OUT OF WEEKLY USAGE BEFORE SUNDAY". Decision `usage-out-prep-dec16`.
The weekly allowance resets Sunday about 6:00 AM ET (same weekly cycle as the Dec 6 reset). Nothing here weakens a gate.

Owner Dec 16 8:30 AM: the 5:13 AM daily helper (new Shorts production) is PAUSED until the reset to save usage;
a reminder re-enables it Sun Dec 20 6:20 AM ET (next run Mon Dec 21). Every slot through Sunday is already booked.

## What keeps working with no Claude at all
- **YouTube**: every Short already uploaded and scheduled publishes by itself at its slot (YouTube does it, not us).
  Check in YouTube Studio > Content > the "Scheduled" ones.
- **Website** vicereplay.com stays up (static site). GitHub Actions keep checking it every 15 min (uptime) and daily
  (SSL, links, sitemaps); a problem opens a GitHub issue `site-down` / `site-check`.
- The ops heartbeat may open an issue saying a scheduled job left no log line: expected during an outage, nothing to do.

## What pauses until Claude is back
- Fact re-checks + uploads of the next Shorts (the 2:04 AM and 3:45 AM runs), so later days are not scheduled.
- The first comment on each newly public Short, Instagram Reels (the queue waits and catches up within the 4/day cap),
  the 1:05 PM report, the Spanish director, new reserve production, the daily website line.

## What actually happened, Dec 17-19 (lesson L-silent-worker-outage, repeat #1)
Claude stopped after Dec 16 (~2:40 PM ET) and came back at the Dec 20 reset. The pre-uploads worked: all 8 Dec 17-18
Shorts published on time. All 4 Dec 19 slots were missed, because the 2-day fact re-check rule (unchanged) caps how far
ahead a Short can be uploaded: an outage longer than ~2 days always leaves gaps. Recovery on Dec 20: the missed Shorts
were never posted late; after a fresh fact re-check they moved to the next FREE slots (Mon Dec 21), nothing displaced.
Prevention (recommended, owner to confirm): when the weekly allowance is running low before Friday, pause discretionary
work first (5:13 AM helper, research, extra reports) and keep the 2:04 AM and 3:45 AM runs alive until the reset.

## How far YouTube is covered, by when Claude stops
Until the reset, the 3:45 AM run uploads Shorts up to 72 h ahead (temporary, `python -m studio.spend horizon`; it
switches itself off at the reset). Facts must still be re-checked within 2 days of each slot, so each night schedules
one more day:

| Claude stops... | Shorts already scheduled on YouTube through |
|---|---|
| before Wed Dec 16, 3:45 AM | Wed Dec 16 (all 4 slots already scheduled) |
| after the Wed 3:45 AM run | Thu Dec 17 + Fri 6 PM EN (Fri's other 3 being re-checked and uploaded today) |
| after the Thu Dec 17 3:45 AM run | Sat Dec 19 |
| after the Fri Dec 18 3:45 AM run | Sun Dec 20 (whole day) |

Every slot through Sunday is booked (EN 8:00 AM / 6:00 PM, ES 12:30 PM / 7:00 PM). Monday Dec 21 is handled by the
normal runs after the reset.

## Website while Claude is out (re-checked Dec 16, 9 AM ET)
- Nothing to do. vicereplay.com is a static site on Cloudflare and changes only when we release, so nothing on it
  changes or breaks from our side while Claude is out. Dec 16: key EN/ES pages, map, /progress/, /gear/,
  /es/equipo/ and the sitemap all load; SSL valid to Jan 15, 2027 (Cloudflare renews it); domain 336 days; 102
  sitemap pages; 0 stale phrases on the live pages; uptime/daily/heartbeat checks all green; no open issues.
- If GitHub opens a `site-down` issue, it's on Cloudflare's side: it closes by itself on recovery, no repo change.
- Dated content is written to stay true: the deals page says prices were checked "on December 14" and is due for its
  next review Dec 21 (after the reset). The live-updates page's newest line is Dec 11 (no verified news since): fine.
- Affiliate emails (Amazon, Razer/Impact): just keep them; the daily mail check resumes after the reset. Razer links
  show only on /gear/ and /es/equipo/ and can wait a few days.

## TikTok (you post by hand)
Branch `tiktok-files`, folder `v/`: `v/POSTING-LIST.md` lists every file through Sunday with its caption and time.
Post a file only after its YouTube Short is public (same title); if that Short was held or replaced, skip it.

## If something looks wrong while Claude is out
In YouTube Studio open the scheduled video and set it to **Private** (nothing is deleted; the system reconciles it
later, never re-uploads automatically).

## After the reset (Sunday ~6 AM ET)
Scheduled jobs resume at their next time on their own. To catch up sooner, send any message in the main chat
("resume"): it runs `python -m studio.wakeup`, `python -m studio.approvals verify`, posts missing first comments,
drains the Instagram queue within the cap and uploads Monday's Shorts through the gate. Duplicate guards prevent any
double post. The weekly consolidated report still runs Sunday 8:23 PM ET.
