# Spanish demand and guide research (2026-11-30)

Research task for Vice Replay en Español and vicereplay.com/es/. Not the daily director run. Nothing here is published:
the drafts are in `content/drafts/guides/`. Nothing was committed, and nothing in site/, episodes/,
approved_queue.json or tools/ was edited.

**Limits of this research (read first)**
- Autocomplete shows what people type, not search volume. It came from Google es-MX, Bing es-MX and YouTube suggest
  (hl=es), using `studio.search_demand` and `studio.topicscan` helpers. Each research question got 5 to 10 seed
  phrases. The Google `gl=es` (Spain) results were identical to Mexico's, so Spain is not a separate signal here.
- Network: from this session, **only rockstargames.com could be read directly**. Every other outlet (Xbox Wire,
  PlayStation, GameSpot, PC Gamer, Vandal, LevelUp and the rest) was refused by the proxy, so those claims are
  **search-summary**. Each was read through several independent search summaries, but none was opened. The
  Rockstar Newswire post of Nov 10 exists (HTTP 200, title "Pre-Load Grand Theft Auto VI Now"). Its body loads from
  graph.rockstargames.com, which is blocked, so its cloud and Remote Play wording comes only through the press.
- Every source below was accessed 2026-11-30.

## 1. Demand ranking (strongest evidence first)

"Clean completions" means distinct GTA 6 completions on the topic, with GTA 5, Portuguese, leak, real-world-money
and wallpaper noise removed. Seed counts differ by topic, so compare with care.

| # | Research question | Evidence | Strength |
|---|---|---|---|
| 1 | **Console compatibility (PS4 / Xbox One / PC / cloud / phone)** | All 4 engines. Every one of the 10 seeds returned GTA 6 completions: "gta 6 se puede jugar en play 4", "...en xbox one", "gta 6 en que consolas se puede jugar", "gta 6 que consolas son compatibles", "gta 6 xbox one cloud gaming", "gta 6 estara en la nube de xbox", "gta 6 nube pc", "gta 6 plataformas switch 2", "gta 6 para celular android". Today's search_demand GAPs: "gta 6 donde se podra jugar" (17), "gta 6 donde se puede jugar" (12). topic-backlog.json: "se puede jugar en ps4 / xbox one / pc" is RECURRING (Nov 29 + 30, YouTube) and not covered | **Strong, observed** |
| 2 | **Cheats (trucos)** | 18 clean completions on all 4 engines: "gta 6 trucos", "gta 6 trucos ps5", "trucos para gta 6 ps5", "gta 6 claves", "trucos gta 6 ps4 / xbox one / xbox 360 / pc / xbox series s", "gta 6 tendra trucos". search_demand: "gta 6 trucos ps5" (10). **"cómo activar trucos" has 0 completions**: people type "trucos" plus a platform, not "activar" | Strong |
| 3 | **Where to buy clothes (ropa)** | Autocomplete is weak: "gta 6 ropa" and "gta 6 ropa militar" (Google MX/ES, YouTube); "dónde comprar ropa" has no completion. Observed on YouTube: the Spanish clothing Short set the channel record (109 views in 15 h, from the owner) | Medium. Observed on YouTube, weak in autocomplete |
| 4 | Money (dinero) | 12 clean completions on all 4 engines: "como conseguir dinero en gta 6", "gta 6 dinero infinito / ilimitado / rapido / facil", "ganar dinero gta 6". Much of the noise (11 hits) is about real money: "dinero recaudado / invertido / real". Already covered by /es/guias/como-ganar-dinero-gta-6/ | Strong, already covered |
| 5 | Buying houses (casas) / property | 8 clean completions (Google MX/ES, YouTube): "gta 6 comprar casas", "se pueden comprar casas en gta 6", "en gta 6 se podra comprar casas", "gta 6 casas", "gta 6 propiedades". No dedicated Spanish page exists. A Spanish Short is booked for Dec 3 | Medium |
| 6 | Where to buy shoes (zapatos) | 6 clean completions: "gta 6 tienda de zapatos", "gta 6 zapatos", "gta 6 zapateria", "gta 6 tenis", "habra tienda de zapatos en gta 6". A large share of "tienda de zapatos" demand is **leak intent** ("filtraciones", "sin censura", "cyberlink"), which we do not serve. "dónde comprar zapatos" has no completion | Medium, partly unusable |
| 7 | Exclusive clothing (ropa exclusiva) | "ropa exclusiva" has 0 Spanish completions. The 13 hits are **English-typed** in es-MX autocomplete: "gta 6 outfits lucia / jason", "gta 6 ultimate edition outfits", "gta 6 pre order outfits", "gta 6 vintage outfits", plus "gta 6 trajes" | Weak in Spanish, folded into the ropa page |
| 8 | Masks (máscaras) | Google MX only: "mascara gta 6", "gta 6 donde comprar mascaras". Nothing on Bing or YouTube | Weak. Folded into the ropa page; a Short already exists |
| 9 | Storing vehicles (guardar vehículos) | Weakest: "gta 6 garajes" (Google ES), "gta 6 guardar coches" (YouTube); every other completion was GTA 5 | Weak. Covered by carros-robados plus the new casas page |

Decision: one new page for #1. Improve the trucos page for #2. Improve the ropa page for #3, with #7 and #8
folded in. One new page for #5, which absorbs #9. A light improvement for #6. Money (#4): no draft, because the
methods weren't re-verified today. See "Flags".

## 2. Verified facts (per claim)

Evidence class: official / corroborated (2+ independent non-fan outlets) / reported (guides, or one outlet) /
disputed / unverified. "direct" means read from the page itself; "summary" means search summary only.

### Platforms

| Claim | Sources (outlet, how read) | Class | Limitations |
|---|---|---|---|
| GTA 6 is out "worldwide for PlayStation 5 and XBOX Series X\|S" | rockstargames.com/VI (Rockstar, **direct**) | **official** | The page has no PS4, Xbox One, PC or cloud mention |
| Playable on **Xbox One** (and Series X\|S) through **Xbox Cloud Gaming**, with Xbox Series S graphics settings | Rockstar Newswire 89834o94713o21 (title direct, body via press); Xbox Wire news.xbox.com/en-us/2026/11/10/grand-theft-auto-6-comes-to-xbox-cloud-gaming-november-19/ (summary); GameSpot, TweakTown 114599, Digital Trends, Windows Central, GamingBolt, Insider Gaming (summary) | **corroborated** (official per press) | The Rockstar and Xbox text was not read directly |
| You must **buy the game**; GTA 6 is **not in Game Pass** | GameSpot, Windows Central, Digital Trends, Beebom (summary) | corroborated | — |
| Cloud access through Game Pass tiers or bought cloud hours; caps of 15 / 10 / 5 h per month by tier; $3.99 for 10 h | Nerdschalk, NewsBytes, one unnamed report (summary) | **disputed / unverified** | Figures differ between outlets and one says the cap may not apply. **No numbers on the page.** |
| No cloud streaming to PC, phone or TV (Xbox consoles only) | GodisaGeek (quotes Xbox's Matthew Ball), Windows Central, Dexerto (summary) | corroborated | "At launch"; it could change |
| Cloud exclusivity for Xbox | The Verge report (Oct) vs Matthew Ball's denial (GodisaGeek, GamingBolt) | **disputed** | Page says "no exclusive taken as fact" |
| **No PS4 version**, no PlayStation cloud announced | Official platform list (direct) + Giga, Stealthy Gaming (summary) | official (version) / corroborated (no cloud announced) | "Not announced" wording only |
| **Remote Play** supported on PlayStation and Xbox | Rockstar Nov 10, via GamingBolt, Insider Gaming, Nerdschalk (summary) | corroborated (official per press) | Exact Rockstar wording not read |
| No PC version or date; a report says early 2027 | Existing /es/guias/gta-6-pc/ (checked Nov 26) + official list | official / reported | Not re-checked beyond the platform list |
| Switch 2, phone: not announced | Official list (direct) | official (by omission) | — |

### Cheats

| Claim | Sources | Class | Limitations |
|---|---|---|---|
| Cheats unlock only after the main story; most also need their own challenge | Shacknews 151400, TweakTown 114769, LevelUp, Red Bull (es), Insider Gaming (summary); Eurogamer via VGTimes and PC Gamer (cited on the live page) | corroborated | — |
| Activation: D-pad up (phone), **hold L1 and press R1** (LB/RB), then the D-pad sequence | Shacknews, Insider Gaming, Red Bull, Elite Guías, LevelUp (summary) | corroborated | **Wording change:** the live page says "mantén L1 + R1" |
| While a cheat is active: no saving, trophies and achievements off for the session; reload an earlier save or restart to get them back; the account isn't affected | Beebom, games.gg, tracker.gg, Bloxodes (summary) + PC Gamer/Eurogamer (live page) | corroborated, one detail **disputed** | One guide says saving still works; the page tells readers to save first |
| 61 cheats in total | Red Bull, TweakTown, Insider Gaming (summary) | corroborated | Category split from one source; not used |
| $250,000 = ↑ → ↓ ← ↑ ← ↓ →; body armor = ↓ ↑ ← ↑ ↑ ↑ ↑ ↑ ↓ ↓ (100 workouts) | Re-checked today: Dexerto wiki + Red Bull (summary); the live list was cross-checked Nov 19 in GameSpot, PC Gamer, GamesRadar, Screen Rant and Vice | corroborated | The other 5 codes are carried over from Nov 19, not re-read today |
| "GTA 6 cheat phone numbers" are GTA 5 codes | Red Bull (summary) | reported (one outlet) | Worded as "según Red Bull" |

### Clothes, shoes, masks, exclusive clothing

| Claim | Sources | Class | Limitations |
|---|---|---|---|
| Stock 305: Stockyard streetwear store, "unique and exclusive looks", **only open with the Ultimate Edition**; Vice City Style exclusive outfits and tattoos; Goodtime Gear (Macca the Gator apparel) | rockstargames.com/VI/ultimate-edition (**direct**) | **official** | — |
| Vintage Vice City Pack: Jason's pastel linen suit, Lucia's red sequin dress, '55 Vapid Stanier plus the Shore Court garage | Rockstar page (**direct**) | official | — |
| …it came only with **digital purchases made by Nov 19** | Technobezz, PC Gamer, PS Store listings (summary) | **disputed** | Rockstar's page still shows it as an add-on ("Purchase this add-on") with no price. See Flags |
| Change clothes at the safehouse wardrobe | VGC, Gfinity (summary) | corroborated | — |
| Wardrobe also at clothing stores and gyms | Gfinity, All Things How (summary) | reported | Hedged "según las guías" |
| Outfits stored in the car trunk | Beebom, All Things How, others (summary) | reported; slot counts and wanted-level effect **disputed** | No numbers; no police claim |
| First mask at Chuck's Tackle & Shot, Key Lento, east of Jason's house | PC Gamer, PCGamesN, GamesRadar (summary, also in the mask Short's ledger) | corroborated | — |
| Equip a mask: hold L1/LB, Items | All Things How, Shacknews (summary) | reported | — |
| A mask makes you harder to identify but doesn't clear your wanted level | All Things How, Dork (summary, same as the mask Short's ledger) | reported (hedged) | Today's searches found no third source |
| $35 bandana | Game8, gamerblurb (guide sites) | reported | **Cut**: "check the price in the store" |
| 67 clothing stores (GTABase 77); 17 shoe stores (GTABase lists 14); Flip Flop House in Key Lento | PowerPyx, Gamertweak, TheClick, Playnews (guide sites) | reported | No non-fan outlet; kept with "según las guías" |

### Property

| Claim | Sources | Class | Limitations |
|---|---|---|---|
| No houses, apartments or businesses for sale in story mode; safehouses come with the story; garages only | VGC, Beebom, Mobalytics, Bloxodes, gta.guide/HappyGamer (summary) | **reported** (kept as guide-reported, as instructed) | A Brazilian source says "Rockstar confirmed" this; not used |
| Vice City Real Estate app from Chapter 2, after "Daily Driver"; 8 garages | VGC, Bloxodes, games.gg (summary) | reported | — |
| Prices: Mitchell Auto Center $4,000, 7th Avenue $12,000, Store 'N' Bolt $16,800, Atlantic Court $40,000 | Mobalytics, Beebom, games.gg, VGC (summary; same as the live carros page) | reported | The other 4 garages: prices differ, not given |
| Each bought garage adds one vehicle slot | Mobalytics, games.gg (summary) | reported | **New since the carros page** ("no decimos cuántos caben"). Confirm before publishing. Number of story garages disputed (2 or 4): no total given |
| Paradise Garage (Watson Bay, Ultimate, with the Dominator Buggy) and Shore Court (Ocean Beach, Vintage pack, with the Stanier); both have a weapon locker and a place to deposit stolen goods to fence | Rockstar Ultimate Edition page (**direct**) | **official** | — |

### Cut or left unverified
- Cloud hour caps and prices; cloud exclusivity; trunk outfit counts; whether a clothing change clears the wanted level; bandana price; which story safehouses exist (spoiler risk); GTA+ "optional benefits for Jason and Lucia" (official line, but no detail on that page).
- Whether a PS4 can be a Remote Play client for a PS5 (not checked, not claimed).

## 3. Drafts (all in `content/drafts/guides/`)

| File | Type | Target searches | Notes |
|---|---|---|---|
| `donde-se-puede-jugar-gta-6.json` | **NEW** (no English equivalent, `pair: null`) | gta 6 donde se puede jugar / se puede jugar en play 4 / xbox one / nube / celular | Console-by-console table, Xbox One cloud, why not PS4, Remote Play, fake downloads; 5 FAQ, 11 sources |
| `comprar-casas-gta-6.json` | **NEW** (`pair: null`) | gta 6 comprar casas / se pueden comprar casas / propiedades / garajes | Landing page for the **Dec 3 Spanish Short gta6-comprar-casas-es** (its description links to carros-robados today). Overlaps the carros-robados "Garajes" section: see Flags |
| `trucos-gta-6.improved.json` | IMPROVES /es/guias/trucos-gta-6/ | gta 6 trucos (+ps5/ps4/xbox one), claves, dinero infinito | **The live page is built in tools/site_guides.py (guide("trucos-gta-6"…)), not a JSON.** Publishing this means moving it to site/guides/ and removing the guide() call (main chat). Adds the step-by-step (L1 then R1), what you lose, the PS4/Xbox One answer, dinero infinito, 61 total. Uses "$250,000" (Latin American number format) instead of "250.000 $". Links to the new consolas page, so publish both together |
| `tiendas-de-ropa-gta-6.improved.json` | IMPROVES the live JSON | gta 6 ropa / donde comprar ropa / máscaras / outfits | Adds how to change clothes, masks (supports tonight's mask Short), exclusive clothing (official), Vintage pack caveat |
| `tienda-de-zapatos-gta-6.improved.json` | IMPROVES the live JSON (adds the missing `pair`) | gta 6 tienda de zapatos / zapatos / tenis | Count disagreement, where you put shoes on, a one-line "not the leak" disambiguation. Still a short page: substance is limited to guide sources |

Improved files keep the original `date` and set `modified: 2026-11-30` (changing `date` would rewrite datePublished).
New pages use `date: 2026-11-30`. No affiliate links, no gear boxes, no story spoilers. All titles are 60
characters or fewer and contain "GTA 6". "carros", "cajuela", "celular" and "tenis" are used throughout.

## 4. SEO check (read-only, built site /home/user/vicereplay-site)

Pages checked: tiendas-de-ropa-gta-6, carros-robados-gta-6 and trucos-gta-6, plus tienda-de-zapatos-gta-6 and como-ganar-dinero-gta-6.
- **Canonical:** self-referencing on all five (`https://vicereplay.com/es/guias/<slug>/`). `html lang="es"`; robots `index,follow`.
- **hreflang:** each has en + es + x-default (x-default goes to the English page), and the English pages point back, so the pairs are reciprocal. /es/ ↔ /guides/ are also reciprocal. There is no sitemap-level hreflang; HTML-only is valid.
- **Sitemap:** all five are in sitemap-es.xml (33 URLs) and also in sitemap.xml; robots.txt lists both sitemaps. lastmod matches dateModified (trucos is still 2026-11-19).
- **Internal links:** every Spanish guide is linked from /es/. Inbound links from other /es/ pages: carros-robados 12, trucos 9, zapatos 4, dinero 4, **ropa 3** (the page behind the record Short has the fewest).
- **Spanish has no guides hub:** `es/guias/index.html` doesn't exist, while English has /guides/. In the Spanish BreadcrumbList, position 1 is the English home (`https://vicereplay.com/`) and "Guías" points to `/es/`.
- **No `og:locale`** on Spanish pages.
- **Titles over 60 characters:** carros-robados (67), trucos (65). Meta descriptions run 154-173 characters.
- **Search Console** (searchconsole-2026-11-30.json, 28 days): 0 Spanish pages with impressions vs 19 English; the data lags about 2 days. Zero impressions doesn't prove the pages aren't indexed. Whether sitemap-es.xml is submitted, and whether the Spanish URLs are indexed, can only be checked by the owner (URL Inspection; docs/SEARCH-CONSOLE-STEPS.md).

## 5. Spanish Short ideas (Spanish-first, not translations; each needs a proposals.json record before production)

| Idea / natural title | hook_type_es · first_frame | Search phrase · demand | Facts |
|---|---|---|---|
| "¿Se puede jugar GTA 6 en PS4 o Xbox One?" | myth-reality · card: "PS4: NO · XBOX ONE: SÍ (NUBE)" | "gta 6 se puede jugar en play 4" · observed (YouTube suggest, recurring 2 days, uncovered) | official + corroborated. Primary: search-demand. Page: donde-se-puede-jugar-gta-6 |
| "Cómo jugar GTA 6 en Xbox One (por la nube)" | immediate-answer · Xbox One + cloud icon + "COMPRA EL JUEGO + NUBE" | "gta 6 xbox one cloud gaming" · observed (Google + YouTube) | corroborated; leave out hour caps. connected-tutorial |
| "GTA 6 para celular no existe: cuidado con los APK" | myth-reality · "APK DE GTA 6 = FALSO" | "gta 6 para celular", "gta 6 apk" (search_demand GAP 10) · observed | official (platform list); Remote Play hedged. search-demand |
| "Cómo activar los trucos de GTA 6 (y lo que pierdes)" | immediate-answer · phone open + "L1 + R1" | "gta 6 trucos ps5" · observed. Different angle from the existing "trucos que sí funcionan" Short (codes) | corroborated. connected-tutorial |
| "La tienda de ropa que solo abre con la Ultimate: Stock 305" | location-info / before-you-buy · official stock-305 screenshot + "SOLO ULTIMATE" | "gta 6 ultimate edition outfits" (English-typed in es-MX) · observed, weak in Spanish | official. experiment |

## 6. Flags for the main chat
1. **Vintage Vice City Pack:** the published Spanish Short "Los 8 OUTFITS de Lucia… uno ya no se consigue" says the pack was pre-order-only. Rockstar's Ultimate Edition page (read today) still offers it as an add-on ("Purchase this add-on"), with no price. Treat the claim as **disputed** and check the PS Store or Xbox Store before repeating it.
2. **Garage capacity:** the new casas page says one slot per garage (Mobalytics, games.gg, search-summary). The live carros-robados page says it won't give a number "hasta que dos fuentes coincidan". Two guides now agree; decide whether that meets the bar.
3. **Overlap:** when comprar-casas-gta-6 goes live, consider cutting the carros-robados "Garajes…casa" section to a short summary that links to it. Also point the Dec 3 casas Short's description at the new page.
4. **Money page:** como-ganar-dinero-gta-6 still uses "coches", and has no "dinero infinito" or "dinero rápido" FAQ (both are observed searches) and no link to carros-robados. It needs a small edit; not drafted because the methods weren't re-verified today.
5. **Network:** direct reading of outlets (including news.xbox.com and playstation.com) was blocked in this session. For first-hand reads of Xbox Wire, the PS Store or Rockstar Support, those hosts would need to be allowed.
