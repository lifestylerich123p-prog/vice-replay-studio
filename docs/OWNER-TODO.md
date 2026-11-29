# Owner-only tasks: one list (updated 2026-11-29, in the owner's priority order)

Only things the system cannot do itself (no access, owner login, or a decision). Nothing here is marked done until
it's verified. The 1 PM report repeats this list only on Sundays or when something changes. Everything else runs on
its own.

| # | Task | Why it matters | How (steps) | Status |
|---|---|---|---|---|
| 1 | Allow the research sites (one change) | Direct reading of sources: without it every gameplay claim rests on search summaries; the request I sent on Nov 29 was rejected by the environments service (nothing changed) | Cloud environment menu in the session title bar → **vice-replay-studio** → Edit → Network access (Limited) → Allowed domains, add: `rockstargames.com`, `www.playstation.com`, `blog.playstation.com`, `www.xbox.com`, `news.xbox.com`, `www.gamesradar.com`, `www.pcgamer.com`, `www.ign.com`, `www.shacknews.com`, `www.gamerguides.com`, `www.gtabase.com`, `gtabase.com`, `games.gg` (keep "Allow package managers" ticked; `www.rockstargames.com` + `support.rockstargames.com` are already there). Docs: https://code.claude.com/docs/en/cloud-environments#network-access | not done |
| 2 | Submit `sitemap-es.xml` in Google Search Console | 31 Spanish pages, 0 Spanish impressions in 28 days; Google may not have them all yet | docs/SEARCH-CONSOLE-STEPS.md step 1 | not verified |
| 3 | URL inspection + "Request indexing" for `/es/`, `/es/guias/mapa-gta-6/`, `/guides/gta-6-characters/` (retitled Nov 29), `/guides/gta-6-gift-guide/` (after Monday's refresh) | the only way to know if a page is indexed; we never claim indexing without it | docs/SEARCH-CONSOLE-STEPS.md step 2-3 | not verified |
| 4 | Set "Related video" on the public Shorts listed (19 on Nov 29: 14 EN, 5 ES) | viewers get a next answer on the same subject (subscriber conversion) | content/learn/related-videos.md: do the NEW rows, then tell the main chat "related videos done" | not done |
| 5 | Cloudflare read-only analytics token | visitors, returning visitors and /v/ clicks from our videos are unmeasurable without it | docs/WEBSITE-ANALYTICS.md "Cloudflare token: exact minimum" (Account Analytics: Read only; saved as an environment secret, never in chat) | not done |
| 6 | Instagram insights | Reel reach/plays: studio.ig_stats reports what the current token allows; anything missing shows "unavailable" | only if the 1 PM report says a permission is missing: reconnect the Instagram app with insights access | check report |
| 7 | One gameplay capture session (the one plan) | real footage upgrades 18 booked Shorts and lets facts be checked visually | Drive "Gameplay Drop Zone" > "✅ Gameplay capture plan (the one list, Nov 29)" (same as rights/gameplay-capture-plan.md): 18 clips in route order, 45-60 min; the 15-minute version (A1, B4, B5, C1, E1) covers the Shorts due Dec 1-3; radio/music off | not done |
| 8 | Pin our comment on new Shorts | the API can post our comment but can't pin it | YouTube Studio → Comments → our comment → Pin (Shorts since Nov 27; content/learn/our-comments.json lists them) | ongoing |
| 9 | Bing Webmaster (optional, free) | second search engine's data | docs/BING-WEBMASTER-STEPS.md (Windsor is on its free Trial; never upgrade) | optional |
| 10 | Decision: Windsor after its trial | Search Console + TikTok data come through Windsor's free Trial; when it ends they may stop | nothing now; if data stops, the report says "unavailable" and asks once | info |

Not owner tasks (done automatically): publishing through the gate, comments, Instagram queue, TikTok files, site
updates, fact re-checks, research, playlists for clusters with 3+ public Shorts.
