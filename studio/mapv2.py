"""Map v2 for the Dec 7 release (docs/DEC7-RELEASE.md), built ONLY when the environment has VR_MAP_V2=1.

Website feature freeze until Dec 7: with the flag off, tools/site_guides.py produces exactly today's site (byte-identical,
tests/test_map_v2_build.py). With the flag on:
  1. pin popups and list rows show the location registry's status in plain words (EN + ES); approximate pins get a
     dashed ring (site/assets/vr-map-v2.js). The words come ONLY from content/learn/location-registry.json `status`.
  2. /map/<category>/ + /es/mapa/<categoria>/ for map categories with 5+ reliable PUBLISHED pins (OFFICIAL,
     GAMEPLAY, CORROBORATED), counts from the registry, no affiliate links (licensing hold), hreflang pairs, in the
     sitemap only with the flag on.
  3. search: accent-insensitive + one typo for 5+ letter words (site/assets/vr-fold.js; Python mirror below).
  4. popup "Copy link" with a fallback, 5. Fullscreen API + CSS fallback, 24 px+ tap targets.
Saved progress (localStorage keys, pin ids, backup format) is untouched.

Importing this module builds nothing (tests import it directly)."""
import hashlib
import html
import json
import os
import re
import unicodedata
from pathlib import Path

from studio.locintel import FINE, RELIABLE, STATUSES

ROOT = Path(__file__).resolve().parent.parent
REGISTRY = ROOT / "content" / "learn" / "location-registry.json"
FOLD_JS = ROOT / "site" / "assets" / "vr-fold.js"
MAP_JS_V1 = ROOT / "site" / "assets" / "vr-map.js"
MAP_JS_V2 = ROOT / "site" / "assets" / "vr-map-v2.js"
# vr-map-v2.js is a fork of vr-map.js (the production file stays byte-identical during the freeze). If vr-map.js
# changes before the release, port the change to vr-map-v2.js and update this hash (tests/test_map_v2_unit.py).
FORKED_FROM_SHA256 = "fd0521b0ccf4629df53837f07ea80f8fd4e38cc0eebf727795ed085dbe2e782f"
MIN_CATEGORY_RELIABLE = 5
MAP_URL = {"en": "/guides/gta-6-map-leonida-places/", "es": "/es/guias/mapa-gta-6/"}
ABOUT = {"en": "/about/#how-we-check", "es": "/es/acerca/#como-revisamos"}


def without_notes(js):
    """The script as visitors get it: whole-line // notes stay in our file only (Jan 1, 2027: 3 KB of the map page's
    118 KB budget). Nothing else is touched; a file with a multi-line string is left as it is."""
    if "`" in js or re.search(r"\\$", js, re.M):
        return js
    return re.sub(r"(?m)^[ \t]*//.*\n", "", js)


CONFIG = Path(__file__).resolve().parent.parent / "config" / "map-v2.json"


def enabled(env=None, config=None):
    """The build flag: VR_MAP_V2=1 (also true/yes/on) when set in the environment; unset = config/map-v2.json "enabled"
    (switched on Dec 7 by studio.mapv2_release after every mandatory check). Anything else = today's site.
    `config` (a path) is for tests: the answer must never depend on which way the real switch is set today."""
    env = os.environ if env is None else env
    v = env.get("VR_MAP_V2")
    if v is None:
        try:
            v = "1" if json.loads(Path(config or CONFIG).read_text()).get("enabled") else ""
        except (OSError, ValueError):
            v = ""
    return str(v).strip().lower() in ("1", "true", "yes", "on")


# ---- 1. verification labels (plain words; nothing here may say more than the registry status) ----
STATUS_LABELS = {
    "OFFICIAL_CONFIRMED": {"en": "Official", "es": "Oficial"},
    "GAMEPLAY_CONFIRMED": {"en": "Tested by us", "es": "Probado por nosotros"},
    "INDEPENDENTLY_CORROBORATED": {"en": "2+ independent sources agree", "es": "Coinciden 2+ fuentes independientes"},
    "APPROXIMATE": {"en": "Approximate area", "es": "Zona aproximada"},
    "CONFLICTING": {"en": "Sources disagree", "es": "Las fuentes no coinciden"},
    "COMMUNITY_REPORTED": {"en": "Reported by guides, not yet re-checked",
                           "es": "Según guías, todavía sin volver a comprobar"},
    "OUTDATED": {"en": "Outdated: being re-checked", "es": "Desactualizado: lo estamos revisando"},
    "UNVERIFIED": {"en": "Not verified yet", "es": "Sin verificar todavía"},
}
# what each label means (owner's definitions, docs/MAP-INTELLIGENCE-2.md "Status classes"), shown on category pages
STATUS_MEANING = {
    "OFFICIAL_CONFIRMED": {"en": "Rockstar states it, or the name is printed on Rockstar's official map.",
                           "es": "Lo dice Rockstar, o el nombre está impreso en el mapa oficial de Rockstar."},
    "GAMEPLAY_CONFIRMED": {"en": "We checked it ourselves in the game and kept a full test record.",
                           "es": "Lo comprobamos nosotros en el juego y guardamos el registro de la prueba."},
    "INDEPENDENTLY_CORROBORATED": {
        "en": "Two or more independent sources place it in the same district or closer, and we read them ourselves.",
        "es": "Dos o más fuentes independientes lo ubican en el mismo distrito o más cerca, y las leímos nosotros."},
    "APPROXIMATE": {"en": "It exists, but only the wider area is known: the pin is not the exact spot.",
                    "es": "Existe, pero solo se conoce la zona amplia: el pin no es el punto exacto."},
    "CONFLICTING": {"en": "Sources give different answers. Check before you travel there.",
                    "es": "Las fuentes no dicen lo mismo. Compruébalo antes de ir."},
    "COMMUNITY_REPORTED": {
        "en": "Listed by guides before our current checking standard, or by one source only. We're re-checking it.",
        "es": "Aparece en guías anteriores a nuestra forma actual de revisar, o en una sola fuente. Lo estamos revisando."},
    "OUTDATED": {"en": "It changed in the game; we're checking it again.",
                 "es": "Cambió en el juego; lo estamos revisando otra vez."},
    "UNVERIFIED": {"en": "No source checked yet.", "es": "Todavía sin fuentes revisadas."},
}
STATUS_CLASS = {"OFFICIAL_CONFIRMED": "ok", "GAMEPLAY_CONFIRMED": "ok", "INDEPENDENTLY_CORROBORATED": "ok",
                "APPROXIMATE": "approx", "CONFLICTING": "conflict", "COMMUNITY_REPORTED": "reported",
                "OUTDATED": "reported", "UNVERIFIED": "reported"}
ICON = {"ok": "✔", "approx": "≈", "conflict": "⚠", "reported": "ⓘ"}
# coordinate precision (registry coord.precision): a note only where the pin is NOT the exact spot
PRECISION_NOTE = {
    "district": {"en": "The pin marks the district, not the exact spot.",
                 "es": "El pin marca el distrito, no el punto exacto."},
    "region": {"en": "Only the wider area is known.", "es": "Solo se conoce la zona amplia."},
    "unknown": {"en": "The exact spot isn't known yet.", "es": "Todavía no se sabe el punto exacto."},
}
assert set(STATUS_LABELS) == set(STATUSES) == set(STATUS_MEANING) == set(STATUS_CLASS)


def is_reliable(status):
    return status in RELIABLE


def is_approximate(status, precision):
    """Dashed-ring marker: the registry says APPROXIMATE, or its coordinates are coarser than a district."""
    return status == "APPROXIMATE" or (precision or "unknown") not in FINE


def status_html(status, lang):
    """The one label snippet used by list rows, category pages AND popups (the JS gets these strings as data)."""
    if status not in STATUS_LABELS:
        return ""
    c = STATUS_CLASS[status]
    return (f'<small class="vrst vrst-{c}" data-status="{status}"><span aria-hidden="true">{ICON[c]} </span>'
            f'{html.escape(STATUS_LABELS[status][lang])}</small>')


def load_registry(path=REGISTRY):
    try:
        return json.loads(Path(path).read_text())
    except (OSError, ValueError):
        return {"locations": []}


def pin_records(reg):
    """{pin id (and old ids): registry location} for published pins (kind == "pin"); candidates aren't on the map."""
    out = {}
    for loc in reg.get("locations", []):
        if loc.get("kind") != "pin":
            continue
        out[loc["id"]] = loc
        for o in loc.get("old_ids") or []:
            out.setdefault(o, loc)
    return out


def pin_fields(loc, lang):
    """Extra fields a v2 map pin carries: st (status), pr (precision note key), ap (approximate marker)."""
    if not loc:
        return {}
    st = loc.get("status")
    prec = ((loc.get("coord") or {}).get("precision")) or "unknown"
    f = {}
    if st in STATUS_LABELS:
        f["st"] = st
    if prec in PRECISION_NOTE:
        f["pr"] = prec
    if is_approximate(st, prec):
        f["ap"] = 1
    return f


def search_names(loc):
    """EN + ES names from the registry (so 'barber' and 'peluquería' both find a pin in either language)."""
    if not loc:
        return []
    names = [loc.get("name_en"), loc.get("name_es"), loc.get("in_game_name"), loc.get("district")]
    return list(dict.fromkeys(n for n in names if n))


def map_data_extras(lang):
    """Labels the v2 map script needs, keyed by status / precision (strings built here, never in the JS)."""
    return {"st": {s: status_html(s, lang) for s in STATUS_LABELS},
            "pr": {k: v[lang] for k, v in PRECISION_NOTE.items()}}


# ---- 2. category pages ----
CATEGORY_SLUGS = {"places": ("places", "lugares"), "mods": ("mod-shops", "talleres-de-tuneo"),
                  "eggs": ("easter-eggs", "easter-eggs"), "wild": ("wildlife", "fauna"),
                  "cars": ("vehicles", "vehiculos"), "shops": ("shops", "tiendas")}
CATEGORY_TEXT = {
    "places": {
        "en": {"title": "GTA 6 Places: Leonida's Official Map Names", "h1": "Leonida's places <span>on the GTA 6 map</span>",
               "desc": "The places on Rockstar's official GTA 6 map of Leonida, from Vice City to the Keys, pinned on our free interactive map. No spoilers.",
               "intro": "Cities, islands, parks and landmarks from Rockstar's official Leonida map. Each one is pinned where its name is printed, so you can find your way around before you set off.",
               "noun": "places", "open_sub": "Tap a pin for details."},
        "es": {"title": "Lugares de GTA 6: los nombres del mapa oficial de Leonida", "h1": "Los lugares de Leonida <span>en el mapa de GTA 6</span>",
               "desc": "Los lugares del mapa oficial de Leonida de Rockstar, de Vice City a los Keys, marcados en nuestro mapa interactivo gratis. Sin spoilers.",
               "intro": "Ciudades, islas, parques y lugares conocidos del mapa oficial de Leonida de Rockstar. Cada uno está marcado donde aparece su nombre impreso, para que te ubiques antes de salir.",
               "noun": "lugares", "open_sub": "Toca un pin para ver los detalles."}},
    "mods": {
        "en": {"title": "GTA 6 Mod Shop Locations on the Map", "h1": "GTA 6 mod shops <span>on the map</span>",
               "desc": "Where to find mod shops in GTA 6: every one on our free Leonida map, with the district and how each location is known. No spoilers, no account.",
               "intro": "Mod shops are where you tune and customize your cars and bikes. Here is every mod shop on our map, the district it's in, and how we know where it is.",
               "noun": "mod shops"},
        "es": {"title": "Talleres de tuneo de GTA 6: dónde están en el mapa", "h1": "Talleres de tuneo de GTA 6 <span>en el mapa</span>",
               "desc": "Dónde están los talleres de tuneo en GTA 6: todos los de nuestro mapa de Leonida, con el distrito y cómo sabemos dónde está cada uno. Gratis y sin cuenta.",
               "intro": "En los talleres de tuneo personalizas tus carros y motos. Aquí están todos los talleres de nuestro mapa, el distrito de cada uno y cómo sabemos dónde está.",
               "noun": "talleres"}},
    "eggs": {
        "en": {"title": "GTA 6 Easter Egg Locations on the Map", "h1": "GTA 6 easter eggs <span>on the map</span>",
               "desc": "Where to find GTA 6's easter eggs: every one on our free Leonida map, with how each location is known. No story spoilers.",
               "intro": "The jokes, references and secrets hidden around Leonida, each with the area it's in and how we know where it is.",
               "noun": "easter eggs"},
        "es": {"title": "Easter eggs de GTA 6: dónde están en el mapa", "h1": "Easter eggs de GTA 6 <span>en el mapa</span>",
               "desc": "Dónde encontrar los easter eggs de GTA 6: todos los de nuestro mapa de Leonida, con cómo sabemos dónde está cada uno. Sin spoilers.",
               "intro": "Los chistes, guiños y secretos escondidos en Leonida, con la zona de cada uno y cómo sabemos dónde está.",
               "noun": "easter eggs"}},
    "wild": {
        "en": {"title": "GTA 6 Wildlife and Mysteries on the Map", "h1": "GTA 6 wildlife and mysteries <span>on the map</span>",
               "desc": "Legendary animals and strange sightings in GTA 6, on our free Leonida map with how each location is known. No spoilers.",
               "intro": "Legendary animals, strange creatures and unexplained sightings around Leonida, with the area and how we know where each one is.",
               "noun": "spots"},
        "es": {"title": "Fauna y misterios de GTA 6 en el mapa", "h1": "Fauna y misterios de GTA 6 <span>en el mapa</span>",
               "desc": "Animales legendarios y avistamientos raros de GTA 6, en nuestro mapa de Leonida con cómo sabemos dónde está cada uno. Sin spoilers.",
               "intro": "Animales legendarios, criaturas raras y avistamientos sin explicación en Leonida, con la zona y cómo sabemos dónde está cada uno.",
               "noun": "lugares"}},
    "cars": {
        "en": {"title": "GTA 6 Vehicle Locations on the Map", "h1": "GTA 6 cars, boats and aircraft <span>on the map</span>",
               "desc": "Where to find special cars, boats and aircraft in GTA 6, on our free Leonida map with how each location is known. No spoilers.",
               "intro": "Special cars, boats and aircraft and where to find them, with the area and how we know where each one is.",
               "noun": "vehicles"},
        "es": {"title": "Vehículos de GTA 6: dónde están en el mapa", "h1": "Carros, barcos y aviones de GTA 6 <span>en el mapa</span>",
               "desc": "Dónde encontrar carros, barcos y aviones especiales en GTA 6, en nuestro mapa de Leonida con cómo sabemos dónde está cada uno. Sin spoilers.",
               "intro": "Carros, barcos y aviones especiales y dónde encontrarlos, con la zona y cómo sabemos dónde está cada uno.",
               "noun": "vehículos"}},
    "shops": {
        "en": {"title": "GTA 6 Shop Locations on the Map", "h1": "GTA 6 shops <span>on the map</span>",
               "desc": "Where to find clothing, shoe, tattoo and other shops in GTA 6, on our free Leonida map with how each location is known.",
               "intro": "Clothing, shoes, masks, tattoos, barbers and more: every shop on our map, with the area and how we know where it is.",
               "noun": "shops"},
        "es": {"title": "Tiendas de GTA 6: dónde están en el mapa", "h1": "Tiendas de GTA 6 <span>en el mapa</span>",
               "desc": "Dónde están las tiendas de ropa, zapatos, tatuajes y más en GTA 6, en nuestro mapa de Leonida con cómo sabemos dónde está cada una.",
               "intro": "Ropa, zapatos, máscaras, tatuajes, peluquerías y más: todas las tiendas de nuestro mapa, con la zona y cómo sabemos dónde está cada una.",
               "noun": "tiendas", "count": "{n} de {m} tiendas contrastadas", "conf": "contrastadas", "all": "Las {m} tiendas"}},
}
UI = {
    "en": {"confirmed": "cross-checked", "of": "of", "count": "{n} of {m} {noun} cross-checked", "by_label": "Labels",
           "open": "Open the map with only {noun}", "open_sub": "Tap a pin for details. Found spots are saved in this browser only.",
           "all": "All {m} {noun}", "rest": "Not cross-checked yet", "show": "📍 Show on the map", "src": "Sources",
           "videos": "Our videos about these spots", "short": "▶ Short", "long": "▶ Video guide",
           "labels": "How we label each location",
           "fine": "Counts come from our location registry (built {date}) and include only what's on our map, not the game's full total.",
           "how": "How we check facts", "cats": "Map categories", "crumb_home": "Vice Replay", "crumb_map": "GTA 6 map"},
    "es": {"confirmed": "contrastados", "of": "de", "count": "{n} de {m} {noun} contrastados", "by_label": "Etiquetas",
           "open": "Abrir el mapa solo con {noun}", "open_sub": "Toca un pin para ver los detalles. Lo que encuentres se guarda solo en este navegador.",
           "all": "Los {m} {noun}", "rest": "Todavía sin contrastar", "show": "📍 Ver en el mapa", "src": "Fuentes",
           "videos": "Nuestros videos de esta lista", "short": "▶ Short", "long": "▶ Guía en video",
           "labels": "Cómo etiquetamos cada lugar",
           "fine": "Las cifras salen de nuestro registro de lugares (generado el {date}) y cuentan solo lo que está en nuestro mapa, no el total del juego.",
           "how": "Cómo revisamos los datos", "cats": "Categorías del mapa", "crumb_home": "Vice Replay en español", "crumb_map": "Mapa de GTA 6"},
}


def category_path(cat, lang):
    en, es = CATEGORY_SLUGS[cat]
    return f"map/{en}/" if lang == "en" else f"es/mapa/{es}/"


def category_summary(pins, cats, reg):
    """[{cat, pins: [(map number, pin, registry location)], reliable, total, approx}] for every map category, in the
    map's order. Counts use the registry status of PUBLISHED pins only (candidates aren't on the map)."""
    recs = pin_records(reg)
    out = []
    for c in cats:
        rows = [(n, p, recs.get(p["id"])) for n, p in enumerate(pins, 1) if p["cat"] == c["id"]]
        st = [(loc or {}).get("status") for _, _, loc in rows]
        out.append({"cat": c["id"], "name": {"en": c["en"], "es": c["es"]}, "pins": rows, "total": len(rows),
                    "reliable": sum(1 for s in st if is_reliable(s)),
                    "approx": sum(1 for _, _, loc in rows
                                  if loc and is_approximate(loc.get("status"), (loc.get("coord") or {}).get("precision")))})
    return out


def qualifying(summary):
    """Categories that get a landing page: 5+ reliable published pins and a slug (+ text) for both languages."""
    return [s for s in summary if s["reliable"] >= MIN_CATEGORY_RELIABLE and s["cat"] in CATEGORY_SLUGS]


def _videos(rows, lang, pin_videos, video_ok):
    """Our PUBLIC videos about these pins: only pins that list episode 'videos' AND have a public id for this language
    in site/pin-videos.json (written by studio.related after a live status check). One entry per video."""
    seen, out = set(), []
    for _n, p, _loc in rows:
        v = (pin_videos.get(p["id"]) or {}).get(lang)
        if not p.get("videos") or not v or not v.get("id") or v["id"] in seen or not video_ok(v["id"]):
            continue
        seen.add(v["id"])
        out.append((p, v))
    return out


def category_body(s, lang, pin_videos, video_ok, built):
    """HTML <main> body of one category page. Our own words; every count and label from the registry."""
    T, C = UI[lang], CATEGORY_TEXT.get(s["cat"], {}).get(lang) or {
        "h1": html.escape(s["name"][lang]), "intro": "", "noun": s["name"][lang].lower()}
    noun, m, n = C["noun"], s["total"], s["reliable"]
    map_url = MAP_URL[lang]

    def row(num, p, loc):
        t = p[lang]
        st = (loc or {}).get("status")
        prec = ((loc or {}).get("coord") or {}).get("precision")
        where = p.get("at", "")
        bits = [f'<b>{num}. {html.escape(t["t"])}</b>'
                + (f' <small class="vrcat-where">· {html.escape(where)}</small>'
                   if where and where.lower() not in t["t"].lower() and not re.fullmatch(r"[A-Z]\d{1,2}", where) else ""),
                html.escape(t["d"])]
        lab = status_html(st, lang)
        if prec in PRECISION_NOTE:
            lab += f' <small class="vrprec">{html.escape(PRECISION_NOTE[prec][lang])}</small>'
        if lab:
            bits.append(lab)
        links = [f'<a href="{map_url}#{p["id"]}">{T["show"]}</a>']
        v = (pin_videos.get(p["id"]) or {}).get(lang)
        if p.get("videos") and v and v.get("id") and video_ok(v["id"]):
            url = (f"https://www.youtube.com/watch?v={v['id']}" if v.get("long") else f"https://www.youtube.com/shorts/{v['id']}")
            links.append(f'<a href="{url}" target="_blank" rel="noopener">{T["long"] if v.get("long") else T["short"]}</a>')
        src = ", ".join(p.get("src") or [])[:200]
        foot = " · ".join(links) + (f' <small class="vrcat-src">{T["src"]}: {html.escape(src)}</small>' if src else "")
        return f'<li id="{p["id"]}" data-status="{html.escape(st or "")}">' + "<br>".join(bits) + f"<br>{foot}</li>"

    good = [r for r in s["pins"] if is_reliable((r[2] or {}).get("status"))]
    rest = [r for r in s["pins"] if r not in good]
    count = C.get("count", T["count"]).format(n=n, m=m, noun=noun)
    # exactly which labels the list carries, reliable ones first (never a description that could fit pins it doesn't)
    st_all = [(r[2] or {}).get("status") for r in s["pins"]]
    by_label = [(st, st_all.count(st)) for st in STATUS_LABELS if st in st_all]
    out = [f"<h1>{C['h1']}</h1>",
           f'<p class="lede">{html.escape(C["intro"])}</p>' if C.get("intro") else "",
           f'<p class="vrcat-count" data-reliable="{n}" data-total="{m}"><b>{html.escape(count)}</b>. {T["by_label"]}: '
           + " · ".join(f"{html.escape(STATUS_LABELS[st][lang])} ({k})" for st, k in by_label) + ".</p>",
           f'<div class="btns"><a class="item" href="{map_url}?layer={s["cat"]}">{html.escape(T["open"].format(noun=noun))}'
           f'<small>{html.escape(C.get("open_sub", T["open_sub"]))}</small><span aria-hidden="true">→</span></a></div>',
           f'<h2>{html.escape(C.get("all", T["all"]).format(m=m, noun=noun))}</h2>',
           '<ul class="list vrcat-list">' + "".join(row(*r) for r in good) + "</ul>"]
    if rest:
        out += [f'<h2>{html.escape(T["rest"])}</h2>', '<ul class="list vrcat-list">' + "".join(row(*r) for r in rest) + "</ul>"]
    vids = _videos(s["pins"], lang, pin_videos, video_ok)
    if vids:
        out.append(f'<h2>{html.escape(T["videos"])}</h2><ul class="list">' + "".join(
            f'<li><a href="{("https://www.youtube.com/watch?v=" if v.get("long") else "https://www.youtube.com/shorts/") + v["id"]}" '
            f'target="_blank" rel="noopener">{T["long"] if v.get("long") else T["short"]}: {html.escape(p[lang]["t"])}</a></li>'
            for p, v in vids) + "</ul>")
    used = [st for st in STATUS_LABELS if any((r[2] or {}).get("status") == st for r in s["pins"])]
    out.append(f'<h2>{html.escape(T["labels"])}</h2><ul class="list vrcat-labels">' + "".join(
        f"<li>{status_html(st, lang)}: {html.escape(STATUS_MEANING[st][lang])}</li>" for st in used) + "</ul>")
    out.append(f'<p class="sources">{html.escape(T["fine"].format(date=built))} <a href="{ABOUT[lang]}">{T["how"]}</a>.</p>')
    style = ('<style>.vrcat-list li{margin-bottom:14px}.vrcat-where{color:var(--muted)}.vrcat-src{color:var(--muted)}'
             '.vrst{font-weight:700}.vrst-ok{color:#2fd38a}.vrst-approx{color:#ffc531}.vrst-conflict{color:#ff7a9c}'
             '.vrst-reported{color:#cfc3e4}.vrprec{color:var(--muted)}.vrcat-count b{color:var(--fg)}</style>')
    return style + "".join(out)


def _of(s, lang):
    """'15 spots, 8 cross-checked': the tracker counts all 15, so both numbers show (Jan 1, outside viewer)."""
    conf = CATEGORY_TEXT.get(s["cat"], {}).get(lang, {}).get("conf", UI[lang]["confirmed"])
    if s["reliable"] == s["total"]:
        return f'{s["total"]} {conf}'
    return f'{s["total"]}, {s["reliable"]} {conf}'


def category_links(qual, lang):
    """'Map categories: Mod shops (7 cross-checked) · Easter eggs (15, 8 cross-checked)' for the map pages."""
    if not qual:
        return ""
    T = UI[lang]
    links = " · ".join(f'<a href="/{category_path(s["cat"], lang)}">{html.escape(s["name"][lang])}</a> ({_of(s, lang)})'
                       for s in qual)
    return f'<p class="meta vrcats">{T["cats"]}: {links}</p>'


def breadcrumbs(lang, title, path, domain):
    T = UI[lang]
    home = f"{domain}/es/" if lang == "es" else f"{domain}/"
    return {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": T["crumb_home"], "item": home},
        {"@type": "ListItem", "position": 2, "name": T["crumb_map"], "item": domain + MAP_URL[lang]},
        {"@type": "ListItem", "position": 3, "name": title, "item": f"{domain}/{path}"}]}


# ---- 3. search: Python mirror of site/assets/vr-fold.js (same cases tested on both) ----
MIN_TYPO = 5
STOP = {"gta", "6", "vi", "the", "a", "an", "of", "in", "to", "is", "and", "where", "how",
        "de", "del", "la", "el", "los", "las", "en", "y", "donde", "como", "un", "una"}


def fold(s):
    s = unicodedata.normalize("NFD", ("" if s is None else str(s)).lower())
    s = "".join(ch for ch in s if not 0x300 <= ord(ch) <= 0x36F)
    return re.sub(r"[^a-z0-9]+", " ", s).strip()


def e1(a, b):
    """At most one edit apart: insert, delete, substitute, or swap two neighbours."""
    if a == b:
        return True
    la, lb = len(a), len(b)
    if abs(la - lb) > 1:
        return False
    i = 0
    while i < la and i < lb and a[i] == b[i]:
        i += 1
    if la == lb:
        if a[i + 1:] == b[i + 1:]:
            return True
        return a[i:i + 1] == b[i + 1:i + 2] and a[i + 1:i + 2] == b[i:i + 1] and a[i + 2:] == b[i + 2:]
    return a[i + 1:] == b[i:] if la > lb else a[i:] == b[i + 1:]


def words(q):
    return [w for w in fold(q).split(" ") if w and w not in STOP]


def word_match(hay, hay_words, w):
    if w in hay:
        return True
    if len(w) < MIN_TYPO:
        return False
    for h in hay_words:
        if e1(h, w):
            return True
        for n in range(len(w) - 1, len(w) + 2):
            if n < len(h) and e1(h[:n], w):
                return True
    return False


def match(hay, query):
    """hay must be folded already; query is raw visitor input."""
    q = words(query)
    hw = hay.split(" ")
    return all(word_match(hay, hw, w) for w in q)


def fold_js():
    return FOLD_JS.read_text()


def _swap(src, old, new, count=1):
    if src.count(old) != count:
        raise SystemExit(f"map v2: search script changed, anchor not found {count}x: {old[:60]!r}")
    return src.replace(old, new)


def search_js_v2(src):
    """The guide-list card filter (SEARCH_JS) with the shared matcher: accents + one typo. Fails loudly if the
    production script changed shape (then update this function)."""
    src = _swap(src, 'var t=q.value.toLowerCase().trim(),k=0;', 'var t=q.value.trim(),k=0;')
    src = _swap(src, 'var m=!t||c.textContent.toLowerCase().indexOf(t)>-1;',
                'var m=!t||VRF.match(c._vrh||(c._vrh=VRF.fold(c.textContent)),t);')
    return "<script>" + fold_js() + "</script>" + src


def vs_js_v2(src):
    """The universal search (VS_JS): same accent folding it already had, typo rule from the shared matcher (one edit,
    5+ letter words). The library is inlined once per page (the guide hubs also carry SEARCH_JS: guarded)."""
    i = src.find("function e1(a,c){")
    j = src.find("<=1}", i)
    if i < 0 or j < 0:
        raise SystemExit("map v2: VS_JS e1() not found")
    src = src[:i] + "function e1(a,c){return VRF.e1(a,c)}" + src[j + 4:]
    src = _swap(src, "t.length>3&&e1(w,t)", "t.length>=VRF.MIN_TYPO&&e1(w,t)", count=2)
    return "<script>if(!window.VRF){" + fold_js() + "}</script>" + src


def sha256(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()
