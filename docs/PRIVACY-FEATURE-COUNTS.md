# Privacy assessment: feature counts and site analytics

Nov 29, 2026: first assessment (6 counts). Dec 8: `aff`/`affrz` added (see below). **Nov 30, 2026: full inventory of all 11 counts** (owner, "NEXT AUTONOMOUS
DEVELOPMENT PHASE" #1: exact payloads, destinations, retention, purpose; whether IPs/identifiers are processed; whether
consent or disclosure is needed; disable anything that fails; keep synthetic tests out; "Do not describe analytics as
anonymous without verifying the underlying implementation").

## Result (Nov 30)
- **11 counts inventoried: 9 kept, 2 retired** (`first`, `catdone`): both were worked out from the progress saved in
  the visitor's browser ("had no saved progress before", "a category is now complete"), so they failed the standing
  rule *no tracker progress leaves the device without consent*. Their `/e/` pages stay (an old cached script may still
  load them) but carry no counter, so nothing is recorded. Tests: tests/test_progress.py FeatureCounts.
- **We never create or receive an identifier**: no cookies, nothing stored for counting, no query strings, no spot ids.
- **IP addresses are processed by third parties**, as with any web request: GitHub Pages (our host) receives and logs
  them; Cloudflare receives them with the counter's request. We can't see either. So the site's wording is
  "cookieless, totals only, no identifiers from us", **never "anonymous"**.
- **Disclosure: needed and done**: /privacy/ (EN) and the new /es/privacidad/ (ES) now name the host, the counter, what
  each receives and the feature counts in plain words, with the "don't count my visits" switch on both.
- **Consent banner: not added.** Reasoning (an assessment, not legal advice): nothing is stored on or read from the
  device for counting except the visitor's own opt-out flag; no identifier, no cross-site tracking, no ads, no sale, no
  combination with other data; we receive totals only. If the owner ever wants EU-proof certainty, Cloudflare's
  dashboard can exclude EU visitor data; that is a setting change, not needed for this assessment.

**Dec 6, 2026 (owner, "COMPANION APP EXPANSION" #1):** 2 counts added (`install`, `standalone`), same blank-page
method, once per visit (sessionStorage flag, not sent), off with "don't count my visits". The installable app keeps page
copies on the device (browser Cache Storage: at most 40 pages + 150 site files, own origin only, never `/e/` or `/v/`,
never sent anywhere); /privacy/ and /es/privacidad/ say so. Rollback: `APP_ENABLED = False` in studio/siteapp.py.

**Dec 8, 2026 (owner, "AMAZON ASSOCIATES — MONETIZATION RECOVERY": measure the funnel up to the affiliate click):**
2 counts added (`aff`, `affrz`), only on pages that already carry affiliate links (studio/sitelinks.py `AFF_COUNT_JS`,
added by the site build). Same blank-page method; nothing about the product travels (no ASIN, no link, no label): the
counted page's referrer is the guide's own path, which is how studio.webstats/studio.funnel know which guide sent the
click. The link itself is untouched: a direct amazon.com (or Razer) link, no redirect, no cloaking, nothing appended;
it opens in a new tab, so the guide stays open and loads the count. Off with "don't count my visits". /privacy/ and
/es/privacidad/ say so (updated Dec 8). Our number is page views with a click, **not Amazon's click count** and never
revenue. Tests: tests/test_affcount.py (a real-browser run that aborts every Amazon/Razer request).

**Dec 27, 2026 (night clock):** 1 count added (`clock`), same blank-page method, once per page view, when a visitor taps
Start or a bed button. It says only that a clock was started: never the time, the secret, a tick or a return visit. New
device-only storage, never sent: `vr-night-clock` (the time set), `vr-night-seen` (found secrets without a map pin) and
`vr-night-steps` (ticks on the night guides); /privacy/ and /es/privacidad/ say so. Off with "don't count my visits".

**Dec 27, 2026 (security review):** /privacy/ and /es/privacidad/ corrected: Razer links go through the Impact affiliate
network; the answers search (`ask`) and the gift finder (`gift`) are counted; the three once-per-visit counts (`install`,
`standalone`, `answer`) keep a short sessionStorage note (`vr-ev-*`, `vr-ans`) until the tab closes, never sent; the gear
page keeps the chosen console in this browser. So the earlier statement "nothing is stored for counting except the
opt-out flag" has not been true since Dec 6: those notes hold no identifier and exist only to count LESS.
tests/test_csp.py fails when a counted event or an enabled merchant is missing from either privacy page.

**Dec 27, 2026 (owner: interactive features):** 1 count added (`next`): the next spot was opened from the "Found it? Next
one" block on a guide (studio/guidenext.py, site/assets/vr-next.js). Assessed first: a fixed name, about the tap itself, never
which spot, no query string, nothing stored, off with "don't count my visits"; the next spot is chosen on the device from a list
every visitor gets the same. The block's button reuses `mark` and `uncompleted`, so those two now also come from guide pages (the
blank page's referrer is the guide's path, as with every count). Both privacy pages say so.

**Dec 27, 2026 (owner: interactive features):** 1 count added (`cheats`): the cheat finder was used on a cheats page
(studio/cheatfinder.py, site/assets/vr-cheats.js): a search, an arrow, a group, a cheat saved or the Big view opened, whichever
comes first. Assessed first: a fixed name, about the action itself, never which cheat or what was typed, no query string, nothing
stored for counting, off with "don't count my visits". Saved cheats (`vr-cheat-fav`) and best practice times (`vr-cheat-best`)
are kept in the browser because the visitor asked for it and are never sent or read for a count. Both privacy pages say so.

**Dec 28, 2026 (challenge list):** 1 count added (`challenges`): a box was ticked or a view chosen on the challenge list
(studio/challenges.py, site/assets/vr-challenges.js), whichever comes first. Assessed first: a fixed name, about the action itself,
never which challenge or how many, no query string, nothing stored for counting, off with "don't count my visits". The ticks
(`vr-challenges`) are kept in the browser because the visitor asked for it, and they travel only in the backup file the visitor
downloads. Both privacy pages say so.

## Inventory (what each count sends)
Every kept count does the same thing: at most once per page view per kind, the page adds a hidden frame that loads the
blank page `GET https://vicereplay.com/e/<name>/` (noindex, disallowed in robots.txt). That blank page runs the same
Cloudflare counter every page has. Nothing else is sent.

| Count | Exact trigger | Purpose | Status |
|---|---|---|---|
| mark | a spot marked found (map popup, tracker or, since Dec 27, a guide) | is the tracker used? | kept |
| uncompleted | a found spot unmarked | do people correct mistakes? | kept |
| filter | a layer, "hide found", "only saved", chapter or search change | are filters/search used? | kept |
| reset | progress reset on the map | reset use (and accidental resets) | kept |
| vehicle | a vehicle marked owned (tracker) | vehicle checklist use | kept |
| guide | a guide link opened from a map popup | map -> guide navigation | kept |
| next | the next spot opened from a guide's "Found it?" block; once per page view | does the block lead people on? | added Dec 27 |
| cheats | the cheat finder used (search, arrows, groups, a cheat saved or the Big view); once per page view | is the finder used? | added Dec 27 |
| challenges | the challenge list used (a box ticked or a view chosen); once per page view | is the list used? | added Dec 28 |
| export | a progress backup downloaded | backup use | kept |
| import | a progress backup restored | restore use | kept |
| route | the approximate route shown | route feature use | kept |
| install | the browser reports the site was installed as an app (`appinstalled`); once per visit | is the app used? | added Dec 6 |
| standalone | a visit opened from the home screen (installed app); once per visit | repeat use of the app | added Dec 6 |
| answer | an answer opened from the site search; the click leaves a one-time sessionStorage note, the next page counts it (never the query); once per visit | are search answers used? | added Dec 6 |
| aff | an Amazon affiliate link clicked on one of our pages (delegated click/middle-click listener on `a[rel~=sponsored]`); once per page view | which guides send buyers to Amazon (funnel step before Amazon's own count) | added Dec 8 |
| affrz | a Razer (Impact) affiliate link clicked on /gear/ or /es/equipo/; once per page view | same, Razer | added Dec 8 |
| clock | the night clock started (Start or a bed button on /night/, /es/noche/ or the bar on the six night guides); once per page view | is the night clock used at all | added Dec 27; never the time, the secret, a tick or whether the visitor came back |
| first | first thing marked/saved in a browser with no saved progress | new-user count | **retired Nov 30** (derived from saved progress) |
| catdone | a category just became fully found | completion | **retired Nov 30** (derived from saved progress) |
| test | our own end-to-end checks only | monitoring | never reported as use |

## Where the data goes
| Receiver | What it receives | Retention | Our access |
|---|---|---|---|
| GitHub Pages (host) | the normal request for `/e/<name>/`: IP address, browser type (User-Agent), the referring page (path + query such as `?layer=cars` or our own `utm_*` tags; never the `#spot` part, browsers don't send it) | not stated in what we could read | none |
| Cloudflare Web Analytics | the counter's report for that blank page: page URL, referrer, browser performance timings, a random per-page-load id (not stored on the device), the site token; the IP arrives with the request | not verified (see "Evidence") | totals only, via the read-only GraphQL key (`python -m studio.webstats`) |
| Our repo | daily totals per path from `studio.webstats` | kept in git | public repo: totals only, no personal data |

## Evidence and limits
- **Our implementation (verified Nov 30):** source review of site/assets/vr-map.js + vr-progress.js (only fixed
  literal names reach `/e/`; tests enforce it), and a browser run of the built site: no cookies, the only stored keys
  are the player's own progress keys, the `/e/` URLs carry no query string, and the retired names are no longer sent.
- **The counter's real payload, verified Nov 30 13:35 UTC on GitHub Actions (run 46429549522):** 22 reports
  captured, none sent. Fields: `bi, cls, eventType, fcp, firstContentfulPaint, firstPaint, lcp, location, memory, n,
  nt, ntapi, pageloadId, referrer, siteToken, st, startTime, timingsV2, ttfb, versions` = page URL, referrer, paint and
  load timings, a random per-page-load id, the site token and a few technical fields (`bi`, `memory`, `n`, `nt`, `st`,
  `versions`; sample values logged Nov 30 14:10 UTC from the synthetic browser: `bi` = browser engine + version and OS
  version {"be":"Blink","bev":"131","bv":"131","ov":"7"}, `memory` = rounded JavaScript heap sizes, `nt` = navigation
  type, `versions` = the counter's own version, `st`/`n` = small internal counters). No spot
  id, no saved progress, no cookie, no storage key besides the player's own progress; marking a spot sent only
  `/e/mark/`.
- **Re-verified Nov 30 18:55 UTC on GitHub Actions (run 46489140094, dispatched after the 12-guide release):** 22
  payloads captured, none sent, same field list; no spot id, saved progress, cookie or extra storage key.
- **How it's captured:** the "privacy-probe" step of tools/functional_check.js on GitHub Actions
  (every 6 h): it loads the real counter but replaces its send functions inside the page and answers the collector
  URL locally, so **nothing reaches Cloudflare**; it fails if the payload contains a spot id or saved progress, if a
  cookie or extra storage key appears, or if a retired event is sent. The field list goes to the run's log. (This
  container's network can't load the counter, so it reports NOT VERIFIED here.)
- **Provider statements (search-summary level, pages not opened: docs.github.com and developers.cloudflare.com are
  blocked from this network):** GitHub Pages docs: visitor IP addresses are logged for security; Cloudflare: Web
  Analytics uses no cookies, localStorage or fingerprinting, and the IP is discarded at the edge rather than stored.
  Re-read the live pages before relying on exact wording or retention periods.

## Our own tests never count
tools/functional_check.js blocks the counter and `/e/` (the privacy probe answers locally instead);
tools/promo_render.js, record_map_demo.js, shots.js and walk_render.js block both. tests/test_progress.py fails if any
browser script in tools/ loads pages without that block.

## Site search (Nov 30)
The search box loads one static file (/js/search-<lang>.json) and matches in the browser. What a visitor types is never
sent, stored or counted (tools/functional_check.js search-* fails if typing sends any request). Aggregating
unsuccessful searches would need a new privacy review first (owner Nov 30).

## Switch ("Don't count my visits")
/privacy/#dont-count and /es/privacidad/#no-contar switch off ALL counting for that browser (page views and feature
counts). The choice is the only thing saved (localStorage `vr-no-count`), at the visitor's request.

## Rules for any new count
Fixed literal name; describes the action just taken, never anything read from saved progress; no query string; no
new storage; re-assess here first; add it to studio/sitelinks.py EVENTS and the /privacy/ + /es/privacidad/ lists.
