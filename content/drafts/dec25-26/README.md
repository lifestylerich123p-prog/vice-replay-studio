# Christmas Day + after-Christmas website switch

**DONE: Dec 25 part live Dec 25, 5:58 AM ET; Dec 26 part live Dec 26, 5:50 AM ET (section 5 pages re-read, all still true). Left: re-read the
store pages on Dec 31 (both deals pages expire then) and build once on Jan 4.**

Prepared Dec 24 and corrected with an independent reviewer's exact wording. Order:

**Dec 25, about 7:30 AM ET**
1. Re-read the pages in `dec25-notes-and-comments.json` with `sourcecheck.fetch(url, refresh=True)`; newest patch still 1.003.001?
2. Insert the `dec25` entry of `live-entries.json` at the top of `site/live.json` (one entry, never the whole file).
3. Copy `gta-6-gift-guide.json` and `regalos-gta-6.json` over `site/guides/` (dated Dec 25; if the target changed since Dec 24, merge
   by hand: regalos got its Xbox One correction on Dec 24 already).
4. Build, website tests, browser check at phone width, release.

**Dec 26, morning**
5. Re-read section 5 below, copy `gta-6-deals.json` + `ofertas-gta-6.json` (merge with any newer edit), insert the `dec26` entry.
6. Code edits A-E in section 7 (note the date in `hardware-bridge-2026-12`: only the seasonal line changes there) and the Spanish title.
The Black Friday `expires` change is already in (Dec 24). Where the text below disagrees with this list, this list wins (the Xbox redeem
steps ARE readable at xbox.com/en-US/redeem and are in the drafts).

---

# After-Christmas switch: Dec 26, 2026 (drafts, nothing applied)

Written Thu Dec 24, about 3:15 AM ET. No file in the studio repo or the built site was changed.
**Do not publish these before Dec 26**: they carry `"modified": "2026-12-26"` and a live line dated Dec 26.

## 1. What the site does by itself on Dec 26: nothing

- The pages are static. Every date rule runs only when `tools/site_guides.py` builds the site; no workflow rebuilds it.
- Even a build on Dec 26 changes nothing seasonal: `SEASON_ON` (line 163) is true through Jan 3, 2027.
- `expires` in a guide hides nothing. It only makes `studio.site_stale` warn.
- `data-ends` items leave a list at the first build after their date. The only one now is Jan 20, 2027.
- First build on or after Jan 4: the 🎁 menu item, the 11 🎄 lines, the /links/ gift button and the gift cards on other
  pages go away. Without a build that day they stay.

## 2. What a visitor would still see on Dec 26

| Where | What is off | Fixed by |
|---|---|---|
| 11 Spanish pages (8 guide cards, the guides hub, /es/, the page itself) | Title "Regalos de GTA 6 para **Navidad 2026**" | Title proposal, section 6 |
| 11 pages: homepage, /gear/, 4 EN guides, /es/, 4 ES guides | "🎄 Shopping for a GTA 6 fan?" / "🎄 ¿Buscas un regalo…?" | Code edits A, B |
| /guides/gta-6-gift-guide/ and /es/equipo/ | 🎄 on the gift finder heading | Code edit C |
| Gift guide, EN and ES | "Last-minute" / "último minuto" heading; the useful after-Christmas part is near the bottom | Draft JSON |
| Gift guide EN, quick pick | "last-minute digital gifts" | Code edit D |
| Spanish gift page (wrong today too) | Says GTA 6 does not work on Xbox One. Xbox Wire says it streams there through Xbox Cloud Gaming | Draft JSON |
| Spanish guides hub | The gift page sits under "Noticias y cifras" | Code edit E |
| Both live pages | "Christmas Eve… make room tonight" / "Nochebuena…" stays on top until a newer line exists | Draft live.json |
| Deals EN + ES | "PlayStation Store Holiday Sale" rests on The Click only; PlayStation's blog and store are blocked here | Draft JSON |

Not false, left alone: the Black Friday page (a dated record), the Dec 20 and Dec 23 live lines (dated), "🎁 GTA 6 gift guide" on the
homepage and /gear/, and the 🎁 menu item. The owner's plan (decision `christmas-2026-campaign`, docs/HOLIDAY-2026.md) keeps the menu
item until Jan 3, and `studio/sitecheck.py` lists its label, so do not rename it.

## 3. The drafts

| Draft | Target | Change |
|---|---|---|
| `gta-6-gift-guide.json` | site/guides/ | New first section (move data, make room, redeem a card, spend cash); old "After Christmas" section folded in; "Last-minute" heading renamed; 1 FAQ; 2 PlayStation sources |
| `regalos-gta-6.json` | site/guides/ | Same switch in Spanish; Xbox One corrected in text and FAQ; 1 FAQ; 4 sources. Still no affiliate links |
| `gta-6-deals.json`, `ofertas-gta-6.json` | site/guides/ | PlayStation sale line replaced by what Xbox's own sales page showed on Dec 24; pointer to the gift guide |
| `gta-6-black-friday.json` | site/guides/ | Only `expires`: 2026-12-29 to 2027-01-31 |
| `live.json` | site/ | One new item on top, EN + ES |

Unchanged in all six: URLs, titles, meta descriptions, h1, Amazon links, prices, disclosures. No link anywhere points to a renamed
heading; `#vr-gifts` and `#faq` are not touched.

## 4. Steps for Dec 26

1. **Re-read the pages in section 5.** If one changed, fix the draft first.
2. **Check the base.** These drafts were made from the files with these sha256 starts:
   live.json `007730a1`, gta-6-gift-guide `995f2cf8`, regalos-gta-6 `4e2f5873`, gta-6-deals `20fae2fe`, ofertas-gta-6 `09579810`,
   gta-6-black-friday `28643b69`, site_guides.py `ba7eea15`. live.json, both deals pages and site_guides.py had uncommitted edits.
   **If a hash differs, do not copy the file over**: insert only the change listed above. For live.json that is only the first item.
3. Copy the files. Set the live item's `time` to the real time.
4. Replace "December 24, 2026" with the day you read the page, only for pages you re-read: deals and ofertas (lede, meta
   description, sections, note, FAQ, sources) and the new "read December 24" sources in the gift guides.
5. Make the code edits in section 7. Decide on the titles in section 6.
6. Follow `.claude/commands/publish-site.md`, then check `python -m studio.site_stale` and `python -m studio.sitecheck`.
7. Look at the gift guide in both languages on a phone width: quick answer, gift finder, then the new section.

## 5. Must be re-read on Dec 26

| Page | Supports |
|---|---|
| playstation.com/en-us/games/grand-theft-auto-vi/ | Full price, 212 GB, PS5 only |
| xbox.com/en-US/games/store/grand-theft-auto-vi/9P3H4968GRSM/0017 | Full price |
| xbox.com/en-us/promotions/sales/sales-and-specials | "Countdown Sale". On Dec 24 it gave no end date. If it is gone or you cannot read it, **delete the bullet and its source** |
| playstation.com/en-us/playstation-gift-cards/ | Digital products only |
| playstation.com/en-us/support/store/redeem-ps-store-voucher-code/ (and /es-mx/) | Menu path, 12 digits, region, one use, no transfer |
| playstation.com/en-us/support/hardware/transfer-games-saved-data-ps4-ps5/ (and /es-mx/) | Data Transfer path |
| The Amazon listings in `DEALS` | Only then change `DEALS_CHECKED` (now "Dec 20", so it is 6 days old on Dec 26) |

Move `expires` on the two deals pages (now 2026-12-31) only after the price re-read; the Xbox bullet's `data-ends` has the same
date. Move `LIVE_REVIEWED` only after re-reading the live pages.

If both stores still show full price, this can be added to the live item (no price needed):
- EN: `PlayStation's GTA 6 page and the Xbox Store still show no discount (both read today).`
- ES: `La página de GTA 6 de PlayStation y la tienda de Xbox siguen sin mostrar descuento (leímos las dos hoy).`

## 6. Titles and meta descriptions: proposals only, the main chat decides

| Page | Now | Proposed | Why |
|---|---|---|---|
| ES title (**do this one**) | Regalos de GTA 6 para Navidad 2026: qué sirve en su consola | Regalos de GTA 6: qué sirve en su consola (PS5 o Xbox) | The title is what shows on 11 pages. This single change removes "Navidad 2026" from all of them |
| ES description | …regalos digitales de último minuto y qué no comprar. | ¿Regalo para un fan de GTA 6, consola nueva o tarjeta? Qué sirve en PS5 y en Xbox Series X\|S, cómo canjear una tarjeta de PlayStation y qué no comprar. | "Último minuto" is over; it also shows as the card text on /es/ |
| EN title (can wait) | GTA 6 Gift Guide 2026: Best Gifts for a GTA 6 Fan (PS5 and Xbox) | GTA 6 Gift Guide: Best Gifts for a GTA 6 Fan (PS5 and Xbox) | Not wrong on Dec 26; "2026" looks old from Jan 1. Changing it can move its search position |
| EN description (optional) | Buying for a GTA 6 fan? Which edition comes in a box… | Buying for a GTA 6 fan, or got a new console or gift card? What to set up first, storage that fits each console, and what not to buy. | Matches the new first section |

## 7. Exact edits in tools/site_guides.py (not made)

Plain text swaps, no new date rule. All five were tried on a scratch copy: each old text occurs once and the file still parses.
Keep the `<!--XMAS-->` markers; the Jan 4 clean-up needs them.

**A. `install_holiday_links()`, Spanish line**
```python
# old
            line = ('<p class="box" style="margin:12px 0"><b>🎄 ¿Buscas un regalo para un fan de GTA 6?</b> '
                    '<a href="/es/guias/regalos-gta-6/">Guía de regalos</a> y <a href="/es/equipo/#vr-gifts">buscador</a>: '
                    'solo lo que sirve en su consola.</p>')
# new
            line = ('<p class="box" style="margin:12px 0"><b>🎮 ¿Consola nueva, dinero de regalo o un regalo por comprar?</b> '
                    '<a href="/es/guias/regalos-gta-6/">Qué configurar primero</a> y <a href="/es/equipo/#vr-gifts">buscador de regalos</a>: '
                    'solo lo que sirve en cada consola.</p>')
```
**B. Same function, English line**
```python
# old
            line = ('<p class="box" style="margin:12px 0"><b>🎄 Shopping for a GTA 6 fan?</b> '
                    '<a href="/guides/gta-6-gift-guide/#vr-gifts">Our gift finder</a> shows only what fits their console.</p>')
# new
            line = ('<p class="box" style="margin:12px 0"><b>🎮 New console, gift money or a gift to buy?</b> '
                    '<a href="/guides/gta-6-gift-guide/">What to set up first</a>, and a <a href="/guides/gta-6-gift-guide/#vr-gifts">gift finder</a> '
                    'that shows only what fits each console.</p>')
```
**C. Gift finder heading (line 2951):** `<h2 id="vr-gifts-h">🎄 {T["h"]}</h2>` becomes `<h2 id="vr-gifts-h">{T["h"]}</h2>`

**D. `QUICK_PICKS`, gift guide (line 3101):** `Other budgets and last-minute digital gifts:` becomes `Other budgets and digital gifts:`

**E. `TOPIC_RULES`, "money" row (line 616):** `"black-friday", "gift", "price"` becomes `"black-friday", "gift", "regalo", "price"`

A and B also appear on the PS5 Pro and storage guides, which are in the running `hardware-bridge-2026-12` experiment. Only the
seasonal line changes there, not the title or the product links; note the date in the experiment.

## 8. Later dates

- **Dec 31:** `expires` of both deals pages. They count as old from Jan 1.
- **Jan 4:** build once so the seasonal menu, lines and cards leave. The new A and B lines leave too, because they use the same switch.
- **After Jan 6:** the Christmas house guides and the Dec 24 live line mention the GTA Online event that ends Jan 6 (The Click).
- **No date:** "Free 30-day Amazon Prime trial: fast delivery" stays on 3 guides until the hardware experiment closes
  (`PRIME_LABEL_KEPT`). Amazon's page could not be re-read on Dec 24.

## 9. Not known

- PlayStation's holiday sale: not confirmed from an official page, because its blog and store are blocked here. The drafts do not mention it.
- When Xbox's Countdown Sale ends: its page does not say.
- Xbox's own steps for gift cards: its help pages came back empty, so the drafts say we could not read them.
- "30 FPS, PS5 Pro included" (existing line on both gift guides) was not re-verified: of its two English sources, TechRadar is blocked here and
  TweakTown showed a bot check; the Spanish page lists none. The PS5 Pro guides cite PC Gamer for the same quote since Dec 23, which is
  the source to add if you want one on both pages.

## 10. Checks run on a scratch copy

75 tests passed, 1 skipped (deal pages, stale checks, Spanish live page, related links, season, gift finder, Razer gate, Dec 24 visitor
fixes). Not run: the site build and the full suite, so the pages have not been seen rendered.
`.work/build.py` remakes the drafts from the current files and stops if a text it expects has changed.
