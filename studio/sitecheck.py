"""Website check (owner Nov 28 #7, "automated website maintenance"): free, local, read-only audit of the built site
(../vicereplay-site) and the map pins. Deterministic: no AI, no paid calls.

    python -m studio.sitecheck          # PROBLEMS (fix before publishing) + WARNINGS; exit 1 when there are problems
    python -m studio.sitecheck --live   # also: home, Spanish home, sitemap and 5 sitemap pages answer 200 (uptime)

Checks: internal links and images resolve; one canonical per page and its target exists; hreflang targets exist and
point back; sitemap URLs exist and every indexable page is listed; title, meta description and viewport present, no
duplicate titles. Dec 23 (upgrade scan round 2): #fragment jump links reach an id (SEO-3); sitemap.xml + sitemap-es.xml
list only indexable, self-canonical pages, and a language pair names itself and an x-default (SEO-6, warnings); the
EN/ES switcher link doesn't count as a link in (SEO-1); noindex pages need no description (SEO-4). Also: JSON-LD
parses; Amazon links are direct amazon.com links with tag vicereplay-20 on a page carrying
the disclosure; target=_blank links have rel=noopener; scripts only from our site or Cloudflare's beacon; no
secret-looking strings in published files; no claim a video fact-check cut (content/learn/cut-claims.json); site checkout clean (rollback = its git history); map pins use a known
category and 2+ sources unless the place is printed on Rockstar's official map. Dec 6 independent audit (owner, "prevent
recurrence"): expired dated items (data-ends), update-frequency claims ("updated every day"), offer/event dates already
passed in present tense, sale-event wording after the event, contradictory specs (SPEC_RULES: one figure, one platform,
one wording), Spanish chrome (logo stays in /es/, no English labels) and sitemap/visible/structured dates; the same page
checks run on the live time-sensitive pages (--live) and on every public sitemap page in studio.monitor's daily run.
Freshness of data files (pre-launch wording, deal re-check age, expired deal pages) stays in studio.site_stale.
Result: content/learn/sitecheck.json (the daily report reads it).
"""
import functools
import html
import json
import os
import re
import subprocess
import sys
import urllib.parse
from pathlib import Path

from . import csp
from . import sources as _src
from .sources import SAYS_TESTED

ROOT = Path(__file__).resolve().parent.parent
SITE = Path(os.environ.get("VICEREPLAY_SITE") or ROOT.parent / "vicereplay-site")
PINS = ROOT / "site" / "map-pins.json"
OUT = ROOT / "content" / "learn" / "sitecheck.json"
DOMAIN = "https://vicereplay.com"
TAG = "vicereplay-20"
SCRIPT_HOSTS = {"static.cloudflareinsights.com"}
SECRET = re.compile(r"AIza[0-9A-Za-z_\-]{35}|(?<![A-Za-z0-9])sk-[A-Za-z0-9_\-]{20,}|ghp_[A-Za-z0-9]{36}|gh[ousr]_[A-Za-z0-9]{36}"
                    r"|-----BEGIN [A-Z ]*PRIVATE KEY|\"refresh_token\"\s*:|\bEAA[A-Za-z0-9]{40,}")
DISCLOSURE = ("Amazon Associate", "afiliado de Amazon")


def url_of(rel):
    """Site path of a file: index.html -> /, guides/x/index.html -> /guides/x/, 404.html -> /404.html."""
    rel = rel.replace(os.sep, "/")
    if rel == "index.html":
        return "/"
    if rel.endswith("/index.html"):
        return "/" + rel[: -len("index.html")]
    return "/" + rel


def exists(site, path):
    path = urllib.parse.unquote(path.split("#")[0].split("?")[0])
    if not path or path == "/":
        return (site / "index.html").exists()
    p = site / path.lstrip("/")
    return (p / "index.html").exists() if path.endswith("/") else (p.is_file() or (p / "index.html").exists())


def _internal(href, page_url):
    """Site path for an internal link, None for external/mailto/anchors."""
    href = html.unescape(href.strip())
    if not href or href.startswith(("#", "mailto:", "tel:", "javascript:", "data:")):
        return None
    if href.startswith(DOMAIN):
        return href[len(DOMAIN):] or "/"
    if href.startswith(("http://", "https://", "//")):
        return None
    if href.startswith("/"):
        return href
    return urllib.parse.urljoin(page_url, href)  # relative link


def _licensing():
    """{"hold": bool, "pages": [...]}: hold = a request is still awaiting a written answer (permission not granted)."""
    try:
        r = json.loads((ROOT / "rights" / "licensing-requests.json").read_text())
    except (OSError, ValueError):
        return {}
    hold = any(not q.get("permission_granted") for q in r.get("requests", []))
    return {"hold": hold, "pages": (r.get("commercial_baseline") or {}).get("affiliate_pages")}


def _merchants():
    try:
        return json.load(open(os.environ.get("AFFILIATES_FILE") or ROOT / "site" / "affiliates.json")).get("merchants", {})
    except (OSError, ValueError):
        return {}


def _merchant_links(doc):
    """(merchant, host, <a> tag) for every link to a merchant's affiliate domain (Amazon only when tagged)."""
    hosts = {h: m for m, info in _merchants().items() for h in info.get("link_domains", [])}
    out = []
    for tag in re.findall(r"<a\s[^>]*>", doc):
        mh = re.search(r'href="(https?://[^"]+)"', tag)
        if not mh:
            continue
        h = html.unescape(mh.group(1))
        host = (urllib.parse.urlparse(h).hostname or "").lower()
        m = hosts.get(host)
        if m == "amazon" and "tag=" not in h:
            continue
        if m:
            out.append((m, host, tag))
    return out


def _unapproved_hosts(doc):
    try:
        cfg = json.loads(Path(os.environ.get("AFFILIATES_FILE") or ROOT / "site" / "affiliates.json").read_text())
    except (OSError, ValueError):
        return []
    bad = set(cfg.get("unapproved_link_hosts", []))
    ok = {h for m in cfg.get("merchants", {}).values() if m.get("enabled") for h in m.get("link_domains", [])}
    found = []
    for href in re.findall(r'<a\s[^>]*href="(https?://[^"]+)"', doc):
        host = (urllib.parse.urlparse(html.unescape(href)).hostname or "").lower()
        if host in bad and host not in ok and host not in found:
            found.append(host)
    return found


def _other_affiliate(doc):
    """A non-Amazon affiliate link counts like a tagged Amazon link for the licensing-hold rules."""
    import types
    for m, host, tag in _merchant_links(doc):
        if m != "amazon":
            return types.SimpleNamespace(start=lambda i=doc.find(tag): i)
    return None


RAZER_ASSET_HOSTS = ("razer.com", "razerzone.com", "rzr.to", "a9yw.net", "impact.com", "impactradius.com",
                     "impactradius-event.com", "sjv.io", "pxf.io", "evyy.net")
RAZER_FORBIDDEN = re.compile(
    r"(?i)\bcoupons?\b|promo(tional)? codes?|discount codes?|\d+\s?% off|cup[oó]n(es)?|c[oó]digos? de descuento|"
    r"official (razer )?(partner|reseller|retailer|store)|authori[sz]ed (razer )?(partner|dealer|reseller|retailer)|"
    r"razer[- ]approved|endorsed by razer|socio oficial|distribuidor autorizado")


def _razer_compliance(url, doc):
    """Owner Nov 30 (Razer contract): text links only (no Razer/Impact images, iframes, scripts, pixels or embedded
    content on ANY page); Razer links only on the allowed gear pages, only while studio.affiliate.razer_gate passes,
    only Impact-generated URLs, and never next to coupon/discount-code or official-representation wording."""
    out = []
    for tagname, src in re.findall(r'<(img|iframe|script|embed|object|link|source|video|audio)\b[^>]*?\s(?:src|href|data|srcset)="(https?://[^"\s]+)', doc):
        host = (urllib.parse.urlparse(html.unescape(src)).hostname or "").lower()
        if any(host == h or host.endswith("." + h) for h in RAZER_ASSET_HOSTS):
            out.append(f"Razer/Impact <{tagname}> on {url}: {host} (text links only: no images, iframes, scripts or pixels)")
    rlinks = [tag for m, host, tag in _merchant_links(doc) if m == "razer"]
    if not rlinks:
        return out
    try:
        from . import affiliate
        info = _merchants().get("razer") or {}
        ok, why = affiliate.razer_gate(info)
    except Exception as e:  # noqa: BLE001 - a broken gate must never let links through
        info, ok, why = {}, False, [f"gate error: {e}"]
    if url not in affiliate.RAZER_ALLOWED_PAGES:
        out.append(f"Razer link on {url}: only {', '.join(affiliate.RAZER_ALLOWED_PAGES)} may carry them (owner Nov 30)")
    if not ok:
        out.append(f"Razer link on {url} while the activation gate is closed: {'; '.join(why)}")
    approved = {info.get("tracking_url")} | {e.get("url") for k, e in (info.get("links") or {}).items()
                                            if affiliate.razer_link_ok(k, info)}
    for tag in rlinks:
        href = html.unescape((re.search(r'href="([^"]+)"', tag) or [None, ""])[1])
        if href not in approved:
            out.append(f"Razer link on {url} isn't an Impact-generated URL we recorded: {href[:80]}")
    for a in re.findall(r'(?s)<a\s[^>]*data-merchant="razer"[^>]*>(.*?)</a>', doc):  # Razer policy: never "official"
        if re.search(r"(?i)\boficial|\bofficial", re.sub(r"<[^>]+>", " ", a)):
            out.append(f"Razer link text on {url} uses 'official' (Razer policy: no language that suggests representing Razer)")
    text = re.sub(r"<[^>]+>", " ", re.sub(r"(?s)<(script|style)\b.*?</\1>", " ", doc))
    bad = RAZER_FORBIDDEN.search(text)
    if bad:
        out.append(f"page with Razer links uses {bad.group(0)!r} on {url} (no coupons/discount codes or official-representation claims)")
    return out


def verification_problems(home_doc, cfg_file=None):
    """Owner Dec 1: every tag in site/site-verification.json must be in the homepage <head> as plain HTML."""
    try:
        tags = [t["tag"] for t in json.loads(Path(cfg_file or ROOT / "site" / "site-verification.json").read_text())["homepage_meta"]]
    except (OSError, ValueError, KeyError):
        return []
    head = home_doc.split("</head>", 1)[0] if "</head>" in home_doc else ""
    return [f"site verification tag missing from the homepage <head>: {t}" for t in tags if t not in head]


# --- Dec 6 independent audit (owner, "prevent recurrence"): expired dated items, stale relative dates and
# update-frequency claims, contradictory specs, Spanish chrome regressions, sitemap dates. Runs on the built site and,
# with --live, on the time-sensitive public pages (LIVE_ALWAYS).
_MON = ["january", "february", "march", "april", "may", "june", "july", "august", "september", "october", "november",
        "december"]
_MES = ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto", "septiembre", "octubre", "noviembre",
        "diciembre"]
UPDATE_CLAIM = re.compile(  # how often a PAGE changes; a channel tagline ("GTA 6 every day") is not a page claim
    r"\b(?:updated|refreshed|checked|reviewed)\s+(?:every\s+day|each\s+day|daily)\b"
    r"|\b(?:prices?|deals?|offers?)\s+(?:change|update)s?\s+(?:every\s+day|daily)\b"
    r"|\bsome\s+(?:may|might)\s+still\s+be\s+live\b"
    r"|\b(?:actualizad[oa]s?|revisad[oa]s?)\s+(?:cada\s+d[ií]a|todos\s+los\s+d[ií]as|a\s+diario|diariamente)\b"
    r"|\b(?:precios|ofertas)\s+(?:cambian|se\s+actualizan)\s+(?:cada\s+d[ií]a|a\s+diario|todos\s+los\s+d[ií]as)\b"
    r"|\balgunas?\s+(?:podr[ií]an|pueden)\s+seguir\s+(?:activas?|vigentes?)\b", re.I)
UNTIL_EN = re.compile(r"\b(?:until|through|ends?|ending)\s+(?:(?:mon|tues|wednes|thurs|fri|satur|sun)day,?\s+)?"
                      r"(jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*\.?\s+(\d{1,2})\b(?:,?\s+(\d{4}))?", re.I)
UNTIL_ES = re.compile(r"\b(?:hasta\s+el|termina\s+el|vence\s+el)\s+(?:(?:lunes|martes|mi[eé]rcoles|jueves|viernes|"
                      r"s[aá]bado|domingo)\s+)?(\d{1,2})\s+de\s+(" + "|".join(_MES) + r")(?:\s+de\s+(\d{4}))?", re.I)
PAST_TENSE = re.compile(r"\b(?:ran|ended|lasted|was|were|had|expired|terminó|duró|fue|fueron|estuvo|estaba|ven[ií]a|"
                        r"inclu[ií]a|included with (?:purchases|pre-?orders)|compras hechas)\b", re.I)
SALE_EVENT = re.compile(r"\b(?:black\s+friday|cyber\s+monday)\b", re.I)
NOW_WORDS = re.compile(r"\b(?:today|tonight|right\s+now|this\s+week(?:end)?|on\s+now|live\s+now|hoy|ahora\s+mismo|"
                       r"esta\s+semana|este\s+fin\s+de\s+semana)\b(?!['’])", re.I)
# one figure, one platform, one wording (Dec 6: "212 GB" is PlayStation's "clear at least" figure for PS5; the Xbox
# Store's listing data says about 210 GB): add a rule here when another spec gets quoted across pages
SPEC_RULES = [
    {"figure": "212", "platform": re.compile(r"ps5|playstation", re.I),
     "other": re.compile(r"\bxbox\b|series\s+[xs]\b|\bpc\b", re.I),
     "bad": re.compile(r"\b212\s*gb\s+(?:install|download|file|game)\b(?!\s+(?:space|room))"
                       r"|\b(?:install|download|file|game)\s+size\s+(?:is|of)\s+(?:about\s+|around\s+|roughly\s+)?212"
                       r"|\bup\s+to\s+212|\bhasta\s+212|\b(?:pesa|ocupa)\s+(?:unos\s+|alrededor\s+de\s+|aproximadamente\s+)?212"
                       r"|\bdescarga\s+de\s+212|\b212\s*gb\s+(?:on|en)\s+(?:all|every|todas|cualquier)", re.I),
     "rule": "212 GB is PlayStation's 'clear at least' figure for PS5 (Xbox Store data: about 210 GB)"},
]
EN_CHROME = {"Work with us", "Contact", "Terms", "Privacy", "News", "Guides", "GTA 6 map", "Gear", "🎁 Gifts", "All our links",
             "Tracker", "About us", "Related guides", "By the Vice Replay team", "Sources", "Quick answers",
             "On this page", "GTA 6 every day, in under a minute", "All gear picks", "Gear for GTA 6 (affiliate links)",
             "Related", "Watch more", "Watch this on YouTube →"}
ES_CHROME = {"Fuentes", "Respuestas rápidas", "En esta página", "Guías relacionadas", "Por el equipo de Vice Replay"}
LIVE_ALWAYS = ["/guides/gta-6-launch-live/", "/es/guias/gta-6-lanzamiento-en-vivo/", "/guides/gta-6-deals/",
               "/es/guias/ofertas-gta-6/", "/gear/", "/es/equipo/"]


def today_et():
    import datetime as dt
    from zoneinfo import ZoneInfo
    return dt.datetime.now(ZoneInfo("America/New_York")).date()


def _date(year, month, day, today):
    import datetime as dt
    try:
        d = dt.date(int(year) if year else today.year, month, int(day))
        if not year and (d - today).days > 180:  # "until Nov 30" read in January means last year's
            d = d.replace(year=d.year - 1)
        elif not year and (today - d).days > 180:  # "until Jan 5" read in December means next year's
            d = d.replace(year=d.year + 1)
    except ValueError:
        return None
    return d


def _sale_week_over(today):
    import datetime as dt
    nov1 = dt.date(today.year, 11, 1)
    thanksgiving = nov1 + dt.timedelta(days=(3 - nov1.weekday()) % 7 + 21)
    return today > thanksgiving + dt.timedelta(days=4) or today.month < 11  # after Cyber Monday


def _visible(doc):
    import datetime as dt
    m = re.search(r'<p class="meta">(.*?)</p>', doc, re.S)
    line = html.unescape(re.sub(r"<[^>]+>", " ", m.group(1))) if m else ""
    for rx, months, order in ((r"(?:Updated|Last reviewed)\s+([A-Za-z]+)\s+(\d{1,2}),\s+(\d{4})", _MON, "mdy"),
                              (r"(?:Actualizado el|Revisado el)\s+(\d{1,2})\s+de\s+([a-zé]+)\s+de\s+(\d{4})", _MES, "dmy")):
        g = re.search(rx, line, re.I)
        if g:
            mon, day = (g[1], g[2]) if order == "mdy" else (g[2], g[1])
            if mon.lower() in months:
                return dt.date(int(g[3]), months.index(mon.lower()) + 1, int(day)).isoformat()
    return None


def _text(doc):
    doc = re.sub(r"(?s)<script.*?</script>|<style.*?</style>", " ", doc)
    return html.unescape(re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", doc)))


def _hidden_text(doc):
    """Text people see outside the page body: the title, search/social descriptions and the FAQ answers in the
    structured data (Dec 6: /gear/'s og:description still said 'the 212 GB download' after the body was fixed)."""
    parts = re.findall(r"(?s)<title>(.*?)</title>", doc)
    parts += re.findall(r'<meta (?:name|property)="(?:description|og:title|og:description|twitter:title|'
                        r'twitter:description)" content="([^"]*)"', doc)
    for block in re.findall(r'(?s)<script type="application/ld\+json">(.*?)</script>', doc):
        for t in re.findall(r'"(?:text|description)"\s*:\s*"((?:[^"\\]|\\.)*)"', block):
            try:
                parts.append(json.loads(f'"{t}"'))
            except ValueError:
                parts.append(t)
    return html.unescape(" ".join(p.strip().rstrip(".") + "." for p in parts if p.strip()))


def content_problems(url, doc, today=None):
    """Problems in one page's HTML: expired dated items, stale relative dates or update claims, contradictory
    specs, language chrome. Used on the built site (check_site) and on live pages (live)."""
    today = today or today_et()
    out = []
    if url.startswith("/v/") or 'http-equiv="refresh"' in doc:
        return out
    for d in re.findall(r'data-ends="(\d{4}-\d{2}-\d{2})"', doc):
        if d < today.isoformat():
            out.append(f"expired dated item still on {url} (ended {d}): rebuild the site, tools/site_guides.py drops it")
    text = _text(doc).rstrip().rstrip(".") + ". " + _hidden_text(doc)
    for s in re.split(r"(?<=[.!?])\s+|\s[→·]\s", text):
        m = UPDATE_CLAIM.search(s)
        if m:
            out.append(f"update-frequency claim on {url}: {m.group(0)!r} (say the date it was last reviewed instead)")
        if not PAST_TENSE.search(s):
            for rx, es in ((UNTIL_EN, False), (UNTIL_ES, True)):
                for g in rx.finditer(s):
                    if es:
                        d = _date(g[3], _MES.index(g[2].lower()) + 1, g[1], today)
                    else:
                        d = _date(g[3], [m[:3] for m in _MON].index(g[1].lower()[:3]) + 1, g[2], today)
                    if d and d < today:
                        out.append(f"offer/event date already passed on {url}: {g.group(0)!r} ({d.isoformat()})")
        if SALE_EVENT.search(s) and NOW_WORDS.search(s) and _sale_week_over(today):
            out.append(f"present-tense sale-event wording after the event on {url}: {s.strip()[:90]!r}")
        for r in SPEC_RULES:
            if r["figure"] not in s:
                continue
            if r["bad"].search(s) or (r["other"].search(s) and not r["platform"].search(s)):
                out.append(f"contradictory spec on {url}: {s.strip()[:110]!r} ({r['rule']})")
    lang = (re.search(r'<html lang="([^"]+)"', doc) or [None, ""])[1]
    es = lang.startswith("es")
    brand = re.search(r'<a class="brand" href="([^"]*)"', doc)
    if brand and es and not brand[1].startswith("/es/"):
        out.append(f"Spanish page logo leaves /es/ on {url}: href={brand[1]!r}")
    if brand and not es and brand[1].startswith("/es/"):
        out.append(f"English page logo points to /es/ on {url}")
    wrong = EN_CHROME if es else ES_CHROME
    seen = set()
    own = re.sub(rf'(?s)<header class="top [a-z]+" lang="{"en" if es else "es"}">.*?</header>', "", doc)   # /404.html carries both menus
    for m in re.finditer(r"(?s)<(a|h2|h3|summary|button|label)\b[^>]*>(.*?)</\1>", own):
        t = html.unescape(re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", m[2]))).strip()
        if t in wrong and t not in seen:
            seen.add(t)
            out.append(f"{'English' if es else 'Spanish'} label {t!r} on {'Spanish' if es else 'English'} page {url}")
    meta = re.search(r'<p class="meta">(.*?)</p>', doc, re.S)
    if meta and es and re.search(r"\b(?:Updated|Last reviewed|By the Vice Replay team|Newest update)\b", meta[1]):
        out.append(f"English date line on Spanish page {url}")
    return list(dict.fromkeys(out))


def date_problems(pages, site, today=None):
    """Sitemap dates: never in the future, never older than the page's own dateModified; the page's visible
    'Updated'/'Last reviewed' date never newer than its structured data."""
    today = (today or today_et()).isoformat()
    out = []
    mods = {}
    for url, doc in pages.items():
        m = re.search(r'"dateModified"\s*:\s*"(\d{4}-\d{2}-\d{2})', doc)
        if m:
            mods[url] = m[1]
            shown = _visible(doc)
            if shown and shown > m[1]:
                out.append(f"{url} shows {shown} but its structured data says dateModified {m[1]}")
    for name in ("sitemap.xml", "sitemap-es.xml"):
        f = Path(site) / name
        if not f.exists():
            continue
        for loc, lm in re.findall(r"<loc>(.*?)</loc>\s*<lastmod>(\d{4}-\d{2}-\d{2})", f.read_text()):
            path = loc.strip()[len(DOMAIN):] or "/"
            if lm > today:
                out.append(f"{name} lastmod in the future for {path}: {lm}")
            elif path in mods and lm < mods[path]:
                out.append(f"{name} lastmod {lm} for {path} is older than the page's dateModified {mods[path]}")
    return out


def _strings(o):
    if isinstance(o, str):
        yield o
    elif isinstance(o, dict):
        for v in o.values():
            yield from _strings(v)
    elif isinstance(o, list):
        for v in o:
            yield from _strings(v)


def public_data(site):
    """Dec 22 (audit F6): [(url, text)] for the public non-HTML text files: the search indexes (js/*.json, all their
    strings) and the RSS feeds (feed.xml), which carry guide and answer text outside any page."""
    out = []
    for f in sorted(list(site.glob("js/*.json")) + list(site.rglob("feed.xml"))):
        if ".git" in f.parts or not f.is_file():
            continue
        raw = f.read_text(errors="ignore")
        if f.suffix == ".json":
            try:
                raw = " | ".join(_strings(json.loads(raw)))
            except ValueError:
                pass  # not JSON after all: read it as text
        out.append((url_of(str(f.relative_to(site))), raw))
    return out


@functools.lru_cache(maxsize=8)
def _pin_ids(doc):
    """Dec 23 (round 2 review): the #fragments a map page's script resolves: the ids (and `old` aliases) of the pins in
    the page's own pin data (<script id="vrpins">, built from site/map-pins.json; vr-map.js and vr-map-v2.js read
    exactly this). No map or unreadable pin data = none resolve (the script stops), so those links are reported."""
    if 'id="vrmap"' not in doc:
        return frozenset()
    m = re.search(r'<script[^>]*\bid="vrpins"[^>]*>(.*?)</script>', doc, re.S)
    try:
        pins = json.loads(m.group(1)).get("pins", []) if m else []
    except (ValueError, AttributeError):
        return frozenset()
    out = set()
    for p in pins if isinstance(pins, list) else []:
        if isinstance(p, dict):
            out.update(str(i) for i in [p.get("id")] + list(p.get("old") or []) if i)
    return frozenset(out)


def check_site(site=SITE, today=None):
    problems, warnings = [], []
    pages = {}
    for f in sorted(site.rglob("*.html")):
        rel = str(f.relative_to(site))
        if rel.startswith(".git"):
            continue
        pages[url_of(rel)] = f.read_text(errors="ignore")
    if Path(site).resolve() == Path(SITE).resolve():  # owner Dec 1: ownership tags stay in the real homepage <head>
        problems += verification_problems(pages.get("/", ""))
    titles = {}
    canon = {}
    inbound = {}  # Nov 29: internal links pointing at each page (orphans / weakly linked pages)
    alts = {}
    indexable = set()
    # Dec 23 (upgrade scan round 2 SEO-3): ids per page and every jump link (#fragment), checked after the loop;
    # SEO-6: which pages are noindex or redirect stubs, for the sitemap entries
    ids, jumps, noindexed, stubs = {}, [], set(), set()
    for url, doc in pages.items():
        redirect = url.startswith("/v/") or 'http-equiv="refresh"' in doc
        noindex = re.search(r'<meta name="robots" content="[^"]*noindex', doc) is not None
        if redirect:
            stubs.add(url)
        if noindex:
            noindexed.add(url)
        # Dec 23 (round 2 review): browsers jump only to an id or an <a name> anchor, never to <meta name> or inputs
        ids[url] = {html.unescape(i) for i in re.findall(r'\sid="([^"]+)"', doc) + re.findall(r'<a\s[^>]*\bname="([^"]+)"', doc)}
        if not redirect and not noindex:  # Nov 29 Spanish discovery audit: the page's language matches its section
            lang = (re.search(r'<html lang="([^"]+)"', doc) or [None, ""])[1]
            if not lang.startswith("es" if url.startswith("/es/") or url == "/es" else "en"):
                problems.append(f"<html lang=\"{lang}\"> doesn't match the section of {url}")
        for attr, href in re.findall(r'\s(href|src)="([^"]*)"', doc):
            path = _internal(href, url)
            if path and not exists(site, path):
                problems.append(f"broken link {url} -> {href}")
            elif path and attr == "href":
                key = urllib.parse.unquote(path.split("#")[0].split("?")[0])
                key = key if key.endswith("/") or "." in key.rsplit("/", 1)[-1] else key + "/"
                if key != url:
                    inbound.setdefault(key, set()).add(url)
                if "#" in path:
                    jumps.append((url, href, key or url, path.split("#", 1)[1]))
            elif attr == "href" and html.unescape(href.strip()).startswith("#") and len(href.strip()) > 1:
                jumps.append((url, href, url, html.unescape(href.strip())[1:]))  # a jump within the same page
        for mname, host, tag in _merchant_links(doc):  # Nov 29: Razer stays off until its Impact agreement is verified
            info = _merchants().get(mname) or {}
            if not info.get("enabled"):
                problems.append(f"{info.get('name', mname)} affiliate link on {url} while that merchant is disabled "
                                f"(site/affiliates.json status {info.get('status', '?')}): {host}")
            if "sponsored" not in (re.search(r'rel="([^"]*)"', tag) or [None, ""])[1]:
                problems.append(f"affiliate link without rel=\"sponsored\" on {url}: {host}")
        problems += _razer_compliance(url, doc)  # owner Nov 30: Razer contract rules, checked on every page
        if any(m == "gamestop" for m, h, t in _merchant_links(doc)):  # prepared Nov 30: off until approved + verified
            from . import affiliate as _aff
            gok, gwhy = _aff.gamestop_gate(_merchants().get("gamestop") or {})
            if not gok:
                problems.append(f"GameStop link on {url} while its gate is closed: {'; '.join(gwhy)}")
            if url not in _aff.GAMESTOP_ALLOWED_PAGES:
                problems.append(f"GameStop link on {url}: only {', '.join(_aff.GAMESTOP_ALLOWED_PAGES)} may carry them")
        for host in _unapproved_hosts(doc):  # Nov 29: no tracking links for programs we aren't approved in
            problems.append(f"affiliate network link for an unapproved program on {url}: {host} "
                            "(site/affiliates.json unapproved_link_hosts; e.g. Newegg via Rakuten is on hold)")
        amz_tagged = re.search(r'href="https?://(www\.)?amazon\.com/[^"]*tag=', doc)
        other = _other_affiliate(doc)
        if other:  # owner Nov 29: the general disclosure sits before the first non-Amazon affiliate link
            dg = re.search(r"(?i)may earn a commission from qualifying purchases|puede ganar una comisión por compras", doc)
            if not dg or dg.start() > other.start():
                problems.append(f"non-Amazon affiliate link without the general disclosure before it on {url}")
        tagged = amz_tagged or other
        if tagged and not redirect:  # Nov 29 licensing hold: no NEW commercial uses of official imagery or the map
            lic = _licensing()
            if lic.get("hold") and 'id="vrmap"' in doc:
                problems.append(f"affiliate links next to the official map on {url} (licensing pending: rights/licensing-requests.json)")
            elif lic.get("hold") and lic.get("pages") is not None and url not in lic["pages"]:
                problems.append(f"new page with affiliate links {url}: not in the Nov 29 baseline while licensing is pending "
                                "(rights/licensing-requests.json); add it only after the owner decides")
        tagged = amz_tagged
        if tagged:  # Nov 29 affiliate audit: the required disclosure comes BEFORE the first affiliate link
            disc = re.search(r"(?i)as an amazon associate i earn from qualifying purchases|como afiliado de amazon", doc)
            if not disc:
                problems.append(f"affiliate links without the Amazon Associates disclosure on {url}")
            elif disc.start() > tagged.start():
                warnings.append(f"Amazon disclosure comes after the first affiliate link on {url} (put it first)")
        for href in re.findall(r'<a\s[^>]*href="(https?://[^"]*(?:amazon\.|amzn\.)[^"]*)"', doc):
            h = html.unescape(href)
            if "/gp/help/" in h:  # Amazon's own help/policy pages (privacy page): information, not an affiliate link
                continue
            if not re.match(r"https://(www\.)?amazon\.com/", h):
                problems.append(f"affiliate link not a direct amazon.com link on {url}: {h[:80]}")
            elif f"tag={TAG}" not in h:
                problems.append(f"Amazon link without tag={TAG} on {url}: {h[:80]}")
            if not any(d in doc for d in DISCLOSURE):
                problems.append(f"Amazon link without the affiliate disclosure on {url}")
        for tag in re.findall(r"<a\s[^>]*target=\"_blank\"[^>]*>", doc):
            if "noopener" not in tag:
                warnings.append(f"target=_blank without rel=noopener on {url}")
                break
        for src in re.findall(r'<script[^>]*\ssrc="([^"]+)"', doc):
            host = urllib.parse.urlparse(src).hostname
            if host and host not in SCRIPT_HOSTS and not src.startswith(DOMAIN):
                problems.append(f"script from an unexpected host on {url}: {src[:80]}")
        for block in re.findall(r'<script type="application/ld\+json">(.*?)</script>', doc, re.S):
            try:
                json.loads(block)
            except ValueError:
                problems.append(f"structured data (JSON-LD) does not parse on {url}")
        problems += csp.problems(url, doc)  # Dec 27 security review
        if redirect or url == "/404.html":
            continue
        if 'name="viewport"' not in doc:
            problems.append(f"no viewport meta (mobile) on {url}")
        t = re.search(r"<title>(.*?)</title>", doc, re.S)
        if not t:
            problems.append(f"no <title> on {url}")
        else:
            title = html.unescape(t.group(1).strip())
            titles.setdefault(title, []).append(url)
            if len(title) > 70:
                warnings.append(f"title over 70 characters on {url} ({len(title)})")
        # Dec 23 (upgrade scan round 2 SEO-4): a noindex page (the /e/ event stubs) never shows in search results, so a
        # missing description there is noise (19 of 28 warnings); indexable pages are checked as before
        if not noindex and not re.search(r'<meta name="description" content="[^"]+', doc):
            warnings.append(f"no meta description on {url}")
        cs = re.findall(r'<link rel="canonical" href="([^"]+)"', doc)
        if len(cs) != 1:
            problems.append(f"{len(cs)} canonical tags on {url}")
        elif not cs[0].startswith(DOMAIN) or not exists(site, cs[0][len(DOMAIN):]):
            problems.append(f"canonical of {url} points to a missing page: {cs[0]}")
        else:
            canon[url] = cs[0][len(DOMAIN):] or "/"
        alts[url] = re.findall(r'<link rel="alternate" hreflang="([\w-]+)" href="([^"]+)"', doc)
        if not noindex and canon.get(url) == url:
            indexable.add(url)
    weak = []
    for u in sorted(indexable):
        # Dec 23 (upgrade scan round 2 SEO-1): the page's own language pair (its hreflang targets: the EN/ES switcher
        # link) doesn't count as a link in; /answers/ and the /map/<category>/ pages passed only because of it
        own = {h[len(DOMAIN):] or "/" for _, h in alts.get(u, []) if h.startswith(DOMAIN)}
        n = len({src for src in inbound.get(u, set()) if not src.startswith("/v/") and src not in own})
        if u != "/" and n <= 2:
            weak.append((n, u))
            warnings.append(f"{'orphan' if n == 0 else 'weakly linked'} page ({n} internal link{'s' if n != 1 else ''} in): {u}")
    for title, urls in titles.items():
        if len(urls) > 1:
            warnings.append(f"duplicate title on {len(urls)} pages: {title[:60]} ({', '.join(urls[:3])})")
    for url, pairs in alts.items():
        for lang, href in pairs:
            if not href.startswith(DOMAIN):
                problems.append(f"hreflang {lang} on {url} is not an absolute vicereplay.com URL: {href}")
                continue
            target = href[len(DOMAIN):] or "/"
            if not exists(site, target):
                problems.append(f"hreflang {lang} on {url} points to a missing page: {href}")
            elif lang != "x-default" and target != url and target in alts and canon.get(url) == url:
                if not any(h == DOMAIN + url for _, h in alts[target]):
                    problems.append(f"hreflang not reciprocal: {url} -> {target} (no link back)")
    for home, other in (("/", "/es/"), ("/es/", "/")):  # Dec 8 search audit: the homepages had no hreflang pair
        if home in alts and other in alts and not any(lang != "x-default" and h == DOMAIN + other for lang, h in alts[home]):
            problems.append(f"homepage {home} has no hreflang link to {other}")
    # Dec 23 (upgrade scan round 2 SEO-6): an indexable page in a language pair names itself and an x-default too
    # (Google ignores a cluster without the self-reference); page() writes all three today, this keeps it that way
    for url in sorted(u for u in alts if u in indexable and alts[u]):
        if not any(lang == "x-default" for lang, _ in alts[url]):
            warnings.append(f"hreflang on {url} has no x-default")
        if not any(lang != "x-default" and h == DOMAIN + url for lang, h in alts[url]):
            warnings.append(f"hreflang on {url} doesn't name the page itself")
    # Dec 23 (upgrade scan round 2 SEO-3): a jump link (#id) whose target page has no such id opens at the top. Pages
    # whose script reads the hash resolve it themselves: on the map pages (id="vrmap") only pin ids (_pin_ids), on the
    # gear advisor its platform keys; "#top" is the top by the HTML standard.
    for f in sorted(site.glob("js/search-*.json")):  # the search results link answers (#faq, #<slug>) and map pins too
        try:
            items = json.loads(f.read_text()).get("items", [])
        except (ValueError, AttributeError):
            continue
        for it in items:
            u = it[3] if isinstance(it, list) and len(it) > 3 and isinstance(it[3], str) else ""
            if u.startswith("/") and "#" in u:
                jumps.append((url_of(str(f.relative_to(site))), u, urllib.parse.unquote(u.split("#")[0].split("?")[0]),
                              u.split("#", 1)[1]))
    seen = set()
    for url, href, target, frag in jumps:
        frag = urllib.parse.unquote(frag)
        doc = pages.get(target)
        if (url, href) in seen or doc is None or not frag or frag.lower() == "top" or frag in ids.get(target, ()):
            continue
        seen.add((url, href))
        # Dec 23 (round 2 review): the whole map page was exempt, so a broken heading jump (#some-h2) into the map
        # guides was never reported; now only the pin ids its script resolves are
        if "gear-advisor.js" in doc or frag in _pin_ids(doc):
            continue
        warnings.append(f"broken jump link {url} -> {href}: no id {frag!r} on {target}")
    listed = set()
    for name in ("sitemap.xml", "sitemap-es.xml"):  # Dec 23 (upgrade scan round 2 SEO-6): the Spanish sitemap too
        sm = site / name
        if not sm.exists():
            if name == "sitemap.xml":
                problems.append("sitemap.xml missing")
            elif any(u.startswith("/es/") for u in indexable):
                warnings.append("sitemap-es.xml missing (the Spanish sitemap submitted in Search Console)")
            continue
        here = set()
        for loc in re.findall(r"<loc>(.*?)</loc>", sm.read_text()):
            path = loc.strip()[len(DOMAIN):] or "/"
            here.add(path)
            if not exists(site, path):
                problems.append(f"sitemap lists a missing page: {loc}" if name == "sitemap.xml"
                                else f"{name} lists a missing page: {loc}")
                continue
            # SEO-6: a listed page must be one search engines may index, under its own URL
            key = path if path in pages else (path.rstrip("/") + "/" if path.rstrip("/") + "/" in pages else None)
            if key in stubs:
                warnings.append(f"{name} lists a redirect stub: {path}")
            elif key in noindexed:
                warnings.append(f"{name} lists a noindex page: {path}")
            elif key and canon.get(key) != key:
                warnings.append(f"{name} lists {path}, whose canonical is {canon.get(key) or 'missing'}")
            if name == "sitemap-es.xml" and not path.startswith("/es/"):
                warnings.append(f"sitemap-es.xml lists a page outside /es/: {path}")
        if name == "sitemap.xml":
            listed = here
            for url in sorted(indexable - listed):
                warnings.append(f"indexable page not in sitemap.xml: {url}")
        else:
            for url in sorted(u for u in indexable - here if u.startswith("/es/")):
                warnings.append(f"indexable Spanish page not in sitemap-es.xml: {url}")
    cut = ROOT / "content" / "learn" / "cut-claims.json"  # claims a video fact-check had to drop
    # the phrase plus its recorded paraphrases/translations ("variants"): a page can carry the cut claim in other words
    # (Dec 7: the Moses line was live as "right next to his garage" / "junto a su taller", never as the key phrase)
    entries = _src.cut_entries(cut)  # a claim reopened by the Nov 28 rule (studio.sources.reopened) is no longer cut
    phrases = [p for c in entries for p in [c["phrase"], *(c.get("variants") or [])] if p]
    # Dec 22 (audits F1, F6): matched by studio.sources.cut_hits: page and phrase normalized the same way (bold numbers,
    # line breaks, nbsp, curly quotes, accents) and an entry's optional "keywords" catch other wordings (strict rule:
    # one 3+ word keyword, or 2 of them within 200 characters); the search indexes and feeds are public text too
    for url, doc in list(pages.items()) + public_data(site):
        for ph in _src.cut_hits(doc, phrases, entries):
            problems.append(f"cut claim still on the site: {ph!r} on {url} (content/learn/cut-claims.json)")
    for url, doc in pages.items():
        text = html.unescape(re.sub(r"<[^>]+>", " ", doc)).lower()
        # owner Nov 29: "we tested it" only next to a generated test line (studio.sources.tested_line, which needs a
        # complete record: platform, version, date, prerequisites, action, result, our footage, limitations)
        if SAYS_TESTED.search(text) and not re.search(r"(tested by vice replay on|probado por vice replay en) \S", text):
            problems.append(f"says we tested something but shows no first-hand test record: {url}")
    # Impl 002.3 #4 (Dec 6): a claim a video removed (episode claims_removed) can't stay on the page that video links to
    for ep_file in sorted((ROOT / "episodes").glob("*.json")):
        try:
            ep = json.loads(ep_file.read_text())
        except ValueError:
            continue
        if ep.get("claims_removed"):
            problems.extend(f"{ep_file.stem}: {p}" for p in _src.site_claim_problems(ep, site=site))
    for url, doc in pages.items():  # Dec 6 audit: dated items, relative dates, specs, language chrome
        problems += content_problems(url, doc, today)
    problems += date_problems(pages, site, today)
    for f in site.rglob("*"):
        if f.is_file() and ".git" not in f.parts and f.suffix in (".html", ".js", ".json", ".xml", ".txt", ".css"):
            if SECRET.search(f.read_text(errors="ignore")):
                problems.append(f"secret-looking string in a published file: {f.relative_to(site)}")
    return {"pages": len(pages), "indexable": len(indexable), "sitemap": len(listed), "weakly_linked": weak,
            "problems": problems, "warnings": warnings}


def check_pins(pins_file=PINS):
    out = []
    data = json.loads(pins_file.read_text())
    cats = {c["id"] for c in data.get("cats", [])}
    for p in data.get("pins", []):
        name = p.get("en", {}).get("t") or p.get("at")
        if p.get("cat") not in cats:
            out.append(f"map pin {name}: unknown category {p.get('cat')}")
        src = p.get("src") or []
        official = any("Rockstar" in s for s in src)
        if len(src) < 2 and not official:
            out.append(f"map pin {name}: {len(src)} source(s), needs 2+ guides (or move it to unconfirmed)")
        if not p.get("es", {}).get("t"):
            out.append(f"map pin {name}: no Spanish text")
        if re.search("[<>]", json.dumps([src, p.get("en"), p.get("es")], ensure_ascii=False)):
            out.append(f"map pin {name}: < or > in its text (pin text is plain, never markup)")
    return out


def checkout_state(site=SITE):
    try:
        dirty = subprocess.run(["git", "-C", str(site), "status", "--porcelain"], capture_output=True, text=True,
                               timeout=30).stdout.strip()
        head = subprocess.run(["git", "-C", str(site), "rev-parse", "--short=12", "HEAD"], capture_output=True,
                              text=True, timeout=30).stdout.strip()
    except (OSError, subprocess.SubprocessError):
        return None, "site checkout: git not readable"
    return head, (f"site checkout has uncommitted changes ({len(dirty.splitlines())} file(s)): publish or discard them"
                  if dirty else None)


def live(n=5, today=None):
    import urllib.request
    paths = ["/", "/es/", "/sitemap.xml"] + LIVE_ALWAYS
    try:
        with urllib.request.urlopen(DOMAIN + "/sitemap.xml", timeout=30) as r:
            locs = re.findall(r"<loc>(.*?)</loc>", r.read().decode(errors="ignore"))
        step = max(1, len(locs) // n)
        paths += [loc[len(DOMAIN):] for loc in locs[::step][:n]]
    except OSError:
        pass
    bad = []
    for p in paths:
        try:
            with urllib.request.urlopen(urllib.request.Request(DOMAIN + p, headers={"User-Agent": "sitecheck"}),
                                        timeout=30) as r:
                if r.status != 200:
                    bad.append(f"{p} answered {r.status}")
                elif p.endswith("/"):  # Dec 6 audit: the public page itself, not only our build
                    bad += content_problems(p, r.read().decode(errors="ignore"), today)
        except OSError as e:
            bad.append(f"{p} failed: {str(e)[:80]}")
    return len(paths), bad


def main(argv=None):
    import datetime as dt
    argv = sys.argv[1:] if argv is None else argv
    # Dec 23 (lesson L-topicscan-help-scans): --help or an unknown option prints the usage and changes nothing
    if any(a.startswith("-") and a not in ("--live",) for a in argv or ()):
        print(__doc__)
        raise SystemExit(0 if any(a in ("-h", "--help") for a in argv) else 2)
    r = check_site()
    r["warnings"] += check_pins()
    head, dirty = checkout_state()
    r["site_commit"] = head
    if dirty:
        r["warnings"].append(dirty)
    if "--live" in argv:
        n, bad = live()
        r["live_checked"], r["live_failed"] = n, bad
        r["problems"] += [f"live: {b}" for b in bad]
    r["checked_at"] = dt.datetime.now().isoformat(timespec="minutes")
    OUT.write_text(json.dumps(r, indent=1, ensure_ascii=False))
    print(f"Website: {r['pages']} pages, {r['indexable']} indexable, {r['sitemap']} in sitemap, commit {head}"
          + (f", live {r['live_checked'] - len(r['live_failed'])}/{r['live_checked']} OK" if "live_checked" in r else ""))
    for p in r["problems"]:
        print("PROBLEM", p)
    for w in r["warnings"][:40]:
        print("warn", w)
    if len(r["warnings"]) > 40:
        print(f"... {len(r['warnings']) - 40} more warnings in {OUT.relative_to(ROOT)}")
    print(f"{len(r['problems'])} problem(s), {len(r['warnings'])} warning(s)")
    return 1 if r["problems"] else 0


if __name__ == "__main__":
    sys.exit(main())
