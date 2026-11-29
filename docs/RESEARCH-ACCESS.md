# Research sources: what works from our environment (checked Nov 29, 2026)

Respect each platform's terms, the environment's network rules and API limits; never work around a block.

| Source | Status | Use |
|---|---|---|
| YouTube search suggestions (suggestqueries.google.com, client=youtube) | WORKS, free | studio.topicscan: player questions EN/ES (daily) |
| YouTube Data API (our key/tokens) | WORKS, quota-limited (search = 100 units) | competitor videos, outliers (studio.competitors, Sunday scout), our analytics |
| Google News RSS (news.google.com/rss) | WORKS, free | studio.radar, studio.patchwatch, oppscore freshness |
| Google Search Console (Windsor, read-only) | WORKS | our search queries/pages, CTR, EN vs ES |
| Our comments + competitor top comments (YouTube API) | WORKS | studio.replies, studio.comment_insights -> topicscan |
| Web search tool (Claude) | WORKS (costs Claude usage) | fact verification, 2+ sources; use for verification, not bulk discovery |
| rockstargames.com | PARTLY: pages load but newswire is client-rendered (no text) | official media downloads; patch notes via support site are blocked |
| vidIQ (existing authorized account) | 0 credits until Dec 15, 2026 (150 renewable) | keyword research after the reset, within the free allowance |
| Bing Webmaster Tools | NOT CONNECTED (owner: connect Bing Webmaster in Windsor, read-only, optional) | Bing queries/clicks |
| Reddit, Google Trends, Google web autocomplete, Bing/DuckDuckGo autocomplete, GTAForums, GTABase, YouTube RSS feeds, support.rockstargames.com, playstation.com | BLOCKED by the environment's network rules | not used; an owner could allow specific hosts in the environment settings if needed |
