# Competitor audit + business expansion (owner Nov 29) — what we did, what's next

Rules kept: no copied assets, code, data, branding or scripts; no competitor map data imported (no commercial
license); $0 spent; 56 Everygen credits untouched; every unavailable number says "unavailable".

## 1. Competitor comparison (evidence level stated per row)
Our network can't open these sites (environment allow-list; docs/OWNER-TODO.md item 1), so rows marked *search
summary* come from web-search results about the sites, not from reading them. **Not inspected** = nothing reliable found.

| Site | What it offers (evidence) | We have | We lack |
|---|---|---|---|
| gtabase.com/gta-6/map | ~940-960 locations in 38-43 categories (two search snapshots disagree), category toggles, progress tracking for guests (browser) and members (cross-device), community-submitted locations credited to contributors, vehicles database ~298 cars filterable by class/maker (*search summary*) | official Rockstar map tiles, 52 pins / 40 trackable in 6 layers, browser progress, hide found, next unfound, search, share link, full screen, EN+ES | scale (52 vs ~950), vehicle database, accounts/cross-device sync, community submissions |
| Timesaver.gg map | 23 verified places, 8 layers, browser-saved progress (*search summary*) | more pins, Spanish version, linked videos | - |
| State of Leonida (map.stateofleonida.net) | fan map, ~1,600 markers, mostly pre-launch (trailers/screenshots/leaks) (*search summary*) | post-launch, official map, no leaks | marker volume |
| Leonida Guide (Italian) | interactive map + 100% tracker, no account (*search summary*) | EN+ES | - |
| gtamap.io, sixintelhq.com/map, leonidawanted.net/mapa, mygta6map.com/es, gtaseriesvideos.com | **not inspected** (not in search results; network blocks direct reads) | - | unknown |

What players come back for on the big sites (search summaries): saved progress, completeness (every collectible),
filters, and a database to look things up. Our honest edge: official map art, every spot sourced (2+ guides), a
video for many spots, Spanish pages, no leaks.

## 2. Genuine gaps, prioritized (value ÷ cost, $0 only)
1. **Video ↔ map link** (DONE today): each pin opens our public video about it (34 pins mapped; 15 have a public video
   now, more as Shorts go public; never a scheduled/private one).
2. **Returning reason** (DONE today, test): "Today's spot" + "Save" favourites (browser only, no account).
3. **Short → tutorial → site path** (DONE today): Related video now points vehicle/money/secrets Shorts at our public long
   tutorials first (their links are clickable); checklist content/learn/related-videos.md (19 rows).
4. **First-hand proof** (DONE today): test records; "we tested it" is blocked unless a complete record exists.
5. Chapter/spoiler filter on the map (DONE Nov 29): pins that state a chapter get "From Chapter N" and a "My chapter"
   filter hides later spots (numbers only, no story detail).
6. Collectible **routes** (shortest order through a category): needs our gameplay to verify travel; after captures.
7. Vehicle database: large and better served by GTABase; **not worth building** (no differentiation). Our angle is
   the vehicle-ownership tutorial instead (pilot below).
8. Accounts / cross-device sync: rejected (auth + storage cost, privacy load).

## 3. Funnel (owner #2)
Shorts description/comment links aren't clickable (support.google.com/youtube/answer/13748639); a Short's **Related
video** is (answer/14075157). Path: Short → Related video = our long tutorial in the same cluster (else the best Short)
→ long video description with clickable vicereplay.com guide + /v/ link → guide with the map → map pin → our video.
Checked Nov 29 via the API: both public long tutorials carry clickable guide links and chapters (ATM guide n78uk6y2gKE:
1 view; map secrets nbxIU7S67c4: 0 views) — the funnel's middle step currently gets no traffic, which is what the
Related-video change targets. Owner-only steps are in docs/OWNER-TODO.md (Related video rows, channel-profile links).

## 4. New formats (owner #4): one picked, four parked
| Format | Audience | Cost | Original value | Demand evidence | Website | Decision |
|---|---|---|---|---|---|---|
| **Complete tutorials (long, 3-6 min)** | EN players searching "how to …" | $0, 1-2 h each + owner clips | one ordered answer + map + our tests | autocomplete for keep/register/sell cars, mod shop, ATM | each = a guide's video, Related-video target | **PICKED**: pilot docs/LONGFORM-PILOT-VEHICLES.md after the Dec 4 review |
| Collectible routes | completionists | $0 + 30-60 min gameplay per route | verified order, timing | "all … locations" queries (to measure) | map route layer | after gameplay exists |
| Mythbusters (first-hand tests) | EN+ES | $0 + owner test clips | real tests (first-hand records) | rumours in comments/topic backlog | "tested" boxes on guides | after the first 3 test records |
| Real Miami vs Vice City | EN + strong ES/Latino | $0 + optional owner filming | documented comparisons | "lugares reales" low competition (ES) | real-vs-game page | optional series, rules below |
| Settings / hardware | buyers | $0 | measured settings | storage/PS5 Pro pages have impressions | 11 existing guides | no new format: improve existing pages only |

**Nov 29 addition (owner "External research" #15): the one extra format experiment = Spanish-first player questions.**
First item: "¿Se pueden comprar casas en GTA 6?" (proposal es-comprar-casas, produced Nov 30). Why this one: observed
Spanish autocomplete demand ("gta 6 comprar casas", "se podra comprar casas en gta 6"), verified answer (VGC + 4 more),
$0, no gameplay needed, and it builds the Spanish channel's own angle instead of translating English Shorts. Measure at
24 h / 72 h / 7 d against the Spanish channel's matched-age median (n < 5 = preliminary).

## 5. Optional real-Miami series (owner #5) — only if the owner wants to film
Public landmarks only (e.g. arena exteriors, Ocean Drive, Little Havana streets); never the owner's home, workplace,
car plate, routine or anything that pins down where they live; no faces of bystanders as the subject; film from public
sidewalks; no drones. Wording: "looks like" / "resembles" for visual matches; "inspired by" only when Rockstar or a
2+-source report says so (claim_status). The existing Sahara Arena and Little Cuba Shorts use official screenshots only.
Owner request (optional, one list): docs/OWNER-TODO.md.

## 6. Map priorities (owner #7)
Done: shareable marker links (existing), saved progress (existing), hide found (existing), mobile layout (existing,
re-tested at 390 px today), video tutorial links (new), favourites (new), daily spot (new). Next: chapter requirements
(pin field + filter, spoiler-free: chapter numbers only), verified screenshots per pin (official pack first, owner
captures later), routes (after gameplay). No paid APIs, no accounts, no server storage; attribution stays
"Map: Rockstar Games (official) · pins: Vice Replay".

## 7. Returning-visitor test (owner #8): "Today's spot"
Change: one unfound spot per day, same for everyone, in the map's legend (EN + ES). Period: Nov 30 - Dec 13.
Measure: Cloudflare page views of /guides/gta-6-map-leonida-places/ and /es/guias/mapa-gta-6/ (needs the read-only
token, OWNER-TODO #5; Cloudflare's cookieless beacon reports page views, **not returning visitors**, so returning
visitors stay "unavailable"); Search Console clicks to both pages vs the 14 days before. Success: map-page views per
day up ≥ 20% with flat search clicks (i.e. the extra views aren't search). Without the token the result is "not
measurable yet", never a guess.

## 8. Spanish (owner #9)
Title experiment preserved through Dec 6 (experiments.json). Site: sitemap.xml 81 URLs, sitemap-es.xml 31,
canonical + reciprocal hreflang checked on every page by studio.sitecheck (0 problems Nov 29). Indexing **not
verified** (Search Console Pages report and URL inspection are owner-only: OWNER-TODO #2-3). Differentiation: Spanish
gets the "dónde está" and Miami/Latino angles first; the map's Spanish page now links Spanish videos where public.

## 9. Monetization eligibility audit (owner #10)
Today: EN 15 subscribers, 44,035 lifetime views, 74 videos; ES 0 subscribers, 52 views, 16 videos (YouTube API,
Nov 29). Not in reach of YPP thresholds yet (support.google.com/youtube/answer/1311392), so this is prevention:
- **Repetitive / mass-produced risk**: every Short shares one look (lettering cards, one TTS voice, one theme). What
  protects us: each Short answers a different question with sources, map annotation and real commentary; titles
  vary (only 3 of 43 public Shorts share the "GTA 6 <X> location" pattern). What raises the risk: more TTS card Shorts
  with no gameplay. Action: real gameplay first (capture plan), first-hand tests, max 1 new Short/day (kept).
- **Flag for the owner (no removal)**: the public long video "GTA 6 Trivia: 50 Facts, Leaks & Spoilers (Quiz)"
  (kSufP4pt08I, 13:45) has "Leaks & Spoilers" in its title, against our own no-spoilers/no-leaks rule. Recommendation:
  retitle (e.g. "GTA 6 Trivia: 50 Questions (Quiz)") after the owner checks the content; nothing is removed without a
  documented reason and the owner's OK.
- Reused content: official screenshots always under our cards and narration (studio.vice publish blocks bare footage).

## 10. Measurement (owner #11): where each number comes from
| Metric | Source we can read | Status |
|---|---|---|
| Views, likes, comments per video | YouTube Data API | measured |
| Engaged views, viewed vs swiped away, stayed-to-watch | YouTube Studio only | owner screenshot (/stats); otherwise "unavailable" (engaged views / views is reported separately as the engagement ratio, never as stayed-to-watch) |
| Avg view duration, % viewed, subs gained | YouTube Analytics API (studio.growth) | measured where the token allows |
| Subs per 1,000 engaged views | Analytics + Studio | partial (proxy labelled) |
| Returning viewers | Studio only | unavailable |
| Search / Related-video traffic sources | Analytics API traffic sources (studio.growth "sources") | measured where reported |
| Long-form watch time | Analytics API | measured |
| Website referrals, repeat visits | Cloudflare (token missing) | not measurable yet; repeat visits not offered by the beacon |
| Search clicks/impressions | Search Console via Windsor (trial) | measured |
| Affiliate clicks, earnings | Associates report import | not available until a report is imported |

## 11. Three experiments (evidence-backed)
1. **Related video → long tutorial** (vehicle, money, secrets Shorts). Evidence: long tutorials have 0-1 views while
   Shorts in the same clusters have hundreds. Measure: Related-video traffic into n78uk6y2gKE / nbxIU7S67c4 (Analytics
   traffic source) and their views, 14 days after the owner sets the rows. Success: ≥ 1% of the Shorts' views reach the
   tutorial.
2. **Today's spot** (above).
3. **Map pin → our video**. Evidence: map pages have Search Console impressions; spots now link 15 public videos.
   Measure: YouTube "External" traffic from vicereplay.com (Analytics) for linked videos, Nov 30 - Dec 13 vs before.
   Success: any measurable external traffic from the site (today: unmeasured, so baseline = "unavailable").

## 12. 30-day plan (owner #13)
- **Week 1 (Nov 30 - Dec 6)**: gameplay capture session (one plan), Related-video rows set, competitor comparison kept
  current, long-form pilot ready to produce after the Dec 4 review; experiment readouts Dec 6.
- **Week 2 (Dec 7-13)**: map chapter field + spoiler-free filter, pins get owner screenshots, funnel numbers (exp. 1, 3).
- **Week 3 (Dec 14-20)**: one format (complete tutorials, if the pilot passes) + read the returning-visitor test.
- **Week 4 (Dec 21-27)**: evaluate everything against the success lines above; keep, change or drop.
Throughout: 52 booked Shorts unchanged except fact fixes, max 1 new Short/day, $0 spend.
