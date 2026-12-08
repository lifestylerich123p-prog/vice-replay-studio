# Long-form guide #1: GTA 6 shops (brief)

Owner Dec 8 'Growth phase' asked for long-form educational guides (decision growth-phase-dec8; the long-form hold's
owner-request exception). This is the first one, chosen from data, not taste.

## Why this topic
- YouTube search brought the English channel 12,794 views in 28 days (26% of views); the shoe-store phrase family alone
  ~4,300 ("gta 6 shoe store" 2,324, "shoe store gta 6" 787, "gta 6 shoe shop" 184, "where is the shoe store in gta 6" 69,
  ...; content/learn/search-terms.json).
- The shoe-store Short is the best organic location Short (1,321 views, 105% viewed). Spanish searches point the same
  way ("tiendas de ropa", "dónde comprar ropa / trajes"; the Spanish clothing Short is that channel's best at 329).
- A long guide answers the whole shopping question in one place and can be the Related Video for every shop Short.

## Working title (search phrase first, under 60 characters)
- "GTA 6 shops guide: shoes, clothes, masks and more"
- Spanish (own version later, own narration): "Tiendas en GTA 6: dónde comprar ropa, zapatos y máscaras"

## Structure (horizontal 1920x1080, 3-5 minutes, chapters in the description)
1. 0:00 Payoff first: the map with every shop type pinned (our map card on the official Leonida map), one line on how to
   find any shop yourself (in-game map, Style category).
2. Shoes: Flip Flop House, Key Lento, next to Sunbelt Highway; other shoe stores under Style > Footwear.
3. Clothes: where the first clothing store is and the in-game map category. **Needs a claims ledger first** (the
   clothing Short has none).
4. Masks: the first mask at Chuck's Tackle and Shot east of Jason's house in Key Lento; neck gaiters/bandanas; a mask
   doesn't clear Heat. **Re-check the English wording note** on these claims before reuse (the claims carry "Spanish
   keywords only: the English Short has been ..."; read the ledger and use only what the English sources state).
5. Haircuts: Barnacle Beauties in Key Lento; guides count 18 salons (say "guides count", never an official number).
6. Tattoos: guides count 11 shops; Black Spot (Vice Beach), Blood Sugar (Ambrosia); Electric Fang (Stockyard) is
   Ultimate Edition only.
7. Selling, not buying: stolen jewelry goes to a fence (Dunk in Port Gellhorn early, Yasmani in Little Cuba from
   Chapter 3, best jewelry rating; rates, not exact payouts); pawn shops are for legit collectibles.
8. End: one line to the interactive map at /map (typed path, counted), no affiliate links.

## Rules it must pass
- Every line comes from a claim already verified in an episode ledger (gta6-shoe-store-where, gta6-mask-where,
  gta6-barber-shop-where, gta6-tattoo-shops-where, gta6-sell-jewelry-where) or a new ledger built the same way
  (`python -m studio.sources`, 2+ sources, hedged wording where guides disagree). Fact re-check within 2 days of
  publishing (`python -m studio.approvals factcheck`).
- Visuals: our map cards on Rockstar's official map, our diagrams/lettering cards, owner gameplay if available. No
  trailer clips, no character close-ups, nothing sexualized, no Rockstar logo. Not a compilation of Shorts: new script,
  new cards, chapters.
- Licensing hold: no affiliate links in the video or description, no sponsorship, no YPP application. Description keeps
  the "not affiliated" line.
- Audio: Kokoro af_heart narration + our synthwave theme; autonomous audio approval stays OFF (the audio checks report,
  a person's listen is never claimed).
- `python -m studio.vice publish` must show no blockers.

## Measurement
24 h / 72 h / 7 d / 28 d views, average view duration and search share (studio.growth), plus clicks on /map from its
description (studio.webcampaigns `place`). One long video never proves or kills the format; the next guide is chosen
by the same search data.

## Production record (Dec 8, main chat)
- Episode: `episodes/gta6-shops-guide.json`, 14 segments / 11 chapters, ~410 words, 16:9, render in
  `output/gta6-shops-guide/`. 26 claims, every one confirmed with 2+ directly read sources and machine-verified quotes
  (56/56, `python -m studio.sourcecheck episode gta6-shops-guide --apply`); fact check recorded Dec 8.
- Changed from the plan above because a second direct source was missing: Flip Flop House is named by county
  (Mariana) only, not by street (Sunbelt Highway is in search summaries only); no Stock 305 "Ultimate only" line (one
  direct source); no prices, no store counters, no jewelry "rating" wording (narrowed to Game8/GTABase/GamesRadar's
  "pays high / pays low").
- Added because two direct sources agree: wear style to cover your face (PC Gamer + GamesRadar), fences by chapter
  (Brian and Donnie in Key Lento, Ch. 1; Dunk, Ch. 2; Yasmani, Ch. 3), drop box vs pay on the spot, garage drop-off
  from Chapter 3, clear your wanted level before selling, Style > Footwear map filter, 67 clothing stores in 5 types.
- Conflicts recorded in the ledger: LibertyCity's 68 stores (summary only) vs 67; PC Gamer's extra condition and fee
  for the garage drop-off.
- Render (Dec 8, ~1 AM ET): `output/gta6-shops-guide/gta6-shops-guide.mp4`, 1920x1080, 2:28, -14 LUFS, thumbnails A
  (Stock 305 photo, "where to buy it all") and B (official map, "fence, not pawn shop"), description + tags + chapters.
  The first render used `"music": "none"` and `studio.vice publish` blocked it ("first second is silent": the 3 s
  intro had no sound); the episode now uses the default night theme (our own synthwave, as the ATM guide) and SFX, and
  the publish check shows no blockers. Advice left on purpose: "violence focus" word matches on the shop name "Blood
  Sugar" and on "stolen jewelry" (selling items, no violence shown).
- Shorter than the 3-5 min plan (2:28): every line kept is a two-source fact; it was not padded.
- NOT uploaded. The upload tool runs only after the owner's yes in chat, so the owner either posts the file or says
  yes and the main chat runs `python -m studio.ship episodes/gta6-shops-guide.json --upload main --title 1`, then
  places the /map description link with `python -m studio.webcampaigns place` and starts the 24 h/72 h/7 d/28 d readout.
