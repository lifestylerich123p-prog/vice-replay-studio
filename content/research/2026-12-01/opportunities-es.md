# Spanish opportunities (2026-12-01): what Spanish speakers actually type

Research-only run for Vice Replay en Español (owner, Dec 1: "Make English and Spanish independently intelligent:
research actual Spanish-language search phrasing and player questions; Spanish is not a translation of English").
Nothing was booked, rendered, published, committed or pushed. Data: `opportunities-es.json` (12 opportunities, each
with a `proposal_draft` for content/learn/proposals.json); raw evidence: `es-demand-raw-2026-12-01.json`.

**Limits (read first)**
- Autocomplete shows what people type, **not search volume**. YouTube views are competition and interest evidence,
  **not search volume**.
- **Method.** 138 seeds went to YouTube suggest (`ds=yt`, `hl=es`, `gl=mx/es/us`) and to Google suggest (`hl=es`,
  `gl=mx/es/us`). I also ran an alphabet expansion of "gta 6 como / donde / que / se puede" (gl=mx).
  - Google gave nearly identical lists for MX, ES and US, so I count the three regions as one signal.
  - YouTube suggest is short for "how/where" seeds (often empty). Most of the "how/where" phrasing comes from Google.
- **YouTube Data API.** I made 6 `search.list` calls (relevanceLanguage=es, regionCode=MX, published since Nov 19,
  order=viewCount) plus `videos.list`. That gave 232 videos, 158 of them in Spanish.
- **Sources.** All third-party sources are **search summaries**: www.gtabase.com was not reachable from this session,
  and no other outlet was opened. Wikis count once. Jalopnik and BGR count once (same publisher group).

## What changed since Nov 30 (new signals)
1. **How Spanish speakers phrase things.**
   - They say "localizador", not "rastreador" (our Dec 4 Short and the carros-robados page say "rastreador").
   - They coined their own names: "el dinero del loro", "perdibles", "efigies talladas".
2. **Activities and missables have now overtaken "will it have X?" questions.** Examples: meditar, gimnasio,
   relación con Lucía, perdibles del capítulo 1, primera persona.
3. **Latino music is a real, searchable angle.** Phrases seen: "cocoteo fm lista de canciones", "bad bunny canciones
   confirmadas", "artistas latinos", "dembow dominicano".
4. **The biggest Spanish Shorts are mysteries and theories.** Examples: Mandy (12.6M views), the SOS island (1.7M and
   1.9M), "pareja desaparecida". All are about game content, none are news.
5. **The most-viewed Spanish GTA 6 Short (29M) is "Cuando vas al TACÓN".** It is strip-club comedy, so it is excluded.

## The 12 opportunities (ranked)
Ranking weighs four things: observed phrase strength, a Spanish-language gap, how ready the facts are, and production
cost. "RR" means RESEARCH_REQUIRED before production.

| # | Tema | Frase real (Dec 1) | Competencia en español | Hechos | Hook / first frame | Título borrador |
|---|---|---|---|---|---|---|
| 1 | El dinero del loro (Three Sheets, Key Lento) | `gta 6 loro dinero generador` (Google mx/es/us), `gta 6 dinero del loro` | no Short on it; one 17-min video "10 Ubicaciones de DINERO GRATIS" (226K) | 5 guides agree on the spot; amount disputed. **RR** (read 2 directly) | location-info: pin on Key Lento, "EL DINERO DEL LORO: JUNTO AL GENERADOR" | Dónde está el dinero del loro en GTA 6 |
| 2 | Lugares para meditar (10 spots / 18 meditations) | `gta 6 lugares para meditar`, `gta 6 meditar con lucia` | none in Spanish | corroborated in guides; Beebom counts 18 spots | location-info: map with 10 pins | Lugares para meditar en GTA 6: los 10 en el mapa |
| 3 | Lo que pierdes al cerrar el capítulo 1 | `gta 6 perdibles capitulo 1`, `gta 6 trofeos perdibles capitulo 1` | 6 videos at 106K-359K; 5 of them run 11-22 min | corroborated core (VGC, Bloxodes); trophy detail disputed | before-you-buy: 2-item checklist | Lo que pierdes si terminas el capítulo 1 de GTA 6 |
| 4 | Primera persona: what is and isn't possible | `gta 6 como poner primera persona`, `gta 6 no tendra primera persona` (YT) | Vandal, 34 s, 1.18M ("TRUCO") | corroborated: no full mode at launch; hidden-camera controls **RR** | myth-reality: "PRIMERA PERSONA: NO (SOLO AL APUNTAR)" | GTA 6 en primera persona: lo que sí se puede |
| 5 | Relación Jason–Lucía | `gta 6 relacion con lucia`, `gta 6 como subir la relacion` | 3DJuegos, 27 s, 218K | corroborated; level names exist only in English (VGC) | immediate-answer: 4-level bar | Cómo subir la relación con Lucía en GTA 6 |
| 6 | Cocoteo FM: artistas latinos | `gta 6 cocoteo fm lista de canciones`, `gta 6 artistas latinos` | SoyDevilEx 106-122K (they play the music) | host and genres corroborated; 3 previewed songs; full list **RR** | immediate-answer: "BAD BUNNY · EL ALFA · ROMEO SANTOS" | Cocoteo FM en GTA 6: canciones y artistas latinos |
| 7 | Dónde vive Mandy + the theory | `gta 6 donde vive mandy`, `gta 6 mandy es una asesina` | Filete de Games, 55 s, **12.6M**; EdgarFtw 3.7M | theory only (Rockstar has not confirmed); exact house **RR** | location-info + "TEORÍA DE FANS" tag | Dónde vive Mandy en GTA 6 (y la teoría de los fans) |
| 8 | La isla del SOS (#sendbeer) | `gta 6 isla sos`, `gta 6 ubicacion misteriosa` (topicscan recurring) | OnlyGOD 1.9M, MISSAFLOW 1.7M | 2 guides that disagree on the location: **RR** | visual-reveal: "SOS · #SENDBEER" | La isla del SOS en GTA 6: dónde está |
| 9 | ¿Se puede jugar con amigos? | `gta 6 se puede jugar con amigos` (YT, recurring since Nov 29), `gta 6 se puede jugar de 2` | none in Spanish | corroborated (single-player), but all pre-launch: confirm after launch | myth-reality: "CON AMIGOS: TODAVÍA NO" | ¿Se puede jugar GTA 6 con amigos? |
| 10 | Carro de Paul Walker (Penumbra FF) | `gta 6 coche paul walker ubicacion`, `gta 6 carro de paul walker` | Vandal 366K, eliaas 243K, Salvatretzzo 149K | corroborated; the pin exists; re-check | location-info: zoom to Vespucci Island | Dónde está el carro de Paul Walker en GTA 6 |
| 11 | Ponerse fuerte / gimnasio / engordar | `gta 6 donde estan los gimnasios`, `gta 6 gimnasio port gellhorn`, `gta 6 engordar` | FAZZGTA, 36 s, **5.2M** | mechanics corroborated; gym list **RR** | immediate-answer: "FUERZA = MÁS VIDA" | Cómo ponerte fuerte en GTA 6: gimnasio y peso |
| 12 | Las 3 efigies (misión de Kirk) | `gta 6 efigies ubicacion`, `gta 6 efigies en arboles` | none in Spanish | mission corroborated; positions **RR** | location-info: 3 pins in the swamp | Dónde están las efigies de GTA 6 (misión de Kirk) |

**Notes on the table**
- **Hook rotation.** location-info ×5, myth-reality ×2, immediate-answer ×3, before-you-buy ×1, visual-reveal ×1.
  There are no question openers.
- **Primary categories.** search-demand ×6, connected-tutorial ×3, competitor ×2, experiment ×1.
- **Titles.** All 12 are 60 characters or fewer and contain "GTA 6". None has a required CAPS word or a hashtag, and
  they use "carro", not "coche".
- **Ready soonest.** #10 (the pin exists), #2, #4, #5 and #9 need only a direct read of 2 sources.
- **Needs evidence first.** #1, #3 and #6 need one more step. #7, #8, #11 and #12 must wait for location evidence.
- **Biggest website gaps.**
  - There is no Spanish radio page; only `/guides/gta-6-radio-stations/` exists, in English.
  - There is no meditation page in either language.
  - There is no "perdibles del capítulo 1" section.

## Three Spanish-first concepts (not translations of English Shorts)

### A. "El dinero del loro" (search phrase coined by Spanish speakers; it doesn't exist in English)
- **First frame (location-info):** the official map zoomed to Key Lento, with a pin and "EL DINERO DEL LORO: JUNTO AL
  GENERADOR".
- **Narration (Piper):**
  1. "El dinero del loro está junto al generador."
  2. "Ve a la licorería Three Sheets, en Key Lento, y busca el loro atrás de la tienda."
  3. "Según las guías, primero tienes que deshacerte de los que cuidan el lugar; después, pregúntale al loro por el
     dinero."
  4. "Está en una rejilla al lado del generador, del lado izquierdo del edificio. Las guías no coinciden en cuánto hay,
     así que no te prometemos cifra."
  5. "¿Lo encontraste? Responde ✅ o 😭."
- **Sources needed:** 2 direct reads of Beebom, GTABoom, Insider Gaming or games.gg (spot, side and vent). The amount is
  never stated. The "illegal products" in the same building stay out.
- **Why it fits:** Spanish speakers named this stash themselves ("dinero del loro", "loro generador"). It is a practical
  money answer, one of the search types the growth audit names for Spanish. Nobody answers it in Spanish in under
  30 seconds.

### B. "Cocoteo FM: la radio latina de GTA 6" (real Latino angle, follow-up to our best pre-line-up video)
- **First frame (immediate-answer):** a "COCOTEO FM" card reading "BAD BUNNY · EL ALFA · ROMEO SANTOS", over an
  official Vice City street or beach screenshot. No clubs, no album art, no artist photos.
- **Narration:**
  1. "Cocoteo FM es la radio latina de GTA seis."
  2. "Bad Bunny es uno de los locutores."
  3. "Rockstar adelantó tres canciones: 'EoO' de Bad Bunny, el remix de 'Si es trucho es trucho' con Farruko y El Alfa,
     y 'Canalla' de Romeo Santos con El Chaval de la Bachata."
  4. "Suena reguetón, dembow, bachata y merengue."
  5. "¿Cuál emisora pones primero? Comenta."
- **No audio from any song** (Content ID; channel rule: no official GTA 6 music).
- **Sources needed:** Rockstar's radio announcement read directly (the Newswire URL wasn't found today). Univision or
  The Fader for the host. KeenGamer plus one more for the three previewed songs. The full ~15-song list stays
  "circulating, not confirmed" until a post-launch source or the game confirms it.
- **Why it fits:**
  - The Bad Bunny Short was the best of the 12 pre-line-up Spanish videos (n = 1, so not proof).
  - The phrases are typed in Spanish ("lista de canciones", "artistas latinos", "dembow dominicano").
  - The fact is real, so the Latino angle isn't forced.
  - It also supports a new Spanish website page, `/es/guias/radios-gta-6/`.

### C. "Haz esto antes de cerrar el capítulo 1" (meditation + missables: a recurring Spanish format, done short)
- **First frame (before-you-buy):** a checklist card, "ANTES DE CERRAR EL CAPÍTULO 1: ☐ MEDITA EN CASA DE JASON
  ☐ GUARDA EN OTRA RANURA", over an official Key Lento screenshot.
- **Narration:**
  1. "Antes de cerrar el capítulo uno, medita en casa de Jason."
  2. "Según varias guías, esa meditación solo existe en el capítulo uno, y la necesitas para el trofeo de las
     meditaciones."
  3. "Cuando empiezas la misión que cierra el capítulo, ya no vuelves al mundo abierto hasta el capítulo dos."
  4. "Guarda en otra ranura antes, porque GTA seis no deja repetir misiones."
  5. "¿Ya lo hiciste? ✅ o 😭."
- **Spoiler rules:** don't name the last missions or say what happens to the house.
- **Sources needed:**
  - VGC's chapter-1 warning and Bloxodes' missables, read directly.
  - Game8, whose table marks the trophy link as unconfirmed, so line 2 stays hedged.
  - For "no mission replay": the existing claim in gta6-no-mission-replay.
- **Why it fits:**
  - "Perdibles" is the Spanish word players type ("gta 6 perdibles capitulo 1", "trofeos perdibles capitulo 1").
  - Spanish creators made 6 videos on this, all 11-22 minutes except one 62 s Short; a 20 s answer is missing.
  - It links to opportunity #2 (meditation map) and to our published chapter-1 money Short.
- **Timing:** demand falls as players move past chapter 1, so this is time-sensitive. Book it in a free slot, not by
  displacing a booked item.

## Improve booked Spanish Shorts first (owner Nov 29: 3-6 days out)
- **gta6-keep-stolen-car (Dec 4, 12:30 PM, experiment slot, natural title already applied).**
  - Change the on-screen text, description and tags from "rastreador" to **"localizador"**, and do the same on
    `/es/guias/carros-robados-gta-6/`.
  - Phrases behind it: "gta 6 como quitar localizador (avanzado)", "carros sin localizador", "coches con localizador".
  - Then evaluate again (the fingerprint changes).
- **gta6-car-dealership (Dec 7, 7:00 PM, not an experiment slot).** "gta 6 como comprar coches" is YouTube MX's 4th
  suggestion for "gta 6 como", and Google MX has "como comprar carros" and "donde comprar carros". Consider "Cómo comprar
  carros en GTA 6", and say the answer in the first line.
- **gta6-barber-shop-where (Dec 7, 12:30 PM).** "gta 6 peluqueria" has a suggestion; "barberia" doesn't. Add
  "peluquería" to the description and tags.
- **gta6-sell-jewelry-where (Dec 3, 7:00 PM).** Google MX has "donde llevar / vender billetes marcados", and KeenGamer
  says Yasmani in Little Cuba pays best for them. That is one guide: add a line only after a second source confirms it.
- **Later (more than 6 days out):**
  - gta6-sin-doblaje-es (Dec 15): use the subtitle and language phrases, e.g. "gta 6 subtitulos español", "como poner
    en español", "se puede poner en español latino".
  - gta6-fishing-pays (Dec 16): "gta 6 como pescar" is YouTube's 1st-2nd suggestion for "gta 6 como" in ES and MX, so
    lead the title with "Cómo pescar…".

## Marked COVERED (no new Short)
These topics already have a Short or a Spanish page:

| Topic | Already covered by |
|---|---|
| Money and cheats | `como-ganar-dinero` and `trucos` pages, plus Shorts |
| PS4 / Xbox One / where to play / APK | `donde-se-puede-jugar` page, plus a proposal |
| Houses and garages | Dec 3 Short |
| Stolen, registered and bought cars | booked Dec 4, 7 and 15 |
| Masks, clothes, shoes, tattoos, barber | Shorts and pages |
| Official, interactive and map size; where it's set | map page; booked Dec 2 and Dec 10; the "Lugares reales de Miami" Short |
| Criminal profile | Spanish page |
| Passing time, switching character, fishing, hunting, photo mode, fast travel | booked Dec 13-17 |
| ATMs, key cloner, impound | Spanish pages |
| UFO, crab, Vercetti portal, Bigfoot, animals | booked Dec 5-13 |
| Length, chapters, price, storage, physical edition | pages and Shorts |

Full list with the phrases: `covered` in the JSON.

## Watchlist (research next, not produced)
- **Flipping a car.** "gta 6 como voltear un carro"; Skynex's 42 s Short has 326K views. Only Kotaku says it's
  possible after launch, and a pre-launch report says the opposite.
- **Legendary weapons.** Guides are thin and contradict each other, and gun imagery isn't allowed on cards.
- **Sharing the game on PS5, and playing offline.** Both recur in topic-backlog; read the platform support pages
  directly.
- **"capitulo 2 personas desaparecidas".** Possibly linked to the Mandy theory; spoiler risk.

## Excluded
- El Tacón, Jack of Hearts, and the sexual-venue phrases (strip clubs).
- Endings, and the choices around Arnold, Yago and Nicole (spoilers).
- Drug selling.
- Leaks, APKs, "gratis" and piracy.
- **"¿Lucía es dominicana?"**: no source says so; Vandal only says "herencia hispana". Do not produce it.
- Real-world money and "meses sin intereses" (commercial, and the Take-Two licensing hold applies).

## Flags for the main chat
1. **Vocabulary mismatch (localizador vs rastreador).** This affects a booked experiment-slot Short (Dec 4) and the
   most-linked Spanish page.
2. **Mandy and the SOS island are the largest Spanish Short audiences we found.** Both are theory or mystery, so they
   carry `claim_status: theory`, "fans dicen" in voice and on screen, and calm openings (no gore in the first 7 s).
3. **The EN chat's `opportunities-en.json` (same day) covers gym locations, Focus, bank vaults and radio posters.**
   Share facts with it, not scripts or topics; the Spanish order above comes from Spanish phrasing only.
4. **Network.** www.gtabase.com, the main map source for effigies, gyms and Cocoteo, is blocked in this session. A
   direct read needs that host allowed.
