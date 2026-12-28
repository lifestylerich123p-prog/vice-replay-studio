# The look of vicereplay.com

The look is put on the finished pages at the end of a build: `studio/skin/`, one module per part. It never changes a
page's words, links, addresses or dates.

| Part | What it does | State |
|---|---|---|
| base | colours, type, spacing, answer plate, buttons, icons (`base.css`, `icons.py`) | on |
| cards | guide lists, home cards, related cards: drawings, short facts, topic links | on |
| tables | tables as blocks on phones, answers on plates (`site/tables.json`) | on |
| guidetop | top of a guide: small drawing, heading, answer plates (`site/plates.json`), first paragraph, date, contents | on |
| menu | one header on every page (logo, search, language, tabs, popover menu; a `:target` link for old browsers), icons in front of headings | on |
| rest | map categories, answers, help, night clock, about and legal, links, 404; surfaces of the news page and the cheat finder | on |
| home | both home pages: night coast, search, three picture links, Leonida After Dark with the hours of `site/night.json`, lists | on |
| progress | score plate, skyline with one window per spot, next and today's spot, Passport, vehicles, closed settings, list of all spots | on |

Switches: `config/skin.json`. `enabled: false` gives the site as it was before the look, byte for byte
(only the app's own scripts, `sw.js` and `js/vr-app.js`, keep their lines about `/skin/` and the menu, `studio/siteapp.py`). `skip` lists pages
the look never touches (the PS5 Pro guide until its experiment is read on Dec 30: then take the line out).

## Order in the build (tools/site_guides.py)
1. `_skin.begin(SITE)`, first of all: the two hand-made pages (`index.html`, `gear/index.html`) go back to their version
   without the look, from `site/handmade/` in this repository (never published). Everything that patches those pages sees the old markup.
2. pages, `refresh_home`, `fix_lastmod`, sitemaps, fingerprints, share images, quick jump, press and focus styles
3. `_skin.install(SITE, page_words)`: every part that is on, in the order of `skin.PARTS`; its styles go into the page,
   `contrast.css` (Windows contrast themes) always last. `/skin/` holds only scripts, and also keeps the last two published
   versions of each for pages opened before a release (`_keep`; `skin/files.json` in the last commit of the site has the
   order; 200 KB at most)
4. `studio/csp.py`, last. `studio.sitelinks build` runs it again afterwards.

Dates: guides have a fingerprint; every other page carries `<meta name="vr-words">`, a mark of its words before the look,
and `fix_lastmod` compares with that. So a part may move blocks and add labels without moving a date.

**Editing a hand-made page by hand**: change `site/handmade/index.html` or `site/handmade/gear/index.html`, build, commit both repositories.
A build stops with a message if a dressed page was edited, instead of losing the edit.

## Writing a part
Your files, and only yours: `studio/skin/<part>.py`, `site/assets/skin/<part>.css`, `site/assets/skin/<part>.js` (only
if needed), `tests/test_skin_<part>.py`, `tools/skin_checks/<part>.js`. Then turn your switch on in `config/skin.json`.

```python
def apply(doc, rel, lang, ctx):      # one page; rel = "es/guias/x/index.html", lang = "en" | "es"; returns the page
def install(site, ctx):              # optional: work that isn't about one page
```

- `ctx.on` parts that are on. `ctx.art(slug)` drawing or tile of a guide, both languages. `ctx.fact(slug)` its short
  fact. `ctx.twin(slug)` the English guide of a Spanish one. `ctx.page(rel)` another page: use it only for things the
  look doesn't change (head, links), because that page may already be dressed. `ctx.note(part, text)` a line in the build log.
- `skin.picture(name, sizes)`: `sizes=""` in cards, else e.g. `"(min-width:900px) 560px, 100vw"`; `eager=True` for the
  one picture at the top. Only one high-priority picture per page: check whether the page already has one.
- `icons.svg(name)`: 24 px line icons in the text colour; add yours to `PATHS`.
- `ctx.script("<part>")` copies `site/assets/skin/<part>.js` with a hashed name and returns its address for
  `<script src="..." defer></script>`. No inline scripts, no inline handlers.
- `<body>` has `sk sk-home|list|guide|map|night|progress|other`. The class `sk-wide` gives a page the 1,240 px frame.
- Use the variables of `base.css` (`--night --s1 --s2 --mut --btn --plate --ink`, category colours, `--f1`..`--f7`, `--pad`)
  and its classes (`pl` plate, `b1` `b2` buttons, `i` icon). Don't redefine them in a part.
- The pages have old inline styles: a bare `nav{}`, `.lead{}`, `.card{}`, `ul{}` still apply. Pick class names that aren't in
  the page yet, and write `.sk .name` where an old rule wins.
- Fail loudly: when the markup a part expects isn't there, raise `ValueError` with the page's name.

Rules that hold for every part: running it on its own result changes nothing; titles, descriptions, headings, words, links and
addresses stay; sources and the affiliate line stay visible, the line above the first affiliate link; works without
script; 44 px targets, contrast 4.5, visible focus, no sideways scroll at 320 px, layout shift under 0.05.

## Home and progress
- Both parts move the blocks of the finished page; they write no copy of their own except labels ("Illustration", "All 58
  spots", the line under the skyline). A block they don't know stops the build with its text.
- The old menu stays in one piece on both home pages for the menu part (`nav.hmenu` + `.hero .brand`; Spanish `<nav>`).
- `site/assets/skin/progress.js` opens no storage: `vr-progress.js` draws and sends `vr-tracker`, and the look reads the page.
  A new category or spot in the map data gets its building, window and row by itself.
- The Backup section is closed at first: a check that clicks `#vrme-export` opens its `<details>` before.
- The answer to a backup, an import or a share (`#vrme-msg` in `.say`) is fixed at the top of the window: the app's bar and notices
  hold the bottom. It leaves after 12 s; a share text to copy by hand stays until × or Escape.
- Spanish marks show only "Marcar" on phones (`label()` in progress.js); the whole name stays in the button for screen readers.
- `home` needs `cards` (`skin.NEEDS`): with `cards` off both go, styles too. tests/test_skin_off.py builds the English home page with
  each part off, in a folder of links, and opens it. The Spanish gift box stands right after the first links.

## Pictures
`studio/siteart/` draws them in code (nothing is drawn during a build); the finished files are in `site/assets/art-guides/`
(square 240 px for phone rows, 480, 960; AVIF and WebP). Needs `resvg-py` and Pillow, only for drawing.

- New guide: a line in `site/pictures.json` under `guides`: `{"art": name}`, or `{"tile": {"text": "99"}}` /
  `{"tile": {"icon": name}}` for people and news. Without it the guide
keeps its old lettered card, the build log says so and tests/test_skin_cards.py fails. Spanish guides use their English twin's.
- `facts`: words of the guide's old card, word for word, both languages. Leave a guide out rather than inventing one.
  Phones show the fact without the description: read it alone, first of all when it is about a real person. Wrong when read alone = change the guide's `card` words and the fact together.
- New drawing: a recipe in `recipes.py`, `python -m studio.siteart draw --missing`, then look at it at both sizes
  (`python -m studio.siteart sheet out.jpg`).
- Never: Rockstar pictures, logos or their map, real brands, real console shapes, guns, sexualized people, words in a picture.

## Tables (`site/tables.json`)
One line per table of a guide, in page order, both languages, chosen by hand: `layout` (`row` name and answer side by side, `pair`
two columns with their labels, `lines` everything under the name, `table` stays a table), `plates` the columns that stand on a
plate, `labels` the columns whose heading is repeated on phones, `all` a plate also for words without a digit, `name` when the
row's name isn't in the first column. A new table works without a line: it gets a choice by rule and the build log shows it. Look at
it on a phone, then write its line (tests/test_skin_tables.py asks for it). All choices: `python -m studio.skin.tables <built site>`.
A table with a renamed or missing column, no header row, or rows of another length stops the build.
A code whose section heading ends in it ("Red Apple Orchard garage: 360782") links there from the table by itself.

## Answer plates (`site/plates.json`)
Two to four per guide, by hand, never made from bold text. `value` is copied from the guide, `to` is the id of the heading it leads
to, and the build stops when the value is no longer in that section or in the first paragraph. `why`: the value isn't in the first
paragraph, with the reason it doesn't conflict with it. `lede_only`: the section says it in other words.
- Changing a fact in a guide: change its plate too, in both languages. The build tells you if you forget.
- **A fact-check covers the plates**: `python -m studio.skin.guidetop [part of the address]` prints them beside their section.
  `studio.sitecheck` reads the built pages, so a claim we took back is found on a plate as well.
- A plate is read alone: a place nobody can enter says so in its label ("Casino 2 (locked)"). "About" in Spanish is always "aprox.".
- Where guides disagree there is no plate (Dog Island), or its label says what the value is ("Hours that fit every guide").
- No plates on deals, gifts, live news and pages without one short answer: their first paragraph stays right under the heading.

## One design on every page
What looks the same everywhere stands in `base.css`, and only there: section headings (no mark in front), first paragraph, date line
(behind the first paragraph on every page), boxes, notes, search fields. It is written weakly (`:where`), so a tool can differ on
purpose. A part never restyles these for one page. `node tools/skin_check.js <built site> joined` compares every kind of page and
opens every dressed page at 320 and 1280 px. The gear pages (`sk-gear`) and the interactive map keep their own body and column.
- Guides lists: heading, search, topics, then the words about the page.
- Drawings beside a heading carry their label; a guide without contents (news, prices) puts its first box in the side column.

## Speed and jumps
- **The styles stand in the page** (`<style id="vr-skin">`), each page only the parts it uses (`USES` in `studio/skin/__init__.py`), and so do the
  font faces: before the first text the browser waits for nothing but the page. A style file of its own came 0.2 s later on a slow phone, because it
  shared the line with the fonts. Don't bring one back. A new part or a class used on other pages: the check `joined` names a page
  whose styles were left out.
- **Body text (Montserrat) is `font-display: optional`**: a first visit on a slow line reads in the stand-in, the next page has the font. Swapping it
  in later broke lines anew and moved whole pages. Headings (Anton) do take over late; where a heading then has another number of lines,
  its page gets a narrower stand-in in `HEADING_FIT` (try 80, then 81.5 or 79).
- `joined` brings the fonts 0.7 s late on every kind of page and a tenth of the rest; `joined all` on every page (about 4 minutes): run it after new
  guides or a new heading. Limit 0.05.

## Checking
```
python -m pytest tests/test_skin*.py
node tools/skin_check.js <built site> base|cards|joined|visible|contrast|<part>
node tools/skin_check.js <built site> joined all
node tools/skin_check.js <built site> shots <folder> /guides/,/es/guias/ 320,390,1280 full
```
`visible` looks at the drawn page: disclosure above the first affiliate link, every affiliate link, source, table cell and card description seen.
Sizes: `config/perf-budgets.json` (raise one only with the reason written there). Build twice: the second must change nothing.

**Before a release run new browser checks in GitHub's browser too** (lesson L-ci-older-browser): `.github/workflows/tests.yml` pins Playwright 1.49.1
(Chromium 131), this machine has a newer one. Install that pair in a scratch folder, point `NODE_PATH` at it and run the `site` job's test list. There
`page.waitForFunction` fails under our security policy (poll with `evaluate` instead), and `setOffline` does not cut the app's worker (make the test
server refuse connections). `test_cross_fade` can end with "browser has been closed" in a local copy of that browser; GitHub's run decides.
A crash is not a pass (Dec 28: it hid a failure): run its page-return check there again without the fade (`tools/look_check.js --only "back and
forward" --style` with `look.PRESS` plus the comment `/*@view-transition*/`) before the release.

## The menu
`studio/skin/menu.py`, dict `W`: the words, tabs, pictured rows and list of both languages. A link shows only if its page exists; Gifts only while the
old menus carry it. An emoji in front of a heading becomes an icon (`ICON`; unknown ones stay), the emoji stays in the words, hidden.
`/404.html` carries a header per language, `html[lang]` shows one. The installed app has its own bar at the bottom, so its phone view hides the tabs.
New map category or help page: give it a drawing in `CATS` / `HELP` in `studio/skin/rest.py` (the build log says when one is missing).
`js/vr-app.js` (`studio/siteapp.py`) closes the menu when a page is left (so Back never shows it open) and when the keyboard moves past its last link.

## Windows contrast themes
`site/assets/skin/contrast.css`, for every part: these themes take away shadows, gradients and background colours. A new button, plate, bar or
pressed state drawn with one of those needs a real border or a system colour there. Check: `node tools/skin_check.js <site> contrast`.
