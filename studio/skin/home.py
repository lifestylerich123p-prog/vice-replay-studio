"""The home pages in both languages: night coast, search, three picture links, tonight in Leonida, latest guides and news.

Every block of today's page is taken as it stands and put in its new place; only the hours of "Leonida After Dark" are
added, word for word from site/night.json. Needs the part "cards" (skin.NEEDS). Styles: site/assets/skin/home.css. Rules: docs/SKIN.md.

For the part "menu", which runs later: the old menu stays in one piece (English <nav class="hmenu">, the logo is
<div class="brand"> in <div class="hero">; Spanish <nav> before <main>). A header put above works without a change here:
the picture lies behind the first 600 px of the page, whatever stands there."""
import html
import json
import re

from . import ART, ROOT, icons, picture

NIGHT = ROOT / "site" / "night.json"
TILES = {"en": ("map-places", "trophies", "field-guide"), "es": ("map-places", "trophies", "faq")}
PICTURE_SIZES = "(min-width:1240px) 380px, (min-width:720px) 31vw, 88px"
CHAPTER = {"en": "chapter", "es": "capítulo"}
NOTE = {"en": re.compile(r"(.+?),? (says \w+|fits every guide|depending on the guide)$"),
        "es": re.compile(r"(.+?),? (según .+|coincide con todas las guías)$")}
EMOJI = re.compile(r"^((?:[^\w\s¿¡&<\"']|\ufe0f)+ )")


def cut(doc, pattern, rel, what):
    """(the block, the page without it). The build stops when the page has another shape than this part knows."""
    m = re.search(pattern, doc, re.S)
    if not m:
        raise ValueError(f"{rel}: no {what} where studio/skin/home.py expects it")
    return m.group(0), doc[:m.start()] + doc[m.end():]


def quiet(text):
    """The same words; an emoji in front stays in the page but steps out of sight."""
    return EMOJI.sub(r'<span class="em">\1</span>', text, count=1)


def coast():
    """Our night coast: a tall drawing on phones, a wide one above. The one high-priority picture of the page."""
    s = lambda name, sizes, e: ", ".join(f"{ART}{name}-{w}.{e} {w}w" for w in sizes)
    tall, wide = ("home-tall", (480, 800)), ("home-wide", (1200, 1600))
    phone = '<source media="(max-width:719px)" type="image/{0}" srcset="{1}" sizes="100vw">'
    return ('<picture class="coast">' + "".join(phone.format(e, s(*tall, e)) for e in ("avif", "webp"))
            + f'<source type="image/avif" srcset="{s(*wide, "avif")}" sizes="100vw"><img src="{ART}home-wide-1200.webp" '
            f'srcset="{s(*wide, "webp")}" sizes="100vw" width="1600" height="720" alt="" fetchpriority="high"></picture>')


def tile(href, name, text, art, cls=""):
    small = f'<picture><source media="(max-width:719px)" type="image/avif" srcset="{ART}{art}-sq.avif">'
    return (f'<a class="{cls}ht" href="{href}"><span class="cp">{picture(art, PICTURE_SIZES).replace("<picture>", small)}</span>'
            f'<span class="ct"><b>{quiet(name)}</b><small>{text}</small></span></a>')


def hours(text, lang):
    """("1 to 4 AM", "fits every guide"): what goes on the plate and what stands beside it. Together the words of night.json."""
    m = NOTE[lang].match(text)
    if m:
        return m[1], m[2]
    m = re.match(r"([^:\d]+): (.+)$", text)
    return (m[2], m[1]) if m else (text, "")


def glass(find):
    """The search box with our magnifier in front."""
    return find.replace('role="search">', 'role="search">' + icons.svg("search"), 1)


def gifts(xmas):
    return re.sub(r"<b>([^<]+)", lambda m: "<b>" + quiet(m[1]), xmas, count=1)


def tonight(lang):
    out = []
    for s in json.loads(NIGHT.read_text(encoding="utf-8"))["secrets"]:
        w, e = s[lang], lambda t: html.escape(t, quote=False)
        plate, note = hours(w["hours"], lang)
        more = "; ".join(x for x in (note, f'{CHAPTER[lang]} {s["ch"]}' if s["ch"] else "") if x)
        href = w["guide"] or w["map"] or {"en": "/night/", "es": "/es/noche/"}[lang]
        out.append(f'<li><a href="{href}"><span class="pl">{e(plate)}</span><b>{e(w["t"])}</b><small>{e(w["at"])}'
                   + (f'<span>{e(more[:1].upper() + more[1:])}</span>' if more else "") + "</small></a></li>")
    return f'<ul class="hrs">{"".join(out)}</ul>'


def band(night, lang, anchor):
    card = re.search(r'(?s)<div class="cards g one"[^>]*>(.*?</a></div>)', night)
    if not card:
        raise ValueError(f"home, {lang}: the night card has another shape than studio/skin/home.py knows")
    card = '<div class="cards g one">' + card[1]
    return f'<!--NIGHTLINK--><section class="hnight" id="{anchor}">{card}{tonight(lang)}</section><!--/NIGHTLINK-->'


def other_map(cards):
    """The map picture stands at the top of the page already: its card further down gets our second map drawing."""
    return cards.replace(f"{ART}map-places-", f"{ART}map-size-")


def english(doc, rel):
    take = lambda pattern, what: cut(doc, pattern, rel, what)
    _, doc = take(r'<div class="hero">.*?<div class="brand">.*?</div></div>\s*', "logo picture")
    h1, doc = take(r"<h1>.*?</h1>\s*", "heading")
    find, doc = take(r'<div class="vs" role="search">.*?</ul></div>\s*', "search")
    act, doc = take(r'<div class="hrow"><nav class="hact"[^>]*>.*?</nav>', "three main links")
    menu, doc = take(r'<nav class="hmenu"[^>]*>.*?</nav></div>\s*', "menu")
    lede, doc = take(r'<p class="lede">.*?</p>', "first paragraph")
    night, doc = take(r"<!--NIGHTLINK-->.*?<!--/NIGHTLINK-->\s*", "night card") if "<!--NIGHTLINK-->" in doc else ("", doc)
    latest, doc = take(r'<section class="group" id="latest">.*?</section>', "latest news")
    xmas, doc = take(r"<!--XMAS-->.*?<!--/XMAS-->\s*", "gift line") if "<!--XMAS-->" in doc else ("", doc)
    group = lambda title: rf'<section class="group"[^>]*><h2>{title}</h2>.*?</section>\s*'
    watch, doc = take(group("Watch"), "Watch")
    guides, doc = take(group("GTA 6 guides"), "guides list")
    deals, doc = take(group("[^<]*Amazon"), "Amazon picks")
    gear, doc = take(group("Gear"), "Gear")
    links = re.findall(r'<a class="(hbtn(?: hbtn-1)?)" href="([^"]+)">([^<]*)<small>(.*?)</small></a>', act)
    if len(links) != 3:
        raise ValueError(f"{rel}: {len(links)} main links instead of 3")
    tiles = "".join(tile(h, t, s, a, c + " ") for (c, h, t, s), a in zip(links, TILES["en"]))
    deals, gear = (re.sub(r'(<h2>|<a class="item[^>]*>|<p>)([^<]+)', lambda m: m[1] + quiet(m[2]), x) for x in (deals, gear))
    if night:
        night = band(night, "en", "night")
    watch = watch.replace('class="group"', 'class="group hwatch"', 1)
    top = (f'<div class="hero">{coast()}<div class="brand">VICE <b>REPLAY</b></div></div>\n  {menu.replace("</nav></div>", "</nav>")}{h1}{glass(find)}'
           f'<p class="gap"><span class="ill">Illustration</span></p><nav class="hact" aria-label="Start here">{tiles}</nav>\n  {lede}'
           f'{other_map(latest)}{night}<div class="two">{guides}<div>{deals}{gear}{gifts(xmas)}</div></div>{watch}')
    return doc.replace('<main class="wrap">', '<main class="wrap">\n  ' + top, 1)


def spanish(doc, rel):
    take = lambda pattern, what: cut(doc, pattern, rel, what)
    banner, doc = take(r'<div class="banner">.*?</h1></div>', "picture with the heading")
    lede, doc = take(r'<p class="lede">.*?</p>', "first paragraph")
    xmas, doc = take(r"<!--XMAS-->.*?<!--/XMAS-->", "gift line") if "<!--XMAS-->" in doc else ("", doc)
    find, doc = take(r'<div class="vs" role="search">.*?</ul></div>', "search")
    start, doc = take(r'<div class="box"><h3>Empieza aquí</h3><ul class="list"[^>]*>.*?</ul></div>', "list of first links")
    night, doc = take(r"<!--NIGHTLINK-->.*?<!--/NIGHTLINK-->", "night card") if "<!--NIGHTLINK-->" in doc else ("", doc)
    best, doc = take(r'<h2 class="cat">Lo más buscado</h2>.*?</div>\s*<p><a href="/es/guias/">.*?</a></p>', "most searched guides")
    items = re.findall(r'<li><a href="([^"]+)">([^<]*)</a>: (.*?)</li>', start)
    if len(items) != 5:
        raise ValueError(f"{rel}: {len(items)} first links instead of 5")
    up = lambda s: s[:1].upper() + s[1:]
    tiles = "".join(tile(h, t, up(s), a, "hbtn " if i else "hbtn hbtn-1 ")
                    for i, ((h, t, s), a) in enumerate(zip((items[0], items[1], items[4]), TILES["es"])))
    rest = "".join(f'<li><a href="{h}">{t}</a>: {s}</li>' for h, t, s in (items[2], items[3]))
    if night:
        night = band(night, "es", "noche")
    best = best.replace('<p><a href="/es/guias/">', '<p><a class="b2" href="/es/guias/">')
    top = (f'<div class="hero">{coast()}</div>{re.search("(?s)<h1>.*?</h1>", banner)[0]}{glass(find)}<p class="gap"><span class="ill">Ilustración</span></p>'
           f'<h3 class="hst">Empieza aquí</h3><div class="hact">{tiles}</div><ul class="hmore">{rest}</ul>{gifts(xmas)}{lede}{other_map(best)}{night}')
    return doc.replace("<main>", "<main>\n" + top, 1)


def apply(doc, rel, lang, ctx):
    if rel not in ("index.html", "es/index.html"):
        return doc
    if 'class="coast"' in doc:
        return doc
    doc = english(doc, rel) if lang == "en" else spanish(doc, rel)
    return doc.replace("<body>", '<body class="sk-wide">', 1)
