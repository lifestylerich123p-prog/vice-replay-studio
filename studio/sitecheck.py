"""Website check (owner Nov 28 #7, "automated website maintenance"): free, local, read-only audit of the built site
(../vicereplay-site) and the map pins. Deterministic: no AI, no paid calls.

    python -m studio.sitecheck          # PROBLEMS (fix before publishing) + WARNINGS; exit 1 when there are problems
    python -m studio.sitecheck --live   # also: home, Spanish home, sitemap and 5 sitemap pages answer 200 (uptime)

Checks: internal links and images resolve; one canonical per page and its target exists; hreflang targets exist and
point back; sitemap URLs exist and every indexable page is listed; title, meta description and viewport present, no
duplicate titles; JSON-LD parses; Amazon links are direct amazon.com links with tag vicereplay-20 on a page carrying
the disclosure; target=_blank links have rel=noopener; scripts only from our site or Cloudflare's beacon; no
secret-looking strings in published files; no claim a video fact-check cut (content/learn/cut-claims.json); site checkout clean (rollback = its git history); map pins use a known
category and 2+ sources unless the place is printed on Rockstar's official map. Freshness (pre-launch wording, deal
prices, expired deal pages) stays in studio.site_stale. Result: content/learn/sitecheck.json (the daily report reads it).
"""
import html
import json
import os
import re
import subprocess
import sys
import urllib.parse
from pathlib import Path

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


def check_site(site=SITE):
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
    for url, doc in pages.items():
        redirect = url.startswith("/v/") or 'http-equiv="refresh"' in doc
        noindex = re.search(r'<meta name="robots" content="[^"]*noindex', doc) is not None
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
        if not re.search(r'<meta name="description" content="[^"]+', doc):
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
        n = len({src for src in inbound.get(u, set()) if not src.startswith("/v/")})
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
    sm = site / "sitemap.xml"
    listed = set()
    if not sm.exists():
        problems.append("sitemap.xml missing")
    else:
        for loc in re.findall(r"<loc>(.*?)</loc>", sm.read_text()):
            path = loc.strip()[len(DOMAIN):] or "/"
            listed.add(path)
            if not exists(site, path):
                problems.append(f"sitemap lists a missing page: {loc}")
        for url in sorted(indexable - listed):
            warnings.append(f"indexable page not in sitemap.xml: {url}")
    cut = ROOT / "content" / "learn" / "cut-claims.json"  # claims a video fact-check had to drop
    phrases = [c["phrase"] for c in json.loads(cut.read_text()).get("claims", [])] if cut.exists() else []
    for url, doc in pages.items():
        text = html.unescape(re.sub(r"<[^>]+>", " ", doc)).lower()
        for ph in phrases:
            if ph.lower() in text:
                problems.append(f"cut claim still on the site: {ph!r} on {url} (content/learn/cut-claims.json)")
        # owner Nov 29: "we tested it" only next to a generated test line (studio.sources.tested_line, which needs a
        # complete record: platform, version, date, prerequisites, action, result, our footage, limitations)
        if SAYS_TESTED.search(text) and not re.search(r"(tested by vice replay on|probado por vice replay en) \S", text):
            problems.append(f"says we tested something but shows no first-hand test record: {url}")
    # Impl 002.3 #4 (Dec 6): a claim a video removed (episode claims_removed) can't stay on the page that video links to
    from . import sources as _src
    for ep_file in sorted((ROOT / "episodes").glob("*.json")):
        try:
            ep = json.loads(ep_file.read_text())
        except ValueError:
            continue
        if ep.get("claims_removed"):
            problems.extend(f"{ep_file.stem}: {p}" for p in _src.site_claim_problems(ep, site=site))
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


def live(n=5):
    import urllib.request
    paths = ["/", "/es/", "/sitemap.xml"]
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
        except OSError as e:
            bad.append(f"{p} failed: {str(e)[:80]}")
    return len(paths), bad


def main(argv=None):
    import datetime as dt
    argv = sys.argv[1:] if argv is None else argv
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
