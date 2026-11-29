# vicereplay.com audit (Nov 29, 2026; Search Console last 28 days via Windsor + local link graph)

**Pages:** 191 files = 82 indexable pages (51 English, 31 Spanish) + ~109 noindex video short links (/v/) and
utility pages. More pages is not the goal; useful pages that get found are.

**Discovery (28 days):** 17 of 82 indexable pages had impressions; 26 clicks total; **0 Spanish pages with any
impression** (indexing unknown: needs Search Console's Pages report, owner-only, docs/SEARCH-CONSOLE-STEPS.md).

| Page | Impr. | Clicks | CTR | Pos. | Finding | Action |
|---|---|---|---|---|---|---|
| / (home) | 112 | 18 | 16% | 14 | brand/navigational, works | keep; feature the map + stolen-cars hub |
| /guides/gta-6-ps5-pro-worth-it/ | 194 | 1 | 0.5% | 11.5 | page-2 ranking on "is ps5 pro worth it for gta 6" | DONE Nov 28: official + DF facts, Enhanced FAQ (EN+ES); re-check in 7 days |
| /guides/gta-6-gift-guide/ | 111 | 1 | 0.9% | 11.3 | holiday intent; last updated Nov 18 (pre-launch) | **Monday Nov 30 gear run: refresh first** (verified picks, no prices, post-launch wording) |
| /guides/gta-6-unlock-time/ | 82 | 0 | 0% | 8.3 | launch-time intent now expired (page already says "GTA 6 is out") | leave; fold into a launch-week recap later, never delete a page with impressions |
| /guides/gta-6-characters/ | 53 | 0 | 0% | 7.9 | description still says "six supporting characters Rockstar has revealed" (pre-launch) | update to post-launch, spoiler-free, verified cast only |
| /guides/gta-6-pc-release-date/ | 21 | 1 | 4.8% | 30.9 | far down | low priority |
| /guides/gta-6-launch-streams/ | 15 | 1 | 6.7% | 6.7 | only 1 internal link in | low (launch-week topic) |

**Zero measurable discovery:** 65 pages, incl. all 31 Spanish pages and the newer location/map guides (days old).
Don't add pages of the same kind until the existing ones are indexed and earning impressions.

**Overlap:** only gta-6-game-awards-nominations vs gta-6-game-awards (already canonical to the full page). The 13
hardware/storage pages overlap in topic but answer different searches; keep, link them from the PS5 Pro hub.

**Internal links:** weakest-linked pages are launch-week pages (launch streams 1, launch checklist 3, NZ trick 3,
survival guide 3). Roadmap #2 (related guides block) fixes this across the site; cluster hubs link their members.

**Priorities (useful existing pages first):** 1) Spanish indexing (owner: submit sitemap-es.xml, inspect /es/ +
/es/guias/mapa-gta-6/); 2) gift guide refresh Mon Nov 30; 3) characters page post-launch update; 4) related-guides
block (roadmap #2); 5) re-check PS5 Pro position Dec 5.

## Correction (Nov 29, owner asked: 82 vs 81)
The 82 above counted every page without a noindex tag. One of them, /guides/gta-6-game-awards-nominations/, has carried `rel=canonical` -> /guides/gta-6-game-awards/ since the Nov 24 consolidation of near-duplicates (tools/site_guides.py CANONICAL), so Google treats it as a copy of the full Game Awards page. Counting only self-canonical indexable pages (studio.sitecheck), the site has **81 content pages (50 English, 31 Spanish)**, the same as the sitemap. No page was deleted: it is a counting correction (the consolidation itself happened Nov 24). Redirect short links (/v/) are counted separately.
