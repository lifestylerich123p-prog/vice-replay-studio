"""Weekly, report-only check of the EXTERNAL source links on vicereplay.com's pages (Dec 23, GitHub scan: lychee,
MIT/Apache-2.0, run by .github/workflows/site-sources.yml). Internal links stay with site-daily (studio.monitor).

    python tools/site_sources_issue.py config --out lychee.toml [--affiliates site/affiliates.json]
    python tools/site_sources_issue.py report --lychee lychee/out.json --site-dir vicereplay-site --exit-code N \\
        --result site-sources.json [--summary "$GITHUB_STEP_SUMMARY"]
    python tools/site_sources_issue.py issue --result site-sources.json      # GITHUB_TOKEN + GITHUB_REPOSITORY

config  writes lychee's settings: only http(s) links, polite per-host limits, honest user agent, and the hosts that are
        never fetched: our own site, every affiliate/tracking host (a bot GET would count as a click in the merchant's
        stats; the list is read from site/affiliates.json, so a new merchant is excluded without editing this file),
        YouTube (it answers 200 even for a removed video and rate-limits runners) and login-walled social sites.
report  turns lychee's JSON into the studio.monitor result format, one problem line per page:
          broken       404/410/other 4xx, or the domain no longer resolves            -> listed in the issue
          unreachable  5xx, refused connection, TLS failure                            -> listed in the issue
          unverified   401/403/429/999 (bot walls, rate limits) and timeouts           -> run summary only
        Exit 1 (and no result file) when the CHECK did not work: no/unreadable lychee output, a lychee error exit,
        0 links checked, or most links failing at the network level (the runner's network, not the links). The issue
        job is then skipped, so a broken setup never closes (or floods) the issue.
issue   opens/updates/closes ONE issue labelled site-sources through studio.monitor.sync_issue (the same helper as
        site-down / site-check): opened on the first problem, one comment when the list changes, closed when clean.

Report-only: never edits the site, never fails the workflow because of a broken link. Standard library only.
"""
import argparse
import contextlib
import datetime as dt
import json
import os
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LABEL = "site-sources"
TITLE = "external source links need fixing (weekly report-only check)"
MODE = "weekly, report-only: external source links on the site's pages (lychee)"
UA = "Mozilla/5.0 (compatible; ViceReplaySourceCheck/1.0; +https://vicereplay.com)"

# Never fetched (host and its subdomains). Why, per group, so the list is not trimmed by accident.
OWN = ["vicereplay.com"]  # internal links: site-daily (studio.monitor --mode daily) checks them every day
AFFILIATE = ["amzn.to", "amzn.eu", "a.co"]  # + amazon.<any TLD> (regex below) + everything in site/affiliates.json
VIDEO = ["youtube.com", "youtu.be", "youtube-nocookie.com"]  # 200 even for removed videos; rate-limits runners
SOCIAL = ["tiktok.com", "instagram.com", "facebook.com", "fb.com", "x.com", "twitter.com", "t.co", "threads.net",
          "reddit.com", "linkedin.com"]  # login walls / bot blocks: always fail for a robot, so they prove nothing
OTHER = ["cloudflareinsights.com"]  # the analytics beacon, not a source
AMAZON_RE = r"^https?://([^/?#@]*\.)?amazon\.[a-z.]+([:/?#]|$)"

BLOCKED_CODES = {401, 403, 429, 999}  # a bot wall or a rate limit says nothing about whether the page exists
NETWORK_SUSPECT_SHARE = 0.5  # more than half of the checked links failing without any HTTP answer = the runner
NETWORK_SUSPECT_MIN = 20
MAX_LINKS_PER_PAGE = 6  # in the issue; the run summary lists everything
ISSUE_CHAR_BUDGET = 30000  # GitHub caps an issue body at 65,536 characters

HOST_OK = re.compile(r"^[a-z0-9.-]+$")


def host_regex(host):
    """A Rust-regex (lychee) pattern for the host and its subdomains, any scheme http/https, any path."""
    return r"^https?://([^/?#@]*\.)?" + host.replace(".", r"\.") + r"([:/?#]|$)"


def affiliate_hosts(path):
    """Every merchant link domain (on or off) and every tracking host listed in site/affiliates.json."""
    try:
        cfg = json.loads(Path(path).read_text())
    except (OSError, ValueError) as e:  # never check the site without it: lychee would request tracking links
        raise SystemExit(f"site_sources_issue: {path} is missing or unreadable ({type(e).__name__}): refusing to "
                         "write a link-check config that could request affiliate tracking links")
    if not isinstance(cfg, dict) or not isinstance(cfg.get("merchants"), dict):
        raise SystemExit(f"site_sources_issue: {path} has no merchants list: refusing to write the config")
    hosts = list(cfg.get("unapproved_link_hosts") or [])
    for m in (cfg.get("merchants") or {}).values():
        if isinstance(m, dict):
            hosts += list(m.get("link_domains") or [])
    out = []
    for h in hosts:
        h = str(h).strip().lower()
        if h.startswith("www."):
            h = h[4:]
        if h and HOST_OK.match(h) and h not in out:
            out.append(h)
    return out


def excludes(affiliates_path=None):
    hosts = OWN + AFFILIATE + affiliate_hosts(affiliates_path or ROOT / "site" / "affiliates.json") + VIDEO + SOCIAL + OTHER
    seen, pats = set(), [AMAZON_RE]
    for h in hosts:
        if h not in seen and HOST_OK.match(h):
            seen.add(h)
            pats.append(host_regex(h))
    return pats


def _toml_list(xs):
    for x in xs:
        if "'" in x or "\n" in x:
            raise ValueError(f"cannot write {x!r} as a TOML literal string")
    return "[\n" + "".join(f"  '{x}',\n" for x in xs) + "]"


def lychee_config(affiliates_path=None):
    """lychee.toml text (keys as in lychee 0.24's lychee.example.toml)."""
    return "\n".join([
        "# Generated by tools/site_sources_issue.py config (weekly report-only source-link check). Do not edit here.",
        "no_progress = true",
        'scheme = ["https", "http"]',
        "include_mail = false",
        "include_verbatim = false",
        "exclude_all_private = true",
        # root-relative links (/guides/...) resolve to vicereplay.com, which is excluded: only external links are fetched
        'base_url = "https://vicereplay.com/"',
        f'user_agent = "{UA}"',
        "timeout = 20",
        "max_retries = 2",
        "retry_wait_time = 3",
        "max_redirects = 10",
        "max_concurrency = 16",
        "host_concurrency = 2",
        'host_request_interval = "300ms"',
        'accept = ["100..=103", "200..=299"]',
        # successes only are kept (3 days): a re-run the same week skips them; a failure is always fetched again
        "cache = true",
        'max_cache_age = "3d"',
        'cache_exclude_status = "300.."',
        "exclude = " + _toml_list(excludes(affiliates_path)),
        "",
    ])


def page_path(key, site_dir):
    """lychee's input key (a file path) -> the page's path on the site ('/guides/x/')."""
    p = str(key).replace("\\", "/")
    base = str(site_dir).replace("\\", "/").rstrip("/")
    while base.startswith("./"):
        base = base[2:]
    while p.startswith("./"):
        p = p[2:]
    name = base.rsplit("/", 1)[-1]
    if base and p.startswith(base + "/"):
        rel = p[len(base) + 1:]
    elif name and "/" + name + "/" in p:
        rel = p.split("/" + name + "/", 1)[1]
    else:
        rel = p.lstrip("/")
    if rel == "index.html":
        return "/"
    if rel.endswith("/index.html"):
        return "/" + rel[: -len("index.html")]
    return "/" + rel


def classify(entry, timed_out=False):
    """(kind, short label) for one failed link: broken / unreachable / unverified."""
    st = entry.get("status") or {}
    code = st.get("code")
    # the failing URL is quoted in lychee's text: drop it, so a path like /tls-guide/ never decides the kind
    text = re.sub(r"https?://[^\s)]+", " ", f"{st.get('text') or ''} {st.get('details') or ''}").lower()
    if timed_out or "timeout" in text or "timed out" in text:
        return "unverified", "timeout"
    if isinstance(code, int):
        reason = re.search(r"\b%d ([a-z][a-z' -]*)" % code, st.get("text") or "", re.I)
        label = f"{code} {reason.group(1).strip()}" if reason else str(code)
        if code in BLOCKED_CODES:
            return "unverified", label
        if 400 <= code < 500:
            return "broken", label
        if code >= 500:
            return "unreachable", label
        return "broken", label  # a rejected 1xx/3xx: lychee follows redirects, so this is a redirect loop or similar
    if any(w in text for w in ("temporarily unavailable", "try again later", "eai_again", "temporary failure")):
        return "unreachable", "DNS temporarily unavailable"  # a passing DNS hiccup, not a dead domain
    if any(w in text for w in ("dns", "failed to lookup", "name or service not known", "no such host",
                               "nodename nor servname")):
        return "broken", "domain does not resolve"
    if "certificate" in text or "tls" in text or "ssl" in text:
        return "unreachable", "TLS error"
    if "refused" in text:
        return "unreachable", "connection refused"
    if "connection failed" in text or "connect" in text or "reset" in text:
        return "unreachable", "connection failed"
    return "unreachable", "network error"


def _cached(status):
    st = status or {}
    return "(cached)" in f"{st.get('text') or ''} {st.get('details') or ''}".lower() and "code" not in st


def _code_span(s):
    return "`" + str(s).replace("`", "")[:200] + "`"


class CheckFailed(Exception):
    """The check itself did not work (not a broken link): no result, the issue is left alone."""


def build_result(data, site_dir, exit_code=None, html_pages=None, now=None, run_url=None):
    if exit_code not in (None, "", 0, 2, "0", "2"):
        raise CheckFailed(f"lychee exited with {exit_code} (1 = runtime or input error, 3 = config error)")
    if not isinstance(data, dict) or "total" not in data:
        raise CheckFailed("the lychee output is not lychee's JSON report")
    if html_pages == 0:
        raise CheckFailed(f"no HTML pages under {site_dir}: the website checkout is missing")
    total = int(data.get("total") or 0)
    checked = total - int(data.get("excludes") or 0) - int(data.get("unsupported") or 0)
    if checked <= 0:
        raise CheckFailed(f"0 external links checked ({total} found): the glob, the checkout or the excludes are wrong")
    found = [(key, e, timed) for mapname, timed in (("error_map", False), ("fail_map", False), ("timeout_map", True))
             for key, entries in (data.get(mapname) or {}).items() for e in entries or []]
    # a URL that failed on one page shows up on the next pages as "Error (cached)", without its status: use the first
    first = {}
    for _, e, timed in found:
        if not _cached(e.get("status")):
            first.setdefault(str(e.get("url") or ""), (e.get("status") or {}, timed))
    pages, unverified, skipped, no_answer = {}, {}, 0, 0
    for key, e, timed in found:
        url = str(e.get("url") or "")
        if not url.startswith(("http://", "https://")):
            skipped += 1  # an extraction note (e.g. a link lychee could not build), not an external link
            continue
        st = e.get("status") or {}
        if _cached(st) and url not in first:
            kind, label = "unverified", "failed earlier in this run (cached, status unknown)"
        else:
            st, timed = first.get(url, (st, timed)) if _cached(st) else (st, timed)
            kind, label = classify({"status": st}, timed)
            no_answer += not isinstance(st.get("code"), int)  # timeout, DNS, TLS, refused: no HTTP answer at all
        path = page_path(key, site_dir)
        bucket = unverified if kind == "unverified" else pages
        row = (url, label, kind)
        if row not in bucket.setdefault(path, []):
            bucket[path].append(row)
    if checked >= NETWORK_SUSPECT_MIN and no_answer > NETWORK_SUSPECT_SHARE * checked:
        raise CheckFailed(f"{no_answer} of {checked} links got no HTTP answer at all: the runner's network failed, "
                          "not the links")
    problems, used, shown = [], 0, 0
    for path in sorted(pages):
        rows = sorted(pages[path], key=lambda r: (r[2] != "broken", r[0]))
        bits = [f"{_code_span(u)} {lab}" for u, lab, _ in rows[:MAX_LINKS_PER_PAGE]]
        more = f"; +{len(rows) - MAX_LINKS_PER_PAGE} more" if len(rows) > MAX_LINKS_PER_PAGE else ""
        what = f"{_code_span(path)} ({len(rows)}): " + "; ".join(bits) + more
        if used + len(what) > ISSUE_CHAR_BUDGET:
            break
        problems.append({"level": "warning", "what": what})
        used += len(what)
        shown += 1
    if shown < len(pages):
        problems.append({"level": "warning", "what": f"+{len(pages) - shown} more pages with broken source links "
                                                     "(full list in the run summary)"})
    n_broken = sum(1 for rows in pages.values() for r in rows if r[2] == "broken")
    n_unreach = sum(1 for rows in pages.values() for r in rows if r[2] == "unreachable")
    n_unver = sum(len(v) for v in unverified.values())
    if problems:
        # info lines are left out of the change check (studio.monitor._stable), so the run link never re-notifies
        problems.append({"level": "info", "what": f"{n_broken} broken + {n_unreach} unreachable on {len(pages)} pages; "
                                                  f"{n_unver} unverified (bot wall, rate limit or timeout) are only in the "
                                                  "run summary" + (f": {run_url}" if run_url else "")})
    return {
        "t": (now or dt.datetime.now(dt.timezone.utc)).isoformat(timespec="seconds"),
        "mode": MODE, "label": LABEL, "problems": problems, "critical": 0, "ok": True,
        "info": [f"{p}: {u} {lab}" for p in sorted(unverified) for u, lab, _ in unverified[p]],
        "stats": {"html_pages": html_pages, "links_found": total, "links_checked": checked,
                  "excluded": int(data.get("excludes") or 0), "successful": int(data.get("successful") or 0),
                  "broken": n_broken, "unreachable": n_unreach, "unverified": n_unver, "pages_with_problems": len(pages),
                  "extraction_notes": skipped},
        "pages": {p: [{"url": u, "status": lab, "kind": k} for u, lab, k in rows] for p, rows in sorted(pages.items())},
        "unverified": {p: [{"url": u, "status": lab} for u, lab, _ in rows] for p, rows in sorted(unverified.items())},
    }


def summary_md(result):
    s = result["stats"]
    out = ["## External source links (weekly, report-only)", "",
           f"{s['links_checked']} external links checked on {s['html_pages']} HTML pages ({s['links_found']} found, "
           f"{s['excluded']} excluded by rule: own site, affiliate/tracking hosts, YouTube, social sites).", "",
           "| broken | unreachable | unverified (bot wall / rate limit / timeout) | pages with problems |",
           "|---|---|---|---|",
           f"| {s['broken']} | {s['unreachable']} | {s['unverified']} | {s['pages_with_problems']} |", ""]
    if result["pages"]:
        out.append("### Broken or unreachable, per page (listed in the `site-sources` issue)")
        for p, rows in result["pages"].items():
            out.append(f"- https://vicereplay.com{p}")
            out += [f"  - {_code_span(r['url'])} {r['status']} ({r['kind']})" for r in rows]
    else:
        out.append("No broken or unreachable source links.")
    if result["unverified"]:
        out += ["", "<details><summary>Unverified (not in the issue): a robot was refused or timed out</summary>", ""]
        for p, rows in result["unverified"].items():
            out.append(f"- https://vicereplay.com{p}: " + "; ".join(f"{_code_span(r['url'])} {r['status']}" for r in rows))
        out += ["", "</details>"]
    return "\n".join(out) + "\n"


def count_html(site_dir):
    n = 0
    for dirpath, dirnames, files in os.walk(site_dir):
        dirnames[:] = [d for d in dirnames if not d.startswith(".")]
        n += sum(1 for f in files if f.endswith((".html", ".htm")))
    return n


@contextlib.contextmanager
def _registered(monitor):
    """Give studio.monitor's issue helper this label's title and its change comments, for this call only."""
    added_title = LABEL not in monitor.ISSUE_TITLES
    added_change = LABEL not in monitor.UPDATE_ON_CHANGE
    if added_title:
        monitor.ISSUE_TITLES[LABEL] = TITLE
    if added_change:
        monitor.UPDATE_ON_CHANGE.add(LABEL)
    try:
        yield
    finally:
        if added_title:
            monitor.ISSUE_TITLES.pop(LABEL, None)
        if added_change:
            monitor.UPDATE_ON_CHANGE.discard(LABEL)


def sync(result, repo, token, api=None):
    sys.path.insert(0, str(ROOT))
    from studio import monitor
    with _registered(monitor):
        return monitor.sync_issue(result, LABEL, repo, token, api=api or monitor.gh)


def main(argv=None):
    ap = argparse.ArgumentParser(prog="python tools/site_sources_issue.py", description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("config")
    c.add_argument("--out", required=True)
    c.add_argument("--affiliates", default=str(ROOT / "site" / "affiliates.json"))
    r = sub.add_parser("report")
    r.add_argument("--lychee", required=True)
    r.add_argument("--site-dir", required=True)
    r.add_argument("--exit-code", default=None)
    r.add_argument("--result", required=True)
    r.add_argument("--summary")
    i = sub.add_parser("issue")
    i.add_argument("--result", required=True)
    a = ap.parse_args(argv)
    if a.cmd == "config":
        Path(a.out).parent.mkdir(parents=True, exist_ok=True)
        Path(a.out).write_text(lychee_config(a.affiliates))
        print(f"wrote {a.out}: {len(excludes(a.affiliates))} excluded host patterns")
        return 0
    if a.cmd == "report":
        run_url = None
        if os.environ.get("GITHUB_RUN_ID") and os.environ.get("GITHUB_REPOSITORY"):
            run_url = (f"{os.environ.get('GITHUB_SERVER_URL', 'https://github.com')}/{os.environ['GITHUB_REPOSITORY']}"
                       f"/actions/runs/{os.environ['GITHUB_RUN_ID']}")
        try:
            try:
                data = json.loads(Path(a.lychee).read_text())
            except (OSError, ValueError) as e:
                raise CheckFailed(f"no readable lychee output at {a.lychee} ({type(e).__name__})")
            res = build_result(data, a.site_dir, a.exit_code, count_html(a.site_dir), run_url=run_url)
        except CheckFailed as e:
            print(f"::error::the source-link check did not run properly, the {LABEL} issue is left as it is: {e}")
            if a.summary:
                with open(a.summary, "a") as fh:
                    fh.write(f"## External source links\n\nThe check did not run properly: {e}\n")
            return 1
        Path(a.result).parent.mkdir(parents=True, exist_ok=True)
        Path(a.result).write_text(json.dumps(res, indent=1) + "\n")
        if a.summary:
            with open(a.summary, "a") as fh:
                fh.write(summary_md(res))
        s = res["stats"]
        print(f"{s['links_checked']} external links checked on {s['html_pages']} pages: {s['broken']} broken, "
              f"{s['unreachable']} unreachable, {s['unverified']} unverified, {s['pages_with_problems']} pages to fix")
        for p in res["problems"]:
            print(f"  [{p['level']}] {p['what']}")
        return 0
    res = json.loads(Path(a.result).read_text())
    token, repo = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN"), os.environ.get("GITHUB_REPOSITORY")
    if not token or not repo:
        print("no GITHUB_TOKEN/GITHUB_REPOSITORY: issue step skipped")
        return 0
    print("issue:", sync(res, repo, token))
    return 0


if __name__ == "__main__":
    sys.exit(main())
