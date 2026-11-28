# vicereplay.com roadmap (owner Nov 28: "a useful standalone GTA 6 resource")

The 5:13 AM helper run builds ONE item per day from the top of this list on its own branch (site files + tools/,
tests for any code), marks it done here with the date, and the 1 PM run merges, runs `python -m studio.sitecheck
--live` and publishes. Every fact on the site: 2+ sources or official; unconfirmed items labelled; EN + ES together;
no thin or duplicate pages; affiliate links only where relevant, disclosure first, no typed prices.

Already done (don't rebuild): interactive map with search, category filters, counts, "next unfound" and found/unfound
progress (EN + ES); FAQPage structured data; canonical + reciprocal hreflang; sitemap + sitemap-es.xml; IndexNow;
automated checks (studio.sitecheck: links, canonical, hreflang, sitemap, affiliate, secrets, cut claims, uptime).

| # | Item | Why (evidence) | Status |
|---|---|---|---|
| 1 | Site-wide search box (EN + ES): static JSON index of guides + map pins, small vanilla JS, no tracking | Search Console queries are specific ("ps5 pro fps", "shoe store"): help visitors land on the answer | todo |
| 2 | Related guides block at the end of every guide (same category first, then EN/ES pair) | internal links help ranking + session depth | todo |
| 3 | BreadcrumbList + VideoObject structured data (guides that embed one of our videos) | richer results for "where is X" queries | todo |
| 4 | Vehicle database page (EN + ES): official Rockstar car names from media/official, class, where to get/sell (Moses, Port Gellhorn), only sourced facts | "gta 6 cars" demand; affiliate-free useful page | todo |
| 5 | Completion tracker upgrade: per-category % and a "copy my progress" export (localStorage only, no accounts) | map is our most useful page | todo |
| 6 | Image weight pass: lazy-load + width/height on every img, WebP where smaller | mobile speed (no real-user data yet: Cloudflare token missing) | todo |
| 7 | Side-activity guides (no story spoilers): fishing, hunting, ATMs, fences, safehouses | tutorial share 25%; searchable | todo |
| 8 | Spanish homepage + map page review: natural LatAm Spanish, Spanish search phrases in titles/H1s | 0 Spanish impressions in 28 days | todo |
