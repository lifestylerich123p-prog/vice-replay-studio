# Website measurement: what we can see today (Phase 6 #9, checked Nov 26, 2026)

| Source | Status | What it gives | Access needed (minimum) |
|---|---|---|---|
| Google Search Console | **AVAILABLE** (Windsor.ai, read-only, `sc-domain:vicereplay.com`) | clicks, impressions, position by page and query (`content/learn/searchconsole-<date>.json`) | none more |
| Cloudflare Web Analytics | **AVAILABLE since Nov 29** (owner's account key, Account Analytics **Read** only, saved as a network secret for `api.cloudflare.com`; account found at run time, its ID never stored) | `python -m studio.webstats [--days N]` -> `content/learn/web-<date>.json`: page views, visits from outside, by day/page/referrer/country, `/v/<slug>/` short links = clicks from our videos, Spanish pages; also in `studio.status` and `studio.promo track`. 7 days = exact; longer windows can be sampled by Cloudflare and are labelled ESTIMATES. Returning visitors: not measurable (cookieless). Includes the owner's own visits | none more |
| Short-link pages `/v/<slug>/` | live for every location/map Short (EN + ES) | one path per Short, counted by Cloudflare (studio.webstats `video_links`); UTM kept on the target page | none more |
| Google Analytics 4 | not set up | sessions, sources, engagement; needed later for ad networks (Mediavine asks for GA4) | owner: create a GA4 property (we add the tag + update /privacy/); optional |
| Bing Webmaster Tools | not connected (Windsor has a connector) | Bing clicks/impressions | owner: connect in Windsor (read-only); optional |
| Hosting logs | none we can read (static hosting) | — | — |
| Cloudflare zone Overview (Unique Visitors / Total Requests / Data Served) | **always 0, not a visitor count** (checked Nov 29: the site answers from GitHub Pages, `server: GitHub.com`, no `cf-ray`, so no request passes Cloudflare's proxy) | nothing for this site | none: read Web Analytics instead (dashboard: Analytics & Logs → Web Analytics → vicereplay.com) |

Rules: read-only scopes only, never account-wide admin; until a source is readable the daily report says
"not measurable yet" (never an estimate).

## First real numbers (Search Console, last 7 days to Nov 25)
8 clicks, 341 impressions. Homepage 7 clicks / 73 impressions. Most impressions: /guides/gta-6-ps5-pro-worth-it/
(126, avg position 11.3; query "is ps5 pro worth it for gta 6" 26 impressions at 8.3) -> updated Nov 26 with two FAQ
answers for the queries people actually type ("60 FPS patch", "do you need a PS5 Pro") and Rockstar's Nov 18 statement.
Then /guides/gta-6-characters/ (46, pos 7.9), gift guide (39), unlock time (24). The new map/location guides have no
impressions yet (days old): re-check weekly before building more pages of the same kind.

# Long-form: assessment (Phase 6 #11)
- Evidence so far: long videos got ~0 related/browse traffic (Nov 24); the owner's Nov 26 rule holds new long videos
  until the ATM guide (public Nov 26) and the map-secrets guide (public Nov 27) pull search views.
- Candidate when that happens: **"GTA 6 shopping map: every store type and the first one you can reach"** (clothing,
  barber, tattoo, shoes, mod shops, gun-free): original structure (route from the start area, what each store unlocks,
  money tips, the interactive map walkthrough recorded from vicereplay.com), chapters per store, every location Short's
  "Related video". Not a concatenation of Shorts: new route segments, explanations and map demonstrations.
- Decision point: Fri Dec 4 (7 days of search data on both guides). Make it only if either guide shows search traffic
  (YouTube search views > 0 and growing) and the assets cover it without trailer clips.

## Cloudflare token: exact minimum (owner action, Phase 7 #11)
Cloudflare dashboard -> My Profile -> API Tokens -> Create Token -> Create Custom Token:
- Permissions: **Account | Account Analytics | Read** (nothing else: no Zone, DNS, Workers or Edit rights)
- Account Resources: Include -> the Vice Replay account only; optional: Client IP filtering off, TTL as you like
- Save it as a network secret in this environment's settings: host `api.cloudflare.com`, header `Authorization`,
  value `Bearer <token>` (never paste it in chat). Also add the account ID (not secret) to the environment variables as
  `CF_ACCOUNT_ID`. We then read Web Analytics (GraphQL `rumPageloadEventsAdaptiveGroups`: page views by path, incl. the
  `/v/<slug>/` video short links, referrers, countries) read-only.
- Checked Nov 26 (Phase 8 #14, search summaries of Cloudflare's docs): the GraphQL Analytics API needs a token with
  **Account Analytics: Read**, and Web Analytics data (`rumPageloadEventsAdaptiveGroups`) is queried per account with
  `accountTag` (= the account ID). Web Analytics is account-level, so restrict the token to the one account; there is no
  zone to restrict it to for this dataset. Sources: developers.cloudflare.com/analytics/graphql-api/getting-started/authentication/api-token-auth/ ,
  developers.cloudflare.com/fundamentals/api/reference/permissions/ .
- Re-checked Nov 26, 9:30 PM ET (owner Phase 10 #20): developers.cloudflare.com can't be fetched from this environment
  (host not in the network allowlist; not worked around), so this is again from search summaries, not the pages
  themselves: a Cloudflare staff answer on community.cloudflare.com (t/444678) says account-level GraphQL datasets need
  "Account Analytics: Read" (zone datasets would need zone "Analytics: Read", which we don't need); community examples
  query `viewer { accounts(filter: {accountTag: ...}) { rumPageloadEventsAdaptiveGroups(...) } }` with `count`,
  `sum { visits }` and `dimensions { requestPath }`. Endpoint to confirm on the first real call:
  `https://api.cloudflare.com/client/v4/graphql` (POST). If the token works but every count is 0, check that the
  beacon is actually ingesting (a community thread traced zeros to the beacon, not the token) before concluding
  "no traffic". Until the token exists, video -> website clicks are reported as "not measurable yet".

## Privacy-preserving tool usage (Nov 29 proposal; nothing installed)
Cloudflare Web Analytics (already on every page) counts page views only; it can't count clicks inside a page. What we
could measure without personal data, if the owner approves:
- **Free, no new service:** page views of /progress/, /es/progreso/, /gear/, /es/equipo/ and the map pages, once the
  read-only token below exists. That's adoption, not individual actions.
- **Tool actions (optional, $0 on Cloudflare's free Workers tier):** a tiny Cloudflare Worker that receives an event NAME
  only (e.g. `progress_export`, `tracker_vehicle`, `advisor_pick_ps5`, `affiliate_out_amazon`), stores counts per day in
  Workers Analytics Engine, and keeps no IP, no cookie, no ID, no progress data, no notes. The page would send it with
  `navigator.sendBeacon` only after a visible notice in the privacy policy. Needs the owner to create the Worker (Cloudflare
  dashboard) and a privacy-policy update; not built until approved.
- **Never sent:** player notes, found/saved lists, chapter, backup files.
Read-only token (owner, exact minimum): Cloudflare dashboard → My Profile → API Tokens → Create Token → Custom token →
Permissions: **Account → Account Analytics → Read** (nothing else) → Account Resources: Include → the one Vice Replay
account → no zone permissions, no edit rights → create, then save it as a network secret for api.cloudflare.com in the
environment settings (never in chat or the repo).
