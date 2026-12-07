# Vice Replay status (Mon Dec 7, 8:44 AM ET, `python -m studio.status`)

## Health
Last check (2026-12-06 11:55 UTC, `python -m studio.doctor`)
- 🟡 No map Short booked on 2026-12-06 (owner Nov 25: at least one map video a day): move one in from a day with two or more, or make a new "where is X" Short
- 🟡 3 Reels are overdue in reels_queue.json: run studio.instagram_upload --queue
- 🟡 Website: deal prices last checked Nov 30 (6 days ago): re-check DEALS in tools/site_guides.py
- 🟡 Website: live updates page: newest line is from Nov 30, 3 PM ET (6 days ago): add today's news to site/live.json

## Ops worker (last 26 h, content/learn/ops-alerts.jsonl)
- ⚠️ OWNER Sun 8:35 AM impl002-package1 [main]: Map-series placeholder regression fixed + released 3499e0da (military-base-jets #14, booked #15-#28, doctor green; lesson L-mapseries-placeholder-retroactive). 
- ⚠️ OWNER Mon 7:14 AM map-v2: Dec 7 map release ROLLED_BACK: /usr/local/bin/python -m studio.release studio: STOPPED at 'tests': nothing was pushed. | restored, today's map is live
- Sun 8:12 AM wakeup yqlYG-kIQgI gta6-ps5-ssd-wrong-buy [worker]: EN 8 AM holiday Short (PS5 SSD) verified public on YouTube; comment posted (no --ig).
- Sun 8:53 AM project-isolation [main]: SAFEGUARD SUCCESS: a What If Arena deploy instruction (deploy-scope-907c753: exclude 19 test files, send package hash to maintenance, keep publisher paused) arr
- Sun 10:30 AM es-director [worker]: Check only (conservation default): no free ES slot in the next 14 days (Dec 13 12:30 PM already refilled); ES Dec 6-8 slots filled and uploaded/gated. Reserve h
- Sun 11:40 AM map-v2-precheck [worker]: PRECHECK READY for Dec 7: all checks PASS (regression, map tests 78 passed, staging builds EN+ES, site check, saved progress 3/3, mobile 12 checks, axe-core, sc
- Sun 12:42 PM wakeup KHXBfzGIfb8 gta6-ps5-pro-worth-it-buy es [worker]: ES 12:30 PM Short verified public on YouTube; comment posted (no --ig).
- Sun 1:40 PM impl002.1 [main]: Impl 002.1: map v2 precheck READY (authority = owner Dec 1 words; Monday 7:37 AM activation stands); map-size claims read directly (VGC, PC Gamer, Dexerto), no 
- Sun 2:50 PM inventory [worker]: policy item 3-lugares-secretos-es (ES Dec 9 7PM, fix_by Dec 7) REPLACED by general ES reserve gta6-fuerza-gimnasios-es via studio.reserve place (NEEDS_REVIEW on
- Sun 2:55 PM tracker-promo 7d EN (final) [worker]: EN 7d final: YouTube Short gta6-tracker-promo 157 views (API viewCount 162, engagedViews 41, avg view 10 s = 57.8% viewed, 1 like, 1 comment, 0 subs); website l
- Sun 2:58 PM companion-1 [main]: Companion increment 1 (installable app: EN/ES manifests, icons, offline copies, update prompt, app bar; counts install/standalone) PREPARED, not applied: docs/p
- Sun 3:08 PM companion-2 [main]: Companion increment 2 (search answers questions from our own published quick answers, EN 151 / ES 116; count 'answer') PREPARED, not applied: docs/proposals/com
- Sun 4:02 PM instagram-queue [main]: IG 4 PM 'GTA 6 at the Game Awards: our odds' carousel skipped: its last slide points to gta6-game-awards-explained, which is on the long-form hold (not uploaded
- Sun 4:04 PM tracker-promo 7d TikTok [main]: TikTok tracker-promo 7 d (read at 170 h, Windsor main connector, read-only): EN 134 views, avg watch 2.18 s, fully watched 0.66%, 0 new followers; ES 23 views, 
- Sun 6:12 PM wakeup 7XLSoKyp8vE gta6-thrax-location [worker]: EN 6 PM Short verified public on YouTube; comment posted (no --ig).
- Sun 7:12 PM wakeup g62Ny_RGMD4 gta6-meditar-lugares-es es [worker]: ES 7 PM Short verified public on YouTube; comment posted (no --ig).
- Sun 8:04 PM eod-directive-dec6 [main]: Owner end-of-day directive recorded (decision eod-directive-dec6, decisions v30). Scheduled tasks updated, none added: 1:05 PM report now carries the 7 directiv
- Mon 2:50 AM nightly-prep [worker]: Patchwatch: Nov 30 patch write-ups only (already covered) = quiet. Dec 8 slots: red-dead-easter-eggs EN 8AM HELD by gate (Chapter 2 claim reported, one hat quot
- Mon 3:05 AM tracker-promo 7d ES (final) [worker]: ES 7d final: YouTube Short gta6-tracker-promo-es 6 views (engagedViews 3, avg view 14 s = 71.6% viewed, 0 likes, 1 comment, 0 subs); website link tracker-yt-es 
- Mon 4:10 AM publish-run [worker]: verify: nothing to fix (held tattoo y5GdfhrwDvM stays private by design). Uploaded+scheduled (scheduled, NOT published): EN focus-how-to-raise Dec 8 8AM (LO_CoE
- Mon 7:38 AM map-v2: Dec 7 map release ACTIVATED: live on EN + ES (4 category pages)
- Mon 7:40 AM map-v2-live: Map v2 live read-back PASS (separate from the release): studio.sitecheck --live 0 problems / 26 warnings (title lengths, /e/ meta, 4 new category pages weakly l
- Mon 7:50 AM buying-pages-live: PASS: buying-pages release live (studio dae1076, site 66a84d9). Live read-back: EN + ES PS5 Pro guides 200 with the verdict box; homepage PS5 Pro link present; 
- Mon 7:56 AM editorial-live: PASS: editorial release live (studio a7c0065, site 5f9dc6a). Gates: Map v2 + buying-pages read-backs PASS; patchwatch nothing newer than 1.003; VICE 1.178/2.34 
- Mon 8:02 AM corrections-live: PASS: corrections release live (studio 5f01d86, site 37d6d39), separate from buying-pages and editorial. Live: money guides EN/ES without 'Veteran Hunted' / 'Br
- Mon 8:09 AM companion-1-live: PASS: Companion 1 live (studio bed5eca, site fa5c403). Live read-back: /site.webmanifest 200 lang en, /es/site.webmanifest 200 lang es; /sw.js 200 with V=c9d0e0
- Mon 8:16 AM companion-2-live: PASS: Companion 2 live (studio 4dd46ed, site 9bd383b; full suite 844 passed), separate release after companion-1-live. Live: /js/search-en.json 153 answers from
- Main chat only, run it now: job affiliate-mail in docs/OPS-JOBS.md (Gmail is connected only in the main chat)
- Map v2: live since 2026-12-07T07:38-05:00

## YouTube
- ⏰ Mon 6:00 PM: GTA 6 military base: where the fighter jets are ✈️ #GTA6 #Sh
- ⏰ Tue 8:00 AM: GTA 6 Focus: how to raise it #GTA6 #Shorts
- ⏰ Tue 6:00 PM: GTA 6 ATM robbery: steal the whole ATM 🏧 #GTA6 #Shorts
- 65 views: GTA 6 Thrax location: 2 real ways #GTA6 #Shorts
- 30 views: GTA 6 interactive map: every spot, free 🗺️ #GTA6 #Shorts
- 🔥 TAKING OFF: Don't buy the wrong SSD for PS5 #GTA6 #Shorts (889 views, 36/h vs 4/h median): make a follow-up (.claude/commands/momentum.md)
- Quota: ~19,133 units usable today (~127 uploads), resets 3 AM ET

## Vice Replay en Español
- 0 subscribers, 813 views, 33 videos
- 2 views: GTA 6: Vice City es solo TIER B según la crítica 😳 #GTA6 #Sh
- 20 views: En el MIAMI de GTA 6 el DJ es Bad Bunny 🐰 #GTA6 #Shorts
- 1 views: Jugaba GTA 6 para CERO personas... hasta que llegó Ibai 😭 #G
- 0 views: IlloJuan le GANÓ a Rubius en GTA 6 😳 #GTA6 #Shorts
- 12 views: GTA 6: cuánto CUESTA en cada país 💸 #GTA6 #Shorts
- 1 views: GTA 6 esconde a las TORTUGAS NINJA: aquí están 🐢 #GTA6 #Shor
- 14 views: GTA 6: el SECRETO de Silent Hill (clave 955214) 😱 #GTA6 #Sho
- 97 views: GTA 6: los BACKROOMS existen y así se entra 😨 #GTA6 #Shorts
- 23 views: GTA 6, ¿qué BOLÁ asere? Esto es pura Cuba 🇨🇺 #GTA6 #Shorts
- 310 views: GTA 6: dónde comprar ROPA 👕 #GTA6 #Shorts
- 6 views: Cómo llevar tu progreso de GTA 6 gratis (sin registrarte)
- 2 views: Cómo llevar el control de tu progreso en GTA 6 | Mapa intera
- 33 views: Lugares reales de Miami en GTA 6 #GTA6
- 38 views: GTA 6: dónde comprar tu PRIMERA máscara 🎭 #GTA6 #Shorts
- 67 views: GTA 6 tienda de ZAPATOS: dónde está 👟 #GTA6 #Shorts
- 9 views: Mapa oficial de GTA 6: descárgalo gratis #GTA6
- 1 views: GTA 6: tu LISTA de lugares encontrados ✅ #GTA6 #Shorts
- 13 views: ¿Se puede jugar GTA 6 en PS4 o Xbox One? #GTA6
- 52 views: GTA 6 para celular: la única forma real 📱 #GTA6
- 0 views: Cómo quedarte un carro robado en GTA 6 #GTA6
- 56 views: GTA 6: ¿está HIALEAH en el mapa? 🇨🇺 #GTA6 #Shorts
- 13 views: No compres el SSD equivocado para PS5 #GTA6
- 52 views: Dónde encontrar el ovni en GTA 6 #GTA6
- 24 views: ¿Vale la pena la PS5 Pro para GTA 6? #GTA6
- 38 views: Lugares para meditar en GTA 6 (y para qué sirve) #GTA6
- ⏰ Mon 12:30 PM: Dónde cortarte el pelo en GTA 6 💈 #GTA6
- ⏰ Mon 7:00 PM: GTA 6: no puedes comprar carros, haz esto 🚗 #GTA6
- ⏰ Tue 12:30 PM: GTA 6: el MAPA interactivo con todos los lugares 🗺️ #GTA6 #S
- ⏰ Tue 7:00 PM: Dónde está el dinero del loro en GTA 6 #GTA6

## Instagram
- Posted today: 0
- Next 12-05 13:00: holiday-gift-mistakes
- Next 12-05 18:05: gta6-ufo-where
- Next 12-06 08:05: gta6-ps5-ssd-wrong-buy
- Next 12-06 18:05: gta6-thrax-location
- Next 12-07 08:05: gta6-interactive-map-howto

## Website
- Website, last 7 complete days ET (Nov 30-Dec 6) ESTIMATE (Cloudflare sampled): 422 page views, 278 visits (arrivals from outside, not people)
- Previous 7 days (Nov 23-Nov 29): 220 page views, 141 visits; change +92% page views, +97% visits
- Counter health: OK, 152 main-page views since Nov 29 5:55 PM ET
- Today (PARTIAL, through 8:44 AM ET): 18 page views, 12 visits
- Visits by source: Direct / none 237, Google 14, Instagram 11, Facebook 8, DuckDuckGo 5, Other 2, YouTube 1 (sum 278)
- Top landing pages (visits): / 31, /guides/gta-6-gift-guide/ 22, /guides/gta-6-vs-gta-5/ 21, /es/guias/robar-cajeros-gta-6/ 21, /v/ig/ 20, /guides/gta-6-jewelry/ 13
- Spanish pages: 82 page views; redirect clicks (/v/ + typed short paths): 21
- Tracker/map feature counts (page views where it was used, not people; live since Nov 29 evening): filter 2, mark 1, reset 1
- Not measurable: unique visitors unavailable; returning visitors unavailable; affiliate clicks unavailable here (Associates report only)
- Automated link checks: 68 of the 97 short-link and social page views look like platforms opening links the minute they appear (studio.webquality; likely, not certain), so they are not viewers
- Includes the owner's own visits and our browser checks (Cloudflare can't separate them)

## Learning
- Lessons: 51 (13 open/monitoring); 3 lessons repeated (L-walkthrough-blind-qa, L-deal-expiry-unverified, L-site-text-drift); unenforced: none
- First-pass publishing: 26/47 (55%) approved items never hit a quality hold (quality holds: QA 6, English words on the Spanish Short's scr 3, title doesn't start with GTA 6 2)
- Corrections after production: 47 claims cut after production (content/learn/cut-claims.json)

## Credits
- Everygen: UNVERIFIED. Last provider reading 2026-12-02T18:22:54Z (115.4 h ago); ledger spends since then 0 -> ESTIMATE 56 (read get_credit_balance and record it)
- Shared ledger (all projects): today 0, this month 0 credits; 6 paid requests logged
- per episode: wia:character-refs-motion 10, wia:mantis-shrimp-ref-and-motion 6, gta6-shoe-store-where 4, gta6-giant-crab 4, gta6-bad-bunny-radio-es 2
- by project (ledger): vice-replay 10, what-if-arena 18
- released/failed setup:ledger-check (setup only, nothing spent)
- released/failed setup:spanish-check (test only)
- reconcile 2026-11-30T08:14 -> 2026-12-01T13:02: balance -0, ledger 0: matches the ledger
- reconcile 2026-12-01T13:02 -> 2026-12-02T18:22: balance -0, ledger 0: matches the ledger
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
  - 1,862 views: LACY tried to pet a GTA 6 alligator 🐊😭 #LACY #GTA6 #Sho
  - 9,839 views: LACY found a shoe store in GTA 6 👟😭 #LACY #GTA6 #Shorts
  - 1,009 views: LACY tried to lose the cops in a drive-thru 🍔😭 #LACY #G
  - 8 views: LACY vs a GTA 6 shark 🦈😳 #LACY #GTA6 #shortsyoutube
  - 2 views: LACY got tackled mid-robbery in GTA 6 😳😭 #LACY #GTA6 #S
  - 7 views: Lacy can't steal cars in GTA 6 😭🔑 #LACY #GTA6 #Shorts
## Owner actions (Studio-only, 34 pending: python -m studio.owner_actions)
- [P1] Vice Replay (@ViceReplayTV-q8s): Set the English tracker promo Short's Related video to the tracker tutorial -> https://studio.youtube.com/video/nfn91uxsX2k/edit (Details > Related video > pick 'How to Track Your GTA 6 Progress' (i8oDacRQUK8) > Save) [related:nfn91uxsX2k]
- [P1] Vice Replay en Español: Set the Spanish tracker promo Short's Related video to the Spanish tutorial -> https://studio.youtube.com/video/hW1sv8E97RU/edit (Detalles > Video relacionado > 'Cómo llevar el control de tu progreso en GTA 6' (dsulSfhR5TY) > Guardar) [related:hW1sv8E97RU]
- [P1] Vice Replay en Español: Verify the channel (phone) to unlock custom thumbnails and intermediate features -> https://www.youtube.com/verify (sign in as this channel, verify with a phone number; the system then re-tries its blocked thumbnails by itself) [verify:es]
- [P2] Vice Replay (English): Pin the trivia correction comment -> https://studio.youtube.com/video/kSufP4pt08I/comments (Open the link → find our comment starting '📌 Correction: this video says Mile Zero Air Station…' → ⋮ → Pin. It carries the Dec 1 correction (Mile Zero is west of Key Lento; guides count 17 shoe stores).) [pin:kSufP4pt08I]
- [P2] Vice Replay (@ViceReplayTV-q8s): Pin our comment on 0Dh7v9U0heo -> https://studio.youtube.com/video/0Dh7v9U0heo/comments (open the link (signed in as this channel), find our comment ("Found it? Reply ✅ — or 😭 if you're still"...), ⋮ > Pin) [pin:0Dh7v9U0heo]
- [P2] Vice Replay (@ViceReplayTV-q8s): Pin our comment on 3ZnShxwD4vQ -> https://studio.youtube.com/video/3ZnShxwD4vQ/comments (open the link (signed in as this channel), find our comment ("Found it? Reply ✅ — or 😭 if you're still"...), ⋮ > Pin) [pin:3ZnShxwD4vQ]
- [P2] Vice Replay (@ViceReplayTV-q8s): Pin our comment on 5FjdsEt3kjg -> https://studio.youtube.com/video/5FjdsEt3kjg/comments (open the link (signed in as this channel), find our comment ('Would you play GTA 6 on your phone? Repl'...), ⋮ > Pin) [pin:5FjdsEt3kjg]
- [P2] Vice Replay (@ViceReplayTV-q8s): Pin our comment on 7XLSoKyp8vE -> https://studio.youtube.com/video/7XLSoKyp8vE/comments (open the link (signed in as this channel), find our comment ('Found the Thrax yet? Reply ✅ — or 😭 👇'...), ⋮ > Pin) [pin:7XLSoKyp8vE]
## Channel capabilities (python -m studio.ytcaps)
- en Vice Replay: verified True (api: longUploadsStatus=allowed); custom thumbnails True (observed: thumbnails.set SUCCESS on 2026-11-30 (i8oDacRQUK8)); manual-only: related video, pinning, Test & Compare
- es Vice Replay en Español: verified False (api: longUploadsStatus=eligible); custom thumbnails False (observed: thumbnails.set BLOCKED on 2026-11-30 (dsulSfhR5TY)); manual-only: related video, pinning, Test & Compare

