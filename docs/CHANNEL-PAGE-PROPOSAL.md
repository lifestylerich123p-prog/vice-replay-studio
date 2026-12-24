# Channel page update

**English: APPLIED Nov 29, 2026 ~13:54 UTC** after the owner's "update channel page" (tools/channel_branding.py --apply;
YouTube API read-back confirmed trailer nbxIU7S67c4 and the new description; keywords unchanged).
**Spanish: APPLIED Dec 23, 2026 9:40-9:41 PM ET** (owner Dec 23 "APPROVE ANY CHANGE THAT WILL HELP THE CHANNEL",
decision approve-helpful-changes-dec23; OWNER-TODO #17): `python -m studio.youtube_es description` + `trailer _JbXp_B8p1g`
through the Spanish-channel guard, both read back. What was applied differs from the Nov 29 draft below; see
"Applied Dec 23" at the end.
**English, Dec 23 9:39 PM ET:** only the stale map count changed ("52 spots" -> the site's current count from
site/map-pins.json, decision counts-from-data; `python -m studio.channel_en set`, read back). Since Nov 29 the live
English text is studio/channel_en.py (counted /v/ links); tools/channel_branding.py now sends that same text.
Every change is appended to content/learn/channel-branding.json "history".

Why (content/learn/subscriber-conversion.md): viewers who tap the channel name land on a page that promises formats we no
longer make, with a trailer that doesn't show what the channel is for. Nothing here is applied until the owner replies
**"update channel page"** (English), **"actualiza el canal"** (Spanish), or both. Then the main chat changes only these
fields through the YouTube API (brandingSettings) and reads them back. Each channel is decided separately.

## English channel (@ViceReplayTV-q8s) — applied Nov 29

| Field | Now | Proposed |
|---|---|---|
| Trailer for non-subscribers | jQbv5GPR3dk "GTA 6 tier list: Vice City is only B tier" (a format we stopped making) | nbxIU7S67c4 "GTA 6 Map: Every Secret and Exactly Where to Find It" (long guide; shows the map promise) |
| Description | promises "30+ spots", tier lists and streamer stories | text below |

Proposed description:

> GTA 6 answers, pinned on Rockstar's official map: where to find shops, secrets, cars and animals, and how things work
> (cars, money, controls). Every fact checked in 2+ sources; no story spoilers. 🗺️🌴
>
> 🗺️ Free interactive GTA 6 map (52 spots, tracks what you've found): https://vicereplay.com/guides/gta-6-map-leonida-places/
> 🚗 Keep, register and sell cars: https://vicereplay.com/guides/gta-6-stolen-cars-guide/
> 🔥 All guides: https://vicereplay.com/links
>
> A new GTA 6 Map Spot every morning, how-to tutorials every week.
>
> Español: @vicereplayes
>
> Independent fan channel. Not affiliated with Rockstar Games or Take-Two Interactive. Map: Rockstar Games' official
> Leonida map.

## Spanish channel (Vice Replay en Español)

| Field | Now | Proposed |
|---|---|---|
| Trailer for non-subscribers | fLmdQepmNpw (Bad Bunny radio Short) | keep for now; switch to the first Spanish-first question Short ("¿Se pueden comprar casas en GTA 6?") once it's public and has 72 h of data |
| Description | Miami/Latino angle + streamers and records | text below (keeps the Miami angle, adds the question series and the map) |

Proposed description:

> GTA 6 en español: respuestas a lo que de verdad preguntas (¿se pueden comprar casas?, ¿dónde vender joyas?), lugares
> en el mapa oficial de Leonida y el Miami real detrás de Vice City. Cada dato revisado en 2+ fuentes; sin spoilers de
> la historia. 🌴
>
> 🗺️ Mapa interactivo gratis: https://vicereplay.com/es/guias/mapa-gta-6/
> 🚗 Carros robados: quedártelos, registrarlos y venderlos: https://vicereplay.com/es/guias/carros-robados-gta-6/
> 🌴 Todas las guías: https://vicereplay.com/es/
>
> Canal de fans: no afiliado a Rockstar Games ni a Take-Two Interactive. Las imágenes oficiales pertenecen a sus dueños
> y las usamos con comentario propio.

Notes: no affiliate links in either description (YouTube isn't a listed Associates property); links point to our own
pages only. The licensing request is pending, so the descriptions make no claim of permission.

## Applied Dec 23 (Spanish)

- **Trailer for non-subscribers:** fLmdQepmNpw (Bad Bunny radio Short, 20 views) -> **_JbXp_B8p1g** "GTA 6: dónde comprar
  ROPA 👕". Evidence (YouTube Analytics, Spanish channel, views in each Short's first 7 PT days): _JbXp_B8p1g 280,
  OGRl6McD_WY zorro blanco 149, PqW97ApTpx0 camisa de Tommy Vercetti 138, g62Ny_RGMD4 meditar 127 (12 most-viewed public
  Shorts aged 8+ days compared). Public, gate state PUBLISHED, no entry in semantic-fixes.json or cut-claims.json, not in
  the Dec 21 list of public Shorts below "confirmed". 0 subscribers from it in those 7 days (as for almost every Spanish
  Short), so it is the best reach evidence, not proven conversion. The question Short from the Nov 29 draft never
  became the strongest one. Never y5GdfhrwDvM (held; `studio.youtube_es` refuses it).
- **Description** (studio/youtube_es.py DESCRIPTION): says what the channel answers (dónde está / cómo se hace /
  secretos, plus the Miami angle), the real rhythm ("Shorts nuevos casi todos los días": 2 a day on 12 of the 15 days
  Dec 9-23; it said "cada semana"), the same 3 counted links (/v/canal-es-mapa/, /v/canal-es-progreso/,
  /v/canal-es-guias/, so the conversion pilot's channel route is unchanged), the English channel, contact, and the
  "no afiliado a Rockstar Games ni a Take-Two Interactive" line. No count (nothing to go stale), no affiliate link.
- **Baseline for a later before/after look** (not a registered experiment; owner Dec 7: close experiments before
  registering more): Spanish channel Dec 9-21 PT: 1,369 views, 525 engaged, +4/-1 subscribers, 4 YT_CHANNEL views.
  Tiny numbers: any later difference is a signal at most.
- English readout before this run (experiment en-channel-page, now closed in experiments.json): subs per 1,000 views
  0.56 (Nov 15-28) vs 0.44 (Nov 30 - Dec 13), n = 24 vs 7 subscribers, views down 63% in between: inconclusive.
