# Long-form pilot (draft, not produced): "GTA 6 Vehicle Ownership: Everything You Need to Know"

**Nov 29 package:** script + visual plan + claims ledger in episodes/drafts/gta6-vehicle-ownership-guide.json (10 chapters,
~3.5-4 min with demonstrations; studio.sources: no blockers; every claim is search-summary evidence and says so);
original thumbnails rendered (official car screenshot under our lettering): "KEEP IT · REGISTER IT / SELL IT" and "RED
TRACKER? / HERE'S THE FIX" (output/gta6-vehicle-ownership-guide/, re-render from the draft's thumbnail spec). Held until
the Dec 4 review allows a long video and clip D1 + two of G1-G4 exist.

Status: **script + storyboard only** (owner Nov 29). Long videos stay on hold until the Dec 4 review; this pilot is the
first candidate after it. Produce only when (1) the Dec 4 review allows a long video, (2) at least clip D1 plus two of
G1-G4 below exist (real gameplay, not a slideshow), and (3) every claim below has been re-checked that week
(`python -m studio.sources`). It is a complete tutorial in game order, **not a compilation of our Shorts**: new
narration, new chapter cards, map positions, decision rules, and gameplay where we have it.

## Why this one
- Cluster `vehicle-ownership` has 5 booked Shorts (keep/register Dec 4, mod shops Dec 4, Ultimate cars Dec 5,
  car dealership ES Dec 7 / EN Dec 10, sell cars ES Dec 15 / EN Dec 16) and a site guide
  (/guides/gta-6-stolen-cars-guide/ + /es/guias/carros-robados-gta-6/). The pilot is the cluster's "complete tutorial":
  every vehicle Short sets it as its Related video (owner checklist), and its description carries the clickable guide
  link that Shorts can't (Shorts description/comment links aren't clickable: support.google.com/youtube/answer/13748639).
- Search phrases seen in autocomplete (content/learn/backlog-demand.json): "gta 6 how to keep stolen cars", "gta 6 car
  dealership", "gta 6 sell cars", "gta 6 mod shop". Autocomplete = interest, not volume.
- Honest baseline: our two public long tutorials have 0 and 1 views (YouTube API, Nov 29). The pilot only makes sense as
  the destination of the vehicle Shorts; judge it on Related-video traffic and watch time, not on browse views.

## Title, thumbnail, description
- Title (52 chars): **GTA 6 Vehicle Ownership: Everything You Need to Know**. Alternatives: "GTA 6 Cars: How to Keep,
  Register, Mod and Sell Them" (51) · "How Cars Work in GTA 6 (Keep, Register, Sell)" (45).
- Thumbnail (original): official Ultimate Edition car screenshot (`car-grotti-cheetah-01.jpg`), our lettering
  "KEEP IT · REGISTER IT · SELL IT", the official map's Port Gellhorn corner with one pin. No Rockstar logo, no
  character close-up, no spoiler.
- Description: purpose line first; chapters; "Full written guide with the map: https://vicereplay.com/guides/gta-6-stolen-cars-guide/"
  (+ Spanish guide link); the /v/<slug>/ short link; sources list; the "not affiliated" line. **No affiliate links**
  (YouTube isn't a listed Associates property: studio/affiliate.py), so no disclosure needed there.

## Script and storyboard (about 5 min; every line attributed to guides until a first-hand test exists)
| Chapter | Time | Narration (EN) | Picture | Claims |
|---|---|---|---|---|
| The short answer | 0:00 | "There's no car dealership in GTA 6, guides agree. You steal a car, then register it, and this video is every step, in the order the game unlocks them." | kinetic card NO DEALERSHIP → chapter list | C1 |
| Before Chapter 2 | 0:20 | "Early on, stolen cars don't stay yours: guides say they're gone when you leave them. Here's when that changes." | official Key Lento screenshot, card | C2 |
| Your first registered car | 0:40 | "From Moses' Chapter 2 mission, his garage in Port Gellhorn registers tracker-free cars: respray it, choose Register. Guides say the first one is free, you need a free garage slot, and he refuses cars stolen too close to his garage." | map zoom Port Gellhorn (studio.mappins); **D1** Moses' garage + G1 register menu | C3 |
| Pay 'n' Sprays | 1:30 | "Early in Chapter 3, guides say Pay 'n' Sprays can register cars too, including ones with a standard tracker." | map steps (3 pins); **G3** Pay 'n' Spray menu | C4, C5 |
| Trackers | 2:00 | "Yellow tracker: guides agree a Pay 'n' Spray or registering deals with it. Red tracker: early on you can't register those. Destructoid, Shacknews and VICE report that once you deliver the '64 Mamba GT Randy asks for in Chapter 4, he calls back, and from then on Pay 'n' Sprays register them too, which removes the tracker." | tracker HUD **G2**; card YELLOW (now) vs RED (Chapter 4+) | C6 |
| Garage slots | 2:40 | "You start with very little garage space. Full? Sell a registered car before you register another." | card | C7 (extra garages: HELD, one source) |
| Selling | 3:05 | "Moses buys untracked cars, and damage lowers the price. Later, Randy takes high-end ones." | **D1** sale prompt; map pin | C8 |
| Modding | 3:40 | "Mod shops: guides count fourteen. Euroform Automotive in Little Cuba, Rideout Customs in Crosstown with the Ultimate Edition, two off-road shops in Port Gellhorn." | map pins (mods layer); **G4** mod menu | C9 |
| Ultimate Edition cars | 4:20 | "Bought the Ultimate Edition? The buggy is at Paradise RV Park from Chapter 2, the Squalo in a canal south of Washington Beach in Chapter 4, the Cheetah in a garage on Tequesta Retreat in Chapter 5." | official car screenshots + map pins | C10 |
| Recap + guide | 5:00 | "Keep, register, mod, sell: the whole list with the map is on vicereplay.com, link in the description." | recap card + site screenshot | - |

Chapters list for the description = the first two columns. Calm opening (no violence in the first 7 s), game sound
only from the owner's clips with radio off, synthwave theme, Kokoro `af_heart`.

## Claims to re-check before production (current basis: search summaries = corroborated reporting at best)
| # | Claim | Sources so far | Status |
|---|---|---|---|
| C1 | No car dealership | GTABase, Game8 | reported (2 guides) |
| C2 | Stolen cars aren't kept before Chapter 2 | site guide sources (games.gg, KeenGamer) | reported; re-check |
| C3 | Moses' garage, Port Gellhorn, Chapter 2: respray → Register; first free; free slot; refuses cars stolen near it | KeenGamer, games.gg, gamerblurb | reported (3 guides) |
| C4 | Pay 'n' Spray registration from early Chapter 3 | KeenGamer, games.gg summaries | reported; **this corrected the car-dealership Short on Nov 29** |
| C5 | 19 Pay 'n' Spray locations | TheClick, PowerPyx | reported; re-check the count directly |
| C6 | Advanced (red) trackers: not registrable early; after the '64 Declasse Mamba GT Randy asks for in Chapter 4 is delivered and he calls back (~1 in-game day), Pay 'n' Sprays register (= remove) or buy them | Destructoid, Shacknews, VICE (3 independent news outlets) + fan guides | **corrected Nov 29** (the old "can't be removed" was wrong); reported; what triggers the Mamba GT call (more Wish List cars vs story) still differs between guides, so the script doesn't say; G2 would make it a first-hand test |
| C7 | Garage slots; extra garages via an app | one guide for the app | slots reported; app **HELD** |
| C8 | Moses buys untracked cars (damage lowers price); Randy later takes high-end cars | site guide sources | reported; Randy detail re-check (guides differ on trackers) |
| C9 | 14 mod shops; Euroform (Little Cuba), Rideout (Crosstown, Ultimate), 2 off-road in Port Gellhorn | PowerPyx, Game8 | reported |
| C10 | Ultimate cars: buggy Paradise RV Park Ch2, Squalo south of Washington Beach Ch4, Cheetah Tequesta Retreat Ch5 | GTABase, GamesRadar, Red Bull, GameSpot | reported (4) |

Garages (C7) are being re-researched (Nov 29: 8 garages via the Vice City Real Estate app after Chapter 2's "Daily
Driver", per several guides; prices differ between guides, so no prices until 2 independent sources agree).
Spanish version: not now (Spanish vehicle guide has no impressions yet and the Spanish channel is at 52 lifetime
views); decide after the English pilot's 14-day numbers.

HELD claims stay out of the narration unless a first-hand test record (studio.sources `first-hand`) settles them; then
the line becomes "We tested it on <console>, version <v>: …" via `tested_line()`.

## Gameplay needed (added to rights/gameplay-capture-plan.md as optional "long-form pilot" clips)
D1 (Moses' garage: drive in, respray, Register and sale prompts) plus G1 register menu, G2 a red-tracker car at a Pay 'n' Spray
before and after Randy's Mamba GT call (the C6 test), G3 a Pay 'n' Spray menu in Chapter 3, G4 a mod shop menu.
Each clip with its test line (console, version, action, result, limits).

## How we'll know (matched windows; Studio-only numbers come from the owner's screenshots via /stats)
Views from "Related video" / Shorts feed into the pilot (Studio: traffic source), average view duration and % viewed
(Studio / Analytics), clicks to /v/<slug>/ and the stolen-cars guide (Cloudflare once the token exists, else
"not measurable yet"), Search Console clicks to the two vehicle guides before vs after, subscribers from the video.
Success at 14 days: ≥ 30% average viewed and ≥ 1 site visit per 100 views; otherwise long-form stays a reference
destination only.
