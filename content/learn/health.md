# System health (2026-12-05 00:30 UTC, `python -m studio.doctor`)

- 🔴 Booked EN short gta6-thrax-location (Sun 6:00 PM) isn't ready: not rendered. Re-render it now
- 🟡 No map Short booked on 2026-12-06 (owner Nov 25: at least one map video a day): move one in from a day with two or more, or make a new "where is X" Short
- 🟡 Learner is 3.3 days old (last refresh Dec 1): run python -m studio.learn --mine so the scorecard sees the new Shorts
- 🟡 Website: deal prices last checked Nov 30 (5 days ago): re-check DEALS in tools/site_guides.py
- 🟡 Website: live updates page: newest line is from Nov 30, 3 PM ET (5 days ago): add today's news to site/live.json
- 🟡 No daily run on GitHub today (no claude/daily-2026-12-04 branch): check the helper session's messages (FAILED PUSH / BLOCKED preflight) and its .runsafe/state.json; its local commits are pushed by python -m studio.runsafe recover on the next run
- 🟢 YouTube connection works
- 🟢 Map series numbers match the schedule
- 🟢 YouTube keys from Nov 22 (Google app in production: no 7-day expiry)
- 🟢 Spanish channel (Vice Replay en Español) connection works
- 🟢 Every recent public upload has our comment
- 🟢 Instagram @vice.replaytv works (66 posts, 38 followers; 3/100 posts used today)
- 🟢 Website is up
- 🟢 Website check: 308 pages, links/canonical/hreflang/sitemap/affiliate OK
- 🟢 Disk: 20.3 GB free
