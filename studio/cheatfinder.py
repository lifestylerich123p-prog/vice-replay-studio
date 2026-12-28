"""Dec 27 (owner: "build the interactive features"): the GTA 6 cheat list, the finder above it and the Big view.

table() is the full list both cheat pages print (site/cheats.json, always there, with or without the finder). The
finder works ON that list: site/assets/vr-cheats.js hides the rows that don't match and nothing is drawn twice, so a
link to one cheat, find-in-page, printing and a visit without JavaScript all use the same rows. The Big view fills the
screen with one code for people who hold their phone next to the TV.

A cheat's id is its code in letters (up, right, down, left = urdl): the same in both languages, and adding or moving a
cheat never moves anybody's saved ones. tools/site_guides.py calls install() near the end, after the guides'
fingerprints and sitemap dates exist; config/cheat-finder.json {"enabled": false} + a rebuild takes the finder out."""
import html
import json
import re
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CONFIG = ROOT / "config" / "cheat-finder.json"
CHEATS = ROOT / "site" / "cheats.json"
ASSETS = ("vr-cheats.js", "vr-cheats.css")
PAGES = {"en": "guides/gta-6-cheats/index.html", "es": "es/guias/trucos-gta-6/index.html"}
SLOT = re.compile(r"<!--FINDER-->.*?<!--/FINDER-->", re.S)
TOC = re.compile(r"<!--FINDER-TOC-->.*?<!--/FINDER-TOC-->", re.S)

GROUPS = [("player", "Player cheats", "Trucos de jugador"), ("combat", "Weapon and combat cheats", "Trucos de armas y combate"),
          ("vehicles", "Vehicle cheats", "Trucos de vehículos"), ("world", "Time and weather cheats", "Trucos de hora y clima"),
          ("filters", "Screen filter cheats", "Trucos de filtros de pantalla")]
ARROWS = {"en": {"↑": "Up", "↓": "Down", "←": "Left", "→": "Right"},
          "es": {"↑": "Arriba", "↓": "Abajo", "←": "Izquierda", "→": "Derecha"}}
LETTER = str.maketrans("↑↓←→", "udlr")

# words people type that the list itself doesn't say (search only, never shown): English name -> (English, Spanish)
CAR, MOTO = ("car", "carro coche auto"), ("motorcycle motorbike bike", "moto motocicleta")
PLANE = ("plane aircraft", "avión")
SEARCH = {
    "$250,000": ("money cash", "dinero plata"), "Drunk": ("alcohol", "borracho alcohol"),
    "Raise heat level": ("police cops stars", "policía estrellas"), "Raise wanted level": ("police cops stars", "policía estrellas"),
    "Body armor": ("vest armour", "armadura"), "Repair vehicle": ("fix car", "arreglar carro coche auto"),
    "Unlimited nitrous": ("nitro car", "carro coche auto"), "Max ammo": ("bullets", "balas"), "Infinite ammo": ("bullets", "balas"),
    "Cycle weather": ("rain sun", "lluvia sol tiempo"), "Move time forward": ("night day", "noche día"), "Pause time of day": ("night day", "noche día"),
    "Interstate Ambulance": ("", "ambulancia"), "Airboat 09": ("boat", "lancha bote"), "BMX": ("bike bicycle", "bici bicicleta"),
    "Bravado Banshee": CAR, "'65 Vapid Dominator": CAR, "Progen Emerus": CAR, "Truffade Thrax": CAR, "Vapid Stanier G2 Taxi": CAR,
    "Nagasaki Carbon RS": MOTO, "Maibatsu Sanchez": MOTO, "Western Zombie Bobber": MOTO,
    "Hauners P-996 Lazer": ("jet " + PLANE[0], "jet " + PLANE[1]), "Lapwing Mallard": PLANE, "Nagasaki Sea Sparrow": ("helicopter", "helicóptero"),
    "Hauners Rhino Tank": ("", "tanque"), "MTL Pumper": ("fire truck", "camión de bomberos"), "Inflatable Flamingo": ("", "flamenco inflable"),
}
SEARCH_GROUP = {"player": ("", ""), "combat": ("weapon gun", "arma"), "vehicles": ("vehicle", "vehículo"),
                "world": ("time weather", "hora clima"), "filters": ("filter screen", "filtro pantalla")}

T = {
    "en": {"h": "Cheat finder", "intro": "Tap a code and it fills your screen, so you can read it from the couch while you enter it.",
           "search": "Search cheats by name", "ph": "money, armor, car, filter", "show": "Show", "all": "All", "fav": "Saved",
           "groups": {"player": "Player", "combat": "Combat", "vehicles": "Vehicles", "world": "Time, weather", "filters": "Filters"},
           "pad": "D-pad", "know": "Know the arrows but not the name? Tap them here.", "undo": "Undo", "clear": "Clear",
           "kb": "Use my keyboard's arrows", "reset": "Show all",
           "late": "The finder isn't loading. The full list is right below.", "note": "Saved cheats and best times stay on this device. No account.",
           "one": "1 cheat", "many": "{n} cheats", "start1": "1 cheat starts like this", "start": "{n} cheats start like this", "exact": "That's {name}.",
           "noArrows": "No cheat starts with those arrows. Undo the last one.", "noWord": "No cheat matches that. Try another word.",
           "noAll": "No cheat matches all of that.", "noFav": "Nothing saved yet. Tap Save next to a cheat.",
           "kbOn": "Your keyboard's arrows now go to the finder. Press Esc to stop.", "kbOff": "Your keyboard's arrows scroll the page again.",
           "save": "Save", "saved": "Saved", "gone": "Removed from your saved cheats.", "kept": "Saved on this device.",
           "noSave": "This browser isn't saving (private window?). Nothing was saved.",
           "noRead": "We couldn't read what this browser had saved, so we left it alone.",
           "big": "Big view", "close": "Close",
           "how": "In free roam, press Up on the D-pad for your phone. Hold L1 and press R1 (LB and RB on Xbox). Keep holding and enter:",
           "copy": "Copy code", "copied": "Copied.", "noCopy": "Your browser didn't allow copying. Select it here: {code}",
           "practice": "Practice", "stop": "Stop practicing", "ready": "Enter it on this pad. The clock starts with your first arrow.",
           "bad": "Wrong arrow. Start again.", "done": "Done in {s} s.", "first": "That's your best so far.", "best": "Your best: {s} s.",
           "awake": "Your screen stays on while this is open.",
           "dark": "If your screen turns off, set a longer screen timeout in your device's settings."},
    "es": {"h": "Buscador de trucos", "intro": "Toca un código para verlo en toda la pantalla y leerlo desde el sillón mientras lo marcas.",
           "search": "Busca un truco por nombre", "ph": "dinero, carro, filtro", "show": "Mostrar", "all": "Todos", "fav": "Guardados",
           "groups": {"player": "Jugador", "combat": "Combate", "vehicles": "Vehículos", "world": "Hora y clima", "filters": "Filtros"},
           "pad": "Cruceta", "know": "¿Sabes las flechas pero no el nombre? Tócalas aquí.", "undo": "Deshacer", "clear": "Borrar",
           "kb": "Usar las flechas de mi teclado", "reset": "Ver todos",
           "late": "El buscador no carga. La lista completa está aquí abajo.", "note": "Tus trucos guardados y mejores tiempos se quedan en este dispositivo. Sin cuenta.",
           "one": "1 truco", "many": "{n} trucos", "start1": "1 truco empieza así", "start": "{n} trucos empiezan así", "exact": "Es {name}.",
           "noArrows": "Ningún truco empieza con esas flechas. Deshaz la última.", "noWord": "Ningún truco coincide. Prueba otra palabra.",
           "noAll": "Ningún truco coincide con todo eso.", "noFav": "Todavía no guardas ninguno. Toca Guardar junto a un truco.",
           "kbOn": "Las flechas de tu teclado ahora van al buscador. Presiona Esc para dejar de usarlas.", "kbOff": "Las flechas de tu teclado vuelven a mover la página.",
           "save": "Guardar", "saved": "Guardado", "gone": "Ya no está en tus guardados.", "kept": "Guardado en este dispositivo.",
           "noSave": "Este navegador no está guardando (¿ventana privada?). No se guardó nada.",
           "noRead": "No pudimos leer lo que este navegador tenía guardado, así que no lo tocamos.",
           "big": "Vista grande", "close": "Cerrar",
           "how": "Fuera de misiones, presiona arriba en la cruceta para sacar el teléfono. Mantén L1 y presiona R1 (LB y RB en Xbox). Sin soltarlos, marca:",
           "copy": "Copiar código", "copied": "Copiado.", "noCopy": "Tu navegador no permitió copiar. Selecciónalo aquí: {code}",
           "practice": "Practicar", "stop": "Dejar de practicar", "ready": "Márcalo en esta cruceta. El reloj empieza con tu primera flecha.",
           "bad": "Flecha equivocada. Empieza otra vez.", "done": "Listo en {s} s.", "first": "Es tu mejor tiempo hasta ahora.", "best": "Tu mejor tiempo: {s} s.",
           "awake": "Tu pantalla queda encendida mientras esto esté abierto.",
           "dark": "Si tu pantalla se apaga, aumenta el tiempo de espera en los ajustes de tu dispositivo."},
}
# what the script needs; the rest is only in the page
JS_WORDS = ("one", "many", "start1", "start", "exact", "noArrows", "noWord", "noAll", "noFav", "kbOn", "kbOff", "save", "saved", "gone", "kept",
            "noSave", "noRead", "big", "copied", "noCopy", "practice", "stop", "ready", "bad", "done", "first", "best", "awake", "dark")
# the links in: (page, on, off). The English home page is kept by hand, so its label is swapped here
HOME_LABEL = ("All 61 GTA 6 cheat codes, big enough to read from the couch", "GTA 6 cheat codes: what's real?")
LINKS_NOTE = {True: "All 61 codes. Tap one and it fills your screen", False: "All 61 codes: money, armor, ammo, cars and filters"}


def enabled(config=None):
    try:
        return bool(json.loads(Path(config or CONFIG).read_text(encoding="utf-8")).get("enabled"))
    except (OSError, ValueError, AttributeError):
        return False


def cheats():
    return json.loads(CHEATS.read_text(encoding="utf-8"))["cheats"]


def cheat_id(code):
    """The saved id: 'urdl' for up, right, down, left. An unknown sign stops the build instead of saving under a broken id."""
    out = code.translate(LETTER)
    if not re.fullmatch("[udlr]+", out):
        raise ValueError(f"not a D-pad code: {code!r}")
    return out


def said(code, lang):
    return ", ".join(ARROWS[lang][a] for a in code)


def table(lang="en", rows=None):
    """Every cheat, grouped: name, what it does, the D-pad code (arrows read out as words by screen readers), unlock.
    The code links to its own row, so a cheat can be shared; the finder's script turns that link into the Big view."""
    e, rows = html.escape, cheats() if rows is None else rows
    ids = [cheat_id(c["code"]) for c in rows]
    if len(set(ids)) != len(ids):
        raise ValueError("two cheats have the same code: " + ", ".join(sorted({i for i in ids if ids.count(i) > 1})))
    left = {c["group"] for c in rows} - {g[0] for g in GROUPS}
    if left:
        raise ValueError(f"cheats in an unknown group: {sorted(left)}")
    code = ("font-family:system-ui,-apple-system,'Segoe UI Symbol','Noto Sans Symbols 2',sans-serif;color:var(--cyan);text-decoration:none;"
            "font-size:22px;letter-spacing:5px;line-height:1.3;margin:3px 0;word-break:break-word")
    out = ["<!--FINDER--><!--/FINDER-->"]
    for key, en_h, es_h in GROUPS:
        some = [c for c in rows if c["group"] == key]
        if not some:
            continue
        out.append(f'<h2>{es_h if lang == "es" else en_h}</h2><div class="box cheats" data-g="{key}" style="padding:4px 16px">')
        for n, c in enumerate(some):
            what, i = c[f"what_{lang}"], cheat_id(c["code"])
            if lang == "es" and c["es"] != c["en"]:   # the guides (and an English menu) use the English name
                what = c["en"] + (": " + what if what else "")
            out.append(f'<div class="cheat" id="cheat-{i}" style="padding:12px 0{";border-top:1px solid var(--line)" if n else ""}">'
                       f'<div class="cheat-n"><b>{e(c[lang])}</b>'
                       + (f' <span style="color:var(--muted)">· {e(what)}</span>' if what else "")
                       + f'</div><a class="cheat-c" href="#cheat-{i}" aria-label="{said(c["code"], lang)}" style="display:block;{code}">{c["code"]}</a>'
                       f'<div style="color:var(--muted);font-size:15px">{"Se desbloquea" if lang == "es" else "Unlock"}: {e(c[f"unlock_{lang}"])}</div></div>')
        out.append("</div>")
    return "".join(out)


def _pad(t, lang):
    names = ARROWS[lang]
    return (f'<div class="ct-pad" role="group" aria-label="{t["pad"]}">'
            + "".join(f'<button type="button" class="ct-{k}" data-k="{a}" aria-label="{names[a]}">{a}</button>'
                      for k, a in (("u", "↑"), ("l", "←"), ("r", "→"), ("d", "↓"))) + '<span class="ct-mid"></span></div>')


def block(lang, rows=None):
    """The finder and the closed Big view. Shown only where scripts run; its words for the rows travel as one JSON."""
    t, e, rows = T[lang], html.escape, cheats() if rows is None else rows
    chips = [("all", t["all"]), ("fav", t["fav"])] + list(t["groups"].items())
    es = lang == "es"
    more = {cheat_id(c["code"]): " ".join(x for x in (SEARCH.get(c["en"], ("", ""))[es], SEARCH_GROUP[c["group"]][es]) if x) for c in rows}
    data = json.dumps({"t": {k: t[k] for k in JS_WORDS}, "say": ARROWS[lang], "more": {k: v for k, v in more.items() if v}},
                      ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    return (
        f'<link rel="stylesheet" href="/js/vr-cheats.css"><section class="ct" id="cheat-finder" aria-labelledby="ct-h">'
        f'<p class="ct-late">{t["late"]}</p><div class="ct-in"><h2 id="ct-h">{t["h"]}</h2><p class="ct-intro">{t["intro"]}</p>'
        f'<label class="ct-lab" for="ct-q">{t["search"]}</label><input type="search" id="ct-q" placeholder="{e(t["ph"])}" autocomplete="off" enterkeyhint="search">'
        f'<div class="ct-chips" role="group" aria-label="{t["show"]}">'
        + "".join(f'<button type="button" data-show="{k}" aria-pressed="{"true" if k == "all" else "false"}">{e(v)}</button>' for k, v in chips)
        + f'</div><div class="ct-find">{_pad(t, lang)}<div class="ct-side"><div class="ct-seq"><p class="ct-know">{t["know"]}</p>'
        f'<p class="ct-typed ct-off" role="img"></p></div>'
        f'<div class="ct-keys"><button type="button" class="ct-undo">{t["undo"]}</button> <button type="button" class="ct-clear">{t["clear"]}</button> '
        f'<button type="button" class="ct-kb" aria-pressed="false">{t["kb"]}</button></div></div></div>'
        f'<div class="ct-foot"><p class="ct-say" role="status">{t["many"].format(n=len(rows))}</p><button type="button" class="ct-reset" hidden>{t["reset"]}</button></div>'
        f'<p class="ct-note">{t["note"]}</p></div>'
        f'<dialog class="ctb" aria-labelledby="ctb-n" aria-describedby="ctb-how ctb-code" hidden><div class="ctb-top"><h2 id="ctb-n"></h2>'
        f'<button type="button" class="ctb-close">{t["close"]}</button></div><p class="ctb-how" id="ctb-how">{t["how"]}</p>'
        f'<div class="ctb-code" id="ctb-code" role="img"></div><p class="ctb-say" role="status"></p><div class="ctb-pad" hidden>{_pad(t, lang)}</div>'
        f'<div class="ctb-act"><button type="button" class="ctb-save" aria-pressed="false">{t["save"]}</button>'
        f'<button type="button" class="ctb-copy">{t["copy"]}</button><button type="button" class="ctb-go">{t["practice"]}</button></div>'
        f'<p class="ctb-awake"></p></dialog>'
        f'<script type="application/json" class="ct-data">{data}</script><script src="/js/vr-cheats.js" defer></script></section>')


def fit(doc, lang, on, rows=None):
    """One cheat page with the finder in its slot (and a line in the jump list), or without both."""
    doc = TOC.sub("", SLOT.sub("<!--FINDER--><!--/FINDER-->", doc))
    if not on or not SLOT.search(doc):
        return doc
    doc = SLOT.sub(lambda m: f"<!--FINDER-->{block(lang, rows)}<!--/FINDER-->", doc, count=1)
    first = re.search(r'<!--/FINDER--><h2 id="([^"]+)"', doc)
    if first:
        doc = doc.replace(f'<a href="#{first[1]}">', f'<!--FINDER-TOC--><a href="#cheat-finder">{T[lang]["h"]}</a><!--/FINDER-TOC--><a href="#{first[1]}">', 1)
    return doc


def _write(path, text):
    if path.read_text(encoding="utf-8") != text:
        path.write_text(text, encoding="utf-8")


def install(site, on=None):
    """The number of cheat pages that carry the finder now. Running it again changes nothing."""
    site, on, n = Path(site), enabled() if on is None else on, 0
    for lang, page in PAGES.items():
        f = site / page
        if f.exists():
            new = fit(f.read_text(encoding="utf-8"), lang, on)
            n += '<section class="ct"' in new
            _write(f, new)
    home = site / "index.html"
    if home.exists():
        new = home.read_text(encoding="utf-8")
        for old in HOME_LABEL:
            new = new.replace(f'href="/guides/gta-6-cheats/">{old}<', f'href="/guides/gta-6-cheats/">{HOME_LABEL[0 if on else 1]}<')
        _write(home, new)
    for a in ASSETS:
        if on:
            (site / "js").mkdir(exist_ok=True)
            shutil.copy(ROOT / "site" / "assets" / a, site / "js" / a)
        else:
            (site / "js" / a).unlink(missing_ok=True)
    return n
