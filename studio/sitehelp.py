"""The "Console and PC help" section of vicereplay.com (owner Dec 24, decision brand-lanes-dec24: "add anything needed
including in the webside"): /help/ + 5 pages and their Spanish pair /es/ayuda/.

All the words live in site/help/*.json (one file per page, English and Spanish side by side, each written for its own
readers), the sources in sources.json and the pictures in pictures.json. tools/site_guides.py calls `build()`; this
module never writes anything outside the built site.

What `problems()` refuses (the build stops, tests/test_site_help.py checks the same):
- a page without its pair, a section without a source, a source without a link or a reason not to link it;
- GTA, Rockstar or its places in a title, headline, description or share card (these pages stand on their own subject);
- any picture that isn't one of our own drawings in media/art/ (never a Rockstar screenshot, map or logo);
- a product link, and on the mods page any link that isn't ours or official (content/mods-rules.md rule 3).
The front page is written from the same data: each section's `q` (the problem) and `a` (the one-line answer).
"""
from __future__ import annotations

import html
import json
import re
from pathlib import Path

from . import lanes

ROOT = Path(__file__).resolve().parent.parent
DOMAIN = "https://vicereplay.com"
CHANNEL = "https://www.youtube.com/@ViceReplayTV-q8s"
LANGS = ("en", "es")
T = {
    "en": {"section": "Console and PC help", "toc": "On this page", "faq": "Quick answers", "sources": "Sources",
           "source": "Source", "own": "Our drawing", "more": "More console and PC help", "checked": "Each source was read on {date}.", "other": "Each source was read on {date}, or on the day next to its name.", "read": "read on",
           "nolink": "The news articles are named without a link because they lead to mods.",
           "team": '<a href="/about/#how-we-check">By the Vice Replay team</a>', "updated": "Updated {date}", "how": "Where the steps come from",
           "home": ("Vice Replay", "/"),
           "hub": 'Console or PC acting up? <a href="/help/">Console and PC help</a>: no sound, Safe Mode, controllers and monitors.',
           "link": ("🛠️ Console and PC help", "PS5 has no sound, Safe Mode, controllers, 144 Hz")},
    "es": {"section": "Ayuda de consola y PC", "toc": "En esta página", "faq": "Respuestas rápidas", "sources": "Fuentes",
           "source": "Fuente", "own": "Dibujo propio", "more": "Más ayuda de consola y PC", "checked": "Leímos cada fuente el {date}.", "other": "Leímos cada fuente el {date} o el día que aparece junto a su nombre.", "read": "leída el",
           "nolink": "Los artículos de prensa van sin enlace porque llevan a mods.",
           "team": '<a href="/es/acerca/#como-revisamos">Por el equipo de Vice Replay</a>', "updated": "Actualizado el {date}",
           "how": "De dónde salen los pasos", "home": ("Vice Replay en español", "/es/"),
           "hub": '¿Falla tu consola o tu PC? <a href="/es/ayuda/">Ayuda de consola y PC</a>: sin sonido, modo seguro, controles y monitores.',
           "link": ("🛠️ Ayuda de consola y PC (español)", "PS5 sin sonido, modo seguro, controles y 144 Hz")},
}
MONTHS_ES = ("enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto", "septiembre", "octubre", "noviembre", "diciembre")
MONTHS_EN = ("January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December")
SHOP = re.compile(r"amazon\.|amzn\.|razer|impact\.com|[?&]tag=|sponsored", re.I)
# small additions to the site's own CSS (tools/site_guides.py), only on these pages
CSS = ("<style>.hs ol{padding-left:24px;margin:0 0 14px}.hs ol li{margin-bottom:9px;padding-left:4px}.hs ol li::marker{color:var(--cyan);font-weight:800}"
       ".hs .ans{font-size:18px;line-height:1.5;font-weight:700}.hs table{font-size:15px}.hs td,.hs th{padding:9px 7px}"
       ".hs figure.artfig{max-width:560px}.hs p.sources{margin:0 0 6px}.hs .btns .item{align-items:start;gap:0 12px}.hs .yes{color:#ff6db5}"
       ".hs .item small{font-size:14px;line-height:1.45;margin-top:4px}</style>")


def nice_date(iso, lang):
    y, m, d = (int(x) for x in iso.split("-"))
    return f"{d} de {MONTHS_ES[m - 1]} de {y}" if lang == "es" else f"{MONTHS_EN[m - 1]} {d}, {y}"


def load(root=ROOT):
    """{"pages": [front page, then the others in order], "sources": {...}, "checked": ISO date, "pictures": {...}}."""
    base = Path(root) / "site" / "help"
    src = json.loads((base / "sources.json").read_text())
    pics = json.loads((base / "pictures.json").read_text())["pictures"]
    pages = [json.loads(f.read_text()) for f in sorted(base.glob("*.json")) if f.stem not in ("sources", "pictures")]
    return {"pages": sorted(pages, key=lambda p: p["order"]), "sources": src["sources"], "checked": src["checked"], "pictures": pics}


def alt_pairs(data=None):
    """English path -> Spanish path and back (the builder's ALT: hreflang + the language switch in the menu)."""
    out = {}
    for p in (data or load())["pages"]:
        out[p["en"]["path"]], out[p["es"]["path"]] = p["es"]["path"], p["en"]["path"]
    return out


def _strings(x):
    if isinstance(x, dict):
        for v in x.values():
            yield from _strings(v)
    elif isinstance(x, (list, tuple)):
        for v in x:
            yield from _strings(v)
    elif isinstance(x, str):
        yield x


def problems(data, root=ROOT):
    """Everything that must stop the build, in words."""
    out, seen = [], set()
    keys = {p["key"] for p in data["pages"]}
    for sid, s in data["sources"].items():
        for lang in LANGS:
            if not (s.get(lang) or {}).get("name"):
                out.append(f"source {sid}: no {lang} name")
            elif s.get("link", True) and not str(s[lang].get("url", "")).startswith("https://"):
                out.append(f"source {sid}: no {lang} link")
        if not s.get("link", True) and not (s.get("own") or str(s.get("ref", "")).startswith("https://")):
            out.append(f"source {sid}: not linked and no record of where it was read (ref)")
    for name, (art, centre, ratio) in data["pictures"].items():
        if "/" in art or not (Path(root) / "media" / "art" / art).exists():
            out.append(f"picture {name}: {art} isn't one of our drawings in media/art/")
        if not (0 < centre < 1 and 1.2 <= ratio <= 2):
            out.append(f"picture {name}: centre/ratio out of range")
    for p in data["pages"]:
        for lang in LANGS:
            c, where = p.get(lang), f"{p['key']} ({lang})"
            if not c:
                out.append(f"{where}: missing")
                continue
            if not re.fullmatch(r"help/([a-z0-9-]+/)?" if lang == "en" else r"es/ayuda/([a-z0-9-]+/)?", c["path"]):
                out.append(f"{where}: path {c['path']!r} is outside the section")
            if c["path"] in seen or c["title"] in seen:
                out.append(f"{where}: path or title used twice")
            seen |= {c["path"], c["title"]}
            for field in ("title", "h1", "desc", "short", "card", "card_alt"):
                hit = lanes.GTA.search(" ".join(_strings(c.get(field) or "")))
                if hit:
                    out.append(f"{where}: {field} uses {hit.group(0)!r}")
            if len(c["title"]) > 62:
                out.append(f"{where}: title over 62 characters")
            pics = [c["card_pic"], *(s["pic"][0] for s in c.get("sections", []) if s.get("pic"))]
            out += [f"{where}: unknown picture {x}" for x in pics if x not in data["pictures"]]
            for s in c.get("sections", []):
                if not s.get("src"):
                    out.append(f"{where}: section {s['id']} has no source")
                out += [f"{where}: section {s['id']}: unknown source {x}" for x in s.get("src", []) if x not in data["sources"]]
                if s.get("pic") and T[lang]["own"] not in s["pic"][1]:
                    out.append(f"{where}: section {s['id']}: the picture's alt text doesn't say it is our drawing")
            ids = [s["id"] for s in c.get("sections", [])]
            if len(set(ids)) != len(ids) or "faq" in ids:
                out.append(f"{where}: section ids aren't unique")
            if p["key"] != "hub" and not (c.get("sections") and c.get("faq")):
                out.append(f"{where}: no sections or quick answers")
            if p["key"] == "hub" and set(c["groups"]) != keys - {"hub"}:
                out.append(f"{where}: groups don't match the pages")
            text = " ".join(_strings(c))
            if SHOP.search(text):
                out.append(f"{where}: product or affiliate link {SHOP.search(text).group(0)!r}")
            for host in re.findall(r"https?://([^/\"'\s<>]+)", text):
                if p.get("mods") and not lanes.MOD_LINKS_OK.search(host):
                    out.append(f"{where}: links to {host} (content/mods-rules.md rule 3)")
        if p.get("mods"):
            for lang in LANGS:
                for sid in {x for s in p[lang]["sections"] for x in s["src"]}:
                    s = data["sources"].get(sid) or {}
                    host = re.sub(r"https://([^/]+).*", r"\1", (s.get(lang) or {}).get("url", ""))
                    if s.get("link", True) and not lanes.MOD_LINKS_OK.search(host):
                        out.append(f"{p['key']} ({lang}): source {sid} links to {host} (content/mods-rules.md rule 3)")
    return out


# ------------------------------------------------------------------ words -> HTML
def _block(b):
    kind, v = next(iter(b.items()))
    if kind == "p":
        return f"<p>{v}</p>"
    if kind == "note":
        return f'<div class="note">{v}</div>'
    if kind == "ol":
        return "<ol>" + "".join(f"<li>{x}</li>" for x in v) + "</ol>"
    if kind == "ul":
        return '<ul class="list">' + "".join(f"<li>{x}</li>" for x in v) + "</ul>"
    if kind == "table":
        head = "".join(f'<th style="width:{w}%">{h}</th>' for h, w in zip(v["head"], v["widths"]))
        rows = "".join("<tr>" + "".join(f"<td>{f'<b>{x}</b>' if i == 0 else x}</td>" for i, x in enumerate(r)) + "</tr>" for r in v["rows"])
        return f"<table><thead><tr>{head}</tr></thead><tbody>{rows}</tbody></table>"
    raise ValueError(f"unknown block {kind!r} in site/help")


def picture(pic, data, lang):
    """One of our drawings as a captioned figure (lazy, 480 + 960 px webp written by `write_pictures`)."""
    name, alt, caption = pic
    w, h = 960, round(960 / data["pictures"][name][2])
    return (f'<figure class="artfig"><img src="/img/help/{name}-480.webp" srcset="/img/help/{name}-480.webp 480w, /img/help/{name}-960.webp 960w" '
            f'sizes="(min-width: 600px) 560px, 92vw" width="{w}" height="{h}" alt="{html.escape(alt)}" loading="lazy" decoding="async">'
            f"<figcaption>{caption} <i>{T[lang]['own']}.</i></figcaption></figure>")


def _source(sid, data, lang):
    s = data["sources"][sid]
    name = html.escape(s[lang]["name"])
    return (f'<a href="{html.escape(s[lang]["url"])}" target="_blank" rel="noopener">{name}</a>' if s.get("link", True) else name)


def sources_box(ids, data, lang):
    """The page's source list, in the same box every guide uses, with the day each one was read."""
    t = T[lang]
    news = any(not data["sources"][i].get("link", True) and not data["sources"][i].get("own") for i in ids)
    day = {i: data["sources"][i].get("read") for i in ids}  # read on another day than the rest (Dec 28)
    items = "".join(f"<li>{_source(i, data, lang)}" + (f" ({t['read']} {nice_date(day[i], lang)})" if day[i] else "") + "</li>"
                    for i in ids)
    return (f'<div class="sources"><h2>{t["sources"]}</h2><ul class="list">{items}</ul>'
            f'<p>{t["other" if any(day.values()) else "checked"].format(date=nice_date(data["checked"], lang))}{" " + t["nolink"] if news else ""}</p></div>')


def _uniq(xs):
    return list(dict.fromkeys(xs))


def page_sources(p, data, lang):
    """Source ids of a page, in the order they're used; the front page lists every linked source of the section."""
    if p["key"] != "hub":
        return _uniq(x for s in p[lang]["sections"] for x in s["src"])
    return [x for x in _uniq(x for q in data["pages"] if q["key"] != "hub" for x in page_sources(q, data, lang))
            if data["sources"][x].get("link", True)]


def _head(p, data, lang, img):
    c, t = p[lang], T[lang]
    return (f'{CSS}<h1>{c["h1"]}</h1><p class="meta">{t["updated"].format(date=nice_date(p["updated"], lang))} · {t["team"]} · {c["from"]}</p>'
            f'<p class="lede">{c["lede"]}</p><img class="lead" src="{img.replace(DOMAIN, "")}" width="1200" height="630" alt="{html.escape(c["card_alt"])}" '
            'fetchpriority="high" decoding="async">')


def _item(url, label, small):
    return f'<a class="item" href="{url}">{html.escape(label)}<small>{html.escape(small)}</small><span aria-hidden="true">→</span></a>'


def body(p, data, lang, img):
    """The page's <main> content."""
    c, t = p[lang], T[lang]
    out = [_head(p, data, lang, img)]
    others = [q for q in data["pages"] if q["key"] != "hub"]
    if p["key"] == "hub":
        for q in others:
            url = "/" + q[lang]["path"]
            out.append(f'<h2 id="{q["key"]}">{c["groups"][q["key"]]}</h2><div class="btns">'
                       + "".join(_item(f"{url}#{s['id']}", s["q"], s["a"]) for s in q[lang]["sections"]) + "</div>")
        out.append(f'<div class="note" style="margin-top:28px">{c["note"]}</div>'
                   f'<div class="box"><h3>{t["how"]}</h3><p style="margin:0">{c["how"].format(date=nice_date(data["checked"], lang))}</p></div>')
    else:
        out.append(f'<nav class="toc" aria-label="{t["toc"]}"><b>{t["toc"]}</b>'
                   + "".join(f'<a href="#{s["id"]}">{s["h2"]}</a>' for s in c["sections"]) + f'<a href="#faq">{t["faq"]}</a></nav>')
        for s in c["sections"]:
            out.append(f'<h2 id="{s["id"]}">{s["h2"]}</h2><p class="ans">{html.escape(s["a"])}</p>'
                       + (picture(s["pic"], data, lang) if s.get("pic") else "") + "".join(_block(b) for b in s["blocks"])
                       + f'<p class="sources">{t["source"]}: {" · ".join(_source(x, data, lang) for x in s["src"])}</p>')
        out += [_block(b) for b in c.get("end", [])]
        out.append(f'<h2 id="faq">{t["faq"]}</h2>' + "".join(
            f'<div class="box"><h3>{html.escape(q)}</h3><p style="margin:0">{html.escape(a)}</p></div>' for q, a in c["faq"]))
        hub = data["pages"][0][lang]
        out.append(f'<div class="box"><h3>{t["more"]}</h3><div class="btns">'
                   + "".join(_item("/" + q[lang]["path"], q[lang]["short"], q[lang]["title"]) for q in others if q["key"] != p["key"])
                   + _item("/" + hub["path"], t["section"], hub["title"]) + "</div></div>")
    out.append(sources_box(page_sources(p, data, lang), data, lang))
    out.append(f'<p class="sources">{html.escape(lanes.fan_line(p, lang))}</p>')
    return '<div class="hs">' + "".join(out) + "</div>"


def jsonld(p, data, lang, img):
    """Article + the visible quick answers + breadcrumbs, the same set the guides carry."""
    c, t = p[lang], T[lang]
    url = f"{DOMAIN}/{c['path']}"
    ld = [{"@context": "https://schema.org", "@type": "Article" if p["key"] != "hub" else "CollectionPage", "headline": c["title"][:110],
           "description": c["desc"], "image": [img], "datePublished": p.get("published", p["updated"]), "dateModified": p["updated"],
           "inLanguage": lang, "author": {"@type": "Organization", "name": "Vice Replay", "url": CHANNEL},
           "publisher": {"@type": "Organization", "name": "Vice Replay", "url": DOMAIN + "/",
                         "logo": {"@type": "ImageObject", "url": DOMAIN + "/favicon.png"}}, "mainEntityOfPage": url}]
    if c.get("faq"):
        ld.append({"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in c["faq"]]})
    crumbs = [(t["home"][0], DOMAIN + t["home"][1]), (t["section"], f"{DOMAIN}/{data['pages'][0][lang]['path']}")]
    if p["key"] != "hub":
        crumbs.append((c["short"], url))
    ld.append({"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": i, "name": n, "item": u} for i, (n, u) in enumerate(crumbs, 1)]})
    return ld


# ------------------------------------------------------------------ pictures
def _cut(name, data, root, ratio=None):
    """The drawing cut to landscape around its subject."""
    from PIL import Image
    art, centre, r = data["pictures"][name]
    im = Image.open(Path(root) / "media" / "art" / art).convert("RGB")
    h = min(im.height, round(im.width / (ratio or r)))
    y = max(0, min(im.height - h, round(im.height * centre - h / 2)))
    return im.crop((0, y, im.width, y + h))


def write_pictures(site, data, root=ROOT):
    from PIL import Image
    out = Path(site) / "img" / "help"
    out.mkdir(parents=True, exist_ok=True)
    used = {s["pic"][0] for p in data["pages"] for lang in LANGS for s in p[lang].get("sections", []) if s.get("pic")}
    for name in sorted(used):
        im = _cut(name, data, root)
        for w in (480, 960):
            im.resize((w, round(w / data["pictures"][name][2])), Image.LANCZOS).save(out / f"{name}-{w}.webp", quality=80, method=6)
    return sorted(used)


def card_name(p, lang):
    return f"help-{p['key']}" + ("-es" if lang == "es" else "")


def write_card(site, p, data, lang, root=ROOT):
    """1200x630 share image in the site's card style on one of OUR drawings (the builder's card() uses screenshots)."""
    from PIL import Image, ImageDraw, ImageFont
    W, H, fonts = 1200, 630, Path(root) / "assets" / "fonts"
    im = Image.new("RGB", (W, H), "#0d0717")
    art = _cut(p[lang]["card_pic"], data, root, ratio=1.2)
    art = art.resize((round(H * 1.2), H), Image.LANCZOS)
    fade = Image.new("L", art.size, 255)
    fd = ImageDraw.Draw(fade)
    for x in range(200):
        fd.line([(x, 0), (x, H)], fill=round(255 * x / 200))
    im.paste(art, (W - art.width + 70, 0), fade)
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W, 10], fill="#ff1f8e")
    d.rectangle([0, H - 10, W, H], fill="#00e5d2")
    fb = ImageFont.truetype(str(fonts / "Anton.ttf"), 40)
    d.text((60, 48), "VICE", font=fb, fill="#f4eefc")
    d.text((60 + d.textlength("VICE ", font=fb), 48), "REPLAY", font=fb, fill="#00e5d2")

    def fit(text, maxw, size):
        while size > 36 and d.textlength(text, font=ImageFont.truetype(str(fonts / "Anton.ttf"), size)) > maxw:
            size -= 2
        return ImageFont.truetype(str(fonts / "Anton.ttf"), size)

    l1, l2 = p[lang]["card"]
    f1, f2 = fit(l1, 530, 96), fit(l2, 512, 84)
    d.text((60, 210), l1, font=f1, fill="#ffffff")
    y = 210 + round(f1.size * 1.5) + 22
    d.rectangle([48, y - 4, 78 + d.textlength(l2, font=f2), y + round(f2.size * 1.42)], fill="#ff1f8e")
    d.text((60, y), l2, font=f2, fill="#ffffff")
    fs = ImageFont.truetype(str(fonts / "Montserrat.ttf"), 28)
    d.text((60, H - 70), "vicereplay.com", font=fs, fill="#b7a9cf")
    fn = ImageFont.truetype(str(fonts / "Montserrat.ttf"), 22)
    d.text((W - 60 - d.textlength(T[lang]["own"], font=fn), H - 64), T[lang]["own"], font=fn, fill="#e9def7")
    out = Path(site) / "og"
    out.mkdir(parents=True, exist_ok=True)
    im.save(out / f"{card_name(p, lang)}.jpg", quality=85)
    return f"{DOMAIN}/og/{card_name(p, lang)}.jpg"


# ------------------------------------------------------------------ hooks for tools/site_guides.py
def build(site, page, root=ROOT):
    """Write every page with the builder's own page(); returns [(path, updated)] for the sitemaps."""
    data = load(root)
    bad = problems(data, root)
    if bad:
        raise SystemExit("console and PC help problems: " + "; ".join(bad))
    write_pictures(site, data, root)
    urls = []
    for p in data["pages"]:
        for lang in LANGS:
            c = p[lang]
            img = write_card(site, p, data, lang, root)
            page(c["path"], f"{c['title']} · Vice Replay", c["desc"], body(p, data, lang, img), image=img,
                 jsonld=jsonld(p, data, lang, img), lang=lang)
            urls.append((c["path"], p["updated"]))
    return urls


def search_items(lang, data=None):
    """Rows for js/search-<lang>.json: each page (found by its problems too) and its quick answers."""
    data = data or load()
    out = []
    for p in data["pages"]:
        c = p[lang]
        words = " · ".join(s["q"] for s in c.get("sections", [])) or c["desc"]
        out.append(["guide", T[lang]["section"], c["title"], "/" + c["path"], words])
        out += [["answer", c["title"], q, f"/{c['path']}#faq", a, nice_date(p["updated"], lang)] for q, a in c.get("faq", [])]
    return out


def hub_line(lang):
    """One line for the guide hubs (/guides/ and /es/guias/)."""
    return T[lang]["hub"]


def link_item(lang, data=None):
    """The section's button on /links/ (one page, both languages)."""
    label, small = T[lang]["link"]
    path = (data or load())["pages"][0][lang]["path"]
    attrs = ' hreflang="es" lang="es"' if lang == "es" else ""
    return f'<a class="item" href="/{path}"{attrs}>{label}<small>{small}</small><span aria-hidden="true">→</span></a>'
