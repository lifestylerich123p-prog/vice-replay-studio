# Search Console summary, Dec 23, 2026 (pulled ~9:40 PM ET)

Source: Windsor `searchconsole` connector, read-only, property `sc-domain:vicereplay.com`. Nothing on Windsor or in
Search Console was changed, upgraded or connected. Search Console runs about 2 days behind: its newest rows are for
Dec 22, and that day looks partial (15 impressions; recent days had 25-63).

- **7 d** = Windsor `last_7d` (Dec 17-23). Only Dec 17-22 have data, so the window holds 6 days.
- **28 d** = Windsor `last_28d` (Nov 26 - Dec 23), with data through Dec 22.
- Older history can't be pulled: the Windsor plan returns only the last 30 days. Upgrading isn't allowed, so it wasn't
  done.
- Every number here is a small sample (one site, under 1,000 impressions in 28 days), so read it as preliminary.
  Missing data is marked n/a or "not yet", never 0.

## Files written

| File | What it holds |
| --- | --- |
| `content/learn/searchconsole-2026-12-23.json` | Same shape as `searchconsole-2026-12-08.json`: `totals` (7 d), `query_totals`, `pages_7d`, `top_rows`. CTR is added to every row. Also added: `28d` property totals, `pages_28d` (read by `studio.guidelaunch` and `studio.outcomes`), `daily` (28 d property totals) and `pages`, the 7-day page rows as a list. `studio.oppscore` and `studio.xplat` read `pages`; snapshots after Nov 28 had dropped it, so those two tools saw no Search Console pages. |
| `content/learn/searchconsole-2026-12-23-queries.json` | Same shape as `searchconsole-2026-12-06-queries.json`: 28 d query x page rows, per-page totals, purchase intent, Spanish rows, brand look-alikes. Also holds all 156 rows. |
| `content/learn/search-daily.json` | Page rows per day, added with `python -m studio.guidelaunch --search-rows ... --covered-to 2026-12-21`. Dec 22 was left out because it's partial. |

## Totals

| Window | Clicks | Impressions | CTR | Avg position | Pages with impressions (EN / ES) |
| --- | --- | --- | --- | --- | --- |
| 7 d (Dec 17-22 data) | 3 | 186 | 1.6% | ~11 | 13 (9 / 4) |
| 28 d (Nov 26 - Dec 22) | 43 | 926 | 4.6% | ~16 | 33 (27 / 6) |

- **Full weeks, same length:**
  - Dec 15-21: 289 impressions, 6 clicks, average position 11.6.
  - Dec 8-14: 245 impressions, 13 clicks, average position 19.5.
  - Dec 1-7: 165 impressions, 8 clicks, average position 26.5.
- **What that shows:** impressions rose and the average position improved for three weeks in a row, but clicks fell.
- **Where the lost clicks were:** mostly on the home page, from searches for similar-sounding site names ("viceride",
  "vice play"). The data can't say why the numbers moved.
- **Query rows show only part of the traffic:** in the last 7 days they cover 27 of 186 impressions, because Google
  hides rare queries.

## Top pages by impressions (28 d)

| Page | Clicks | Impr. | CTR | Avg pos. |
| --- | --- | --- | --- | --- |
| /guides/gta-6-character-customization/ | 1 | 160 | 0.6% | 9.6 |
| / | 26 | 154 | 16.9% | 10.1 |
| /guides/gta-6-gift-guide/ | 1 | 100 | 1.0% | 15.6 |
| /guides/gta-6-shopping-guide/ | 2 | 99 | 2.0% | 10.3 |
| /guides/gta-6-ps5-pro-worth-it/ | 0 | 68 | 0% | 16.7 |
| /guides/gta-6-unlock-time/ | 0 | 55 | 0% | 12.6 |
| /es/ | 6 | 43 | 14.0% | 11.0 |
| /guides/gta-6-launch-live/ | 0 | 39 | 0% | 28.5 |
| /guides/gta-6-storage/ | 0 | 36 | 0% | 21.4 |
| /guides/gta-6-cheats/ | 0 | 26 | 0% | 70.2 |

**Last 7 days:**

| Page | Impressions | Avg position | Clicks |
| --- | --- | --- | --- |
| Character customization | 68 | 9.1 | 0 |
| Shopping guide | 40 | 6.9 | 1 |
| Home | 16 | — | 1 |
| Gift guide | 13 | — | — |
| Storage | 12 | 8.8 | — |
| /es/ | 9 | — | 1 |

The home page's high CTR comes mostly from people searching for similar-sounding site names, not from demand for our
brand. There were 20 such rows: 30 impressions and 3 clicks in 28 days.

## Top queries (28 d, query rows)

| Query | Impressions | Avg position | Clicks |
| --- | --- | --- | --- |
| "gta 6 release" | 11 | 9.2 | 0 (launch-live page) |
| "gta6 gifts" | 9 | 10.8 | — |
| "gta 6 cheats" | 7 | 71 | — |
| "gta 6 lounch" (sic) | 6 | 63 | — |
| "is ps5 pro worth it for gta 6" | 5 | 10.8 | — |
| "ps5 pro worth it for gta 6" | 5 | 11.2 | — |
| "ps5 pro gta 6" | 5 | 59 | — (Spanish PS5 Pro page) |
| "gta 6 gifts" | 5 | 36 | — |

- **Questions about customizing Jason and Lucia:** about 19 different queries with 1-3 impressions each, mostly at
  positions 4-11. Examples: skin color (position 4.3), painting nails (6-10), removing tattoos (7), makeup (10), eye
  color (11).
- **Shopping questions:** "how to shop in gta 6" (5.7), "how to go shopping gta 6" (5), "what can you buy in gta 6"
  (5) and "best clothing stores in gta 6" (6-11).
- **Purchase-intent queries** (PS5 Pro EN + ES, gifts, storage): 82 impressions, 1 click, 32% of query impressions.
  - On Dec 6 the same group was 166 impressions, 2 clicks and 69% of query impressions.
  - The drop is mostly the PS5 Pro guide (see below) and gift demand ending before Christmas.

## High impressions, low CTR: candidates for new titles and descriptions

These pages already rank on page 1 or near it but get almost no clicks.

- **What may change:** only the wording of titles and descriptions on existing pages. No new commercial use, and no
  affiliate links near the map.
- **Facts in new wording:** any fact must be one the page already supports.
- **Testing:** test one page at a time and read the result with `studio.guidelaunch` (a `--baseline` before the
  change).

1. **/guides/gta-6-character-customization/**: 160 impressions, 1 click (0.6%), average position 9.6.
   - It has ranked around 6-7 on most recent days.
   - Searchers ask yes/no questions ("can you change Jason and Lucia's skin color", "can Jason paint his nails",
     "can you remove Jason's tattoos").
   - Current title: "GTA 6 Customization: What You Can Change on Jason & Lucia".
   - **Candidate:** a question-first title and a description that answers the most-asked items directly, for example
     "Can You Customize Jason & Lucia in GTA 6? Hair, Nails, Tattoos". Use only items the page already confirms, and
     answer skin color only if a source supports it.
   - **Highest priority:** it has the most impressions and the lowest CTR.
2. **/guides/gta-6-shopping-guide/**: 99 impressions, 2 clicks (2.0%), average position 10.3; 6.9 in the last 7 days.
   - Searches are "best clothing stores in gta 6" and "how to shop in gta 6", at positions 5-11.
   - Current title: "GTA 6 Shopping Guide: Every Store Type and Where to Go".
   - **Candidate:** start the title with "Best Clothing Stores in GTA 6" or "How to Shop in GTA 6".
3. **/guides/gta-6-launch-live/**: 39 impressions, 0 clicks.
   - "gta 6 release" has 11 impressions at position 9.2.
   - The title and description are about patches and news. People searching "release" may want the release date, so
     the description could open with the Nov 19, 2026 launch line the site already uses.
   - Low priority: the average position across all queries is 28.5.
4. **/guides/gta-6-gift-guide/**: 100 impressions, 1 click, position 15.6.
   - Christmas demand ends in 2 days, so a title change now would barely be measured.
   - Better to revisit after Dec 25.
5. **Not title problems:**
   - **PS5 Pro guide** (68 impressions, 0 clicks, position 16.7): the title already matches the query exactly. The page
     fell in the rankings (14-day reading below), so the problem is its position, not its title.
   - **Storage guide** (36 impressions, position 21.4; 8.8 in the last 7 days): the title answers the question ("212
     GB on PS5"), so some searchers may get the answer without clicking. Leave it unless clicks stay at 0 once it
     ranks.
   - **Unlock-time guide:** launch-week demand. It had 1 impression in the last 7 days, so there's nothing to fix.

## Spanish vs English

| | 28 d impressions | 28 d clicks | CTR | Avg position | Pages | 7 d |
| --- | --- | --- | --- | --- | --- | --- |
| English | 880 | 38 | 4.3% | 16.1 | 27 | 169 impressions, 2 clicks, 9 pages, position 9.4 |
| Spanish | 73 | 6 | 8.2% | 15.7 | 6 | 17 impressions, 1 click, 4 pages, position 23.5 |

(Page rows sum a little higher than the property totals.)

- **New:** Spanish pages now appear in Search. The Nov 30 and Dec 8 snapshots had 0 Spanish pages; the first `/es/`
  impression was Dec 7.
- **Spanish pages with impressions:**

  | Page | Impressions | Avg position |
  | --- | --- | --- |
  | /es/ | 43 | 11.0 |
  | /es/guias/espacio-gta-6/ | 13 | 7.6 |
  | /es/guias/ps5-pro-gta-6-vale-la-pena/ | 8 | 51.8 |
  | /es/guias/trucos-gta-6/ | 4 | — |
  | /es/guias/consejos-gta-6-principiantes/ | 3 | — |
  | /es/guias/gta-6-lanzamiento-en-vivo/ | 2 | — |

- **Spanish-language queries:** almost none. The one product query is "vale la pena la ps5 pro para gta 6" at position
  9.
- **What the clicks came from:** most Spanish clicks are look-alike name searches landing on /es/. The Spanish PS5 Pro
  page shows up for English queries ("ps5 pro gta 6") at about position 55.
- Few Spanish queries means "none yet", not that the pages aren't indexed. Whether they are indexed can only be
  checked by the owner (docs/SEARCH-CONSOLE-STEPS.md).

## What changed since the previous snapshots

**Last 7 days vs the Dec 8 snapshot (7 d):**

| | Clicks | Impressions | Pages |
| --- | --- | --- | --- |
| Dec 8 snapshot | 7 | 148 | 14, all English |
| Now | 3 | 186 | 13, 4 of them Spanish |

- **New pages in the top results:** character customization (68 impressions) and the shopping guide (40).
- **Pages that had impressions on Dec 8 and none in the last 7 days:** criminal profile, clothing stores, PC release
  date, characters, cheats and unlock time.
- **Pages that moved up:** gift guide (position 39 → 18.5), storage (41.5 → 8.8) and how-long-to-beat (43.7 → 7.7).

**28 days vs the Nov 30 snapshot (28 d):** the windows are different periods (the Nov 30 one covers launch week), so
this shows a mix of pages, not a trend.

| Page | Nov 30 snapshot | Now |
| --- | --- | --- |
| Whole site | 26 clicks, 614 impressions | 43 clicks, 926 impressions |
| PS5 Pro guide | 194 impressions | 68 |
| Characters | 54 impressions | 11 |
| Unlock time | 84 impressions | 55 |
| Gift guide | 117 impressions | 100 |
| Character customization | — | 160 (new) |
| Shopping guide | — | 99 (new) |
| Launch-live | — | 39 (new) |
| Storage | — | 36 (new) |

**PS5 Pro guide, 14-day reading** (buying-pages batch, now with complete rows):

| | Dates | Impressions | Avg position |
| --- | --- | --- | --- |
| Before | Nov 22 - Dec 5 | 176 | 11.8 |
| After | Dec 8-21 | 19 | 17.6 |

The ranking fell. Because impressions moved with the ranking, a fall in demand and a fall in ranking can't be told
apart here.

**Pages with no impressions yet:**
- **Stolen-cars guide** (published Dec 15): no impressions in 28 days. That doesn't prove it isn't indexed.
- **Dec 23 PC guides and rare-car guides:** "not yet". Search Console has no rows after their publication yet.
- **PC release-date page:** its baseline is 0 impressions in the last 7 days and 14 in 28 days.

## Readouts run

- **`python -m studio.guidelaunch --due --save`:** only one line was due, the vehicles-guide 7 d video readout. It's
  still pending because YouTube Analytics has days through Dec 21. Nothing was recorded, and guide-launches.json didn't
  change.
- **`python -m studio.oppscore`:** the topic scores were refreshed.
  - It now reads the new `pages` list (13 pages).
  - None of the 130 unproduced topics shares words with those 13 page URLs, so the website factor stays n/a for every
    topic. That's a real "no data", not an error.
  - The rerun also filled in news freshness for 16 topic rows.
  - 3 Spanish topics now show POSSIBLE DUPLICATE against new Spanish Shorts. For example, es-classic-controls-sprint
    went from READY to a duplicate check against gta6-correr-controles-es.
- **`studio.search_demand`:** not run, because it reads autocomplete only and today is Wednesday (it runs on Sundays).

## Data gap found and fixed: earlier search readouts undercounted

**What was wrong:** `content/learn/search-daily.json` was missing many page-days.

| Days | Stored before this refresh | Actual |
| --- | --- | --- |
| Dec 12-18 | only "/" and the two PS5 Pro pages, 5-11 impressions a day | 33-63 impressions a day |
| Nov 25 - Dec 9 | also partial | — |

`studio.guidelaunch` reads a missing day inside the covered range as 0 impressions, so these checkpoints, already
reported, undercounted search:

| Batch, checkpoint | Page | Stored rows gave | Complete rows give |
| --- | --- | --- | --- |
| shops-guide-2026-12, 72 h (Dec 10-12) | /guides/gta-6-shopping-guide/ | 9 impr., pos 5.3 | 17 impr., 1 click, pos 7.5 |
| shops-guide-2026-12, 7 d (Dec 10-16) | /guides/gta-6-shopping-guide/ | 9 impr., pos 5.3 | 59 impr., 1 click, pos 12.7 |
| hardware-bridge-en2-2026-12, 7 d (Dec 8-14) | /guides/gta-6-storage/ | 5 impr., pos 39.2 | 19 impr., pos 26.1 |
| amazon-recovery-2026-12-08, 7 d (Dec 9-15) | /guides/gta-6-storage/ | 4 impr., pos 35.5 | 20 impr., pos 25.8 |
| amazon-recovery-2026-12-08, 7 d (Dec 9-15) | /es/guias/espacio-gta-6/ | 1 impr., pos 11 | 13 impr., pos 7.6 |
| guides-2026-11-30, 24 h / 72 h / 7 d | /guides/gta-6-clothing-stores/ | 0 / 0 / 0 | 2 / 8 / 11 impr. (pos 24.5-36.7) |

**What's fixed now:**
- The store is complete from Nov 25 to Dec 21. Each day's page rows add up to the property's daily total, apart from
  the small page-vs-property difference.
- The fill only added rows. No stored value changed, and no stored baseline changed.

**What's still missing:** Nov 20-24 can't be refilled because the plan only reaches back 30 days, and those days
probably still undercount.

**Likely cause** (not confirmed): some earlier `--search-rows` pulls were limited to a few pages. For the main chat
to decide:
- The daily report's pull should never be limited by page.
- `studio.guidelaunch --search-rows` could compare each day's page rows with the property's daily total, and refuse or
  flag a partial pull.
- This belongs in `content/learn/lessons.json`, with that check as its prevention.

## Not available (n/a)

- Data older than 30 days (plan limit).
- Dec 23, and a complete Dec 22 (Search Console lag).
- Queries Google hides: query rows cover 27 of 186 impressions over 7 days and 256 of ~926 over 28 days.
- Country and device splits were not pulled.
