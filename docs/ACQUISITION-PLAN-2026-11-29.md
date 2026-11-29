# Aggressive organic acquisition: what changed, the evidence, the 7-day experiment (Nov 29, 2026)

Owner directive Nov 29 ("VICE REPLAY — AGGRESSIVE ORGANIC CUSTOMER ACQUISITION"). Spending: $0. Nothing was posted or
sent except the one change the owner authorized (the Spanish channel description). Outreach drafts are in the private
business record in Drive, not here (prospective correspondence stays out of public repos).

## 1. What changed today (live and checked)

| Change | Where | Check |
|---|---|---|
| Spanish channel description: leads with map spots, secrets and guides; 3 clickable https links (map, free tracker, all Spanish guides) through counted paths; no affiliate link | YouTube "Vice Replay en Español" (`python -m studio.youtube_es description`) | read back from YouTube: matches (the first read lagged a few minutes); keywords, banner and trailer untouched |
| 7 counted channel links (`studio/sitelinks.py` CHANNEL_LINKS): noindex, canonical to an existing page, utm kept | vicereplay.com/v/... | all 7 return 200 on the live site |
| "Lost your car or got it impounded?" (EN) / "¿Perdiste tu carro o te lo llevaron al depósito?" (ES), 19 Pay 'n' Sprays, impound FAQ, 11 sources | stolen-cars guides | live; how-to pages link to the section anchor (click-tested) |
| IndexNow ping for changed pages | Bing/Yandex | HTTP 200 = submitted, **not** indexed |
| Related-video checklist ordered by views, with the clickable site page each follow-up leads to | content/learn/related-videos.md | 15 EN + 5 ES rows |
| Website demo videos v2 (EN 19 s, ES 25 s) | output/website-demo-progress/ (not in git) | 1080x1920, -15.4 / -14.3 LUFS, narration transcribed back, overlays inside the Shorts safe zone |

## 2. Evidence (real data only)

**Google Search Console, Nov 15-27** (data lags ~2 days): 608 impressions, 26 clicks, 17 pages with any impression.
Per day (clicks/impressions): Nov 21 1/47, Nov 22 3/87, Nov 23 2/88, Nov 24 2/110, Nov 25 5/111, Nov 26 9/104, Nov 27 4/52.

- **The map, the progress tracker and every Spanish page had ZERO impressions** in that window, and there was **no
  Spanish query at all**. All three are in the sitemaps. The products we push are not in Google yet: indexing requests
  (owner step 1) matter more than another page.
- Brand confusion: 9 "viceride"/"vice play" query rows land on our home page (another site's name).
- PS5 Pro page: baseline in section 7.
- **Site visits (Cloudflare): UNAVAILABLE** until the owner adds the read token (docs/WEBSITE-ANALYTICS.md). Not zero:
  unknown. The /v/ channel links are counted the moment the token exists (the beacon is already on every page).
- YouTube: last view snapshot Nov 28 18:08 UTC (content/learn/history.jsonl). Spanish Shorts: no snapshot yet (n/a).

## 3. Owner steps, in order of expected impact

1. **Search Console > URL inspection > Request indexing** for these 6 URLs (steps: docs/SEARCH-CONSOLE-STEPS.md):
   `https://vicereplay.com/guides/gta-6-map-leonida-places/`, `https://vicereplay.com/progress/`,
   `https://vicereplay.com/es/guias/mapa-gta-6/`, `https://vicereplay.com/es/progreso/`,
   `https://vicereplay.com/guides/gta-6-stolen-cars-guide/`, `https://vicereplay.com/es/guias/carros-robados-gta-6/`.
   A request is not indexing; we report it as "requested" until Search Console shows impressions.
2. **Related videos** (Studio > Content > Shorts > Details > Related video): the top rows of
   content/learn/related-videos.md, highest views first: CGAd-LB82d4 (shoe store, 1,220) -> YlVyesTxTZg;
   Wl6K3f5FtVU (NOT ENOUGH SPACE, 981) -> sEg8EWL2XPA; yBc7KGUJWsc (Backrooms, 698) -> nbxIU7S67c4 (leads to the map
   guide); vkvg5KPqb70 (Chapter 1 money, 580) -> n78uk6y2gKE (leads to the ATM guide); Ocu-HYE9Ygw (403) ->
   n78uk6y2gKE. Tell the main chat `python -m studio.related done <ids>` afterwards.
3. **Profile links** (owner-only): English channel (Studio > Customization > Basic info > Links), title "Free GTA 6 map
   + tracker", URL `https://vicereplay.com/v/channel-progress/`; Spanish channel links section
   `https://vicereplay.com/v/canal-es-progreso/` ("Mapa y progreso gratis"); Instagram bio `https://vicereplay.com/v/ig/`;
   TikTok bio, only if the account already shows a website field, `https://vicereplay.com/v/tt/` (don't change the
   TikTok account type for this).
4. **Demo videos**: post them where the owner chooses (TikTok and Instagram by hand; on YouTube only as a marked
   experiment in a FREE slot through the gate, never displacing a numbered map Short). Copy is in section 4.
5. **Interactive Game Maps directory**: file the prepared issue (draft and checklist in the private record). Open the
   map in a private window first: the maintainer checks that the map loads.
6. **Cloudflare read token** (measurement) and **Bing Webmaster Tools** (import the site from Search Console).

## 4. Demo videos: suggested copy

**English (vicereplay-tracker-demo-en.mp4)**
- Titles (under 60 characters): "GTA 6 100% tracker: free, no account" / "Track your GTA 6 progress for free" /
  "GTA 6 completion tracker (free website)"
- YouTube description: "Free GTA 6 progress tracker: pick your chapter (spots that open later stay hidden), mark the
  map spots you've found and the vehicles you own. Saved in your browser: no account, no sign-up. English + Spanish.
  vicereplay.com/progress/ · It counts what we've verified in 2+ guides, not the game's official 100% list. Fan site,
  not affiliated with Rockstar Games or Take-Two."
- Instagram / TikTok caption: "Trying to 100% GTA 6? 🗺️ Free tracker: pick your chapter, tap the spots you've found,
  tick off your vehicles. No account, nothing to download. Link in bio → vicereplay.com #GTA6 #GTAVI #GTA6Map"
- Comment prompt: "How far are you? Reply with your count (like 12/40) 👇"

**Spanish (vicereplay-tracker-demo-es.mp4)**
- Títulos: "Cómo llevar tu progreso de GTA 6 gratis" / "Tracker de GTA 6 para el 100% (gratis)" /
  "Marca todo lo que encontraste en GTA 6"
- Descripción: "Página gratis para llevar tu progreso en GTA 6: elige tu capítulo (lo que se abre después queda
  oculto), marca los lugares del mapa que ya encontraste y los vehículos que ya tienes. Se guarda en tu navegador: sin
  registrarte. En español e inglés. vicereplay.com/es/progreso/ · Cuenta lo que verificamos con 2+ guías, no el 100%
  oficial del juego. Sitio de fans, sin relación con Rockstar Games ni Take-Two."
- Caption IG / TikTok: "¿Quieres el 100% en GTA 6? 🗺️ Página gratis: elige tu capítulo, marca lo que encontraste y tus
  vehículos. Sin registrarte, sin descargar nada. Link en la bio → vicereplay.com/es #GTA6 #GTAVI #GTA6Español"
- Comentario: "¿Cuántos llevas? Responde con tu número (tipo 12/40) 👇"

Links in Shorts descriptions and comments aren't clickable: the video says the address out loud, shows it the whole
time and ends on it; the clickable routes are profile links, the Spanish description and Related video.

## 5. Social conversion record (one row per video)

| Video | Player question | Page | Related long-form | Best clickable link | CTA | Measurable objective |
|---|---|---|---|---|---|---|
| Tracker demo EN | "How do I track what I've found?" | /progress/ | GTA 6 map secrets guide (nbxIU7S67c4) | profile link /v/channel-progress/, IG /v/ig/ | "Just visit vicereplay.com" | visits on /v/ig/, /v/tt/, /v/channel-progress/ (needs token) |
| Tracker demo ES | "¿Cómo llevo mi progreso?" | /es/progreso/ | none in Spanish yet | Spanish description /v/canal-es-progreso/ | "Solo entra a vicereplay.com" | visits on /v/canal-es-progreso/ (needs token) |
| Shoe store Short (1,220 views) | "Where do I buy shoes?" | map, shops layer | none on this subject | Related video -> mask Short (no clickable site link) | map prompt | gap: needs a long tutorial on shops (decide at the Dec 4 review) |
| NOT ENOUGH SPACE Short (981) | "How much space do I need?" | /guides/gta-6-storage/ | none | Related video -> PS5 Short (no site link) | storage guide | gap: same as above |
| Backrooms Short (698) | "Where are the Backrooms?" | map pin | nbxIU7S67c4 | Related video -> long guide -> map guide | "Found it? Reply ✅" | Related-video clicks (Studio) |
| Chapter 1 money Short (580) | "How do I make money early?" | /guides/gta-6-atm-robbery/ | n78uk6y2gKE | Related video -> long guide -> ATM guide | guide | Related-video clicks (Studio) |

## 6. Channel landing links (counted paths, no duplicate pages)

`python -m studio.sitelinks channels` prints the current list. Each path is noindex and canonical to an existing page,
so search sees no duplicate content; Cloudflare counts the path (query strings are dropped there).

| Path | Goes to | Lives in |
|---|---|---|
| /v/canal-es-progreso/ | /es/progreso/ | Spanish channel description (set) |
| /v/canal-es-mapa/ | /es/guias/mapa-gta-6/ | Spanish channel description (set) |
| /v/canal-es-guias/ | /es/ | Spanish channel description (set) |
| /v/channel-progress/ | /progress/ | English channel links (owner) |
| /v/channel-map/ | map guide | English channel (owner, optional) |
| /v/ig/ | / | Instagram bio (owner) |
| /v/tt/ | / | TikTok bio (owner, if the account shows one) |

## 7. PS5 Pro page: matched windows, no title churn

- Baseline Nov 20-26 (7 days): 184 impressions, 1 click, impression-weighted position 11.1. Queries Nov 15-27: "is ps5
  pro worth it for gta 6" 31 impressions at 8.5; "gta 6 ps5 pro" 12 at 25.7; "gta 6 fps on ps5 pro" 9 at 14.6.
- Last change: the FAQ update on Nov 26. Measurement window: Nov 27 - Dec 3 (the same 7 days long), read on Dec 5
  (2-day lag). Compare impressions, clicks and weighted position for the page and the three queries above.
- **No title or description change before Dec 5.** With about 1 click a week, any difference is preliminary; no
  causation claims.

## 8. Search gaps

- Done today: impound and lost cars (EN + ES), Pay 'n' Spray count, impound FAQ. Already covered: stolen cars,
  trackers (incl. advanced), garages, keeping stolen vehicles.
- Next, only after 2+ sources agree: controller/driving settings, Spanish settings and trophies ("trofeos"), garage
  capacities, Pay 'n' Spray pins (16 of 19 sit on printed map labels; 3 need a grid square from a guide).
- Captures that would settle what guides disagree on (owner's own play, radio off): G5 Scooter Bros fee screen (two
  distances), G6 Personal map section after two busts, G7 break-in stars, G8 Premium price + one impound retrieval, G9
  Map > Vehicles > Pay 'n' Sprays list, G10 respray during a chase + price, G11 Joey with an impounded car in Chapter 1,
  G12 stash bag after a Scooter Bros retrieval.

## 9. Linkable resources and outreach

- What other sites can link to: the free tracker (no account), the 52-spot map with sources on every spot, the
  impound/lost-car answer.
- Interactive Game Maps (GitHub directory): no GTA VI entry yet; a competing map is in their queue. Issue draft ready
  (private record). Grand Theft Wiki affiliates: their bar is "at least slightly popular"; apply after traction (the
  Dec 4 review), not now.
- Creators: 8 small/mid map-focused channels (4 EN, 4 ES), one personal note each, no payment, no audience claims, only
  through a listed business contact. Drafts in the private record; the owner sends (or not).
- Communities: we haven't been able to read their rules from here. The owner reads each community's rules first; we
  only answer an existing question with a relevant link where self-links are allowed. No ads, no fake accounts.

## 10. Spanish acquisition (from Spanish evidence)

- Evidence: 0 Spanish search impressions and 0 Spanish queries Nov 15-27; the Spanish channel has 5 public Shorts in
  clusters, no view snapshot, and no long video.
- Plan: description links (done), indexing requests for /es/guias/mapa-gta-6/ and /es/progreso/ (owner step 1), the
  Spanish demo, the /v/<slug>-es/ link already in each Spanish Short's description, natural Latin American search
  titles (owner Nov 28). Language isn't location: we don't assume where a Spanish speaker lives.

## 11. Seven-day experiment (Nov 30 - Dec 6; read Dec 7-8)

| | Test | Metric (source) | Baseline |
|---|---|---|---|
| A | Demo videos posted by the owner | views (platform) + /v/ig/, /v/tt/, /v/channel-progress/ visits (Cloudflare) | 0 posts; visits UNAVAILABLE until the token |
| B | Impound section | Search Console impressions on the stolen-cars pages + queries with impound/depósito | 0 impressions Nov 15-27 |
| C | Shareable tracker (counts-only share button, live) | /progress/ and /es/progreso/ visits by referrer (Cloudflare) | UNAVAILABLE |
| D | Long-form tutorial plan for the top Shorts with no long follow-up (shops, storage) | decision at the Dec 4 review (long videos are on hold until then) | none |
| E | Directory listing + creator notes (owner-sent) | listing accepted; referral visits | none |
| F | Clickable links: Spanish description (done), EN profile link, IG/TikTok bios, Related videos (owner) | /v/ path visits; Related-video clicks in Studio | set Nov 29 (ES) |

## 12. Scorecard (baseline; refresh weekly)

| Metric | Baseline | Source |
|---|---|---|
| Google clicks, 7 days | 26 (Nov 21-27) | Search Console |
| Google impressions, 7 days | 599 (Nov 21-27) | Search Console |
| Impressions on map / tracker / Spanish pages | 0 (Nov 15-27) | Search Console |
| Site visits | UNAVAILABLE (no Cloudflare read token) | Cloudflare |
| Visits through /v/ channel links | UNAVAILABLE (same) | Cloudflare |
| Milestones 100 / 500 / 1,000 / 5,000 genuine visits | not measurable yet; Google clicks since Nov 15 = 26 (search only, a lower bound) | Cloudflare once the token exists |

Diagnostic visits (our own checks of the live site) are not audience and are never counted.
