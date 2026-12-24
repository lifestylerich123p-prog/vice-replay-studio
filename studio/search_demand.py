"""What people search about GTA 6 right now, and which searches the website doesn't answer yet (owner, Nov 24, 2026:
"look on Google what people search for and we try to match to get traffic").

Uses the free autocomplete endpoints of Google (suggestqueries.google.com) and Bing (api.bing.com): the phrases people
are typing right now, ordered by the engine (most popular first). No volumes: rank and repetition across seeds and
engines are the signal. Each query is matched against our guides (site/guides/*.json + tools/site_guides.py titles);
unmatched ones with demand are listed as GAPS = page ideas.

    python -m studio.search_demand              # English + Spanish, writes content/learn/search-demand-<date>.md
    python -m studio.search_demand --lang en    # one language

Network: both hosts are on the environment's allowlist (Nov 24). Polite: one request at a time, small pause.
"""
import argparse
import collections
import datetime as dt
import json
import re
import string
import time
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SEEDS = {
    "en": ["gta 6", "gta 6 how", "gta 6 how to", "is gta 6", "does gta 6", "can you", "gta 6 best", "gta 6 where",
           "gta 6 when", "gta 6 why", "gta 6 what", "gta 6 cheats", "gta 6 money", "gta 6 map", "gta 6 ps5",
           "gta 6 online", "gta 6 price", "gta 6 update", "gta 6 how to get", "gta 6 how to make", "gta 6 where to find",
           "gta 6 where is", "gta 6 can you", "gta 6 is there", "gta 6 how many", "gta 6 radio", "gta 6 secret", "gta 6 easter egg",
           "gta 6 pc"] + [f"gta 6 {c}" for c in string.ascii_lowercase],
    "es": ["gta 6", "gta 6 como", "gta 6 cuando", "gta 6 donde", "gta 6 trucos", "gta 6 dinero", "gta 6 mapa",
           "gta 6 precio", "gta 6 online", "gta 6 mejor", "gta 6 para pc"] + [f"gta 6 {c}" for c in "abcdefghilmnopqrstv"],
}  # Dec 23 (owner: track GTA 6 on PC, decision pc-coverage-dec23): fixed PC seeds "gta 6 pc" / "gta 6 para pc"
STOP = {"gta", "6", "vi", "the", "a", "in", "to", "is", "of", "for", "and", "on", "how", "what", "when", "where", "does",
        "can", "you", "de", "el", "la", "en", "y", "como", "cuando", "donde", "que", "para", "con", "los", "las", "un",
        "una", "es", "6?", "do", "i", "my", "it", "are", "with", "game"}


def _get(url):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (search-demand research)"})
    with urllib.request.urlopen(req, timeout=15) as r:
        return json.loads(r.read().decode("utf-8", "ignore"))


def google(q, lang):
    gl = "us" if lang == "en" else "mx"
    data = _get("https://suggestqueries.google.com/complete/search?client=firefox&hl=" + lang + "&gl=" + gl
                + "&q=" + urllib.parse.quote(q))
    return data[1] if isinstance(data, list) and len(data) > 1 else []


def bing(q, lang):
    mkt = "en-US" if lang == "en" else "es-MX"  # osjson.aspx answers 204 (empty); qsonhs.aspx returns the suggestions
    data = _get("https://api.bing.com/qsonhs.aspx?type=cb&mkt=" + mkt + "&q=" + urllib.parse.quote(q))
    out = []
    for block in (data.get("AS") or {}).get("Results") or []:
        out += [s.get("Txt", "") for s in block.get("Suggests") or []]
    return [q2 for q2 in out if q2.strip().lower() != q.strip().lower()]


def collect(lang, pause=0.25):
    """{query: score}: higher when it ranks near the top and shows up for several seeds/engines."""
    score = collections.Counter()
    for seed in SEEDS[lang]:
        for engine in (google, bing):
            try:
                rows = engine(seed + " ", lang)
            except Exception:  # noqa: BLE001 - one failed seed must not stop the run
                rows = []
            for rank, q in enumerate(rows[:10]):
                q = re.sub(r"\s+", " ", q.lower()).strip()
                if re.search(r"\bgta ?(6|vi)\b", q):
                    score[q] += 10 - rank
            time.sleep(pause)
    return score


import html as _html
import unicodedata

SITE = Path(__file__).resolve().parent.parent.parent / "vicereplay-site"
# Nov 30 (owner: "an English page must not satisfy a Spanish requirement ... natural Spanish terms (carros, coches,
# autos, garajes, cocheras)"): words that mean the same thing to a searcher, per language, folded to one token.
SYNONYMS = {
    "es": {"carro": "car", "coche": "car", "auto": "car", "automovil": "car", "vehiculo": "car", "carros": "car",
           "coches": "car", "autos": "car", "vehiculos": "car", "garaje": "garage", "garajes": "garage",
           "cochera": "garage", "cocheras": "garage", "dinero": "money", "plata": "money", "lana": "money",
           "truco": "cheat", "trucos": "cheat", "clave": "cheat", "claves": "cheat", "codigo": "cheat",
           "codigos": "cheat", "casa": "house", "casas": "house", "propiedad": "house", "propiedades": "house",
           "mapa": "map", "ubicacion": "where", "ubicaciones": "where", "encontrar": "where", "conseguir": "get",
           "obtener": "get", "robados": "stolen", "robado": "stolen", "robar": "steal", "vender": "sell",
           "venta": "sell", "tienda": "store", "tiendas": "store", "ropa": "clothes", "zapatos": "shoes",
           "tenis": "shoes", "tatuaje": "tattoo", "tatuajes": "tattoo", "cajero": "atm", "cajeros": "atm",
           # Dec 23 (pc-coverage-dec23): Mexico searches "gta 6 computadora"; our page says PC (/es/guias/gta-6-pc/)
           "computadora": "pc"},
    "en": {"cars": "car", "vehicle": "car", "vehicles": "car", "garages": "garage", "cheats": "cheat",
           "codes": "cheat", "code": "cheat", "houses": "house", "property": "house", "properties": "house",
           "find": "where", "location": "where", "locations": "where", "stores": "store", "shop": "store",
           "shops": "store", "clothing": "clothes", "shoe": "shoes", "tattoos": "tattoo", "atms": "atm",
           "selling": "sell", "stealing": "steal"},
}


def fold(text):
    """Lower case, no accents (cómo = como), letters/digits only."""
    t = unicodedata.normalize("NFKD", text.lower())
    return "".join(c for c in t if not unicodedata.combining(c))


# Dec 23 (pc-coverage-dec23): a Spanish text that asks for a password ("gta 6 contraseña computadora") means the
# IN-GAME laptop, never GTA 6 on PC, so its "computadora" is not folded to "pc" (it stays a GAP / map-candidate route)
PASSWORD_WORDS = {"contrasena", "contrasenas", "clave", "claves", "password", "passwords"}


def tokens(text, lang):
    syn = SYNONYMS.get(lang, {})
    words = re.findall(r"[a-z0-9$]+", fold(text))
    if lang == "es" and PASSWORD_WORDS & set(words):
        syn = {k: v for k, v in syn.items() if v != "pc"}
    out = set()
    for w in words:
        w = syn.get(w, w)
        if lang == "en" and len(w) > 3 and w.endswith("s") and not w.endswith("ss"):
            w = syn.get(w[:-1], w[:-1])
        if lang == "es":
            m = re.match(r"^(\w+(?:ar|er|ir))(?:los|las|lo|la|les|le|se)$", w)   # venderlos -> vender
            if m:
                w = syn.get(m.group(1), m.group(1))
            elif len(w) > 4 and w.endswith("s"):
                w = syn.get(w[:-1], w[:-1])
        out.add(w)
    return out


def _page_text(html_text):
    """(title + h1, description) of a built page."""
    t = re.search(r"<title>(.*?)</title>", html_text, re.S)
    d = re.search(r'<meta name="description" content="([^"]*)"', html_text)
    h = re.search(r"<h1[^>]*>(.*?)</h1>", html_text, re.S)
    clean = lambda x: _html.unescape(re.sub(r"<[^>]+>", " ", x.group(1))) if x else ""
    return clean(t) + " " + clean(h), clean(d)


# hubs and utility pages list many topics but answer none: they never count as covering a search
NOT_ANSWERS = {"/", "/es/", "/guides/", "/es/guias/", "/privacy/", "/es/privacidad/", "/terms/", "/contact/", "/es/contacto/", "/links/",
               "/about/", "/es/acerca/"}


def our_pages(site=None):
    """[(path, lang, tokens)] for every indexable page, read from the BUILT site (what is really live) when the
    checkout exists, else from the guide JSONs + titles in tools/site_guides.py. Language from the path (/es/)."""
    site = Path(site) if site else SITE
    pages, seen = [], set()
    if (site / "sitemap.xml").exists():
        for sm in ("sitemap.xml", "sitemap-es.xml"):
            f = site / sm
            if not f.exists():
                continue
            for loc in re.findall(r"<loc>https://vicereplay\.com(/[^<]*)</loc>", f.read_text()):
                if loc in NOT_ANSWERS or loc.rstrip("/").count("/") == 0:
                    continue
                page = site / loc.strip("/") / "index.html"
                if not page.exists():
                    continue
                if loc in seen:
                    continue
                seen.add(loc)
                lang = "es" if loc.startswith("/es/") else "en"
                head, desc = _page_text(page.read_text(errors="ignore"))
                slug = tokens(loc.replace("-", " ").replace("/", " "), lang)
                pages.append((loc, lang, (slug, slug | tokens(head, lang), tokens(desc, lang))))
        if pages:
            return pages
    for f in (ROOT / "site" / "guides").glob("*.json"):
        g = json.loads(f.read_text())
        lang = "es" if g.get("lang") == "es" else "en"
        base = "es/guias" if lang == "es" else "guides"
        slug = tokens(g["slug"].replace("-", " "), lang)
        pages.append((f"/{base}/{g['slug']}/", lang, (slug, slug | tokens(g.get("title", ""), lang),
                                                       tokens(g.get("desc", ""), lang))))
    src = (ROOT / "tools" / "site_guides.py").read_text()
    for m in re.finditer(r'guide\("([a-z0-9-]+)", "([^"]+)",\s*\n?\s*"([^"]+)"', src):
        slug = tokens(m.group(1).replace("-", " "), "en")
        pages.append((f"/guides/{m.group(1)}/", "en", (slug, slug | tokens(m.group(2), "en"), tokens(m.group(3), "en"))))
    return pages


def keywords(q, lang="en"):
    return [w for w in tokens(q, lang) if w not in STOP and len(w) > 1]


def best_match(q, pages, lang="en"):
    """(page, fraction of the query's key words in its slug/title/H1), ONLY among pages in the query's own language: an
    English page never covers a Spanish search. Whole words after accent folding, plurals and synonyms, never
    substrings. A word only in the meta description counts half (the page mentions it; it isn't about it).
    Ties: more words in the slug, then the shorter path."""
    kw = keywords(q, lang)
    if not kw:
        return None, 1.0
    best, key = None, (-1, -1, 0)
    for path, plang, (slug, head, desc) in pages:
        if plang != lang:
            continue
        frac = sum(1 if w in head else 0.5 if w in desc else 0 for w in kw) / len(kw)
        k = (frac, sum(1 for w in kw if w in slug), -len(path))
        if k > key:
            best, key = path, k
    return (best, key[0]) if key[0] > 0 else (None, 0.0)


ES_WORDS = {"donde", "como", "cuando", "que", "se", "para", "con", "del", "los", "las", "una", "tendra", "podra", "puede",
            "jugar", "precio", "preventa", "sale", "salio", "fecha", "lanzamiento", "dinero", "trucos", "mapa", "carros",
            "coches", "autos", "casas", "comprar", "vender", "conseguir", "mejor", "mejores", "personajes", "requisitos",
            "descargar", "gratis", "cuanto", "cuantos", "hay", "esta", "es", "y", "el", "la", "en", "de", "ubicacion"}
EN_WORDS = {"how", "where", "when", "what", "release", "date", "price", "buy", "order", "pre", "find", "get", "best",
            "the", "is", "to", "does", "can", "you", "many", "much", "cost", "songs", "list", "open", "set", "left",
            "online", "shirt", "download", "free", "requirements", "characters", "cars", "money", "map"}


def query_lang(q, market):
    """The language the searcher typed in. Spanish-market autocomplete also returns English phrases ("gta 6 price"):
    those are English needs, answered by an English page, never a reason for a Spanish page."""
    w = set(re.findall(r"[a-z0-9]+", fold(q))) - {"gta", "6", "vi"}
    if re.search(r"[ñ¿¡]|[áéíóú]", q.lower()):
        return "es"
    es, en = len(w & ES_WORDS), len(w & EN_WORDS)
    if market == "es" and en > es:
        return "en"
    if market == "en" and es > en:
        return "es"
    return market


def classify(q, pages, lang):
    """COVERED / PARTLY / GAP for the query's language, plus the other language's best page as a hint only."""
    page, frac = best_match(q, pages, lang)
    other = "en" if lang == "es" else "es"
    opage, ofrac = best_match(q, pages, other) if lang == "es" else (None, 0.0)
    verdict = "COVERED" if frac >= 0.99 else "PARTLY" if frac >= 0.5 else "GAP"
    return {"verdict": verdict, "page": page, "frac": round(frac, 2),
            "other_lang_page": opage if ofrac >= 0.99 and verdict != "COVERED" else None}


def report(langs=("en", "es"), top=60):
    pages = our_pages()
    today = dt.date.today().isoformat()
    lines = [f"# GTA 6 search demand ({today}, `python -m studio.search_demand`)", "",
             "Google + Bing autocomplete (US English, Mexico Spanish). Score = rank weight summed across seeds and engines:",
             "a rough popularity order, not search volume. COVERED = a page IN THE SAME LANGUAGE has every key word (accents,",
             "plurals and synonyms folded: carros/coches/autos, garajes/cocheras); an English page never covers a Spanish search; GAP = page idea.", ""]
    gaps_all = []
    for lang in langs:
        score = collect(lang)
        rows = score.most_common(top)
        lines += [f"## {'English' if lang == 'en' else 'Spanish'}: top {len(rows)} searches", "",
                  "| # | Search | Score | Our page |", "|---|---|---|---|"]
        for i, (q, s) in enumerate(rows, 1):
            qlang = query_lang(q, lang)
            c = classify(q, pages, qlang)
            mark = (f"COVERED {c['page']}" if c["verdict"] == "COVERED" else
                    f"partly {c['page']}" if c["verdict"] == "PARTLY" else "**GAP**")
            if c["other_lang_page"]:
                mark += f" (only in English: {c['other_lang_page']})"
            if qlang != lang:
                mark += f" [typed in {'English' if qlang == 'en' else 'Spanish'}: matched to {qlang.upper()} pages]"
            if c["verdict"] == "GAP":
                gaps_all.append((qlang, q, s))
            lines.append(f"| {i} | {q} | {s} | {mark} |")
        lines.append("")
    lines += ["## Gaps (no page answers these yet), most searched first", ""]
    lines += [f"- [{lang}] {q} ({s})" for lang, q, s in sorted(gaps_all, key=lambda x: -x[2])]
    out = ROOT / "content" / "learn" / f"search-demand-{today}.md"
    out.write_text("\n".join(lines) + "\n")
    return out, gaps_all


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--lang", choices=["en", "es"])
    a = ap.parse_args()
    path, gaps = report((a.lang,) if a.lang else ("en", "es"))
    print(path)
    for lang, q, s in sorted(gaps, key=lambda x: -x[2])[:25]:
        print(f"GAP [{lang}] {q} ({s})")
