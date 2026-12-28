"""One header everywhere: logo, search (studio/quickjump.py's own button), language and Menu, then Map, Guides, Tracker, News.
On computers all of it is one line. The menu is a popover: it opens without script, and where a browser doesn't know
popovers the same button is a link that shows the same menu (:target). The first link of a page is "Skip to content".

Also here because they belong to the frame of a page: emoji that only decorate a heading give way to our line icons (the
emoji stays in the text, hidden), and the links in the footer are a list with 44 px each. Styles: site/assets/skin/menu.css.
Everything works without a script; js/vr-app.js (studio/siteapp.py) adds two things: the menu closes when the keyboard leaves
it, and a page that comes back with the Back button comes back with its menu closed."""
import re

from studio import quickjump

from . import icons, kind, picture

W = {
    "en": {"skip": "Skip to content", "nav": "Main pages", "menu": "Menu", "close": "Close", "code": "es", "other": ("ES", "Español"), "home": "/", "away": "/es/",
           "tabs": [("map", "/guides/gta-6-map-leonida-places/", "Map"), ("guides", "/guides/", "Guides"), ("track", "/progress/", "Tracker"),
                    ("news", "/guides/gta-6-launch-live/", "News")],
           "tiles": [("/guides/gta-6-map-leonida-places/", "map-places", "Map"), ("/night/", "ghost-ship", "Leonida After Dark"),
                     ("/guides/gta-6-cheats/", "cheats", "Cheat codes"), ("/progress/", "trophies", "Tracker")],
           "list": [("/guides/", "book", "Guides"), ("/guides/gta-6-launch-live/", "news", "News"), ("/answers/", "help", "Quick answers"),
                    ("/help/", "wrench", "Console and PC help"), ("/guides/gta-6-gift-guide/", "gift", "Gifts"), ("/gear/", "gear", "Gear"),
                    ("/guides/gta-6-deals/", "tag", "Deals"), ("https://www.youtube.com/@vicereplaytv-q8s", "play", "YouTube")]},
    "es": {"skip": "Saltar al contenido", "nav": "Páginas principales", "menu": "Menú", "close": "Cerrar", "code": "en", "other": ("EN", "English"), "home": "/es/", "away": "/",
           "tabs": [("map", "/es/guias/mapa-gta-6/", "Mapa"), ("guides", "/es/guias/", "Guías"), ("track", "/es/progreso/", "Progreso"),
                    ("news", "/es/guias/gta-6-lanzamiento-en-vivo/", "Noticias")],
           "tiles": [("/es/guias/mapa-gta-6/", "map-places", "Mapa"), ("/es/noche/", "ghost-ship", "Leonida de noche"),
                     ("/es/guias/trucos-gta-6/", "cheats", "Trucos"), ("/es/progreso/", "trophies", "Progreso")],
           "list": [("/es/guias/", "book", "Guías"), ("/es/guias/gta-6-lanzamiento-en-vivo/", "news", "Noticias"), ("/es/respuestas/", "help", "Respuestas rápidas"),
                    ("/es/ayuda/", "wrench", "Ayuda de consola y PC"), ("/es/guias/regalos-gta-6/", "gift", "Regalos"), ("/es/equipo/", "gear", "Equipo"), ("/es/guias/ofertas-gta-6/", "tag", "Ofertas"),
                    ("https://www.youtube.com/@vicereplayes", "play", "YouTube")]},
}
WIDE = ("gift", "gear")   # these two also stand in the line of a computer screen
OLD = re.compile(r'(?s)<nav><a class="brand" href="[^"]*">.*?</a>.*?</nav>\n?')
GEAR = re.compile(r'(?s)<a class="brand" href="/"[^>]*>.*?</a>(?:<!--JUMP-->.*?<!--/JUMP-->)?\s*<nav aria-label="Menu".*?</nav>\s*')
HOME = (re.compile(r'<div class="brand">VICE <b>REPLAY</b></div>'), re.compile(r'(?s)<nav class="hmenu".*?</nav>'))
SPANISH_404 = re.compile(r'(?s)<nav class="nf-nav".*?</nav>')
FOOT = re.compile(r'(?s)<footer([^>]*)>(.*?<a href="mailto:[^>]*>[^<]*</a>)((?: · <a [^>]*>[^<]*</a>)+)<br>(.*?)</footer>')
EMOJI = re.compile(r'<(h[23])((?: [^>]*)?)>([\U0001F300-\U0001FAFF☀-➿⬀-⯿]️?) ')
ICON = {"🎮": "gear", "🎯": "target", "🎁": "gift", "🗺": "map", "✅": "check", "🔴": "news", "📚": "book", "🎧": "headset", "🌴": "star", "📦": "box",
        "🏷": "tag", "💾": "storage", "🛒": "bag", "🛠": "wrench", "▶": "play", "🔥": "star", "📰": "news", "💰": "money", "📍": "map"}


def icon_of(emoji):
    return ICON.get(emoji.replace("️", ""))


def current(rel):
    """The tab a page belongs to, or ""."""
    if re.search(r"gta-6-launch-live/|gta-6-lanzamiento-en-vivo/", rel):
        return "news"
    if kind(rel) == "map" or re.match(r"(map|es/mapa)/", rel):
        return "map"
    return {"list": "guides", "guide": "guides", "progress": "track"}.get(kind(rel), "")


def has_gifts(ctx, doc):
    """The builder takes the gift guide out of the menu after the season: its own old menus say whether it is in. Read once,
    before the first page is dressed."""
    if not hasattr(ctx, "gifts"):
        ctx.gifts = any(g in m.group(0) for d in (doc, ctx.page("about/index.html")) for m in OLD.finditer(d) for g in ("gta-6-gift-guide", "regalos-gta-6"))
    return ctx.gifts


def there(href, ctx):
    return href.startswith("http") or bool(ctx.page(href.strip("/") + "/index.html" if href.strip("/") else "index.html"))


def header(lang, rel, twin, ctx, gifts, both=False, tube=""):
    w, on, here = W[lang], current(rel), "/" + re.sub(r"index\.html$", "", rel)
    mark, mid = (f' {lang}" lang="{lang}', f"more-{lang}") if both else ("", "more")   # both: two headers in one file
    menu = [x for x in w["list"] if (x[1] != "gift" or gifts) and there(x[0], ctx)
            and not (x[1] == "wrench" and kind(rel) == "home")]   # GTA 6 stays the home page's only subject (tests/test_site_help.py)
    menu = [(tube if tube and x[1] == "play" else x[0], *x[1:]) for x in menu]   # the page's own address of the channel, subscribe question included
    blank = lambda h: ' target="_blank" rel="noopener"' if h.startswith("http") else ""
    exact = any(i in WIDE and h == here for h, i, _ in menu)   # Gifts or Gear says where you are: Guides then only carries the mark while they aren't in the row
    now = lambda h, k="": ' aria-current="page"' if h == here else (' class="in"' if exact else ' aria-current="true"') if k and k == on else ""
    tabs = "".join(f'<a href="{h}"{now(h, k)}>{t}</a>' for k, h, t in w["tabs"])
    tabs += "".join(f'<a class="x" href="{h}"{now(h)}>{t}</a>' for h, i, t in menu if i in WIDE)
    tiles = "".join(f'<a class="mt" href="{h}"><picture><source type="image/avif" srcset="/img/g/{p}-480.avif"><img src="/img/g/{p}-480.webp" width="480" height="252" '
                    f'alt="" loading="lazy"></picture>{t}</a>' for h, p, t in w["tiles"] if there(h, ctx))
    rows = "".join(f'<li><a href="{h}"{now(h)}{blank(h)}>{icons.svg(i)}{t}</a></li>' for h, i, t in menu)
    rows += f'<li><a href="{twin}" hreflang="{w["code"]}" lang="{w["code"]}">{icons.svg("globe")}{w["other"][1]}</a></li>'
    logo = 'VICE <b>REPLAY</b>'
    return (f'<header class="top{mark}"><a class="skip" href="#content">{w["skip"]}</a><a class="brand" href="{w["home"]}">{logo}</a>'
            f'<nav class="tabs" aria-label="{w["nav"]}">{tabs}</nav>'
            f'<div class="tools">{quickjump.link(lang).replace("<svg ", '<svg width="22" height="22" fill="none" stroke="currentColor" ', 1)}<a href="{twin}" hreflang="{w["code"]}" lang="{w["code"]}" aria-label="{w["other"][0]}, {w["other"][1]}">{w["other"][0]}</a>'
            f'<button type="button" class="po" popovertarget="{mid}">{icons.svg("menu")}{w["menu"]}</button>'
            f'<a class="nopo" href="#{mid}">{icons.svg("menu")}{w["menu"]}</a></div>'
            f'<div id="{mid}" class="sheet" popover><div class="mh"><span class="brand">{logo}</span>'
            f'<button type="button" class="po" popovertarget="{mid}" popovertargetaction="hide" autofocus>{icons.svg("x")}{w["close"]}</button>'
            f'<a class="nopo" href="#top">{icons.svg("x")}{w["close"]}</a></div>'
            f'<nav aria-label="{w["menu"]}"><div class="mts">{tiles}</div><ul class="ml">{rows}</ul></nav></div></header>\n')


def headings(doc):
    def one(m):
        name = icon_of(m[3])
        if not name:
            return m.group(0)
        attrs = re.sub(r' class="([^"]*)"', r' class="\1 hi"', m[2]) if ' class="' in m[2] else m[2] + ' class="hi"'
        return f'<{m[1]}{attrs}>{icons.svg(name)}<span class="em" aria-hidden="true">{m[3]} </span>'
    return EMOJI.sub(one, doc)


def footer(doc):
    """The footer's row of links as a list: two tidy columns on phones, one row with dots on computers. The words stay."""
    def one(m):
        links = "".join(f"<li>{a}</li>" for a in re.findall(r"<a [^>]*>[^<]*</a>", m[3]))
        return f'<footer{m[1]}><p class="fm">{m[2]}</p><ul class="fl">{links}</ul><p>{m[4]}</p></footer>'
    return FOOT.sub(one, doc)


def apply(doc, rel, lang, ctx):
    w, gifts = W[lang], has_gifts(ctx, doc)
    if rel == "404.html":   # one file for every wrong address, in both languages: its script sets <html lang>, the styles show one header
        head = header("en", rel, "/es/", ctx, gifts, True) + header("es", rel, "/", ctx, gifts, True)
        doc = SPANISH_404.sub("", doc)
    else:
        twin = re.search(rf'<link rel="alternate" hreflang="{w["code"]}" href="https://vicereplay\.com([^"]*)">', doc)
        tube = re.search(r'href="(https://www\.youtube\.com/@[^"]*)"', "".join(m[0] for rx in (OLD, GEAR, HOME[1]) for m in rx.finditer(doc)))
        head = header(lang, rel, twin[1] if twin else w["away"], ctx, gifts, tube=tube[1] if tube else "")
    new, n = OLD.subn("", doc, count=1)
    if not n:
        new, n = GEAR.subn("", doc, count=1)
    if rel == "index.html":
        new = HOME[1].sub("", HOME[0].sub("", new, count=1), count=1)
    elif not n:
        raise ValueError(f"{rel}: its old menu wasn't found (studio/skin/menu.py)")
    new, a = re.subn(r"(<body[^>]*>\n?)", lambda m: m[1] + head, new, count=1)
    new, b = re.subn(r"<main(?![^>]* id=)", '<main id="content" tabindex="-1"', new, count=1)
    if (a, b) != (1, 1):
        raise ValueError(f"{rel}: no <body> or <main> for the header")
    return footer(headings(new))
