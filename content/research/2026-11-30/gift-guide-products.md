# Gift guide refresh: products and facts (2026-11-30)

Monetization specialist, for the main chat. Draft only: `content/drafts/guides/gta-6-gift-guide.improved.json`
(same schema as `site/guides/gta-6-gift-guide.json`, `date` 2026-11-18, `modified` 2026-11-30). Nothing in `site/`,
`tools/` or config was changed; nothing committed or published.

## 0. What could be read today (read first)

| Host | Result (Nov 30) | Used for |
|---|---|---|
| www.rockstargames.com/VI | **direct** (curl, page HTML incl. the Buy Now dialog data) | editions, formats, add-ons, platforms, ESRB rating, merch link |
| Rockstar Newswire (2 articles) | **direct**, page meta description only (body loads by script) | code-in-box activation; PS5 + Xbox Series X\|S release |
| www.amazon.com | **blocked** (WebFetch: DNS not resolved, host not in the session's allowed list) | nothing: no ASIN, availability or listing text checked |
| www.playstation.com | **blocked** (same) | nothing read directly |
| support.xbox.com, xbox.com, seagate.com, sandisk.com, store.rockstargames.com | not in the allowed-hosts list (get_environment); not attempted after two DNS failures | nothing read directly |
| support.rockstargames.com | allowed, but the help-center search returned an empty reply | nothing |
| WebSearch | works (search summaries only) | candidate products below, labelled search-summary |

Consequence under the task rules ("verify every product on amazon.com and the maker's page; drop anything you can't
verify"): **0 products verified, 0 product links added.** The draft keeps the page's existing, already-approved Amazon
link sets (`gear: ["game","storage","gear"]`, rendered by `gearbox()`), adds no new Amazon links, and turns the
categories into console-specific buying rules plus internal links to the storage advisor and storage guides.

## 1. Demand (why refresh this page)

- Search Console via Windsor (read-only, `content/learn/searchconsole-2026-11-30.json`, last day Nov 28, partial):
  `/guides/gta-6-gift-guide/` 28 days = **117 impressions, 1 click, average position 11.2**.
- Queries named in `docs/GIFT-GUIDE-REFRESH.md` (Nov 29): "gta6 gifts" (pos ~10), "gta vi gift(s)", "gt6 gifts",
  "how to gift someone gta6".
- Spanish: no gift/regalo query in `content/research/2026-11-30/es-demand-and-guides.md`, topic-backlog or search-terms.

## 2. What changed vs the live page

| Part | Live (Nov 18) | Draft (Nov 30) | Why |
|---|---|---|---|
| desc | 212 GB, controller, headset, "digital vs box" | edition-in-a-box, console-matched storage/controller/headset, what not to buy | matches the new sections; no prices |
| lede | generic | "PS5 or Xbox Series X\|S?" first + one-line Amazon disclosure | disclosure now the first thing on the page, before any recommendation |
| 1. The game | "boxed versions are a code in a box" (source: Amazon listing) | Standard = digital or code in box; **Ultimate = digital only**; Ultimate Edition Upgrade + Vintage Vice City Pack add-ons; ESRB M (17+) with Rockstar's descriptors | Rockstar's own edition list (direct); a gift buyer needs the edition/box rule and the rating |
| 2. Storage | PS5 Gen4 SSD + heatsink; Xbox official card | per console: PS5/Slim/Pro M.2 rules (250 GB-8 TB, heatsink), Xbox Storage Expansion Card only, **USB stores but doesn't play**; links to /gear/ advisor + 3 storage guides | same rules as site/gear-advisor.json; stops the most common wrong gift (a USB drive for GTA 6) |
| 3. Controller | "it just has to match the console" | names the match: DualSense (PS5) / Xbox Wireless Controller (Series X\|S) | Xbox buyers had no named option |
| 4. Headset | "comfortable headset that works with their console" | adds the real trap: many wireless headsets are single-console-family | buyer-protective, no product claim |
| 5. Official merch (new) | none | Rockstar Store link (not affiliate), Collector's Box "The Vice City Collection" named as on Rockstar's page; no contents/stock claims | Rockstar's VI page links it directly; useful for fans who already own the game |
| What not to buy (new) | none | TV/monitor just for GTA 6 (30 FPS target, PS5 Pro included); "free code"/cheap-key scams | replaces a gaming-display section we can't verify; protects buyers |
| Before you buy | console, region (Amazon PS5 code: US/Canada), Black Friday/Cyber Monday price line | console, edition, region (generic: check the listing; link to physical-edition page), "we don't quote prices" | Black Friday line goes stale tomorrow; the US/Canada line couldn't be re-read today |
| FAQ | 2 | 4: good gift; physical copy (now Rockstar-sourced); PS4/Xbox One; rating | all from directly read Rockstar pages except the 212 GB figure (reported) |
| Digital gifting FAQ | none | **left out** | PlayStation/Xbox support pages couldn't be opened (rule) |
| Sources | Amazon PS5 listing, Forbes, PlayStation M.2 | Rockstar VI + 2 Newswire, Forbes, PlayStation M.2 + USB, Xbox Wire, TechRadar, TweakTown, Malwarebytes, McAfee, Help Net Security | Amazon listing no longer needed as a source (one fewer affiliate link in the reference list) |
| Card image | official screenshot | unchanged | content/legal.md line 72: refresh allowed, no new official images; none added |

## 3. Facts used (source, date, read type)

| Claim | Source | Read |
|---|---|---|
| Editions: "Ultimate Edition: Digital"; "Standard Edition: Digital or Code in Box"; add-ons "Ultimate Edition Upgrade" ("Upgrade the standard edition...") and "Vintage Vice City Pack" (homepage card: "Digital Add-On") | https://www.rockstargames.com/VI (Buy Now dialog data) | direct, Nov 30 |
| Platforms PS5 + Xbox Series X\|S; "now available worldwide" | same page; Newswire 39akk424a9oo53 (Nov 19) | direct (meta description) |
| "Players who pre-ordered the code-in-box version can also activate their code and begin pre-loading" | Newswire 89834o94713o21 (Nov 10) | direct (meta description) |
| ESRB Mature icon + "Blood and Gore, Intense Violence, Mature Humor, Nudity, Strong Language, Strong Sexual Content, Use of Drugs and Alcohol. In-Game Purchases." | rockstargames.com/VI footer | direct. "17+" = ESRB's definition of M (esrb.org not reachable) |
| Merchandise link + "A premium Collector's Box ... inspired by ... Macca the Gator" | rockstargames.com/VI shop cards | direct; store contents, stock and shipping NOT checked |
| Up to 212 GB | Forbes (live source); consistent with /guides/gta-6-best-ssd/ ("reportedly") | carried over, hedged "reportedly" |
| PS5 M.2: PCIe Gen4 NVMe, heatsink, 250 GB-8 TB; USB stores but doesn't play PS5 games; Xbox: only internal SSD or Storage Expansion Card plays Series X\|S games; USB stores them | site/gear-advisor.json (checked Nov 29), PlayStation/Xbox support pages + Xbox Wire | **search-summary** (official hosts blocked); not re-read today |
| 30 FPS target on consoles incl. PS5 Pro | TechRadar, TweakTown (sources of /guides/gta-6-ps5-pro-worth-it/) | carried over (2 independent outlets) |
| Fake "free code" pages, fake sign-ins, crypto "keys" | Malwarebytes, McAfee, Help Net Security (sources of /guides/gta-6-deals/) | carried over, not re-opened |

## 4. Products: candidates found, none verified (do not link yet)

Every row is **search-summary only** (WebSearch, Nov 30). ASIN: **not found** for any (no amazon.com result in the
summaries). Availability: **not checked** (amazon.com blocked). Prices seen in summaries were ignored.

| Category | Exact model (as named by the maker/retailers) | Compatibility (maker, via search summary) | Maker page to read directly | Why it fits a GTA 6 player |
|---|---|---|---|---|
| PS5 storage | WD_BLACK SN850P NVMe SSD for PS5 consoles, 2TB (WDBBYV0020BNC-WRSN; now sold under SanDisk) | officially licensed for PS5, heatsink pre-fitted; PCIe Gen4 (WD spec sheet via retailers) | https://www.sandisk.com/product-portfolio/wd-black ; Sony store listing https://direct.playstation.com/en-us/buy-accessories/2tb-wd-black-sn850p-nvme-ssd-for-ps5-consoles | room for the ~212 GB install, plays PS5 games |
| Xbox storage | Seagate Storage Expansion Card for Xbox Series X\|S, 2TB (STJR2000400) | Xbox Series X\|S only (Seagate datasheet via search) | https://www.seagate.com/content/dam/seagate/en/content-fragments/products/datasheets/xbox-expansion-card-series/xbox-expansion-card-series-DS2081-3-2501US-en_US.pdf | the only add-on storage that plays Series X\|S games |
| Xbox storage | WD_BLACK C50 Expansion Card for Xbox (SanDisk Optimus GX C50), 512 GB/1 TB/2 TB | "approved for Xbox Series X\|S", expansion port, plug-and-play (SanDisk) | https://shop.sandisk.com/products/ssd/portable-ssd/wd-black-c50-expansion-card-for-xbox-ssd | same |
| Headset (PS5) | PlayStation Pulse Elite wireless headset | PS Link USB adapter: PS5, PC, Mac; also PlayStation Portal; Bluetooth to phones (Sony regional pages) | https://www.playstation.com/en-us/accessories/pulse-elite-wireless-headset/ | made by Sony for PS5; already on the site's deals list |
| Headset (Xbox) | Xbox Wireless Headset (2024) | Xbox Series X\|S, Xbox One, Windows (Bluetooth 4.2+, Xbox Wireless adapter or USB-C), Bluetooth mobile (xbox.com) | https://www.xbox.com/en-us/accessories/headsets/xbox-wireless-headset | made by Microsoft for Series X\|S |
| Controller (PS5) | DualSense wireless controller (Sony) | PS5 (any model) | playstation.com accessories page (not opened) | spare while one charges |
| Controller (Xbox) | Xbox Wireless Controller (Microsoft) | Xbox Series X\|S, Xbox One, Windows | xbox.com accessories page (not opened) | same |
| Display | none shortlisted | HDMI 2.1/120 Hz not verifiable from any maker page here; GTA 6 targets 30 FPS on consoles, so it isn't a GTA 6 reason to buy | n/a | replaced by "What not to buy" |
| Capture | none | built-in console capture covers clips; not researched further | n/a | left out |

To promote a row to a link: open the amazon.com listing (exact title, ASIN, "In Stock"/"Currently unavailable", seller =
Amazon or the maker's store) and the maker page above on the same day; record both here; add the compat line; then a
`/dp/<ASIN>` link (same format as `GAME`, tagged by `amz()`/`tag_amazon`), disclosure first. Never a typed price.

## 5. Compliance check of the draft (render harness, builder helpers only)

Rendered with `gearbox`/`sources`/`faq_html`/`disclose_first`/`tag_amazon` extracted from tools/site_guides.py (the
module wasn't imported, so nothing was built or written to the site):
- 7 Amazon links (2 game `/dp/`, 4 existing searches, Prime trial), all `tag=vicereplay-20`, all direct amazon.com.
- Disclosure before the first Amazon link: yes (lede, then again inside the box above the links).
- Typed prices (`affiliate.PRICE`): none. "deal/sale/% off/lowest price": none. `/v/`, shorteners, Razer/Impact, Newegg/Rakuten or other unapproved hosts: none.
- `affiliate.placement(..., "vicereplay.com")`: 8 of 9 pass; **`compatibility_verified` fails** because
  `content/affiliate.json` `compat` has no `controller` / `headset` keys (relevance matches storage, controller, headset,
  gear, game). **The live page fails the same way today.** Fix (main chat, not done here): add
  `"controller": "DualSense = PS5 (all models); Xbox Wireless Controller = Xbox Series X|S (maker pages, search summary Nov 29)"`
  and `"headset": "wireless headsets are often single-console-family; page tells the reader to check the box names their console"`.

## 6. Recommended builder/data changes (not made: tools/ and content config were out of scope)

| What | Requirement / evidence | Who | Trust risk | Priority |
|---|---|---|---|---|
| Add the 2 `compat` keys above to content/affiliate.json | placement() rule 5; live page currently fails it | main chat | low | P1 |
| `GEAR` in tools/site_guides.py: add ("Xbox Wireless Controller", "Xbox Wireless Controller") | /gear/ advisor already has that search (`controller_xbox`); the gift box only offers a PS5 controller | main chat | low | P2 |
| `ES_GEAR` is defined twice (line ~571 translation pairs, line ~1389 Spanish gear buttons): any Spanish `guide()` call added after line 1389 would swap Spanish labels for English search queries/URLs. No such call exists today | code read | main chat | none today | P3 |
| `/guides/gta-6-deals/` and `/es/guias/ofertas-gta-6/` carry `"expires": "2026-11-30"` | studio/site_stale.py flags them from Dec 1 | main chat | stale page | P2 |
| Re-read the official pages directly once hosts are allowed (amazon.com, playstation.com, support.xbox.com, xbox.com, sandisk.com/seagate.com) | task rule; current compat rests on search summaries | owner allows hosts, then us | medium | P1 for any product link |
| Amazon PS5 "Code in Box" region line (US/Canada) on /guides/gta-6-physical-edition/ | read before Nov 18; not re-checkable today | owner (one look at the listing) or us once allowed | low-medium | P3 |

## 7. Spanish parity (not written; what the Spanish pages would need)

- **No Spanish gift guide**: no Spanish gift demand found, and the licensing hold forbids new affiliate pages. Don't create one.
- **/es/equipo/** (gear page + advisor): the Spanish button list (`ES_GEAR`, line ~1389) has the PS5 controller but no
  Xbox controller; add "Control inalámbrico de Xbox" (the advisor's `controller_xbox` already has Spanish text). Add one
  line by the GTA 6 buttons: "Solo la Edición Estándar viene en caja (un código, sin disco); la Ultimate es solo
  digital (Rockstar)". Disclosure already has the Spanish sentence plus the English one in parentheses; the box text
  comes after the buttons, so confirm the build's `disclose_first` line renders above them.
- **Wording**: Latin American Spanish = "control" and "audífonos"; the translation table still says "Mando DualSense"
  and "Auriculares gaming" (Spain). Pick one (LatAm, per the channel's title rules).
- **mejor-ssd-gta-6 / gta-6-xbox-almacenamiento**: storage rules (incl. USB) already match; neither has the
  "30 FPS: no hace falta una TV de 120 Hz para GTA 6" point (link ps5-pro-gta-6-vale-la-pena) if a "qué no comprar"
  line is wanted there.
- **precio-gta-6 / ofertas-gta-6**: they state list prices from news reports (79,99 dólares...) on pages that carry the
  game's Amazon box; review against the "no typed prices next to Amazon links" rule. ofertas-gta-6 expires today.
- **Store/geo**: links go to Amazon.com (US); the Spanish pages already say so. OneLink doesn't cover Mexico
  (docs/MONETIZATION-2026-11-30.md). No change until the owner decides on another store.
- **Rating**: add "Clasificación ESRB: M (17+)" wherever the Spanish pages talk about buying the game.

## 8. Measurement

- Affiliate clicks/orders/earnings for this page: **unavailable** (no Associates Central export imported; `python -m studio.revenue report` only after the owner exports one). No estimate.
- Baseline for the refresh: 117 impressions / 1 click / position 11.2 (28 days to Nov 28, partial last day). Compare the same 28-day window after the publish date; one page's change never proves causation.

## 9. Owner

1. Decide whether to allow www.amazon.com, www.playstation.com, support.xbox.com, www.xbox.com and the storage makers' hosts in the environment's network settings (or check the shortlist by hand). Until then no product-level links.
2. Associates Central: nothing new needed for this draft (vicereplay.com is the listed property; YouTube/Instagram stay off).
3. Optional: one look at the Amazon PS5 "Code in Box" listing's region line.
