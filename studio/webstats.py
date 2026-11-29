"""Website visitors from Cloudflare Web Analytics, read-only (owner Nov 29: key with Account Analytics Read only).

    python -m studio.webstats              # last 7 days -> content/learn/web-<date>.json + a short summary
    python -m studio.webstats --days 28

How it reads: the network proxy adds the owner's key to requests for api.cloudflare.com (an environment network
secret), so no key is in the environment variables or the repo. The account is found at run time (GET /accounts);
its ID is never written to a file in git.

What the numbers mean (Cloudflare's definitions, not ours):
- page views: page loads that ran the cookieless beacon (bots and our curl checks don't run it)
- visits: page views whose referrer is NOT vicereplay.com, i.e. arrivals from outside (search, Instagram, direct)
- returning visitors: NOT available (cookieless analytics can't recognise a returning person), reported as such
Every number includes the owner's own visits and our browser-based checks; Cloudflare can't separate them, so small
numbers are never called audience growth. Missing data is "unavailable", never 0.
"""
import argparse
import datetime as dt
import json
import os
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LEARN = ROOT / "content" / "learn"
API = "https://api.cloudflare.com/client/v4/"
HOST = "vicereplay.com"
PAGE_LIMIT = 200
RETURNING = "unavailable (cookieless analytics can't recognise returning visitors)"

QUERY = """query($a:String!,$s:Time!,$e:Time!,$h:String!){viewer{accounts(filter:{accountTag:$a}){
 total: rumPageloadEventsAdaptiveGroups(limit:1, filter:{datetime_geq:$s, datetime_leq:$e, requestHost:$h}){count sum{visits} avg{sampleInterval}}
 days: rumPageloadEventsAdaptiveGroups(limit:40, filter:{datetime_geq:$s, datetime_leq:$e, requestHost:$h}, orderBy:[date_ASC]){count sum{visits} dimensions{date}}
 pages: rumPageloadEventsAdaptiveGroups(limit:%d, filter:{datetime_geq:$s, datetime_leq:$e, requestHost:$h}, orderBy:[count_DESC]){count sum{visits} dimensions{requestPath}}
 refs: rumPageloadEventsAdaptiveGroups(limit:25, filter:{datetime_geq:$s, datetime_leq:$e, requestHost:$h}, orderBy:[count_DESC]){count sum{visits} dimensions{refererHost}}
 countries: rumPageloadEventsAdaptiveGroups(limit:10, filter:{datetime_geq:$s, datetime_leq:$e, requestHost:$h}, orderBy:[count_DESC]){count sum{visits} dimensions{countryName}}
}}}""" % PAGE_LIMIT


class Unavailable(Exception):
    pass


def _call(method, path, body=None):
    data = json.dumps(body).encode() if body is not None else None
    r = urllib.request.Request(API + path, data=data, method=method,
                               headers={"Content-Type": "application/json"} if data else {})
    try:
        with urllib.request.urlopen(r, timeout=40) as resp:
            return json.loads(resp.read() or b"{}")
    except urllib.error.HTTPError as e:
        raise Unavailable(f"Cloudflare HTTP {e.code} on {path.split('?')[0]}") from None
    except (urllib.error.URLError, TimeoutError, ValueError) as e:
        raise Unavailable(f"Cloudflare not reachable ({str(e)[:80]})") from None


def account_id(call=_call):
    if os.environ.get("CF_ACCOUNT_ID"):
        return os.environ["CF_ACCOUNT_ID"].strip()
    d = call("GET", "accounts?per_page=5")
    accts = d.get("result") or []
    if not d.get("success") or not accts:
        raise Unavailable("no Cloudflare account visible to the key (is the api.cloudflare.com secret saved?)")
    if len(accts) > 1:
        raise Unavailable("the key sees several accounts: set CF_ACCOUNT_ID in the environment variables")
    return accts[0]["id"]


def _rows(rows, dim):
    return [{dim: (r.get("dimensions") or {}).get(dim) or "", "page_views": r["count"], "visits": r["sum"]["visits"]}
            for r in rows or []]


def parse(resp, start, end, days):
    """GraphQL response -> the stored record. Raises Unavailable on any API error (never returns zeros for it)."""
    if resp.get("errors"):
        msg = "; ".join(e.get("message", "?") for e in resp["errors"])[:200]
        if "not authorized" in msg:
            msg += " (the key needs Account Analytics: Read on this account)"
        raise Unavailable(f"Cloudflare GraphQL: {msg}")
    accts = ((resp.get("data") or {}).get("viewer") or {}).get("accounts") or []
    if not accts:
        raise Unavailable("Cloudflare GraphQL returned no account data")
    a = accts[0]
    tot = (a.get("total") or [{"count": 0, "sum": {"visits": 0}}])[0]   # beacon ran, nothing loaded = a real 0
    sample = float((tot.get("avg") or {}).get("sampleInterval") or 1)   # >1: Cloudflare sampled, numbers are estimates
    pages = _rows(a.get("pages"), "requestPath")
    vlinks = [p for p in pages if p["requestPath"].startswith("/v/")]
    return {
        "source": "Cloudflare Web Analytics (read-only GraphQL rumPageloadEventsAdaptiveGroups)",
        "host": HOST, "from_utc": start.isoformat(timespec="minutes"), "to_utc": end.isoformat(timespec="minutes"),
        "days": days, "sample_interval": sample,
        "exact": sample <= 1.0,
        "totals": {"page_views": tot["count"], "visits": tot["sum"]["visits"], "returning_visitors": RETURNING},
        "by_day": _rows(a.get("days"), "date"),
        "pages": pages,
        "video_links": {"page_views": sum(p["page_views"] for p in vlinks), "pages": vlinks},
        "spanish": {"page_views": sum(p["page_views"] for p in pages if p["requestPath"].startswith("/es/")),
                    "visits": sum(p["visits"] for p in pages if p["requestPath"].startswith("/es/"))},
        "referrers": _rows(a.get("refs"), "refererHost"),
        "countries": _rows(a.get("countries"), "countryName"),
        "caveat": "includes the owner's own visits and our browser checks; Cloudflare can't separate them",
    }


def fetch(days=7, now=None, call=_call):
    end = (now or dt.datetime.now(dt.timezone.utc)).replace(microsecond=0)
    start = end - dt.timedelta(days=days)
    acct = account_id(call)
    z = lambda t: t.isoformat().replace("+00:00", "Z")  # noqa: E731
    resp = call("POST", "graphql", {"query": QUERY, "variables": {"a": acct, "s": z(start), "e": z(end), "h": HOST}})
    return parse(resp, start, end, days)


def safe_fetch(days=7):
    try:
        return {"status": "ok", **fetch(days)}
    except Unavailable as e:
        return {"status": f"unavailable ({e})"}


def lines(d):
    if d.get("status") != "ok":
        return [f"Website visitors: {d.get('status')}"]
    t = d["totals"]
    top = ", ".join(f"{p['requestPath']} {p['page_views']}" for p in d["pages"][:5])
    refs = ", ".join(f"{r['refererHost'] or '(direct/none)'} {r['visits']}" for r in d["referrers"] if r["visits"])[:200]
    est = "" if d.get("exact", True) else f" ESTIMATES (Cloudflare sampled ~1 in {d['sample_interval']:.0f}; use 7 d for exact)"
    return [f"Website ({d['days']} d, Cloudflare{est}): {t['page_views']:,} page views, {t['visits']:,} visits from outside; "
            f"returning visitors {RETURNING.split(' (')[0]}",
            f"Spanish pages: {d['spanish']['page_views']} page views; video short links (/v/): {d['video_links']['page_views']}",
            f"Top pages: {top}", f"Arrivals from: {refs}", f"Note: {d['caveat']}"]


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--days", type=int, default=7, choices=range(1, 31), metavar="1-30")
    a = ap.parse_args(argv)
    d = safe_fetch(a.days)
    if d["status"] == "ok":
        name = f"web-{dt.date.today().isoformat()}" + ("" if a.days == 7 else f"-{a.days}d") + ".json"
        (LEARN / name).write_text(json.dumps(d, indent=1, ensure_ascii=False) + "\n")
        print(f"saved content/learn/{name}")
    print("\n".join(lines(d)))
    return 0 if d["status"] == "ok" else 1


if __name__ == "__main__":
    raise SystemExit(main())
