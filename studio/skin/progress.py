"""The progress pages: score plate, a skyline with one window per spot, today's spot and what's next, the Passport, vehicles,
settings in closed sections, all spots by category.

The page's own blocks are moved, never rewritten: every id and class studio/passport.py, site/assets/vr-progress.js and
vr-passport.js work with is still there, and both read and write the same saved entries as before.
site/assets/skin/progress.js only repeats on the page what vr-progress.js has worked out (it reads no saved entry itself).
Styles: site/assets/skin/progress.css. Rules: docs/SKIN.md."""
import html
import json
import re

from . import icons

T = {"en": {"all": "All {n} spots", "city": "One window per spot. It lights up when you find it.", "of": "Skyline of your progress", "close": "Close"},
     "es": {"all": "Los {n} lugares", "city": "Una ventana por lugar. Se enciende cuando lo encuentras.", "of": "La ciudad de tu progreso", "close": "Cerrar"}}
ORDER = ("wild", "eggs", "cars", "mods", "shops")   # the buildings from left to right; a new category stands at the end
COLUMNS = {"wild": 2, "eggs": 3, "cars": 2, "mods": 1, "shops": 3}
FLOORS = 10                                          # a building with more spots than that gets another column of windows
GROUND, STEP_X, STEP_Y = 372, 26, 30


def cut(doc, pattern, rel, what):
    m = re.search(pattern, doc, re.S)
    if not m:
        raise ValueError(f"{rel}: no {what} where studio/skin/progress.py expects it")
    return m.group(0), doc[:m.start()] + doc[m.end():]


def categories(data):
    """[(category, its spots)], in the order of the buildings; categories without spots and places to know are left out."""
    skip = set(data["notrack"])
    cats = [c for c in ORDER if c in data["cats"]] + [c for c in data["cats"] if c not in ORDER]
    spots = {c: [p for p in data["pins"] if p["cat"] == c] for c in cats if c not in skip}
    return [(c, p) for c, p in spots.items() if p]


def roof(cat, x, y, w):
    mid = x + w / 2
    return {"cars": f'<path d="M{x+8} {y}v-12h{w-16}v12M{mid:g} {y-12}v-20"/><circle cx="{mid:g}" cy="{y-34}" r="3" class="on"/>',
            "eggs": f'<path d="M{x+10} {y}c0-40 {w-20}-40 {w-20} 0"/>', "wild": f'<path d="M{x} {y}l{w} -18v18"/>',
            "mods": f'<path d="M{x+6} {y}l{w/2-6:g} -30l{w/2-6:g} 30"/>',
            "shops": f'<path d="M{x-6} {y+4}l8-20h{w-4}l8 20z"/>'}.get(cat, f'<path d="M{x+6} {y}v-10h{w-12}v10"/>')


def skyline(cats, label):
    """One building per category, one window per spot, in the order of the lists. progress.js lights the windows."""
    shape = [(c, max(COLUMNS.get(c, 2), -(-len(p) // FLOORS)), len(p)) for c, p in cats]
    widths = [n * STEP_X + 14 for _, n, _ in shape]
    wide = max(600, sum(widths) + 22 * (len(widths) + 1))
    gap = (wide - sum(widths)) / (len(widths) + 1)
    out, x = [], gap
    for (cat, cols, n), w in zip(shape, widths):
        at, rows = round(x), -(-n // cols)
        y = GROUND - (rows * STEP_Y + 26)
        win = "".join(f'<rect x="{at+12+i%cols*STEP_X}" y="{y+16+i//cols*STEP_Y}" width="16" height="19" rx="1.5"/>' for i in range(n))
        out.append(f'<g class="bg" data-c="{cat}"><g class="roof">{roof(cat, at, y, w)}</g><path class="bd" d="M{at} {GROUND}V{y}h{w}V{GROUND}z"/><g class="wn">{win}</g></g>')
        x += w + gap
    # far houses, stars, street lights on the water: fixed numbers, so a second build gives the same drawing
    far = "".join(f'<path d="M{a} {GROUND}V{GROUND-h}h{b}V{GROUND}z"/>' for a, b, h in
                  ((0, 46, 92), (30, 40, 150), (104, 52, 118), (206, 60, 196), (322, 56, 128), (392, 50, 172), (508, 50, 88), (548, wide - 548, 126)))
    stars = "".join(f'<circle cx="{a}" cy="{b}" r="{r}"/>' for a, b, r in
                    ((14, 62, 1), (38, 24, 1.4), (66, 118, .8), (92, 52, .8), (118, 88, 1.4), (141, 16, 1), (166, 60, .8), (188, 128, 1), (212, 34, 1.4),
                     (236, 84, .8), (258, 12, 1), (356, 30, 1), (378, 92, 1.4), (404, 56, .8), (428, 118, 1), (446, 18, 1.4), (470, 72, .8), (560, 26, 1), (582, 104, 1.4), (592, 58, .8)))
    water = "M40 386h90M170 386h60M262 386h110M410 386h70M90 399h60M280 399h80M440 399h90M300 411h44"
    return (f'<svg class="city" viewBox="0 0 {wide} 420" role="img" aria-label="{html.escape(label)}"><g fill="#fff" opacity=".55">{stars}</g>'
            f'<path fill="#ffe9f6" d="M523 48a26 26 0 1 0 23 34a24 24 0 0 1-23-34z"/><g fill="#1c0f3a">{far}</g>{"".join(out)}'
            f'<path d="M0 {GROUND}H{wide}" stroke="#ff5fae" stroke-width="2"/><path class="wt" d="{water}"/></svg>')


def every_spot(cats, data, lang):
    """The whole list, by category, each name with the number of its pin and its link to the map. Works without script."""
    e, mark, n = html.escape, data["t"]["mark"], sum(len(p) for _, p in cats)
    body = "".join(f'<h3>{e(data["cats"][c], quote=False)}</h3><ul class="keys" data-c="{c}">' + "".join(
        f'<li><a href="{data["map"]}#{p["id"]}"><i class="key">{p["n"]}</i>{e(p["t"], quote=False)}</a>'
        f'<button type="button" class="vrme-mark" data-id="{p["id"]}" aria-pressed="false">{e(mark)}</button></li>' for p in spots) + "</ul>" for c, spots in cats)
    return f'<details class="sec every" id="all-spots"><summary><h2>{T[lang]["all"].format(n=n)}</h2></summary>{body}</details>'


def closed(name, body, cls="", count=""):
    return f'<details class="sec{cls}"><summary><h2>{name}</h2>{count}</summary>{body}</details>'


def heading(text):
    return re.sub(r"^([^\w¿¡]+ )", r'<span class="em">\1</span>', text)


def apply(doc, rel, lang, ctx):
    if rel not in ("progress/index.html", "es/progreso/index.html") or 'class="city"' in doc:
        return doc
    start, end = doc.index("<main>"), doc.index("</main>")
    main = doc[start + 6:end]

    def take(pattern, what):
        nonlocal main
        got, main = cut(main, pattern, rel, what)
        return got

    def inner(tag, text):   # what stands after the heading
        return re.sub(rf"(?s)^<{tag}[^>]*>.*?</{tag}>", "", text, count=1)

    def name(text):
        return re.search(r"(?s)<h[23][^>]*>(.*?)</h[23]>", text)[1]

    data = json.loads(re.search(r'(?s)id="vr-me-data">(.*?)</script>', main)[1])
    cats, t = categories(data), T[lang]
    take(r"\s*<style>#vr-me select.*?</style>", "old styles")   # site/assets/skin/progress.css has them all
    h1, lede = take(r"<h1>.*?</h1>", "heading"), take(r'<p class="lede">.*?</p>', "first paragraph")
    night = take(r"<!--NIGHTLINK-->.*?<!--/NIGHTLINK-->", "night card") if "<!--NIGHTLINK-->" in main else ""
    how = take(r'<div class="vrme-how">.*?</ol><p><a class="vrme-start".*?</a></p><p class="fine">.*?</p></div>', "steps")
    awake = take(r'<p class="vrme-js"><button type="button" id="vrme-awake".*?</p>', "screen switch")
    # its words stand there from the start, invisible, so nothing moves when vr-progress.js shows the button
    awake = awake.replace(" hidden></button>", f' hidden>{html.escape(data["t"]["keepOn"], quote=False)}</button>')
    nojs = take(r"<noscript>.*?</noscript>", "line for browsers without script")
    hold = take(r'<section id="vr-me"><script>.*?</script>', "start of the dashboard")
    chap = take(r'<div class="vrme-js"><label for="vrme-chap">.*?</select><p class="fine">.*?</p>', "chapter filter").replace('<div class="vrme-js">', "", 1)
    score = take(r'<div class="vrme-score">.*?<p id="vrme-locked".*?</p></div>', "score")
    passport = take(r"<!--PASSPORT-->.*?<!--/PASSPORT-->", "Passport") if "<!--PASSPORT-->" in main else ""
    tracker = take(r'<h2 id="vrme-tracker">.*?</table>', "completion table")
    cars = take(r'<h3>(?:(?!</h3>).)*</h3><ul id="vrme-veh".*?</ul><p class="fine">.*?</p>', "vehicles")
    share = take(r'<p><button type="button" id="vrme-share">.*?</p>', "share button")
    today = take(r'<h2>(?:(?!</h2>).)*</h2><div id="vrme-today"></div>', "today's spot")
    nxt = take(r'<h2>(?:(?!</h2>).)*</h2><ul id="vrme-next".*?<button type="button" id="vrme-more" hidden></button>', "next spots")
    bycat = take(r'<h2>(?:(?!</h2>).)*</h2><ul id="vrme-cats".*?</ul>', "category list")
    saved = take(r'<h2>(?:(?!</h2>).)*</h2><ul id="vrme-saved".*?<p id="vrme-saved-empty".*?</p>', "saved spots")
    backup = take(r'<h2>(?:(?!</h2>).)*</h2><p><button type="button" id="vrme-export".*?</p><p class="fine">.*?</p>', "backup")
    msg = take(r'<p id="vrme-msg".*?</p></div>', "message line").replace("</div>", "")
    msg = f'<div class="say">{msg}<button type="button" aria-label="{t["close"]}">\u00d7</button></div>'   # at the top of the window, whatever was pressed
    kept = take(r"<h2>(?:(?!</h2>).)*</h2><p>.*?</p>", "text about saving")
    end_link = take(r'<p><a class="item".*?</a></p></section>', "link to the map").replace("</section>", "")
    left = re.sub(r'(?s)<script type="application/json" id="vr-me-data">.*?</script><script src="/js/vr-progress\.js" defer></script>', "", main).strip()
    if left:
        raise ValueError(f"{rel}: studio/skin/progress.py doesn't know this block: {left[:160]}")

    go = re.search(r'<a class="vrme-start" href="([^"]+)">(.*?)</a>', how)
    how = how.replace(f"<p>{go[0]}</p>", "").replace('<div class="vrme-how">', "").removesuffix("</div>")
    n = sum(len(p) for _, p in cats)
    count = re.search(r'(?s)<span id="vrme-count">.*?</span>', score)[0]
    bar = re.search(r'(?s)<progress id="vrme-bar".*?</progress>', score)[0]
    locked = re.search(r'(?s)<p id="vrme-locked".*?</p>', score)[0]
    legend = "".join(f'<li data-c="{c}">{html.escape(data["cats"][c], quote=False)}</li>' for c, _ in cats)
    score = (f'<div class="score"><p class="big">{count.replace("–", f"– / {n}")}</p><div><p class="of"><span id="vrme-of"></span></p>{bar}</div></div>{locked}'
             f'<div class="acts"><a class="vrme-start b1" href="{go[1]}">{icons.svg("map")}<span>{go[2]}</span></a>{awake}</div>')
    top = (f'<section class="ph">{h1}<div class="pt">{score}{lede}{nojs}</div><figure class="sky">{skyline(cats, t["of"])}'
           f'<figcaption>{t["city"]}<ul class="lg">{legend}</ul></figcaption></figure></section>')
    script = ctx.script("progress")
    dash = (f'<div class="vrme-js"><div class="pg"><div>'
            f'<h2>{name(nxt)}</h2><div class="chap">{chap.replace("</label><br>", "</label> ")}</div>{inner("h2", nxt)}</div>'
            f'<div><h2>{heading(name(today))}</h2>{inner("h2", today)}{bycat}</div></div>'
            f'{passport}<section class="trk">{tracker}{cars}{share}</section>{night}{msg}</div>')
    settings = (closed(name(how), inner("h2", how)) + closed(name(saved), inner("h2", saved), " vrme-js", '<span id="vr-saved-n"></span>')
                + closed(name(backup), inner("h2", backup), " vrme-js") + closed(name(kept), inner("h2", kept)))
    tail = re.search(r'(?s)<script type="application/json" id="vr-me-data">.*', main)[0]
    new = f'{top}{hold}{dash}<div class="set">{settings}{every_spot(cats, data, lang)}</div>{end_link}</section>{tail.rstrip()}<script src="{script}" defer></script>\n'
    doc = doc[:start + 6] + "\n" + new + doc[end:]
    return doc.replace("<body>", '<body class="sk-wide">', 1)
