# GTA 6 on PC: tracking and response (owner Dec 23, decision pc-coverage-dec23)

Status on Dec 23, 2026: **no official PC version of GTA 6 has been announced.** Rockstar's GTA VI page lists only
PlayStation 5 and Xbox Series X|S, PlayStation says the game "is only playable on PlayStation 5 consoles", and Xbox names
Xbox Series X and Series S (all read directly on Dec 23). The record of what is official, what is only reported,
estimated or alleged, and which of our pages and published videos state PC facts is
`content/learn/gta6-pc-readiness.json`. The test `tests/test_pc_readiness.py` keeps it honest.

Nothing on this page creates a public page, a Short or a post. It says how PC is watched and what to do when something
changes. PC topics are researched and scored like any other topic (`studio.oppscore`), in the allowed formats only
(how-to, where-to, explainer); never generic news Shorts, never download, crack or port intent, and no affiliate links
while the licensing hold stands.

## 1. Detection (automated, free, report-only)
`python -m studio.patchwatch` (2:04 AM nightly prep, step 0; docs/NIGHTLY-PREP.md) prints:
- `PC STATUS (official, read <date>): ...`: Rockstar's GTA VI buy block (platform names as whole words) and GTA VI's
  own `availableOn` flags in the Xbox Store's product data, read fresh. Saved as `content/learn/patches.json` `"pc"`;
  `python -m studio.brief` shows one line from it (after 3:00 AM it flags a missing 2:04 AM read, and it counts the
  official-page and headline leads).
- `PC OFFICIAL CHANGE: ...`: PC, Windows, Steam or Epic in Rockstar's buy block, or an `XCloud` / `PC` / `Handheld`
  flag (or a PC/browser/handheld entry in the "Play with" list) for GTA VI at Xbox.
- `PC STATUS: unavailable (...)`: a read failed. Never treated as "no change": read the pages by hand or re-run.
- `PC LEAD (headline only, not a fact)`: a GTA 6 + PC headline with a news word (announcement, report, rumour), like
  `ONLINE LEAD`. Each headline prints once. An announcement ("announced", "revealed", "confirmed", "release date",
  "system requirements", "coming to PC", a store page) is always a lead, never noise, even with FPS / DLSS / RTX words.
  A lead from Rockstar's own page (PC words outside its buy block, a changed Xbox cloud list) says so.
- `PC NOISE: n ...`: unofficial-port, takedown, piracy and scam headlines (free downloads, APKs, installers, key
  giveaways). One count line only: their titles are never printed, stored, named or linked, and they never show as a
  NEW PATCH HEADLINE. An official console patch that mentions PC (a 1.00x or dotted 1.0.x version, a "memory leak"
  fix, Remote Play) stays a patch headline.

Why two official reads: Rockstar's /VI text is only about 2.6 KB and its Newswire is a JavaScript shell, so headlines
are the second signal. Never use the Xbox FAQ page or the store's page text as a platform signal: their menus and
template text say "Windows 10/11" and "XBOX on PC" on every game.

Since Dec 24 the same run also reads Rockstar's Newswire itself (`studio/officialwatch.py`: headless browser, free), the
"single-player experience" line at PlayStation and Xbox, and the dates on Rockstar's Mod Guidelines and Terms, plus Spanish
headlines. Its alerts repeat until `python -m studio.officialwatch handled <key> "note"`.

`python -m studio.site_stale` (and `studio.doctor`, the site build) flags the platform-status pages when their declared
modified date is older than 7 days (EN + ES PC guides) or 14 days (`/es/guias/donde-se-puede-jugar-gta-6/` and its
English pair `/guides/where-can-you-play-gta-6/`). It also flags the reported March 2027 window ("early 2027", "before
the end of March 2027", "antes de que termine marzo de 2027") from 30 days before Mar 31, 2027.

## 2. Verification (main chat only)
1. Read the official source directly: rockstargames.com (GTA VI page, Newswire post), Take-Two's own press release,
   the PlayStation and Xbox Store listings. Use `python -m studio.sourcecheck grep <url> "<phrase>"`, and
   `python -m studio.sourcecheck access <host>` before calling a host unreadable. Steam, Epic and the Rockstar Store are
   refused by this network: say "Rockstar lists only ...", never "there is no Steam page".
2. Record each fact in `statements` with `"status": "official"`, `"read_directly": true`, the date, the URL and the
   exact quote. A headline, a leak, an earnings-call reading, a legal notice's wording or another creator's video stays
   `reported`, `estimate`, `rumor`, `allegation` or `official-legal-wording`, with how to word it.
3. Change `pc_version` from "not announced" only when Rockstar or Take-Two announces it on their own pages.

## 3. Response (existing tools, existing gates)
| Order | What | Tool / gate |
|---|---|---|
| 1 | Update the two PC guides (EN `gta-6-pc-release-date`, ES `gta-6-pc`) the same day | `tools/site_guides.py` -> `python -m studio.release site` |
| 2 | Update `/es/guias/donde-se-puede-jugar-gta-6/`, `/guides/where-can-you-play-gta-6/` and every page in `pages` that states the changed fact | site/guides/*.json, `studio.site_stale`, `studio.sitecheck` (cut-claims) |
| 3 | `site/live.json` line with the official link | site build, `studio.site_stale` |
| 4 | Re-check booked and public videos in `episodes` / `planned_episodes` | `python -m studio.approvals factcheck`; a changed fact = cut or correct, `cut-claims.json`, `studio.comments correct` for public ones |
| 5 | A Short only as a how-to/where-to with something a viewer can do, through the normal gate, free slots only | `studio.oppscore`, `studio.opportunities`; a timely announcement Short needs the owner's yes (one-big-verified-event exception) |

Not allowed at any step: a "GTA 6 PC requirements" table or price before Rockstar publishes them, a rumour or
estimate stated as fact, links to or names of unofficial projects, takedown notices or the people in them, piracy,
download or port angles (or any angle that skips owning the console and the game), leaked material, Rockstar logos,
new affiliate placements, paid generation, or extra slots beyond 2 a day per channel.

**The day it happens**: `python -m studio.kits pc` prints the fact sheet (every line "not said yet" until it has Rockstar's
exact quote, page and date: `python -m studio.kits fill pc <line> --quote ... --url ... --en ... --es ...`), the Shorts each
fact unlocks and the steps for the announcement and the release day. Mods: content/mods-rules.md, rules and safety only.

## 4. Measurement
Per language, at 24 h / 72 h / 7 d: Search Console impressions and clicks for queries containing "pc" or "computadora"
via the Windsor Search Console pull (unavailable after Dec 8: say so, never estimate it), autocomplete coverage via
`python -m studio.search_demand` (Google + Bing suggestions against our pages; it has no Search Console data), and visits
to the two PC guides via `python -m studio.webstats`. Unavailable data stays "unavailable"; one video never proves a
format.
