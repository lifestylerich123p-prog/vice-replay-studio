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


# Dec 23 (upgrade scan MON-1): issues #7 and #9 were single 503s that cleared on the next run. One retry ~10 s later
# (injected sleep: tests never wait) before anything counts; a URL that fails twice is still reported on the same run.
def flaky(fail_times, status=503, base=None):
    """site() where each path in fail_times answers `status` that many times, then normally."""
    base = base or site()
    left = dict(fail_times)
    calls = []

    def fetch(url, method="GET", timeout=20):
        path = url.replace("https://vicereplay.com", "")
        calls.append((path, method, timeout))
        if left.get(path, 0) > 0:
            left[path] -= 1
            return status, 40, b"", url if status else "ConnectionResetError: reset"
        return base(url, method, timeout)
    fetch.calls = calls
    return fetch


def _sleeps():
    waits = []
    return waits, waits.append


def test_quick_critical_503_once_recovers_as_info_not_a_problem():
    waits, sleep = _sleeps()
    f = flaky({"/": 1})
    r = M.run("quick", f, sleep=sleep)
    assert r["ok"] and not r["problems"]
    assert r["info"] == ["/ recovered on retry (503, then 200)"]
    assert waits == [M.RETRY_WAIT_S]
    assert [c for c in f.calls if c[0] == "/"][-1][2] == M.RETRY_TIMEOUT_S   # the second try uses the shorter timeout


def test_quick_critical_503_twice_is_reported_on_the_same_run():
    waits, sleep = _sleeps()
    r = M.run("quick", flaky({"/": 2}), sleep=sleep)
    assert not r["ok"] and r["critical"] == 1 and "/ returned 503" in r["problems"][0]["what"]
    assert r["info"] == [] and waits == [M.RETRY_WAIT_S]


def test_one_wait_for_the_whole_batch_and_404_is_never_retried():
    waits, sleep = _sleeps()
    f = flaky({"/gear/": 1, "/es/": 1, "/progress/": 1})
    r = M.run("quick", f, sleep=sleep)
    assert r["ok"] and len(r["info"]) == 3 and waits == [M.RETRY_WAIT_S]
    waits, sleep = _sleeps()
    r = M.run("quick", site(down={"/gear/"}), sleep=sleep)
    assert waits == [] and any("/gear/ returned 404" in p["what"] for p in r["problems"])


def test_429_and_network_error_are_retried():
    for status, label in ((429, "429"), (0, "network error")):
        waits, sleep = _sleeps()
        r = M.run("quick", flaky({"/es/progreso/": 1}, status=status), sleep=sleep)
        assert r["ok"], status
        assert r["info"] == [f"/es/progreso/ recovered on retry ({label}, then 200)"]


def test_no_retry_once_the_run_is_out_of_time():
    """A real outage of slow timeouts: the job (5 min) must still write the result and open the issue."""
    waits, sleep = _sleeps()
    now = [0.0]

    def clock():
        return now[0]

    base = flaky({"/": 5})

    def slow(url, method="GET", timeout=20):
        now[0] += 20   # every request takes its whole timeout
        return base(url, method, timeout)
    r = M.run("quick", slow, sleep=sleep, clock=clock)
    assert waits == [] and not r["ok"] and r["info"] == []


def test_daily_sitemap_page_and_link_503_once_recover():
    """Exactly issues #7 (a sitemap page) and #9 (an image): 503 once, 200 ten seconds later -> no issue."""
    waits, sleep = _sleeps()
    f = flaky({"/es/a/": 1, "/img/x.webp": 1})
    r = M.run("daily", f, sleep=sleep, ssl_fn=lambda: 60, domain_fn=lambda: 300, hop=GOOD_HOP)
    whats = " | ".join(p["what"] for p in r["problems"])
    assert "sitemap page down" not in whats and "/img/x.webp" not in whats
    assert "/es/a/ recovered on retry (503, then 200)" in r["info"]
    assert "/img/x.webp recovered on retry (503, then 200)" in r["info"]
    assert r["ok"]


def test_daily_page_and_link_failing_twice_still_reported():
    waits, sleep = _sleeps()
    f = flaky({"/es/a/": 2, "/img/x.webp": 3})   # the image: HEAD 503, then retry HEAD 503 (+ GET fallback not needed)
    r = M.run("daily", f, sleep=sleep, ssl_fn=lambda: 60, domain_fn=lambda: 300, hop=GOOD_HOP)
    whats = " | ".join(p["what"] for p in r["problems"])
    assert "sitemap page down: /es/a/ (503)" in whats
    assert "broken internal link/image: /img/x.webp (503)" in whats
    assert not r["ok"]


def test_recovered_retry_does_not_open_the_site_check_issue():
    """'info' is outside 'problems', so a run whose only event is a recovered retry leaves no issue open."""
    state = {"open": [], "posts": 0}

    def api(method, path, token, body=None):
        if method == "GET":
            return state["open"]
        if method == "POST" and path.endswith("/issues"):
            state["posts"] += 1
        return {}
    waits, sleep = _sleeps()
    r = M.run("daily", flaky({"/es/a/": 1}), sleep=sleep, ssl_fn=lambda: 60, domain_fn=lambda: 300, hop=GOOD_HOP)
    # the fake site's hreflang pair is deliberately unpaired (a warning): drop it to isolate the retry
    r["problems"] = [p for p in r["problems"] if "hreflang" not in p["what"]]
    assert r["info"] and M.sync_issue(r, "site-check", "o/r", "t", api) == "unchanged" and state["posts"] == 0
