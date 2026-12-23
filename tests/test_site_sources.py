"""tools/site_sources_issue.py + .github/workflows/site-sources.yml (Dec 23, GitHub scan): the weekly, report-only check
of the website's EXTERNAL source links (lychee). Offline: fake lychee reports and a fake GitHub API, no network."""
import importlib.util
import json
import re
import sys
import tomllib
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
_spec = importlib.util.spec_from_file_location("site_sources_issue", ROOT / "tools" / "site_sources_issue.py")
S = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(S)

from studio import monitor as M  # noqa: E402

LYCHEE_SHA = "e7477775783ea5526144ba13e8db5eec57747ce8"  # lychee-action v2.9.0 (git ls-remote, Dec 23)


def excluded(url, pats):
    return any(re.search(p, url) for p in pats)


def entry(url, text, code=None, details=None):
    st = {"text": text}
    if code is not None:
        st["code"] = code
    if details:
        st["details"] = details
    return {"url": url, "status": st}


def report(error_map=None, timeout_map=None, total=100, excludes=40, successful=55):
    return {"total": total, "excludes": excludes, "unsupported": 0, "successful": successful,
            "error_map": error_map or {}, "timeout_map": timeout_map or {}}


# ---------------------------------------------------------------- lychee settings


def test_config_is_valid_toml_with_the_report_only_settings():
    cfg = tomllib.loads(S.lychee_config())
    assert cfg["scheme"] == ["https", "http"] and cfg["include_mail"] is False
    assert cfg["base_url"] == "https://vicereplay.com/"  # root-relative links land on our own (excluded) site
    assert cfg["cache"] is True and cfg["cache_exclude_status"] == "300.."  # failures are always fetched again
    assert cfg["max_concurrency"] <= 32 and cfg["host_concurrency"] <= 4 and cfg["timeout"] <= 30
    assert cfg["accept"] == ["100..=103", "200..=299"]  # 403/429 are not hidden: the report files them as unverified
    assert "ViceReplay" in cfg["user_agent"]  # an honest robot, not a browser disguise
    assert "token" not in S.lychee_config().lower()


def test_every_affiliate_and_tracking_host_in_the_real_config_is_never_fetched():
    """A robot's visit to a tracking link would count as a click in the merchant's stats."""
    pats = tomllib.loads(S.lychee_config(ROOT / "site" / "affiliates.json"))["exclude"]
    cfg = json.loads((ROOT / "site" / "affiliates.json").read_text())
    hosts = list(cfg["unapproved_link_hosts"]) + [h for m in cfg["merchants"].values() if isinstance(m, dict)
                                                  for h in m.get("link_domains") or []]
    assert hosts, "site/affiliates.json lists no link hosts any more: check this test"
    for h in hosts:
        assert excluded(f"https://{h}/some/path?tag=x", pats), h
    for url in ("https://www.amazon.com/dp/B0TEST", "https://amazon.co.uk/x", "https://smile.amazon.de/x",
                "https://amzn.to/abc", "https://vicereplay.com/guides/x/", "https://www.vicereplay.com/",
                "http://vicereplay.com", "https://www.youtube.com/shorts/abc", "https://youtu.be/abc",
                "https://www.youtube-nocookie.com/embed/abc", "https://www.tiktok.com/@x", "https://www.instagram.com/x/",
                "https://x.com/rockstargames", "https://static.cloudflareinsights.com/beacon.min.js"):
        assert excluded(url, pats), url


def test_real_sources_are_still_checked():
    pats = S.excludes()
    for url in ("https://www.gtabase.com/gta-6/x", "https://game8.co/games/GTA-6/x", "https://www.xbox.com/en-US/x",
                "https://www.rockstargames.com/VI", "https://www.playstation.com/en-us/x", "https://dropbox.com/x",
                "https://netflix.com/x", "https://www.gamespot.com/a/", "https://espa.co/x",
                "https://notamazon.example/x", "https://example.com/?u=https://vicereplay.com/"):
        assert not excluded(url, pats), url


def test_affiliate_file_missing_refuses_instead_of_checking_tracking_links(tmp_path):
    # review Dec 23: without site/affiliates.json the exclude list lost the Razer tracking hosts, so lychee would have
    # requested tracking links (fake clicks). Now the config step stops.
    with pytest.raises(SystemExit):
        S.excludes(tmp_path / "missing.json")
    (tmp_path / "list.json").write_text("[1]")
    with pytest.raises(SystemExit):
        S.excludes(tmp_path / "list.json")
    bad = tmp_path / "aff.json"
    bad.write_text(json.dumps({"merchants": {"m": {"link_domains": ["ok.example", "bad host/x", "evil'.com"]}}}))
    pats = S.excludes(bad)
    assert excluded("https://ok.example/x", pats) and not any("bad host" in p or "'" in p for p in pats)
    tomllib.loads(S.lychee_config(bad))  # still valid TOML


# ---------------------------------------------------------------- lychee report -> monitor result


@pytest.mark.parametrize("key,path", [
    ("vicereplay-site/index.html", "/"),
    ("vicereplay-site/guides/gta-6-map/index.html", "/guides/gta-6-map/"),
    ("./vicereplay-site/es/guias/x/index.html", "/es/guias/x/"),
    ("/home/runner/work/r/r/vicereplay-site/404.html", "/404.html"),
    ("guides/a/index.html", "/guides/a/"),
])
def test_page_path(key, path):
    assert S.page_path(key, "vicereplay-site") == path


@pytest.mark.parametrize("e,timed,kind,label", [
    (entry("u", "Rejected status code: 404 Not Found", 404), False, "broken", "404 Not Found"),
    (entry("u", "Rejected status code: 410 Gone", 410), False, "broken", "410 Gone"),
    (entry("u", "Rejected status code: 403 Forbidden", 403), False, "unverified", "403 Forbidden"),
    (entry("u", "Rejected status code: 429 Too Many Requests", 429), False, "unverified", "429 Too Many Requests"),
    (entry("u", "Rejected status code: 999", 999), False, "unverified", "999"),
    (entry("u", "Rejected status code: 503 Service Unavailable", 503), False, "unreachable", "503 Service Unavailable"),
    (entry("u", "Timeout"), True, "unverified", "timeout"),
    (entry("u", "Network error: dns error: failed to lookup address information"), False, "broken",
     "domain does not resolve"),
    (entry("u", "Network error: invalid peer certificate: Expired"), False, "unreachable", "TLS error"),
    (entry("u", "Network error: Connection failed. Check network connectivity"), False, "unreachable",
     "connection failed"),
    (entry("u", "Network error: HTTP/2 protocol error"), False, "unreachable", "network error"),
    (entry("u", "Network error: Connection failed (error sending request for url (https://a.example/dns-tls-timeout/))"),
     False, "unreachable", "connection failed"),  # words inside the quoted URL never decide the kind
])
def test_classify(e, timed, kind, label):
    assert S.classify(e, timed) == (kind, label)


def test_report_lists_broken_links_per_page_and_keeps_bot_walls_out_of_the_issue():
    data = report(error_map={
        "vicereplay-site/guides/a/index.html": [
            entry("https://dead.example/x", "Rejected status code: 404 Not Found", 404),
            entry("https://walled.example/y", "Rejected status code: 403 Forbidden", 403),
        ],
        "vicereplay-site/es/guias/a/index.html": [
            entry("https://dead.example/x", "Error (cached)", details="Error (cached)"),  # same URL, second page
            entry("https://down.example/z", "Rejected status code: 502 Bad Gateway", 502),
            entry("error:", "Error building URL for \"/x\""),  # an extraction note, not an external link
        ],
    }, timeout_map={"vicereplay-site/guides/b/index.html": [entry("https://slow.example/", "Timeout")]})
    r = S.build_result(data, "vicereplay-site", exit_code="2", html_pages=3, run_url="https://github.com/o/r/actions/runs/1")
    assert r["ok"] and r["critical"] == 0
    warn = [p["what"] for p in r["problems"] if p["level"] == "warning"]
    assert warn == ["`/es/guias/a/` (2): `https://dead.example/x` 404 Not Found; `https://down.example/z` 502 Bad Gateway",
                    "`/guides/a/` (1): `https://dead.example/x` 404 Not Found"]  # the cached copy got its real status
    info = [p["what"] for p in r["problems"] if p["level"] == "info"]
    assert len(info) == 1 and "2 broken + 1 unreachable on 2 pages; 2 unverified" in info[0] and "runs/1" in info[0]
    assert r["stats"]["unverified"] == 2 and r["stats"]["extraction_notes"] == 1 and r["stats"]["links_checked"] == 60
    assert sorted(r["unverified"]) == ["/guides/a/", "/guides/b/"]
    md = S.summary_md(r)
    assert "https://vicereplay.com/es/guias/a/" in md and "walled.example" in md and "<details>" in md


def test_a_clean_report_has_no_problems_so_the_issue_closes():
    r = S.build_result(report(error_map={"vicereplay-site/a/index.html": [
        entry("https://walled.example/", "Rejected status code: 403 Forbidden", 403)]}), "vicereplay-site", 0, 5)
    assert r["problems"] == [] and r["stats"]["unverified"] == 1
    assert "No broken or unreachable source links." in S.summary_md(r)


def test_mentions_are_inert_and_the_issue_body_stays_under_githubs_limit():
    pages = {f"vicereplay-site/guides/p{i:03d}/index.html":
             [entry(f"https://medium.example/@someone/{'x' * 150}-{i}-{j}", "Rejected status code: 404 Not Found", 404)
              for j in range(9)] for i in range(120)}
    r = S.build_result(report(error_map=pages, total=5000, excludes=100), "vicereplay-site", 2, 120)
    warn = [p["what"] for p in r["problems"] if p["level"] == "warning"]
    assert sum(len(w) for w in warn) < S.ISSUE_CHAR_BUDGET + 500
    assert warn[-1].startswith("+") and "more pages" in warn[-1]
    assert "; +3 more" in warn[0]  # 9 links on the page, 6 shown
    for w in warn[:-1]:
        assert all(part.count("`") % 2 == 0 for part in w.split("; "))
        assert re.search(r"`https://medium\.example/@someone/", w)  # @name only inside a code span: no notification


@pytest.mark.parametrize("data,kw,why", [
    (report(), {"exit_code": "1"}, "exited with 1"),
    (report(), {"exit_code": 3}, "exited with 3"),
    ({"error": "x"}, {}, "not lychee's JSON"),
    (report(total=40, excludes=40), {}, "0 external links checked"),
    (report(), {"html_pages": 0}, "no HTML pages"),
    (report(error_map={"vicereplay-site/a/index.html": [entry(f"https://h{i}.example/", "Network error: Connection failed")
                                                       for i in range(40)]}), {}, "runner's network"),
])
def test_a_broken_check_raises_instead_of_reporting_a_clean_site(data, kw, why):
    kw = {"exit_code": 2, "html_pages": 10, **kw}
    with pytest.raises(S.CheckFailed, match=re.escape(why)):
        S.build_result(data, "vicereplay-site", **kw)


def test_cli_report_writes_the_result_and_a_failed_check_writes_none(tmp_path):
    site = tmp_path / "vicereplay-site" / "guides" / "a"
    site.mkdir(parents=True)
    (site / "index.html").write_text("<a href='https://dead.example/x'>x</a>")
    out, res, summ = tmp_path / "out.json", tmp_path / "res.json", tmp_path / "summary.md"
    out.write_text(json.dumps(report(error_map={str(site / "index.html"): [
        entry("https://dead.example/x", "Rejected status code: 404 Not Found", 404)]})))
    argv = ["report", "--lychee", str(out), "--site-dir", str(tmp_path / "vicereplay-site"), "--exit-code", "2",
            "--result", str(res), "--summary", str(summ)]
    assert S.main(argv) == 0
    r = json.loads(res.read_text())
    assert r["stats"]["html_pages"] == 1 and r["pages"] == {"/guides/a/": [
        {"url": "https://dead.example/x", "status": "404 Not Found", "kind": "broken"}]}
    assert "dead.example" in summ.read_text()
    res.unlink()
    out.write_text("{not json")
    assert S.main(argv) == 1 and not res.exists() and "did not run properly" in summ.read_text()
    assert S.main(argv[:2] + [str(tmp_path / "missing.json")] + argv[3:]) == 1 and not res.exists()


def test_cli_config_writes_lychee_toml(tmp_path):
    aff = tmp_path / "aff.json"
    aff.write_text(json.dumps({"merchants": {"razer": {"link_domains": ["razer.example"]}}}))
    assert S.main(["config", "--out", str(tmp_path / "l" / "lychee.toml"), "--affiliates", str(aff)]) == 0
    assert tomllib.loads((tmp_path / "l" / "lychee.toml").read_text())["exclude"]
    with pytest.raises(SystemExit):
        S.main(["config", "--out", str(tmp_path / "m.toml"), "--affiliates", str(tmp_path / "none")])
    assert not (tmp_path / "m.toml").exists()


def test_dns_hiccup_is_not_reported_as_a_dead_domain():
    assert S.classify({"status": {"text": "DNS temporarily unavailable. Try again later"}})[1] == "DNS temporarily unavailable"


# ---------------------------------------------------------------- ONE issue through studio.monitor.sync_issue


class FakeGitHub:
    def __init__(self):
        self.issues, self.comments, self.posts = [], {}, []

    def __call__(self, method, path, token, body=None):
        if method == "GET" and "/comments" in path:
            return self.comments.get(int(path.split("/issues/")[1].split("/")[0]), [])
        if method == "GET":
            assert "labels=site-sources" in path
            return [i for i in self.issues if i["state"] == "open"]
        if method == "POST" and path.endswith("/issues"):
            self.posts.append(body)
            self.issues.append({"number": len(self.issues) + 1, "state": "open", "body": body["body"],
                                "title": body["title"], "labels": body["labels"]})
            return {}
        if method == "POST":
            self.comments.setdefault(int(path.split("/issues/")[1].split("/")[0]), []).append(body)
            return {}
        if method == "PATCH":
            self.issues[int(path.rsplit("/", 1)[1]) - 1]["state"] = body["state"]
            return {}
        raise AssertionError((method, path))


def _result(urls, t="2026-12-28T09:30:00+00:00", run="1"):
    data = report(error_map={"vicereplay-site/guides/a/index.html": [
        entry(u, "Rejected status code: 404 Not Found", 404) for u in urls]})
    return S.build_result(data, "vicereplay-site", 2, 10, now=None,
                          run_url=f"https://github.com/o/r/actions/runs/{run}") | {"t": t}


def test_one_issue_opened_updated_once_per_change_and_closed_when_clean():
    gh = FakeGitHub()
    titles, changes = dict(M.ISSUE_TITLES), set(M.UPDATE_ON_CHANGE)
    assert S.sync(_result(["https://a.example/1"]), "o/r", "t", api=gh) == "opened"
    assert gh.issues[0]["labels"] == ["site-sources"] and S.TITLE in gh.issues[0]["title"]
    assert "`https://a.example/1` 404 Not Found" in gh.issues[0]["body"]
    # next week: same broken link, another run link (an info line): nothing new to say, no second issue, no comment
    assert S.sync(_result(["https://a.example/1"], run="2"), "o/r", "t", api=gh) == "unchanged"
    assert S.sync(_result(["https://a.example/1", "https://b.example/2"], run="3"), "o/r", "t", api=gh) == "updated"
    assert S.sync(_result(["https://a.example/1", "https://b.example/2"], run="4"), "o/r", "t", api=gh) == "unchanged"
    assert len(gh.comments[1]) == 1 and "b.example" in gh.comments[1][0]["body"]
    clean = S.build_result(report(), "vicereplay-site", 0, 10)
    assert S.sync(clean, "o/r", "t", api=gh) == "closed"
    assert len(gh.posts) == 1 and gh.issues[0]["state"] == "closed"
    assert S.sync(clean, "o/r", "t", api=gh) == "unchanged"
    # studio.monitor's own labels are untouched after each call
    assert M.ISSUE_TITLES == titles and M.UPDATE_ON_CHANGE == changes


def test_cli_issue_without_a_token_skips(tmp_path, monkeypatch, capsys):
    monkeypatch.delenv("GITHUB_TOKEN", raising=False)
    monkeypatch.delenv("GH_TOKEN", raising=False)
    p = tmp_path / "r.json"
    p.write_text(json.dumps(_result(["https://a.example/1"])))
    assert S.main(["issue", "--result", str(p)]) == 0
    assert "issue step skipped" in capsys.readouterr().out


# ---------------------------------------------------------------- the workflow


def _workflow():
    yaml = pytest.importorskip("yaml")
    text = (ROOT / ".github" / "workflows" / "site-sources.yml").read_text()
    return text, yaml.safe_load(text)


def test_workflow_is_weekly_report_only_and_least_privilege():
    text, wf = _workflow()
    on = wf[True]
    assert set(on) == {"schedule", "workflow_dispatch"}
    cron = on["schedule"][0]["cron"].split()
    assert cron[4] == "1" and cron[2] == cron[3] == "*" and cron[0] not in ("0", "30")  # Mondays, an odd minute
    assert wf["permissions"] == {"contents": "read"}
    check, rep = wf["jobs"]["check"], wf["jobs"]["report"]
    assert check["permissions"] == {"contents": "read"}  # the downloaded lychee binary never sees an issues token
    assert rep["permissions"] == {"contents": "read", "issues": "write"} and rep["needs"] == "check"
    assert "github.repository_owner" in check["if"] and "workflow_dispatch" in check["if"]
    ly = next(s for s in check["steps"] if "lychee-action" in str(s.get("uses")))
    assert ly["uses"] == f"lycheeverse/lychee-action@{LYCHEE_SHA}"
    w = ly["with"]
    assert w["fail"] is False and w["failIfEmpty"] is False and w["format"] == "json" and w["token"] == ""
    assert w["lycheeVersion"] == "v0.24.2" and "vicereplay-site/**/*.html" in w["args"] and "--config" in w["args"]
    cos = [s["with"] for job in (check, rep) for s in job["steps"] if str(s.get("uses", "")).startswith("actions/checkout@")]
    assert all(c["persist-credentials"] is False for c in cos)
    assert [c.get("repository") for c in cos] == [None, "lifestylerich123p-prog/vicereplay-site", None]
    code = "\n".join(l for l in text.splitlines() if not l.lstrip().startswith("#"))
    for bad in ("secrets.", "git push", "contents: write", "cloudflare", "studio.release", "gh workflow", "curl "):
        assert bad not in code.lower(), bad
    runs = " ".join(s.get("run", "") for job in (check, rep) for s in job["steps"])
    assert "site_sources_issue.py config" in runs and "site_sources_issue.py report" in runs
    assert "site_sources_issue.py issue" in runs
    for path in ("tools/site_sources_issue.py", "site/affiliates.json"):  # the sparse checkouts name real files
        assert (ROOT / path).exists() and path in text


def test_automation_doc_lists_the_workflow():
    doc = (ROOT / "docs" / "AUTOMATION.md").read_text()
    row = next((l for l in doc.splitlines() if l.startswith("| site-sources")), "")
    assert "report-only" in row and "Mon" in row and "site-sources" in row
