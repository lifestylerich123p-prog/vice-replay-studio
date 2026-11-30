# vicereplay.com roadmap (owner Nov 28: "a useful standalone GTA 6 resource")

The 5:13 AM helper run builds ONE item per day from the top of this list on its own branch (site files + tools/,
tests for any code), marks it done here with the date, and the 1 PM run merges, runs `python -m studio.sitecheck
--live` and publishes. Every fact on the site: 2+ sources or official; unconfirmed items labelled; EN + ES together;
no thin or duplicate pages; affiliate links only where relevant, disclosure first, no typed prices.

Already done (don't rebuild): interactive map with search, category filters, counts, "next unfound" and found/unfound
progress (EN + ES); FAQPage structured data; canonical + reciprocal hreflang; sitemap + sitemap-es.xml; IndexNow;
automated checks (studio.sitecheck: links, canonical, hreflang, sitemap, affiliate, secrets, cut claims, uptime).

<!-- Nov 30: statuses re-verified against the live site (audit finding F1). The 5:13 AM helper builds only rows marked `todo`; `live`/`partial` rows are never rebuilt. -->
| # | Item | Why (evidence) | Status |
|---|---|---|---|
| 1 | Site-wide search box (EN + ES): static JSON index of guides + map pins, small vanilla JS, no tracking | Search Console queries are specific ("ps5 pro fps", "shoe store"): help visitors land on the answer | partial: card filter on /guides/ and /es/ + separate map search live; the unified search is backlog item `unified-search` (content/learn/dev-backlog.json): main chat builds it, helpers don't |
| 2 | Related guides block at the end of every guide (same category first, then EN/ES pair) | internal links help ranking + session depth | done (block since Nov 24; Nov 29: ranked by shared cluster first (content/learn/clusters.json), and studio.sitecheck warns about orphan / weakly linked pages: 0 orphans; the 3 weak launch-week archive pages now link each other with a "More from launch week" row: 0 weak) |
| 3 | BreadcrumbList + VideoObject structured data (guides that embed one of our videos) | richer results for "where is X" queries | **live** (verified Nov 30: BreadcrumbList on 71 guide pages EN+ES, VideoObject on 7 pages; `page()` + `video_ld()` in tools/site_guides.py) |
| 4 | Vehicle database page (EN + ES): official Rockstar car names from media/official, class, where to get/sell (Moses, Port Gellhorn), only sourced facts | "gta 6 cars" demand; affiliate-free useful page | partial: 6 sourced vehicle records live in the tracker (site/vehicles.json, `vehicle_table()`); more records only with sources. Licensing hold: no NEW commercial use of official screenshots |
| 5 | Completion tracker upgrade: per-category % and a "copy my progress" export (localStorage only, no accounts) | map is our most useful page | **live** (Nov 29: per-category %, "what's left", JSON export/import on /progress/ + /es/progreso/; GitHub Actions functional check tests persistence/export/import every 6 h) |
| 6 | Image weight pass: lazy-load + width/height on every img, WebP where smaller | mobile speed (no real-user data yet: Cloudflare token missing) | **live** (verified Nov 30: every <img> on guide pages has width/height; Nov 29 audit: 148 images with width/height + alt; fonts self-hosted) |
| 7 | Side-activity guides (no story spoilers): fishing, hunting, ATMs, fences, safehouses | tutorial share 25%; searchable | partial: ATM robbery, stolen cars (fences), clothing + shoe stores live; fishing/hunting/safehouses only with 2+ sources (backlog `es-player-guides` + research ranking) |
| 8 | Spanish homepage + map page review: natural LatAm Spanish, Spanish search phrases in titles/H1s | 0 Spanish impressions in 28 days | todo (Nov 29 technical pass clean: 31 ES pages, all in sitemap-es.xml, lang=es, self canonical, reciprocal hreflang where an EN pair exists, every page linked 2+ times, no English leftovers except English source titles. Still 0 ES impressions: content/ranking, not a block. Indexing unknown until the owner checks Search Console > Pages) |
| 9 | Gift guide post-launch refresh (Mon Nov 30 gear run): monitors, headsets, controllers, storage, TVs, capture; verified specs/compatibility, no prices, expired deals out, + a sourced "how to gift GTA 6" FAQ | queries "gta6 gifts" (pos ~10), "gta vi gift", "how to gift someone gta6"; 111 impressions, 1 click in 28 days | todo (Mon) |
| 10 | Characters page post-launch wording (title, desc, lede, "what we don't list": story characters = spoilers; voice actors only when officially credited) | 53 impressions, 0 clicks, pos 7.9; old title said "every one confirmed" | done Nov 29 |
