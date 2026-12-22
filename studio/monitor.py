"""vicereplay.com monitoring with no AI session (owner Nov 30: "Use lightweight scheduled checks instead of unnecessary
continuous AI sessions ... Website uptime: every 5-15 minutes ... Broken links and critical website functions: daily").

    python -m studio.monitor                      # quick: key pages + map scripts + sitemaps + robots (status, time)
    python -m studio.monitor --mode daily         # + SSL days left, domain expiry (RDAP), sitemap/robots validity,
                                                  #   broken internal links/images on every sitemap page, EN/ES pairs,
                                                  #   expired dated items / stale dates / specs / ES labels (sitecheck)
    python -m studio.monitor --issue site-down --result monitor.json   # GitHub Actions: open/close ONE issue

Standard library only (runs in GitHub Actions every 15 minutes, see .github/workflows/), no secrets, no cookies, a
plain user agent, read-only GETs. Writes content/learn/monitor.json (or --out). Exit 1 when something CRITICAL fails
(home, map or progress page down, SSL < 7 days, domain < 14 days); warnings never fail the run. The GitHub issue (opened
on failure, closed on recovery) is what emails the owner, so an outage is reported within ~15 minutes, once.
"""
import argparse
import hashlib
import datetime as dt
import json
import os
import re
import socket
import ssl
import sys
import time
import urllib.error
import urllib.request
import xml.etree.ElementTree as ET
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urljoin, urlparse

SITE = "https://vicereplay.com"
HOST = "vicereplay.com"
UA = "ViceReplayMonitor/1.0 (+https://vicereplay.com)"
ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "content" / "learn" / "monitor.json"
CRITICAL_PATHS = ["/", "/es/", "/guides/gta-6-map-leonida-places/", "/es/guias/mapa-gta-6/", "/progress/",
                  "/es/progreso/", "/js/vr-map.js", "/js/leaflet.js"]
OTHER_PATHS = ["/gear/", "/es/equipo/", "/sitemap.xml", "/sitemap-es.xml", "/robots.txt"]
SLOW_MS = 4000
SSL_CRITICAL_DAYS, SSL_WARN_DAYS = 7, 21
DOMAIN_CRITICAL_DAYS, DOMAIN_WARN_DAYS = 14, 45
MAX_LINKS = 600


def fetch(url, method="GET", timeout=20):
    """(status, ms, body bytes or b'', final url). status 0 = network error (message in final url slot)."""
    t0 = time.monotonic()
    try:
        req = urllib.request.Request(url, method=method, headers={"User-Agent": UA})
        with urllib.request.urlopen(req, timeout=timeout) as r:
            body = r.read() if method == "GET" else b""
            return r.status, int((time.monotonic() - t0) * 1000), body, r.geturl()
    except urllib.error.HTTPError as e:
        return e.code, int((time.monotonic() - t0) * 1000), b"", url
    except Exception as e:  # noqa: BLE001 - timeouts, DNS, TLS: all mean "not reachable now"
        return 0, int((time.monotonic() - t0) * 1000), b"", f"{type(e).__name__}: {e}"[:160]


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *a, **k):
        return None


def first_hop(url, timeout=20):
    """(status, Location header) of ONE request, redirects not followed. status 0 = network error."""
    try:
        opener = urllib.request.build_opener(_NoRedirect)
        with opener.open(urllib.request.Request(url, headers={"User-Agent": UA}), timeout=timeout) as r:
            return r.status, r.headers.get("Location", "")
    except urllib.error.HTTPError as e:
        return e.code, e.headers.get("Location", "") if e.headers else ""
    except Exception as e:  # noqa: BLE001
        return 0, f"{type(e).__name__}: {e}"[:160]


PAGES_SETTINGS = "https://github.com/lifestylerich123p-prog/vicereplay-site/settings/pages"
MIXED = re.compile(r'(?:\bsrc|\bsrcset|\bdata|\bposter)="http://|<link[^>]+href="http://[^"]+\.css|url\(\s*["\']?http://', re.I)


def https_checks(hop=first_hop):
    """Owner Nov 30: HTTP -> HTTPS redirect, www -> apex, i.e. GitHub Pages 'Enforce HTTPS' is on (a site without it
    answers plain HTTP with 200). One direct link for the owner if it's off."""
    rows, problems = {}, []
    st, loc = hop(f"http://{HOST}/")
    rows["http_redirect"] = f"{st} -> {loc}"
    if st in (301, 308) and loc.startswith(f"https://{HOST}"):
        rows["https_enforced"] = True
    elif st == 0:
        rows["https_enforced"] = f"unavailable: {loc}"
    else:
        rows["https_enforced"] = False
        problems.append({"level": "critical", "what": f"plain HTTP is not redirected to HTTPS ({st} {loc or 'no Location'}): "
                         f"owner: open {PAGES_SETTINGS} and tick 'Enforce HTTPS'"})
    st, loc = hop(f"https://www.{HOST}/")
    rows["www_redirect"] = f"{st} -> {loc}"
    if st and not (st in (301, 308) and loc.startswith(f"https://{HOST}")):
        problems.append({"level": "warn", "what": f"https://www.{HOST}/ doesn't redirect to https://{HOST}/ ({st} {loc})"})
    return rows, problems


def check_pages(fetcher=fetch):
    rows, problems = [], []
    for path in CRITICAL_PATHS + OTHER_PATHS:
        status, ms, body, final = fetcher(SITE + path)
        crit = path in CRITICAL_PATHS
        rows.append({"path": path, "status": status, "ms": ms, "bytes": len(body)})
        if status != 200:
            problems.append({"level": "critical" if crit else "warn", "what": f"{path} returned {status or final}"})
        elif ms > SLOW_MS:
            problems.append({"level": "warn", "what": f"{path} slow: {ms} ms"})
        elif path.endswith(".js") and len(body) < 500:
            problems.append({"level": "critical", "what": f"{path} is nearly empty ({len(body)} bytes)"})
    return rows, problems


def ssl_days(host=HOST, port=443):
    ctx = ssl.create_default_context()
    with socket.create_connection((host, port), timeout=15) as s, ctx.wrap_socket(s, server_hostname=host) as t:
        na = t.getpeercert()["notAfter"]
    end = dt.datetime.strptime(na, "%b %d %H:%M:%S %Y %Z").replace(tzinfo=dt.timezone.utc)
    return (end - dt.datetime.now(dt.timezone.utc)).days


def domain_days(fetcher=fetch):
    status, _, body, final = fetcher(f"https://rdap.org/domain/{HOST}")
    if status != 200:
        raise RuntimeError(f"RDAP {status or final}")
    for ev in json.loads(body).get("events", []):
        if ev.get("eventAction") == "expiration":
            end = dt.datetime.fromisoformat(ev["eventDate"].replace("Z", "+00:00"))
            return (end - dt.datetime.now(dt.timezone.utc)).days
    raise RuntimeError("no expiration event in RDAP")


def sitemap_urls(xml_bytes):
    root = ET.fromstring(xml_bytes)
    return [e.text.strip() for e in root.iter() if e.tag.endswith("loc") and e.text]


class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links, self.alts = set(), {}

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "link" and a.get("rel") == "alternate" and a.get("hreflang") and a.get("href"):
            self.alts[a["hreflang"]] = a["href"]
        for k in ("href", "src"):
            v = a.get(k)
            if v and not v.startswith(("mailto:", "tel:", "javascript:", "#", "data:")):
                if tag == "link" and a.get("rel") in ("preconnect", "dns-prefetch"):
                    continue
                self.links.add(v)


def daily_checks(fetcher=fetch, ssl_fn=ssl_days, domain_fn=None, hop=first_hop):
    rows, problems = {}, []
    r2, p2 = https_checks(hop)
    rows.update(r2)
    problems += p2
    try:
        d = ssl_fn()
        rows["ssl_days_left"] = d
        if d < SSL_CRITICAL_DAYS:
            problems.append({"level": "critical", "what": f"SSL certificate expires in {d} days"})
        elif d < SSL_WARN_DAYS:
            problems.append({"level": "warn", "what": f"SSL certificate expires in {d} days (GitHub Pages renews it)"})
    except Exception as e:  # noqa: BLE001
        rows["ssl_days_left"] = f"unavailable: {e}"[:120]
    try:
        d = (domain_fn or (lambda: domain_days(fetcher)))()
        rows["domain_days_left"] = d
        if d < DOMAIN_CRITICAL_DAYS:
            problems.append({"level": "critical", "what": f"domain expires in {d} days: renew it (owner)"})
        elif d < DOMAIN_WARN_DAYS:
            problems.append({"level": "warn", "what": f"domain expires in {d} days"})
    except Exception as e:  # noqa: BLE001
        rows["domain_days_left"] = f"unavailable: {e}"[:120]
    status, _, robots, _ = fetcher(SITE + "/robots.txt")
    rtxt = robots.decode(errors="ignore")
    if status != 200 or "Sitemap:" not in rtxt or re.search(r"(?im)^disallow:\s*/\s*$", rtxt):
        problems.append({"level": "critical", "what": "robots.txt missing, without Sitemap lines, or blocking the whole site"})
    pages = []
    for sm in ("/sitemap.xml", "/sitemap-es.xml"):
        status, _, body, _ = fetcher(SITE + sm)
        try:
            urls = sitemap_urls(body) if status == 200 else []
        except ET.ParseError as e:
            urls = []
            problems.append({"level": "critical", "what": f"{sm} is not valid XML: {e}"})
        if status != 200 or not urls:
            problems.append({"level": "critical", "what": f"{sm} unreadable or empty ({status})"})
        off = [u for u in urls if urlparse(u).netloc != HOST]
        if off:
            problems.append({"level": "warn", "what": f"{sm} lists {len(off)} URL(s) on another host"})
        pages += urls
    pages = sorted(set(pages))
    rows["sitemap_pages"] = len(pages)
    targets, alts, broken_pages, mixed = {}, {}, [], []
    try:  # Dec 6 audit: the same page checks as studio.sitecheck (expired items, stale dates, specs, ES labels)
        from .sitecheck import content_problems
    except Exception:  # noqa: BLE001 - the monitor keeps running even if the shared checker can't load
        content_problems = None
    stale = []
    for u in pages:
        status, _, body, final = fetcher(u)
        if status != 200:
            broken_pages.append(f"{urlparse(u).path} ({status or final})")
            continue
        if content_problems:
            try:
                stale += content_problems(urlparse(u).path or "/", body.decode(errors="ignore"))
            except Exception:  # noqa: BLE001
                pass
        p = Links()
        try:
            p.feed(body.decode(errors="ignore"))
        except Exception:  # noqa: BLE001 - malformed HTML is checked by sitecheck, not here
            pass
        alts[u] = p.alts
        if MIXED.search(body.decode(errors="ignore")):
            mixed.append(urlparse(u).path)
        for link in p.links:
            full = urljoin(u, link)
            if urlparse(full).netloc == HOST:
                targets.setdefault(full.split("#")[0], urlparse(u).path)
    for u in broken_pages:
        problems.append({"level": "critical", "what": f"sitemap page down: {u}"})
    rows["content_problems"] = len(stale)
    for x in stale[:30]:
        problems.append({"level": "warn", "what": x})
    rows["mixed_content_pages"] = len(mixed)
    for u in mixed[:10]:
        problems.append({"level": "critical", "what": f"mixed content (an http:// resource on an https page): {u}"})
    bad = []
    for t, src in sorted(targets.items())[:MAX_LINKS]:
        if t in pages:
            continue
        status, _, _, final = fetcher(t, "HEAD")
        if status in (405, 403, 0):  # some hosts refuse HEAD: confirm with GET
            status, _, _, final = fetcher(t)
        if status >= 400 or status == 0:
            bad.append(f"{urlparse(t).path} ({status or final}) linked from {src}")
    rows["internal_targets_checked"] = min(len(targets), MAX_LINKS)
    for b in bad[:30]:
        problems.append({"level": "warn", "what": f"broken internal link/image: {b}"})
    unpaired = []
    for u, a in alts.items():
        for lang in ("en", "es"):
            href = a.get(lang)
            if not href or href == u:
                continue
            back = alts.get(href)
            if back is None:
                unpaired.append(f"{urlparse(u).path} -> {urlparse(href).path} (not a sitemap page)")
            elif u not in back.values():
                unpaired.append(f"{urlparse(u).path} -> {urlparse(href).path} (doesn't link back)")
    for x in unpaired[:20]:
        problems.append({"level": "warn", "what": f"hreflang pair not reciprocal: {x}"})
    return rows, problems


def run(mode="quick", fetcher=fetch, **kw):
    rows, problems = check_pages(fetcher)
    out = {"t": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"), "mode": mode, "pages": rows}
    if mode == "daily":
        d, p = daily_checks(fetcher, **kw)
        out["daily"] = d
        problems += p
    out["problems"] = problems
    out["critical"] = sum(1 for p in problems if p["level"] == "critical")
    out["ok"] = out["critical"] == 0
    return out


def gh(method, path, token, body=None):
    req = urllib.request.Request(f"https://api.github.com{path}", method=method,
                                 data=json.dumps(body).encode() if body is not None else None,
                                 headers={"Authorization": f"Bearer {token}", "Accept": "application/vnd.github+json",
                                          "User-Agent": UA, **({"Content-Type": "application/json"} if body else {})})
    with urllib.request.urlopen(req, timeout=30) as r:
        raw = r.read()
        return json.loads(raw) if raw else {}


ISSUE_TITLES = {"site-down": "site down", "site-check": "daily check problems",
                "site-functional": "a feature is broken (browser test)",
                "ops-heartbeat": "a scheduled job or handoff task did not run (studio.handoff heartbeat)",
                "backup-keys": "it could not start on an outage day (switch or YouTube keys; studio.keycheck)"}


UPDATE_ON_CHANGE = {"backup-keys"}  # labels whose open issue gets a comment when the problem list changes


def _stable(result):
    """The problems that matter, without the per-run link (which changes every run)."""
    return "\n".join(p["what"] for p in result["problems"] if p["level"] != "info")


def sync_issue(result, label, repo, token, api=gh, prefix="vicereplay.com"):
    """ONE open issue per label: open it on failure, comment once per state change, close it on recovery."""
    issues = api("GET", f"/repos/{repo}/issues?state=open&labels={label}&per_page=5", token)
    open_ = issues[0] if issues else None
    lines = "\n".join(f"- [{p['level']}] {p['what']}" for p in result["problems"]) or "- all checks passed"
    failing = (not result["ok"]) if label in ("site-down", "site-functional") else bool(result["problems"])
    if failing and not open_:
        api("POST", f"/repos/{repo}/issues", token, {
            "title": f"{prefix}: {ISSUE_TITLES.get(label, label)} ({result['t'][:16]}Z)",
            "labels": [label], "body": f"Automatic check ({result['mode']}) found:\n\n{lines}\n\nThis issue closes itself "
                                      "when the check passes again." + (
                                          "\n\n<!-- problems:" + hashlib.sha256(_stable(result).encode()).hexdigest()[:12]
                                          + " -->" if label in UPDATE_ON_CHANGE else "")})
        return "opened"
    if failing and open_ and label in UPDATE_ON_CHANGE:
        # the problem itself changed (e.g. the switch got fixed but a key expired): say so on the open issue, once
        mark = "<!-- problems:" + hashlib.sha256(_stable(result).encode()).hexdigest()[:12] + " -->"
        comments = api("GET", f"/repos/{repo}/issues/{open_['number']}/comments?per_page=100", token) or []
        last = next((c.get("body") or "" for c in reversed(comments) if "<!-- problems:" in (c.get("body") or "")),
                    open_.get("body") or "")
        if mark not in last:
            api("POST", f"/repos/{repo}/issues/{open_['number']}/comments", token,
                {"body": f"Changed at {result['t']}: now\n\n{lines}\n\n{mark}"})
            return "updated"
        return "unchanged"
    if not failing and open_:
        api("POST", f"/repos/{repo}/issues/{open_['number']}/comments", token,
            {"body": f"Recovered at {result['t']}: all checks pass."})
        api("PATCH", f"/repos/{repo}/issues/{open_['number']}", token, {"state": "closed"})
        return "closed"
    return "unchanged"


def main(argv=None):
    ap = argparse.ArgumentParser(prog="python -m studio.monitor", description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--mode", choices=["quick", "daily"], default="quick")
    ap.add_argument("--out", default=str(OUT))
    ap.add_argument("--issue", choices=["site-down", "site-check", "site-functional"])
    ap.add_argument("--result")
    a = ap.parse_args(argv)
    if a.issue:
        res = json.loads(Path(a.result).read_text())
        token, repo = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN"), os.environ.get("GITHUB_REPOSITORY")
        if not token or not repo:
            print("no GITHUB_TOKEN/GITHUB_REPOSITORY: issue step skipped")
            return 0
        print("issue:", sync_issue(res, a.issue, repo, token))
        return 0
    res = run(a.mode)
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    Path(a.out).write_text(json.dumps(res, indent=1) + "\n")
    print(f"{'OK' if res['ok'] else 'CRITICAL'} ({a.mode}): {len(res['pages'])} pages, "
          + ", ".join(f"{r['path']} {r['status']} {r['ms']}ms" for r in res["pages"][:4]) + " ...")
    for k, v in (res.get("daily") or {}).items():
        print(f"  {k}: {v}")
    for p in res["problems"]:
        print(f"  [{p['level']}] {p['what']}")
    return 0 if res["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
