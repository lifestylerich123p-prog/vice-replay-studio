# Leonida Passport: design (item 1 of docs/WEB-TRENDS-2026.md)

Status: DESIGN APPROVED by the main chat Dec 27 with the changes in "Review changes" below. DESIGN ONLY. Code starts from the new main after the main chat's "release is out" message
(cheat-finder keys and the vr-map-found read/write rule change in that release). Owner Dec 27:
"make the app more modern ... truly interactive" + "Do what you think best". Split agreed with the
main chat: this helper builds the Passport; the main chat does quick jump, transitions, speed budget.

## What it is

A stamps section added to the existing progress page (/progress/, /es/progreso/), never a second
progress page. Stamps are worked out fresh on every visit from what the site already saves in the
visitor's browser. Nothing is sent anywhere, nothing is counted on a server, no account.

## Hard rules (from the main chat's review + our own)

- **No daily streak**, no countdowns, no "you'll lose it" wording, no leaderboard.
- A stamp only for something the site really saves. Never "guide finished" unless a saved
  checklist proves it.
- Counts come from the data files at build time (map-pins.json, vehicles.json, cheats.json), never
  typed into text. Stamp facts come only from our verified files.
- Spoiler-safe: a pin above the visitor's chosen chapter (`ch`) is never named; it counts only as
  "1 later-chapter spot".
- Read saved data fresh each time; if a key can't be read, say so and **never overwrite it**; its
  stamps show as "can't read your saved finds", not as lost.
- Our own drawings (inline SVG, neon outline). No official art, no map image (licensing hold).
- Page security policy (studio/csp.py): script in `/js/vr-passport.js`, no inline script.
- Off switches: ours in `config/passport.json` (nothing rendered when off), and the visitor's "Hide stamps" on the progress page; when off, nothing is drawn and nothing celebrates.
- Privacy pages (EN + ES) name the one new key.

## Saved data it reads (all existing; names confirmed against new main before coding)

| Source | Key today | Used for |
|---|---|---|
| Map finds | `vr-map-found` | spot stamps by category, overall map stamps |
| Story chapter | `vr-map-chapter` | spoiler filter |
| Vehicles tracked | `vr-track-vehicles` | vehicle stamps |
| Saved cheats | `vr-cheat-fav` (re-keyed by arrows in the release) | cheat stamps |
| Practice times | `vr-cheat-best` | practice stamp |
| Night clock | name TBD in the release | stamp only if it saves a real tick |
| Checked guide steps | name TBD | stamp only if a checklist is saved |

New key, the only one: `vr-passport` = `{"off": false, "seen": ["stamp-id", ...]}`. `seen` exists
only so a newly earned stamp gets one small "stamp earned" moment; deleting it loses nothing.

## Stamps

Categories and numbers are generated from map-pins.json (today: cars, eggs, wild, mods, shops;
places are landmarks, not finds). Each category has three tiers: first find, half, all.

| id pattern | EN | ES | Needs |
|---|---|---|---|
| `map-first` | First find | Primer hallazgo | 1 spot found |
| `map-10` | Ten down | Diez encontrados | 10 spots |
| `map-half` | Half of Leonida | Media Leonida | half of all spots (rounded up) |
| `map-all` | Every spot | Todos los lugares | all spots |
| `cat-<cat>-1` | e.g. "Wildlife: first sighting" | "Fauna: primer avistamiento" | 1 in category |
| `cat-<cat>-half` | "...: halfway" | "...: a la mitad" | half of category |
| `cat-<cat>-all` | "...: complete" | "...: completa" | all of category |
| `veh-first` | First ride logged | Primer vehículo | 1 vehicle tracked |
| `veh-all` | Full garage | Garaje completo | every vehicle in vehicles.json |
| `cheat-first` | Cheat saved | Truco guardado | 1 saved cheat |
| `cheat-groups` | One of each | Uno de cada tipo | a saved cheat in every cheat group |
| `cheat-practice` | Practice run | Práctica hecha | any practice time saved |
| `night-*`, `steps-*` | (after release) | | only if the feature saves it |

Category names (EN / ES) reuse the map's own labels so wording matches the map.

## Level

Level = share of available stamps earned (so it doesn't break when data grows):
0-9% Tourist / Turista · 10-29% Local / De aquí · 30-59% Explorer / Explorador ·
60-89% Insider / Experto · 90-100% Leonida Legend / Leyenda de Leonida.

## "Next one to find"

The unearned stamp closest to done (fewest items left), with a link to the map filtered to that
category. Skips later-chapter pins. EN "Next: 2 more wildlife spots for 'Wildlife: halfway' →",
ES "Siguiente: 2 lugares de fauna más para «Fauna: a la mitad» →".

## Page texts

EN heading "Your Leonida Passport"; intro "Stamps for what you've found and saved on this site.
Kept in this browser only." Empty state "No stamps yet. Mark a spot on the map to get your first."
Unreadable "We can't read your saved finds on this device, so these stamps are paused. Your data
is untouched." Off switch "Hide stamps" / "Show stamps".

ES "Tu pasaporte de Leonida"; "Sellos por lo que encontraste y guardaste en este sitio. Solo se
guarda en este navegador." / "Aún no tienes sellos. Marca un lugar en el mapa para conseguir el
primero." / "No podemos leer lo que guardaste en este dispositivo, así que estos sellos están en
pausa. Tus datos siguen intactos." / "Ocultar sellos" / "Mostrar sellos".

Fine print (both): stamps count this site's cross-checked lists, not the game's official 100%.

## Build plan

- `studio/passport.py` (like studio/guidenext.py, studio/nightclock.py): stamp list from the data files + bilingual texts + section HTML (data in a
  JSON script tag, CSP-safe type).
- `site/assets/vr-passport.js` + `site/assets/vr-passport.css`: reads keys, computes stamps, draws, celebrates new ones (off under
  reduced motion), off switch.
- One small hook in `tools/site_guides.py` progress_page; privacy page lines.
- `tests/test_passport.py`: counts from data, every stamp reachable, no spoiler names, ES/EN parity,
  no network calls, CSP (no inline script).
- Browser checks: 390 px and 320 px, keyboard only, reduced motion, storage blocked, unreadable
  `vr-map-found` left unchanged, chapter filter, off switch.
- Hand the branch to the main chat for review + `studio.release site`; rollback = revert.

## Review changes (main chat, Dec 27; these win over anything above)

1. Spot stamps count the progress page's own tracked list (spots listed by 2+ guides, 58 today,
   the same "x / N" the page shows), not every pin in map-pins.json, so "Half" and "Every spot"
   match and "all" is reachable. A category with fewer than 3 tracked spots gets one stamp
   (complete), not three tiers.
2. Module `studio/passport.py`; script + CSS in `site/assets/`; `config/passport.json` off switch.
3. If `seen` can't be saved (storage blocked/full), celebrate nothing, rather than on every visit.
4. Old pin ids: reuse the map's own old-id list (the `old` field the progress page already
   carries), so earlier finds still count.
5. Spanish levels: Turista / De aquí / Explorador / Experto / Leyenda de Leonida.
6. Night clock and guide-step key names arrive with the "release is out" message.
