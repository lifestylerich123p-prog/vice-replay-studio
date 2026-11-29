"""Website traffic from Cloudflare Web Analytics, read-only (owner Nov 29: key with Account Analytics Read only).

    python -m studio.webstats              # refresh the per-day store (last 14 ET days + today) and print the report
    python -m studio.webstats --backfill 30
    python -m studio.webstats --rolling 7  # one rolling 7x24 h window (what the Nov 29 baseline used)

How it reads: the network proxy adds the owner's key to requests for api.cloudflare.com (an environment network
secret), so no key is in the environment variables or the repo. The account is found at run time (GET /accounts);
its ID is never written to a file in git.

Owner Nov 29 ("Website traffic, audience conversion and revenue") accuracy rules, built in here:
- Days are America/New_York calendar days, the same zone as every other report. Each day is read as its own window
  (00:00-24:00 ET), which keeps Cloudflare from sampling it; the day in progress is stored as PARTIAL with the time
  it was read, and is never compared with completed days.
- Sampling comes from Cloudflare's own metadata (avg.sampleInterval and the 95% confidence interval), never from
  how round the numbers look. Any window with sampleInterval > 1 is marked ESTIMATE with its interval.
- Measures kept apart: page views (page loads that ran the cookieless beacon; bots excluded with bot = 0), visits
  (Cloudflare: page views whose referrer is not vicereplay.com, i.e. arrivals from outside; NOT people), referral
  sources (grouped by host), redirect clicks (our counted /v/ links and typed short paths, see studio.sitelinks),
  affiliate clicks (UNAVAILABLE here: affiliate links go straight to amazon.com, so only the Associates report counts
  them), unique visitors and returning visitors (UNAVAILABLE: the API offers no unique-visitor measure, checked by
  schema introspection on Nov 29; the beacon is cookieless).
- Comparisons use equivalent periods: the last 7 complete ET days against the 7 complete days before them.
- Every number includes the owner's own visits and our browser checks; Cloudflare can't separate them, so small
  changes are never called audience growth. Missing data is "unavailable", never 0.
"""
import argparse
import datetime as dt
import json
import os
import urllib.error
import urllib.request
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parent.parent
LEARN = ROOT / "content" / "learn"
DAILY = LEARN / "web-daily.json"
BASELINE = LEARN / "web-baseline.json"
API = "https://api.cloudflare.com/client/v4/"
HOST = "vicereplay.com"
ET = ZoneInfo("America/New_York")
FIRST_DAY = dt.date(2026, 11, 18)       # first day with beacon data (checked Nov 29)
PAGE_LIMIT = 500
RETURNING = "unavailable (cookieless analytics can't recognise returning visitors)"
UNIQUE = "unavailable (Cloudflare Web Analytics offers no unique-visitor measure; visits are not people)"
AFFILIATE = "unavailable here (affiliate links go straight to amazon.com: only an imported Associates report counts them)"

# referrer host -> group. Order matters: the first match wins.
REF_GROUPS = [
    ("Google", lambda h: "google." in h or h.startswith("com.google.")),   # web search + the Android Google app
    ("Bing", lambda h: h.endswith("bing.com")),
    ("DuckDuckGo", lambda h: h.endswith("duckduckgo.com")),
    ("Instagram", lambda h: h.endswith("instagram.com")),
    ("Facebook", lambda h: h.endswith(("facebook.com", "fb.com", "messenger.com"))),
    ("YouTube", lambda h: h.endswith(("youtube.com", "youtu.be"))),
    ("TikTok", lambda h: h.endswith("tiktok.com")),
    ("Reddit", lambda h: h.endswith("reddit.com")),
    ("X/Twitter", lambda h: h in ("t.co", "twitter.com", "x.com")),
]


def ref_group(host):
    h = (host or "").lower().strip()
    if not h:
        return "Direct / none"
    if h == HOST or h.endswith("." + HOST):
        return "Internal"
    return next((name for name, test in REF_GROUPS if test(h)), "Other")


_F = "datetime_geq:$s, datetime_lt:$e, requestHost:$h, bot:0"
QUERY = """query($a:String!,$s:Time!,$e:Time!,$h:String!){viewer{accounts(filter:{accountTag:$a}){
 total: rumPageloadEventsAdaptiveGroups(limit:1, filter:{F}){count sum{visits} avg{sampleInterval}
   confidence(level:0.95){count{estimate lower upper isValid sampleSize}}}
 bots: rumPageloadEventsAdaptiveGroups(limit:1, filter:{datetime_geq:$s, datetime_lt:$e, requestHost:$h, bot_gt:0}){count}
 pages: rumPageloadEventsAdaptiveGroups(limit:LIMIT, filter:{F}, orderBy:[count_DESC]){count sum{visits} dimensions{requestPath}}
 refs: rumPageloadEventsAdaptiveGroups(limit:100, filter:{F}, orderBy:[count_DESC]){count sum{visits} dimensions{refererHost}}
 devices: rumPageloadEventsAdaptiveGroups(limit:5, filter:{F}, orderBy:[count_DESC]){count dimensions{deviceType}}
 countries: rumPageloadEventsAdaptiveGroups(limit:10, filter:{F}, orderBy:[count_DESC]){count sum{visits} dimensions{countryName}}
 clicks: rumPageloadEventsAdaptiveGroups(limit:1000, filter:{F, requestPath_like:"/v/%"}, orderBy:[datetimeHour_ASC]){count dimensions{datetimeHour requestPath refererHost}}
 typed: rumPageloadEventsAdaptiveGroups(limit:1000, filter:{F, requestPath_in:$t}, orderBy:[datetimeHour_ASC]){count dimensions{datetimeHour requestPath refererHost}}
}}}""".replace("{F}", "{" + _F + "}").replace("{F,", "{" + _F + ",").replace("LIMIT", str(PAGE_LIMIT)).replace("$h:String!)", "$h:String!,$t:[string!])")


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


def typed_paths():
    try:
        from . import sitelinks
        return sorted(sitelinks.typed_paths())
    except (ImportError, AttributeError):
        return []


def _z(t):
    return t.astimezone(dt.timezone.utc).isoformat().replace("+00:00", "Z")


def et_window(day):
    """ET calendar day -> (start, end) aware datetimes; DST-safe (a day can be 23 or 25 hours)."""
    start = dt.datetime.combine(day, dt.time(0), ET)
    return start, dt.datetime.combine(day + dt.timedelta(days=1), dt.time(0), ET)


def _accounts(resp):
    if resp.get("errors"):
        msg = "; ".join(e.get("message", "?") for e in resp["errors"])[:200]
        if "not authorized" in msg:
            msg += " (the key needs Account Analytics: Read on this account)"
        raise Unavailable(f"Cloudflare GraphQL: {msg}")
    accts = ((resp.get("data") or {}).get("viewer") or {}).get("accounts") or []
    if not accts:
        raise Unavailable("Cloudflare GraphQL returned no account data")
    return accts[0]


def query(start, end, call=_call, acct=None):
    acct = acct or account_id(call)
    return _accounts(call("POST", "graphql", {"query": QUERY, "variables": {
        "a": acct, "s": _z(start), "e": _z(end), "h": HOST, "t": typed_paths() or ["/__none__/"]}}))


def window_record(a, start, end, complete, now):
    """One window's GraphQL data -> a stored record. Sampling only from Cloudflare's metadata."""
    tot = (a.get("total") or [{"count": 0, "sum": {"visits": 0}}])[0]   # no rows = the beacon saw nothing: a real 0
    sample = float((tot.get("avg") or {}).get("sampleInterval") or 1)
    conf = (tot.get("confidence") or {}).get("count") or {}
    pages = {(r.get("dimensions") or {}).get("requestPath") or "": [r["count"], r["sum"]["visits"]] for r in a.get("pages") or []}
    rec = {
        "window_et": [start.astimezone(ET).isoformat(timespec="minutes"), end.astimezone(ET).isoformat(timespec="minutes")],
        "complete": complete, "read_at_et": now.astimezone(ET).isoformat(timespec="minutes"),
        "sample_interval": sample, "exact": sample <= 1.0,
        "page_views": tot["count"], "visits": tot["sum"]["visits"],
        "bot_page_views": sum(r["count"] for r in a.get("bots") or []),
        "pages": pages, "pages_truncated": len(pages) >= PAGE_LIMIT,
        "refs": {(r.get("dimensions") or {}).get("refererHost") or "": [r["count"], r["sum"]["visits"]] for r in a.get("refs") or []},
        "devices": {(r.get("dimensions") or {}).get("deviceType") or "?": r["count"] for r in a.get("devices") or []},
        "countries": {(r.get("dimensions") or {}).get("countryName") or "?": [r["count"], r["sum"]["visits"]] for r in a.get("countries") or []},
        "clicks": [[(r["dimensions"] or {}).get("datetimeHour"), (r["dimensions"] or {}).get("requestPath"),
                    (r["dimensions"] or {}).get("refererHost") or "", r["count"]]
                   for r in (a.get("clicks") or []) + (a.get("typed") or [])],
    }
    if not rec["exact"]:
        rec["confidence_95"] = {k: conf.get(k) for k in ("lower", "upper", "sampleSize", "isValid")}
    return rec


def fetch_day(day, now=None, call=_call, acct=None):
    now = now or dt.datetime.now(dt.timezone.utc)
    start, end = et_window(day)
    complete = now >= end
    stop = end if complete else now.replace(microsecond=0)
    return window_record(query(start, stop, call, acct), start, stop, complete, now)


def load():
    return json.loads(DAILY.read_text()) if DAILY.exists() else {"source": "studio.webstats (Cloudflare Web Analytics)", "days": {}}


def update(days_back=14, now=None, call=_call, store=None, save=True):
    """Refresh the per-day store: every day not yet stored as complete, from days_back ago through today."""
    now = now or dt.datetime.now(dt.timezone.utc)
    store = store if store is not None else load()
    today = now.astimezone(ET).date()
    acct = account_id(call)
    day = max(FIRST_DAY, today - dt.timedelta(days=days_back))
    fetched = []
    while day <= today:
        old = store["days"].get(day.isoformat())
        if not (old and old.get("complete")):
            store["days"][day.isoformat()] = fetch_day(day, now, call, acct)
            fetched.append(day.isoformat())
        day += dt.timedelta(days=1)
    store["days"] = dict(sorted(store["days"].items()))
    if save:
        DAILY.write_text(json.dumps(store, indent=1, ensure_ascii=False) + "\n")
    return store, fetched


def period(store, first, last):
    """Sum stored days first..last (ET dates, inclusive). exact/complete only if every day is."""
    days = [store["days"].get((first + dt.timedelta(days=i)).isoformat()) for i in range((last - first).days + 1)]
    have = [d for d in days if d]
    out = {"first": first.isoformat(), "last": last.isoformat(), "days": len(days), "days_stored": len(have),
           "complete": len(have) == len(days) and all(d["complete"] for d in have),
           "exact": all(d["exact"] for d in have), "page_views": 0, "visits": 0, "pages": {}, "ref_groups": {},
           "refs": {}, "clicks": [], "bot_page_views": 0}
    for d in have:
        out["page_views"] += d["page_views"]
        out["visits"] += d["visits"]
        out["bot_page_views"] += d.get("bot_page_views", 0)
        for p, (pv, v) in d["pages"].items():
            a = out["pages"].setdefault(p, [0, 0])
            a[0] += pv
            a[1] += v
        for h, (pv, v) in d["refs"].items():
            a = out["refs"].setdefault(h, [0, 0])
            a[0] += pv
            a[1] += v
            g = out["ref_groups"].setdefault(ref_group(h), [0, 0])
            g[0] += pv
            g[1] += v
        out["clicks"] += d.get("clicks", [])
    out["spanish_page_views"] = sum(pv for p, (pv, _) in out["pages"].items() if p.startswith("/es/"))
    out["redirect_clicks"] = sum(c[3] for c in out["clicks"])
    return out


def last_complete(store, now=None):
    now = now or dt.datetime.now(dt.timezone.utc)
    return now.astimezone(ET).date() - dt.timedelta(days=1)


def _pct(a, b):
    return "n/a (previous period 0)" if not b else f"{(a - b) / b * 100:+.0f}%"


def report_lines(store, now=None):
    """The daily report's website block: completed 7 days vs the 7 before, today's partial day, quality notes."""
    now = now or dt.datetime.now(dt.timezone.utc)
    end = last_complete(store, now)
    cur = period(store, end - dt.timedelta(days=6), end)
    prev = period(store, end - dt.timedelta(days=13), end - dt.timedelta(days=7))
    today = store["days"].get(now.astimezone(ET).date().isoformat())
    lab = lambda p: f"{dt.date.fromisoformat(p['first']):%b %-d}-{dt.date.fromisoformat(p['last']):%b %-d}"  # noqa: E731
    est = "" if cur["exact"] else " ESTIMATE (Cloudflare sampled)"
    L = [f"Website, last 7 complete days ET ({lab(cur)}){est}: {cur['page_views']:,} page views, {cur['visits']:,} visits "
         f"(arrivals from outside, not people)" + ("" if cur["complete"] else f" [only {cur['days_stored']}/7 days stored]")]
    if prev["days_stored"] == 7:
        L.append(f"Previous 7 days ({lab(prev)}): {prev['page_views']:,} page views, {prev['visits']:,} visits; change "
                 f"{_pct(cur['page_views'], prev['page_views'])} page views, {_pct(cur['visits'], prev['visits'])} visits")
    else:
        L.append(f"Previous 7 days ({lab(prev)}): not comparable (data starts {FIRST_DAY:%b %-d}; {prev['days_stored']}/7 days)")
    if today:
        L.append(f"Today (PARTIAL, through {dt.datetime.fromisoformat(today['window_et'][1]):%-I:%M %p} ET): "
                 f"{today['page_views']:,} page views, {today['visits']:,} visits")
    groups = sorted(((g, v) for g, (_, v) in cur["ref_groups"].items() if g != "Internal"), key=lambda x: -x[1])
    L.append("Visits by source: " + ", ".join(f"{g} {v}" for g, v in groups) + f" (sum {sum(v for _, v in groups)})")
    landing = sorted(((p, v) for p, (_, v) in cur["pages"].items() if v), key=lambda x: -x[1])[:6]
    L.append("Top landing pages (visits): " + ", ".join(f"{p} {v}" for p, v in landing))
    L.append(f"Spanish pages: {cur['spanish_page_views']} page views; redirect clicks (/v/ + typed short paths): "
             f"{cur['redirect_clicks']}")
    L.append(f"Not measurable: unique visitors {UNIQUE.split(' (')[0]}; returning visitors {RETURNING.split(' (')[0]}; "
             f"affiliate clicks {AFFILIATE.split(' (')[0]} (Associates report only)")
    L.append("Includes the owner's own visits and our browser checks (Cloudflare can't separate them)")
    return L


# ---- one rolling window (the Nov 29 baseline was read this way) ---------------------------------------------------
def fetch(days=7, now=None, call=_call):
    end = (now or dt.datetime.now(dt.timezone.utc)).replace(microsecond=0)
    start = end - dt.timedelta(days=days)
    rec = window_record(query(start, end, call), start, end, True, end)
    rec.update({"days": days, "from_utc": _z(start), "to_utc": _z(end)})
    return rec


def safe_fetch(days=7):
    try:
        return {"status": "ok", **fetch(days)}
    except Unavailable as e:
        return {"status": f"unavailable ({e})"}


def lines(d):
    """Summary of one rolling window (studio.status)."""
    if d.get("status", "ok") != "ok":
        return [f"Website visitors: {d.get('status')}"]
    est = "" if d["exact"] else f" ESTIMATE (Cloudflare sampled ~1 in {d['sample_interval']:.0f})"
    groups = {}
    for h, (_, v) in d["refs"].items():
        groups[ref_group(h)] = groups.get(ref_group(h), 0) + v
    src = ", ".join(f"{g} {v}" for g, v in sorted(groups.items(), key=lambda x: -x[1]) if g != "Internal")
    top = ", ".join(f"{p} {pv}" for p, (pv, _) in sorted(d["pages"].items(), key=lambda x: -x[1][0])[:5])
    spanish = sum(pv for p, (pv, _) in d["pages"].items() if p.startswith("/es/"))
    clicks = sum(c[3] for c in d["clicks"])
    return [f"Website (rolling {d['days']} d to now, Cloudflare{est}): {d['page_views']:,} page views, "
            f"{d['visits']:,} visits (arrivals from outside, not people)",
            f"Visits by source: {src}", f"Spanish pages: {spanish} page views; redirect clicks (/v/ + typed): {clicks}",
            f"Top pages: {top}", "Includes the owner's own visits and our browser checks"]


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--backfill", type=int, default=14, metavar="DAYS")
    ap.add_argument("--rolling", type=int, metavar="DAYS", help="print one rolling window instead (not stored)")
    a = ap.parse_args(argv)
    try:
        if a.rolling:
            print("\n".join(lines({"status": "ok", **fetch(a.rolling)})))
            return 0
        store, fetched = update(a.backfill)
    except Unavailable as e:
        print(f"Website visitors: unavailable ({e})")
        return 1
    print(f"stored {len(store['days'])} ET days in content/learn/web-daily.json (read now: {', '.join(fetched) or 'none'})")
    print("\n".join(report_lines(store)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
