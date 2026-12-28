"""Guide cards everywhere: the guides lists, both home pages, related guides and /links/. The lettered pictures give way to our
own drawings (studio/siteart, site/pictures.json); phones get rows with a small picture, computers a grid with a lead card.
A card keeps its link, its title and its description word for word. Styles: site/assets/skin/cards.css."""
import html
import re

from . import icons, picture

WRAP = re.compile(r'(?s)<div class="cards"([^>]*)>\s*((?:<a class="card pic[^"]*" href="[^"]*">(?:(?!</a>).)*</a>\s*)+)</div>')
CARD = re.compile(r'(?s)<a class="card pic( hot)?" href="([^"]*)">\s*(<img [^>]*>)<span><b>(.*?)</b><small>(.*?)</small></span></a>')
HEAD = re.compile(r'<h2 class="cat">(\W+ )?([^<]*)</h2>(?=<div class="cards")')
TOPICS = {"🗺️": ("map", "map"), "🎮": ("tips", "gear"), "💰": ("money", "money"), "📰": ("news", "news"),
          "⚙️": ("tech", "screen"), "📖": ("game", "book"), "🗄️": ("archive", "archive")}
CHIPS = {"en": "Topics", "es": "Temas"}
PHONE_LEAD, LEAD, GRID = "(min-width:1180px) 580px, (min-width:900px) 680px, 100vw", "(min-width:1180px) 580px, (min-width:900px) 680px, (min-width:720px) 56vw, 88px", ""
SEARCH = re.compile(r'(?s)<div class="search">.*?</div><ul id="vs-out".*?</ul><p id="qe".*?</p>')   # the box, its results and its "nothing here"


def slug(href):
    return href.split("#")[0].split("?")[0].strip("/").split("/")[-1]


def title(text):
    """The same words; a leading "GTA 6" and an emoji step back so the words that differ come forward."""
    m = re.match(r"([^\w¿¡&]+ )?(GTA 6 )?(.*)", text, re.S)
    return ((f'<span class="em">{m[1]}</span>' if m[1] else "") + (f'<span class="g6">{m[2]}</span>' if m[2] and len(m[3]) > 6 else m[2] or "")) + m[3]


def card(href, name, desc, img, ctx, lead="", wide=""):
    s = slug(href)
    a = ctx.art(s) or {}
    if "art" in a:
        pic = picture(a["art"], {"phone": PHONE_LEAD, "wide": LEAD}.get(lead, GRID))
    elif "tile" in a:
        t = a["tile"]
        pic = f'<span class="tile{" long" if len(t.get("text", "")) > 4 else ""}">{t["text"] if "text" in t else icons.svg(t["icon"])}</span>'
    else:   # a page with a drawing of its own (the night clock), or a guide nobody gave one yet
        if re.match(r"/(?:guides|es/guias)/", href):
            ctx.note("cards", f"{href} has no drawing or tile: add it to site/pictures.json")
        pic = re.sub(r' alt="[^"]*"', ' alt=""', img)
    fact = ctx.fact(s)
    cls = " ".join(x for x in ("card c", lead and "top1", lead == "phone" and "first", wide) if x)
    return (f'<a class="{cls}" href="{href}"><span class="cp">{pic}</span><span class="ct"><b>{title(name)}</b>'
            + (f'<i class="fact">{html.escape(fact, quote=False)}</i>' if fact else "") + f"<small>{desc}</small></span></a>")


def shape(n, lead):
    """Which of n cards lie across 2 or 4 columns so that the last row of a 4-column grid is full."""
    if n < 6:
        return {}
    left = (n - 5) % 4 if lead else n % 4
    return {1: {n - 1: "w4"}, 2: {n - 2: "w2", n - 1: "w2"}, 3: {n - 1: "w2"}, 0: {}}[left]


def grid(cards, ctx, lead="", attrs=""):
    """cards: [(href, title, description, img tag)] as they stand in the page. lead: "phone" (big on every screen),
    "wide" (big from 720 px) or ""."""
    if lead and "art" not in (ctx.art(slug(cards[0][0])) or {}):   # a letterboard tile is never the big picture
        lead = ""
    wide = shape(len(cards), lead)
    out = "".join(card(*c, ctx, lead if i == 0 else "", wide.get(i, "")) for i, c in enumerate(cards))
    return f'<div class="cards g{" one" if len(cards) == 1 else ""}{"" if lead or len(cards) != 5 else " g5"}"{attrs}>{out}</div>'


def lists(doc, lang):
    """Topic headings get an address and their icon; a row of plain links to them stands above the first one."""
    chips = []

    def head(m):
        key, icon = TOPICS.get((m[1] or "").strip(), (None, None))
        if not key:
            return m.group(0)
        n = len(CARD.findall(doc, m.end(), doc.index("</div>", m.end())))
        chips.append(f'<a href="#g-{key}">{m[2]} <span>{n}</span></a>')
        return f'<h2 class="cat" id="g-{key}">{icons.svg(icon)}<span class="em">{m[1]}</span>{m[2]}</h2>'
    new = HEAD.sub(head, doc)
    if len(chips) < 3:
        return new
    row = f'<nav class="chips" aria-label="{CHIPS[lang]}">{"".join(chips)}</nav>'
    find = SEARCH.search(new)
    if find and find.start() > new.find("</h1></div>") > 0:   # the guides lists: search and topics first, then what the page is about
        box = find[0].replace('<div class="search">', '<div class="search">' + icons.svg("search"), 1)
        new = new[:find.start()] + new[find.end():]
        return new.replace("</h1></div>", "</h1></div>" + box + row, 1)
    return new.replace('<h2 class="cat" id="g-', row + '<h2 class="cat" id="g-', 1)


def apply(doc, rel, lang, ctx):
    if 'class="card pic' not in doc:
        return doc
    doc = lists(doc, lang)
    count = [0]

    def wrap(m):
        cards = [(c[1], c[3], c[4], c[2]) for c in CARD.findall(m[2])]
        if len(cards) != m[2].count("<a "):
            raise ValueError(f"{rel}: a guide card has another shape than studio/skin/cards.py knows")
        related = '<div class="related">' in doc[:m.start()][-6000:] or rel.startswith("links/")
        count[0] += len(cards) > 4
        archive = doc[:m.start()].rfind('id="g-archive"') > doc[:m.start()].rfind("<div ")
        lead = "" if related or archive or len(cards) < 5 else "phone" if count[0] == 1 else "wide"
        return grid(cards, ctx, lead, m[1])
    doc = WRAP.sub(wrap, doc)

    def alone(m):   # a single card outside a list (the night clock on the progress page)
        return f'<div class="cards g one">{card(m[2], m[4], m[5], m[3], ctx)}</div>'
    return CARD.sub(alone, doc)
