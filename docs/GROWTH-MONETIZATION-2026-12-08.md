# Growth and monetization: 14 days (Dec 8–22, 2026)

**Owner directive:** Dec 8, "VICE REPLAY — GROWTH AND MONETIZATION DIRECTIVE".
- Decision: `growth-monetization-dec8` in config/decisions.json.
- Window: Dec 8 to Dec 22. Checkpoints: Dec 15 and Dec 22.
- Additional spending: $0.

## Rules that don't change
- **Publishing:**
  - Keep the existing schedule (EN 8:00 AM + 6:00 PM ET, ES 12:30 PM + 7:00 PM ET, max 2 a day per language, through the gates).
  - Spanish volume is **not** reduced.
  - Long-form only through its gate, at 7:00 AM ET.
- **Licensing:**
  - Rockstar licensing hold.
  - Affiliate links only on the commercial-baseline pages (rights/licensing-requests.json).
  - Amazon only on vicereplay.com.
  - No artificial clicks.
- **Measurement:**
  - Results are compared at equal publication ages (24 h / 72 h / 7 d), each language on its own.
  - Missing data is "n/a", never 0.
  - Clicks are never revenue. Earnings come only from imported Associates reports.
- **Shared work:** do not interrupt Vice Replay's working production systems. Patterns go to Maintenance as documents; we never edit What If Arena or Elite Vibes.

## Starting point (Dec 8, same sources as the scorecard)
| Area | Baseline | Source |
|---|---|---|
| EN views, 7 d | 6,738; median 301 per Short | growth-audit.json (studio.growth) |
| EN subscribers | 17 total. Median subscribers per 1,000 views per Short: 0.0. | growth-audit.json |
| ES views per Short | median ~10.5 | growth-audit.json |
| Google Search, 7 d | 7 clicks / 148 impressions; 14 pages; 0 Spanish pages | searchconsole-2026-12-08.json |
| Website, 7 d | 290 arrivals (258 direct/none) | studio.webstats |
| Amazon | Dec 1–7: 0 clicks, 0 orders, $0 (owner dashboard). Last 30 d: 42 clicks, $0. | AFFILIATE-RECOVERY-2026-12-08.md |
| First-pass acceptance | 31/52 = 60% of approved items never hit a quality hold. Top holds: QA 6, English words on the Spanish Short's screen 3, title doesn't start with GTA 6 2. | studio.lessons first_pass_approval |
| Everygen | 56 credits. Read-only check Dec 8, ~3:20 PM ET, authorized by this directive. | Everygen get_credit_balance |

**Target:** first-pass acceptance at least 80% by Dec 22, without weakening any mandatory check.

## Workstreams
Each section below gets filled in as the work lands.

1. **Search growth:**
   - Audit: Spanish sitemap discovery, hreflang, canonical URLs, internal links, indexing exclusions, page quality.
   - Fixes.
   - The owner's exact Search Console steps (OWNER-TODO #5).
   - **Dec 8 audit** (read-only, live = build byte for byte):
     - No technical block on the Spanish pages. All 100 sitemap URLs return 200; canonicals are self-referencing;
       guide hreflang pairs are reciprocal; robots.txt lists both sitemaps.
     - 14 of the 60 EN URLs had Google impressions in the 7-day snapshot; 0 of the 40 ES URLs did. Whether that's
       "not indexed" or "indexed, no impressions" is visible only in Search Console.
   - **Fixed Dec 8:**
     - `/` and `/es/` now name each other (hreflang en/es/x-default); `studio.sitecheck` fails if they don't.
     - /es/ now links the Spanish PS5 Pro, patch notes and gift pages.
     - Both guide hubs link the 6 map category pages.
     - The canonicalised Game Awards nominations page has no hub card, and its two links point at the full page.
     - Homepage description cut from 196 to 154 characters; Spanish gift title from 68 to 59.
   - Owner steps: OWNER-TODO #5 (sitemap-es.xml, Pages report, 3-month /es/ filter, 10 URL inspections in priority order).
2. **YouTube growth:**
   - Find out why EN views don't convert to subscribers.
   - EN tests: hooks, series continuity, relevant subscribe CTAs.
   - ES tests: search-first questions, location guides, practical answers.
   - All read at matched ages.
   - **Dec 8 findings** (YouTube Analytics to Dec 6):
     - EN gained 28 / lost 12 subscribers in 28 days: 25 in launch week, net −1 since Nov 22.
     - Location Shorts: 16 Shorts, 6,512 views, 0 subscribers.
     - The 7-day gains came from Remote Play and the wrong-SSD Short (practical hardware answers).
     - 71% of views come from the Shorts feed and 26% from search; 0.16% come from subscribed viewers.
     - Every Short already ends on a follow pill, so the problem is what it promises, not whether it is there.
     - Two broken promises: the live 2021-house Short (#10) says "SPOT #12 NEXT"; skip-time promised the held Photo
       Mode Short (fixed: "NEXT: SWITCH HEROES").
   - **Tests registered Dec 8** (content/learn/experiments.json):
     - `en-named-next`: the end card names the next booked answer. Variants: Dexter Dec 11, Silent Hill Dec 12,
       Vercetti Dec 13. Controls: Skunk Ape Dec 11, Map size Dec 13. No re-render of finished Shorts.
     - `es-native-hook`: the exact Spanish search question plus the answer in the first line and title. Applied by the
       Spanish director to Spanish Shorts not rendered yet.
     - The opening-hook test (`en-benefit-headline`) waits until `en-named-next` is read: one variable per channel.
     - Read with `python -m studio.expreadout`. Subscribers per 1k only with 5+ Shorts and 3,000+ views per arm; 14 days
       are exploratory.
3. **Revenue:**
   - Why buying guides get no Amazon clicks.
   - Attribution (campaign paths, outbound click counts).
   - Original, commercially permitted hardware and accessory content.
   - **Dec 8 root cause** (Cloudflare re-read, read-only):
     - Almost no qualified visitors reach the buying pages: about 1-3 outside arrivals a week.
     - 42 of the 69 buying-guide page views on Dec 1-7 came from two automated sweeps (one browser, 8+ guides in minutes).
     - The stored Dec 6 numbers were inflated by sampling (re-read 69 page views vs 96 stored).
     - The PS5 Pro guide's impressions fell from 184 (Nov 20-26) to 17 (Dec 1-6).
     - Links are healthy: 178 Amazon links, all direct amazon.com with only our tag, all marked sponsored.
     - Clicks are "not measured" until the on-page count's first full day (Dec 9), never "0".
   - **Fixed Dec 8:**
     - `studio.funnel` counts /v/ taps as the larger of the redirect loads and the arrivals they sent: 29 vs 13 on Dec 1-7.
     - The Spanish PS5 Pro Short's counted link now opens the Spanish PS5 Pro guide (it opened the map).
     - 8 storage, SSD and gift pages added to the referrer-tracked pages.
     - Gift guide: quick-answer pick box near the top (first Amazon link ~132 words in, was ~287); the Xbox controller
       search link became the verified listing on the gift guide and /es/equipo/.
     - Remaining search links (PlayStation Portal, external drives, past Black Friday box) stay labelled searches:
       no verified listing for them.
   - **Content priority from demand data:**
     - Spanish storage pages answer "cuánto pesa GTA 6" (recurring in suggestions, not covered).
     - English storage guide: a preload / pre-install section ("gta 6 preload" recurs; facts need 2+ sources).
     - PS5 Pro snippet.
     - No demand evidence for headsets or monitors.
4. **Production efficiency:**
   - Check claims and quality before rendering.
   - Fewer re-renders and late changes.
   - First-pass acceptance from 60% to 80%.
   - Reserves stay healthy.
   - **Done Dec 8:** `studio/preflight.py` runs the gate's own text checks before any render:
     - claims ledger via `sources.evaluate`;
     - QA text checks;
     - emoji on cards;
     - GTA in the EN/ES titles;
     - Spanish screen text, title, English-on-Spanish and Piper-unclear words.
     `studio.ship` stops on a blocker; a skip needs `--skip-preflight WHY` and is logged
     (content/learn/preflight-log.jsonl). Nothing in the gate was removed or relaxed.
     Measured by `python -m studio.lessons` (first-pass approval + `preflight_first_try`); lesson L-checked-after-render.
5. **Instagram:**
   - Keep the frequency (max 4 a day, 60-minute spacing).
   - Measure actual reach and conversion.
   - Exact steps for the owner to grant the insights permission.
   - **Dec 8:** the steps are in docs/OWNER-TODO.md #15. Reach numbers stay "n/a" until the permission exists
     (the current token can post but cannot read insights). Posting frequency is unchanged.
6. **Shared:** proven patterns written up and sent to Maintenance (What If Arena, Elite Vibes).
   - **Dec 8:** written up in docs/CLOUD-PATTERNS.md, "For Maintenance" → "Added Dec 8": seven patterns, each with
     the file that implements it and the condition under which it carries over. Vice Replay changes nothing in either business.
