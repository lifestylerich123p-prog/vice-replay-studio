"""Top of a guide: a small drawing, the heading, answer plates, first paragraph, date, contents, then the guide. On phones the
contents list is closed; on computers it stays beside the text. Nothing is written new: the blocks of the page change places.

Plates: site/plates.json, by hand, English and Spanish. check() stops the build when a value is no longer in its guide.
Styles: site/assets/skin/guidetop.css. Rules: docs/SKIN.md."""
import html
import json
import re
from pathlib import Path

from . import kind, picture

DATA = Path(__file__).resolve().parents[2] / "site" / "plates.json"
VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "source", "track", "wbr"}
TOKEN = re.compile(r"(?s)<!--.*?-->|<(script|style)\b[^>]*>.*?</\1>|<(/?)([a-zA-Z][a-zA-Z0-9]*)((?:\"[^\"]*\"|'[^']*'|[^>\"'])*)>")
WORDS = {"en": ("Quick answers", "Illustration"), "es": ("Respuestas rápidas", "Ilustración")}
SIZES = "(min-width:1180px) 440px, (min-width:1000px) 340px, (min-width:720px) 240px, 112px"


def blocks(body):
    """The top-level pieces of <main>: [(tag or "", html)]. Comments and spaces between them are pieces of their own."""
    out, depth, start, tag, last = [], 0, 0, "", 0
    for m in TOKEN.finditer(body):
        name = (m[3] or m[1] or "").lower()
        if depth == 0 and m.start() > last:
            out.append(("", body[last:m.start()]))
            last = m.start()
        if not m[3]:   # a comment, or a whole script or style
            if depth == 0:
                out.append((name, m.group(0)))
                last = m.end()
            continue
        if m[2]:
            depth -= 1
            if depth < 0:
                raise ValueError(f"</{name}> without its start")
        elif name not in VOID and not m[4].endswith("/"):
            if depth == 0:
                start, tag = m.start(), name
            depth += 1
            continue
        elif depth:
            continue
        else:
            start, tag = m.start(), name
        if depth == 0:
            out.append((tag, body[start:m.end()]))
            last = m.end()
    if depth:
        raise ValueError(f"<{tag}> never ends")
    if last < len(body):
        out.append(("", body[last:]))
    return out


def text(piece):
    piece = re.sub(r"(?s)<script.*?</script>|<style.*?</style>|<!--.*?-->", " ", piece)
    return " ".join(html.unescape(re.sub(r"<[^>]+>", " ", piece)).split())


def holds(where, value):
    """Is the value there word for word? Upper or lower case doesn't count, a longer number or word does."""
    return re.search(r"(?<![\w.,])" + re.escape(value.lower()) + r"(?!\w|[.,]\d)", where.lower()) is not None


def section(doc, hid):
    m = re.search(rf'(?s)<h2 id="{re.escape(hid)}".*?(?=<h2[ >]|</main>|<div class="related">|<section class="vrn")', doc)
    return text(m.group(0)) if m else ""


def check(doc, plates, rel):
    """Every value stands in the section it links to and in the first paragraph. Only in the section: with a reason ("why").
    Only in the first paragraph, because the section says it in other words: "lede_only"."""
    m = re.search(r'(?s)<p class="lede">(.*?)</p>', doc)
    first, wrong = text(m[1]) if m else "", []
    for p in plates:
        there = section(doc, p["to"])
        if not there:
            wrong.append(f'there is no section #{p["to"]} ({p["label"]})')
        elif not p.get("lede_only") and not holds(there, p["value"]):
            wrong.append(f'"{p["value"]}" ({p["label"]}) is not in the section #{p["to"]}')
        if not holds(first, p["value"]) and not p.get("why"):
            wrong.append(f'"{p["value"]}" ({p["label"]}) is not in the first paragraph')
    if wrong:
        raise ValueError(f"{rel}: the answer plates don't match the guide any more: " + "; ".join(wrong) + ". Correct site/plates.json")


def plate_list(plates, lang):
    out = ""
    for p in plates:
        n = len(p["value"]) + any(c.isalpha() for c in p["value"][1:])   # letters are wider than digits
        size = "" if n <= 7 else "s2" if n <= 12 else "s3"
        value = re.sub(r"(\d) (?=[A-Z]{2}\b)", "\\1\u00a0", p["value"][0].upper() + p["value"][1:])   # "212 GB" stays on one line
        out += (f'<li><a class="plate{" " + size if size else ""}" href="#{html.escape(p["to"])}"><small>{html.escape(p["label"], quote=False)}</small> '
                f'<b>{html.escape(value, quote=False)}</b></a></li>')
    return f'<ul class="plates n{len(plates)}" aria-label="{WORDS[lang][0]}">{out}</ul>'


def contents(nav, rel):
    m = re.fullmatch(r'(?s)<nav class="toc" aria-label="([^"]*)"><b>(.*?)</b>((?:<a href="#[^"]*">.*?</a>)+)</nav>', nav)
    if not m:
        raise ValueError(f"{rel}: the contents list has another shape than studio/skin/guidetop.py knows")
    links = re.findall(r'(?s)<a href="#[^"]*">.*?</a>', m[3])
    return (f'<nav class="toc" aria-label="{m[1]}"><details><summary><b>{m[2]}</b> <span>{len(links)}</span></summary><ol>'
            + "".join(f"<li>{a}</li>" for a in links) + "</ol></details></nav>")


def code_headings(piece):
    """A code at the end of a heading stands on a plate: "Garage west of Ambrosia: 120113"."""
    m = re.fullmatch(r"(?s)(<h2 [^>]*>.*: )(\d{4,7}(?: (?:and|y) \d{4,7})?)(</h2>)", piece)
    return m[1] + re.sub(r"\d+", lambda c: f'<span class="pl">{c[0]}</span>', m[2]) + m[3] if m else piece


def apply(doc, rel, lang, ctx):
    if kind(rel) == "map":   # the map keeps its page; only the date moves behind the first paragraph, as on every guide
        return re.sub(r'(?s)(</h1>)(<p class="meta">(?:(?!</p>).)*</p>)(<p class="lede">.*?</p>)', r"\1\3\2", doc, count=1)
    if kind(rel) != "guide" or 'class="gh' in doc:
        return doc
    m = re.search(r"(?s)<main>(.*)</main>", doc)
    slug = rel.split("/")[-2]
    if not m or "<h1" not in m[1]:
        raise ValueError(f"{rel}: a guide without <main> or heading")
    plates = json.loads(DATA.read_text(encoding="utf-8"))["plates"].get(slug, [])
    check(doc, plates, rel)
    parts, head, before, after, related = blocks(m[1]), {}, [], [], []
    toc = ""
    for tag, piece in parts:
        cls = (re.match(r'<\w+[^>]*? class="([^"]*)"', piece) or [0, ""])[1].split()
        name = ("h1" if tag == "h1" else "lede" if "lede" in cls else "meta" if cls == ["meta"] and "lede" not in head and not after else
                "note" if "update" in cls and not after and not toc else "night" if "nightlink" in cls and not after else
                "lead" if tag == "img" and "lead" in cls else "")
        if name and name not in head:
            head[name] = piece
        elif tag == "nav" and "toc" in cls:
            toc = contents(piece, rel)
        elif "related" in cls or related:
            related.append(piece)
        elif toc or tag == "h2" or after:
            after.append(code_headings(piece))
        else:
            before.append(piece)
    if not {"h1", "lede", "meta"} <= set(head):
        raise ValueError(f"{rel}: heading, first paragraph or date line not found, only {sorted(head)}")
    art = (ctx.art(slug) or {}).get("art")
    pic = (f'<figure class="gp">{picture(art, SIZES, eager=True)}<figcaption>{WORDS[lang][1]}</figcaption></figure>' if art else "")
    top = (f'<header class="gh{"" if art else " np"}">{pic}{head["h1"]}{plate_list(plates, lang) if plates else ""}{head.get("note", "")}'
           f'{head["lede"]}{head["meta"]}{head.get("night", "")}</header>')
    first = "".join(before).strip()
    body = (f'<div class="gb{"" if toc else " solo"}">' + (f'<div class="g1">{first}</div>' if text(first) or "<img" in first else first)
            + toc + f'<article class="ga">{"".join(after).strip()}</article></div>')
    doc = doc[:m.start(1)] + "\n" + top + "\n" + body + "\n" + "".join(related).strip() + "\n" + doc[m.end(1):]
    doc = re.sub(r'<body(?: class="([^"]*)")?', lambda b: f'<body class="{(b[1] + " ") if b[1] else ""}sk-wide"', doc, count=1)
    return doc


if __name__ == "__main__":   # every plate beside the words it comes from, for a fact-check: python -m studio.skin.guidetop [part of an address]
    import sys
    for slug, plates in json.loads(DATA.read_text(encoding="utf-8"))["plates"].items():
        if len(sys.argv) < 2 or sys.argv[1] in slug:
            print(slug)
            for p in plates:
                print(f"   {p['label']}: {p['value']}   (#{p['to']}" + (", only in the first paragraph" if p.get("lede_only") else "") + (f", not in the first paragraph: {p['why']}" if p.get("why") else "") + ")")
