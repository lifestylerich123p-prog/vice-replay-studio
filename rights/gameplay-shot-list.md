# Gameplay shot list v2 (Nov 28, 2026): record these first

Why: our winners are "where is X / how do I do X" answers. Real footage of the place or action is the biggest upgrade
over map cards. Owner's own captures only (PS5 Create button), dropped in the Drive "Gameplay Drop Zone"
(content/owner.md); `python -m studio.gameplay` pulls them; each clip is recorded as owner capture in rights/.

**Every clip:** radio + music OFF (Content ID), no cutscenes or story-mission moments, no violence in the first
seconds, character centered (we crop 16:9 to vertical from the middle), HUD on for menu/map clips, 1080p or higher.
File name = the number below + a word ("03-mask-shop.mp4").

| # | Location | Action to record | Framing | Length | Edition | Reused by |
|---|---|---|---|---|---|---|
| 1 | Pause map | Open the map, pick Style, then Footwear / Clothing / Tattoo / Barber filters one by one | screen capture, HUD on | 20 s | any | 6+ Shorts (shoe, clothing, tattoo, barber, mask), map tutorials, website guides |
| 2 | Flip Flop House, Key Lento | Walk up to the door, go in, open the shoe menu | third-person behind the character | 12 s | any | shoe store follow-ups, TikTok, site guide |
| 3 | First mask shop | Walk in, open the mask menu, try one on | third-person | 10 s | any | mask EN + ES Shorts, site |
| 4 | First tattoo parlor | Exterior, then the chair / design menu | third-person | 10 s | any | tattoo EN + ES, site |
| 5 | Nearest barber | Exterior, then the haircut menu | third-person | 10 s | any | barber, hairstyle ideas |
| 6 | First clothing store | Exterior, changing room menu | third-person | 10 s | any | clothing EN + ES, outfits |
| 7 | Moses' garage, Port Gellhorn | Drive a stolen car in, show the sale prompt (no story mission) | chase cam | 15 s | Chapter 2+ | sell-stolen-cars EN #32 + ES #48, site pin |
| 8 | Any safehouse bed | Sleep prompt, pick the wake-up time, show the clock jump | third-person, HUD on | 10 s | any | skip-time EN + ES, beginner tips |
| 9 | Any ATM | The robbery interaction only (no shooting) | third-person | 10 s | any | ATM guide (long video + Short) |
| 10 | Fishing spot near Key Lento | Cast, catch, release | third-person | 12 s | any | fishing Short, activities |
| 11 | Backrooms entrance | Walk up to the entrance (don't show inside story beats) | third-person | 10 s | any | backrooms follow-ups |
| 12 | Silent Hill hotel | Exterior + entering the code 955214 | third-person, HUD on | 12 s | any | Silent Hill ES winner, easter-egg map |
| 13 | White fox / black panther spot | Slow camera pan to the animal | free camera | 8 s | any | legendary-animals series |
| 14 | Fast travel | Select a destination on the map, show the arrival | HUD on | 10 s | any | fast-travel EN + ES |
| 15 | Vice City landmarks | 5 s establishing drives: Little Cuba, Sahara Arena, Vice Beach, Port Gellhorn | car or drone-style | 5 s each | any | backgrounds for many Shorts + site |
| 16 | PS5 Pro vs PS5 (only if both consoles are at hand) | Same spot, same time of day, both consoles | static | 10 s each | PS5 + PS5 Pro | PS5 Pro buying Short + guide |

Priority: 1 > 2 > 7 > 8 > 3-6 > the rest. Clip 1 alone upgrades seven unpublished Shorts.
Not allowed in this folder: other creators' videos, downloaded clips, trailer rips, AI-generated "gameplay".

## One-session capture checklist (owner Nov 28; ~30-40 minutes, ranked by videos improved)
Before you start: radio OFF, music volume 0, HUD on, 1080p+; PS5 Create button -> "Save recent gameplay" (15-30 s)
right after each action, or start a recording and stop after it. Name files with the clip number.

1. At a safehouse: **#8** lie down, pick a wake-up time, show the clock jump (1 video).
2. Open the pause map: **#1** Style filters one by one (7 unpublished Shorts), then **#14** pick a fast-travel
   destination near Key Lento and arrive (1).
3. Key Lento: **#2** Flip Flop House door + shoe menu (1), **#10** cast/catch/release at the nearest fishing spot (1).
4. Use the map filter to drive to the nearest **#6** clothing store, **#3** mask shop, **#4** tattoo parlor and
   **#5** barber: exterior + menu, 10 s each (1 each, + Spanish versions).
5. Any ATM on the way: **#9** the interaction only, no shooting (1).
6. Port Gellhorn (Chapter 2+): **#7** drive a stolen car into Moses' garage, show the sale prompt (1), and a 5 s
   **#15** drive past the port.
7. Vice City: **#15** 5 s drives through Little Cuba, past Sahara Arena and along Vice Beach (backgrounds for many).
8. If there's time: **#12** Silent Hill hotel code, **#11** backrooms entrance (outside only), **#13** white fox /
   black panther spot.
Then drop everything into the Drive "Gameplay Drop Zone"; the studio pulls it, registers each clip in
rights/gameplay-clips.json and re-renders the unpublished Shorts it upgrades before their gate.

## Settings captures for the Spanish demonstration-first Shorts (owner Dec 6; ~5 minutes, one session)
Leads dec6-es-5..9 in content/learn/map-candidates.json. Record each as: the effect OFF, open the menu, the option, the
effect ON (that order lets us open the Short on the visible change). If possible set the console language to Español
(Latinoamérica) first so the Spanish menu labels are exact; say which console and which game version (1.003.000 or later).

| # | Setting | Action to record | Framing | Length | Reused by |
|---|---|---|---|---|---|
| 17 | Subtitles | Pause > Settings: subtitle size smallest > largest, then a phone call or free-roam dialogue (never a cutscene or story moment) | screen capture, HUD on | 15 s | dec6-es-5 (+ EN accessibility guide) |
| 18 | Minimap / blips | Whatever the real option is (blip size or minimap size), shown on the minimap before and after | HUD on | 12 s | dec6-es-6 |
| 19 | Auto Drive | Gameplay > Accessibility > Auto Drive (Restricted/Unrestricted), set a waypoint, show the car driving itself | chase cam, HUD on | 15 s | dec6-es-7 |
| 20 | High contrast / color | The contrast or color option, same street before and after | screen capture | 12 s | dec6-es-8 |
| 21 | GPS voice | Audio settings: GPS voice on/off, then a turn with the voice audible (radio off) | HUD on | 12 s | dec6-es-9 |

## Hardware photos for "proof demo" Shorts (owner Dec 7, "Post-deployment growth priorities" #3; OWNER-TODO #23)

Authentic hardware imagery = the owner's own phone photos of their own console (rights record `owner-hardware-photos`,
folder media/hardware/, never committed: the repo is public). Only with an M.2 SSD already at hand: nothing is bought
for a video ($0). Console off and unplugged; no serial-number sticker, receipt, face or room details in frame; vertical,
well lit. Steps are PlayStation's own (episodes/gta6-ps5-ssd-install.json, 12 quotes machine-verified Dec 7).

| # | File | What it shows | Card |
|---|---|---|---|
| 22a | ps5-spacer.jpg | Open expansion slot, spacer + screw visible | frame 1: WRONG/RIGHT "move this spacer first" |
| 22b | ps5-unplugged.jpg | Console off, cables out | step 1 |
| 22c | ps5-cover-off.jpg | Cover off, expansion slot cover + its screw | step 2 |
| 22d | ps5-spacer-moved.jpg | Spacer in the hole for the SSD's length | step 3 |
| 22e | ps5-ssd-in.jpg | SSD with heatsink tilted in / screwed down | step 4 |
| 22f | ps5-format-screen.jpg | TV with the formatting guide at first power-on (else Settings > Storage; that step is then re-sourced) | the result |

Tell the main chat the model group on the back sticker (CFI-1xxx or CFI-2xxx/7xxx): the cover steps differ, the spacer
step is in both.
