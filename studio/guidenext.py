"""Dec 27 (owner: "build the interactive features"): the "Found it? Next one" block on guides that send the reader to a spot.

One tap ticks the spot in the SAME saved progress as the map and the tracker (vr-map-found) and offers one next spot,
chosen on the device (site/assets/vr-next.js). tools/site_guides.py calls install() near the end, after the guides'
fingerprints and sitemap dates exist, so adding or removing the block never moves a guide's date. Everything sits
between <!--NEXT--> and <!--/NEXT-->: config/guide-next.json {"enabled": false} + a rebuild takes it out again."""
import html
import json
import re
import shutil
from html.parser import HTMLParser
from pathlib import Path

from studio import mapoverlap, mapv2

ROOT = Path(__file__).resolve().parent.parent
CONFIG = ROOT / "config" / "guide-next.json"
PINS = ROOT / "site" / "map-pins.json"
GUIDES = ROOT / "site" / "guides"
ASSETS = ("vr-next.js", "vr-next.css")
W, H = 5775, 7900                       # the map's pixels: x and y are fractions of different sides
FOLDER = {"en": "guides", "es": "es/guias"}
TRACKER = {"en": "/progress/", "es": "/es/progreso/"}
# never offered as a next spot: APPROXIMATE, UNVERIFIED, CONFLICTING, OUTDATED
SUGGEST = {"OFFICIAL_CONFIRMED", "GAMEPLAY_CONFIRMED", "INDEPENDENTLY_CORROBORATED", "COMMUNITY_REPORTED"}
NOT_ON_PAGE = {"UNVERIFIED", "CONFLICTING", "OUTDATED"}   # an APPROXIMATE spot may be ticked on the page that is about it
EXCLUDED = {
    "gta-6-ps5-pro-worth-it": "running experiment (Dec 27): the page stays as it is",
    "gta-6-map-leonida-places": "the map itself already marks spots", "mapa-gta-6": "the map itself already marks spots",
    "gta-6-where-is": "its only spot was not verified when this list was agreed (Dec 27)", "donde-esta-gta-6": "its only spot was not verified when this list was agreed (Dec 27)",
    "gta-6-radio-stations": "links a place name, not a spot to find",
    "gta-6-clothing-stores": "the linked shoe store isn't what the page is about",
    "gta-6-shopping-guide": "the linked shoe store isn't what the page is about",
    "tiendas-de-ropa-gta-6": "the linked shoe store isn't what the page is about",
}
BLOCK = re.compile(r"<!--NEXT-->.*?<!--/NEXT-->", re.S)
MAP_LINK = re.compile(r'href="(?:' + "|".join(map(re.escape, mapv2.MAP_URL.values())) + r')(?:\?[^"#]*)?#([\w-]+)"')

T = {
    "en": {"one": "Found it?", "many": "Which ones have you found?", "mark": "Mark as found", "found": "Found",
           "say": "Mark {spot} as found", "map": "See it on the map", "tracker": "Your progress tracker",
           "approx": "The map marks the area, not the door.",
           "count": "{n} of {total} found on this device", "progress": "See your progress", "next": "Next: {spot}",
           "near": "Closest on the map, not by road", "nearby": "One of the closest on the map, not by road",
           "chapter": "From Chapter {n}", "go": "Take me there", "another": "Another one",
           "marked": "Marked as found.", "of": "{n} of {total}.", "unmarked": "Unmarked.",
           "done": "You've found every spot we can suggest.", "pick": "Pick your next spot on the map",
           "noSave": "This browser isn't saving your progress (private window?). Nothing was marked.",
           "noRead": "We couldn't read your saved progress. Open the tracker to check it.",
           "first": "Saved on this device. No account."},
    "es": {"one": "¿Ya lo encontraste?", "many": "¿Cuáles ya encontraste?", "mark": "Marcar como encontrado", "found": "Encontrado",
           "say": "Marcar {spot} como encontrado", "map": "Verlo en el mapa", "tracker": "Tu progreso",
           "approx": "El mapa marca la zona, no la puerta.",
           "count": "{n} de {total} encontrados en este dispositivo", "progress": "Ver tu progreso", "next": "Sigue: {spot}",
           "near": "El más cercano en el mapa, no por carretera",
           "nearby": "Uno de los más cercanos en el mapa, no por carretera",
           "chapter": "Desde el capítulo {n}", "go": "Vamos", "another": "Otro",
           "marked": "Marcado como encontrado.", "of": "{n} de {total}.", "unmarked": "Ya no está marcado.",
           "done": "Ya encontraste todos los lugares que podemos sugerirte.", "pick": "Elige tu siguiente lugar en el mapa",
           "noSave": "Este navegador no está guardando tu progreso (¿ventana privada?). No se marcó nada.",
           "noRead": "No pudimos leer tu progreso guardado. Abre tu progreso para revisarlo.",
           "first": "Se guarda en este dispositivo. Sin cuenta."},
}
# what the script needs; the rest is only in the page
JS_WORDS = ("mark", "found", "count", "next", "near", "nearby", "chapter", "go", "marked", "of", "unmarked", "done",
            "noSave", "noRead")


def enabled(config=None):
    try:
        return bool(json.loads(Path(config or CONFIG).read_text()).get("enabled"))
    except (OSError, ValueError):
        return False


def _meta(p):   # tools/site_guides.py passes its own pin_meta in; this is the same rule for tests and imports
    chs = [int(c) for c in re.findall(r"[Cc]hapter (\d)", p["en"]["d"] + " " + p["en"]["t"])]
    return {"id": mapoverlap._pin_id(p), **({"old": p["old_ids"]} if p.get("old_ids") else {}), **({"ch": min(chs)} if chs else {})}


def spots(lang, pin_meta=None, src=None, reg=None):
    """{pin id: spot} for every spot the tracker counts (not the place names), in the map's own order and numbers."""
    src = src if src is not None else json.loads(PINS.read_text())
    reg = mapv2.pin_records(reg if reg is not None else mapv2.load_registry())
    out = {}
    for n, p in enumerate(src["pins"], 1):
        if p["cat"] == "places":
            continue
        m = (pin_meta or _meta)(p)
        loc = reg.get(m["id"]) or {}
        st, prec = loc.get("status") or "UNVERIFIED", (loc.get("coord") or {}).get("precision")
        name = p[lang]["t"]
        if lang == "es":   # Latin American Spanish: "carro" (some pin titles still say "coche")
            name = re.sub(r"\bcoche(s?)\b", r"carro\1", name)
        x, y = mapoverlap.display_xy(p)
        out[m["id"]] = {"n": n, "id": m["id"], "name": name, "area": p.get("at", ""), "x": x, "y": y, "ch": m.get("ch", 0),
                        "old": m.get("old", []), "status": st, "approx": mapv2.is_approximate(st, prec)}
    return out


def pages(lang, known=None, folder=None):
    """{guide slug: [pin ids]} from the map links each guide already has (site/guides/<slug>.json), in reading order."""
    known = known or spots(lang)
    alias = {o: s["id"] for s in known.values() for o in s["old"]}
    out = {}
    for f in sorted(Path(folder or GUIDES).glob("*.json")):
        d = json.loads(f.read_text())
        if d.get("lang", "en") != lang or d.get("slug", f.stem) in EXCLUDED:
            continue
        ids = dict.fromkeys(alias.get(i, i) for i in MAP_LINK.findall(" ".join(_texts(d))))
        ids = [i for i in ids if i in known and known[i]["status"] not in NOT_ON_PAGE]
        if ids:
            out[d.get("slug", f.stem)] = ids
    return out


def _texts(o):
    if isinstance(o, str):
        yield o
    elif isinstance(o, (list, dict)):
        for v in o.values() if isinstance(o, dict) else o:
            yield from _texts(v)


def spots_json(lang, known, on):
    """The list the script loads: rows [number, id, name, area, x, y, chapter or 0, old ids, may be suggested, guide path].
    A spot on several guides links the one with the fewest spots, i.e. the one most about it."""
    guide = {}
    for slug, ids in sorted(on.items(), key=lambda kv: (len(kv[1]), kv[0])):
        for i in ids:
            guide.setdefault(i, f"/{FOLDER[lang]}/{slug}/")
    rows = [[s["n"], s["id"], s["name"], s["area"], s["x"], s["y"], s["ch"], s["old"], int(s["status"] in SUGGEST), guide.get(s["id"], "")]
            for s in known.values()]
    return json.dumps({"w": W, "h": H, "spots": rows}, ensure_ascii=False, separators=(",", ":"))


def block(lang, ids, known):
    t, e, mapurl = T[lang], html.escape, mapv2.MAP_URL[lang]
    def button(s, inner, wide=""):
        old = f' data-old="{e(" ".join(s["old"]))}"' if s["old"] else ""
        return (f'<button type="button" class="vrn-b" data-spot="{s["id"]}"{old}{wide} aria-pressed="false" '
                f'aria-label="{e(t["say"].format(spot=s["name"]))}">{inner}</button>')
    wide = f' data-w="{e(t["mark"])}"'   # the longer word keeps the button's size (vr-next.css)
    word = f'<span class="vrn-w">{t["mark"]}</span>'
    pin = lambda s: f'<span class="vrn-pin" aria-hidden="true">{s["n"]}</span>'
    if len(ids) == 1:
        s = known[ids[0]]
        link = f'{mapurl}#{s["id"]}'
        note = f'<p class="vrn-dim">{t["approx"]}</p>' if s["approx"] else ""
        rows = (f'<div class="vrn-one">{pin(s)}<p class="vrn-name">{e(s["name"])}</p>{note}'
                f'<p class="vrn-act">{button(s, word, wide)} <a href="{link}">{t["map"]}</a></p></div>')
    else:
        link = mapurl
        rows = '<ul class="vrn-list">' + "".join(
            "<li>" + button(known[i], f'{pin(known[i])}<span class="vrn-name">{e(known[i]["name"])}</span>{word}')
            + (f'<p class="vrn-dim">{t["approx"]}</p>' if known[i]["approx"] else "") + "</li>" for i in ids) + "</ul>"
    data = json.dumps({"list": f"/js/spots-{lang}.json", "map": mapurl, "total": len(known), "t": {k: t[k] for k in JS_WORDS}},
                      ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    return (f'<!--NEXT--><link rel="stylesheet" href="/js/vr-next.css"><section class="vrn" aria-labelledby="vrn-h">'
            f'<p class="vrn-plain"><b>{t["one"]}</b> <a href="{link}">{t["map"]}</a> · <a href="{TRACKER[lang]}">{t["tracker"]}</a></p>'
            f'<div class="vrn-js"><h2 id="vrn-h">{t["one"] if len(ids) == 1 else t["many"]}</h2>{rows}'
            f'<p class="vrn-say" role="status"></p><div class="vrn-then" hidden>'
            f'<p class="vrn-count"><span></span> <a href="{TRACKER[lang]}">{t["progress"]}</a></p>'
            f'<p class="vrn-dim vrn-first" hidden>{t["first"]}</p>'
            f'<div class="vrn-card"><span class="vrn-pin" aria-hidden="true"></span><p class="vrn-name"></p><p class="vrn-dim"></p>'
            f'<p class="vrn-act"><a class="vrn-go" href="{mapurl}">{t["go"]}</a> <button type="button" class="vrn-more">{t["another"]}</button></p></div>'
            f'<p class="vrn-end" hidden></p><p class="vrn-pick" hidden><a href="{mapurl}">{t["pick"]}</a></p></div></div>'
            f'<script type="application/json" class="vrn-data">{data}</script><script src="/js/vr-next.js" defer></script></section><!--/NEXT-->')


class _Children(HTMLParser):
    """Start offsets of the direct children of <main>, so the block can only go between them, never inside a box. On a page that
    already wears the look (studio/skin/guidetop.py) the guide's text sits in its own <article>."""
    VOID = {"area", "br", "col", "embed", "hr", "img", "input", "link", "meta", "source", "track", "wbr"}

    def __init__(self, doc):
        super().__init__(convert_charrefs=False)
        self.lines = [0] + [m.end() for m in re.finditer("\n", doc)]
        self.stack, self.kids, self.end = [], [], None
        self.box = "article" if '<article class="ga">' in doc else "main"
        self.feed(doc)

    def _at(self):
        line, col = self.getpos()
        return self.lines[line - 1] + col

    def handle_starttag(self, tag, attrs):
        if self.stack == [self.box]:
            self.kids.append((self._at(), tag))
        if tag not in self.VOID and (self.stack or tag == self.box):
            self.stack.append(tag)

    def handle_endtag(self, tag):
        if tag in self.stack:
            while self.stack.pop() != tag:
                pass
            if not self.stack and self.end is None:
                self.end = self._at()


def place(doc):
    """Where the block goes: before the first of Related / quick answers / sources that exists; if an affiliate link is
    next to that point, before the quick answers; if one is there too, None (the page is skipped)."""
    c = _Children(doc)
    if c.end is None:
        return None
    ends = [a for a, _ in c.kids[1:]] + [c.end]
    kids = [doc[a:b] for (a, _), b in zip(c.kids, ends)]
    related = lambda k: re.match(r'<h2\b[^>]*>(?:Related|Relacionado)</h2>', k)
    faq = lambda k: re.match(r'<h2 id="faq"', k)
    sources = lambda k: re.match(r'<div class="sources"', k)
    paid = lambda k: re.search(r'<a\b[^>]*\brel="[^"]*\bsponsored\b', k)
    first = [i for i, k in enumerate(kids) if related(k)] + [i for i, k in enumerate(kids) if faq(k)] + [i for i, k in enumerate(kids) if sources(k)]
    for i in first[:1] + [i for i, k in enumerate(kids) if faq(k)]:
        if i and not any(paid(k) for k in kids[i - 1:i + 2]):   # what is above it, the heading below it and what that opens with
            return c.kids[i][0]
    return None


def remove(doc):
    return BLOCK.sub("", doc)


def _write(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    if not path.exists() or path.read_text(encoding="utf-8") != text:
        path.write_text(text, encoding="utf-8")


def install(site, pin_meta=None, on=None):
    """The number of guides that carry the block now. Running it again changes nothing."""
    site, on, n = Path(site), enabled() if on is None else on, 0
    for lang, folder in FOLDER.items():
        known = spots(lang, pin_meta)
        todo = {s: ids for s, ids in pages(lang, known).items() if (site / folder / s / "index.html").exists()} if on else {}
        have = {}
        for f in sorted((site / folder).glob("*/index.html")):
            slug, doc = f.parent.name, f.read_text(encoding="utf-8")
            new = remove(doc)
            if slug in todo:
                at = place(new)
                if at is None:
                    print(f"found it bar: no clear place on {folder}/{slug}/ (affiliate link or no section), skipped")
                else:
                    new, have[slug] = new[:at] + block(lang, todo[slug], known) + new[at:], todo[slug]
            if new != doc:
                f.write_text(new, encoding="utf-8")
        n += len(have)
        out = site / "js" / f"spots-{lang}.json"
        if on:
            _write(out, spots_json(lang, known, have))
        else:
            out.unlink(missing_ok=True)
    for a in ASSETS:
        if on:
            (site / "js").mkdir(exist_ok=True)
            shutil.copy(ROOT / "site" / "assets" / a, site / "js" / a)
        else:
            (site / "js" / a).unlink(missing_ok=True)
    return n
