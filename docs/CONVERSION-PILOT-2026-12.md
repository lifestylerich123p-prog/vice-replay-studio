# Car-selling pilot + conversion measurement (Dec 2026)

**Owner request:** Dec 7, "Pedro growth handoff and execution priorities", items 2-4 (decision `pedro-handoff-dec7`).

**What this pilot is:** the existing booked pair, `episodes/gta6-sell-cars-where.json`.
- No new video. No date change.
- Spanish: Dec 15, 12:30 PM ET.
- English: Dec 16, 8:00 AM ET.
- It is not an A/B test. It is one Short per channel, read against that channel's own similar Shorts.

## 1. Claim check (Dec 7, before production)
- **Method:**
  - every claim was read directly with `studio.sourcecheck`;
  - 16 of 16 quotes were found on the pages;
  - the claims ledger is in the episode under `claims`;
  - gate verdict: 0 blockers.

| Claim | Independent sources read directly | Result |
|---|---|---|
| Moses' garage is in Port Gellhorn | Game8, PowerPyx, PC Gamer | kept |
| Moses is the first place to sell cars, from Chapter 2 | GamesRadar, GTABase, PC Gamer | kept (GamesRadar and PC Gamer share an owner; GTABase is independent either way) |
| In Chapter 2 he takes only cars with no tracker | GTABase (selling); Game8 + PowerPyx (registering) | kept |
| Damage lowers the price | GamesRadar, GTABase | kept |
| Tracked cars sell later in the story | GTABase, GamesRadar | kept, with no chapter named: guides say Chapter 3 or 4 |
| **Moses refuses cars stolen too close to his garage** | **GTABase only.** eGamers repeats it, but says it compiles other guides. GamesRadar, PC Gamer, Game8 and PowerPyx don't say it. | **cut** |

**Where the cut claim was:**
- **The Short:** segment 4 and one list row.
- **The site:** the same line was on the map pin and the EN/ES how-to guides. It is now removed from the site data on `main`.
  - The 5 live pages keep it until the next site release the owner authorizes.
  - `studio.sitecheck` flags them until then, because the claim is now in `content/learn/cut-claims.json`.
- **The long-video draft (on hold):** removed there too.

**Not stated:** payouts (guides disagree: $1-3K vs 10K+) and Randy's chapter.

## 2. Production checks
- **English Short:** rendered Dec 7, 17.1 s, 1080×1920. `studio.vice publish`: 0 blockers.
- **First frame:** the headline "SELL STOLEN CARS HERE" over Rockstar's official map, with pin #25 "Moses (cars)" on the printed Port Gellhorn label.
  - The pin is readable for the first ~4 s.
  - The location is the map's printed label (district precision). No invented coordinates.
- **Map movement:** one zoom, segment 2.
  - The narration line is 2.78 s ("Moses buys them at his garage there, from Chapter 2."), above the 2.5 s map-line rule.
  - The pin is back on screen at the end of the zoom.
- **Spanish Short:** the Dec 1 render still has the cut line, so the gate now blocks it ("re-render").
  - The Spanish director re-renders it with Piper by Dec 14 (`content/learn/semantic-fixes.json`).
  - The ops worker executes.

## 3. Titles
| | Pedro proposed | Used | Why |
|---|---|---|---|
| EN | Where to Sell Cars in GTA 6 (Chapter 2) | **GTA 6 where to sell cars (Chapter 2) 🚗 #GTA6 #Shorts** | Pedro's substance: "sell cars" (not "stolen"), plus Chapter 2. Kept in the English house format, so the title format isn't a second difference from the 5 Shorts we compare against. Pedro's exact title is option 2. |
| ES | Dónde vender carros en GTA 6 \| Capítulo 2 | decided by the Spanish director after the Dec 13 scout | One word (carros / autos / coches) in the title, narration and description. Today the title says "carros" and the narration says "coches". |

## 4. What is measured
- **Checkpoints:** each channel at 24 h, 72 h and 7 d.
- **Command** (pilot vs the channel's own comparables):

  ```
  python -m studio.expreadout --baseline gta6-sell-cars-where --lang en|es --save
  ```

  It prints the pilot's row and the comparables' medians. It saves to `content/learn/pilot-baselines.json`.
- **Comparables:**
  - the channel's 5 most recent public location Shorts (numbered map series);
  - length within ±25% of the pilot;
  - old enough for the 24 h checkpoint;
  - each median carries its own n.
- **Metrics:**
  - views (snapshots, else YouTube Analytics daily totals, labelled);
  - engaged views;
  - average % viewed;
  - subscribers.
- **Stayed to watch** is Studio-only: it needs the owner's `/stats` screenshot. It is never estimated.
- **Map arrivals per 1,000 engaged views:** not measurable per Short.
  - Shorts links can't be clicked.
  - Every YouTube placement shares `/v/map-yt-en/` and `/v/map-yt-es/`.
  - So the website's map arrivals for each window are reported on a **separate line** (`python -m studio.webstats`, likely-human next to raw), never credited to the Short.
- **Pathways:**
  - The language-matched channel links stay as they are.
    - Their Dec 1-7 readout: 0 likely-human clicks on all 7 links (experiment `channel-links-counted`, closed).
  - Related Video is the only tap from a Short. It is an owner-only Studio step (`docs/OWNER-TODO.md` #6/#13).
  - No Short tells viewers to click a description link.

### Baselines (computed Dec 7, before the pilot)
**English (pilot 17.1 s).**
- **Comparables:**
  - 2021 house (Dec 2, 21.0 s);
  - sell jewelry (Dec 1, 20.2 s);
  - Sahara Arena (Dec 1, 16.7 s);
  - tattoo shops (Nov 29, 18.7 s);
  - backrooms (Nov 28, 13.6 s).

| Age | Views (median, n) | Engaged | % viewed | Subs |
|---|---|---|---|---|
| 24 h | 170 (5; range 57-895) | 51 (5) | 81.0 (5) | 0 (5) |
| 72 h | 100 (3) | 131 (5) | 72.1 (5) | 0 (5) |
| 7 d | 104 (1) | 248 (2) | 132.4 (2) | 0.5 (2) |

The 7 d row is not usable yet (n < 5). It is recomputed at each checkpoint, when more Shorts have reached 7 d.

**Spanish:** only 2 comparables so far:
- shoe store (Dec 1, 15.0 s);
- backrooms (Nov 29, 15.6 s).

At 24 h their medians are 36 views, 17 engaged and 60.0% viewed. This is **not a baseline yet** (n < 5). It is recomputed at the pilot's 24 h checkpoint.

### Reading rules
- **One pilot vs a median is a reading, not a result.**
- It is "above" or "below" only when it falls outside the comparables' range at both 72 h and 7 d.
- No format, title or word choice is changed on this pilot alone (decision `title-change-evidence`).
- Missing data stays "pending" or "unavailable", never 0.

### Readout dates
Analytics finishes a Pacific-time day about 2 days later.

| Channel | 24 h | 72 h | 7 d |
|---|---|---|---|
| ES | Dec 16 | Dec 18 | Dec 22 |
| EN | Dec 17 | Dec 19 | Dec 23 |

Each checkpoint is read in the next 1 PM report after Analytics has that day.

## 5. Dec 13 Spanish search-demand scout (work order for Pedro)
**Access:** Google Trends is not reachable from the cloud sessions. `studio.sourcecheck access trends.google.com` returns proxy-refused (Dec 7). So this is a browser task.

**Method:**
- **Tool:** Google Trends → **YouTube Search**.
- **One comparison** with the 3 terms: `vender carros`, `vender autos`, `vender coches`.
- **Run it 3 times:** Mexico, United States, Spain, each separately.
- **Date range:** the same in all 3 runs (suggested: Nov 19-Dec 13, 2026). Record the exact dates.
- **Optional second comparison:** the same terms + "gta 6". Label it as a separate comparison: the generic terms show which word a country uses, not GTA demand.

**Record for every term and country:**
- the relative value;
- or "not enough data", which is Trends' own message. It is **not** the same as a low value, and is never written as 0.

**Constraints:**
- No keyword-research credits.
- Results go privately to Drive "Creator HQ".
- The Spanish director then picks the word for the Dec 15 Short by Dec 14.

## 6. Website and money (read Dec 7)
`python -m studio.funnel`, last 7 complete days (Nov 30-Dec 6 ET):
- **Website side:** 278 visits → 86 buying-guide page views (Cloudflare estimate).
  - Gift guide 29, GTA 6 vs GTA 5 21, deals 11, /gear/ 4.
  - Not split into likely-human.
- **Amazon side:** 41 affiliate clicks, November to date. That is the owner's Nov 30 dashboard snapshot, not the same week.
  - Ordered, shipped and earnings: not available until the next report export is imported (`python -m studio.revenue`).
- **First verified commission:** not yet.
- **Live deployment:** 5d74563 stays. Working links are a technical result, not a conversion.
- **Affiliate rules:** unchanged. No affiliate link near the map or in social content. No new programs.
