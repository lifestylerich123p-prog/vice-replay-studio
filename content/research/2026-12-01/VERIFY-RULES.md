# Verification rules for research helpers (Map Intelligence phase 2, Dec 1 2026)

You verify GTA 6 (released Nov 19, 2026) location facts for Vice Replay. Research only: no git, no commits, no posting,
no edits outside your output folder. Repo: /home/user/vice-replay-studio.

## Reading sources
- WebSearch only FINDS URLs; a search summary is never evidence.
- Read: `cd /home/user/vice-replay-studio && python3 -m studio.sourcecheck fetch <url>`;
  search inside: `python3 -m studio.sourcecheck grep <url> "<regex>"`;
  every recorded quote must pass `python3 -m studio.sourcecheck quote <url> "<exact words>"` (prints FOUND). Short
  quotes (< 25 words); "..." joins two fragments that appear in order.
- Readable: www.gtabase.com, www.powerpyx.com, game8.co, www.ign.com, www.dexerto.com, www.gamesradar.com,
  www.pcgamer.com, kotaku.com, www.polygon.com, www.eurogamer.net, www.shacknews.com, www.videogameschronicle.com,
  egamers.io, www.rockstargames.com.
- Never try (blocked or bot-protected; never work around): every map site (gta6map.io, mapgenie.io, gamemapa.com,
  gta6maps.io ...), fbritoferreira.github.io, gtadb.org, stateofleonida, theclick.gg, gamespot.com, thegamer.com,
  sportskeeda.com, beebom.com, mobalytics.gg, redbull.com, games.gg, destructoid.com, tweaktown.com, notebookcheck.net,
  insider-gaming.com, gfinityesports.com. A refused/bot-protected/unreachable fetch: move on, never retry.
- Never use leaked material or pre-release speculation as evidence.

## Independence (source lineage: content/learn/source-lineage.json)
- GTABase = one source; GameMapa and Open GTA 6 Map copy GTABase (never count them separately).
- IGN + Eurogamer = one group. PC Gamer + GamesRadar share an owner (note it; count both only if clearly separate work).
- A page that cites/relays another outlet for the fact: record "relays": "<outlet>"; it doesn't count.
- verdict "verified" = 2+ independent sources (or one official Rockstar page) whose quotes EXPLICITLY state the exact
  claim; "single-source", "conflicting", "not-found" otherwise.

## Semantic support (owner: "quotation matching is not proof of semantic accuracy")
For every evidence item add "support": "explicit" (the quote itself states the exact claim), "partial" (states part of
it, or needs inference) or "context" (related, doesn't state it). Only "explicit" items may count toward "verified".
Add "quality": "official" | "guide-with-screenshots" | "guide-text" | "news" | "relay".

## Axes (owner: verify each separately; a shop existing does not prove its coordinates; an official map label does
not prove a mechanic)
Each fact carries "axis": one of
- "exists" (it is in the game), "name" (exact official/in-game name), "category" (what kind of place/thing),
- "area" (district / region / named area), "coordinates" (exact position: street, landmark, or a map screenshot
  showing it; text that only names an area is NOT coordinates), "unlock" (chapter/mission/edition/time requirement),
- "functionality" (what you can do there / how it works), "price" (only with 2 explicit independent sources).
Exact coordinates can rarely be verified from text: say so ("coordinates": not-found) rather than infer.

## Output fields (one JSON file per location)
{"id", "kind": "pin" | "candidate", "pin_id" (for existing pins), "name_en", "name_es", "category", "priority",
 "district", "region", "location_status", "coordinate_precision": "exact" | "landmark/street" | "district" | "region" |
 "unknown", "mechanic_status", "facts": [{"fact", "axis", "verdict", "evidence": [{"url", "publisher", "origin",
 "published", "quote", "support", "quality", "relays"?}]}], "conflicts": [], "left_out": [], "spoiler_risk",
 "unlock", "time_dependent", "public_text_check" (pins only: see the task), "content_potential", "gameplay_test",
 "checked": "2026-12-01"}
location_status: OFFICIAL_CONFIRMED | INDEPENDENTLY_CORROBORATED (area verified by 2+ explicit independent sources AND
precision district or better) | APPROXIMATE (exists verified, area only broad) | CONFLICTING | COMMUNITY_REPORTED |
UNVERIFIED. Be honest: never upgrade to reach a number. A failed check is a valid result.
