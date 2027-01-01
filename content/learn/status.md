# Vice Replay status (Fri Jan 1, 1:05 PM ET, `python -m studio.status`)

## Health
Last check (2027-01-01 18:05 UTC, `python -m studio.doctor`)
- 🔴 Booked ES short gta6-1010-murals-trigger (Sun 12:30 PM) isn't ready: not rendered. Render it now: python -m studio.pronounce_check episodes/gta6-1010-murals-trigger.json --whisper, then python -m studio.make_video episodes/gta6-1010-murals-trigger.json --short --es, then read its check frames
- 🟡 12 gate record(s) on a slot within 14 days that the Short doesn't hold in approved_queue.json (0 AUTO_APPROVED): gta6-mandys-house-where:en NEEDS_REVIEW 01-05 6:00 PM, gta6-peewees-billboards-where:en NEEDS_REVIEW 01-07 6:00 PM, gta6-domestobot-watch-where:en NEEDS_REVIEW 01-08 6:00 PM, gta6-old-goliath-tree-where:en NEEDS_REVIEW 01-09 6:00 PM (+8 more: python -m studio.approvals status); park each: python -m studio.reserve parking <slug> --lang en|es (prints the evaluate command), or book it
- 🟡 Growth audit STALE: EN growth audit 2026-12-30 02:44 UTC, 2.6 d old: STALE, not current (over 48 h; refresh with python -m studio.growth); ES growth audit 2026-12-30 02:44 UTC, 2.6 d old: STALE, not current (over 48 h; refresh with python -m studio.growth): python -m studio.growth (1:05 PM report) refreshes content/learn/growth-audit.json; until then outcomes/targets/oppscore read it as stale
- 🟡 Website: deal prices last checked Dec 20 (12 days ago): re-check DEALS in tools/site_guides.py
- 🟡 Website: patch headlines mention GTA 6 update 1.004 but the patch-notes guides say 1.003.001: verify the notes (2+ sources) and update both guides, the 'latest' lines in tools/site_guides.py and site/live.json
- 🟡 Description links: 2 link(s) in videos booked in the next 72 h are not on the live site: https://vicereplay.com/v/gta6-settings-change-first/ (gta6-settings-change-first EN 2027-01-03 7:30 PM, built, not pushed); https://vicereplay.com/v/gta6-which-console-has-it/ (gta6-which-console-has-it EN 2027-01-03 1:30 PM, built, not pushed): publish the site before Sat Jan 2 3:45 AM ET (the upload run) (python -m studio.release site; python -m studio.desclinks lists them) (10 booked item(s) NOT checked: pc-laptop-charger-games EN short, ps5-safe-mode-second-beep EN short, gta6-trunk-outfits-how EN short ...)
- 🟡 Disk: 4.2 GB free

## Ops worker (last 26 h, content/learn/ops-alerts.jsonl)
- Thu 11:26 AM es-director [worker]: Full check: ES reserves 8 eligible and How-To reserves EN 7 / ES 7 (at or above minimum; the quick count at session start showed lower). ES calendar booked ahea
- Thu 11:32 AM es-director calcheck [worker]: For the main chat: calcheck reports 4 EN bookings the gate will hold (marked trial but booked at 6 PM after the test week): gta6-white-fox-ponds-where Jan 28, g
- Thu 12:40 PM slot-check [worker]: gta6-ps5-crash-first-steps en (hhYi6G3Tp1U): verified public; comment posted; gta6-pc-remote-play es (PnMvpb46dnc): verified earlier; comment posted; snapshot 2
- Thu 1:15 PM daily-report [main]: 1:05 PM report (studio.dailyrun: 25 steps, 1 failed: expreadout crashed on the test week's per-Short slots; fixed with a test, reading saved). All published vid
- Thu 2:45 PM inventory [worker]: momentum: none built (winners incl. laptop password 10.7x have no unused READY follow-up). openslots: no empty slot in the window. Held: none to fix. Reserves E
- Thu 3:13 PM instagram-queue [main]: 3 Reels posted Dec 31 (1:06, 2:09 and 3:13 PM ET); nothing else due today, 3 queued for Jan 1. The background drain was stopped by its 2-hour limit while waitin
- Thu 4:10 PM slot-check [worker]: gta6-map-vs-red-dead-2 es (Ns1weMaesxE): verified public; comment posted; gta6-stolen-car-price-ladder en (mK-TslTeANg): verified earlier; comment posted; gta6-
- Thu 7:11 PM slot-check [worker]: gta6-red-balloon-elevator en (8KY1r84LaNs): verified public; comment posted; gta6-laptop-password-garage es (mnHAtLdtc2Q): verified earlier; comment posted; sna
- Thu 9:10 PM slot-check [worker]: ps4-controller-on-ps5 es (YTUtUgJBzpc): verified public; comment posted; ps4-controller-on-ps5 en (kfYIOVOZX1w): verified earlier; comment posted; snapshot 252 
- Fri 2:13 AM nightly-prep [worker]: patchwatch: only repeats of the relationship-timer reports (dataminer claims, nothing from Rockstar). PC STATUS and official watch QUIET. Facts re-checked for J
- Fri 2:42 AM upload-run [main]: Early run for Jan 2: EN alien base, EN + ES PS5 second beep, ES Satan, ES Infernus uploaded and scheduled; the two held for a 3-day-old fact check were re-check
- Fri 4:05 AM publish-run [worker]: verify --fix: no failures (1 Short held private on purpose). Jan 2: all 12 booked Shorts already uploaded, read back private with a publish time (scheduled, not
- Fri 8:10 AM slot-check [worker]: gta6-golf-where en (XLPvXajtCnI): verified public; comment posted; snapshot 253 videos; site: 13 pages up
- Fri 8:12 AM instagram-queue [main]: Reel posted: golf (8:05). Next: Infernus 10:05, containers 12:05.
- Fri 10:10 AM instagram-queue [main]: Reel posted: Infernus (10:05). Next: containers 12:05.
- Fri 10:10 AM slot-check [worker]: gta6-pegassi-infernus-where en (JE2RlZJzAlA): verified public; comment posted; gta6-years-until-gta7 es (PXASbW8Ex04): verified earlier; comment posted; snapsho
- Fri 11:26 AM es-director [worker]: ES calendar OK (the 4 bookings flagged Dec 31 no longer show), no empty slot in the window; ES reserves 8 eligible (minimum 7), ES How-To reserves 7; no unrepli
- Fri 12:40 PM slot-check [worker]: gta6-scoop-containers en (viqq-LhiK7E): verified public; comment posted; gta6-skip-time-sleep es (54U44FwHb3Q): verified earlier; comment posted; snapshot 257 v
- Main chat only, run it now: job affiliate-mail in docs/OPS-JOBS.md (Gmail is connected only in the main chat)
- Map v2: live since 2026-12-07T07:38-05:00

## YouTube
- ⏰ Fri 3:00 PM: Bigfoot, giant crab or slots in GTA 6? 🤔 #GTA6
- ⏰ Fri 6:00 PM: If GTA 7 takes as long as GTA 6 did 😭 #GTA6
- ⏰ Fri 9:00 PM: Laptop slow in games? Check the charger first 🔌
- ⏰ Sat 8:00 AM: GTA 6 where is the alien? Secret base + door code 👽 #GTA6 #S
- ⏰ Sat 10:00 AM: GTA 6 1010 murals: how to trigger it + garage code 🎨 #GTA6 #
- ⏰ Sat 12:00 PM: GTA 6 how to store outfits in your car trunk 👕 #GTA6
- ⏰ Sat 1:30 PM: New PS5? Do these 4 things before GTA 6 🎮 #GTA6
- ⏰ Sat 3:00 PM: GTA 6 psychic location: only at night 🔮 #GTA6
- ⏰ Sat 6:00 PM: GTA 6 free car, garage and gym gear 💸 #GTA6
- ⏰ Sat 7:30 PM: GTA 6 jiu-jitsu guy: the $1,000 bet 🥋 #GTA6
- ⏰ Sat 9:00 PM: Your PS5 has a hidden menu: wait for beep 2 🔧
- ⏰ Sun 8:00 AM: GTA 6 how to beat Satan + where to find him 🔥 #GTA6 #Shorts
- ⏰ Sun 10:00 AM: GTA 6 airport: steal a jet for a hidden trophy ✈️ #GTA6 #Sho
- 280 views: Can you use a PS4 controller on PS5? 🎮
- 32 views: GTA 6 golf courses: where to play ⛳ #GTA6 #Shorts
- 32 views: GTA 6 car registration: $0 to $100,000 💸 #GTA6
- 30 views: GTA 6 clown elevator: where it is 🎈 #GTA6
- 27 views: GTA 6 Pegassi Infernus location + garage code 🏎️ #GTA6 #Shor
- 1 views: GTA 6 how to open containers (SCOOP) + cars inside 🔓 #GTA6 #
- 🔥 TAKING OFF: GTA 6 laptop password + pink car garage 💻 #GTA6 #Shorts (823 views, 28/h vs 3/h median): make a follow-up (.claude/commands/momentum.md)
- Quota: ~7,278 units usable today (~48 uploads), resets 3 AM ET

## Vice Replay en Español
- 3 subscribers, 4955 views, 102 videos
- 30 views: Cómo correr en GTA 6 y poner los controles clásicos #GTA6
- 56 views: Dónde conseguir el equipo de buceo en GTA 6 🤿 #GTA6
- 208 views: Cómo conectar el control de PS5 a tu PC 🎮
- 17 views: ¿Cuánto dura un día en GTA 6? ⏰ #GTA6
- 45 views: Dónde encontrar el Bravado Banshee en GTA 6 🏎️ #GTA6
- 1 views: Cuánto cuesta registrar un carro robado en GTA 6: de $0 a $1
- 63 views: Cómo pasar tu SSD M.2 a otra PS5 sin borrar GTA 6 🔧
- 17 views: Dónde están las efigies de árbol en GTA 6 🌳 #GTA6
- 43 views: Modo rendimiento en PS5: actívalo una sola vez 🎮
- 3 views: Dónde está el elevador del globo rojo en GTA 6 🎈 #GTA6
- 62 views: Cómo jugar GTA 6 en PC con Xbox o PS5 (Guía No. 4)
- 5 views: Qué tan grande es el mapa de GTA 6 vs Red Dead 2 y GTA 5 🗺️ 
- 2 views: Cómo guardar dinero en el banco en GTA 6 #GTA6
- 7 views: Contraseña de la computadora en GTA 6: carro rosa gratis 💻 #
- 12 views: ¿Sirve el control de PS4 en la PS5? 🎮
- 1 views: Si GTA 7 tarda lo mismo que GTA 6 😭 #GTA6
- 0 views: Cómo pasar el tiempo en GTA 6: duerme en un refugio #GTA6
- ⏰ Fri 2:00 PM: Pie Grande, cangrejo gigante o tragamonedas: ¿cuál no está e
- ⏰ Fri 4:00 PM: ¿GTA 6 se cierra solo en PS5? Haz esto primero 🛠️
- ⏰ Fri 7:00 PM: Dónde está el alien en GTA 6: base y código 👽 #GTA6
- ⏰ Fri 9:00 PM: ¿Laptop lenta en los juegos? Revisa el cargador 🔌
- ⏰ Sat 10:00 AM: Reloj de arena en el mapa de GTA 6: haz esas misiones ya ⏳ #
- ⏰ Sat 12:30 PM: Dónde está el Pegassi Infernus en GTA 6 + código 🏎️ #GTA6
- ⏰ Sat 2:00 PM: Dónde está la vidente Rita en GTA 6 (solo atiende de noche) 
- ⏰ Sat 4:00 PM: Cómo desbloquear los huracanes en GTA 6 #GTA6
- ⏰ Sat 5:30 PM: ¿GTA 6 está en PC, Switch 2, PS4 o Xbox One? 🎮 #GTA6
- ⏰ Sat 7:00 PM: Dónde está Satanás en GTA 6 y cómo ganarle 🔥 #GTA6
- ⏰ Sat 8:00 PM: PS5 nueva: 4 cosas que hacer antes de jugar GTA 6 🎮 #GTA6
- ⏰ Sat 9:00 PM: El menú oculto de la PS5: espera el segundo pitido 🔧
- ⏰ Sun 10:00 AM: ¿Puedes comprar una casa en GTA 6? Verdadero o falso 🤔 #GTA6

## Instagram
- Posted today: 2
  - gta6-golf-where: https://www.instagram.com/reel/Dhp4GH2xS_n/
  - gta6-pegassi-infernus-where: https://www.instagram.com/reel/DhqFyDiNu5R/
- Next 01-01 12:05: gta6-scoop-containers
- Next 01-02 08:05: gta6-alien-base-where
- Next 01-02 10:05: gta6-1010-murals-trigger
- Next 01-02 12:05: gta6-trunk-outfits-how
- Next 01-03 08:05: gta6-satan-fight-where

## Website
- Website, last 7 complete days ET (Dec 25-Dec 31) ESTIMATE (Cloudflare sampled): 555 page views, 311 visits (arrivals from outside, not people)
- Previous 7 days (Dec 18-Dec 24): 378 page views, 331 visits; change +47% page views, -6% visits
- Without verified automated sweeps (Dec 19 21 (unidentified automated loader); Dec 20 95 (unidentified automated loader); Dec 21 73 (unidentified automated loader)): 555 vs 189 page views (+194%), 311 vs 142 visits (+119%); sweep sizes are estimates, small numbers
- Counter health: OK, 655 main-page views since Nov 29 5:55 PM ET
- Today (PARTIAL, through 1:04 PM ET): 29 page views, 24 visits
- Visits by source: Direct / none 370, Other 15, Google 7, DuckDuckGo 3, Facebook 2, Instagram 2, Bing 1 (sum 400)
- Top landing pages (visits): /guides/gta-6-map-leonida-places/ 34, / 20, /guides/gta-6-deals/ 16, /es/guias/mapa-gta-6/ 14, /guides/gta-6-character-customization/ 12, /guides/gta-6-clothing-stores/ 10
- Spanish pages: 56 page views; redirect clicks (/v/ + typed short paths): 18
- Tracker/map feature counts (page views where it was used, not people; live since Nov 29 evening): answer 1, filter 8, install 2, mark 6, next 1, standalone 3, uncompleted 3
- Not measurable: unique visitors unavailable; returning visitors unavailable; affiliate clicks unavailable here (Associates report only)
- Automated link checks: 68 of the 79 short-link and social page views look like platforms opening links the minute they appear (studio.webquality; likely, not certain), so they are not viewers
- Includes the owner's own visits and our browser checks (Cloudflare can't separate them)

## Learning
- Lessons: 122 (26 open/monitoring); 14 lessons repeated (L-walkthrough-blind-qa, L-deal-expiry-unverified, L-site-text-drift, L-snapshot-gap, L-named-vehicle-wrong-photo, L-unavailable-shown-as-zero, L-checked-after-render, L-silent-worker-outage, L-ig-drain-during-tests, L-test-live-data-now-window, L-topicscan-help-scans, L-absence-claims, L-ci-older-browser, L-spoken-line-left-behind); unenforced: none
- First-pass publishing: 169/215 (79%) approved items never hit a quality hold (quality holds: QA 14, the last passing test run is older than  4, English words on the Spanish Short's scr 4)
- Corrections after production: 74 claims cut after production (content/learn/cut-claims.json)

## Credits
- Everygen: UNVERIFIED. Last provider reading 2026-12-28T01:43:12Z (112.4 h ago); ledger spends since then 0 -> ESTIMATE 465 (read get_credit_balance and record it)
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
  - 10,197 views: LACY found a shoe store in GTA 6 👟😭 #LACY #GTA6 #Shorts
  - 1,009 views: LACY tried to lose the cops in a drive-thru 🍔😭 #LACY #G
  - 8 views: LACY vs a GTA 6 shark 🦈😳 #LACY #GTA6 #shortsyoutube
  - 2 views: LACY got tackled mid-robbery in GTA 6 😳😭 #LACY #GTA6 #S
  - 7 views: Lacy can't steal cars in GTA 6 😭🔑 #LACY #GTA6 #Shorts
## Owner actions (Studio-only, 178 pending: python -m studio.owner_actions)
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

