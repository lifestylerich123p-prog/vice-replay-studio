# Autonomous trial: final report (Dec 2 – Sat Dec 5, 2026, 8 PM ET)

Written Dec 5, ~8:30 PM ET, by the main chat from existing records only (no new research). Every number names its
source. Missing data says "unavailable", not 0. Estimates are labelled. Trial record: `content/learn/trial-2026-12.json`.

## 1. Publishing reliability

| Channel | Slots Dec 2–5 | Filled | Public on YouTube | Missed |
|---|---|---|---|---|
| English (8 AM + 6 PM) | 8 | 8 | 8 | 0 |
| Spanish (12:30 PM + 7 PM) | 8 | 8 | 8 | 0 |

Source: `studio.approvals status`. "Public" was read from the YouTube Data API at ~8:05 PM ET Dec 5, video by video.

- English: Remote Play https://youtu.be/5FjdsEt3kjg · 2021 house https://youtu.be/uIeNI5YNApI · Vintage pack
  https://youtu.be/_t_fxQHTfE8 · PS5 Pro https://youtu.be/Q2nchRdrpBo · keep a stolen car https://youtu.be/ICl4UfUd3eg ·
  mod shops https://youtu.be/EhUFepOB3EA · Ultimate Edition cars https://youtu.be/3ZnShxwD4vQ · UFO https://youtu.be/0Dh7v9U0heo
- Spanish: mapa oficial https://youtu.be/BoTLwEKOI6Y · lista https://youtu.be/3cEEhbofoUs · PS4/Xbox One
  https://youtu.be/v7CS0RzwxAc · celular https://youtu.be/rzqQdm2WVxE · carro robado https://youtu.be/ebh3EME5HAo · Hialeah
  https://youtu.be/9vkJW_iUlxc · SSD https://youtu.be/6HlIW0v_ZnI · ovni https://youtu.be/XoBFswmrvuQ
- **Upload failures: 0.** The 3:45 AM runs uploaded everything due, with nothing held (`content/learn/spend-run.json`;
  Dec 5 run: 4 uploaded for Dec 6). The worker ran a wake-up check after every one of the 16 slots
  (`content/learn/ops-alerts.jsonl`).
- **The gate held weak or unverified items and the slot still went out.** The white fox, black panther, "4 secrets",
  ES Paul Walker, ES Sahara and the map quiz were held (facts or claim ledger). Qualified Shorts took those slots.
- **One item outside the window:** the Spanish tattoo Short (y5GdfhrwDvM) is still private on purpose since the Dec 1
  correction. `studio.approvals verify` says to ask you before publishing it.
- **Scheduled jobs:** every scheduled job was enabled, and every last run had succeeded at the Dec 5 ~4 PM check
  (list_triggers).

## 2. Reserve inventory

Source: `studio.reserve list`, after the 8 reserves were re-rendered in this container on Dec 5.

| Language | Healthy reserves | Target | Holiday candidates |
|---|---|---|---|
| English | 3 (Focus, gift digital PlayStation, Portal needs PS5) | 3, then 7 | 2 of 2 made (gift digital, Portal) |
| Spanish | 5 (gimnasios, dinero del loro, Jason y Lucía, regalar digital, Portal necesita PS5) | 7 | 2 of 2 made (regalar, Portal) |

- The re-renders are **not byte-identical** to the Dec 2 files: all 8 files changed, but each played and rendered without
  errors. This is safe because placing a reserve re-runs the full gate on the exact new file (`studio/reserve.py` place).
- Two stale records remain:
  - xbox-storage is now booked for Dec 12.
  - ps5-ssd-wrong-buy is uploaded for Dec 6.

## 3. Audience growth (English and Spanish separately; no conclusions when n < 5)

**English.**
- Channel totals: 15 subscribers; 5,895 views in the last 7 days; 2,554 in the last 24 hours (`studio.growth`, our
  snapshots).
- Medians across 73 Shorts: 186 views at 24 h, 267 at 72 h, % viewed 68.8.
- Subscribers per 1,000 engaged views: 0.0 (median).

Trial Shorts (views at different ages, so not comparable with each other; YouTube API, Dec 5 ~8:05 PM ET):

| Short | Age | Views |
|---|---|---|
| Ultimate Edition cars | 12 h | **1,165** |
| Remote Play | 84 h | 998 |
| PS5 Pro | 50 h | 213 |
| Mod shops | 26 h | 129 |
| Stolen car | 36 h | 106 |
| Vintage pack | 60 h | 101 |
| 2021 house | 74 h | 94 |
| UFO | 2 h | 27 |

- **Ultimate Edition cars is taking off:** 1,165 views at 12 h is about 6× the channel's 24 h median.
- **Spanish:** 0 subscribers, 611 total views (`studio.growth`).
  - Trial Shorts: celular 48, Hialeah 24, PS4/Xbox 12, mapa 9, SSD 5, lista 1, carro robado 0, ovni 0 (1 h old).
  - % viewed median 56.4.
  - The 24 h / 72 h snapshots for Spanish are missing (`growth` shows None). This is a measurement gap; see section 13.

## 4. Spanish channel experiments

- **Spanish-first topics made during the trial:**
  - published: PS4/Xbox One, Hialeah = balsero, SSD equivocado
  - booked Dec 6: meditar
  - reserves: gimnasios, dinero del loro, Jason y Lucía, regalar, Portal
- **Feed vs search (28 days, `studio.growth`):** 503 views from search, 26 from the Shorts feed (5% feed share). The
  Dec 2 baseline was 212 search / 6 feed (3%). Search grew; the feed is still almost absent.
- **Dec 11 decision:** pending. Under the Nov 26 rule (feed share under 25% after 14 days), search-guide Shorts become
  the main Spanish format. The data so far points that way.
- **Title test (es-title-natural):** 6 per arm, preliminary. Most 24 h view readings are missing (the snapshot gap
  above), so there is no readout yet (`studio.expreadout`).

## 5. Cross-platform learning

The record (`content/learn/cross-platform-learnings.md`, TikTok data `content/learn/tiktok-2026-12-02.json`) predicted:
> topics that win on TikTok (shopping and location questions) carry over to YouTube, and the Spanish audience exists.

What happened:
- **Partly true in English.** Shopping and location topics still lead: the shoe store has 1,310 YouTube views, and now
  Ultimate Edition cars is taking off. But TikTok volume doesn't carry over one-to-one: Sahara Arena got 7,249 views on
  TikTok and 170 on YouTube at 24 h.
- **Spanish:** the same files reach 300–2,262 views on TikTok (Dec 2 record) and still single or double digits on
  YouTube.
- **Website:** TikTok has no clickable route to the site. YouTube sent 6 measurable website visits in the week
  (`studio.funnel`).
- The TikTok record is from Dec 2; no new pull was made during conservation.

## 6. Christmas campaign

- **Done:** the gift-guide audit (worker, Dec 2); English /gifts/ plus the gift guide and Spanish /regalos/ plus the
  regalos guide, all live.
  - Verified recommendation inventory: 12 items (`site/holiday-gifts.json`).
  - Long-form briefs: section 6 of `docs/HOLIDAY-2026.md`. You post these; the long-form hold applies.
  - Deployment and rollback record: also in `docs/HOLIDAY-2026.md`.
- **Holiday Shorts:** 2 English and 2 Spanish made, kept as reserves (section 2).
- **Instagram carousels:**
  - EN gifts by console, posted Dec 3: https://www.instagram.com/p/Dgfv6IqCbhK/
  - ES regalos por consola, posted Dec 4: https://www.instagram.com/p/DgiUjoaGNtn/
  - EN "5 gift mistakes", queued for Dec 5 1 PM: **not posted.** The 1:05 PM run posted a Reel instead, and no reason
    was recorded. It can go out as a later daily carousel.
- **Gift finder uses (/e/gift/):** unavailable. No events have been recorded since Dec 2 (the `events` field is empty in
  `content/learn/web-daily.json`), and whether that event fires hasn't been checked.
- **Gift and gear page views:** 20 in Dec 2–5 (Dec 5 partial) vs 10 in the Nov 25–Dec 1 baseline (`web-daily.json`).
  Small numbers, and they include our own checks.
- **Compliance:**
  - $0 spent.
  - No retailer images or typed prices.
  - Unreadable official pages: YouTube's help pages on related videos and links (support.google.com is blocked here).

## 7. Website traffic

- **Last 7 complete days (Nov 28–Dec 4):** 207 visits and 380 page views, vs 122 / 143 the week before (`studio.webstats`;
  a visit is someone arriving from outside the site, not a count of people).
  - Most of the rise is Dec 1: 111 visits, 107 of them direct with one page each (likely automated).
  - The days after: 15, 4 and 10 visits.
  - `studio.webquality`: 126 of 198 minute rows (64%) look automated.
- **Search Console, last 7 days (Windsor, rows by page and search):** 1 click, 43 impressions across 40 rows (rows with
  hidden searches aren't included). The gift guide got the one click ("gta vi gifts").
- **PS5 Pro title test:** 6 impressions and 0 clicks in the last 7 days of rows, vs a 28-day baseline of 112 impressions /
  0 clicks. The windows don't match, so there is no readout yet. It needs the 28-day page total.

## 8. Map progress

- **Location registry (`studio.locintel inventory`, Dec 3):** 117 tracked, **32 reliable** (14 official + 18 independently
  corroborated). Approximate locations are counted separately: 24.
- **The reliable count fell from 51 on Dec 1.** The timing matches the Dec 2–3 re-grading, under which a quote found on a
  page counts only if it states the claim (lesson L-quote-found-not-claim-stated). No per-location comparison was made
  for this report.
- **Target:** 100 reliable.
- **Dec 7 release:** map v2's last check (Dec 2) said READY (`studio.mapv2_release status`). Another check runs Dec 6 at
  11:17 AM, and the switch-on is Mon Dec 7 at 7:37 AM.

## 9. Verified monetization

- **Verified clicks, orders, shipped items and earnings: none.** No Amazon Associates or Impact report has been
  imported (`studio.revenue report`).
- **Amazon:** 41 clicks, from your dashboard snapshot on Nov 30 (owner-reported, not a verified export). Ordered,
  shipped and earnings are unavailable. Clicks are not revenue.
- **Razer/Impact:** links are on, but every figure is unavailable.
- **Revenue per 1,000 visits:** unavailable (no verified earnings).

## 10. Production time

Unavailable. There is no timing log yet (`studio.lessons` metrics).

## 11. Claude resource use

This container only (`studio.usage --days 5`). The ops worker runs in its own container and can't be measured from
here; it did most of the production, prep and wake-up checks.

| Day | Calls | Output tokens | Context read |
|---|---|---|---|
| Dec 1 (baseline) | 4,895 | 5.78 M | 1,785 M |
| Dec 2 | 782 | 0.79 M | 392 M |
| Dec 3 | 74 | 0.06 M | 56 M |
| Dec 4 | 210 | 0.21 M | 56 M |
| Dec 5 (to ~8 PM) | 214 | 0.17 M | 49 M |

- **Dec 2–5 in this container:** 1,280 calls for 16 published Shorts. That is about 80 calls and about 35 M context-read
  tokens per published Short. Worker usage is excluded.
- **Weekly usage:** your Dec 2 figure was 79%. No verified current reading exists. The worker and TikTok sessions'
  records show the weekly limit at "warning" level, with the reset Sun Dec 6 ~6:00 AM ET.
- **Everygen:** about 56 credits. This is an estimate: the last provider reading was Dec 2, and the ledger shows 0 spent
  since then (`studio.credits`).
- **Spending:** $0.

## 12. Successful automatic recoveries

1. Every slot filled even when the booked Short failed the gate: held items were replaced by qualified ones, with no
   missed slot (section 1).
2. The automatic session-start summary was too large (20.6 KB) to reach the chat. It was shortened, and a live restart
   confirmed it now arrives in full (Dec 5).
3. TikTok files missing from this container were re-rendered, and each was confirmed to match its approved content
   fingerprint (Dec 5).
4. Reserve video files lost when the container was replaced were restored by re-rendering all 8 (Dec 5).
5. The map series was renumbered with no gaps after your helicopter decision. The site pin was corrected and the
   correction logged (Dec 5).

## 13. Remaining owner dependencies (`docs/OWNER-TODO.md`)

- **Security:** the Impact login alert (#20). Reply "it was me", or secure the account.
- **Instagram:** the insights permission (#15). Without it, Reel views and reach stay unavailable.
- **Amazon:** the sign-up date (the "Welcome to Amazon Associates" email, in another inbox) and an Associates report
  export. Together they decide the 3-shipped-sales-in-180-days review.
- **Blocked policy hosts:** allow support.google.com if you want YouTube help pages read directly.
- **Spanish channel:** phone verification for custom thumbnails (#9) and the channel page (#17).
- **Your decisions:** retitle the trivia video (#16), repository history cleanup (#18), where the tracker demo videos go
  (#19), and whether to publish the held Spanish tattoo Short.
- **Studio steps:** pin our comments (#10), the TikTok site link (#11), one gameplay test session (#12), post the long
  map walkthrough (#13), and the Facebook sharing setting (#14).

## 14. Recommendations

**Five most important for next week:**

1. **Follow up the Ultimate Edition cars Short now.** It has about 6× the 24 h median. Let `studio.opportunities` verify a
   follow-up. English is booked solid through Dec 19, and approved, numbered Shorts can't be displaced, so it needs your
   OK to swap a non-numbered booking (rules allow 2 swaps per language per 7 days).
2. **Spanish: switch to search guides.** Prepare the Dec 11 decision for search-guide Shorts ("dónde / cómo") as the main
   format. Feed share is 5% against the 25% threshold.
3. **Fix the measurement gaps.**
   - Spanish 24 h / 72 h snapshots, which block both Spanish experiments.
   - The gift-finder event: confirm it fires.
   - The Instagram insights permission.
   - The Amazon export.
   Without these, money and experiments can't be judged.
4. **Raise reliable map locations from 32 toward 100.** The single gameplay test session (#12) is the fastest way.
   Direct-read verification continues alongside it.
5. **Fill the reserves to 7 + 7.** English is at 3 and Spanish at 5. This is what keeps every slot filled while the
   gate holds weak items.

**Keep / improve / replace / discontinue:**
- **Keep:**
  - the gate and the 3:45 AM upload run
  - nightly fact re-checks
  - the worker running routine jobs on the smaller model
  - one daily report
  - map/location and search-phrase titles
- **Improve:**
  - the Spanish snapshot gap
  - reserve records: they drop stale entries automatically, and renders aren't byte-identical across containers
- **Replace:** the per-slot wake-up turns with a plain script that alerts only on failure (16 turns in this window, all
  "public").
- **Discontinue:** broad audits and repeated research by helper agents. Dec 1 alone used 4,895 calls, about 2,350 of
  them by helper agents.

**Running on a smaller Claude subscription:**
- **Evidence:**
  - Dec 3–5 used 74–214 calls a day in this container.
  - All 16 slots were filled and confirmed public during the trial.
  - Dec 1, with helper agents, used 4,895 calls.
  - Routine publishing therefore doesn't need the large plan.
- **What still costs most:** large context per call, 240K–840K tokens read per call in the main chat. Shorter sessions,
  and earlier summarising, cut this the most.
- **What isn't known yet:** whether the Pro plan is enough. It needs the worker's own usage, which can't be measured from
  here; measure it before the December end-of-month comparison (decision december-max-temporary).
