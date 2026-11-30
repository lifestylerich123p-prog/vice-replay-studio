> **Update Nov 30, ~3:30 PM ET:** after the owner approved read-only access to official sites, content/research/2026-11-30/official-verification.md re-read the claims directly: of the 37 claims, 13 are now official-direct (was 4), 5 conflicting (both sides stated on the pages), 17 still search-summary-only (cheats, garages, property, outfit storage, shop mechanics: no official text exists), 2 unconfirmed; 5 new official claims (storage rules, PS5 install size, PlayStation gifting). One page error corrected: PlayStation cloud streaming exists (PS5 + PS Portal, PlayStation Plus Premium). Applied and live.

> **Nov 30, ~4 PM ET (owner: search summaries are insufficient for actionable gameplay instructions):** cheat codes and activation steps WITHHELD on /guides/gta-6-cheats/ and /es/guias/trucos-gta-6/ (tools/site_guides.py CHEATS_WITHHELD) until the outlets can be opened directly; non-actionable reports stay labelled as reported. Lower-risk UI hints (mask: hold L1/LB; map filters) stay attributed to guides.

# Guide evidence audit: 12 GTA 6 guide pages (2026-11-30)

Audit of the priority claims on the 12 guide pages published Nov 30 (site/guides/*.json). Nothing under site/, tools/, episodes/ or content/learn/ was edited; nothing committed. Machine-readable copy with every exact edit: `guide-evidence-audit.json` (same folder).

## What could be read (read first)

- **WebFetch could not open any page in this session.** Every call failed DNS (`getaddrinfo ENOTFOUND`), including news.xbox.com and www.rockstargames.com itself. The tool says to stop after two hosts fail this way, so no other outlet (GameSpot, Windows Central, Shacknews, Insider Gaming, PC Gamer, Eurogamer, PS Store, Xbox Store, Mobalytics, games.gg, Game Rant...) was opened. **Result: no claim reaches independent-direct.** To lift them, those hosts must be allowed in the session's network settings (owner decision).
- **curl of rockstargames.com worked:** `/VI` and `/VI/ultimate-edition` (HTTP 200; the server returns the same 1.47 MB HTML for both paths, and it contains the Ultimate Edition and Vintage Vice City text). The Nov 10 Newswire post returns HTTP 200 with its title ("Pre-Load Grand Theft Auto VI Now") and meta description only; its body loads from graph.rockstargames.com, which the proxy refuses (CONNECT 403). support.rockstargames.com failed (HTTP/2 stream INTERNAL_ERROR). No proxy bypass, mirror or cache was used.
- **WebSearch worked** and returned result lists plus a generated summary. Those are search-summary evidence only: they were used to find conflicts and to see whether claims reproduce, never as a read of the page.
- **gameplay-verified:** none. No first-hand test record (`studio.sources` type `first-hand`) exists for any of these claims; the only mention is a planned, not-yet-run test in episodes/drafts/gta6-vehicle-ownership-guide.json.
- **Independence notes used below:** PC Gamer, GamesRadar and Windows Central share an owner (Future plc); Game Rant, Screen Rant and TheGamer share one (Valnet); VGTimes is a re-report of Eurogamer (not independent); every cloud/Remote Play story relays one origin (Rockstar's Nov 10 post), so many outlets = one statement, not corroboration.
- All accesses: 2026-11-30.

## Counts

| Class | Claims |
|---|---|
| official-direct | 4 |
| independent-direct | 0 |
| gameplay-verified | 0 |
| search-summary-only | 23 |
| conflicting | 7 |
| unconfirmed | 3 |

Recommendations: KEEP 17 · QUALIFY 18 · WITHHOLD 2 · REMOVE 0 (37 claims; 34 exact text edits).

Rule applied: an actionable claim (button presses, "you can/can't buy X", capacity or price numbers) stays unqualified only with official-direct or 2+ independent-direct evidence. Nothing non-official reached that bar, so every such line must carry its attribution or hedge. KEEP below means the page's current wording already does that (or the claim is official).

## Claims by priority


### 1. Console and cloud

| # | Claim | Page(s) | Class | What we opened (URL, date, quote) | Search summaries seen (not opened) | Independence | Recommendation |
|---|---|---|---|---|---|---|---|
| 1 | GTA 6 is only on PS5 and Xbox Series X\|S (no PS4, PC, Switch 2 or phone version) | donde-se-puede-jugar-gta-6, trucos-gta-6 | **official-direct** | OK: https://www.rockstargames.com/VI (2026-11-30) "Grand Theft Auto VI is now available worldwide for PlayStation 5 and XBOX Series X\|S."<br>OK: https://www.rockstargames.com/VI/ultimate-edition (2026-11-30) "Platform badges list only 'PlayStation 5' and 'Xbox Series X\|S' (same server HTML as /VI)" | n/a | Rockstar's own page (curl, HTTP 200, 2026-11-30). 'No PS4/PC/phone version' is by omission from the official platform list. | **KEEP** |
| 2 | No PlayStation cloud streaming has been announced for GTA 6 | donde-se-puede-jugar-gta-6 | **search-summary-only** | OK: https://www.rockstargames.com/VI (2026-11-30) "Grand Theft Auto VI is now available worldwide for PlayStation 5 and XBOX Series X\|S." | Giga: not opened; summary: no PS4 version, no PlayStation cloud<br>SVG: summary: Sony hasn't announced a cloud option | Negative claim; Rockstar's page names no PlayStation cloud. Worded as 'no se ha anunciado', which the evidence supports. | **KEEP** |
| 3 | Xbox One can play GTA 6 through Xbox Cloud Gaming, at Xbox Series S settings | donde-se-puede-jugar-gta-6, trucos-gta-6 | **search-summary-only** | FAILED: https://news.xbox.com/en-us/2026/11/10/grand-theft-auto-6-comes-to-xbox-cloud-gaming-november-19/ (2026-11-30) "WebFetch: getaddrinfo ENOTFOUND news.xbox.com (host not allowed in this session)"<br>FAILED: https://www.rockstargames.com/newswire/article/89834o94713o21/pre-load-grand-theft-auto-vi-now (2026-11-30) "curl HTTP 200: title 'Pre-Load Grand Theft Auto VI Now'; body loads from graph.rockstargames.com (curl: CONNECT 403); WebFetch: ENOTFOUND"<br>OK: https://www.rockstargames.com/VI (2026-11-30) "No cloud, Xbox One or Remote Play text anywhere in the /VI page HTML" | GamingBolt: quotes Rockstar: 'available via XBOX Cloud Gaming on XBOX Series X\|S and XBOX One consoles, utilizing XBOX Series S graphics settings'<br>TweakTown: same (headline)<br>Notebookcheck: same; cites 'a new Xbox Wire announcement'<br>Keengamer: same | Many outlets, but all relay one origin (Rockstar's Nov 10 Newswire post, whose existence and title we confirmed directly; its body is blocked). Consistent, no dissent, not read first-hand. | **QUALIFY** |
| 4 | You must buy the game to stream it; GTA 6 is not in Game Pass | donde-se-puede-jugar-gta-6 | **search-summary-only** | FAILED: https://news.xbox.com/en-us/2026/11/10/grand-theft-auto-6-comes-to-xbox-cloud-gaming-november-19/ (2026-11-30) "WebFetch: getaddrinfo ENOTFOUND news.xbox.com (host not allowed in this session)" | Windows Central: summary: not in Game Pass; buy separately<br>Digital Trends: summary: must own the game | Windows Central is Future plc (same owner as PC Gamer/GamesRadar). Page sec1 and FAQ2 already attribute it (GameSpot, Windows Central, Digital Trends); the lede is covered by the #3 edit. | **KEEP** |
| 5 | Cloud streams only to Xbox consoles (not PC, phone or TV) | donde-se-puede-jugar-gta-6 | **search-summary-only** | FAILED: https://news.xbox.com/en-us/2026/11/10/grand-theft-auto-6-comes-to-xbox-cloud-gaming-november-19/ (2026-11-30) "WebFetch: getaddrinfo ENOTFOUND news.xbox.com (host not allowed in this session)" | GodisaGeek: Matthew Ball: 'will not be streaming exclusively or to PC'<br>Shacknews: Xbox clarifies: no PC streaming<br>Dexerto: no PC streaming<br>MP1st: early (Oct) report: playable on PC via cloud; superseded | Ball's quote covers PC only; phone/TV exclusion comes from outlet summaries (Notebookcheck, Windows Central). The page attributes all three devices to Ball, which the evidence doesn't show. | **QUALIFY** |
| 6 | Cloud hour caps / prices per Game Pass tier (not stated on the page) | donde-se-puede-jugar-gta-6 | **conflicting** | FAILED: https://news.xbox.com/en-us/2026/11/10/grand-theft-auto-6-comes-to-xbox-cloud-gaming-november-19/ (2026-11-30) "WebFetch: getaddrinfo ENOTFOUND news.xbox.com (host not allowed in this session)" | NewsBytes: 15/10/5 h by tier<br>Notebookcheck: different tier figures | Figures differ between outlets. The page already gives no numbers ('revísalo en la app de Xbox'). | **KEEP** |
| 7 | Remote Play is supported on PlayStation and Xbox (and works on Portal / PC / phone) | donde-se-puede-jugar-gta-6 | **search-summary-only** | FAILED: https://www.rockstargames.com/newswire/article/89834o94713o21/pre-load-grand-theft-auto-vi-now (2026-11-30) "curl HTTP 200: title 'Pre-Load Grand Theft Auto VI Now'; body loads from graph.rockstargames.com (curl: CONNECT 403); WebFetch: ENOTFOUND" | GamingBolt: quotes Rockstar: 'GTA VI will also fully support Remote Play on PlayStation and XBOX'<br>Dexerto: Rockstar hasn't specifically confirmed PC or handheld Remote Play<br>Player.one: Remote Play on Portal and phones, console required | Support itself: one origin (Rockstar Nov 10), quoted consistently. Devices: generic platform behaviour, not stated by Rockstar (Dexerto). | **QUALIFY** |
| 8 | Page note says Xbox Wire quotes Rockstar's announcement; Xbox Wire URL listed as a source | donde-se-puede-jugar-gta-6 | **unconfirmed** | FAILED: https://news.xbox.com/en-us/2026/11/10/grand-theft-auto-6-comes-to-xbox-cloud-gaming-november-19/ (2026-11-30) "WebFetch: getaddrinfo ENOTFOUND news.xbox.com (host not allowed in this session)" | Notebookcheck: mentions 'a new Xbox Wire announcement' | No search today returned the news.xbox.com URL; the page was never opened by anyone. Also drop the Xbox Wire line from 'sources' until it is opened. | **QUALIFY** |

### 2. Cheat activation

| # | Claim | Page(s) | Class | What we opened (URL, date, quote) | Search summaries seen (not opened) | Independence | Recommendation |
|---|---|---|---|---|---|---|---|
| 9 | Cheats work only after the main story; most (not all) also need their own challenge | trucos-gta-6 | **search-summary-only** | FAILED: https://support.rockstargames.com/ (2026-11-30) "curl: HTTP/2 stream INTERNAL_ERROR (no page)" | TweakTown: headline: beat the story before using any<br>Dexerto: $250,000 cheat: unlock = finish story<br>AlcastHQ: 61 cheats unlock after the story, each with its own challenge<br>Player.one: same | Several publishers, consistent; none opened; no Rockstar statement (one summary: Rockstar's site and support say nothing on cheats). Internal inconsistency: lede says each cheat has a challenge, but the page's own table lists the $250,000 cheat as story-only. | **QUALIFY** |
| 10 | Activation: D-pad up opens the phone, hold L1 and press R1 (LB/RB), then the D-pad sequence | trucos-gta-6 | **search-summary-only** | none (no fetch possible) | Red Bull: phone, D-pad only<br>Dexerto: Up on D-pad, hold L1/LB, press R1/RB, enter code<br>AlcastHQ: same sequence<br>Shacknews: cited on page; not returned in today's searches | 3+ publishers agree, no dissent found, none opened, no official source. Section 0 is attributed; FAQ0 states it as fact. | **QUALIFY** |

### 3. Cheats vs saves and trophies

| # | Claim | Page(s) | Class | What we opened (URL, date, quote) | Search summaries seen (not opened) | Independence | Recommendation |
|---|---|---|---|---|---|---|---|
| 11 | No saving while a cheat is active | trucos-gta-6 | **conflicting** | FAILED: https://support.rockstargames.com/ (2026-11-30) "curl: HTTP/2 stream INTERNAL_ERROR (no page)" | Beebom: saving blocked for the session<br>SlashGear: headline: cheat disables session save<br>Rockstar Support (GTA V): GTA V precedent: saving allowed, achievements disabled (title/summary only) | Most guides: no saving. One guide (per Nov 30 research): saving still works. Rockstar has said nothing for GTA 6. | **QUALIFY** |
| 12 | Trophies/achievements off for the rest of the session; reload an earlier save (or restart) to get them back | trucos-gta-6 | **conflicting** | none (no fetch possible) | games.gg: off for the session<br>Bloxodes: session<br>Of Zen and Computing: one guide: block follows the save file | All agree trophies go off; they disagree on duration (session vs save file). No official statement. | **QUALIFY** |

### 4. Money persistence and cheat count

| # | Claim | Page(s) | Class | What we opened (URL, date, quote) | Search summaries seen (not opened) | Independence | Recommendation |
|---|---|---|---|---|---|---|---|
| 13 | $250,000 cheat money isn't kept (page: 'no cuentes con conservar ese dinero') | trucos-gta-6 | **search-summary-only** | none (no fetch possible) | SlashGear: 'there's a catch': session save disabled<br>Mobalytics: summary: cheat cash never carries over to a normal save<br>TheClick: progress after a cheat is lost on quit | Consistent across guides; nobody says the money can be kept. The page's hedge matches the evidence. | **KEEP** |
| 14 | 61 cheats in total | trucos-gta-6 | **search-summary-only** | none (no fetch possible) | TweakTown: 61<br>IBTimes: 61 | Attributed on the page ('según Red Bull, TweakTown e Insider Gaming'). | **KEEP** |

### 5. Garages

| # | Claim | Page(s) | Class | What we opened (URL, date, quote) | Search summaries seen (not opened) | Independence | Recommendation |
|---|---|---|---|---|---|---|---|
| 15 | Each bought garage adds one vehicle slot | comprar-casas-gta-6 | **search-summary-only** | none (no fetch possible) | Mobalytics: each purchase adds one spot; pricier ones don't add capacity<br>PowerPyx: each adds a single parking spot<br>GTABase (fan DB): Store 'N' Bolt: 1 vehicle; Atlantic Court: 1<br>Xboxplay: dissent: each garage stores one or two vehicles | Majority of guides agree (Mobalytics, games.gg, PowerPyx, Bloxodes); one low-tier guide dissents; a story garage (Thompson Court) is reported at 2 spots. Capacity number = actionable: not enough to state flatly. | **QUALIFY** |
| 16 | 8 garages for sale through the Vice City Real Estate app, from Chapter 2 (after 'Daily Driver') | comprar-casas-gta-6 | **search-summary-only** | none (no fetch possible) | games.gg: app after Chapter 2 mission Daily Driver<br>Bloxodes: same; 8 garages, $160,000 total<br>Beebom: 12 total = 8 purchasable + 4 story | Consistent on 8 purchasable; totals differ (10 vs 12) but that's story garages. Lede and sec1 are hedged; FAQ1 isn't. | **QUALIFY** |
| 17 | Garage prices: Mitchell Auto Center $4,000, 7th Avenue $12,000, Store 'N' Bolt $16,800, Atlantic Court $40,000 | comprar-casas-gta-6 | **search-summary-only** | none (no fetch possible) | Mobalytics: $4,000-$40,000<br>Xboxplay: 'Mitchel Auto Center' $4,000<br>GTABase (fan DB): 7th Avenue $12,000; Store 'N' Bolt $16,800 | Four prices agree across guides; other four garages differ (page already says 'revisa la app'). Spelling: Mobalytics/Xboxplay write 'Mitchel' with one L; check before the next edit. | **KEEP** |

### 6. Outfit storage

| # | Claim | Page(s) | Class | What we opened (URL, date, quote) | Search summaries seen (not opened) | Independence | Recommendation |
|---|---|---|---|---|---|---|---|
| 18 | Outfits can be stored in the personal vehicle's trunk | gta-6-shopping-guide, gta-6-clothing-stores, tiendas-de-ropa-gta-6, gta-6-masks | **search-summary-only** | none (no fetch possible) | Beebom: trunk stores weapons and clothes<br>All Things How: swap outfits at the trunk; doesn't instantly clear wanted level | Consistent; all pages hedge it ('guides say'). | **KEEP** |
| 19 | How many outfits fit in the trunk (Game Rant 'up to 5') | gta-6-shopping-guide, gta-6-clothing-stores | **conflicting** | none (no fetch possible) | Game Rant: up to 5 (per Nov 30 research)<br>unnamed guide in a search summary: 5 per character = 10 total<br>GTABase: no number | 5 per vehicle vs 5 per character; several give no number. Pages already say 'Game Rant says up to 5; guides differ'; ES page gives no number. | **KEEP** |
| 20 | How many outfits the wardrobe saves | gta-6-shopping-guide | **conflicting** | none (no fetch possible) | PowerPyx: save 15 favourite outfits<br>Game8: 10 + current (per Nov 30 research) | Pages give no number ('differs between guides'): correct. | **KEEP** |

### 7. Property ownership

| # | Claim | Page(s) | Class | What we opened (URL, date, quote) | Search summaries seen (not opened) | Independence | Recommendation |
|---|---|---|---|---|---|---|---|
| 21 | No houses, apartments or businesses for sale in story mode; only garages | comprar-casas-gta-6 | **search-summary-only** | OK: https://www.rockstargames.com/VI/ultimate-edition (2026-11-30) "Ultimate page lists 'Jason's Safehouse Vehicles' (a motorcycle and kayak), not a purchasable home; no property-buying text" | Bloxodes: can't buy a house; only garages<br>VGC: cited on page; not returned today<br>GTABase: Rockstar hasn't confirmed a property system | No source says you can buy houses; nothing official either way. Lede/FAQ are attributed; desc isn't. | **QUALIFY** |

### 8. Limited-edition content (official page)

| # | Claim | Page(s) | Class | What we opened (URL, date, quote) | Search summaries seen (not opened) | Independence | Recommendation |
|---|---|---|---|---|---|---|---|
| 22 | Vintage Vice City Pack: only with digital purchases by Nov 19 vs still sold as an add-on | tiendas-de-ropa-gta-6, comprar-casas-gta-6, gta-6-character-customization | **conflicting** | OK: https://www.rockstargames.com/VI/ultimate-edition (2026-11-30) "'Digital Add-On … Purchase this add-on to get unique benefits that flash back to when the neon burned brightest.' Button: 'Buy Add-On'. No price, no deadline."<br>FAILED: https://store.playstation.com/product/EP1004-PPSA01547_00-GTAVISTANDARD001 (2026-11-30) "not attempted: WebFetch could not resolve any host in this session" | Technobezz: included with digital purchases before 11:59:59 pm Nov 19; cites PS Store<br>Hypebeast: also physical pre-orders while supplies last<br>Dexerto: pre-order any edition before Nov 20 | Official page (read) still sells it; press/store summaries (not opened) say a Nov 19 cutoff, and disagree on physical copies. Pages already state both sides and send readers to the console store. | **KEEP** |
| 23 | Vintage pack contents: Jason's pastel linen suit, Lucia's red sequin dress, '55 Vapid Stanier + Shore Court garage | tiendas-de-ropa-gta-6, comprar-casas-gta-6, gta-6-character-customization | **official-direct** | OK: https://www.rockstargames.com/VI/ultimate-edition (2026-11-30) "Jason's effortlessly chic linen suit in vintage pastel … Lucia's red sequin mini dress and curls."<br>OK: https://www.rockstargames.com/VI/ultimate-edition (2026-11-30) "store it in the Shore Court personal garage that's just a stone's throw from … Ocean Beach." | n/a | First-hand read of Rockstar's page. | **KEEP** |
| 24 | Ultimate-only shops: Stock 305, Electric Fang Tattoo (50+ FAILE designs), Sara's Unisex Salon, plus two mod shops | gta-6-shopping-guide, gta-6-tattoo-shops, gta-6-character-customization, gta-6-clothing-stores, tiendas-de-ropa-gta-6, gta-6-masks | **official-direct** | OK: https://www.rockstargames.com/VI/ultimate-edition (2026-11-30) "Stockyard's most iconic ink bar, with over 50 signature tattoos for both Jason and Lucia — all designed by the artist collective FAILE."<br>OK: https://www.rockstargames.com/VI/ultimate-edition (2026-11-30) "Stock 305 / Sara's Unisex Salon / Rideout Customs / One-Eyed Willie's: each 'Only open for business with the Ultimate Edition.'" | n/a | First-hand read. The 'two mod shops' are Rideout Customs and One-Eyed Willie's (Lake Leonida). | **KEEP** |
| 25 | Paradise Garage (Watson Bay) and Shore Court (Ocean Beach) have a weapon locker and a place to deposit stolen goods to be fenced | comprar-casas-gta-6, gta-6-jewelry | **official-direct** | OK: https://www.rockstargames.com/VI/ultimate-edition (2026-11-30) "It features a weapon locker plus a secure place to deposit stolen goods to be fenced."<br>OK: https://www.rockstargames.com/VI/ultimate-edition (2026-11-30) "Conveniently store it at the Paradise Garage in Watson Bay ('67 Vapid Dominator Buggy)" | n/a | First-hand read. | **KEEP** |

### 9. Masks, store counts, styles, prices, jewelry

| # | Claim | Page(s) | Class | What we opened (URL, date, quote) | Search summaries seen (not opened) | Independence | Recommendation |
|---|---|---|---|---|---|---|---|
| 26 | First mask is at Chuck's Tackle & Shot, east of Jason's house in Key Lento | gta-6-masks, tiendas-de-ropa-gta-6, gta-6-shopping-guide | **search-summary-only** | none (no fetch possible) | games.gg: first mask: bandana at Chuck's Tackle & Shot, east of Jason's house<br>PC Gamer: cited on page; not returned today<br>GamesRadar: cited on page; not returned today | PC Gamer and GamesRadar share an owner (Future plc): count once. Only games.gg came back today. ES page attributes it; EN masks lede doesn't. | **QUALIFY** |
| 27 | A mask doesn't clear/lower your wanted level | gta-6-masks, tiendas-de-ropa-gta-6 | **search-summary-only** | none (no fetch possible) | GamesRadar: police track face, clothes, car<br>gmtreks: masks don't block clothing/vehicle/companion tracking<br>All Things How: outfit swap doesn't instantly clear wanted level | No source says a mask lowers the level; none says it flatly can't. ES page hedges ('Rockstar no lo ha explicado'); EN FAQ answers 'No.' | **QUALIFY** |
| 28 | Equip a mask: hold L1/LB for the wheel, Items tab | gta-6-masks, tiendas-de-ropa-gta-6 | **search-summary-only** | none (no fetch possible) | All Things How: cited (Nov 30 research); not re-found today<br>Shacknews: cited (Nov 30 research) | Two publishers per earlier summaries; button press = actionable. ES attributes it; EN doesn't. | **QUALIFY** |
| 29 | Store counts: 67 clothing / 17 shoe stores | gta-6-shopping-guide, gta-6-clothing-stores, gta-6-shoe-stores, tiendas-de-ropa-gta-6, tienda-de-zapatos-gta-6, gta-6-character-customization | **search-summary-only** | none (no fetch possible) | PowerPyx: 67 clothing; 17 footwear<br>Gamertweak: 67 clothing; 17 footwear | Two guide sites agree; GTABase fan map shows 77/14 (pages say so). Every page hedges ('guides count'). | **KEEP** |
| 30 | Store counts: 18 hair & beauty salons / 11 tattoo parlors | gta-6-shopping-guide, gta-6-tattoo-shops, gta-6-character-customization | **search-summary-only** | none (no fetch possible) | Keengamer: 18 salons (title)<br>games.gg: 11 tattoo studios<br>PowerPyx: 11 (summary) | 11 parlors: 2 guides. 18 salons: thin (Keengamer title; one search found no source for 18). Hedged on every page. | **KEEP** |
| 31 | WAiNK magazine scans unlock styles/tattoos; 79 Discovered Styles (13 / 15 / 17 / 34) | gta-6-character-customization, gta-6-tattoo-shops, gta-6-shopping-guide | **search-summary-only** | none (no fetch possible) | Mobalytics: 79 Discovered Styles; 34 luxury watches; 45 magazine items scanned with WAiNK; labels 13/15 as Jason's/Lucia's magazine tattoos<br>GameSpot: cited on page; not returned today<br>Notebookcheck: cited on page; not returned today | Total 79 and 34 watches reproduced; the 13/15 groups are labelled 'styles' by us and 'tattoos' by today's summary. One other search found no support for hair/makeup unlocks. Keep the mechanism hedged, soften the breakdown. | **QUALIFY** |
| 32 | Grillz: five sets, about $1,260 to $22,000 | gta-6-tattoo-shops, gta-6-jewelry | **unconfirmed** | none (no fetch possible) | meowdb (fan DB): parlor menu has Tattoos / Piercings / Grillz tabs; no grillz prices<br>Game Rant: cited (Nov 30 research); not found in 2 searches today | Two targeted searches today found no GTA 6 grillz price. Price = actionable. | **WITHHOLD** |
| 33 | Tattoo removal costs about $250 | gta-6-tattoo-shops | **unconfirmed** | none (no fetch possible) | All Things How: GTA 5 (not 6): removal free<br>Game8: cited (Nov 30 research); not found today | Nothing found for GTA 6 today; series precedent varies (free in GTA 5, $400 in San Andreas). | **WITHHOLD** |
| 34 | Key Lento jewelry store name (The Siren's Chest vs Siren's Cove); $475 necklace | gta-6-jewelry | **conflicting** | none (no fetch possible) | PowerPyx: The Siren's Chest, southern Key Lento, next to the barbershop; $475<br>GTABase: $475; side mission<br>GamesRadar: 'Siren's Cove' (per Nov 30 research) | $475 consistent. Name: today's summaries all say The Siren's Chest; the Cove reading rests on one earlier summary. Page gives both names: fine. Keep the engraving detail out (story). | **KEEP** |
| 35 | Yasmani (Little Cuba, from Chapter 3) pays best for stolen jewelry, ahead of Tyrone; Dunk pays less | gta-6-jewelry | **search-summary-only** | none (no fetch possible) | games.gg: Yasmani highest jewelry rating<br>PC Gamer: fence list<br>Bloxodes: Dunk is the only other buyer above very low; Tyrone's jewelry rate absent in one table, 'medium' in another | Yasmani-best: consistent. Tyrone's rank: guides disagree. | **QUALIFY** |

### 10. Lower priority: UI paths and edition outfits

| # | Claim | Page(s) | Class | What we opened (URL, date, quote) | Search summaries seen (not opened) | Independence | Recommendation |
|---|---|---|---|---|---|---|---|
| 36 | Map UI path: Map > Style > filter (Footwear / Calzado, T-shirt icon) | gta-6-shopping-guide, gta-6-shoe-stores, tienda-de-zapatos-gta-6 | **search-summary-only** | none (no fetch possible) | PowerPyx: Map > Style > Footwear (Nov 30 research) | Guide-only, button path = actionable; no first-hand gameplay record in the repo. | **QUALIFY** |
| 37 | Ultimate/pre-order outfits appear in the wardrobe automatically, some only in later chapters | gta-6-shopping-guide | **search-summary-only** | OK: https://www.rockstargames.com/VI/ultimate-edition (2026-11-30) "No unlock timing on the official page" | VGC: Vice City style pack from Chapter 4; Stock 305 from Chapter 1<br>PowerPyx: Chapter 5 (per Nov 30 research) | Chapter disputed (4 vs 5); page says 'later chapters' but doesn't hedge the sentence. | **QUALIFY** |

## Exact replacement wording (QUALIFY / WITHHOLD)

Each `old` string occurs exactly once in the named file (checked against the files on disk). Apply as plain string replacements in the main chat; republish through the normal site flow.

### #3 QUALIFY: Xbox One can play GTA 6 through Xbox Cloud Gaming, at Xbox Series S settings

- `site/guides/donde-se-puede-jugar-gta-6.json` (es)
  - old: En Xbox One se juega por la nube (Xbox Cloud Gaming); en PS4 y PC, no.
  - new: En Xbox One, Rockstar dice que se juega por la nube (Xbox Cloud Gaming); en PS4 y PC, no.
- `site/guides/donde-se-puede-jugar-gta-6.json` (es)
  - old: En <b>Xbox One</b> sí se puede jugar, pero <b>por la nube</b> (Xbox Cloud Gaming) y comprando el juego.
  - new: En <b>Xbox One</b> sí se puede jugar, pero <b>por la nube</b> (Xbox Cloud Gaming) y comprando el juego, según el anuncio de Rockstar del 10 de noviembre y medios como GameSpot.
- `site/guides/donde-se-puede-jugar-gta-6.json` (es)
  - old: <td>Xbox Cloud Gaming, con los gráficos de la Series S. Tienes que comprar el juego.</td>
  - new: <td>Xbox Cloud Gaming, con los gráficos de la Series S, según el anuncio de Rockstar citado por la prensa. Tienes que comprar el juego.</td>
- `site/guides/donde-se-puede-jugar-gta-6.json` (es)
  - old: Sí, pero solo por la nube: con Xbox Cloud Gaming,
  - new: Sí, pero solo por la nube, según el anuncio de Rockstar del 10 de noviembre citado por la prensa: con Xbox Cloud Gaming,

### #5 QUALIFY: Cloud streams only to Xbox consoles (not PC, phone or TV)

- `site/guides/donde-se-puede-jugar-gta-6.json` (es)
  - old: <li><b>Solo en consolas Xbox:</b> según Matthew Ball, de Xbox (citado por GodisaGeek), y Windows Central, GTA 6 no se transmite a PC, celular ni tele por Xbox Cloud Gaming.</li>
  - new: <li><b>Solo en consolas Xbox:</b> Matthew Ball, de Xbox, dijo que GTA 6 no se transmitiría a PC (citado por GodisaGeek y Shacknews). Windows Central y otros medios dicen que la nube es solo para consolas Xbox, así que no cuentes con jugarlo por la nube en el celular o la tele.</li>

### #7 QUALIFY: Remote Play is supported on PlayStation and Xbox (and works on Portal / PC / phone)

- `site/guides/donde-se-puede-jugar-gta-6.json` (es)
  - old: se transmite a otro aparato, como el PlayStation Portal, una PC o un celular con la app de Remote Play o la app de Xbox.
  - new: se transmite a otro aparato. Rockstar no dijo cuáles; en general, el Remote Play de PlayStation y Xbox funciona en el PlayStation Portal, en una PC o en un celular con la app de PS Remote Play o la app de Xbox.
- `site/guides/donde-se-puede-jugar-gta-6.json` (es)
  - old: Puedes jugar en el celular con Remote Play desde tu propia PS5 o Xbox Series, que Rockstar dice que es compatible.
  - new: Rockstar dice que GTA 6 es compatible con Remote Play, así que puedes jugar en el celular desde tu propia PS5 o Xbox Series con la app de PS Remote Play o la app de Xbox.
- `site/guides/donde-se-puede-jugar-gta-6.json` (es)
  - old: Con Remote Play puedes verlo en una PC desde tu propia consola.
  - new: Con Remote Play, que Rockstar confirma, puedes jugarlo en una PC desde tu propia consola con la app de PS Remote Play o la de Xbox.

### #8 QUALIFY: Page note says Xbox Wire quotes Rockstar's announcement; Xbox Wire URL listed as a source

- `site/guides/donde-se-puede-jugar-gta-6.json` (es)
  - old: tal como lo citan Xbox Wire, GameSpot y otros medios;
  - new: tal como lo citan GameSpot, Windows Central y otros medios;
  - also: drop the `Xbox Wire: GTA VI llega a Xbox One y Series X|S por Xbox Cloud Gaming` entry from this page's `sources` until someone opens it (no search today returned that URL).

### #9 QUALIFY: Cheats work only after the main story; most (not all) also need their own challenge

- `site/guides/trucos-gta-6.json` (es)
  - old: Pero <b>solo funcionan después de terminar la historia principal</b>, cada uno pide su propio reto, y mientras usas uno no puedes guardar ni ganar trofeos o logros.
  - new: Pero, según las guías, <b>solo funcionan después de terminar la historia principal</b>, casi todos piden además su propio reto y, mientras usas uno, no puedes guardar ni ganar trofeos o logros (Rockstar no lo ha explicado).
- `site/guides/trucos-gta-6.json` (es)
  - old: No. Los trucos se desbloquean después de los créditos, y casi todos piden además su propio reto.
  - new: No, según las guías: los trucos se desbloquean después de los créditos, y casi todos piden además su propio reto.

### #10 QUALIFY: Activation: D-pad up opens the phone, hold L1 and press R1 (LB/RB), then the D-pad sequence

- `site/guides/trucos-gta-6.json` (es)
  - old: Termina la historia principal y cumple el reto del truco. Luego abre el teléfono
  - new: Según las guías (Shacknews, Insider Gaming, Red Bull): termina la historia principal y cumple el reto del truco. Luego abre el teléfono

### #11 QUALIFY: No saving while a cheat is active

- `site/guides/trucos-gta-6.json` (es)
  - old: <li><b>No puedes guardar</b> mientras el truco está activo.</li>
  - new: <li><b>No puedes guardar</b> mientras el truco está activo, según la mayoría de las guías.</li>

### #12 QUALIFY: Trophies/achievements off for the rest of the session; reload an earlier save (or restart) to get them back

- `site/guides/trucos-gta-6.json` (es)
  - old: <li><b>Los trofeos (PS5) y logros (Xbox) se apagan</b> el resto de esa sesión.</li>
  - new: <li><b>Los trofeos (PS5) y logros (Xbox) se apagan</b>: casi todas las guías dicen que solo en esa sesión, pero una dice que el bloqueo sigue a la partida guardada. Rockstar no lo ha explicado.</li>
- `site/guides/trucos-gta-6.json` (es)
  - old: Sí. Con un truco activo no puedes guardar y los trofeos o logros se apagan el resto de esa sesión. Carga una partida guardada antes del truco o reinicia el juego para recuperarlos.
  - new: Según la mayoría de las guías, sí: con un truco activo no puedes guardar y los trofeos o logros se apagan, casi siempre solo en esa sesión. Rockstar no lo ha explicado. Guarda antes de usar trucos y, para recuperarlos, carga esa partida.

### #15 QUALIFY: Each bought garage adds one vehicle slot

- `site/guides/comprar-casas-gta-6.json` (es)
  - old: <p>Según Mobalytics y games.gg, <b>cada garaje que compras suma un espacio</b> para un vehículo registrado: un garaje caro no guarda más carros, solo está en otra parte del mapa.
  - new: <p>Según varias guías (Mobalytics, games.gg, PowerPyx), <b>cada garaje que compras suma un espacio</b> para un vehículo registrado, así que uno caro no guardaría más carros. Una guía habla de uno o dos, y no lo hemos comprobado en el juego.

### #16 QUALIFY: 8 garages for sale through the Vice City Real Estate app, from Chapter 2 (after 'Daily Driver')

- `site/guides/comprar-casas-gta-6.json` (es)
  - old: Desde el Capítulo 2, después de la misión Daily Driver, abre la app Vice City Real Estate del teléfono, elige uno de los ocho garajes y págalo.
  - new: Según las guías, desde el Capítulo 2, después de la misión Daily Driver, abres la app Vice City Real Estate del teléfono, eliges uno de los ocho garajes y lo pagas.

### #21 QUALIFY: No houses, apartments or businesses for sale in story mode; only garages

- `site/guides/comprar-casas-gta-6.json` (es)
  - old: En el modo historia de GTA 6 no se compran casas:
  - new: Según las guías, en el modo historia de GTA 6 no se compran casas:

### #26 QUALIFY: First mask is at Chuck's Tackle & Shot, east of Jason's house in Key Lento

- `site/guides/gta-6-masks.json` (en)
  - old: Your first face covering is at <b>Chuck's Tackle &amp; Shot</b>
  - new: Guides agree your first face covering is at <b>Chuck's Tackle &amp; Shot</b>

### #27 QUALIFY: A mask doesn't clear/lower your wanted level

- `site/guides/gta-6-masks.json` (en)
  - old: No. It hides your face from witnesses, but police also track your clothes and car, so change those too.
  - new: Guides say no: it hides your face from witnesses, but police also track your clothes and car, so change those too. Rockstar hasn't explained it.

### #28 QUALIFY: Equip a mask: hold L1/LB for the wheel, Items tab

- `site/guides/gta-6-masks.json` (en)
  - old: <p>Hold <b>L1</b> (PS5) or <b>LB</b> (Xbox) for the wheel,
  - new: <p>Guides say to hold <b>L1</b> (PS5) or <b>LB</b> (Xbox) for the wheel,

### #31 QUALIFY: WAiNK magazine scans unlock styles/tattoos; 79 Discovered Styles (13 / 15 / 17 / 34)

- `site/guides/gta-6-character-customization.json` (en)
  - old: Guides count <b>79</b> Discovered Styles: 13 magazine styles for Jason, 15 for Lucia, 17 magazine tattoos and 34 luxury watches.
  - new: Guides count <b>79</b> Discovered Styles: 34 luxury watches plus 45 magazine finds (13 for Jason, 15 for Lucia and 17 tattoos), though they label the groups differently.
- `site/guides/gta-6-character-customization.json` (en)
  - old: Guides count 13 for Jason and 15 for Lucia.
  - new: Guides count 13 magazine finds for Jason and 15 for Lucia so far.

### #32 WITHHOLD: Grillz: five sets, about $1,260 to $22,000

- `site/guides/gta-6-tattoo-shops.json` (en)
  - old: Grillz come in five sets, from about <b>$1,260</b> for partial gold to about <b>$22,000</b> for a full diamond set.
  - new: Guides list five grillz sets, from partial gold up to a full diamond set; check the parlor menu for the price.
- `site/guides/gta-6-tattoo-shops.json` (en)
  - old: Guides list five sets, from about $1,260 to about $22,000, sold at tattoo parlors.
  - new: Guides list five sets sold at tattoo parlors, from partial gold to full diamond; check the parlor menu for current prices.
- `site/guides/gta-6-jewelry.json` (en)
  - old: five sets from about $1,260 to about $22,000, according to guides.
  - new: five sets, from partial gold to full diamond, according to guides; check the parlor menu for prices.

### #33 WITHHOLD: Tattoo removal costs about $250

- `site/guides/gta-6-tattoo-shops.json` (en)
  - old: Removing a tattoo costs about <b>$250</b> (Game8, Sportskeeda).
  - new: Game8 and Sportskeeda say you can remove a tattoo at a parlor; check the price in the parlor menu.
- `site/guides/gta-6-tattoo-shops.json` (en)
  - old: Yes, at a tattoo parlor, for about $250 each according to guides.
  - new: Guides say yes, at a tattoo parlor; check the price in the parlor menu.

### #35 QUALIFY: Yasmani (Little Cuba, from Chapter 3) pays best for stolen jewelry, ahead of Tyrone; Dunk pays less

- `site/guides/gta-6-jewelry.json` (en)
  - old: once you meet him in Chapter 3, ahead of Tyrone; before that, Dunk in Port Gellhorn buys it for less
  - new: once you meet him in Chapter 3; before that, Dunk in Port Gellhorn buys it for less (guides differ on where Tyrone ranks)

### #36 QUALIFY: Map UI path: Map > Style > filter (Footwear / Calzado, T-shirt icon)

- `site/guides/gta-6-shopping-guide.json` (en)
  - old: Open the map, pick <b>Style</b> (the T-shirt icon) and filter by store type.
  - new: Guides say to open the map, pick <b>Style</b> (the T-shirt icon) and filter by store type.
- `site/guides/gta-6-shoe-stores.json` (en)
  - old: <p>Open the in-game map, pick <b>Style</b>, then the <b>Footwear</b> filter.
  - new: <p>Guides say to open the in-game map, pick <b>Style</b>, then the <b>Footwear</b> filter.
- `site/guides/tienda-de-zapatos-gta-6.json` (es)
  - old: <p>Abre el mapa del juego, elige <b>Estilo</b> y luego el filtro <b>Calzado</b>.
  - new: <p>Según las guías, abre el mapa del juego, elige <b>Estilo</b> y luego el filtro <b>Calzado</b>.

### #37 QUALIFY: Ultimate/pre-order outfits appear in the wardrobe automatically, some only in later chapters

- `site/guides/gta-6-shopping-guide.json` (en)
  - old: Ultimate Edition and pre-order outfits appear in your wardrobe on their own, some only in later chapters.
  - new: Guides say Ultimate Edition and pre-order outfits appear in your wardrobe on their own, some only in later chapters.
- `site/guides/gta-6-shopping-guide.json` (en)
  - old: Yes, store items cost in-game cash. Ultimate Edition and pre-order outfits turn up in your wardrobe instead.
  - new: Yes, store items cost in-game cash. Guides say Ultimate Edition and pre-order outfits turn up in your wardrobe instead.

## Could not open

- WebFetch (every host, DNS failure): news.xbox.com (Xbox Wire Nov 10), www.rockstargames.com via WebFetch; by the tool's own stop rule, no further outlets were attempted: GameSpot, Windows Central, TweakTown, GamingBolt, Insider Gaming, Digital Trends, GodisaGeek, Shacknews, PC Gamer, Eurogamer/VGTimes, Red Bull, LevelUp, Beebom, games.gg, Mobalytics, VGC, Game Rant, Game8, Sportskeeda, PowerPyx, Gamertweak, Notebookcheck, Kotaku, PlayStation Store, Xbox Store.
- curl: graph.rockstargames.com (proxy CONNECT 403, so the Newswire body is unreadable); support.rockstargames.com (HTTP/2 INTERNAL_ERROR).
- To upgrade the QUALIFY items to KEEP-unqualified, the owner would need to allow, at minimum: news.xbox.com, graph.rockstargames.com, support.rockstargames.com, store.playstation.com, plus 2 independent guide hosts per claim (e.g. shacknews.com + insider-gaming.com for cheats; mobalytics.gg + games.gg for garages). Or record a first-hand gameplay test (`studio.sources` first-hand) for the button presses and garage capacity.

## Other observations (no edit proposed here)

- trucos-gta-6: the note says the codes were "cotejados" on Nov 19 in GameSpot, PC Gamer, GamesRadar, Screen Rant and Vice; this audit can't tell whether those were opened or summarised (PC Gamer + GamesRadar = one owner). The codes were not in scope.
- comprar-casas-gta-6 names the mission "Daily Driver"; the shopping cluster deliberately left mission names out. Not a spoiler of story events, but inconsistent with that practice.
- Garage spelling: two guides write "Mitchel Auto Center" (one L); the page writes "Mitchell". Check before the next edit.
- Necklace search summaries carry a story detail (what is engraved); keep it off the jewelry page, as it is now.
