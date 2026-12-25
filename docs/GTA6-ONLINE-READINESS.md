# GTA VI Online: launch response (Impl 002.4, Dec 6)

Status on Dec 6, 2026: **no GTA VI Online has been announced.** PlayStation's and Xbox's official listings, both
read directly on Dec 6, call GTA VI "a single-player experience". The record of what is confirmed, what is only
reported, and which GTA V Online features must never be presented as GTA VI features is in
`content/learn/gta6-online-readiness.json`. The test `tests/test_online_readiness.py` keeps it honest.

Nothing on this page creates a public page, a Short or a post. It only says what to do when Rockstar announces one.

## 1. Detection (already automated, free)
- `python -m studio.patchwatch` (2:04 AM run) prints `ONLINE LEAD (headline only, not a fact)` when a headline names
  GTA 6/VI, online or multiplayer, and an announcement word. It never changes anything.
- `ONLINE OFFICIAL SIGN` (Dec 24, `studio/officialwatch.py`, same run): PlayStation or Xbox no longer says "single-player
  experience" about GTA VI. A reason to look at Rockstar's Newswire, not proof. `OFFICIAL NEWS`: a new Newswire post that
  names GTA 6 and online. Both repeat every night until marked handled.
- `python -m studio.radar` (breaking-news runs, report-only) and the 1:05 PM report carry the lead to the main chat.

## 2. Verification (main chat only)
1. Read the official source directly: Rockstar Newswire (rockstargames.com/newswire), Rockstar Support, or a
   Take-Two press release. Use `python -m studio.sourcecheck grep <url> "<phrase>"`. Run
   `python -m studio.sourcecheck access <host>` before you call a host unreadable.
2. Add each fact to `confirmed` with `"class": "official"`, `"read_directly": true`, the date and the URL. A headline,
   a leak, an earnings-call reading or another creator's video stays in `not_confirmed` with its `claim_status`.
3. Change an area's `status` to `confirmed` only when its own facts are confirmed. Other areas stay `unconfirmed`.

## 3. Response (existing tools, existing gates)
| Order | What | Tool / gate |
|---|---|---|
| 1 | Correct the two existing online guides (EN `gta-6-online`, ES `gta-6-online-cuando-sale`) | `tools/site_guides.py` → `python -m studio.release site` |
| 2 | `site/live.json` line with the official link | site build, `studio.site_stale` |
| 3 | Re-check every video that mentions online (list: `episodes` in the readiness file, `gta6-con-amigos-es` first) | `python -m studio.approvals factcheck`; a changed fact = cut or hedge, `cut-claims.json` |
| 4 | One timely Short per language, "GTA 6 online: what Rockstar said" (owner Dec 24, decision brand-lanes-dec24, as for PC), then only Shorts that answer one question Rockstar has answered | `python -m studio.kits online` (fact sheet + which Shorts are unlocked); normal gate, free slots only |
| 5 | Guides per confirmed area, from `item_template` | 2+ sources rule, official class preferred, EN and ES decided separately |

Not allowed at any step: speculative pages ("what GTA 6 Online could have"), GTA V Online features presented as
GTA VI, leaked material, Rockstar logos, new merchants or affiliate placements (accessories use only the existing
/gear/ and /es/equipo/ placements and their gates), paid generation, or extra slots beyond 2 a day per channel.

## 4. Measurement
Per language, at 24 h / 72 h / 7 d: Search Console impressions and clicks for queries containing "online" or
"multijugador" (`python -m studio.search_demand`, Windsor Search Console pull), and visits to the two online guides
(`python -m studio.webstats`). Unavailable data stays "unavailable".
