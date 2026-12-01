# PS5 Pro guide + gift guide: concrete improvements (Dec 1, 2026)

Monetization specialist, research only. Nothing was edited, built, committed or published.

**Scope:**
- Sources: `site/guides/gta-6-ps5-pro-worth-it.json`, `site/guides/ps5-pro-gta-6-vale-la-pena.json` and
  `site/guides/gta-6-gift-guide.json`.
- Built pages in /home/user/vicereplay-site (built Dec 1, 10:46).
- Internal links were checked against the built site: **every internal link on the three pages resolves (0 broken).**

**Licensing hold:** these are updates to existing affiliate pages. The legal.md audit allows "Monday gift-guide refresh"
and existing pages. Add no official images. Razer links stay off these pages, because site/affiliates.json
`allowed_pages` is /gear/ and /es/equipo/ only.

**Fact base (read directly today unless marked):**
- **Sony, read Dec 1 12:35-12:37 UTC:**
  - M.2 page: PS5 Pro = "CFI-2000/7000 model group"; heatsink required; thickness up to 11.25 mm, width up to 25 mm.
  - GTA VI page: "clearing a minimum of 212GB"; "PS5 Pro Enhanced"; "Compatible display required"; "Vibration function
    and trigger effect supported (DualSense wireless controller)"; lists DualSense Edge, PULSE wireless headset and
    Pulse Elevate as accessories to explore.
- **Amazon, Dec 1 12:34 UTC:** B0BHJGV9WR is the 990 PRO with Heatsink 1 TB (MZ-V9P1T0CW), shipped and sold by
  Amazon.com.
- **merchant-comparison.md (Dec 1 01:30 UTC):**
  - SN850P B0C47ZX1WB: no featured offer at two checks.
  - Verified: DualSense B0FY6Y9WZT, Xbox controller B0F1J1JTKP, Xbox battery B08DFB4889, DualSense Edge B0DSQQ1P8D.
  - Sony sells a GTA VI Limited Edition DualSense (Black/White) on playstation.com.
- **Patch check (search, Dec 1):** no GTA 6 performance-mode patch has been announced. The Nov 18 Rockstar statement
  (via Kotaku, HotHardware, Notebookcheck, Engadget) still stands.

Priority: P1 = accuracy or customer value now; P2 = demand or usefulness; P3 = polish. "Who" is the main chat (site
build) unless marked owner.

---

## A. PS5 Pro guide (EN): /guides/gta-6-ps5-pro-worth-it/

| # | Improvement | Where | Evidence | Priority | Trust risk if left |
|---|---|---|---|---|---|
| A1 | **Drop or hold the WD_BLACK SN850P 2 TB link** (`/dp/B0C47ZX1WB`, "officially licensed for PS5"). Keep the Samsung 990 PRO with Heatsink 1 TB (`/dp/B0BHJGV9WR`) as the single example, with "listed by Samsung as PS5 compatible" | section "Keeping your PS5?", bullet 1 | No Amazon featured offer Nov 30 23:55 and Dec 1 01:32 UTC. B0BHJGV9WR re-verified Dec 1 12:34 UTC (heatsink model, Amazon.com) | P1 | A link to a listing with no new Amazon offer sends readers to third-party or marked-up sellers |
| A2 | Add Sony's size limit and heatsink timing to the "Add an M.2 SSD" table row. Suggested: "Yes: same steps as the PS5 Slim (CFI-2000/7000 model group); heatsink attached before install; up to 25 mm wide and 11.25 mm thick" | side-by-side table | Sony M.2 page and its video description ("CFI-2000 'Slim' and CFI-7000 'Pro'", "The M.2 SSD heatsink must be attached before installing"), read Dec 1 | P2 | None (adds precision) |
| A3 | New FAQ: **"Is the DualSense Edge worth it for GTA 6?"** Answer: not needed. Sony's GTA VI page lists vibration and trigger effects for the standard DualSense; the Edge adds remappable buttons, adjustable triggers, stick sensitivity and swappable profiles (Sony). Optional Amazon link `/dp/B0DSQQ1P8D` (verified Dec 1 01:30), labelled optional, never "needed for GTA 6" | `faq` | Autocomplete Dec 1: "is dualsense edge worth it for gta 6", "dualsense edge gta 6". Sony's GTA VI page names the Edge among accessories | P2 | Low |
| A4 | In "Not needed: a special controller", mention that Sony sells a **DualSense Grand Theft Auto VI Limited Edition** (Black or White) on playstation.com. Plain link, no affiliate; Amazon's White listing had no featured offer. Say the standard DualSense gets the same supported effects per Sony's GTA VI page. Don't claim the Limited Edition is "only cosmetic" (not verified) | "Keeping your PS5?" section | merchant-comparison.md (playstation.com read Dec 1). Autocomplete: "gta 6 controller ps5 black / white / where to buy" | P2 | Low. Without it, readers searching for the GTA controller find nothing on the page |
| A5 | Internal links to add: (1) `/guides/gta-6-pc-release-date/` next to "no performance mode before a PC version". The ES twin already links `/es/guias/gta-6-pc/`. (2) `/guides/gta-6-gift-guide/` in "Who should upgrade" for buyers shopping for someone else. (3) `/gear/#vr-advisor` (storage advisor) in the storage bullet. The page has `/gear/#ps5pro`; the advisor anchor is more useful for "will it fit" | sections | Built page links listed today: none of the three is present | P2 | None |
| A6 | Related-guides card: the page shows "GTA 6 Black Friday 2026: What Was on Sale". After Cyber Monday (Nov 30), prefer a current page (`/guides/gta-6-best-ssd/` or `/guides/gta-6-storage/`) if the builder lets shopping pages pin related guides | related block (tools/site_guides.py picks) | Built page Dec 1 10:46 | P3 | Stale-deal impression (register "fix first" #2) |
| A7 | When edits land, bump `modified` and the lede's "Updated Nov 30" note. Change "read Nov 30" to "read Dec 1" for the three Sony pages re-read today (GTA VI, M.2, USB) | lede, sources | today's reads | P3 | None |
| A8 | Keep as is: no price row ("Not quoted here"). Sony's GTA VI page shows a store price, which we never type. "Rockstar confirmed 30 FPS" stays "as reported" (TechRadar, TweakTown, HotHardware); optionally add Engadget's report of the same Kotaku statement as a fourth source | n/a | no new patch found Dec 1 | n/a | Typing Sony's price would break the no-typed-prices rule (store prices change) |

**Not recommended:**
- Re-titling. "Is PS5 Pro Worth It for GTA 6? Still 30 FPS: Our Verdict" already matches "ps5 pro for gta 6 worth it".
  Wait for Search Console data before changing it.
- Adding a PS5 Pro console affiliate link. No Amazon.com offer (Nov 30), and PlayStation Direct is not joined.

## B. PS5 Pro guide (ES): /es/guias/ps5-pro-gta-6-vale-la-pena/

| # | Improvement | Evidence | Priority |
|---|---|---|---|
| B1 | Same as A1: drop or hold `/dp/B0C47ZX1WB`; keep `/dp/B0BHJGV9WR` ("compatible con PS5 según Samsung") | as A1 | P1 |
| B2 | **Add the 3 FAQs the English page has and the Spanish one lacks** (ES has 8, EN 11): "¿Necesito una PS5 Pro para jugar GTA 6?", "¿Habrá un parche de 60 FPS en PS5 Pro?" (Rockstar told Kotaku on Nov 18, as reported by HotHardware/Notebookcheck: no performance mode before PC) and "¿En qué consola corre peor GTA 6?" (Series S, per Digital Foundry as reported) | ES autocomplete Dec 1: "gta 6 para ps5 o ps5 pro", "gta 6 ps5 pro vs ps5 fps", "gta 6 60 fps ps5 pro" | P2 |
| B3 | Same as A4 in Spanish: "Sony vende el DualSense Grand Theft Auto VI Limited Edition (negro o blanco) en playstation.com". ES autocomplete has the strongest controller signal: "gta 6 control ps5 negro / blanco / amazon / mexico / liverpool / coppel". Those are Mexican stores, so readers are often in Mexico. Say the Amazon links go to the US store (the page already says so in the box) | autocomplete Dec 1; merchant-comparison.md | P2 |
| B4 | Same as A2 (Sony's size limits, CFI-7000) in Spanish. Use Mexican number style ("11.25 mm", "5,500 MB/s") consistently. Some ES pages use Spain's "11,25" / "5.500" | Sony M.2 page Dec 1 | P3 |
| B5 | Internal link: `/es/guias/espacio-gta-6/` is already present. Add `/es/equipo/#vr-advisor` (storage advisor) next to the storage bullet; the page links `/es/equipo/#ps5pro` | built page | P3 |
| B6 | Terminology check passed: this page already uses "control" and "audífonos". Keep it that way (the advisor on /es/equipo/ doesn't; see gear-content-draft.md) | built page | n/a |

## C. Gift guide (EN): /guides/gta-6-gift-guide/

| # | Improvement | Where | Evidence | Priority | Trust risk if left |
|---|---|---|---|---|---|
| C1 | Same as A1: drop or hold the SN850P link. Keep the Samsung 990 PRO with Heatsink 1 TB for PS5 and the SanDisk Optimus GX C50 2 TB (`/dp/B0H8YDQQKW`, verified Dec 1 01:32) for Xbox | section 2, "Drives we link" | as A1 | P1 | as A1 |
| C2 | Update "exact listings checked on Amazon on Nov 30" to the date of the re-check made for the build (today: B0BHJGV9WR Dec 1 12:34 UTC, B0H8YDQQKW Dec 1 01:32 UTC). Never add stock counts ("Only N left") | section 2 | amazon-requirements.md 1(d) | P1 | A stale "checked" date undermines the claim |
| C3 | **Controllers: replace the two Amazon *searches*** in the page's gear block ("PS5 DualSense wireless controller", "Xbox Wireless Controller") **with the verified listings**: DualSense Midnight Black `/dp/B0FY6Y9WZT` and Xbox Wireless Controller + USB-C cable `/dp/B0F1J1JTKP` (both Amazon.com, Dec 1). Avoid `/dp/B0FY6X2XXY`, whose featured offer was "Amazon Resale" (used) | gear block (`gear: ["game","storage","gear"]` in tools/site_guides.py) | merchant-comparison.md | P1 | Searches show mixed sellers and versions and carry no compatibility note (fails the "compatibility noted" condition) |
| C4 | Section 3 "A second controller" has no product links in its own text. Add the same two listings inline after the disclosure (the page lede already carries it). Add one factual line: "The Xbox Wireless Controller runs on AA batteries (Xbox); the Xbox Rechargeable Battery + USB-C cable is a small add-on gift" (`/dp/B08DFB4889`, Amazon.com, Dec 1) | section 3 | xbox.com controller page (Dec 1, merchant-comparison.md) | P2 | Low |
| C5 | **Add the DualSense Grand Theft Auto VI Limited Edition** (Sony, Black or White) to section 3 as the themed gift option, linking playstation.com (no affiliate). Add: "availability changes; check before you buy". No price. Don't link Amazon's White listing (no featured offer, Amazon's high-price note). Don't link third-party "GTA 6 custom" controllers | section 3 | merchant-comparison.md (playstation.com read Dec 1). "gta 6 controller" is the strongest gear autocomplete (pre order, where to buy, amazon, black, white) | P2 | Low. Missing it, the page misses the main gift query |
| C6 | "What not to buy": add "**A DualSense Edge just for GTA 6**: the standard DualSense already gets the game's vibration and trigger effects (Sony's GTA VI page); the Edge is a comfort upgrade". Add "**A PS5 Pro for someone who already has a PS5**: same 30 FPS target; the Pro adds a sharper picture ([PS5 Pro guide](/guides/gta-6-ps5-pro-worth-it/))" | "What not to buy" | Sony GTA VI page Dec 1; PS5 Pro guide sources | P2 | None |
| C7 | Internal links to add: `/guides/gta-6-ps5-pro-worth-it/` (C6), `/guides/gta-6-ultimate-edition/` (the section 1 edition explanation; the page exists) and `/gear/` in section 3/4 ("all accessory picks by console"). Already present: best-ssd, xbox-storage-size, storage, physical-edition, best-settings, `/gear/#vr-advisor` | sections 1, 3, 4 | built page link list Dec 1 | P2 | None |
| C8 | Re-check "on Nov 30 PlayStation's US page showed the Upgrade as unavailable" before the next build. If it's still unavailable, re-date it; if not, remove the line. Not re-checked today | section 1 | dated claim | P2 | Stale availability claim |
| C9 | Related card "GTA 6 Black Friday 2026: What Was on Sale" → prefer a current page (same as A6) | related block | built page | P3 | Stale-deal impression |
| C10 | Title "GTA 6 Gift Guide 2026: Best Gifts for a GTA 6 Fan": "Best" is backed by the page's ordering logic (match the console first). Optional rename to "GTA 6 Gift Guide 2026: What to Buy a GTA 6 Fan (PS5 and Xbox)". Do it only with the Monday refresh and only if Search Console shows the old title isn't earning clicks | `title` | rule: no "best" without a reason | P3 | Low |
| C11 | Razer: **do not add** here. Razer is allowed only on /gear/ and /es/equipo/. Point "more accessory options" to `/gear/` instead | n/a | site/affiliates.json `allowed_pages` | n/a | Adding it would break the activation scope |

**Spanish gift guide: not recommended yet.**
- No Spanish gift query was in today's autocomplete set (no "regalo" phrase was tested, so this is not proof of zero
  demand).
- The Spanish purchase questions found ("que necesito para jugar gta 6", "control para gta 6", "gta 6 control ps5") are
  covered by the /es/equipo/ FAQ draft (gear-content-draft.md).
- Revisit only if Search Console (Windsor, read-only) shows Spanish gift impressions.

## D. Shared fixes the main chat can batch (all pages)
1. **SN850P (B0C47ZX1WB) appears on 5 built pages:** gift guide, gta-6-ps5-pro-worth-it, ps5-pro-gta-6-vale-la-pena,
   gta-6-best-ssd, mejor-ssd-gta-6. Decide once: either re-check it (untagged `/dp/`) on the build day, or swap it for
   B0BHJGV9WR everywhere. Then update content/affiliate.json `compat.storage` and content/learn/affiliate-link-status.json.
2. **Never link the no-heatsink 990 PRO ASINs** (B0BHJF2VRN, B0BHJJ9Y77, B0CHGT1KFJ) as PS5 storage. If a 2 TB option
   is wanted, B0BHJDY57J (990 PRO w/ Heatsink 2 TB) must first show an Amazon.com featured offer. It had a third-party
   one on Nov 30.
3. After the edits: run `python -m studio.sitecheck`, `python -m studio.site_stale`, and `python -m studio.affiliate
   status`. Add a line to site/live.json for the day.
