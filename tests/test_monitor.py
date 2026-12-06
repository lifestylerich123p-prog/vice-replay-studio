"""studio.monitor: quick/daily checks with a fake site, and the one-issue open/close logic (owner Nov 30)."""
from studio import monitor as M

SITEMAP = (b'<?xml version="1.0"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'
           b'<url><loc>https://vicereplay.com/a/</loc></url><url><loc>https://vicereplay.com/es/a/</loc></url></urlset>')
PAGE_A = (b'<html><head><link rel="alternate" hreflang="en" href="https://vicereplay.com/a/">'
          b'<link rel="alternate" hreflang="es" href="https://vicereplay.com/es/a/"></head>'
          b'<body><a href="/b/">b</a><img src="/img/x.webp"></body></html>')
PAGE_ES = (b'<html><head><link rel="alternate" hreflang="en" href="https://vicereplay.com/b/">'
           b'<link rel="alternate" hreflang="es" href="https://vicereplay.com/es/a/"></head><body></body></html>')


def site(down=(), slow=()):
    def fetch(url, method="GET", timeout=20):
        path = url.replace("https://vicereplay.com", "")
        if path in down:
            return 404, 50, b"", url
        ms = 9000 if path in slow else 80
        body = {"/robots.txt": b"User-agent: *\nAllow: /\nSitemap: https://vicereplay.com/sitemap.xml\n",
                "/sitemap.xml": SITEMAP, "/sitemap-es.xml": SITEMAP, "/a/": PAGE_A, "/es/a/": PAGE_ES}.get(path)
        if body is None:
            body = b"x" * 2000 if path.endswith(".js") else b"<html></html>"
        return 200, ms, body, url
    return fetch


def test_quick_ok_and_critical_on_map_down():
    assert M.run("quick", site())["ok"]
    r = M.run("quick", site(down={"/guides/gta-6-map-leonida-places/"}))
    assert not r["ok"] and r["critical"] == 1


def test_noncritical_slow_is_a_warning():
    r = M.run("quick", site(slow={"/gear/"}))
    assert r["ok"] and any("slow" in p["what"] for p in r["problems"])


def test_daily_finds_broken_link_and_unpaired_language():
    r = M.run("daily", site(down={"/img/x.webp"}), ssl_fn=lambda: 60, domain_fn=lambda: 300, hop=GOOD_HOP)
    whats = " | ".join(p["what"] for p in r["problems"])
    assert "/img/x.webp" in whats
    assert "doesn't link back" in whats or "not a sitemap page" in whats
    assert r["daily"]["ssl_days_left"] == 60 and r["ok"]


def test_ssl_and_domain_expiry_thresholds():
    r = M.run("daily", site(), ssl_fn=lambda: 3, domain_fn=lambda: 10, hop=GOOD_HOP)
    assert r["critical"] >= 2 and not r["ok"]


def test_issue_opened_once_and_closed_on_recovery():
    calls = []
    state = {"open": []}

    def api(method, path, token, body=None):
        calls.append((method, path))
        if method == "GET":
            return state["open"]
        if method == "POST" and path.endswith("/issues"):
            state["open"] = [{"number": 7}]
        if method == "PATCH":
            state["open"] = []
        return {}
    bad = {"ok": False, "mode": "quick", "t": "2026-11-30T12:00:00+00:00",
           "problems": [{"level": "critical", "what": "/ returned 503"}]}
    good = {"ok": True, "mode": "quick", "t": "2026-11-30T12:15:00+00:00", "problems": []}
    assert M.sync_issue(bad, "site-down", "o/r", "t", api) == "opened"
    assert M.sync_issue(bad, "site-down", "o/r", "t", api) == "unchanged"     # never a second issue
    assert M.sync_issue(good, "site-down", "o/r", "t", api) == "closed"
    assert sum(1 for m, p in calls if m == "POST" and p.endswith("/issues")) == 1


def test_functional_label_opens_on_failure_only():
    state = {"open": []}

    def api(method, path, token, body=None):
        if method == "GET":
            return state["open"]
        if method == "POST" and path.endswith("/issues"):
            state["open"] = [{"number": 9}]
            assert "browser test" in body["title"]
        if method == "PATCH":
            state["open"] = []
        return {}
    bad = {"ok": False, "mode": "functional", "t": "2026-11-30T13:00:00+00:00",
           "problems": [{"level": "critical", "what": "map-en: only 3 markers drawn"}]}
    good = {"ok": True, "mode": "functional", "t": "2026-11-30T19:00:00+00:00", "problems": []}
    assert M.sync_issue(bad, "site-functional", "o/r", "t", api) == "opened"
    assert M.sync_issue(good, "site-functional", "o/r", "t", api) == "closed"


def GOOD_HOP(url):
    return (301, "https://vicereplay.com/")


def test_https_enforced_and_www_redirect():
    rows, probs = M.https_checks(GOOD_HOP)
    assert rows["https_enforced"] is True and not probs


def test_plain_http_served_is_critical_with_one_owner_link():
    rows, probs = M.https_checks(lambda u: (200, "") if u.startswith("http://") else (301, "https://vicereplay.com/"))
    assert rows["https_enforced"] is False
    assert probs[0]["level"] == "critical" and "Enforce HTTPS" in probs[0]["what"] and M.PAGES_SETTINGS in probs[0]["what"]


def test_unreachable_http_is_unavailable_not_a_failure():
    rows, probs = M.https_checks(lambda u: (0, "URLError: blocked"))
    assert str(rows["https_enforced"]).startswith("unavailable") and not probs


def test_mixed_content_detected():
    assert M.MIXED.search('<img src="http://example.com/a.png">')
    assert M.MIXED.search('<link rel="stylesheet" href="http://x.com/a.css">')
    assert not M.MIXED.search('<a href="http://example.com/">link</a>')   # a plain link is not mixed content



def test_daily_reports_expired_item_and_spanish_label_from_sitecheck():
    """Dec 6 audit: the daily monitor runs studio.sitecheck's page checks on every public sitemap page."""
    stale_en = PAGE_A.replace(b"<body>", b'<body><ul><li data-ends="2020-01-01">old event</li></ul>')
    es = PAGE_ES.replace(b"<html>", b'<html lang="es">').replace(b"<body>", b'<body><h2>Sources</h2>')
    base = site(down={"/img/x.webp"})

    def fetch(url, method="GET", timeout=20):
        path = url.replace("https://vicereplay.com", "")
        if path in ("/a/", "/es/a/"):
            return 200, 80, stale_en if path == "/a/" else es, url
        return base(url, method, timeout)
    r = M.run("daily", fetch, ssl_fn=lambda: 60, domain_fn=lambda: 300, hop=GOOD_HOP)
    whats = " | ".join(p["what"] for p in r["problems"])
    assert "expired dated item" in whats and "'Sources'" in whats
    assert r["daily"]["content_problems"] >= 2 and r["ok"]   # warnings: the site-check issue, not site-down
