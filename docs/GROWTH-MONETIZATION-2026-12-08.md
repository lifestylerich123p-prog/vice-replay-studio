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
2. **YouTube growth:**
   - Find out why EN views don't convert to subscribers.
   - EN tests: hooks, series continuity, relevant subscribe CTAs.
   - ES tests: search-first questions, location guides, practical answers.
   - All read at matched ages.
3. **Revenue:**
   - Why buying guides get no Amazon clicks.
   - Attribution (campaign paths, outbound click counts).
   - Original, commercially permitted hardware and accessory content.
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
