"""Dec 28 (owner Dec 27: "make the app more modern ... truly interactive"; design docs/PASSPORT-DESIGN.md, approved by the
main chat): the Leonida Passport, a stamps section on the progress page (/progress/, /es/progreso/).

Stamps are worked out in the browser, on every visit, from what the site ALREADY saves there: map finds (vr-map-found),
the chapter (vr-map-chapter, spoiler filter), vehicles (vr-track-vehicles), saved cheats and practice times
(vr-cheat-fav, vr-cheat-best), the night clock (vr-night-clock, vr-night-seen, vr-night-steps). Those keys are only
read, never written. The one key of its own is vr-passport = {"off": bool, "seen": [stamp ids]}: the visitor's
"Hide stamps" switch and which stamps they have already seen earned (each gets one "stamp earned" moment). Nothing is sent or counted.

No streak, no countdown, no leaderboard. Counts come from the data files (the progress page's 58 tracked spots today,
vehicles.json, cheats.json, night.json), never typed. tools/site_guides.py calls install() near the end, before the
security policy; everything sits between <!--PASSPORT--> and <!--/PASSPORT-->, and config/passport.json
{"enabled": false} + a rebuild takes it out again."""
import html
import json
import math
import re
import shutil
from pathlib import Path

from studio import cheatfinder, guidenext

ROOT = Path(__file__).resolve().parent.parent
CONFIG = ROOT / "config" / "passport.json"
PINS = ROOT / "site" / "map-pins.json"
VEHICLES = ROOT / "site" / "vehicles.json"
NIGHT = ROOT / "site" / "night.json"
ASSETS = ("vr-passport.js", "vr-passport.css")
PAGES = {"en": "progress/index.html", "es": "es/progreso/index.html"}
ANCHOR = '<h2 id="vrme-tracker">'          # the stamps go right under the big counter, above the completion table
BLOCK = re.compile(r"<!--PASSPORT-->.*?<!--/PASSPORT-->", re.S)
LINKS = {"en": {"map": "/guides/gta-6-map-leonida-places/", "veh": "#vrme-veh",   # vehicles are marked right on this page
                "cheat": "/guides/gta-6-cheats/", "night": "/night/"},
         "es": {"map": "/es/guias/mapa-gta-6/", "veh": "#vrme-veh",
                "cheat": "/es/guias/trucos-gta-6/", "night": "/es/noche/"}}
LEVELS = {"en": ["Tourist", "Local", "Explorer", "Insider", "Leonida Legend"],
          "es": ["Turista", "De aquí", "Explorador", "Experto", "Leyenda de Leonida"]}
LEVEL_AT = [0, 10, 30, 60, 90]             # % of all stamps earned (so levels hold when the lists grow)

T = {
    "en": {"h": "Your Leonida Passport", "intro": "Stamps for what you've found and saved on this site. Kept in this browser only.",
           "level": "Level:", "bar": "Stamps earned", "of": "{n} of {total} stamps", "empty": "Mark a spot on the map to get your first stamp",
           "next": "{n} more for “{stamp}”", "next1": "1 more for “{stamp}”", "done": "Every stamp collected. Nice work.",
           "earned": "Stamp earned: {stamp}", "earnedn": "{n} stamps earned: {stamp} and {m} more", "got": "Earned", "left": "{have} / {need}",
           "paused": "Paused", "all": "See all {total} stamps", "few": "Show fewer stamps",
           "unread": "We can't read some of your saved progress on this device, so those stamps are paused. Your data is untouched.",
           "hide": "Hide stamps", "show": "Show stamps", "hidden": "Stamps are hidden. Your progress is still saved.",
           "fine": "Stamps count the spots and vehicles on this site, not the game's official 100%.",
           "first": "First find", "ten": "Ten spots found", "half": "Half of Leonida", "every": "Every spot",
           "cat1": "{cat}: first find", "cathalf": "{cat}: halfway", "catall": "{cat}: complete",
           "veh1": "First ride logged", "vehall": "Full garage",
           "cheat1": "Cheat saved", "cheatgroups": "A cheat of each kind", "practice": "Cheat practiced",
           "clock": "Night clock set", "secret1": "First night secret", "secretall": "Every night secret", "steps": "Night guide done"},
    "es": {"h": "Tu pasaporte de Leonida", "intro": "Sellos por lo que encontraste y guardaste en este sitio. Solo se guarda en este navegador.",
           "level": "Nivel:", "bar": "Sellos conseguidos", "of": "{n} de {total} sellos", "empty": "Marca un lugar en el mapa para conseguir tu primer sello",
           "next": "Te faltan {n} para “{stamp}”", "next1": "Te falta 1 para “{stamp}”", "done": "Tienes todos los sellos. ¡Buen trabajo!",
           "earned": "Sello conseguido: {stamp}", "earnedn": "{n} sellos conseguidos: {stamp} y {m} más", "got": "Conseguido", "left": "{have} / {need}",
           "paused": "En pausa", "all": "Ver los {total} sellos", "few": "Ver menos sellos",
           "unread": "No podemos leer parte de lo que guardaste en este dispositivo, así que esos sellos están en pausa. Tus datos siguen intactos.",
           "hide": "Ocultar sellos", "show": "Mostrar sellos", "hidden": "Los sellos están ocultos. Tu progreso sigue guardado.",
           "fine": "Los sellos cuentan los lugares y vehículos de este sitio, no el 100% oficial del juego.",
           "first": "Primer hallazgo", "ten": "Diez lugares", "half": "Media Leonida", "every": "Todos los lugares",
           "cat1": "{cat}: primer hallazgo", "cathalf": "{cat}: a la mitad", "catall": "{cat}: lista completa",
           "veh1": "Primer vehículo", "vehall": "Garaje completo",
           "cheat1": "Truco guardado", "cheatgroups": "Un truco de cada tipo", "practice": "Truco practicado",
           "clock": "Reloj nocturno puesto", "secret1": "Primer secreto nocturno", "secretall": "Todos los secretos nocturnos", "steps": "Guía nocturna completa"},
}
JS_WORDS = ("of", "empty", "next", "next1", "done", "earned", "earnedn", "got", "left", "paused", "all", "few", "hide", "show")
# the line on /privacy/ and /es/privacidad/ (tools/site_guides.py); it leaves with the stamps
PRIVACY = {
    "en": "<li><b>Passport stamps</b> on the progress page are worked out in your browser from what you've saved on this site: "
          "spots, vehicles, your chapter, cheats and practice times, the night clock, secrets and guide steps. One note, "
          "<code>vr-passport</code>, remembers whether you hid the stamps and which ones you've already seen; it stays on "
          "your device and is never sent or counted. Clearing this site's data in your browser settings removes it.</li>\n",
    "es": "<li><b>Sellos del pasaporte:</b> en la página de progreso se calculan en tu navegador con lo que guardaste en este "
          "sitio: lugares, vehículos, tu capítulo, trucos y tiempos de práctica, el reloj nocturno, los secretos y los pasos de las guías. "
          "Una nota, <code>vr-passport</code>, recuerda si ocultaste los sellos y cuáles ya viste; se queda en tu dispositivo y nunca se "
          "envía ni se cuenta. Al borrar los datos de este sitio en la configuración del navegador se elimina.</li>\n",
}


def privacy(lang, on=None):
    return PRIVACY[lang] if (enabled() if on is None else on) else ""


def enabled(config=None):
    try:
        return bool(json.loads(Path(config or CONFIG).read_text(encoding="utf-8")).get("enabled"))
    except (OSError, ValueError, AttributeError):
        return False


def _cat_names(lang):
    out = {}
    for c in json.loads(PINS.read_text(encoding="utf-8"))["cats"]:
        name = c[lang]
        if lang == "es":   # Latin American Spanish, as the guides' spot names (studio/guidenext.py)
            name = re.sub(r"\bCoche(s?)\b", r"Carro\1", re.sub(r"\bcoche(s?)\b", r"carro\1", name))
        out[c["id"]] = name
    return out


def data(lang, pin_meta=None):
    """Everything the script needs: the tracked spots (same list and ids as the progress page), the other saved lists,
    and the stamps with what each one needs."""
    t, links = T[lang], LINKS[lang]
    pins = json.loads(PINS.read_text(encoding="utf-8"))["pins"]
    spots = [{**s, "cat": pins[s["n"] - 1]["cat"]}            # n = the map's pin number; the tracked list skips places
             for s in guidenext.spots(lang, pin_meta).values()]
    cats = _cat_names(lang)
    vehicles = [v["id"] for v in json.loads(VEHICLES.read_text(encoding="utf-8"))["vehicles"]]
    cheats = {cheatfinder.cheat_id(c["code"]): c["group"] for c in cheatfinder.cheats()}
    night = json.loads(NIGHT.read_text(encoding="utf-8"))
    secrets = [[s["id"], s.get("pin") or ""] for s in night["secrets"]]
    steps = {slug: len(v) for slug, v in night["steps"].items()}

    stamps = []
    def add(sid, kind, cat, need, name, link, icon):
        stamps.append({"id": sid, "set": kind, "cat": cat, "need": need, "name": name, "link": link, "icon": icon})
    n = len(spots)
    add("map-first", "spots", "", 1, t["first"], links["map"], "pin")
    if n >= 20:
        add("map-10", "spots", "", 10, t["ten"], links["map"], "pin")
    add("map-half", "spots", "", math.ceil(n / 2), t["half"], links["map"], "pin")
    add("map-all", "spots", "", n, t["every"], links["map"], "crown")
    for cid, cname in cats.items():
        c = sum(1 for s in spots if s["cat"] == cid)
        if not c:
            continue                      # places to know are landmarks, not finds: the tracker doesn't count them
        on_map = f'{links["map"]}?layer={cid}'   # the map opens on that category, as the tracker's own category links do
        if c >= 3:
            add(f"cat-{cid}-1", "spots", cid, 1, t["cat1"].format(cat=cname), on_map, cid)
            add(f"cat-{cid}-half", "spots", cid, math.ceil(c / 2), t["cathalf"].format(cat=cname), on_map, cid)
        add(f"cat-{cid}-all", "spots", cid, c, t["catall"].format(cat=cname), on_map, cid)
    if vehicles:
        if len(vehicles) >= 3:
            add("veh-first", "veh", "", 1, t["veh1"], links["veh"], "cars")
        add("veh-all", "veh", "", len(vehicles), t["vehall"], links["veh"], "cars")
    groups = sorted(set(cheats.values()))
    add("cheat-first", "cheat", "", 1, t["cheat1"], links["cheat"], "pad")
    add("cheat-groups", "cheatgroups", "", len(groups), t["cheatgroups"], links["cheat"], "pad")
    add("cheat-practice", "practice", "", 1, t["practice"], links["cheat"], "pad")
    add("night-clock", "clock", "", 1, t["clock"], links["night"], "moon")
    add("night-secret-1", "secrets", "", 1, t["secret1"], links["night"], "moon")
    add("night-secret-all", "secrets", "", len(secrets), t["secretall"], links["night"], "moon")
    add("night-steps", "steps", "", 1, t["steps"], links["night"], "moon")
    return {"spots": [[s["id"], s["cat"], s["ch"], s["old"]] for s in spots], "vehicles": vehicles, "cheats": cheats,
            "groups": groups, "secrets": secrets, "steps": steps, "stamps": stamps,
            "levels": [[a, b] for a, b in zip(LEVEL_AT, LEVELS[lang])], "t": {k: t[k] for k in JS_WORDS}}


# our own stamp drawings: one simple line icon per kind, drawn in the stamp's ring by CSS
ICONS = {
    "pin": '<path d="M12 21s-6-6.1-6-11a6 6 0 1 1 12 0c0 4.9-6 11-6 11z"/><circle cx="12" cy="10" r="2.2"/>',
    "crown": '<path d="M4 17h16l-1.5-9-4.5 4-2-6-2 6-4.5-4z"/><path d="M5 20h14"/>',
    "eggs": '<path d="M12 3c3.5 0 6 6 6 10a6 6 0 0 1-12 0c0-4 2.5-10 6-10z"/><path d="M7 12l2.5 1.5L12 12l2.5 1.5L17 12"/>',
    "wild": '<circle cx="7" cy="9" r="1.8"/><circle cx="17" cy="9" r="1.8"/><circle cx="10" cy="5.5" r="1.6"/><circle cx="14" cy="5.5" r="1.6"/><path d="M12 11c-3 0-5 3.5-5 6 0 1.5 1.5 2 2.5 1.5S11 17.5 12 17.5s1.5.5 2.5 1 2.5 0 2.5-1.5c0-2.5-2-6-5-6z"/>',
    "cars": '<path d="M4 15l1.5-5A2 2 0 0 1 7.4 8.5h9.2a2 2 0 0 1 1.9 1.5L20 15v3h-3v-2H7v2H4z"/><circle cx="7.5" cy="13.5" r="1"/><circle cx="16.5" cy="13.5" r="1"/>',
    "mods": '<path d="M14.5 5.5a4 4 0 0 0-5 5L4 16l4 4 5.5-5.5a4 4 0 0 0 5-5l-2.5 2.5-3-3z"/>',
    "shops": '<path d="M6 8h12l-1 12H7z"/><path d="M9 8a3 3 0 0 1 6 0"/>',
    "pad": '<path d="M10 4h4v6h6v4h-6v6h-4v-6H4v-4h6z"/>',
    "moon": '<path d="M19 15A8 8 0 0 1 9 5a8 8 0 1 0 10 10z"/>',
}


def block(lang, pin_meta=None):
    t, e = T[lang], html.escape
    d = data(lang, pin_meta)
    cards = "".join(
        f'<li class="vpp-st" data-id="{s["id"]}"><svg class="vpp-ic" viewBox="0 0 24 24" aria-hidden="true">'
        f'{ICONS.get(s["icon"], ICONS["pin"])}</svg><span class="vpp-name">{e(s["name"])}</span>'
        f'<span class="vpp-num"></span></li>' for s in d["stamps"])
    blob = json.dumps(d, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    return (f'<!--PASSPORT--><link rel="stylesheet" href="/js/vr-passport.css">'
            f'<section class="vpp" id="passport" aria-labelledby="vpp-h" hidden>'
            f'<h2 id="vpp-h">{t["h"]}</h2>'
            f'<div class="vpp-body"><p class="vpp-intro">{t["intro"]}</p>'
            f'<p class="vpp-lv"><span class="vpp-lvword">{t["level"]}</span> <b class="vpp-lvname"></b> <span class="vpp-count"></span></p>'
            f'<progress class="vpp-bar" max="100" value="0" aria-label="{t["bar"]}"></progress>'
            f'<p class="vpp-say" role="status"></p><p class="vpp-next"></p><p class="vpp-unread" hidden>{t["unread"]}</p>'
            f'<ul class="vpp-grid" id="vpp-grid">{cards}</ul><p class="vpp-fine">{t["fine"]}</p></div>'
            f'<p class="vpp-hid" hidden>{t["hidden"]}</p>'
            f'<div class="vpp-acts"><button type="button" class="vpp-all" aria-expanded="false" aria-controls="vpp-grid"></button>'
            f'<button type="button" class="vpp-off">{t["hide"]}</button></div>'
            f'<script type="application/json" class="vpp-data">{blob}</script><script src="/js/vr-passport.js" defer></script>'
            f'</section><!--/PASSPORT-->')


def fit(doc, lang, on, pin_meta=None):
    """The page with exactly one up-to-date block (or none). Running it again changes nothing."""
    doc = BLOCK.sub("", doc)
    if not on or ANCHOR not in doc:
        return doc
    return doc.replace(ANCHOR, block(lang, pin_meta) + ANCHOR, 1)


def install(site, pin_meta=None, on=None):
    """The number of pages that carry the stamps now."""
    site, on, n = Path(site), enabled() if on is None else on, 0
    for lang, rel in PAGES.items():
        f = site / rel
        if not f.exists():
            continue
        doc = f.read_text(encoding="utf-8")
        new = fit(doc, lang, on, pin_meta)
        if on and ANCHOR in doc and new == doc and "<!--PASSPORT-->" not in new:
            print(f"passport: no place on {rel}, skipped")
        if new != doc:
            f.write_text(new, encoding="utf-8")
        n += "<!--PASSPORT-->" in new
    for a in ASSETS:
        if on:
            (site / "js").mkdir(exist_ok=True)
            shutil.copy(ROOT / "site" / "assets" / a, site / "js" / a)
        else:
            (site / "js" / a).unlink(missing_ok=True)
    return n
