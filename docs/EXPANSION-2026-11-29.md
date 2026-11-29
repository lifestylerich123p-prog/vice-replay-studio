# Research-backed expansion and audience conversion (owner directive, Nov 29, 2026)

Status of each item. Spend: $0, no Everygen credits, nothing posted, no new permissions or accounts.

| # | Item | Status | Where |
|---|---|---|---|
| 1 | Open map data (fbritoferreira/gta6) | Investigated, pinned (commit a1eda8d8 + file hashes), staged locally, compared with our pins. **Lead source only**: its licence can't cover data it synced from another site or traced from Rockstar's map | docs/OPENDATA-2026-11-29.md, `python -m studio.opendata` |
| 2 | Competitor features (GTABase, GameMapa, ProgressBar, Leonida Tool, GTA6Maps) | Feature-level research from search summaries (sites can't be opened from here); nothing copied | docs/COMPETITORS-2026-11-29.md |
| 3 | Map + tracker | Live: nearest unfound, approximate straight-line route (labelled "not road directions"), guide link per pin, % and "what's left" per category, phone companion mode (keep screen on). Stable pin ids protected by tests; progress stays in the browser | site, tests/test_pin_ids.py, tests/test_progress.py |
| 4 | Long tutorial "How to Track Your GTA 6 Progress — Free Interactive Map" (+ Spanish) | Rendered 1920x1080 with desktop + phone demonstrations, chapters, clickable /v/ links, custom thumbnails, related-video steps. Owner uploads | episodes/gta6-progress-tutorial.json, output/gta6-progress-tutorial/ |
| 5 | Instagram Story link sticker | API can't add stickers (Meta docs), so the owner posts it in the app. Story images EN/ES + steps ready; counted on `/v/tracker-igs/` (+ `-es`), apart from bio taps `/v/ig/`. Counts toward the 4 posts/day | `python -m studio.igstory`, output/ig-story/ |
| 6 | Workers Analytics Engine | Evaluated: free allowance 100k writes/day, not billed today. Draft Worker + local simulation (schema, aggregate-only, origin, size, flood cap) passes; **not deployed** (needs a Workers-edit token we don't have, and the owner's go-ahead) | docs/ANALYTICS-ENGINE-EVALUATION.md, tools/ae-worker/ |
| 7 | Campaign paths | yt-en, yt-es, ig (bio), igs (Story), tt, fb (+ Spanish), owner-test `/v/test-*`, typed /map /mapa /track /progreso | `python -m studio.sitelinks campaigns` |
| 8 | Spanish discovery | Audit: 32 indexable Spanish pages, all with self-canonical, reciprocal hreflang (enforced by studio.sitecheck), html lang=es, listed in sitemap-es.xml (and sitemap.xml; allowed), robots allow, 2+ internal links each. Search Console: no Spanish impressions in 28 days (data to Nov 27): **not yet shown, not proof of non-indexing** (no URL-inspection access) | this file, `python -m studio.sitecheck` |
| 9 | Current promo experiment | Untouched; 24 h / 72 h / 7 d checkpoints run by the scheduled task | content/learn/promo-tracking.json |
| 10 | Lessons | 23 lessons, 2 new (blocked research hosts; open licence ≠ permission); recurrence rate added (reported once lessons are 7+ days old) | `python -m studio.lessons` |
| 11 | Business outcomes | One scorecard: organic search, visits, referrals, Spanish views, tracker interactions, affiliate clicks/orders/commissions, subscriber conversion, first-pass quality, corrections, repeated errors, costs. Unmeasured = "not measured", never 0 | `python -m studio.outcomes` |
| 12 | Protections | Unchanged: release gate, security scan, read-only keys, no paid tools | studio/release.py |

## Spanish discovery: findings and what's next
- Technical setup is sound; nothing to fix in hreflang/canonicals/sitemaps.
- The one Spanish-only page without a pair (`/es/guias/precio-gta-6/`) has no English twin; that's correct.
- The English Game Awards nominations page points its canonical at the full Game Awards page on purpose (near-duplicate).
- Next evidence: Search Console impressions per /es/ page at 7/14/28 days after each page's first crawl. If a page
  stays at 0 after 28 days, the owner can run URL Inspection in Search Console (docs/SEARCH-CONSOLE-STEPS.md).

## Hosts the owner could allow (for first-hand reads; optional)
developers.cloudflare.com, developers.google.com, developers.facebook.com, www.gtabase.com, gamemapa.com,
www.progressbar.gg, leonidatool.com, gta6maps.io, www.teamrespawn.net, gtatown.com, fbritoferreira.github.io.
Until then research from these is labelled "search summary", never "page read".
