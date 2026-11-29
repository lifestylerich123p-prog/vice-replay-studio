# vicereplay.com acquisition research (read-only), 2026-11-29

Nothing was posted, commented, voted, messaged or signed up for. $0 spent. No files in
/home/user/vice-replay-studio or /home/user/vicereplay-site were changed. I only read them to map questions to pages.

## How this was gathered, and its limits

- **Page fetches were blocked here.** WebFetch refused reddit.com ("unable to fetch"). These hosts did not resolve
  through the proxy: gtaforums.com, gta.fandom.com, thehiveindex.com, threadotter.com, subriff.com, lr.in.psf.lt (a
  Reddit wiki mirror). curl gave HTTP 403 from the proxy for www.reddit.com and old.reddit.com. A later attempt to test
  other Reddit mirrors was denied by the permission system, and I did not retry it.
  **Result: no community page, rules page or thread below was "page read".** Every community, rule and thread fact is
  labeled **search summary**: it comes from the search engine's summary of that URL, not from me reading the page.
- **Reddit threads:** the search tool will not filter to reddit.com ("domain not accessible to our user agent"), and
  no reddit.com thread URLs came up in any normal search. So section 2 uses GameFAQs, PSNProfiles, TrueAchievements,
  ElOtroLado and Forocoches threads instead.
- **Autocomplete (section 4) is first-hand.** suggestqueries.google.com was reachable. I ran 120+ seed phrases against
  Google web (`client=firefox`) and YouTube (`ds=yt`) suggestions, in English (`hl=en`) and Spanish (`hl=es`, plus
  `gl=mx`). Basis label: **autocomplete fetched**, meaning verified demand. Raw output is in
  /tmp/claude-0/-home-user/914f6c45-c78e-5c7a-be30-de97b4fcd47c/scratchpad/ac/ (en.txt, en2.txt, en3.txt, es.txt,
  es2.txt, es3.txt).
- Member counts are third-party snapshots and often disagree. Re-check the sidebar or rules page before acting on
  anything here.

---

## 1. Communities where players ask questions our tools answer

Legend: **NO LINK** = rules prohibit linking our own site. **ASK FIRST** = links only with moderator permission.
**UNVERIFIED** = rules not found; assume no self-promotion until a human reads the rules page.

### Reddit

| Community | Size (basis) | Self-promotion and link rules (basis) | Verdict |
|---|---|---|---|
| r/GTA6 | ~949k (GTAIntel sidebar snapshot, June 2, 2026, https://gtaintel.com/news/gta6-subreddit-nearly-one-million-members), or ~1.5M (Hive Index, updated July 16, 2026, https://thehiveindex.com/communities/r-gta6/). Search summary; the sources disagree. | An archived mirror of the r/GTA6 wiki says posts shouldn't include "sensitive links, self promotion" (https://lr.in.psf.lt/r/GTA6/wiki/index, search summary; mirror not reachable from here). Leaks are banned, including links to leak sources (https://baike.baidu.com/en/item/r/GTA6/2285101 and https://totalgta.com/gta-reddit-communities/, search summary; plus the 2023 pinned mod post reported by https://gamesradar.com/gta-6-forums-clean-house-of-massive-leak-to-avoid-being-obliterated-by-rockstar). Off-topic shitposts were moved to r/okbuddyalligator (https://www.gamesradar.com/stposting-is-a-blessing-and-a-curse-say-gta-6-community-mods-in-a-futile-bid-to-weed-out-silliness, Feb 2024, search summary). | **NO LINK** (per the archived wiki; current sidebar unverified). Answer in plain text only. |
| r/GTA | ~3.5M (Hive Index https://thehiveindex.com/communities/r-gta/, search summary) | Rules not found. | **UNVERIFIED** |
| r/PS5 (storage, SSD, PS5 Pro questions) | not found | Wiki "10% rule": posting the same sources in more than 1 of 10 posts counts as spam, measured across all of your Reddit activity. Self-posts are welcome in good faith (2020-21 mod posts: https://lr.eu.psf.lt/r/PS5/wiki/policies and https://redlib.hackliberty.org/r/PS5/comments/i4ui5y/rps5_rules_and_policies_update, search summary, possibly outdated). | **ASK FIRST / 10% rule** |
| r/GTA6unmoderated | not found | Sources disagree: Subriff says self-promotion is not allowed (https://subriff.com/subreddit/GTA6unmoderated). Thread Otter, checked Aug 2026, says the rules are unclear and to ask the mods (https://www.threadotter.com/subreddit-rules/gta6unmoderated). Search summary. | **NO LINK** (safest reading) |
| Spanish-language GTA subreddits (r/GTAespanol, r/GTAenEspanol, r/gtahispano and similar) | none found | No results at all, so they may not exist or may be inactive (search summary). Spanish-speaking players appear to gather on Discord and Spanish forums instead. | n/a |

Reddit-wide: the "90/10 rule" is a common rule of thumb, not a published sitewide rule. Each subreddit's own rules are
what bind posters (redship.io guide https://redship.io/blog/reddit-self-promotion-rules-2026, search summary).

### Discord (servers' #rules channels could not be read: discord.com not reachable)

| Server | Size (basis) | Rules | Verdict |
|---|---|---|---|
| "Grand Theft Auto VI" (describes itself as "#1 and original" GTA VI community, in association with r/GTA6) https://discord.com/servers/grand-theft-auto-vi-648455388823289856 | ~49,218 members / ~6,338 online (search summary) | Not readable | **UNVERIFIED** |
| Rockstar Games official https://discord.com/servers/rockstar-games-618327687701725194 | not found (OpenCritic once reported 177k+ in the earlier Rockstar Discord; old figure) | Spoiling on purpose gets you removed (https://www.ibtimes.sg/A000P4L, https://www.gtaboom.com/rockstar-issues-an-official-gta-6-spoiler-alert-on-its-discord-as-launch-begins-16d7, search summary). Advertising rules not found. | **UNVERIFIED, treat as NO LINK** (official brand space) |
| GTA VI Mapping https://discord.com/servers/gta-vi-mapping-1021410853901320323 | ~13,336 (search summary) | Not readable | **UNVERIFIED**. Most relevant audience for the map. |
| GTA 6 Hub https://discord.com/servers/gta-6-hub--1480360488876638313 | ~10,593 (search summary) | Not readable | **UNVERIFIED** |
| ES: GTA V & VI HispanoHablante https://discord.com/servers/gta-v-and-vi-hispanohablante-1216811810997665862 | ~12,861 (search summary) | Not readable | **UNVERIFIED** |
| ES: GTAHouse ("largest Spanish Rockstar/GTA community" on its listing) https://discord.com/servers/gtahouse-307553955418996736 | ~4,200 (search summary) | Not readable | **UNVERIFIED** |
| ES: GTA en Español https://discord.com/servers/gta-en-espanol-1387397712013692948 | ~1,720 to 1,811 (search summary) | Not readable | **UNVERIFIED** |

### Forums

| Forum | Size (basis) | Self-promotion and link rules (basis) | Verdict |
|---|---|---|---|
| GTAForums, GTA VI section https://gtaforums.com/forum/396-gta-vi/ (launch FAQ thread https://gtaforums.com/topic/1007848-gta-vi-launch-information-faq/; map thread "Mapping Vice City (NO LEAK FOOTAGE ALLOWED)" https://gtaforums.com/topic/985670-mapping-vice-city-map-discussion-thread-no-leak-footage-allowed/) | "Largest independent GTA forum" (Hive Index); ~2.2M visits/month, Nov-Dec 2025 (Semrush https://pl.semrush.com/website/gtaforums.com/overview). Search summary. | Forum Rules https://gtaforums.com/announcement/7-forum-rules/ (search summary): **"No Advertising: Promoting your website, YouTube channel, Discord server or other service such as referral links by posting topics/posts in other topics or PMing members."** Off-topic posts count as spam. | **NO LINK** |
| GameFAQs GTA VI boards: PS5 https://gamefaqs.gamespot.com/boards/375801-grand-theft-auto-vi, Xbox https://gamefaqs.gamespot.com/boards/375802-grand-theft-auto-vi, Q&A https://gamefaqs.gamespot.com/ps5/375801-grand-theft-auto-vi/answers | not found; very active since launch (search summary) | Board rules not retrieved | **UNVERIFIED**. Best place for practical Q&A found. |
| PSNProfiles GTA VI forum (e.g. https://forum.psnprofiles.com/topic/202388-missable-trophies/) | not found | The forum has a "Guidelines" page, but its text was not retrieved (search summary) | **UNVERIFIED** |
| GTABoom community https://gtaboom.com/community-guidelines | not found | Guidelines ban "advertising, repeated posting, link dropping, or pushing your own channel, server, or service". Posts can be hidden; repeat offenders can lose posting rights (search summary). | **NO LINK** |
| ES: ElOtroLado (EOL). PS5 official thread "GTA VI [HO] - Universal Acclaim - (Spoilers/Flame=Ban)" https://www.elotrolado.net/hilo_gta-vi-ho-universal-acclaim-spoilers-flame-ban_2451718_s10700 (286+ pages); Xbox thread https://www.elotrolado.net/hilo_gta-vi-19-11-2026_2491687_s550 | large (thread page counts) | Rules quoted in snippets: without prior authorization from admins or moderators, you may not post links or advertising, direct or indirect, for personal or commercial pages, whether or not for profit. **Your profile has a dedicated website field.** A thread made only to advertise your site counts as spam even without a link (https://www.elotrolado.net/hilo_spam_2042113, search summary). | **ASK FIRST** (the profile website field is allowed) |
| ES: Mediavida "GTA VI #Hype" official thread https://www.mediavida.com/foro/juegos/gta-vi-hype-hilo-oficial-leaks-debate-705835 | not found | Rules "strictly prohibit spam and advertising" (search summary) | **NO LINK** |
| ES: Forocoches "Hilo Oficial — GTA VI" https://forocoches.com/foro/showthread.php?t=10831135 | not found | Rules text not retrieved. The basic manual mentions automatic bans for spam/flood/troll (https://forocoches.com/foro/index.php/showthread.php?p=86806840, search summary). | **NO LINK** (safest) |
| ES: Vandal forum (rules https://vandal.elespanol.com/foro/cgi-bin/foro.cgi?accion=normas) | not found | Vandal can delete non-compliant comments and disable accounts. Users avoid links to stay clear of spam, and Amazon-referral replies are reported as spam (search summary). | **NO LINK** |

### Facebook (EN and ES)

- No GTA 6 Facebook **groups** with member counts surfaced in any search, and facebook.com is not reachable from here.
  Search only returned **pages**: GTA 6 News https://www.facebook.com/GTA6Here/ (says it is not affiliated with
  Rockstar), GTAVice.net https://www.facebook.com/GTAVice.net/ and GTA 6 Polska https://www.facebook.com/gta6poland/.
  Spanish searches found crew and RP pages, not GTA 6 help groups (search summary). Someone has to look these up by
  hand in Facebook.
- Trust warning (search summary): Spanish outlets report fake GTA 6 "download" ads and groups on Facebook and Telegram.
  Expect members to be suspicious of unknown links.

---

## 2. Recent player questions that existing pages answer (questions only; we will not post)

All are **search summary**. GameFAQs thread IDs 8121xxxx are post-launch; the search summary called some of them "from
the past week". Exact post dates were not readable.

| # | Question (thread) | URL | Our page that answers it |
|---|---|---|---|
| 1 | "How do i change personal vehicle?" (moving a registered car from Jason to Lucia) | https://gamefaqs.gamespot.com/boards/375801-grand-theft-auto-vi/81218372 | /guides/gta-6-stolen-cars-guide/ (+ vehicle ownership guide) |
| 2 | "Chapter 2 Moses Car Registration" (first car free? trackers?) | https://gamefaqs.gamespot.com/boards/375802-grand-theft-auto-vi/81215386 | stolen-cars guide ("When you can keep a stolen car", trackers) + map pin "Moses" + /es/guias/carros-robados-gta-6/ |
| 3 | "Missable/Respawning Vehicle Data" (which unique cars stop respawning once registered or sold) | https://gamefaqs.gamespot.com/boards/375801-grand-theft-auto-vi/81217577 | map "cars" pins + /progress/ ("Next for your chapter") |
| 4 | "Anyone playing this on base PS5?" | https://gamefaqs.gamespot.com/boards/375801-grand-theft-auto-vi/81215220 | /guides/gta-6-ps5-pro-worth-it/ |
| 5 | "GTA 6 Digital Foundry - PS5 Pro is substantially better than base PS5" | https://gamefaqs.gamespot.com/boards/264562-playstation-5/81214618 | /guides/gta-6-ps5-pro-worth-it/ |
| 6 | "How do you guys get more space on your ps5?" (date uncertain, around launch) | https://gamefaqs.gamespot.com/boards/264562-playstation-5/81169788 | /guides/gta-6-storage/ + /gear/ advisor + /guides/gta-6-best-ssd/ |
| 7 | "Missable trophies?" and "Does the missable Chapter 1 meditation affect both 100% and Meditation achievements?" (posters disagree) | https://forum.psnprofiles.com/topic/202388-missable-trophies/ and https://www.trueachievements.com/forum/viewthread.aspx?tid=1734686 | /guides/gta-6-trophies/ + /progress/ (state the disagreement) |
| 8 | "[Video Guide] Collectables In Jason's House" (Chapter 1 missable books and magazines) | https://forum.psnprofiles.com/topic/202480-video-guide-collectables-in-jasons-house/ | /progress/ (partly; no Chapter 1 collectible checklist yet) |
| 9 | "Anyone struggling with the driving?" (camera and driving settings tips) | https://gamefaqs.gamespot.com/boards/375801-grand-theft-auto-vi/81215541 | **partial**: /guides/gta-6-best-settings/ covers TV and console settings, not in-game camera, driving or aim settings |
| 10 | ES: EOL official PS5 thread, a user reports the game icon at 209 GB on PS5 (storage worry) | https://www.elotrolado.net/hilo_gta-vi-ho-universal-acclaim-spoilers-flame-ban_2451718_s10700 | /es/guias/espacio-gta-6/ + /es/guias/mejor-ssd-gta-6/ |
| 11 | ES: Forocoches "PS5, PS5 slim o PS5 pro para el GTA 6" (date unknown, probably pre-launch) | https://forocoches.com/foro/showthread.php?t=10349830 | /es/guias/ps5-pro-gta-6-vale-la-pena/ |
| 12 | "Collectibles" (Xbox board; may be pre-launch) | https://gamefaqs.gamespot.com/boards/375802-grand-theft-auto-vi/81182190 | map + /progress/ |

Not answered yet but asked: "How do you shoot while driving?" (GameFAQs Q&A,
https://gamefaqs.gamespot.com/ps5/375801-grand-theft-auto-vi/answers/663041-how-do-you-shoot-while-driving). This is a
controls and settings gap.

---

## 3. Legitimate backlink opportunities (no paid listings)

| # | Opportunity | Acceptance rules (basis) | Notes |
|---|---|---|---|
| 1 | **Grand Theft Wiki affiliates** https://www.grandtheftwiki.com/Community:Affiliates (apply: https://www.grandtheftwiki.com/Community:Affiliates/Apply) | Only sites about GTA or Rockstar. The site must be "good, significant, and at least slightly popular". Empty, dead or lightly used sites, illegal or abusive content, and copies of the wiki are rejected. You add their **88x31 non-animated button** linking back to them, upload the button, then apply; staff check the link back. Separately, promoting a website on the wiki without prior discussion is disallowed (Rules https://www.grandtheftwiki.com/Rules). Search summary. | Reciprocal link. A young site may count as "lightly used". The owner applies (needs a wiki account). |
| 2 | **Grand Theft Wiki "Fansites" list** https://www.grandtheftwiki.com/Fansites | Lists "the most notable fansites by type, game and language". The only process found is an old 2009 note: discuss on the talk page first. Search summary. | Bilingual angle: the list is sorted by language. Owner discusses first. |
| 3 | **Interactive Game Maps hub (GitHub)** https://github.com/interactive-game-maps (hub repo interactive-game-maps.github.io) | "Central hub" for game interactive maps. Missing maps are added by **opening an issue with the required details or a pull request** (search summary, seen via a mirror; verify on github.com). | Free and editorial-light, but it is a public post, so the owner does it. |
| 4 | **Editorial coverage of fan tools** (no submission rules published; editorial discretion). Notebookcheck repeatedly covers fan GTA 6 maps and companions, e.g. "Italian-made GTA 6 companion offers interactive map and source-backed tracker" https://www.notebookcheck.net/Italian-made-GTA-6-companion-offers-interactive-map-and-source-backed-tracker.1453274.0.html. Also GTABoom fan-map coverage https://www.gtaboom.com/fans-have-built-a-fully-interactive-gta-6-map-already-1016, Sportskeeda "best GTA 6 fan-made maps" https://www.sportskeeda.com/gta/exploring-best-gta-6-fan-made-maps, the robots.net "GTA 6 fan tracking tools" roundup https://robots.net/blog/gta-6-fan-tracking-tools/ and G2A News https://www.g2a.com/news/features/gta-vi-fans-are-building-a-full-interactive-map-of-leonida/. ES: VidaExtra interactive-map guide https://www.vidaextra.com/guias-y-trucos/mapa-interactivo-gta-6-todas-ubicaciones-coches-coleccionables-carreras-armas-para-completar-100 | Editorial only; tips go through each outlet's contact page. Search summary. | Strongest hook: no account, bilingual, sourced pins. The owner pitches; we do not contact anyone. |
| 5 | **Product Hunt** (free maker launch) | Free. A "GTA 6 Price Tracker/Market/Economy Hub" was launched there (https://www.producthunt.com/products/gta-6-price-tracker-market-economy-hub/launches, search summary), so fan GTA tools are accepted. Links are usually nofollow. | Owner account needed. Low SEO value, some discovery. |
| 6 | **ElOtroLado profile website field** | EOL's rules explicitly point to the profile's website field as the place for your site (search summary). | A passive, rule-compliant link; only if the owner already has an account (we create none). |

**Not viable, or prohibited:**
- **gta.wiki** (the GTA Wiki, independent of Fandom since Mar 15, 2026). External links are meant for real-world
  subjects. Spam "(text or external links)" is unwanted content. Talk pages ban spamming and advertising. Leak links
  are banned. (https://gta.wiki/w/GTA_Wiki:Policy, https://gta.wiki/w/GTA_Wiki:Talk_Page_Guidelines,
  https://gta.fandom.com/wiki/GTA_Wiki:Cleanup, search summary.) **Do not add our site.** The old gta.fandom.com is
  the same.
- **GTAForums, Mediavida, Vandal, GTABoom**: no advertising (see section 1).
- **The Hive Index** lists communities, not websites.
- **Feedspot**: searches for "GTA blogs" returned Toronto (GTA = Greater Toronto Area) lists, and contact looked like a
  paid service.
- No bilingual GTA resource list was found.

**Legal caveat for the owner:** the Take-Two licensing request is pending, and until an answer arrives CLAUDE.md
allows no new commercial use of official screenshots or the map. Pitches and listings should point at the free tools
(map, /progress/), not at /gear/, which carries affiliate links.

Competitor tools seen in results (useful for positioning; search summary): GTABase map with 937 locations and 38
categories, guest tracking in the browser (https://www.gtabase.com/gta-6/map/); its 100% tracker shows "Coming Soon"
(https://gtabase.com/articles/gta-6/gta-6-100-completion-guide-interactive-checklist). GTABoss 100% checklist says it
"won't guess" what counts (https://www.gtaboss.gg/gta-6/100-percent-completion-checklist). Timesaver.gg map and
checklist (https://timesaver.gg/tools/gta-6/map). Also thegta6map.com, gtaside.com, mobalytics, games.gg,
metaforge.app.

---

## 4. Low-competition question ideas (EN + ES)

**VERIFIED** = seen in Google or YouTube autocomplete today (web / yt noted). **GUESS** = the seed returned nothing.

### English

| Query (as autocomplete showed it) | Demand | Our page | Why we can beat current results |
|---|---|---|---|
| "gta 6 how to keep cars with advanced trackers", "gta 6 advanced tracker removal", "gta 6 how to remove tracker from car" | VERIFIED (web+yt) | stolen-cars guide | Sources conflict on when red-tracker removal unlocks (Alcast says after the Mamba GT job; gta6-game.org says not in Chapter 3; search summary). A clear sourced "who says what" answer wins. |
| "gta 6 garage locations", "gta 6 how many garages can you have", "gta 6 how to get more garage space", "gta 6 garage disappeared" | VERIFIED (web+yt) | stolen-cars guide, garages section | Guides disagree on capacity (18 vs 12 vs "up to 20"; search summary). |
| "gta 6 paul walker car location" / "...not there" / "...not spawning" / "...can you keep it" / "...registration fee" | VERIFIED (web) | map pin "Paul Walker's car" | The troubleshooting angle ("not spawning") is rarely answered. |
| "gta 6 progress tracker", "gta 6 completion tracker", "gta 6 100 percent checklist" | VERIFIED (web) | /progress/ | Competitor trackers are placeholders ("coming soon", "won't guess"). |
| "gta 6 mod shop locations", "gta 6 mod shop specialties", "gta 6 one eyed willies vs wasteland off road", "gta 6 rideout customs location", "gta 6 mod shop locked behind ultimate edition" | VERIFIED (web) | map "mods" pins (7) | Few pages compare the shops; standard vs Ultimate needs a clear label. |
| "gta 6 legendary animals location", "gta 6 panther location", "gta 6 giant crab location", "gta 6 skunk ape location / effigy locations", "gta 6 ufo location", "gta 6 ghost ship" | VERIFIED (web) | map "wild" and "eggs" pins | Search summaries found no legendary-animal locations at all, so demand is open. |
| "gta 6 aim assist settings", "gta 6 controller settings ps5", "gta 6 settings to change", "gta 6 driving settings", "gta 6 camera settings" | VERIFIED (web+yt) | **GAP**: best-settings covers TV and console only | Search found no official or consensus in-game settings guide. |
| "gta 6 how to progress chapter 2 / 3", "gta 6 how to start chapter 4 / 5", "gta 6 chapter 2 missables" | VERIFIED (web+yt) | /progress/ "Next for your chapter" | Spoiler-free "what unlocks next" is scarce; keep it spoiler-free. |
| "gta 6 ps5 storage size", "gta 6 install size xbox series s", "gta 6 external hard drive" | VERIFIED (web) | storage guide + /gear/ | Our 212 GB official figure plus free fixes first. |
| "gta 6 ps5 pro vs ps5", "gta 6 ps5 pro fps" | VERIFIED (web+yt) | PS5 Pro guide | Already a match. |
| "gta 6 impound lot location", "gta 6 how to get car out of impound" | VERIFIED (web) | **GAP** (vehicle ownership) | Ties into "lost my car" worries. |
| "gta 6 pay n spray locations" | VERIFIED (web) | **GAP** (candidate pin layer) | Needs 2+ sources. |
| "gta 6 where to find thrax / ocelot jugular / bravado banshee / buckingham jubilee / grotti itali rsx" | VERIFIED (web+yt) | **GAP** (vehicles.json has 6 cars) | Needs 2+ sources per car. |
| "gta 6 lost my car" | GUESS (no suggestions) | stolen-cars guide | Impound phrasing above is the real demand. |
| "gta 6 best ssd" | GUESS (no suggestions; "gta 6 ssd requirements ps5" is VERIFIED) | best-ssd guide | Retitle around "requirements". |

### Spanish

| Query | Demand | Our page | Note |
|---|---|---|---|
| "como guardar carros en gta 6", "como guardar un carro en gta 6", "como registrar carros en gta 6" | VERIFIED (web+yt / web / web) | /es/guias/carros-robados-gta-6/ | Natural LatAm phrasing ("carros"). |
| "garajes gta 6" | VERIFIED (web+yt) | same | |
| "cuanto pesa gta 6 en ps5", "...en xbox series s", "cuanto espacio ocupa gta 6" | VERIFIED (web) | /es/guias/espacio-gta-6/, /es/guias/gta-6-xbox-almacenamiento/ | |
| "mapa interactivo gta 6", "mapa gta 6 ubicaciones" | VERIFIED (web) | /es/guias/mapa-gta-6/ | Few Spanish interactive maps (VidaExtra is the main one). |
| "capitulo 2 gta 6 misiones", "capitulo 2 gta 6 que hacer", "gta 6 guia capitulo 2" | VERIFIED (web / yt / yt) | /es/progreso/ | Spoiler-free "qué hacer antes de avanzar". |
| "ps5 pro vale la pena para gta 6" | VERIFIED (web+yt) | /es/guias/ps5-pro-gta-6-vale-la-pena/ | Already a match. |
| "mejor configuracion gta 6 ps5" | VERIFIED (yt) | **GAP**: no Spanish settings page | |
| "gta 6 como bajar el perfil", "gta 6 perfil criminal niveles" | VERIFIED (yt / web) | /es/guias/perfil-criminal-gta-6/ | |
| "gta 6 animales legendarios", "gta 6 caimanes", "gta 6 ovnis" | VERIFIED (web+yt / web+yt / yt) | mapa pins | |
| "donde encontrar el thrax gta 6", "donde encontrar ocelot jugular gta 6", "donde encontrar bravado banshee gta 6", "donde encontrar el skyline en gta 6" | VERIFIED (web / web / yt / web) | **GAP** (vehicles) | |
| "gta 6 lista de trofeos" | VERIFIED (web) | **GAP**: no Spanish trophies page | |
| "como quitar el rastreador en gta 6" | GUESS (no suggestions) | carros-robados | |
| "gta 6 barco fantasma", "mejor ssd para gta 6", "como comprar garaje gta 6" | GUESS (no suggestions) | various | |

---

## Sources (search summaries unless stated)

Communities and rules: https://gtaintel.com/news/gta6-subreddit-nearly-one-million-members ·
https://thehiveindex.com/communities/r-gta6/ · https://thehiveindex.com/communities/r-gta/ ·
https://lr.in.psf.lt/r/GTA6/wiki/index · https://baike.baidu.com/en/item/r/GTA6/2285101 ·
https://totalgta.com/gta-reddit-communities/ ·
https://www.gamesradar.com/stposting-is-a-blessing-and-a-curse-say-gta-6-community-mods-in-a-futile-bid-to-weed-out-silliness ·
https://lr.eu.psf.lt/r/PS5/wiki/policies · https://www.threadotter.com/subreddit-rules/gta6unmoderated ·
https://subriff.com/subreddit/GTA6unmoderated · https://redship.io/blog/reddit-self-promotion-rules-2026 ·
https://gtaforums.com/announcement/7-forum-rules/ · https://gtaboom.com/community-guidelines ·
https://www.elotrolado.net/hilo_spam_2042113 · https://vandal.elespanol.com/foro/cgi-bin/foro.cgi?accion=normas ·
https://forocoches.com/foro/index.php/showthread.php?p=86806840 · Discord listing URLs in the tables ·
https://www.ibtimes.sg/A000P4L

Backlinks: https://www.grandtheftwiki.com/Community:Affiliates · https://www.grandtheftwiki.com/Rules ·
https://www.grandtheftwiki.com/Fansites · https://gta.wiki/w/GTA_Wiki:Policy ·
https://gta.wiki/w/GTA_Wiki:Talk_Page_Guidelines · https://gta.wiki/w/GTA_Wiki:Moving_from_Fandom ·
https://github.com/interactive-game-maps · the Notebookcheck, GTABoom, Sportskeeda, robots.net, G2A, VidaExtra and
Product Hunt URLs in the tables

Demand: suggestqueries.google.com (autocomplete fetched, raw files in the scratchpad `ac/` folder)
