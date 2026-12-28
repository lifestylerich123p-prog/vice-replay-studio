"""The pages that are neither a guide, a list, the home page, the map nor the progress page: map categories, quick answers,
console and PC help, night clock, about and legal pages, /links/ and the wrong-address page. Also the news page and the cheat
finder, whose tools and entries take the shared surfaces and buttons (their top belongs to the part "guidetop").

/gear/ and /es/equipo/ keep their body as it is. Words, links and their addresses stay; what moves is only how they stand.
Styles: site/assets/skin/rest.css. No scripts."""
import re

from . import icons, picture
from .menu import icon_of

CATS = {"places": ("map-places", "places"), "lugares": ("map-places", "places"), "wildlife": ("map-wild", "wild"), "fauna": ("map-wild", "wild"),
        "vehicles": ("map-cars", "cars"), "vehiculos": ("map-cars", "cars"), "mod-shops": ("map-mods", "mods"), "talleres-de-tuneo": ("map-mods", "mods"),
        "easter-eggs": ("easter-eggs", "eggs")}   # page -> its drawing and its pin colour on the map
HELP = {"help": "survival", "ayuda": "survival", "ps5-fixes": "controls-moves", "arreglos-ps5": "controls-moves", "ps5-controller": "controls-moves",
        "control-ps5": "controls-moves", "ps5-settings": "settings", "ajustes-ps5": "settings", "pc-gaming": "pc", "pc-games": "storage", "juegos-pc": "storage",
        "mods-safety": "checklist", "mods-seguros": "checklist"}
GROUPS = (("cat", r"(?:map|es/mapa)/[a-z-]+/"), ("ask", r"(?:answers|es/respuestas)/"), ("help", r"(?:help|es/ayuda)/"), ("nc", r"(?:night|es/noche)/"),
          ("text", r"(?:about|contact|privacy|terms|es/acerca|es/contacto|es/privacidad)/"), ("links", r"links/"), ("lost", r"404\.html"),
          ("news", r"(?:guides/gta-6-launch-live|es/guias/gta-6-lanzamiento-en-vivo)/"), ("codes", r"(?:guides/gta-6-cheats|es/guias/trucos-gta-6)/"))
MAIN = re.compile(r"(?s)(<main[^>]*>)(.*)(</main>)")
SMALL = "(min-width:900px) 440px, 112px"
TOPICS = {"en": "Topics", "es": "Temas"}
DRAWN = {"en": "Illustration", "es": "Ilustración"}
LINKS = {"night": "moon", "noche": "moon", "@vicereplaytv-q8s?sub_confirmation=1": "play", "@vicereplay00": "play", "vice.replaytv": "play",
         "gta-6-cheats": "gear", "guides": "book", "contact": "help"}   # /links/: rows whose words have no emoji in front


def group(rel):
    return next((g for g, rx in GROUPS if re.match(rx + ("index" if not rx.endswith("html") else ""), rel) or g == "help" and re.match(rx, rel)), "")


def add_class(doc, cls):
    return re.sub(r'<body(?: class="([^"]*)")?', lambda m: f'<body class="{(m[1] + " ") if m[1] else ""}{cls}"', doc, count=1)


def swap(rx, new, text, rel, what, count=1):
    """One replacement that has to happen, or the build stops with the page's name."""
    text, n = re.subn(rx, new, text, count=count, flags=re.S)
    if not n:
        raise ValueError(f"{rel}: {what} wasn't found (studio/skin/rest.py)")
    return text


def head(art, inside, lang, sizes=SMALL, cls="", label=""):
    """Heading, first paragraph, date: the same order as on a guide."""
    inside = re.sub(r'(?s)(<p class="meta">(?:(?!</p>).)*</p>)(<p class="lede">.*?</p>)', r"\2\1", inside, count=1)
    if label:   # the wide picture of a map category: its label stands below
        return f'<div class="hh{cls}">{picture(art, sizes, eager=True, cls="hp")}<small class="dib">{label}</small>{inside}</div>'
    return f'<div class="hh{cls}"><figure class="hp">{picture(art, sizes, eager=True)}<figcaption>{DRAWN[lang]}</figcaption></figure>{inside}</div>'


# ---------------------------------------------------------------- one function per group, body = what is inside <main>
def cat(body, rel, lang, ctx):
    art, _ = CATS[rel.split("/")[-2]]
    body = swap(r"(<h1>.*?)(<h2>)", lambda m: head(art, m[1], lang, "(min-width:900px) 520px, 100vw", " big", DRAWN[lang]) + m[2], body, rel, "the heading")

    def spot(m):
        rest = re.sub(r"<a ([^>]*)>(📍|▶) ", lambda a: f'<a {a[1]}>{icons.svg(icon_of(a[2]))}<span class="em" aria-hidden="true">{a[2]} </span>', m[4])
        rest = re.sub(r"(?s)<br>(<a (?:(?!<br>).)*?</a>)(?=\s*(?:<small class=\"vrcat-src|$))", lambda a: '<span class="act">' + a[1].replace("</a> · <a", '</a><span class="em"> · </span><a') + "</span>", rest)
        return f'<li{m[1]}><span class="mpin">{m[2]}<span class="em">.</span></span><div><b>{m[3]}</b>{rest}</div></li>'
    lists = lambda m: re.sub(r"(?s)<li([^>]*)><b>(\d+)\. (.*?)</b>(.*?)</li>", spot, m[0])
    body = swap(r'<ul class="list vrcat-list">.*?</ul>', lists, body, rel, "the list of spots", 0)
    return re.sub(r"<li><a ([^>]*)>▶ ", lambda a: f'<li><a {a[1]}>{icons.svg("play")}<span class="em" aria-hidden="true">▶ </span>', body)


def ask(body, rel, lang, ctx):
    chips = "".join(f'<a href="#t-{k}">{t} <span>{len(re.findall("<article ", part))}</span></a>'
                    for k, t, part in re.findall(r'(?s)<section data-topic="([a-z-]+)"><h2>(.*?)</h2>(.*?)</section>', body))
    body = swap(r"(<h1>.*?</p>)(<form )", lambda m: head("faq", m[1], lang) + m[2], body, rel, "the heading")
    body = swap(r'(<p id="vr-ask-count".*?</p>)', lambda m: f'{m[1]}<nav class="chips" aria-label="{TOPICS[lang]}">{chips}</nav>', body, rel, "the number of answers")
    return swap(r'<section data-topic="([a-z-]+)">', r'<section data-topic="\1" id="t-\1">', body, rel, "the topics", 0)


def help_(body, rel, lang, ctx):
    slug = rel.split("/")[-2]
    if slug not in HELP:
        ctx.note("rest", f"{rel} has no drawing: add one to HELP in studio/skin/rest.py")
    body = swap(r'(<h1>.*?)<img class="lead"[^>]*>', lambda m: head(HELP.get(slug, "survival"), m[1], lang), body, rel, "the heading and its picture")
    if slug in ("help", "ayuda"):
        group_ = r'<h2 id="[a-z0-9-]+">(?:(?!<h2).)*?</div>(?=<h2|<div class="note")'
        return swap(rf"((?:{group_})+)", lambda m: '<div class="hgs">' + re.sub(rf"(?s)({group_}|<h2.*?</div>$)", r'<section class="hg">\1</section>', m[1]) + "</div>", body, rel, "the groups")
    toc = re.search(r'(?s)<nav class="toc" aria-label="([^"]*)"><b>(.*?)</b>(.*?)</nav>', body)
    if not toc:
        raise ValueError(f"{rel}: no contents list (studio/skin/rest.py)")
    links = re.sub(r"(<a [^>]*>.*?</a>)", r"<li>\1</li>", toc[3])
    new = (f'<div class="hb"><details class="toc2"><summary>{toc[2]} <span>{links.count("<li>")}</span></summary><nav aria-label="{toc[1]}"><ul>{links}</ul></nav></details>'
           f'<div class="hc">')
    before, after = body[:toc.start()], body[toc.end():].rstrip()
    if not after.endswith("</div>"):
        raise ValueError(f"{rel}: the page ends another way than studio/skin/rest.py knows")
    return before + new + after[:-6] + "</div></div></div>"


def text(body, rel, lang, ctx):
    """Heading on the left, its text on the right (computers); phones as before."""
    first, *rest = re.split(r"(?=<h2[ >])", body)
    if any(p.count("<div") != p.count("</div>") for p in rest):
        raise ValueError(f"{rel}: a heading inside a box, studio/skin/rest.py can't split this page")
    return first + "".join(re.sub(r"(?s)^(<h2.*?</h2>)(.*)$", r'<section class="tx">\1<div>\2</div></section>', p) for p in rest)


def items(body):
    """Emoji in front of a button's words become line icons."""
    def one(m):
        name = icon_of(m[2])
        return f'{m[1]}{icons.svg(name)}<span class="em" aria-hidden="true">{m[2]} </span><span class="it">{m[3]}</span>' if name else m[0]
    return re.sub(r'(<a class="item[^>]*>)([\U0001F300-\U0001FAFF☀-➿▶️]+) ([^<]*)', one, body)


def links(body, rel, lang, ctx):
    def one(m):
        name = LINKS.get(m[2].rstrip("/").split("/")[-1])
        return f'{m[1]}{icons.svg(name)}<span class="it">{m[3]}</span>' if name else m[0]
    return re.sub(r'(<a class="item[^>]*?href="([^"]+)"[^>]*>)([^<\s][^<]*)(?=<)', one, items(body))


def lost(body, rel, lang, ctx):
    def one(m):
        slug = m[1].strip("/").split("/")[-1]
        art = (ctx.art(slug) or {}).get("art")
        if not art or re.match(r"\W", m[2]):
            return m[0]
        pic = f'<picture><source type="image/avif" srcset="/img/g/{art}-sq.avif"><img src="/img/g/{art}-sq.webp" width="240" height="240" alt="" loading="lazy"></picture>'
        return f'<a class="item pic1" href="{m[1]}">{pic}<b class="it">{m[2]}</b>'
    body = re.sub(r'<a class="item" href="(/(?:guides|es/guias)/[^"]+)">([^<]*)', one, body)
    motel = ('<picture class="motel"><source media="(min-width:900px)" type="image/avif" srcset="/img/g/motel-1600.avif"><source type="image/avif" srcset="/img/g/motel-960.avif">'
             '<img src="/img/g/motel-960.webp" srcset="/img/g/motel-960.webp 960w, /img/g/motel-1600.webp 1600w" sizes="100vw" width="1600" height="560" alt="" fetchpriority="high"></picture>'
             f'<small class="dib en">{DRAWN["en"]}</small><small class="dib es" lang="es">{DRAWN["es"]}</small>')
    return motel + items(body)


def nc(body, rel, lang, ctx):
    return body


def news(body, rel, lang, ctx):
    return body


codes = news


def apply(doc, rel, lang, ctx):
    g = group(rel)
    if not g:
        return doc
    m = MAIN.search(doc)
    if not m:
        raise ValueError(f"{rel}: no <main> (studio/skin/rest.py)")
    body = (help_ if g == "help" else globals()[g])(m[2], rel, lang, ctx)
    extra = f" cat-{CATS[rel.split('/')[-2]][1]}" if g == "cat" else ""
    doc = doc[:m.start()] + m[1] + body + m[3] + doc[m.end():]
    return add_class(doc, f"r-{g}{extra}" if g in ("news", "codes") else f"sk-r sk-wide r-{g}{extra}")
