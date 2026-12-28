"""Dec 28 (owner: website modern look, second step): Quick jump, the site's search from any page.

A search button in the shared menu and the keys / and Ctrl or Cmd + K open one box with the results of the SAME list
(/js/search-<lang>.json) and the SAME matching as the home search: bundle() copies the lines between the /*find*/ marks of
VS_JS (tools/site_guides.py) into the one file a page loads (/js/vr-jump-<lang>.js), so there is no second matcher to drift.
The list is fetched when the box opens. Nothing is stored, sent or counted (an opened answer keeps the count the home search
already had). Without JavaScript the button is a link to the home page's search box.

tools/site_guides.py calls install() near the end, after the guides' fingerprints and sitemap dates exist, so the button
never moves a page's date. Everything sits between <!--JUMP--> and <!--/JUMP-->: config/quick-jump.json {"enabled": false}
+ a rebuild takes it out again."""
import json
import re
from pathlib import Path

from studio import cheatfinder, mapv2, nightclock

ROOT = Path(__file__).resolve().parent.parent
CONFIG = ROOT / "config" / "quick-jump.json"
ASSETS = ROOT / "site" / "assets"
JS = {"en": "vr-jump-en.js", "es": "vr-jump-es.js"}   # one file per language: half the words on every page
EXCLUDED = {"guides/gta-6-ps5-pro-worth-it/index.html": "running experiment (until Dec 30): the page stays as it is"}
SKIP = re.compile(r"(?:e|v|r|offline)/")   # counter pages, campaign redirects, the offline page (it has no menu)
BLOCK = re.compile(r"<!--JUMP-->.*?<!--/JUMP-->", re.S)
MENU = re.compile(r'(<nav><a class="brand" href="/(?:es/)?">.*?</a>)', re.S)       # the shared menu, page() in site_guides
GEAR = re.compile(r'(<main class="wrap">\s*<a class="brand" href="/"[^>]*>.*?</a>)', re.S)   # /gear/ is written by hand
FIND = re.compile(r"/\*find\*/\n(.*?)/\*/find\*/", re.S)

W = {
    "en": {"word": "Search", "name": "Search Vice Replay", "ph": "Where to?", "close": "Close", "keys": "Search (press /)",
           "guide": "Guides", "map": "On the map", "vehicle": "Vehicles", "answer": "Quick answers", "upd": "updated",
           "wait": "Loading the list…", "one": "1 result", "many": "{n} results", "top": "The {n} best results",
           "none": "Nothing here for “{q}”. Try fewer words, or look in:",
           "off": "You're offline and the search isn't saved on this device yet. Pages you opened before still work.",
           "err": "Search isn't loading right now. These pages still work:",
           "tip": ["Opens with ", "/", " on any page. ", "↑", " ", "↓", " move, ", "Enter", " opens."],
           "else": [{"u": mapv2.MAP_URL["en"], "t": "The map and its own search"},
                    {"u": "/guides/", "t": "All guides"}]},
    "es": {"word": "Buscar", "name": "Buscar en Vice Replay", "ph": "¿A dónde vas?", "close": "Cerrar", "keys": "Buscar (tecla /)",
           "guide": "Guías", "map": "En el mapa", "vehicle": "Vehículos", "answer": "Respuestas rápidas", "upd": "actualizado el",
           "wait": "Cargando la lista…", "one": "1 resultado", "many": "{n} resultados", "top": "Los {n} mejores resultados",
           "none": "No hay nada aquí para “{q}”. Prueba con menos palabras o mira en:",
           "off": "No tienes conexión y la búsqueda todavía no está guardada en este dispositivo. Las páginas que ya abriste siguen funcionando.",
           "err": "La búsqueda no carga en este momento. Estas páginas sí funcionan:",
           "tip": ["Se abre con ", "/", " en cualquier página. ", "↑", " ", "↓", " para moverte, ", "Enter", " para abrir."],
           "else": [{"u": mapv2.MAP_URL["es"], "t": "El mapa y su propia búsqueda"},
                    {"u": "/es/guias/", "t": "Todas las guías"}]},
}
# what an empty box offers: (page, title, small line); a page the build doesn't have is left out
TOOLS = {
    "en": [(mapv2.MAP_URL["en"], "GTA 6 map", "Every spot we've pinned"), ("/progress/", "Your progress", "What you've found so far"),
           ("/night/", "Night clock", "What's out at your game's hour"), ("/guides/gta-6-cheats/", "Cheat finder", "One code, full screen"),
           ("/help/", "Console and PC help", "Sound, controllers, monitors"), ("/gear/", "Gear", "What to buy, and what you can skip")],
    "es": [(mapv2.MAP_URL["es"], "Mapa de GTA 6", "Todos los lugares que marcamos"), ("/es/progreso/", "Tu progreso", "Lo que ya encontraste"),
           ("/es/noche/", "Reloj nocturno", "Qué sale a la hora de tu juego"), ("/es/guias/trucos-gta-6/", "Buscador de trucos", "Un código, en toda la pantalla"),
           ("/es/ayuda/", "Ayuda de consola y PC", "Sonido, controles, monitores"), ("/es/equipo/", "Equipo", "Qué comprar y qué no hace falta")],
}
PLAIN_CHEATS = {"Cheat finder": ("Cheat codes", "The full list"), "Buscador de trucos": ("Trucos", "La lista completa")}

# In the menu's first row next to the name on phones; an icon between the name and the links where everything is one row
# (584-959 px, the links move 7 px closer to make its room); beside the 720 px column on wider screens, so nothing that
# was there moves. It never adds height: it takes the row's 39.6 px and its tap area reaches 44.
CSS = (".vrj{position:relative;box-sizing:border-box;display:inline-flex;align-items:center;gap:7px;height:36px;margin:1px 0 1px auto;padding:0 13px 0 11px;border:1px solid #5b4b70;"
       "border-radius:18px;color:#f4eefc;font:700 14px/1 var(--body);text-decoration:none;white-space:nowrap}.vrj::after{content:\"\";position:absolute;inset:-5px}"
       ".vrj svg{flex:none;width:17px;height:17px;fill:none;stroke:#00e5d2;stroke-width:2.4;stroke-linecap:round}.vrj:hover{border-color:#ff1f8e}"
       ".vrj:focus-visible{outline:2px solid #00e5d2;outline-offset:2px}main:has(>.vrj-g){position:relative}.vrj-g{position:absolute;top:26px;right:max(16px,env(safe-area-inset-right,0px))}"
       "@media(min-width:584px) and (max-width:959px){nav .menu{gap:2px 9px}nav .vrj{width:36px;padding:0;margin-inline:auto -8px;justify-content:center;border-color:transparent}"
       "nav .vrj span{position:absolute;width:1px;height:1px;overflow:hidden;clip-path:inset(50%)}}"
       "@media(min-width:960px){nav{position:relative}nav .vrj{position:absolute;left:100%;top:1px;margin:0 0 0 14px}}")


def enabled(config=None):
    try:
        return bool(json.loads(Path(config or CONFIG).read_text()).get("enabled"))
    except (OSError, ValueError):
        return False


def link(lang, extra=""):
    return (f'<!--JUMP--><a class="vrj{extra}" href="{"/es/" if lang == "es" else "/"}#vs"><svg viewBox="0 0 24 24" aria-hidden="true">'
            f'<circle cx="10" cy="10" r="7"/><path d="m15.5 15.5 6 6"/></svg><span>{W[lang]["word"]}</span></a><!--/JUMP-->')


def head(lang, button=True):
    return "<!--JUMP-->" + (f"<style>{CSS}</style>" if button else "") + f'<script src="/js/{JS[lang]}" defer></script><!--/JUMP-->'


def fit(doc, on=True):
    """One page with the button (or, on the home page, whose second line is the search box itself, only the keys)."""
    doc = BLOCK.sub("", doc)
    if not on or "</head>" not in doc or 'http-equiv="refresh"' in doc:
        return doc
    lang = "es" if '<html lang="es' in doc else "en"
    new, n = MENU.subn(lambda m: m[1] + link(lang), doc, count=1)
    if not n:
        new, n = GEAR.subn(lambda m: m[1] + link(lang, " vrj-g"), doc, count=1)
    if not n and "data-vs=" not in doc:
        return doc
    return new.replace("</head>", head(lang, bool(n)) + "</head>", 1)


def _lean(js):
    """Without comments and indentation: this file is on every page."""
    js = re.sub(r"(?m)^\s*/\*.*?\*/\s*$", "", js, flags=re.S)
    js = re.sub(r"(?m)(?:^|(?<=\s))//\s.*$", "", js)
    return "\n".join(x.strip() for x in js.splitlines() if x.strip())


def tools(lang, site):
    out = []
    for url, title, small in TOOLS[lang]:
        if "cheats" in url or "trucos" in url:
            title, small = (title, small) if cheatfinder.enabled() else PLAIN_CHEATS[title]
        if url in ("/night/", "/es/noche/") and not nightclock.enabled():
            continue
        if (Path(site) / url.strip("/") / "index.html").exists():
            out.append({"u": url, "t": title, "m": small})
    return out


def _typo_rule():
    """The one-typo rule of vr-fold.js (the map's and the guide list's too): the search uses nothing else from that file."""
    src = (ASSETS / "vr-fold.js").read_text(encoding="utf-8")
    e1, least = re.search(r"\n  function e1(\(a, b\) \{.*?\n  \})\n", src, re.S), re.search(r"var MIN_TYPO = (\d+);", src)
    if not e1 or not least:
        raise SystemExit("quick jump: e1() or MIN_TYPO not found in vr-fold.js")
    return f"var VRF = {{MIN_TYPO: {least[1]}, e1: function {_lean(e1[1])}}};\n"


def bundle(lang, site, home_search):
    """/js/vr-jump-<lang>.js: the home search's own matching, the words and the box."""
    find = FIND.search(home_search)
    if not find:
        raise SystemExit("quick jump: the /*find*/ marks are missing in VS_JS (tools/site_guides.py)")
    data = lambda x: json.dumps(x, ensure_ascii=False, separators=(",", ":"))
    js = _lean((ASSETS / "vr-jump.js").read_text(encoding="utf-8"))
    css = "".join((ASSETS / "vr-jump.css").read_text(encoding="utf-8").splitlines())
    rule = _typo_rule() if "VRF." in find[1] else ""   # map v2's shared rule; without it the lines bring their own
    for mark, text in (('"@FIND@";', rule + find[1].strip()), ('"@LANG@"', data(lang)), ('"@WORDS@"', data({k: v for k, v in W[lang].items() if k != "word"})),
                       ('"@TOOLS@"', data(tools(lang, site))), ('"@CSS@"', data(css))):
        if js.count(mark) != 1:
            raise SystemExit(f"quick jump: {mark} is not in vr-jump.js exactly once")
        js = js.replace(mark, text)
    return "/* Vice Replay quick jump: made by studio/quickjump.py, don't edit here */\n" + js + "\n"


def _write(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    if not path.exists() or path.read_text(encoding="utf-8") != text:
        path.write_text(text, encoding="utf-8")


def install(site, home_search, on=None):
    """The number of pages that have Quick jump now. Running it again changes nothing."""
    site, on, n = Path(site), enabled() if on is None else on, 0
    for f in sorted(site.rglob("*.html")):
        rel = f.relative_to(site).as_posix()
        if SKIP.match(rel) or rel.startswith("."):
            continue
        doc = f.read_bytes().decode("utf-8")
        new = fit(doc, on and rel not in EXCLUDED)
        n += "/js/vr-jump-" in new
        if new != doc:
            f.write_bytes(new.encode("utf-8"))
    for lang, name in JS.items():
        if on:
            _write(site / "js" / name, bundle(lang, site, home_search))
        else:
            (site / "js" / name).unlink(missing_ok=True)
    return n
