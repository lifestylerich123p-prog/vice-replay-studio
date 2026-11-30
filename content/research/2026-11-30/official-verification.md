# Official-page verification, Nov 30 2026

Companion to `guide-evidence-audit.json` (claim ids kept; new ids 38-42). Machine-readable version: `official-verification.json`. Read-only: no site file was changed.

**Result:** 31 claims checked: **12 upgraded** to official text, **1 contradicted** by official text (page must be corrected), **17 unchanged**, 1 new optional addition. 34 wording edits, every `old` checked to occur exactly once in its file (and all 34 applied in memory still parse as JSON).

## What changed

- **PlayStation cloud (id 2): the page is wrong.** PlayStation's own GTA VI page lists *"PS5 and PS Portal cloud streaming supported only with Premium subscription"*. `donde-se-puede-jugar-gta-6` says no PlayStation cloud has been announced (table, section, FAQ). Correct it, and add the phrase to `content/learn/cut-claims.json`.
- **Gift guide says GTA 6 doesn't work on Xbox One (id 3).** Rockstar's Nov 10 Newswire post and Xbox Wire (Nov 10) both say Xbox One can stream it through Xbox Cloud Gaming. Fix the body and the FAQ.
- **Xbox Cloud Gaming facts are now official (ids 3-8):** Xbox One + Series X|S, Series S graphics settings (Rockstar + Xbox Wire); must be bought separately and a copy from the Xbox Store is required (Xbox Wire); the Xbox Store lists cloud play only on Xbox consoles and no Game Pass inclusion; up to 15 cloud hours on select Game Pass plans plus buyable playtime (Xbox Wire Nov 23; the per-tier split is still not official); Remote Play from Series X|S to phone (browser, play.xbox.com/remoteplay), PC/laptop and handheld PCs (Xbox Wire Nov 23). Rockstar: "fully support Remote Play on PlayStation and XBOX". PlayStation's page says only "Remote Play supported".
- **Vintage Vice City Pack (id 22): both stories were true.** Rockstar (Nov 19): *"Today's the last day to get the Vintage Vice City Pack ... included with purchase."* Since Nov 20 it is sold separately: Xbox Store listing (release date 11/20/2026, in stock) and PlayStation's GTA VI page ("Item", priced). Both stores show a price; the edits don't type it (site rule). Side note: PlayStation's US page showed the **Ultimate Edition Upgrade** price as "Unavailable" today, while the Xbox Store lists it.
- **Storage (ids 38-40):** PlayStation's M.2 and USB pages match the gift guide and `site/gear-advisor.json` line for line. The Xbox rules rest on Xbox Wire's 2020 storage primer, because support.xbox.com couldn't be read.
- **Install size (id 42):** PlayStation: *"clearing a minimum of 212GB of storage space on your PlayStation 5"*. So the gift guide's "reportedly needs **up to** 212 GB" becomes "at least 212 GB on a PS5". Xbox Store data gives maxInstallSize 225,331,556,352 bytes (209.9 GiB, which matches the "about 210 GB on the console" reports). Rockstar states no size. Outside this task's page list: `gta-6-xbox-storage-size` and `gta-6-xbox-almacenamiento` attribute 212 GB to "Rockstar's pre-load guidance" for Xbox too. That figure is PlayStation's PS5 number, so those pages need a follow-up.
- **Gifting (id 41):** PlayStation: *"PlayStation Store gift cards are the go-to way of gifting digital games on PS5, PS5 Pro and PS4."* No Xbox gifting how-to could be read.
- **Cheats (ids 9-14) and property/garages/wardrobe/trunk (ids 15-21):** no official text exists in anything we could open (Rockstar /VI, 5 GTA VI Newswire posts, both console stores, PlayStation's page). They stay as guide-sourced claims. Official items unlock "as their story progresses" / "new items uncovered behind each chapter" (Xbox Store text), which partly upgrades id 37.

## Claims

| id | claim | pages | before | now | verdict |
|---|---|---|---|---|---|
| 1 | GTA 6 is only on PS5 and Xbox Series X\|S (no native PS4, PC, Switch 2 or phone version) | donde-se-puede-jugar-gta-6, trucos-gta-6, gta-6-gift-guide | official-direct | official-direct | UNCHANGED |
| 3 | Xbox One can play GTA 6 through Xbox Cloud Gaming, at Xbox Series S graphics settings (A1+A2) | donde-se-puede-jugar-gta-6, trucos-gta-6, gta-6-gift-guide | search-summary-only | official-direct | UPGRADE (+ correction on gift guide) |
| 4 | You must own/buy the game to stream it; GTA 6 is not in Game Pass (A3) | donde-se-puede-jugar-gta-6 | search-summary-only | official-direct | UPGRADE |
| 5 | Cloud streaming only to Xbox consoles, not PC/phone/TV (A4) | donde-se-puede-jugar-gta-6 | search-summary-only | official-direct | UPGRADE |
| 6 | Cloud hour caps per Game Pass tier | donde-se-puede-jugar-gta-6 | conflicting | official-direct | UPGRADE (cap only; per-tier split still unconfirmed) |
| 7 | Remote Play is supported on PlayStation and Xbox (which devices) (A5) | donde-se-puede-jugar-gta-6 | search-summary-only | official-direct | UPGRADE (Xbox devices official; PlayStation devices still general platform behaviour) |
| 2 | No PlayStation cloud streaming has been announced for GTA 6 (A6) | donde-se-puede-jugar-gta-6 | search-summary-only | official-direct | CORRECT (official text contradicts the page) |
| 8 | Page note/sources: Xbox Wire announcement (previously unopened) | donde-se-puede-jugar-gta-6 | unconfirmed | official-direct | UPGRADE |
| 22 | Vintage Vice City Pack: only with purchases by Nov 19 vs still sold as an add-on | tiendas-de-ropa-gta-6, comprar-casas-gta-6, gta-6-character-customization, gta-6-gift-guide, site/live.json | conflicting | official-direct | UPGRADE (both true: free with purchase through Nov 19, sold separately since Nov 20) |
| 23 | Vintage pack contents: Jason's pastel linen suit, Lucia's red sequin dress, '55 Vapid Stanier + Shore Court garage | tiendas-de-ropa-gta-6, comprar-casas-gta-6, gta-6-character-customization | official-direct | official-direct | UNCHANGED |
| 38 | PS5 M.2 SSD: PCIe Gen4 NVMe, 250 GB-8 TB, heatsink required | gta-6-gift-guide, site/gear-advisor.json | search-summary-only (gear-advisor note: read via summaries Nov 29) | official-direct | UPGRADE |
| 39 | PS5 USB extended storage stores PS5 games but can't play them | gta-6-gift-guide, site/gear-advisor.json | search-summary-only (gear-advisor note) | official-direct | UPGRADE |
| 40 | Xbox Series X\|S: only the Storage Expansion Card (or internal SSD) plays Series X\|S games; USB stores them | gta-6-gift-guide, site/gear-advisor.json | search-summary-only (gear-advisor note) | official-direct | UPGRADE (via Xbox Wire, not support.xbox.com) |
| 41 | How to gift a digital game (PlayStation / Xbox) | gta-6-gift-guide | not on page | official-direct (PlayStation) / unconfirmed (Xbox) | NEW (optional addition) |
| 42 | GTA 6 install size | gta-6-gift-guide | search-summary-only ('reportedly up to 212 GB') | official-direct | UPGRADE + wording fix ('at least 212 GB on PS5', not 'up to') |
| 9 | Cheats work only after the main story; most also need their own challenge | trucos-gta-6 | search-summary-only | still search-summary-only | UNCHANGED |
| 10 | Activation: D-pad up opens the phone, hold L1 and press R1 (LB/RB), then the sequence | trucos-gta-6 | search-summary-only | still search-summary-only | UNCHANGED |
| 11 | No saving while a cheat is active | trucos-gta-6 | conflicting | conflicting | UNCHANGED |
| 12 | Trophies/achievements off for the session; reload a save to get them back | trucos-gta-6 | conflicting | conflicting | UNCHANGED |
| 13 | $250,000 cheat money isn't kept | trucos-gta-6 | search-summary-only | still search-summary-only | UNCHANGED |
| 14 | 61 cheats in total | trucos-gta-6 | search-summary-only | still search-summary-only | UNCHANGED |
| 15 | Each bought garage adds one vehicle slot | comprar-casas-gta-6 | search-summary-only | still search-summary-only | UNCHANGED |
| 16 | 8 garages for sale through the Vice City Real Estate app, from Chapter 2 | comprar-casas-gta-6 | search-summary-only | still search-summary-only | UNCHANGED |
| 17 | Garage prices | comprar-casas-gta-6 | search-summary-only | still search-summary-only | UNCHANGED |
| 18 | Outfits can be stored in the personal vehicle's trunk | gta-6-shopping-guide, gta-6-clothing-stores, tiendas-de-ropa-gta-6, gta-6-masks | search-summary-only | still search-summary-only | UNCHANGED |
| 19 | How many outfits fit in the trunk | gta-6-shopping-guide, gta-6-clothing-stores | conflicting | conflicting | UNCHANGED |
| 20 | How many outfits the wardrobe saves | gta-6-shopping-guide | conflicting | conflicting | UNCHANGED |
| 21 | No houses/apartments/businesses for sale in story mode; only garages | comprar-casas-gta-6 | search-summary-only | still search-summary-only | UNCHANGED |
| 24 | Ultimate-only shops: Stock 305, Electric Fang Tattoo, Sara's Unisex Salon, plus two mod shops | gta-6-shopping-guide, gta-6-tattoo-shops, gta-6-character-customization, gta-6-clothing-stores, tiendas-de-ropa-gta-6, gta-6-masks | official-direct | official-direct | UNCHANGED |
| 25 | Paradise Garage (Watson Bay) and Shore Court (Ocean Beach) have a weapon locker and a stolen-goods deposit | comprar-casas-gta-6, gta-6-jewelry | official-direct | official-direct | UNCHANGED |
| 37 | Ultimate/pre-order outfits appear in the wardrobe automatically, some only in later chapters | gta-6-shopping-guide, gta-6-character-customization | search-summary-only | official-direct (unlock over the story) / still search-summary-only (wardrobe, chapter numbers) | UPGRADE (partial) |

## Evidence (opened Nov 30, 2026)

**1. GTA 6 is only on PS5 and Xbox Series X|S (no native PS4, PC, Switch 2 or phone version)**: Re-confirmed; PlayStation now adds a direct no-PS4 statement.
- PlayStation, HTTP 200: "Grand Theft Auto VI will only be playable on PlayStation 5 consoles. It will not be available for PlayStation 4 consoles." <https://www.playstation.com/en-us/games/grand-theft-auto-vi/>
- Rockstar Newswire (body via the public graph.rockstargames.com NewswirePost GET), HTTP 200: "Grand Theft Auto VI is now available worldwide for PlayStation 5 and XBOX Series X|S." <https://www.rockstargames.com/newswire/article/39akk424a9oo53/grand-theft-auto-vi-now-available>

**3. Xbox One can play GTA 6 through Xbox Cloud Gaming, at Xbox Series S graphics settings (A1+A2)**: Two first-hand official sources (Rockstar + Xbox). The gift guide still says there is no Xbox One version and answers 'No' to 'Does GTA 6 work on Xbox One?': corrected.
- Rockstar Newswire, Nov 10 (body via the public graph.rockstargames.com NewswirePost GET), HTTP 200: "available via XBOX Cloud Gaming on XBOX Series X|S and XBOX One consoles, utilizing XBOX Series S graphics settings." <https://www.rockstargames.com/newswire/article/89834o94713o21/pre-load-grand-theft-auto-vi-now>
- Xbox Wire, Nov 10, HTTP 200: "Grand Theft Auto VI will be playable on day one through XBOX Cloud Gaming on XBOX One and XBOX Series X|S" <https://news.xbox.com/en-us/2026/11/10/grand-theft-auto-6-comes-to-xbox-cloud-gaming-november-19/>
- Xbox Wire, Nov 10, HTTP 200: "The game uses XBOX Series S graphics settings when cloud-streamed with XBOX Cloud Gaming." <https://news.xbox.com/en-us/2026/11/10/grand-theft-auto-6-comes-to-xbox-cloud-gaming-november-19/>

**4. You must own/buy the game to stream it; GTA 6 is not in Game Pass (A3)**: 'Not in Game Pass' rests on 'must be purchased separately' plus the store listing showing no pass; no sentence literally says 'not in Game Pass'.
- Xbox Wire, Nov 10, HTTP 200: "Grand Theft Auto VI must be purchased separately." <https://news.xbox.com/en-us/2026/11/10/grand-theft-auto-6-comes-to-xbox-cloud-gaming-november-19/>
- Xbox Wire, Nov 23, HTTP 200: "a copy of Grand Theft Auto VI from the XBOX Store is required" <https://news.xbox.com/en-us/2026/11/23/grand-theft-auto-vi-xbox-cloud-and-remote-play/>
- Xbox Store, HTTP 200: "Store data: includedWithPassesProductIds = [] and passMetadataByPassProductId = {} for product 9P3H4968GRSM (no Game Pass badge on the page)." <https://www.xbox.com/en-US/games/store/grand-theft-auto-vi/9P3H4968GRSM/0017>

**5. Cloud streaming only to Xbox consoles, not PC/phone/TV (A4)**: Xbox names only consoles for cloud play; it never says 'not on phone/TV' in words, and its footnote says devices may vary. Matthew Ball's no-PC quote is still secondary (not opened).
- Xbox Store, HTTP 200: "Play with: Cloud Gaming on XBOX Consoles; XBOX Series X|S (store data availableOn: CloudStreamableOnConsole, XboxSeriesX)" <https://www.xbox.com/en-US/games/store/grand-theft-auto-vi/9P3H4968GRSM/0017>
- Xbox Wire, Nov 23, HTTP 200: "streaming it straight from the cloud to your XBOX One, or XBOX Series X|S" <https://news.xbox.com/en-us/2026/11/23/grand-theft-auto-vi-xbox-cloud-and-remote-play/>
- Xbox Wire, Nov 10, HTTP 200: "Cloud gaming availability, purchasing options, supported devices, account eligibility, and features may vary by market and device." <https://news.xbox.com/en-us/2026/11/10/grand-theft-auto-6-comes-to-xbox-cloud-gaming-november-19/>

**6. Cloud hour caps per Game Pass tier**: Official: 'up to 15 hours' on select plans + buyable playtime. The 15/10/5 per-tier figures in the press are still not official; don't print them.
- Xbox Wire, Nov 23, HTTP 200: "Select Game Pass plans include a monthly allotment of up to 15 play hours, and you can buy more cloud playtime" <https://news.xbox.com/en-us/2026/11/23/grand-theft-auto-vi-xbox-cloud-and-remote-play/>
- Xbox Wire, Nov 10, HTTP 200: "players in supported markets can buy cloud playtime to stream supported games without a Game Pass subscription." <https://news.xbox.com/en-us/2026/11/10/grand-theft-auto-6-comes-to-xbox-cloud-gaming-november-19/>

**7. Remote Play is supported on PlayStation and Xbox (which devices) (A5)**: Xbox Remote Play is from Xbox Series X|S (not Xbox One); phone via browser, PC/handheld via the Xbox PC app. PlayStation's page names no devices.
- Rockstar Newswire, Nov 10 (body via the public graph.rockstargames.com NewswirePost GET), HTTP 200: "GTAVI will also fully support Remote Play on PlayStation and XBOX." <https://www.rockstargames.com/newswire/article/89834o94713o21/pre-load-grand-theft-auto-vi-now>
- Xbox Wire, Nov 23, HTTP 200: "stream gameplay directly from your XBOX Series X|S console to devices you already own, like your mobile phone, laptops, PCs" <https://news.xbox.com/en-us/2026/11/23/grand-theft-auto-vi-xbox-cloud-and-remote-play/>
- Xbox Wire, Nov 23, HTTP 200: "Play from mobile device: From your browser go to play.xbox.com/remoteplay" <https://news.xbox.com/en-us/2026/11/23/grand-theft-auto-vi-xbox-cloud-and-remote-play/>
- PlayStation, HTTP 200: "Remote Play supported" <https://www.playstation.com/en-us/games/grand-theft-auto-vi/>

**2. No PlayStation cloud streaming has been announced for GTA 6 (A6)**: PlayStation's own GTA VI page lists cloud streaming on PS5 and PS Portal with PlayStation Plus Premium. Not on PS4. Rockstar's posts mention only Xbox Cloud Gaming, but nothing official denies PS cloud. Suggest adding 'no se ha anunciado en la nube de PlayStation' to content/learn/cut-claims.json.
- PlayStation (compatibility notice on the GTA VI page), HTTP 200: "PS5 and PS Portal cloud streaming supported only with Premium subscription" <https://www.playstation.com/en-us/games/grand-theft-auto-vi/>

**8. Page note/sources: Xbox Wire announcement (previously unopened)**: Exists and was read; it can go back into 'sources' (see sources_add).
- Xbox Wire, HTTP 200: "Grand Theft Auto VI Comes to XBOX One and XBOX Series X|S Through XBOX Cloud Gaming on November 19 (title; published 2026-11-10 15:45 UTC)" <https://news.xbox.com/en-us/2026/11/10/grand-theft-auto-6-comes-to-xbox-cloud-gaming-november-19/>

**22. Vintage Vice City Pack: only with purchases by Nov 19 vs still sold as an add-on**: Both stores show a price; site rule = no typed prices, so the edits say 'sold separately' only. Side finding: PlayStation's US page showed the Ultimate Edition Upgrade price as 'Unavailable' (Xbox lists it). The free-bonus wording: Rockstar says 'included with purchase' (not 'digital only'); Xbox's text is a store SKU so digital by nature.
- Rockstar Newswire, Nov 19 (body via the public graph.rockstargames.com NewswirePost GET), HTTP 200: "Today's the last day to get the Vintage Vice City Pack and a free month of GTA+ ... included with purchase." <https://www.rockstargames.com/newswire/article/39akk424a9oo53/grand-theft-auto-vi-now-available>
- Xbox Store (GTA VI), HTTP 200: "Purchase prior to 19 November 2026 23:59:59 to receive: -The Vintage Vice City Pack -One Month of GTA+" <https://www.xbox.com/en-US/games/store/grand-theft-auto-vi/9P3H4968GRSM/0017>
- Xbox Store (Vintage Vice City Pack; price shown, schema.org InStock), HTTP 200: "Release date 11/20/2026 ... This content requires a game (sold separately)." <https://www.xbox.com/en-US/games/store/grand-theft-auto-vi-vintage-vice-city-pack/9plvssh8849x>
- PlayStation, HTTP 200: "Add-Ons ... Grand Theft Auto VI: Vintage Vice City Pack, PS5, Item (price shown)" <https://www.playstation.com/en-us/games/grand-theft-auto-vi/>
- Rockstar (same HTML as /VI; 'Buy Add-On' links to the Xbox Store pack page and PS Store CONTENTPACK00001), HTTP 200: "Digital Add-On Vintage Vice City Pack. Purchase this add-on to get unique benefits that flash back to when the neon burned brightest." <https://www.rockstargames.com/VI/ultimate-edition>

**23. Vintage pack contents: Jason's pastel linen suit, Lucia's red sequin dress, '55 Vapid Stanier + Shore Court garage**: Re-confirmed on the Xbox Store listing too.
- Xbox Store (Rockstar's text), HTTP 200: "Jason's effortlessly chic linen suit in vintage pastel ... Lucia's red sequin mini dress and curls." <https://www.xbox.com/en-US/games/store/grand-theft-auto-vi-vintage-vice-city-pack/9plvssh8849x>

**38. PS5 M.2 SSD: PCIe Gen4 NVMe, 250 GB-8 TB, heatsink required**: Also: form factors 2230-22110, thickness up to 11.25 mm, 5,500 MB/s recommended, M.2 SATA not supported, covers CFI-1000 and CFI-2000/7000 (incl. PS5 Pro). gear-advisor lines match exactly.
- PlayStation Support, HTTP 200: "Interface PCI-Express Gen4x4 supported M.2 NVMe SSD (Key M) ... Storage space 250 GB - 8 TB" <https://www.playstation.com/en-us/support/hardware/ps5-install-m2-ssd/>
- PlayStation Support, HTTP 200: "Do not use an M.2 SSD without a heat-dissipation mechanism, such as a heat sink or heat transfer sheet." <https://www.playstation.com/en-us/support/hardware/ps5-install-m2-ssd/>

**39. PS5 USB extended storage stores PS5 games but can't play them**: Also official: SuperSpeed USB 5 Gbps+, 250 GB-8 TB, no hubs, one drive at a time, PS4 games play from it.
- PlayStation Support, HTTP 200: "PlayStation 5 games can't be played directly from USB extended storage, so make sure to copy PS5 game data back" <https://www.playstation.com/en-us/support/hardware/ps5-extended-storage/>

**40. Xbox Series X|S: only the Storage Expansion Card (or internal SSD) plays Series X|S games; USB stores them**: Official but dated (2020). support.xbox.com could not be read.
- Xbox Wire, Sep 24 2020 (table), HTTP 200: "Plays games optimized for Xbox Series X|S: USB 3.1 HDD/SSD No; Seagate Expansion Card Yes" <https://news.xbox.com/en-us/2020/09/24/xbox-series-x-and-xbox-series-s-custom-storage-solution-primer/>
- Xbox Wire, Sep 24 2020, HTTP 200: "You can also use USB 3.1 storage to store next generation games" <https://news.xbox.com/en-us/2020/09/24/xbox-series-x-and-xbox-series-s-custom-storage-solution-primer/>
- Xbox Support (not readable), HTTP 200: "App shell only: article text loads from content.support.xboxlive.com, not an allowed host (not tried)." <https://support.xbox.com/en-US/help/hardware-network/storage/manage-storage>

**41. How to gift a digital game (PlayStation / Xbox)**: Xbox store pages carry gifting feature flags but no readable how-to; don't write Xbox gifting steps yet.
- PlayStation, HTTP 200: "Yes - PlayStation Store gift cards are the go-to way of gifting digital games on PS5, PS5 Pro and PS4." <https://www.playstation.com/en-us/playstation-gift-cards/>
- Xbox Support (not readable), HTTP 200: "App shell only; article text not reachable (content.support.xboxlive.com)." <https://support.xbox.com/en-US/help/subscriptions-billing/buy-games-apps/buy-digital-games-as-gifts>

**42. GTA 6 install size**: Rockstar states no size. Out of scope but flagged: gta-6-xbox-storage-size / gta-6-xbox-almacenamiento attribute '212 GB' to 'Rockstar's pre-load guidance' for PS5 and Xbox; officially 212 GB is PlayStation's PS5 figure; Xbox store data (~209.9 GiB) matches the '~210 GB on the console' reports.
- PlayStation, HTTP 200: "Get ready by clearing a minimum of 212GB of storage space on your PlayStation 5." <https://www.playstation.com/en-us/games/grand-theft-auto-vi/>
- Xbox Store (catalog data), HTTP 200: "Store data: maxInstallSize 225331556352 bytes (= 209.9 GiB, about 210 GB as a console counts it); not printed as page text." <https://www.xbox.com/en-US/games/store/grand-theft-auto-vi/9P3H4968GRSM/0017>
- Rockstar Newswire, HTTP 200: "No install size in the Pre-Load post." <https://www.rockstargames.com/newswire/article/89834o94713o21/pre-load-grand-theft-auto-vi-now>

**24. Ultimate-only shops: Stock 305, Electric Fang Tattoo, Sara's Unisex Salon, plus two mod shops**: Re-confirmed on both console stores.
- PlayStation, HTTP 200: "Only open for business in the Ultimate Edition: Rideout Customs, Sara's Unisex Salon, Stock 305, Electric Fang Tattoo, One-Eyed Willie's" <https://www.playstation.com/en-us/games/grand-theft-auto-vi/>
- Xbox Store, HTTP 200: "Special Destinations Only Open for Business with the Ultimate Edition" <https://www.xbox.com/en-US/games/store/grand-theft-auto-vi-ultimate-edition-upgrade/9PN4LLBR8RCH/0017>

**25. Paradise Garage (Watson Bay) and Shore Court (Ocean Beach) have a weapon locker and a stolen-goods deposit**: Re-confirmed.
- PlayStation, HTTP 200: "Paradise Garage in Watson Bay, which features a weapon locker plus a secure place to deposit stolen goods to be fenced." <https://www.playstation.com/en-us/games/grand-theft-auto-vi/>
- Xbox Store, HTTP 200: "Shore Court garage, complete with a weapon locker plus a secure place to deposit stolen goods to be fenced." <https://www.xbox.com/en-US/games/store/grand-theft-auto-vi-vintage-vice-city-pack/9plvssh8849x>

**37. Ultimate/pre-order outfits appear in the wardrobe automatically, some only in later chapters**: Official: items arrive as the story progresses / each chapter. Not official: that they land in the wardrobe by themselves, and which chapter (VGC 4 vs PowerPyx 5).
- Xbox Store (Ultimate Edition Upgrade; same text in Xbox Wire's embedded listing), HTTP 200: "available to Jason and Lucia across their story, with new items uncovered behind each chapter" <https://www.xbox.com/en-US/games/store/grand-theft-auto-vi-ultimate-edition-upgrade/9PN4LLBR8RCH/0017>
- Xbox Store (Vintage Vice City Pack), HTTP 200: "All items will be available to Jason and Lucia as their story progresses." <https://www.xbox.com/en-US/games/store/grand-theft-auto-vi-vintage-vice-city-pack/9plvssh8849x>

**9-14 (cheats), 15-21 (property, garages, trunk, wardrobe):** Rockstar /VI (HTTP 200) and the 5 GTA VI Newswire posts (Nov 9 Festival, Nov 10 Pre-Load, Nov 19 Now Available, Nov 20 + Nov 23 Album; all HTTP 200 via graph) contain no cheat, save, trophy, real-estate, vehicle-slot, wardrobe or trunk text. support.rockstargames.com timed out twice.

## Wording edits (old -> new)

### site/guides/donde-se-puede-jugar-gta-6.json

- #1 claims 3, 4 (es)
  - old: `En <b>Xbox One</b> sí se puede jugar, pero <b>por la nube</b> (Xbox Cloud Gaming) y comprando el juego, según el anuncio de Rockstar del 10 de noviembre y medios como GameSpot.`
  - new: `En <b>Xbox One</b> sí se puede jugar, pero <b>por la nube</b> (Xbox Cloud Gaming) y comprando el juego, según Rockstar y Xbox Wire (10 de noviembre).`
- #2 claims 3, 4 (es)
  - old: `<td>Xbox Cloud Gaming, con los gráficos de la Series S, según el anuncio de Rockstar citado por la prensa. Tienes que comprar el juego.</td>`
  - new: `<td>Xbox Cloud Gaming, con los gráficos de la Series S, según Rockstar y Xbox. Tienes que comprar el juego.</td>`
- #3 claims 2 (es)
  - old: `<td>No hay versión de PS4 y no se ha anunciado en la nube de PlayStation.</td>`
  - new: `<td>No hay versión de PS4: PlayStation dice que solo se juega en PS5. Su nube (con PlayStation Plus Premium) aparece solo para PS5 y PS Portal.</td>`
- #4 claims 4 (es)
  - old: `<li><b>Compra el juego:</b> según GameSpot, Windows Central y Digital Trends, GTA 6 no viene en Game Pass y la nube no te da el juego: tiene que estar en tu cuenta.</li>`
  - new: `<li><b>Compra el juego:</b> Xbox dice que GTA 6 se compra por separado y que necesitas una copia de la tienda de Xbox; la tienda no lo muestra incluido en ningún plan de Game Pass. La nube no te da el juego: tiene que estar en tu cuenta.</li>`
- #5 claims 6 (es)
  - old: `<li><b>Acceso a Xbox Cloud Gaming:</b> con un plan de Game Pass que incluya la nube o con tiempo de nube, según tu país. Varios medios hablan de un límite de horas al mes según el plan, pero no dan las mismas cifras: revísalo en la app de Xbox antes de pagar.</li>`
  - new: `<li><b>Acceso a Xbox Cloud Gaming:</b> según Xbox Wire, algunos planes de Game Pass incluyen hasta 15 horas de juego en la nube al mes, y en los países compatibles también se puede comprar tiempo de nube sin Game Pass. Revisa lo que incluye tu plan en la app de Xbox antes de pagar.</li>`
- #6 claims 3 (es)
  - old: `en la nube se juega con la configuración de la <b>Xbox Series S</b>, según el anuncio de Rockstar citado por GameSpot y TweakTown.</li>`
  - new: `en la nube se juega con la configuración de la <b>Xbox Series S</b>, según Rockstar y Xbox Wire.</li>`
- #7 claims 5 (es)
  - old: `<li><b>Solo en consolas Xbox:</b> Matthew Ball, de Xbox, dijo que GTA 6 no se transmitiría a PC (citado por GodisaGeek y Shacknews). Windows Central y otros medios dicen que la nube es solo para consolas Xbox, así que no cuentes con jugarlo por la nube en el celular o la tele.</li>`
  - new: `<li><b>Solo en consolas Xbox:</b> la tienda de Xbox indica la nube solo en consolas Xbox (Cloud Gaming on Xbox Consoles), y Xbox Wire solo nombra Xbox One y Xbox Series X|S. Matthew Ball, de Xbox, también dijo que no se transmitiría a PC (citado por GodisaGeek y Shacknews). Para el celular o la PC, lo oficial es Remote Play desde tu propia consola.</li>`
- #8 claims 2 (es)
  - old: `No hay versión de PS4, y ni Rockstar ni Sony han anunciado GTA 6 en el streaming en la nube de PlayStation.`
  - new: `No hay versión de PS4: PlayStation dice que GTA 6 solo se puede jugar en consolas PS5. Su página de GTA 6 sí indica streaming en la nube en <b>PS5 y PS Portal</b>, solo con PlayStation Plus Premium, pero no en PS4.`
- #9 claims 2 (es)
  - old: `No damos por hecha ninguna exclusiva: lo seguro es que hoy la nube es Xbox Cloud Gaming.`
  - new: `No damos por hecha ninguna exclusiva: hoy Xbox Cloud Gaming lo ofrece en consolas Xbox, y la página de PlayStation indica streaming en la nube en PS5 y PS Portal con PlayStation Plus Premium.`
- #10 claims 7 (es)
  - old: `<p>Según el anuncio de Rockstar del 10 de noviembre (citado por GamingBolt e Insider Gaming), GTA 6 funciona con <b>Remote Play en PlayStation y Xbox</b>.`
  - new: `<p>Rockstar lo confirmó en su anuncio del 10 de noviembre: GTA 6 es compatible con <b>Remote Play en PlayStation y Xbox</b>.`
- #11 claims 7 (es)
  - old: `Rockstar no dijo cuáles; en general, el Remote Play de PlayStation y Xbox funciona en el PlayStation Portal, en una PC o en un celular con la app de PS Remote Play o la app de Xbox.`
  - new: `En Xbox, Xbox Wire explica que desde una Xbox Series X|S se juega en el celular (en el navegador, en play.xbox.com/remoteplay), en una PC o laptop con la app Xbox, o en una PC portátil como la ROG Ally. En PlayStation, la página del juego solo dice que tiene Remote Play; en general, funciona en el PlayStation Portal, en una PC o en un celular con la app de PS Remote Play.`
- #12 claims 2 (es)
  - old: `No. GTA 6 salió solo para PS5 y Xbox Series X|S, y no se ha anunciado en la nube de PlayStation.`
  - new: `No. PlayStation dice que GTA 6 solo se puede jugar en consolas PS5, y su streaming en la nube (con PlayStation Plus Premium) aparece solo para PS5 y PS Portal.`
- #13 claims 3, 4 (es)
  - old: `Sí, pero solo por la nube, según el anuncio de Rockstar del 10 de noviembre citado por la prensa: con Xbox Cloud Gaming,`
  - new: `Sí, pero solo por la nube, según Rockstar y Xbox Wire (10 de noviembre): con Xbox Cloud Gaming,`
- #14 claims 4 (es)
  - old: `No, según GameSpot, Windows Central y Digital Trends: hay que comprar el juego, también para jugarlo en la nube.`
  - new: `No. Xbox dice que GTA 6 se compra por separado, también para jugarlo en la nube, y la tienda de Xbox no lo muestra incluido en ningún plan de Game Pass.`
- #15 claims 7 (es)
  - old: `así que puedes jugar en el celular desde tu propia PS5 o Xbox Series con la app de PS Remote Play o la app de Xbox.`
  - new: `así que puedes jugar en el celular desde tu propia PS5 (con la app de PS Remote Play) o Xbox Series X|S (en el navegador, en play.xbox.com/remoteplay, según Xbox Wire).`
- #16 claims 5, 7 (es)
  - old: `Con Remote Play, que Rockstar confirma, puedes jugarlo en una PC desde tu propia consola con la app de PS Remote Play o la de Xbox.`
  - new: `Con Remote Play, que Rockstar confirma, puedes jugarlo en una PC desde tu propia consola: con la app Xbox para PC (lo explica Xbox Wire) o con la app de PS Remote Play.`
- #17 claims 8 (es)
  - old: `Lo de Xbox Cloud Gaming y Remote Play viene del anuncio de Rockstar del 10 de noviembre tal como lo citan GameSpot, Windows Central y otros medios;`
  - new: `Lo de la nube y Remote Play se leyó directamente el 30 de noviembre en el anuncio de Rockstar del 10 de noviembre, en Xbox Wire (10 y 23 de noviembre), en la tienda de Xbox y en la página de GTA 6 de PlayStation;`
### site/guides/trucos-gta-6.json

- #18 claims 3 (es)
  - old: `En Xbox One solo se juega por la nube, con la versión de Xbox Series:`
  - new: `En Xbox One solo se juega por la nube (Xbox Cloud Gaming, con los gráficos de la Series S, según Rockstar y Xbox):`
### site/guides/gta-6-gift-guide.json

- #19 claims 3, 4 (en)
  - old: `GTA 6 is out on <b>PS5 and Xbox Series X|S</b> only: there's no PS4, Xbox One or PC version yet.`
  - new: `GTA 6 is out on <b>PS5 and Xbox Series X|S</b>: there's no PS4 or PC version yet, and Xbox One can only stream it through Xbox Cloud Gaming with a bought copy (Xbox Wire).`
- #20 claims 22 (en)
  - old: `the <b>Vintage Vice City Pack</b>, a digital add-on. Only buy one if you know which edition they own.`
  - new: `the <b>Vintage Vice City Pack</b>, a digital add-on that the Xbox and PlayStation stores now sell on its own. Only buy one if you know which edition they own, and check their console's store first: on Nov 30 PlayStation's US page showed the Upgrade as unavailable.`
- #21 claims 42 (en)
  - old: `GTA 6 reportedly needs up to <b>212 GB</b> of free space, so full consoles are common.`
  - new: `PlayStation says to clear at least <b>212 GB</b> on a PS5 for GTA 6, so full consoles are common.`
- #22 claims 38, 39, 40 (en)
  - old: `(rules from PlayStation's and Xbox's support pages)`
  - new: `(rules from PlayStation's support pages and Xbox Wire)`
- #23 claims 38 (en)
  - old: `with a <b>heatsink</b>, 250 GB to 8 TB.`
  - new: `with a <b>heatsink</b> or heat-transfer sheet, 250 GB to 8 TB.`
- #24 claims 41 (en)
  - old: `<li><b>Region:</b> game codes can be tied`
  - new: `<li><b>Gifting it digitally:</b> PlayStation says a PlayStation Store gift card is the way to gift digital games on PS5 and PS5 Pro.</li><li><b>Region:</b> game codes can be tied`
- #25 claims 42 (en)
  - old: `(GTA 6 reportedly needs up to 212 GB)`
  - new: `(PlayStation says to clear at least 212 GB on a PS5)`
- #26 claims 3, 4 (en)
  - old: `No. Rockstar released GTA 6 for PS5 and Xbox Series X|S only, and there's no PC version yet.`
  - new: `Not on PS4: PlayStation says it only plays on PS5. On Xbox One it can only be streamed through Xbox Cloud Gaming, with a bought copy (Xbox Wire). There's no PC version yet.`
### site/guides/tiendas-de-ropa-gta-6.json

- #27 claims 22 (es)
  - old: `Según la prensa (PC Gamer, Technobezz), venía con las compras digitales hechas hasta el 19 de noviembre de 2026; la página de Rockstar todavía lo muestra como complemento, pero sin precio. Revisa la tienda de tu consola antes de dar por hecho que ya no se puede comprar.`
  - new: `Rockstar dice que venía incluido con las compras hechas hasta el 19 de noviembre de 2026; desde el 20 de noviembre, la tienda de Xbox y la de PlayStation lo venden aparte como complemento.`
### site/guides/comprar-casas-gta-6.json

- #28 claims 22 (es)
  - old: `Rockstar todavía lo muestra como complemento en su página; si sigue a la venta, revísalo en la tienda de tu consola.`
  - new: `Venía incluido con las compras hechas hasta el 19 de noviembre, según Rockstar; desde el 20 de noviembre, la tienda de Xbox y la de PlayStation lo venden aparte como complemento.`
### site/guides/gta-6-character-customization.json

- #29 claims 22 (en)
  - old: `<b>Electric Fang Tattoo</b>, and says the Vintage Vice City Pack adds `
  - new: `<b>Electric Fang Tattoo</b>, and says the Vintage Vice City Pack (included with purchases through Nov 19, now sold separately on the Xbox and PlayStation stores) adds `
- #30 claims 37 (en)
  - old: `Guides say those outfits appear in your wardrobe by themselves, some only from later chapters.`
  - new: `Rockstar's store text says the pack's items become available “as their story progresses”, and guides say the outfits then appear in your wardrobe by themselves.`
### site/guides/gta-6-shopping-guide.json

- #31 claims 37 (en)
  - old: `Guides say Ultimate Edition and pre-order outfits appear in your wardrobe on their own, some only in later chapters.`
  - new: `Rockstar's store text says Ultimate Edition items come across the story, with new ones “uncovered behind each chapter”; guides say the outfits then appear in your wardrobe on their own.`
### site/live.json

- #32 claims 22 (en)
  - old: `(read today) still offers the <b>Vintage Vice City Pack</b> as a digital add-on (no price shown), although press reports had described it as a bonus for digital purchases made by Nov 19. Check your console's store before assuming it's gone.`
  - new: `(read today) still offers the <b>Vintage Vice City Pack</b> as a digital add-on. Rockstar's Nov 19 post called launch day the last day to get it included with purchase; since Nov 20 the Xbox and PlayStation stores sell it separately.`
### site/gear-advisor.json

- #33 claims 38, 39, 40 (en)
  - old: `(read through search summaries on Nov 29: playstation.com and support.xbox.com are blocked from our build environment; re-read them directly when the owner allows the hosts)`
  - new: `(PlayStation's two support pages read directly on Nov 30 and they match; support.xbox.com articles load from a host we can't reach, so the Xbox lines rest on Xbox Wire's storage primer, read directly on Nov 30)`
- #34 claims 38, 39, 40 (en)
  - old: `"checked": "2026-11-29"`
  - new: `"checked": "2026-11-30"`

## Sources to add

- **site/guides/donde-se-puede-jugar-gta-6.json**: add [Xbox Wire: GTA VI en Xbox One y Xbox Series X|S por Xbox Cloud Gaming (10 nov.)](https://news.xbox.com/en-us/2026/11/10/grand-theft-auto-6-comes-to-xbox-cloud-gaming-november-19/); [Xbox Wire: cómo jugar GTA VI en la nube y con Remote Play (23 nov.)](https://news.xbox.com/en-us/2026/11/23/grand-theft-auto-vi-xbox-cloud-and-remote-play/); [Tienda de Xbox: Grand Theft Auto VI](https://www.xbox.com/en-US/games/store/grand-theft-auto-vi/9P3H4968GRSM); [PlayStation: Grand Theft Auto VI (Remote Play, nube con Premium, solo PS5)](https://www.playstation.com/en-us/games/grand-theft-auto-vi/)
- **site/guides/gta-6-gift-guide.json**: add [Xbox Wire: GTA VI on Xbox One through Xbox Cloud Gaming](https://news.xbox.com/en-us/2026/11/10/grand-theft-auto-6-comes-to-xbox-cloud-gaming-november-19/); [PlayStation: Grand Theft Auto VI (212 GB to clear, PS5 only, add-ons)](https://www.playstation.com/en-us/games/grand-theft-auto-vi/); [PlayStation: gift cards FAQ (gifting digital games)](https://www.playstation.com/en-us/playstation-gift-cards/)
  - replace/demote: Forbes: download size (the official PlayStation figure replaces it)
- **site/guides/tiendas-de-ropa-gta-6.json**: add [Rockstar Newswire: Grand Theft Auto VI Now Available (19 nov.)](https://www.rockstargames.com/newswire/article/39akk424a9oo53/grand-theft-auto-vi-now-available); [Tienda de Xbox: Vintage Vice City Pack](https://www.xbox.com/en-US/games/store/grand-theft-auto-vi-vintage-vice-city-pack/9plvssh8849x)
- **site/guides/comprar-casas-gta-6.json**: add [Rockstar Newswire: Grand Theft Auto VI Now Available (19 nov.)](https://www.rockstargames.com/newswire/article/39akk424a9oo53/grand-theft-auto-vi-now-available); [Tienda de Xbox: Vintage Vice City Pack](https://www.xbox.com/en-US/games/store/grand-theft-auto-vi-vintage-vice-city-pack/9plvssh8849x)
- **site/guides/gta-6-character-customization.json**: add [Xbox Store: Vintage Vice City Pack](https://www.xbox.com/en-US/games/store/grand-theft-auto-vi-vintage-vice-city-pack/9plvssh8849x)
- **site/guides/gta-6-shopping-guide.json**: add [Xbox Store: Grand Theft Auto VI Ultimate Edition Upgrade](https://www.xbox.com/en-US/games/store/grand-theft-auto-vi-ultimate-edition-upgrade/9PN4LLBR8RCH)

## Could not open

- https://support.xbox.com/en-US/help/hardware-network/storage/manage-storage: HTTP 200 app shell only; article text loads from content.support.xboxlive.com, which is not an allowed host (not tried). Same for the storage-expansion-card and gifting help URLs.
- https://support.rockstargames.com/: Timed out twice (25 s each); stopped as instructed.
- https://store.playstation.com/product/EP1004-PPSA01547_00-CONTENTPACK00001: Not an allowed host; used the add-on data on www.playstation.com's GTA VI page instead.
- https://www.xbox.com/en-US/gift-cards: HTTP 404; no official Xbox gifting how-to read.
- https://www.playstation.com/en-us/support/store/ps-store-gift-cards/: HTTP 404; used /playstation-gift-cards/ instead.

## Method

curl -sL --max-time 30 from the session; HTML stripped with python re + html.unescape. Newswire article bodies: the same public GET the Newswire page makes: https://graph.rockstargames.com/?origin=https://www.rockstargames.com&operationName=NewswirePost&variables={locale:en_us,id_hash}&extensions={persistedQuery:{version:1,sha256Hash:555658813abe5acc8010de1a1feddd6fd8fddffbdc35d3723d4dc0fe4ded6810}} (hash = sha256 of the printed query from the modules-core-newswire-article 18.1.2 bundle with Apollo's __typename transform; worked on the first request; no credentials or cookies). Xbox Store facts not printed on the page come from the page's own __PRELOADED_STATE__ (marked 'store data').
