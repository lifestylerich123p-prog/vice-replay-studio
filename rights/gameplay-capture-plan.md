# Gameplay capture plan (Nov 29): footage clips

> **Nov 30: the one list is now rights/gameplay-test-session.md** (tests first: property, garages, outfits, shops, cheats in a separate save). The clips below still apply as footage.

Why: 18 booked Shorts would show the real thing instead of map cards (studio.backlog "gameplay verification"); real
footage also lets facts be checked visually instead of resting on guides. One session, about 45-60 minutes, in route
order. Footage only helps Shorts **not yet published**, so the "needed by" column is the earliest of those slots
(the clip must be in the Drive "Gameplay Drop Zone" the day before; `python -m studio.gameplay` pulls it).

**Every clip:** PS5 Create button (or Xbox capture), 1080p+, **radio and music OFF** (Content ID), no cutscenes or story
missions, no violence in the first seconds, character centred (we crop 16:9 to vertical from the middle). File name =
clip id + a word ("A1-map-filters.mp4"). Recorded clips are logged as owner captures in rights/gameplay-clips.json.

**Each clip is also a first-hand test** (Nov 29), so with it send one line: console (PS5 / PS5 Pro / Xbox Series X|S),
game version (Settings → System → game version, or the title screen), what you did, what happened, and anything you
couldn't check. Without that line the clip is still usable footage, but the site and videos may not say "we tested it".

| Order | Clip | Where (location or menu) | Action to show | Length | Camera | HUD | Supports (unpublished slot) | Priority |
|---|---|---|---|---|---|---|---|---|
| 1 | A1 | Pause menu > Map | Open the map, Style filter, then Footwear, Clothing, Tattoo, Barber one by one; then the Easter-egg/legend filter | 25 s | screen capture | ON | shoe ES Dec 1, tattoo ES Dec 1, map easter eggs ES Dec 3, barber ES Dec 7, interactive map EN Dec 7 / ES Dec 8 (+ every later shop/map Short) | 1 (6 Shorts) |
| 2 | A2 | Pause menu > Photo Studio | Open it, move the camera, change one filter | 10 s | screen capture | ON | photo mode ES Dec 16 / EN Dec 18 | 3 |
| 3 | A3 | Pause menu > Map | Pick a fast-travel point, show the arrival | 10 s | screen capture | ON | fast travel ES Dec 14 / EN Dec 15 | 3 |
| 4 | B1 | Jason's house, Key Lento (safehouse bed) | Sleep prompt, pick the wake-up time, clock jumps | 10 s | third person behind | ON | skip time ES Dec 14 / EN Dec 16 | 2 |
| 5 | B2 | Pier next to Jason's house | Pick up a rod, cast, catch, release | 12 s | third person | ON | fishing ES Dec 16 | 2 |
| 6 | B3 | Chuck's Tackle & Shot, just east (Key Lento) | Walk in, neckwear shelf, pull the gaiter over the face | 10 s | third person | ON | mask follow-ups (EN/ES already out) | 4 |
| 7 | B4 | Flip Flop House shoe store, Key Lento | Walk to the door, open the shoe menu | 12 s | third person | ON | shoe ES Dec 1 | 1 |
| 8 | B5 | The Inked Mermaid, Key Lento | Exterior, then the chair / design menu | 10 s | third person | ON | tattoo ES Dec 1 | 1 |
| 9 | B6 | Nearest barber + first clothing store (pause-map Style filter shows them) | Exterior + menu, 5 s each | 10 s | third person | ON | barber ES Dec 7 (+ clothing follow-ups) | 2 |
| 10 | B7 | Any ATM in Key Lento | The interaction only (no shooting, no police chase) | 10 s | third person | ON | ATM Short + guide follow-ups | 4 |
| 11 | C1 | Sahara Arena, Vice City | 5 s drive past | 5 s | car or drone-style | OFF | Sahara EN Dec 1 / ES Dec 5 | 1 |
| 12 | C2 | Little Cuba + Downtown + Port Vice City | 5 s each, establishing drive | 15 s | car | OFF | real-Miami EN Dec 6 (+ backgrounds everywhere) | 2 |
| 13 | C3 | Marbelle Hotel (Silent Hill), Crosstown | Exterior, then entering code 955214 | 12 s | third person | ON | Silent Hill EN Dec 12 | 3 |
| 14 | D1 | Moses' garage, Port Gellhorn (Chapter 2+) | Drive a stolen car in, show the sale prompt | 15 s | chase cam | ON | sell cars ES Dec 15 / EN Dec 16 | 2 |
| 15 | D2 | Any moment after Chapter 2 starts | Hold D-pad right + R1/RB, show the switch | 8 s | as the game frames it | ON | switch characters ES Dec 17 / EN Dec 18 | 3 |
| 16 | E1 | Howe Dairy area (white fox) | Slow camera pan to the animal | 8 s | free camera | OFF | white fox EN Dec 2 / ES Dec 11 | 1 |
| 17 | E2 | Belpoint (black panther) | Slow camera pan to the animal | 8 s | free camera | OFF | black panther EN Dec 5 / ES Dec 13 | 2 |
| 18 | F1 | Same spot, same time, PS5 and PS5 Pro (only if both consoles are at hand) | Static side-by-side | 10 s each | static | OFF | PS5 Pro EN Dec 3 / ES Dec 6 | optional |

**Optional, only for the long-form pilot** (docs/LONGFORM-PILOT-VEHICLES.md; after the Dec 4 review, Chapter 2+/3+):
G1 Moses' garage Register menu (8 s) · G2 a car with a red tracker at a Pay 'n' Spray (12 s; if you've already had Randy's call after the
Mamba GT in Chapter 4, show it being registered: guides say that's when it becomes possible) · G3 a Pay 'n' Spray menu in Chapter 3
(8 s) · G4 any mod shop menu (8 s). Same rules: radio off, HUD on, one test line each.

**If there's only time for 15 minutes:** A1, B4, B5, C1, E1 (priority 1) cover the Shorts due Dec 1-3.
Route: menus first (A1-A3, anywhere), then Key Lento on foot (B1-B7, all within a short walk of Jason's house), then
drive north through Vice City (C1-C3), Port Gellhorn (D1), and the two animals last (E1-E2). Nothing here needs
story progress except D1/D2 (Chapter 2+). This plan replaces the separate shot-list requests (rights/gameplay-shot-list.md
keeps the full list; this is the one ordered session).
