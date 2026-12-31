# Vice Replay status (Thu Dec 31, 1:31 PM ET, `python -m studio.status`)

## Health
Last check (2026-12-31 18:08 UTC, `python -m studio.doctor`)
- 🟡 13 gate record(s) on a slot within 14 days that the Short doesn't hold in approved_queue.json (0 AUTO_APPROVED): gta6-1010-murals-trigger:en NEEDS_REVIEW 01-02 6:00 PM, gta6-airport-jet-trophy:en NEEDS_REVIEW 01-03 6:00 PM, gta6-mandys-house-where:en NEEDS_REVIEW 01-05 6:00 PM, gta6-peewees-billboards-where:en NEEDS_REVIEW 01-07 6:00 PM (+9 more: python -m studio.approvals status); park each: python -m studio.reserve parking <slug> --lang en|es (prints the evaluate command), or book it
- 🟡 3 Reels are overdue in reels_queue.json: run studio.instagram_upload --queue
- 🟡 Website: deal prices last checked Dec 20 (11 days ago): re-check DEALS in tools/site_guides.py
- 🟡 Website: patch headlines mention GTA 6 update 1.004 but the patch-notes guides say 1.003.001: verify the notes (2+ sources) and update both guides, the 'latest' lines in tools/site_guides.py and site/live.json
- 🟡 Website: live updates page: newest line is from Dec 29, 5 AM ET (2 days ago): add today's news to site/live.json

## Ops worker (last 26 h, content/learn/ops-alerts.jsonl)
- Wed 12:40 PM slot-check [worker]: gta6-hurricane-unlock en (QhyNCfIb63M): verified public; comment posted; gta6-bravado-banshee-where es (Iwyd6Dnjn-w): verified earlier; comment posted; snapshot
- Wed 1:13 PM daily-report [main]: 1:05 PM report (studio.dailyrun: 24 steps, 0 failed): all published videos public; affiliate, site and calendar checks clean; no affiliate mail. Fixed: webstats
- Wed 2:29 PM instagram-queue [main]: 2 Reels posted: Red Hulk (DhlQoeDMOw3) and hurricane unlock (DhlXt80t3aL); 4 queued, next 6:05 PM ET
- Wed 2:41 PM inventory [worker]: momentum: none built (winners have no unused READY follow-up). openslots: no empty slot in the window. Held: none to fix. Reserves EN 7 / ES 8, How-To 7/7 (at o
- Wed 4:10 PM slot-check [worker]: gta6-stolen-car-price-ladder es (muJ8rxeMRzY): verified public; comment posted; gta6-day-length-real-life en (NtYAYgaEJQE): verified earlier; comment posted; gt
- Wed 6:25 PM instagram-queue [main]: 1 Reel posted (evening, Dhl0379iHYD); 6 queued, next Dec 31 8:05 AM ET
- Wed 7:10 PM slot-check [worker]: gta6-ps5-clips-to-phone en (qJEme9W6Wcw): verified public; comment posted; gta6-tree-effigies-where es (LEqGDSV2rAw): verified earlier; comment posted; snapshot
- Wed 9:10 PM slot-check [worker]: ps5-performance-mode-default en (3ALuk59Q8DU): verified public; comment posted; ps5-performance-mode-default es (vuQtyNFJN3U): verified earlier; comment posted;
- Thu 2:14 AM nightly-prep [worker]: patchwatch: LEAD for main chat now widely reported (IGN, TheGamer, Forbes, KeenGamer: dataminer and player claims, nothing from Rockstar) that a recent patch ma
- Thu 4:05 AM publish-run [worker]: verify --fix: no failures (1 Short held private on purpose). Jan 1: all 12 booked Shorts read back private with a publish time (scheduled, not yet published); t
- Thu 8:10 AM slot-check [worker]: gta6-laptop-password-garage en (uMX56lT5TKo): verified public; comment posted; snapshot 241 videos; site: 13 pages up
- Thu 10:11 AM slot-check [worker]: gta6-sell-watches en (c3FR2I2akek): verified public; comment posted; gta6-red-balloon-elevator es (jEQ2CtZDgqw): verified earlier; comment posted; snapshot 243 
- Thu 11:26 AM es-director [worker]: Full check: ES reserves 8 eligible and How-To reserves EN 7 / ES 7 (at or above minimum; the quick count at session start showed lower). ES calendar booked ahea
- Thu 11:32 AM es-director calcheck [worker]: For the main chat: calcheck reports 4 EN bookings the gate will hold (marked trial but booked at 6 PM after the test week): gta6-white-fox-ponds-where Jan 28, g
- Thu 12:40 PM slot-check [worker]: gta6-ps5-crash-first-steps en (hhYi6G3Tp1U): verified public; comment posted; gta6-pc-remote-play es (PnMvpb46dnc): verified earlier; comment posted; snapshot 2
- Thu 1:15 PM daily-report [main]: 1:05 PM report (studio.dailyrun: 25 steps, 1 failed: expreadout crashed on the test week's per-Short slots; fixed with a test, reading saved). All published vid
- Main chat only, run it now: job affiliate-mail in docs/OPS-JOBS.md (Gmail is connected only in the main chat)
- Map v2: live since 2026-12-07T07:38-05:00

## YouTube
- ⏰ Thu 3:00 PM: GTA 6 car registration: $0 to $100,000 💸 #GTA6
- ⏰ Thu 6:00 PM: GTA 6 clown elevator: where it is 🎈 #GTA6
- ⏰ Thu 9:00 PM: Can you use a PS4 controller on PS5? 🎮
- ⏰ Fri 8:00 AM: GTA 6 golf courses: where to play ⛳ #GTA6 #Shorts
- ⏰ Fri 10:00 AM: GTA 6 Pegassi Infernus location + garage code 🏎️ #GTA6 #Shor
- ⏰ Fri 12:00 PM: GTA 6 how to open containers (SCOOP) + cars inside 🔓 #GTA6 #
- ⏰ Fri 3:00 PM: Bigfoot, giant crab or slots in GTA 6? 🤔 #GTA6
- ⏰ Fri 6:00 PM: If GTA 7 takes as long as GTA 6 did 😭 #GTA6
- ⏰ Fri 9:00 PM: Laptop slow in games? Check the charger first 🔌
- 764 views: GTA 6 laptop password + pink car garage 💻 #GTA6 #Shorts
- 100 views: PS5 performance mode: set it once like this 🎮
- 36 views: How to get GTA 6 clips from PS5 to your phone 📱
- 18 views: How long is a day in GTA 6? ⏰ #GTA6
- 17 views: GTA 6 how to sell watches (you can't) ⌚ #GTA6 #Shorts
- 11 views: GTA 6 keeps crashing on PS5? Do this first 🛠️
- 🔥 TAKING OFF: GTA 6 laptop password + pink car garage 💻 #GTA6 #Shorts (764 views, 138/h vs 6/h median): make a follow-up (.claude/commands/momentum.md)
- 🔥 TAKING OFF: How to connect a PS5 controller to your PC 🎮 (1,042 views, 26/h vs 6/h median): make a follow-up (.claude/commands/momentum.md)
- 🧊 NOT TAKING OFF: GTA 6 Ghost Lady: Drive Here Alone at 1 AM (0 views after 7 h): swiped past; check its first 2 seconds
- Quota: ~7,823 units usable today (~52 uploads), resets 3 AM ET

## Vice Replay en Español
- 3 subscribers, 4589 views, 96 videos
- 23 views: Dónde encontrar un helicóptero al principio de GTA 6 #GTA6
- 434 views: Cómo pasar GTA 6 a otra PS5 con tu partida (Guía No. 2)
- 8 views: Dónde encontrar un avión de combate en GTA 6 #GTA6
- 188 views: Cómo poner tu monitor a 144 Hz en Windows 🖥️
- 24 views: Dónde está el oso negro en GTA 6 #GTA6
- 29 views: Cómo canjear el código de GTA 6 en PS5 (Guía No. 3)
- 5 views: Dónde están los carros de la Ultimate Edition en GTA 6 #GTA6
- 37 views: No desconectes tu PS5 si ves esta luz ⚠️
- 38 views: Dónde está Moses en GTA 6 (Sultan gratis) 🚗 #GTA6
- 28 views: Cómo correr en GTA 6 y poner los controles clásicos #GTA6
- 40 views: Dónde conseguir el equipo de buceo en GTA 6 🤿 #GTA6
- 178 views: Cómo conectar el control de PS5 a tu PC 🎮
- 11 views: ¿Cuánto dura un día en GTA 6? ⏰ #GTA6
- 30 views: Dónde encontrar el Bravado Banshee en GTA 6 🏎️ #GTA6
- 1 views: Cuánto cuesta registrar un carro robado en GTA 6: de $0 a $1
- 43 views: Cómo pasar tu SSD M.2 a otra PS5 sin borrar GTA 6 🔧
- 7 views: Dónde están las efigies de árbol en GTA 6 🌳 #GTA6
- 13 views: Modo rendimiento en PS5: actívalo una sola vez 🎮
- 2 views: Dónde está el elevador del globo rojo en GTA 6 🎈 #GTA6
- 4 views: Cómo jugar GTA 6 en PC con Xbox o PS5 (Guía No. 4)
- ⏰ Thu 2:00 PM: Qué tan grande es el mapa de GTA 6 vs Red Dead 2 y GTA 5 🗺️ 
- ⏰ Thu 4:00 PM: Cómo guardar dinero en el banco en GTA 6 #GTA6
- ⏰ Thu 7:00 PM: Contraseña de la computadora en GTA 6: carro rosa gratis 💻 #
- ⏰ Thu 9:00 PM: ¿Sirve el control de PS4 en la PS5? 🎮
- ⏰ Fri 10:00 AM: Si GTA 7 tarda lo mismo que GTA 6 😭 #GTA6
- ⏰ Fri 12:30 PM: Cómo pasar el tiempo en GTA 6: duerme en un refugio #GTA6
- ⏰ Fri 2:00 PM: Pie Grande, cangrejo gigante o tragamonedas: ¿cuál no está e
- ⏰ Fri 4:00 PM: ¿GTA 6 se cierra solo en PS5? Haz esto primero 🛠️
- ⏰ Fri 7:00 PM: Dónde está el alien en GTA 6: base y código 👽 #GTA6
- ⏰ Fri 9:00 PM: ¿Laptop lenta en los juegos? Revisa el cargador 🔌

## Instagram
- Posted today: 1
  - gta6-laptop-password-garage: https://www.instagram.com/reel/Dhn1eO0SAA8/
- Next 12-31 10:05: gta6-sell-watches
- Next 12-31 12:05: gta6-ps5-crash-first-steps
- Next 01-01 08:05: gta6-golf-where
- Next 01-01 10:05: gta6-pegassi-infernus-where
- Next 01-01 12:05: gta6-scoop-containers

## Website
- Website, last 7 complete days ET (Dec 24-Dec 30) ESTIMATE (Cloudflare sampled): 515 page views, 288 visits (arrivals from outside, not people)
- Previous 7 days (Dec 17-Dec 23): 354 page views, 305 visits; change +45% page views, -6% visits
- Without verified automated sweeps (Dec 19 21 (unidentified automated loader); Dec 20 95 (unidentified automated loader); Dec 21 73 (unidentified automated loader)): 515 vs 165 page views (+212%), 288 vs 116 visits (+148%); sweep sizes are estimates, small numbers
- Counter health: OK, 636 main-page views since Nov 29 5:55 PM ET
- Today (PARTIAL, through 1:31 PM ET): 51 page views, 33 visits
- Visits by source: Direct / none 344, Other 16, Google 9, Bing 2, DuckDuckGo 2, Facebook 2, Instagram 2 (sum 377)
- Top landing pages (visits): /guides/gta-6-map-leonida-places/ 34, /guides/gta-6-deals/ 19, /es/guias/mapa-gta-6/ 16, / 16, /guides/gta-6-launch-live/ 14, /guides/gta-6-clothing-stores/ 13
- Spanish pages: 48 page views; redirect clicks (/v/ + typed short paths): 17
- Tracker/map feature counts (page views where it was used, not people; live since Nov 29 evening): answer 1, filter 8, install 2, mark 5, standalone 2, uncompleted 3
- Not measurable: unique visitors unavailable; returning visitors unavailable; affiliate clicks unavailable here (Associates report only)
- Automated link checks: 58 of the 69 short-link and social page views look like platforms opening links the minute they appear (studio.webquality; likely, not certain), so they are not viewers
- Includes the owner's own visits and our browser checks (Cloudflare can't separate them)

## Learning
- Lessons: 119 (25 open/monitoring); 14 lessons repeated (L-walkthrough-blind-qa, L-deal-expiry-unverified, L-site-text-drift, L-snapshot-gap, L-named-vehicle-wrong-photo, L-unavailable-shown-as-zero, L-checked-after-render, L-silent-worker-outage, L-ig-drain-during-tests, L-test-live-data-now-window, L-topicscan-help-scans, L-absence-claims, L-ci-older-browser, L-spoken-line-left-behind); unenforced: none
- First-pass publishing: 146/193 (76%) approved items never hit a quality hold (quality holds: QA 14, the last passing test run is older than  4, English words on the Spanish Short's scr 4)
- Corrections after production: 74 claims cut after production (content/learn/cut-claims.json)

## Credits
- Everygen: UNVERIFIED. Last provider reading 2026-12-28T01:43:12Z (88.8 h ago); ledger spends since then 0 -> ESTIMATE 465 (read get_credit_balance and record it)
- Shared ledger (all projects): today 0, this month 0 credits; 6 paid requests logged
- per episode: wia:character-refs-motion 10, wia:mantis-shrimp-ref-and-motion 6, gta6-shoe-store-where 4, gta6-giant-crab 4, gta6-bad-bunny-radio-es 2
- by project (ledger): vice-replay 10, what-if-arena 18
- released/failed setup:ledger-check (setup only, nothing spent)
- released/failed setup:spanish-check (test only)
- reconcile 2026-12-02T18:22 -> 2026-12-08T20:17: balance -0, ledger 0: matches the ledger
- reconcile 2026-12-08T20:17 -> 2026-12-28T01:43: balance --409, ledger 0: balance went UP (top-up or monthly plan credits)
- provider-history audit (2026-11-19 -> 2026-11-30): chain CLOSES at the verified reading; 933 purchased credits: what-if-arena 700, vice-replay 196, clipcircuit (inferred) 37; plan 500: vice-replay 277, what-if-arena 89, what-if-arena (probable, unverified) 97, unidentified 37; failed generations 0
- attributed vice-replay: experiment 266, production 207 (total 473)
- attributed what-if-arena: experiment 186, production 688, development 12 (total 886)
- attributed clipcircuit: production 37 (total 37)
- attributed unidentified: unknown 37 (total 37)
- per published video: What If Arena 63.5 (11 public videos), Vice Replay Spanish voice 7.5 (4 public Shorts)

## Campaigns
- KreekCraft GTA 6 Clipping (ClipLaunch): joined (owner joined on Content Rewards and shared the rules in chat, 
- $12,500 LACY GTA VI Marathon Pool Campaign (Reach): joined (owner screenshot in chat, Nov 19 7:09 AM)
- Tomo GTA VI Clipping (Clipping Nation): paused (Nov 19: owner agreed to skip; $235 of $1,000 left with 36 clip
  - 1,865 views: LACY tried to pet a GTA 6 alligator 🐊😭 #LACY #GTA6 #Sho
  - 10,193 views: LACY found a shoe store in GTA 6 👟😭 #LACY #GTA6 #Shorts
  - 1,009 views: LACY tried to lose the cops in a drive-thru 🍔😭 #LACY #G
  - 8 views: LACY vs a GTA 6 shark 🦈😳 #LACY #GTA6 #shortsyoutube
  - 2 views: LACY got tackled mid-robbery in GTA 6 😳😭 #LACY #GTA6 #S
  - 7 views: Lacy can't steal cars in GTA 6 😭🔑 #LACY #GTA6 #Shorts
## Owner actions (Studio-only, 166 pending: python -m studio.owner_actions)
- [P1] Vice Replay (@ViceReplayTV-q8s): Set the English tracker promo Short's Related video to the tracker tutorial -> https://studio.youtube.com/video/nfn91uxsX2k/edit (Details > Related video > pick 'How to Track Your GTA 6 Progress' (i8oDacRQUK8) > Save) [related:nfn91uxsX2k]
- [P1] Vice Replay (@ViceReplayTV-q8s): Set the Related video on 6 shop Shorts to the new shops guide (after 7:00 AM ET Wed Dec 9) -> https://studio.youtube.com/video/CGAd-LB82d4/edit (Do this after 7:00 AM ET Wed Dec 9, when the guide is public (a scheduled video doesn't show in the picker). For each link: Details > Related video > pick 'GTA 6 Shoe Store, Clothes and Masks: Where to Buy Them' (bE_jtmXjhaY) > Save. 1) shoe store https://studio.youtube.com/video/CGAd-LB82d4/edit 2) clothing https://studio.youtube.com/video/kKtexV69F-Q/edit 3) mask https://studio.youtube.com/video/YlVyesTxTZg/edit 4) barber https://studio.youtube.com/video/WvHbn0jE1Ms/edit 5) tattoo https://studio.youtube.com/video/3BaP7cJUbNI/edit 6) sell jewelry https://studio.youtube.com/video/tvpqPOgIyJY/edit. Then reply 'related done' so the 24 h/72 h/7 d readout counts the guide's Shorts traffic from that time.) [related:shops-guide-6]
- [P1] Vice Replay (@ViceReplayTV-q8s): Set the Related video on 6 car Shorts to the vehicles guide (after 7:00 AM ET Tue Dec 15) -> https://studio.youtube.com/video/ICl4UfUd3eg/edit (After the guide 'GTA 6 Advanced Tracker: How to Keep, Register and Sell Cars' (8r0zwaZrGd4) is public (7:00 AM ET Dec 15), signed in as Vice Replay, open each Short: https://studio.youtube.com/video/ICl4UfUd3eg/edit , https://studio.youtube.com/video/3ZnShxwD4vQ/edit , https://studio.youtube.com/video/EhUFepOB3EA/edit , https://studio.youtube.com/video/ChmiOLulOvo/edit , https://studio.youtube.com/video/6j7fonCRcvc/edit , https://studio.youtube.com/video/8oPQBaq1BQQ/edit -> Details -> Related video -> pick the vehicles guide (8r0zwaZrGd4) -> Save. Reply 'done: 25'.) [related:vehicles-guide-6]
- [P1] Vice Replay en Español: Set the Spanish tracker promo Short's Related video to the Spanish tutorial -> https://studio.youtube.com/video/hW1sv8E97RU/edit (Detalles > Video relacionado > 'Cómo llevar el control de tu progreso en GTA 6' (dsulSfhR5TY) > Guardar) [related:hW1sv8E97RU]
- [P1] Vice Replay en Español: Verify the channel (phone) to unlock custom thumbnails and intermediate features -> https://www.youtube.com/verify (sign in as this channel, verify with a phone number; the system then re-tries its blocked thumbnails by itself) [verify:es]
- [P2] Vice Replay (English): Pin the trivia correction comment -> https://studio.youtube.com/video/kSufP4pt08I/comments (Open the link → find our comment starting '📌 Correction: this video says Mile Zero Air Station…' → ⋮ → Pin. It carries the Dec 1 correction (Mile Zero is west of Key Lento; guides count 17 shoe stores).) [pin:kSufP4pt08I]
- [P2] Vice Replay (@ViceReplayTV-q8s): Pin our comment on 0Dh7v9U0heo -> https://studio.youtube.com/video/0Dh7v9U0heo/comments (open the link (signed in as this channel), find our comment ("Found it? Reply ✅ — or 😭 if you're still"...), ⋮ > Pin) [pin:0Dh7v9U0heo]
- [P2] Vice Replay (@ViceReplayTV-q8s): Pin our comment on 0UYk7ixcHVw -> https://studio.youtube.com/video/0UYk7ixcHVw/comments (open the link (signed in as this channel), find our comment ('Found Red Hulk? Reply ✅ — or 😭 👇'...), ⋮ > Pin) [pin:0UYk7ixcHVw]
## Channel capabilities (python -m studio.ytcaps)
- en Vice Replay: verified True (api: longUploadsStatus=allowed); custom thumbnails True (observed: thumbnails.set SUCCESS on 2026-11-30 (i8oDacRQUK8)); manual-only: related video, pinning, Test & Compare
- es Vice Replay en Español: verified False (api: longUploadsStatus=eligible); custom thumbnails False (observed: thumbnails.set BLOCKED on 2026-11-30 (dsulSfhR5TY)); manual-only: related video, pinning, Test & Compare

