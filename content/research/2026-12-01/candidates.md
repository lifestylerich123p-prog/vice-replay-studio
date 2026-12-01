# Content candidates from the Dec 1 research (27 opportunities -> production decisions)

Owner Dec 1 (Autonomy 2.0 #7): move the 15 English + 12 Spanish opportunities through production; reject
unsupported or repetitive ideas; produce qualified candidates, not more reports. Evidence rule (owner Nov 30 + Dec 1,
studio/sources.py): a gameplay claim needs at least one source read DIRECTLY (or official / our own gameplay); search
summaries alone hold it. From this environment the guide/news hosts are refused (proxy 403); the owner was asked to
allow 19 hosts (docs/OWNER-TODO.md). Readable today: rockstargames.com (pages are mostly JavaScript), playstation.com,
xbox.com, news.xbox.com, our own site.

Status: PRODUCED (rendered + gate) · READY (official/first-party evidence readable, can be produced next) · HOLD
(needs a direct read of a blocked host or our own gameplay) · REJECT (reason).

## English (15 new)

| # | Opportunity | Demand evidence (research file) | Decision | Why |
|---|---|---|---|---|
| 1 | Thrax ("the Bugatti") location | autocomplete + 3-day recurring | HOLD | location from guide summaries only; needs a direct read (GameSpot/Game8) or gameplay |
| 2 | Randy's Wish List on the map | top video 359k views; guides disagree (15/16/20/22) | HOLD | conflicting counts: hold or cut, never word around (Nov 29 rule); needs direct reads |
| 3 | Zoo location | Google 1st suggestion | HOLD | "Waxman Island / Wildland Zoo" not corroborated by 2 searches today |
| 4 | Secret radio stations | 109k / 87k views | HOLD | poster locations from summaries; cards only (no station audio) once verified |
| 5 | BuckMe bank limit | 2 videos ~183k each | HOLD | official Rockstar Support article exists but the connection is cut from here; our guides now cite its one confirmed point (limits rise with story progress) |
| 6 | Gym locations | 331k views | HOLD | locations from summaries |
| 7 | Raise Focus (myth vs reality) | 267k views | HOLD | needs direct reads |
| 8 | Bank vaults | 392k views | HOLD | late-game mechanic; summaries only; spoiler risk to check |
| 9 | Weather stuck / Nov 30 update | 126k views | HOLD | patch notes live on support.rockstargames.com (unreachable here); re-check with patchwatch when readable |
| 10 | Snap Gun unlock | 85k views | HOLD | summaries only |
| 11 | Scuba gear after Chapter 1 | 60k views | HOLD | partial overlap with sunken-treasure; summaries only |
| 12 | Ocelot Jugular | 56k views | REJECT for now | single search-summary claim; folds into #2 if verified |
| 13 | '96 Pegassi Infernus | autocomplete | REJECT for now | unconfirmed; folds into #2 |
| 14 | Drift + Elegy | backlog 6 hits | HOLD | no written source; a real gameplay test (owner footage) would make it original |
| 15 | Zombix / Adrenaline | autocomplete | REJECT | single source; possible drug framing (topicscan filters drug topics) |

## Spanish (12 new; independent Spanish research, not translations)

| # | Oportunidad | Decision | Why |
|---|---|---|---|
| 1 | El dinero del loro (Key Lento) | HOLD | amount disputed; location from summaries |
| 2 | Lugares para meditar | HOLD | 10 spots from one guide (games.gg, blocked) |
| 3 | Lo que se pierde al cerrar el capítulo 1 | HOLD | VGC blocked; spoiler-light check needed |
| 4 | ¿Primera persona en GTA 6? | HOLD | Rockstar statement via TweakTown (blocked); official quote needed |
| 5 | Relación Jason y Lucía | HOLD | VGC blocked |
| 6 | Cocoteo FM (artistas latinos) | HOLD | track list from summaries; never station audio (Content ID) |
| 7 | Mandy (teoría de fans) | REJECT | fan theory can't carry a material claim (Nov 29) |
| 8 | Isla del SOS | HOLD | location from summaries |
| 9 | ¿Se puede jugar con amigos? | READY | PlayStation's GTA VI page read directly today: "1 player", "Offline play enabled"; Xbox Store listing readable |
| 10 | Carro de Paul Walker | HOLD | summaries only |
| 11 | Ponerse fuerte / gimnasio | HOLD | summaries only |
| 12 | Efigies talladas (Kirk) | HOLD | summaries only |

## Produced today instead (official / first-party evidence, read directly)

- **gta6-remote-play-phone (ES)**, "GTA 6 para celular: la única forma real": Spanish demand "gta 6 para celular / APK";
  Xbox Wire + PlayStation pages read directly; AUTO_APPROVED for Dec 3 7:00 PM.
- Reserves placed (official sources re-read today): Remote Play EN Dec 2 8 AM, Vintage Pack EN Dec 3 8 AM, PS4/Xbox One ES
  Dec 3 12:30 PM.

## Next production (in order)

1. ES #9 "¿Se puede jugar GTA 6 con amigos?" (official: PlayStation "1 player"; Xbox Store) -> next free Spanish slot.
2. First-party map-tool Short "nearest spot you haven't found" (our own site, screen recording; owner priority #2) ->
   a week after the Dec 7 interactive-map Short (no back-to-back map-tool promos).
3. When the hosts are allowed: re-read the held where/how Shorts' sources directly (22 booked items) and the HOLD rows
   above, best demand first (EN #1, #6, #2; ES #2, #11).

## Update, Dec 1 (late morning): research hosts allowed, sources read directly

The owner allowed the 19 research hosts; 13 load as text (6 answer with their own bot check). Every fact below was read
on the original page and its quote machine-checked (`python -m studio.sourcecheck`); audit files in
`content/research/2026-12-01/audit/opp-*.json`; queued in content/learn/map-candidates.json (keys `dec1-*`).

| # | Opportunity | Decision now | Verified basis (2+ independent direct sources) | Left out |
|---|---|---|---|---|
| EN 1 | Thrax | READY | two ways: Randy's Mansion Thrax (Chapter 3) and Andrew Node's No Flusher tags (Game8, PowerPyx, PC Gamer, GTABase) | Boone Speedway trailer spot (single) |
| EN 6 | Gyms | READY | 9 gyms in Vice City, Muscle Sands free, prices; strength = max health (PowerPyx, Game8) | per-gym neighborhoods (Game8 only) |
| EN 2 | Randy's Wish List | HOLD | count disputed (15/16/longer); GTABase repeats PowerPyx | owner screenshot of Map > Robberies would settle it |
| EN 4 | Secret radio stations | READY | 2 stations, 5 posters, The Vault + La Perle posters (5 outlets) | station audio (Content ID), club images |
| EN 10 | Snap Gun | READY | Chapter 3 via Yasmani's first delivery (Game8, GTABase) | PC Gamer's different trigger mission |
| EN 7 | Focus | READY | activities that raise it; meditation (4 sources) | the "5-second" loop (PowerPyx only): said as unconfirmed |
| EN 11 | Scuba gear | READY | Kenton's boat in Key Lento after Island Dreams (follow-up of gta6-sunken-treasure via studio.opportunities) | |
| ES 10 | Carro de Paul Walker | READY | green '97 Penumbra FF, house garage on Vespucci Island (VGC, Game8, Dexerto, GamesRadar, Shacknews) | registration cost (conflict) |
| ES 2 | Lugares para meditar | READY | unlock, 18 meditations, last spot on Mount Kalaga | spot count (9/10/11 conflict: not said) |
| ES 11 | Ponerse fuerte | READY | strength = health, free weights at Jason's house, 9 gyms, Muscle Sands free | Starlet Motel gym (single) |
| ES 5 | Relación Jason y Lucía | READY | 4 levels, D-pad check, what raises/lowers it | level names, endings (spoilers) |
| ES 4 | ¿Primera persona? | READY | no full first-person mode; first-person look while standing still / scoped aim | button names, phone glitch (changing) |
| ES 1 | Dinero del loro | READY | Three Sheets in Key Lento, parrot points to the vent by the generator (GamesRadar, Game8) | the amount (conflict: said as disputed) |

Spanish sources (es.ign.com, Vandal, 3DJuegos, HobbyConsolas, Xataka) are outside the network allowlist: Spanish topics are
verified from English originals and written natively in Spanish.
