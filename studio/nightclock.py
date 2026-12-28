"""The night clock of vicereplay.com (Dec 27, 2026): /night/ "Leonida After Dark" + /es/noche/ "Leonida de noche", and the
play-along bar on the three night guides in both languages.

The visitor sets the time their game shows; the page runs in step (one game minute = about six real seconds) and sorts the
timed secrets into good now / possible / later. Every hour is a published one: site/night.json holds the data, each entry
says which guide it comes from (`from`) and which pages that guide cites (`sources`). A missing closing hour stays null.
A new game patch means re-checking that file (docs/NIGHTLY-PREP.md).

tools/site_guides.py calls build() for the two pages and install() for the links and the bar. install() works on finished
pages between comment markers and takes its own lines out first, so a second build gives the same files and the guides'
dates never move. config/night-clock.json {"enabled": false} takes it all out again: the two pages become a noindex note.
The pictures are our own drawing (site/assets/vr-night-scene.js), rendered by tools/night_poster.mjs and committed.
"""
from __future__ import annotations

import html
import json
import re
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DOMAIN = "https://vicereplay.com"
LANGS = ("en", "es")
PATHS = {"en": "night/", "es": "es/noche/"}
UPDATED = "2026-12-27"
SCRIPTS = ("vr-night-core.js", "vr-night.js", "vr-night-scene.js", "vr-night-bar.js", "vr-night.css")
SLEEP = (420, 750, 1080, 0)          # waking times of the bed: gta-6-how-to.json ("about midnight" for night)
OPEN, SHUT = "<!--NIGHTLINK-->", "<!--/NIGHTLINK-->"
MARK = re.compile(r"\n?<!--NIGHTLINK-->.*?<!--/NIGHTLINK-->", re.S)

W = {
    "en": {
        "title": "GTA 6 Night Clock: Which Secrets Are Out Right Now",
        "desc": "Set your GTA 6 clock and see which night secrets guides say you can find now, how many real minutes are left and what comes next. Free, no account.",
        "h1": "Leonida After Dark", "app": "Leonida After Dark: GTA 6 night clock",
        "intro": "Some GTA 6 secrets only show up at certain hours. Set the time your game shows and this page keeps up with you.",
        "picture": "Our drawing of the Leonida coast at night: neon buildings, palms and the moon over the water",
        "dial": "Time in your game", "nudge": ("10 min back", "1 min back", "1 min ahead", "10 min ahead"),
        "slept": "I just slept until:", "sleep": ("7 AM", "12:30 PM", "6 PM", "Midnight"),
        "ticks": ("12 PM", "6 PM", "12 AM", "6 AM", "12 PM"),
        "old": "Your clock is from earlier. What time does your game show now?", "check": "Still in step? Check the time on your game's phone.",
        "nostore": "This browser isn't saving your clock, so it resets when you close the page.",
        "back": "Back to my game's time", "next": "Next secret", "left": "Look left", "right": "Look right", "save": "Save this picture",
        "good": "Good time now", "maybe": "Possible now", "later": "Later tonight",
        "groups": {"night": "Also at night, no exact hour", "day": "Better by day", "any": "Any hour"},
        "th": ("Secret", "Hours guides give", "Where", "Guide"), "table": "Night secrets and their hours", "guide": "Full guide", "map": "Map",
        "how": "How we know the hours",
        "notes": ["One game minute is about six real seconds, say {clock}. The hours come from the guides linked on each secret, and we show it when they disagree. We haven't timed these ourselves.",
                  "Two secrets have no closing hour in the guides we read, so this page stops listing them at 6 AM.",
                  "Your clock and your finds stay on this device.", "Our own drawing. Places are not to scale or in map order.",
                  "Vice Replay is a fan site, not affiliated with Rockstar Games."],
        "and": " and ", "sources": "Where each hour comes from", "checked": "Last checked against our guides on {date}.",
        "off": "The night clock is taking a break. The secrets and their hours are in our <a href=\"/guides/gta-6-easter-eggs/\">easter egg guide</a>.",
        "search": "night clock · timed secrets · what time · midnight · ghost ship · ghost lady · UFO · red garage · psychic Rita · portal",
        "home": ("Vice Replay", "/"),
        "links": {"guide": "Playing right now? <a href=\"/night/\">See which secrets are out at your game's hour</a>.",
                  "map": "Some spots only work at certain hours. <a href=\"/night/\">Open the night clock</a>.",
                  "card": ("Leonida After Dark", "Set your game's time and see what's out tonight")},
        "t": {"go": "My game shows this time: start", "pause": "Pause", "resume": "Resume",
              "help": "In the game, press Up on the D-pad. Your phone shows the time in the top left corner.",
              "step": "In step with your game, about. If your game shows another time, set it again.", "held": "Paused. Press Resume when you're back in the game.",
              "look": "Looking at {time}", "set": "Set to {time}.", "out": "Now: {names}", "none": "Nothing timed right now. Next: {name}, {in}.",
              "in": {"many": "in about {n} real min", "one": "in about 1 real min", "less": "in less than a real minute"},
              "left": {"many": "About {n} real min left", "one": "About 1 real min left", "less": "Less than a real minute left"},
              "now": "Now", "moment": {"many": "The moment is in about {n} real min", "one": "The moment is in about 1 real min", "less": "The moment is in less than a real minute"},
              "best": {"many": "Best hours in about {n} real min", "one": "Best hours in about 1 real min", "less": "Best hours in less than a real minute"},
              "opens": {"many": "Opens in about {n} real min", "one": "Opens in about 1 real min", "less": "Opens in less than a real minute"},
              "still": "Some guides say it can still happen", "noend": "No closing hour in the guides we read", "chapter": "From Chapter 2",
              "guide": "Full guide", "map": "Map", "find": "Mark as found", "found": "Found", "show": "(show it in the picture)",
              "awake": "Keep the screen on", "awakeOff": "Screen stays on: tap to stop", "awakeNo": "Your browser didn't allow it.",
              "saveNo": "The picture couldn't be saved on this browser.", "credit": "vicereplay.com · fan-made drawing"},
        "bar": {"h": "Play along with your game's clock", "q": "What time does your game show?", "start": "Start", "pause": "Pause", "resume": "Resume",
                "help": "In the game, press Up on the D-pad. Your phone shows the time.", "set": "Set the time", "less": "1 min back", "more": "1 min ahead",
                "now": "Now", "in": {"many": "in about {n} real min", "one": "in about 1 real min", "less": "in less than a real minute"},
                "over": "Start over", "all": "All night secrets", "end": "That's the whole night.", "endlink": "See what else is out",
                "old": "Your clock is from earlier. What time does your game show now?", "url": "/night/"},
    },
    "es": {
        "title": "Secretos nocturnos de GTA 6: qué puedes ver a cada hora",
        "desc": "Pon la hora de tu juego y mira qué secretos nocturnos de GTA 6 puedes buscar ahora, cuántos minutos reales quedan y qué sigue. Gratis y sin cuenta.",
        "h1": "Leonida de noche", "app": "Leonida de noche: reloj nocturno de GTA 6",
        "intro": "Algunos secretos de GTA 6 solo salen a ciertas horas. Pon la hora que marca tu juego y esta página te sigue el paso.",
        "picture": "Nuestro dibujo de la costa de Leonida de noche: edificios con neón, palmeras y la luna sobre el agua",
        "dial": "Hora en tu juego", "nudge": ("10 min atrás", "1 min atrás", "1 min adelante", "10 min adelante"),
        "slept": "Acabo de dormir hasta:", "sleep": ("7 AM", "12:30 PM", "6 PM", "Medianoche"),
        "ticks": ("12 PM", "6 PM", "12 AM", "6 AM", "12 PM"),
        "old": "Tu reloj es de hace rato. ¿Qué hora marca tu juego ahora?", "check": "¿Sigue igual? Mira la hora en el teléfono de tu juego.",
        "nostore": "Este navegador no está guardando tu reloj: se borra al cerrar la página.",
        "back": "Volver a la hora de mi juego", "next": "Siguiente secreto", "left": "Mirar a la izquierda", "right": "Mirar a la derecha", "save": "Guardar esta imagen",
        "good": "Buen momento ahora", "maybe": "También es posible", "later": "Más tarde esta noche",
        "groups": {"night": "También de noche, sin hora exacta", "day": "Mejor de día", "any": "A cualquier hora"},
        "th": ("Secreto", "Horas que dan las guías", "Dónde", "Guía"), "table": "Secretos nocturnos y sus horas", "guide": "Guía completa", "map": "Mapa",
        "how": "Cómo sabemos las horas",
        "notes": ["Un minuto del juego dura unos seis segundos reales, según {clock}. Las horas vienen de las guías enlazadas en cada secreto y, cuando no coinciden, lo decimos. Todavía no las medimos nosotros.",
                  "Las guías que leímos no dicen a qué hora terminan dos secretos, así que esta página deja de mostrarlos a las 6 AM.",
                  "Tu reloj y lo que encuentras se quedan en este dispositivo.", "Dibujo nuestro. Los lugares no están a escala ni en el orden del mapa.",
                  "Vice Replay es un sitio de fans, no afiliado con Rockstar Games."],
        "and": " y ", "sources": "De dónde sale cada hora", "checked": "Última revisión contra nuestras guías: {date}.",
        "off": "El reloj nocturno está en pausa. Los secretos y sus horas están en nuestra <a href=\"/es/guias/secretos-gta-6/\">guía de secretos</a>.",
        "search": "reloj nocturno · secretos con horario · a qué hora · medianoche · barco fantasma · mujer fantasma · OVNI · garaje rojo · psíquica Rita · portal",
        "home": ("Vice Replay en español", "/es/"),
        "links": {"guide": "¿Estás jugando ahora? <a href=\"/es/noche/\">Mira qué secretos puedes buscar a la hora de tu juego</a>.",
                  "map": "Algunos lugares solo funcionan a ciertas horas. <a href=\"/es/noche/\">Abre el reloj nocturno</a>.",
                  "card": ("Leonida de noche", "Pon la hora de tu juego y mira qué sale esta noche")},
        "t": {"go": "Mi juego marca esta hora: empezar", "pause": "Pausar", "resume": "Seguir",
              "help": "En el juego, presiona arriba en la cruceta. Tu teléfono muestra la hora en la esquina superior izquierda.",
              "step": "Al paso de tu juego, más o menos. Si tu juego marca otra hora, ponla de nuevo.", "held": "En pausa. Toca Seguir cuando vuelvas al juego.",
              "look": "Estás viendo las {time}", "look1": "Estás viendo la {time}", "set": "Hora puesta: {time}.", "out": "Ahora: {names}",
              "none": "Nada con horario en este momento. Sigue: {name}, {in}.",
              "in": {"many": "en unos {n} min reales", "one": "en cerca de 1 min real", "less": "en menos de un minuto real"},
              "left": {"many": "Quedan unos {n} min reales", "one": "Queda cerca de 1 min real", "less": "Queda menos de un minuto real"},
              "now": "Ahora", "moment": {"many": "El momento llega en unos {n} min reales", "one": "El momento llega en cerca de 1 min real", "less": "El momento llega en menos de un minuto real"},
              "best": {"many": "Las mejores horas empiezan en unos {n} min reales", "one": "Las mejores horas empiezan en cerca de 1 min real", "less": "Las mejores horas empiezan en menos de un minuto real"},
              "opens": {"many": "Empieza en unos {n} min reales", "one": "Empieza en cerca de 1 min real", "less": "Empieza en menos de un minuto real"},
              "still": "Algunas guías dicen que todavía puede pasar", "noend": "Las guías que leímos no dicen a qué hora termina", "chapter": "Desde el capítulo 2",
              "guide": "Guía completa", "map": "Mapa", "find": "Marcar como encontrado", "found": "Encontrado", "show": "(mostrarlo en el dibujo)",
              "awake": "Mantener la pantalla encendida", "awakeOff": "Pantalla encendida: toca para apagarla", "awakeNo": "Tu navegador no lo permitió.",
              "saveNo": "Este navegador no pudo guardar la imagen.", "credit": "vicereplay.com · dibujo de fans"},
        "bar": {"h": "Sigue la noche con el reloj de tu juego", "q": "¿Qué hora marca tu juego?", "start": "Empezar", "pause": "Pausar", "resume": "Seguir",
                "help": "En el juego, presiona arriba en la cruceta. Tu teléfono muestra la hora.", "set": "Poner la hora", "less": "1 min atrás", "more": "1 min adelante",
                "now": "Ahora", "in": {"many": "en unos {n} min reales", "one": "en cerca de 1 min real", "less": "en menos de un minuto real"},
                "over": "Empezar de nuevo", "all": "Todos los secretos", "end": "Esa fue toda la noche.", "endlink": "Mira qué más puedes buscar",
                "old": "Tu reloj es de hace rato. ¿Qué hora marca tu juego ahora?", "url": "/es/noche/"},
    },
}
MONTHS = {"en": "January February March April May June July August September October November December".split(),
          "es": "enero febrero marzo abril mayo junio julio agosto septiembre octubre noviembre diciembre".split()}


def enabled(root=ROOT):
    """The off switch: a missing or broken file means on (the pages are static and harmless)."""
    try:
        return bool(json.loads((Path(root) / "config" / "night-clock.json").read_text()).get("enabled", True))
    except (OSError, ValueError):
        return True


def load(root=ROOT):
    return json.loads((Path(root) / "site" / "night.json").read_text())


def alt_pairs():
    return {PATHS["en"]: PATHS["es"], PATHS["es"]: PATHS["en"]}


def nice_date(iso, lang):
    y, m, d = (int(x) for x in iso.split("-"))
    return f"{d} de {MONTHS['es'][m - 1]} de {y}" if lang == "es" else f"{MONTHS['en'][m - 1]} {d}, {y}"


def _strings(x):
    for v in (x.values() if isinstance(x, dict) else x if isinstance(x, (list, tuple)) else ()):
        yield from _strings(v)
    if isinstance(x, str):
        yield x


def step_minutes(text):
    """The game minute a checklist line starts with ("12:30 AM, the lighthouse:" -> 30); None when it names no hour."""
    s = re.sub(r"<[^>]+>", "", text).strip().lower()
    if re.match(r"(around |cerca de |a |hacia )?(la )?(midnight|medianoche)", s):
        return 0
    m = re.match(r"(?:around |about |by |cerca de |a |hacia )?(?:las? )?(\d{1,2}):(\d\d)\s*([ap])\.?\s*m", s)
    return None if not m else int(m[1]) % 12 * 60 + int(m[2]) + (720 if m[3] == "p" else 0)


def checklist(root, slug):
    """The lines of a guide's "with game times" checklist (its second list of tick boxes)."""
    g = json.loads((Path(root) / "site" / "guides" / f"{slug}.json").read_text())
    lists = re.findall(r'<ul class="list" style="list-style:none.*?</ul>', "".join(s[1] for s in g["sections"]), re.S)
    return re.findall(r"<li>.*?</li>", lists[1], re.S) if len(lists) > 1 else []


def problems(data, root=ROOT):
    """Everything that must stop the build, in words."""
    out, root = [], Path(root)
    pins = json.loads((root / "site" / "pin-ids.json").read_text())
    pins = set(pins["ids"])
    cut = json.loads((root / "content" / "learn" / "cut-claims.json").read_text())
    cut = [c["phrase"].lower() for c in cut["claims"] if c.get("status") != "confirmed"]
    ids = [s["id"] for s in data["secrets"]]
    if len(set(ids)) != len(ids):
        out.append("a secret is listed twice")
    for s in data["secrets"]:
        if not (s.get("sources") and s.get("from")):
            out.append(f"{s['id']}: no source for its hours")
        out += [f"{s['id']}: source without a link: {n}" for n, u in s.get("sources", []) if not u.startswith("https://")]
        if s.get("pin") and s["pin"] not in pins:
            out.append(f"{s['id']}: pin {s['pin']} isn't on the map")
        if not s.get("fit") and not s.get("moment"):
            out.append(f"{s['id']}: neither agreed hours nor a moment")
        for lang in LANGS:
            c = s.get(lang) or {}
            out += [f"{s['id']} ({lang}): no {f}" for f in ("t", "at", "hours", "d") if not c.get(f)]
            if not (c.get("guide") or c.get("map")):
                out.append(f"{s['id']} ({lang}): no guide and no map link")
            for f in ("guide", "map"):
                if c.get(f) and c[f].startswith("/es/") != (lang == "es"):
                    out.append(f"{s['id']} ({lang}): {f} links to the other language")
    for slug, times in data["steps"].items():
        for name in (slug, data["pairs"][slug]):
            lines = checklist(root, name)
            if len(lines) != len(times):
                out.append(f"{name}: {len(lines)} checklist lines, {len(times)} step times")
            out += [f"{name}: step {i + 1} says {step_minutes(x)}, night.json says {t}" for i, (x, t) in enumerate(zip(lines, times)) if step_minutes(x) != t]
    text = " ".join(_strings({"s": [[s[x] for x in LANGS] for s in data["secrets"]], "a": data["also"], "w": W})).lower()
    out += [f"cut claim in the text: {p}" for p in cut if p in text]
    if "—" in text:
        out.append("em dash in the text")
    for lang in LANGS:
        if len(W[lang]["title"]) > 60 or len(W[lang]["desc"]) > 158:
            out.append(f"{lang}: title or description too long")
    return out


# ------------------------------------------------------------------ the page
def _json(x):
    return json.dumps(x, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")


def _link(name, url, lang):
    return f'<a href="{html.escape(url)}" target="_blank" rel="noopener"{" lang=" + chr(34) + "en" + chr(34) if lang == "es" else ""}>{html.escape(name)}</a>'


def first_hour(s):
    """Sort key: the night starts at noon."""
    return ((s["moment"]["from"] if s.get("moment") else s["fit"][0]) - 720) % 1440


def _picture(alt):
    return (f'<img class="nc-poster" src="/img/night/poster.webp" width="1040" height="664" alt="{html.escape(alt)}" fetchpriority="high" decoding="async">')


def body(data, lang):
    """<main> of the page: the drawing, the controls (shown once the script runs), the written table and the notes."""
    w, e = W[lang], html.escape
    btn = lambda attrs, text: f'<button type="button" {attrs}>{text}</button>'
    signs = ("\u221210", "\u22121", "+1", "+10")
    nudges = "".join(btn(f'data-add="{d}"', f'<span aria-hidden="true">{s} min</span><span class="nc-sr">{n}</span>') for d, s, n in zip((-10, -1, 1, 10), signs, w["nudge"]))
    sleep = "".join(btn(f'data-slept="{m}"', s) for m, s in zip(SLEEP, w["sleep"]))
    ticks = "".join(f"<span>{x}</span>" for x in w["ticks"])
    out = [f'<link rel="stylesheet" href="/js/vr-night.css"><h1>{w["h1"]}</h1><p class="lede nc-intro">{w["intro"]}</p>',
           f'<div id="nc" data-mode="free"><div class="nc-stage">{_picture(w["picture"])}<canvas id="nc-canvas" class="nc-app" aria-hidden="true"></canvas>'
           '<div id="nc-dots" class="nc-app" aria-hidden="true"></div><p id="nc-time" class="nc-app" role="timer" aria-live="off">1:00 AM</p>'
           f'<div class="nc-look nc-app">{btn("data-look=-1 aria-label=" + chr(34) + w["left"] + chr(34), "<span aria-hidden=true>&lsaquo;</span>")}'
           f'{btn("id=nc-next", w["next"])}{btn("data-look=1 aria-label=" + chr(34) + w["right"] + chr(34), "<span aria-hidden=true>&rsaquo;</span>")}</div></div>',
           f'<div class="nc-app nc-panel"><p id="nc-peek" hidden><b id="nc-peek-t"></b> {btn("id=nc-back", w["back"])}</p><p id="nc-old" class="nc-warn" hidden>{w["old"]}</p>'
           f'<label for="nc-dial">{w["dial"]}</label><input id="nc-dial" type="range" min="0" max="1439" step="1" value="780"><div class="nc-ticks" aria-hidden="true">{ticks}</div>'
           f'{btn("id=nc-go", w["t"]["go"])}<p id="nc-status" class="nc-fine">{w["t"]["help"]}</p><p id="nc-check" class="nc-warn" hidden>{w["check"]}</p><p id="nc-nostore" class="nc-warn" hidden>{w["nostore"]}</p>'
           f'<div class="nc-row4">{nudges}</div><p class="nc-lab" id="nc-slept">{w["slept"]}</p><div class="nc-row4" role="group" aria-labelledby="nc-slept">{sleep}</div></div>',
           f'<p id="nc-say" class="nc-sr" role="status" aria-live="polite"></p><div class="nc-app"><h2>{w["good"]}</h2><p id="nc-none" hidden></p><ul id="nc-good" class="nc-list"></ul>'
           f'<section id="nc-maybe-box"><h2>{w["maybe"]}</h2><ul id="nc-maybe" class="nc-list"></ul></section>'
           f'<details id="nc-later-box"><summary><h2>{w["later"]}</h2> <span id="nc-later-n"></span></summary><ul id="nc-later" class="nc-list"></ul></details>'
           f'<div class="nc-tools">{btn("id=nc-awake hidden aria-pressed=false", w["t"]["awake"])}{btn("id=nc-save", w["save"])}</div><p id="nc-tool-msg" class="nc-fine" role="status"></p></div></div>']
    flat = [{**{k: s[k] for k in ("id", "pin", "fit", "wide", "moment", "ch", "scene")}, **s[lang]} for s in data["secrets"]]
    files = ["/js/vr-night-core.js", "/js/vr-night.js", "/js/vr-night-scene.js", "/js/vr-night.css", "/img/night/poster.webp"]
    out.append(f'<script type="application/json" id="nc-data">{_json({"t": w["t"], "until": data["list_open_ended_until"], "files": files, "secrets": flat})}</script>'
               '<script src="/js/vr-night-core.js"></script><script src="/js/vr-night.js"></script>')
    rows = "".join(f'<tr><td data-h="{w["th"][0]}"><b>{e(s[lang]["t"])}</b></td><td data-h="{w["th"][1]}">{e(s[lang]["hours"])}</td><td data-h="{w["th"][2]}">{e(s[lang]["at"])}</td><td data-h="{w["th"][3]}">'
                   + ", ".join(f'<a href="{s[lang][k]}" aria-label="{w[k]}: {e(s[lang]["t"])}">{w[k]}</a>' for k in ("guide", "map") if s[lang][k]) + "</td></tr>"
                   for s in sorted(data["secrets"], key=first_hour))
    out.append(f'<div class="nc-nojs"><h2>{w["table"]}</h2><table><thead><tr>{"".join(f"<th>{x}</th>" for x in w["th"])}</tr></thead><tbody>{rows}</tbody></table></div>')
    for g, name in w["groups"].items():
        out.append(f'<h2>{name}</h2><ul class="list">' + "".join(f'<li><a href="{a[lang][2]}">{e(a[lang][0])}</a>: {e(a[lang][1])}</li>' for a in data["also"] if a["group"] == g) + "</ul>")
    rule = [x for x in data["clock_sources"] if "checking the time" not in x[0]]
    clock = w["and"].join(_link(n.split(":")[0], u, lang) for n, u in rule)
    out.append(f'<div class="sources"><h2>{w["how"]}</h2>' + "".join(f"<p>{x.replace('{clock}', clock)}</p>" for x in w["notes"])
               + f'<h3>{w["sources"]}</h3><ul class="list nc-src">' + "".join(f'<li>{e(s[lang]["t"])}: ' + "; ".join(_link(n, u, lang) for n, u in s["sources"]) + "</li>" for s in data["secrets"])
               + f'</ul><p>{w["checked"].format(date=nice_date(data["checked"], lang))}</p></div>')
    return "".join(out)


def jsonld(lang):
    w, url = W[lang], f"{DOMAIN}/{PATHS[lang]}"
    return [{"@context": "https://schema.org", "@type": "WebApplication", "name": w["app"], "url": url, "description": w["desc"], "inLanguage": lang,
             "applicationCategory": "GameApplication", "operatingSystem": "Any", "browserRequirements": "JavaScript", "isAccessibleForFree": True,
             "image": card(lang), "dateModified": UPDATED, "offers": {"@type": "Offer", "price": "0", "priceCurrency": "USD"},
             "publisher": {"@type": "Organization", "name": "Vice Replay", "url": DOMAIN + "/"}},
            {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
                {"@type": "ListItem", "position": 1, "name": w["home"][0], "item": DOMAIN + w["home"][1]},
                {"@type": "ListItem", "position": 2, "name": w["h1"], "item": url}]}]


def card(lang):
    return f"{DOMAIN}/og/night{'-es' if lang == 'es' else ''}.jpg"


def write_images(site, root=ROOT):
    """Our committed pictures (tools/night_poster.mjs) and the scripts, copied into the site."""
    src, site = Path(root) / "site" / "assets", Path(site)
    for d in ("js", "img/night", "og"):
        (site / d).mkdir(parents=True, exist_ok=True)
    for f in SCRIPTS:
        shutil.copy(src / f, site / "js" / f)
    for f in ("poster.webp", "card.webp"):
        shutil.copy(src / "night" / f, site / "img" / "night" / f)
    for lang in LANGS:
        shutil.copy(src / "night" / f"og-{lang}.jpg", site / "og" / card(lang).rsplit("/", 1)[1])


# ------------------------------------------------------------------ hooks for tools/site_guides.py
def build(site, page, root=ROOT):
    """Write both pages with the builder's own page(); returns [(path, updated)] for the sitemaps ([] when switched off)."""
    if not enabled(root):
        for lang in LANGS:
            page(PATHS[lang], W[lang]["title"], W[lang]["desc"], f'<h1>{W[lang]["h1"]}</h1><p class="lede">{W[lang]["off"]}</p>', lang=lang)
            f = Path(site) / PATHS[lang] / "index.html"
            f.write_text(re.sub(r'<meta name="robots" content="[^"]*">', '<meta name="robots" content="noindex,follow">', f.read_text()))
        return []
    data = load(root)
    bad = problems(data, root)
    if bad:
        raise SystemExit("night clock problems: " + "; ".join(bad))
    write_images(site, root)
    for lang in LANGS:
        page(PATHS[lang], W[lang]["title"], W[lang]["desc"], body(data, lang), image=card(lang), jsonld=jsonld(lang), lang=lang)
    return [(PATHS[lang], UPDATED) for lang in LANGS]


def search_items(lang, root=ROOT):
    """Rows for js/search-<lang>.json: the page, found by its secrets too."""
    return [["guide", W[lang]["h1"], W[lang]["title"], "/" + PATHS[lang], W[lang]["search"]]] if enabled(root) else []


def _card(lang):
    a, b = W[lang]["links"]["card"]
    return (f'<a class="card pic" href="/{PATHS[lang]}"><img src="/img/night/card.webp" width="480" height="252" alt="" loading="lazy"><span><b>{a}</b><small>{b}</small></span></a>')


def _bar(data, slug, lang):
    """The bar's own data and scripts, right after the timed checklist and not deferred: the bar is in place before anything
    below it exists, so a link to a later heading doesn't jump. The script draws the bar; without it nothing changes."""
    d = {"slug": slug, "steps": data["steps"][slug], "until": 300 if slug != "gta-6-ghost-ship" else 240, "t": W[lang]["bar"]}
    return (f'<link rel="stylesheet" href="/js/vr-night.css"><script type="application/json" id="nb-data">{_json(d)}</script>'
            '<script src="/js/vr-night-core.js"></script><script src="/js/vr-night-bar.js"></script>')


def install(site, root=ROOT):
    """The links in and the play-along bars. Finished pages only; every line sits between markers and is rewritten on each
    build. Returns how many pages carry something. A page or anchor that isn't there is skipped, never an error."""
    site, on, n = Path(site), enabled(root), 0
    data = load(root)
    P = lambda lang, x: '<p class="nightlink">' + W[lang]["links"][x] + "</p>"
    lede = re.compile(r'<p class="lede">.*?</p>', re.S)
    jobs = {}                                      # page -> [(regex, before or after the match, html)]
    for lang, hub, eggs, secret, big in (("en", "guides", "gta-6-easter-eggs", "gta-6-secret-missions", "gta-6-map-leonida-places"),
                                         ("es", "es/guias", "secretos-gta-6", "misiones-secretas-gta-6", "mapa-gta-6")):
        night = list(data["pairs"]) if lang == "en" else list(data["pairs"].values())
        for g in (eggs, secret, *night):
            jobs[f"{hub}/{g}"] = [(lede, 1, P(lang, "guide"))]
        for en, es in data["pairs"].items():
            jobs[f"{hub}/{en if lang == 'en' else es}"].append(("bar", 1, _bar(data, en, lang)))
        jobs[f"{hub}/{big}"] = [(lede, 1, P(lang, "map"))]
        jobs[hub] = [(lede, 1, P(lang, "guide"))]
    jobs["progress"] = [(re.compile(r'<div class="vrme-how">'), 0, _card("en"))]
    jobs["es/progreso"] = [(re.compile(r'<div class="vrme-how">'), 0, _card("es"))]
    jobs[""] = [(re.compile(r'\s*<section class="group" id="latest">'), 0, f'<section class="group" id="night"><div class="cards">{_card("en")}</div></section>')]
    jobs["es"] = [(re.compile(r'<h2 class="cat">Lo más buscado'), 0, f'<div class="cards" id="noche">{_card("es")}</div>')]
    item = lambda lang, extra="": (f'<a class="item" href="/{PATHS[lang]}"{extra}>{W[lang]["links"]["card"][0]}{" (español)" if lang == "es" else ""}<small>{W[lang]["links"]["card"][1]}</small><span aria-hidden="true">→</span></a>')
    jobs["links"] = [(re.compile(r'(?<=</p>\n)<div class="btns">.*?(?=\n</div>)', re.S), 1, item("en") + item("es", ' hreflang="es" lang="es"'))]
    for path, todo in jobs.items():
        f = site / path / "index.html"
        if not f.exists():
            continue
        old = f.read_text()
        s = MARK.sub("", old)
        done = False
        for where, after, add in todo if on else ():
            if where == "bar":
                lists = [m for m in re.finditer(r'<ul class="list" style="list-style:none[^>]*>.*?</ul>', s, re.S)]
                m = lists[1] if len(lists) > 1 and lists[1].group(0).count('type="checkbox"') == len(data["steps"]["gta-6-ghost-ship"]) else None
            else:
                m = where.search(s)
            if m:
                at = m.end() if after else m.start()
                s, done = s[:at] + OPEN + add + SHUT + s[at:], True
        n += done
        if s != old:
            f.write_text(s)
    return n
