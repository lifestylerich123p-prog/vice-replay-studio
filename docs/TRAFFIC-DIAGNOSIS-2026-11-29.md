# Why vicereplay.com gets few visitors: diagnosis (Nov 29, 2026)

Business numbers live in the owner's private scorecard; this file keeps the technical findings and actions.

## What is NOT the problem (checked)
- **Reachability:** the site is served by GitHub Pages directly (`server: GitHub.com`, Fastly cache), no Cloudflare
  proxy in front, so no firewall, bot rule or challenge can block crawlers or visitors. https://vicereplay.com/ 200;
  www → 301 → non-www; robots.txt (allows all, lists both sitemaps) 200; sitemap.xml (83 URLs) and sitemap-es.xml (32)
  200; no `noindex` anywhere; self canonicals; reciprocal hreflang on paired pages. Earlier "couldn't retrieve the
  homepage" results came from this environment's own network allowlist (the same research agents were blocked from
  many sites), not from the site.
- **Google can crawl it:** Search Console shows impressions on 17 different URLs in 28 days, which requires crawling and
  indexing them.
- **Spanish technical setup:** all 32 Spanish pages are in sitemap-es.xml, none noindex, hreflang reciprocal, 30 links
  from English guides into Spanish pages. The zero Spanish impressions are not explained by a technical block we can
  see; whether Google indexed them needs the owner's URL Inspection.
- **Analytics beacon:** present on every page (incl. the new dashboards), no Content Security Policy blocking it. We
  can't watch it report from here (this environment blocks static.cloudflareinsights.com) and can't read the numbers
  without the owner's read-only token, so visits stay "unverified", not zero.

## What IS the problem
1. **Very little search visibility:** a 2-week-old domain with few links competing on very crowded GTA 6 queries.
   Impressions concentrate on two pages (PS5 Pro guide, gift guide) sitting around positions 8–11 (bottom of page 1),
   where clicks are rare. Part of the homepage's impressions come from people searching for a different site with a
   similar name ("viceride"), so they aren't our audience.
2. **The social audience has almost no clickable path to the site:** Shorts description/comment links aren't clickable;
   the two clickable bridges (Related video on Shorts, channel profile links) are still owner actions; the Spanish
   channel has no links at all and no long videos; English long videos do link the site.
3. **The homepage sold the YouTube channel, not the tools** (fixed Nov 29: companion headline + three first-screen
   actions: map, progress, guides).
4. **Measurement gap:** without the Cloudflare read token, we can't see visits, sources or returning players.

## Corrections made Nov 29
Homepage first screen rebuilt around Explore the map / Track your progress / Find a guide (accurate title and
description, YouTube secondary); counts-only "Share my progress" on both dashboards; first website demo video (progress
tracker screen recording, draft, not posted).

## Next (verified demand, from autocomplete; see ACQUISITION-RESEARCH-2026-11-29.md)
Answers we don't have yet: impound lot / getting a car back, in-game controller and driving settings, Pay 'n' Spray
locations, Spanish settings and trophy pages. Existing pages to extend first: stolen-cars guide (advanced trackers,
garage capacity disagreements), map pins for legendary animals (already pinned), PS5 Pro guide (FPS questions).
