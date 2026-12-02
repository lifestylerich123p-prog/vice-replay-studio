# Christmas 2026 campaign (owner Dec 2, "CHRISTMAS 2026 GROWTH AND MONETIZATION CAMPAIGN")

Dec 2-31, evaluation Jan 1-3. $0 spending; no Everygen credits for this campaign. Record of numbers:
`content/learn/holiday-2026.json`. Decision: `christmas-2026-campaign` (config/decisions.json).

## 1. The constraint that shapes everything (licensing hold)

Take-Two hasn't answered the Nov 29 licensing request, so no NEW commercial use of Rockstar screenshots, artwork or the
map (content/legal.md). `studio.sitecheck` errors on any affiliate link outside the 24 baseline pages in
rights/licensing-requests.json. So the campaign:
- puts shopping on pages that already carried affiliate links: the English gift guide and /es/equipo/ (gift finder),
  /gear/ (advisor);
- adds the Spanish gift page /es/guias/regalos-gta-6/ as an informational page with NO affiliate links of its own (it
  sends shoppers to the finder on /es/equipo/);
- uses our own illustrations (AI backgrounds, the drawn Vice City set) on every holiday card, carousel and Short: no
  Rockstar screenshots, no trailer frames, no official map, no retailer or product images.

## 2. Research (Dec 2)

| Signal | What it says | Source |
|---|---|---|
| Search Console, 28 d | Gift guide: 35 impressions, 1 click ("gta6 gifts" 12 at position ~10). PS5 Pro guide: 112 impressions, 0 clicks (top: "is ps5 pro worth it for gta 6", 31 at 8.5) | Windsor searchconsole, page x query |
| YouTube suggestions EN | "gta 6 gift card", "gta 6 gift box / basket ideas", "ps5 pro gta 6 bundle / 60fps / settings" | YouTube suggest (studio.topicscan) |
| YouTube suggestions ES | "regalos para gamers", "mejores regalos para gamers", "donde comprar gta 6 barato / físico / ps5", "gta 6 precio" | same |
| TikTok | shopping/"where to buy" answers are our biggest winners (content/learn/cross-platform-learnings.md) | Windsor tiktok_organic |
| Maker pages, read directly Dec 2 | prices are not in Sony's or Microsoft's page HTML (unavailable); Samsung 990 PRO Heatsink 1 TB list $339.99; Razer Quick Charging Stand list US$49.99; PlayStation Portal requirements quote; PlayStation gift-card quote | content/research/2026-12-02/holiday-products.json |
| Not readable from this environment | affiliate-program.amazon.com, ftc.gov, developers.google.com, support.google.com, store.rockstargames.com, direct.playstation.com | studio.sourcecheck access (proxy-refused); owner can allow them in the environment's network settings |

Leads only (not used as facts): "ps5 pro gta 6 bundle" (no official bundle confirmed), Xbox digital gifting steps
(support.xbox.com loaded as a script shell), Xbox gift-card denominations.

## 3. Compliance (what we follow, and how sure we are)

Amazon (Operating Agreement / Program Policies / linking / disclosure pages): the official pages can't be opened from
here; the rules below come from **search summaries of Amazon's own URLs** (content/research/2026-12-01/amazon-requirements.md)
and the owner can confirm any clause in Associates Central:
- no typed Amazon prices or availability (we have no Creators/PA API), no stock lines, no "only N left", no Amazon star
  ratings or images, direct amazon.com links only (studio.affiliate tags them), links only on vicereplay.com (the listed
  property; YouTube and Instagram are not listed), the identification statement "As an Amazon Associate I earn from
  qualifying purchases" on every page with links (site footer + finder header + guide lede).
- 3 qualifying (shipped, non-personal) sales within 180 days; the sign-up date isn't known yet (owner to-do #1).
Our own rules on top (enforced by `studio.giftfinder.problems` + tests + `studio.sitecheck`):
- no prices, deals, scarcity or delivery promises in any label; budget = maker's list price class with URL + date,
  never shown as a price; items without evidence appear only under "Any";
- "tested" is always false; we never claim hands-on testing;
- gift cards and merch get official, non-affiliate links (commission not verified: the owner said don't assume);
- Razer links only on /gear/ + /es/equipo/ (owner Nov 30), through its activation gate; elsewhere the Razer item points to
  our gear page;
- Rakuten, GameStop, Newegg: permanently off.
FTC / Google review guidance: their pages couldn't be read here; we apply the conservative version already in place:
disclosure before the first recommendation, plain words ("affiliate links"), no first-hand claims, comparisons and
pros/cons from makers' specs, several sellers where we have them (official pages + Amazon + Razer).

## 4. What's live (Dec 2) and how to roll it back

| Change | Where | Commit |
|---|---|---|
| Gift finder (data site/holiday-gifts.json, rules studio/giftfinder.py, tests tests/test_giftfinder.py, script site/assets/gift-finder.js) | /guides/gta-6-gift-guide/#vr-gifts, /es/equipo/#vr-gifts | studio 88b4bec; site a17ac6a2 |
| Holiday sections (budget, already owns, new console, last-minute digital, after Christmas) | gift guide | same |
| Spanish gift page (pair of the gift guide, hreflang both ways) | /es/guias/regalos-gta-6/ | same |
| Seasonal menu entry (🎁 Gifts / 🎁 Regalos), removes itself after 2027-01-03 | all guide pages | same |
| Counted links /gifts/, /regalos/, /v/gifts-<platform>/ ; feature counter /e/gift/ | site | same |

Checks before publishing: site check 0 problems; Dec 7 map-release pre-check READY (all 9 checks, incl. axe and mobile)
with these changes in; axe on the three gift pages: no serious/critical issues; Playwright (iPhone 13): Series S +
"already owns" shows only Xbox items, "Not sure" shows only platform-neutral items + the note, keyboard works, no
horizontal scroll, without JavaScript all 12 gifts stay listed.
Rollback: the map release is untouched (holiday code is outside the map files). To remove the campaign: revert the site
commit (`git revert a17ac6a2` in the site checkout, then `python -m studio.release site`), or in the studio repo set
`SEASON_NAV` to empty and remove the `install_giftfinder()` call, rebuild, release. Previous site commit: 9dd3e73c.

## 5. Channels (holiday mix: ~65% normal GTA 6 / 25% gift / 10% experiments)

- **Shorts (ops worker):** 4 candidates by Sat Dec 5 (EN storage that works, EN digital gifting, ES regalos que sirven,
  ES cómo regalar en digital), registered as reserves, placed only in free slots or permitted swaps from Dec 6. No
  Rockstar imagery, no prices, typed path vicereplay.com/gifts or /regalos on screen; no Amazon links in YouTube
  descriptions.
- **Instagram (main):** 3 carousels queued: Dec 3 13:00 gifts by console (EN), Dec 4 12:45 regalos por consola (ES),
  Dec 5 13:00 five gift mistakes (EN). Remaining concepts for Dec 8-22: accessories by budget (only once more maker list
  prices are readable), last-minute (digital) ideas (Dec 18+), new-console setup checklist (Dec 24-27). Story link:
  /v/gifts-igs/ (owner adds the sticker).
- **TikTok (owner posts by hand):** holiday Shorts go to the tiktok-files branch with captions once the worker has them;
  each delivery says "prepared, not posted".
- **Phases:** Dec 2-5 hub + finder + first assets; Dec 6-14 search visibility + gift Shorts + long-form; Dec 15-20
  compatibility and buying decisions; Dec 21-24 digital/last-minute (no delivery promises); Dec 25-31 new console
  owners + gift money; Jan 1-3 remove seasonal bits (menu removes itself), evaluate, keep the evergreen parts.

## 6. Long-form briefs (owner posts; 3-5 min, 16:9; original website recordings only)

**EN "GTA 6 gift guide: what actually works on their console (2026)"**
1. 0:00 The one question: PS5 or Xbox Series X|S (Rockstar: no PS4/Xbox One version). 2. 0:30 Screen recording of the
gift finder: pick a console, "already owns GTA 6", watch incompatible items disappear; "Not sure" path. 3. 1:15 Storage
mistake: USB stores PS5 games but can't play them; M.2 rules from PlayStation's support page; Xbox expansion card.
4. 2:00 If they don't have the game: Standard = digital or Code in Box (Rockstar), works on Series S. 5. 2:30 Last-minute:
PlayStation's gift-card line (quoted on screen). 6. 3:00 What not to buy (60 FPS TV myth, "free code" scams, wrong
region). 7. 3:30 Disclosure spoken + on screen: "Links in the description go to our site; some links there are affiliate
links." Description: clickable vicereplay.com/v/gifts-yt-en/ (long-form descriptions are clickable; Shorts aren't).
No hands-on claims, no prices, no product photos.
**ES "Regalos para un fan de GTA 6: lo que sí sirve en su consola"** (Spanish-first script, same structure; examples
in Latin American Spanish: "mando/control", "audífonos"; link vicereplay.com/v/gifts-yt-es/; Piper or the owner's voice).
Related video: the owner sets the long video as the Related video on the gift Shorts in YouTube Studio (manual-only per
`python -m studio.ytcaps --show`; the Spanish channel isn't phone-verified, so custom thumbnails stay blocked there).
YouTube's help pages on related videos and links couldn't be read here (support.google.com blocked).

## 7. Measurement (Saturday report, then weekly)

Baseline Nov 25-Dec 1 in content/learn/holiday-2026.json. Weekly: gift guide + /es/equipo/ + /es/guias/regalos-gta-6/
page views (`studio.webstats`), likely-human vs raw on /v/gifts-* (`studio.webquality`), finder uses (/e/gift/),
Search Console impressions/clicks per page, Amazon/Razer metrics only from imported reports (`studio.revenue`), revenue
per 1,000 visits only from verified earnings. Production time and Claude usage from `studio.usage` (main container).
