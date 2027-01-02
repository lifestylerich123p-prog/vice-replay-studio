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
- Sweeps (Dec 14 breakdown of the Dec 1 and Dec 6 spikes): a day at 3x+ the usual page views, mostly with no referrer,
  is flagged as a possible automated sweep; once a minute/browser breakdown verifies one, it goes in
  content/learn/web-sweeps.json and the report adds a comparison without it (raw totals stay as Cloudflare reports them).
"""
import argparse
import datetime as dt
import json
import os
import sys
import urllib.error
import urllib.request
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parent.parent
LEARN = ROOT / "content" / "learn"
DAILY = LEARN / "web-daily.json"
BASELINE = LEARN / "web-baseline.json"
SWEEPS = LEARN / "web-sweeps.json"      # verified automated sweeps (audits, crawlers), with evidence; see spike_lines()
API = "https://api.cloudflare.com/client/v4/"
HOST = "vicereplay.com"
ET = ZoneInfo("America/New_York")
FIRST_DAY = dt.date(2026, 11, 18)       # first day with beacon data (checked Nov 29)
PAGE_LIMIT = 500
RETURNING = "unavailable (cookieless analytics can't recognise returning visitors)"
UNIQUE = "unavailable (Cloudflare Web Analytics offers no unique-visitor measure; visits are not people)"
# pages whose hourly arrivals and internal moves we keep (owner Nov 29 #2: the promo funnel per 24 h / 72 h / 7 d window)
FUNNEL_PATHS = ["/progress/", "/es/progreso/", "/links/", "/guides/gta-6-map-leonida-places/", "/es/guias/mapa-gta-6/",
                "/gear/", "/es/equipo/", "/",
                # Impl 002.2 (owner Dec 6): the buying pages' arrivals by referring page (homepage -> PS5 Pro guide)
                "/guides/gta-6-ps5-pro-worth-it/", "/es/guias/ps5-pro-gta-6-vale-la-pena/",
                # Dec 8 (growth + monetization directive): where storage/SSD and gift-guide arrivals come from
                "/guides/gta-6-gift-guide/", "/guides/gta-6-storage/", "/guides/gta-6-best-ssd/", "/guides/gta-6-xbox-storage-size/",
                "/es/guias/espacio-gta-6/", "/es/guias/mejor-ssd-gta-6/", "/es/guias/gta-6-xbox-almacenamiento/", "/es/guias/regalos-gta-6/",
                # Jan 1 2027: the deals pages (the store pages readers open most) got a way to buy the game
                "/guides/gta-6-deals/", "/es/guias/ofertas-gta-6/"]
SOCIAL_HOSTS = ["www.facebook.com", "m.facebook.com", "l.facebook.com", "lm.facebook.com", "web.facebook.com",
                "l.instagram.com", "www.instagram.com", "instagram.com", "www.youtube.com", "m.youtube.com", "youtube.com",
                "www.tiktok.com", "tiktok.com", "t.co"]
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
 funnel: rumPageloadEventsAdaptiveGroups(limit:2000, filter:{F, requestPath_in:$fp}, orderBy:[datetimeHour_ASC]){count sum{visits} dimensions{datetimeHour requestPath refererHost refererPath}}
 events: rumPageloadEventsAdaptiveGroups(limit:2000, filter:{F, requestPath_like:"/e/%"}, orderBy:[datetimeHour_ASC]){count dimensions{datetimeHour requestPath refererPath}}
 minutes: rumPageloadEventsAdaptiveGroups(limit:3000, filter:{F, OR:[{requestPath_like:"/v/%"},{refererPath_like:"/v/%"},{requestPath_in:$t},{refererPath_in:$t},{refererHost_in:$soc}]}, orderBy:[datetimeMinute_ASC]){count dimensions{datetimeMinute requestPath refererHost refererPath userAgentBrowser userAgentOS deviceType countryName}}
}}}""".replace("{F}", "{" + _F + "}").replace("{F,", "{" + _F + ",").replace("LIMIT", str(PAGE_LIMIT)).replace("$h:String!)", "$h:String!,$t:[string!],$fp:[string!],$soc:[string!])")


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
        "a": acct, "s": _z(start), "e": _z(end), "h": HOST, "t": typed_paths() or ["/__none__/"], "fp": FUNNEL_PATHS,
        "soc": SOCIAL_HOSTS}}))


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
        "pages": pages, "pages_truncated": len(pages) >= PAGE_LIMIT, "funnel_paths": list(FUNNEL_PATHS),
        "refs": {(r.get("dimensions") or {}).get("refererHost") or "": [r["count"], r["sum"]["visits"]] for r in a.get("refs") or []},
        "devices": {(r.get("dimensions") or {}).get("deviceType") or "?": r["count"] for r in a.get("devices") or []},
        "countries": {(r.get("dimensions") or {}).get("countryName") or "?": [r["count"], r["sum"]["visits"]] for r in a.get("countries") or []},
        "clicks": [[(r["dimensions"] or {}).get("datetimeHour"), (r["dimensions"] or {}).get("requestPath"),
                    (r["dimensions"] or {}).get("refererHost") or "", r["count"]]
                   for r in (a.get("clicks") or []) + (a.get("typed") or [])],
        # [hour, path, referrer host, referrer path (our own pages only), page views, visits]
        "funnel": [[(r["dimensions"] or {}).get("datetimeHour"), (r["dimensions"] or {}).get("requestPath"),
                    (r["dimensions"] or {}).get("refererHost") or "",
                    ((r["dimensions"] or {}).get("refererPath") or "") if ref_group((r["dimensions"] or {}).get("refererHost")) == "Internal" else "",
                    r["count"], (r.get("sum") or {}).get("visits", 0)] for r in a.get("funnel") or []],
        # minute rows for short links and social/video arrivals, to spot automated link checks (studio.webquality):
        # [minute, path, referrer host, referrer path (ours only), browser, OS, device, country, page views]
        "minutes": [[(r["dimensions"] or {}).get("datetimeMinute"), (r["dimensions"] or {}).get("requestPath"),
                     (r["dimensions"] or {}).get("refererHost") or "",
                     ((r["dimensions"] or {}).get("refererPath") or "") if ref_group((r["dimensions"] or {}).get("refererHost")) == "Internal" else "",
                     (r["dimensions"] or {}).get("userAgentBrowser") or "", (r["dimensions"] or {}).get("userAgentOS") or "",
                     (r["dimensions"] or {}).get("deviceType") or "", (r["dimensions"] or {}).get("countryName") or "",
                     r["count"]] for r in a.get("minutes") or []],
        # [hour, event path, page it was sent from (ours)] : aggregate feature-use counts, see studio/events docs
        "events": [[(r["dimensions"] or {}).get("datetimeHour"), (r["dimensions"] or {}).get("requestPath"),
                    (r["dimensions"] or {}).get("refererPath") or "", r["count"]] for r in a.get("events") or []],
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


def gaps(rec):
    """(core, side): parts of one stored answer that don't add up to its own page views.

    Dec 30: Cloudflare answered parts of a query from a rough 1-in-100 sample: the total came back empty (stored as a day
    with 0 page views), countries as 100 + 100 and link taps as 10 instead of 6, while pages and referrers were right.
    Every page view has one page, referrer and device, so in an unsampled answer those sums are equal. core = the total,
    pages, visits or referrers disagree (the answer is not used); side = devices, countries or taps (read again later)."""
    total, near = rec["page_views"], lambda a, b: abs(a - b) <= max(2, 0.03 * max(a, b))
    pages, visits = (sum(v[i] for v in rec["pages"].values()) for i in (0, 1))
    refs = sum(v[0] for v in rec["refs"].values())
    core, side = [], []
    if not total and (pages or refs):
        return ["total"], []
    if not rec.get("exact"):          # a sampled answer: its parts are separate estimates and may differ
        return [], []
    if not rec.get("pages_truncated"):
        core += [n for n, a, b in (("pages", pages, total), ("visits", visits, rec["visits"])) if not near(a, b)]
        taps = sum(v[0] for k, v in rec["pages"].items() if k.startswith("/v/"))
        if not near(taps, sum(c[3] for c in rec.get("clicks", []) if c[1].startswith("/v/"))):
            side.append("taps")
    if not near(refs, total):
        core.append("referrers")
    if not near(sum((rec.get("devices") or {}).values()), total):
        side.append("devices")
    if sum(v[0] for v in (rec.get("countries") or {}).values()) > total + max(2, 0.03 * total):
        side.append("countries")
    return core, side


def unusable(store, day, new, now):
    """Why this answer must not be stored, or "". A plain 0 is believed only when the day had nothing before and the week
    before it was quiet too, or when the day has just begun (missing data is never a 0)."""
    core, _ = gaps(new)
    if core:
        return "its " + ", ".join(core) + " and the rest don't add up"
    if new["page_views"]:
        return ""
    if (store["days"].get(day.isoformat()) or {}).get("page_views"):
        return "0 page views although some were stored before"
    before = [store["days"].get((day - dt.timedelta(days=i)).isoformat()) for i in range(1, 8)]
    if now - et_window(day)[0] >= dt.timedelta(hours=6) and any(d and d["page_views"] >= 10 for d in before):
        return "0 page views after a week with visitors"
    return ""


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
        # read again: days stored before the Nov 29 fields, and (Dec 30) days whose answer had a part missing
        if not (old and old.get("complete") and "minutes" in old and not any(gaps(old))):
            new = fetch_day(day, now, call, acct)
            if unusable(store, day, new, now) or any(gaps(new)):
                again = fetch_day(day, now, call, acct)   # one second try; the better of the two counts
                if unusable(store, day, new, now) or not any(gaps(again)):
                    new = again
            why = unusable(store, day, new, now)
            if why:                             # keep what we have (still partial) or leave the day out: never a 0
                print(f"{day}: Cloudflare's answer is not used ({why}); unavailable for now, read again next time",
                      file=sys.stderr)
            else:
                store["days"][day.isoformat()] = new
                fetched.append(day.isoformat())
        day += dt.timedelta(days=1)
    store["days"] = dict(sorted(store["days"].items()))
    if save:
        DAILY.write_text(json.dumps(store, indent=1, ensure_ascii=False) + "\n")
    return store, fetched


def refetch_funnel(days_back, now=None, call=_call, store=None, save=True):
    """Re-read ONLY the funnel rows of stored complete days (after FUNNEL_PATHS gains a page), so a new page's arrivals
    by referring page have a before-period too. Page views, visits, referrers and clicks stay as first stored; a day
    whose re-read fails keeps its old rows. Each re-read day is marked funnel_reread=<time>."""
    now = now or dt.datetime.now(dt.timezone.utc)
    store = store if store is not None else load()
    today = now.astimezone(ET).date()
    acct = account_id(call)
    done = []
    for k, rec in sorted(store["days"].items()):
        day = dt.date.fromisoformat(k)
        if not rec.get("complete") or day < max(FIRST_DAY, today - dt.timedelta(days=days_back)):
            continue
        new = fetch_day(day, now, call, acct)
        if gaps(new)[0] or (rec["page_views"] and not new["page_views"]):   # an answer without data: keep the old rows
            continue
        rec["funnel"], rec["funnel_paths"] = new["funnel"], new["funnel_paths"]
        rec["funnel_reread"] = now.replace(microsecond=0).isoformat()
        done.append(k)
    if save:
        DAILY.write_text(json.dumps(store, indent=1, ensure_ascii=False) + "\n")
    return store, done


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
    out["events"] = {}
    for d in have:
        for _h, path, _rp, n in d.get("events", []):
            if path != "/e/test/":                      # our own end-to-end checks
                out["events"][path] = out["events"].get(path, 0) + n
    out["spanish_page_views"] = sum(pv for p, (pv, _) in out["pages"].items() if p.startswith("/es/"))
    # Dec 23 (upgrade scan round 2 DH-3): which stored days are still partial (read before their day ended), so a
    # window that holds one says so instead of being labelled "complete days"
    out["partial_days"] = [[(first + dt.timedelta(days=i)).isoformat(), d.get("read_at_et")]
                           for i, d in enumerate(days) if d and not d.get("complete")]
    out["redirect_clicks"] = sum(c[3] for c in out["clicks"])
    # Dec 8 (Amazon zero-clicks audit): the 600 ms /v/ redirect often leaves before its own page view is reported, so
    # the pages it opens (funnel rows whose referring path is /v/...) count more of those taps: 92 vs 33 to Dec 8
    out["v_referred_page_views"] = sum(r[4] for d in have for r in d.get("funnel", [])
                                       if (r[3] or "").startswith("/v/") and not (r[3] or "").startswith("/v/test-"))
    return out


# Dec 23 (upgrade scan round 2 DH-3): one wording for every reader of period() (funnel, lessons, outcomes, this report):
# a window with no stored day is unavailable, never 0; a window with missing or partial days says which.
REFRESHED_BY = "refreshed by python -m studio.webstats in the 1:05 PM report"
COUNTING_STARTED = "2026-11-29"   # feature counts went live Nov 29 ~5:55 PM ET (docs/PRIVACY-FEATURE-COUNTS.md)


def no_days_text(window):
    return f"unavailable (no stored days in {window}; {REFRESHED_BY})"


def window_note(p):
    """'' for a complete window, else '; only N/7 days stored' and/or '; 2026-12-22 still partial (read 1:13 PM ET)'."""
    parts = [f"only {p['days_stored']}/{p['days']} days stored"] if p.get("days_stored", 0) < p.get("days", 0) else []
    for day, read in p.get("partial_days") or []:
        try:
            when = f"read {dt.datetime.fromisoformat(read).astimezone(ET):%-I:%M %p} ET"
        except (TypeError, ValueError):
            when = "read time unknown"
        parts.append(f"{day} still partial ({when})")
    return "".join(f"; {x}" for x in parts)


def tracker_value(p):
    """Feature counts for the window, or 'not measured' when the window ends before counting began (never a zero).
    Dec 23 (DH-3): moved here from studio.outcomes so funnel and lessons use it too (outcomes keeps the name)."""
    if p.get("last", "") < COUNTING_STARTED or p.get("events") is None:
        return f"not measured in this window (counting started {COUNTING_STARTED} evening)"
    ev = p["events"]
    partial = " (window starts before counting began: partial)" if p.get("first", "") < COUNTING_STARTED else ""
    return (", ".join(f"{k} {v}" for k, v in sorted(ev.items())) or "0 counted") + partial


def window(store, start, end):
    """Hour-resolution counts in [start's hour, end): arrivals (visits from outside) and internal moves per funnel page,
    redirect clicks per counted path, feature events. Arrivals and internal page views are kept apart so a bio tap that
    lands on /links/ and then opens /progress/ is ONE arrival and one internal move, never two arrivals."""
    from datetime import timezone
    s = start.astimezone(timezone.utc).replace(minute=0, second=0, microsecond=0)
    e = end.astimezone(timezone.utc)
    t = lambda h: dt.datetime.fromisoformat(h.replace("Z", "+00:00"))  # noqa: E731
    out = {"from_utc": _z(s), "to_utc": _z(e), "pages": {}, "clicks": {}, "events": {}, "covered": False}
    last = None
    for day in store["days"].values():
        last = max(last or dt.datetime.min.replace(tzinfo=timezone.utc),
                   dt.datetime.fromisoformat(day["window_et"][1] if day["complete"] else day["read_at_et"]))
        for h, path, rh, rp, pv, v in day.get("funnel", []):
            if s <= t(h) < e:
                a = out["pages"].setdefault(path, {"arrivals": 0, "internal": 0, "by_source": {}, "from_pages": {}})
                g = ref_group(rh)
                if g == "Internal":
                    a["internal"] += pv
                    a["from_pages"][rp or "?"] = a["from_pages"].get(rp or "?", 0) + pv
                else:
                    a["arrivals"] += pv
                    a["by_source"][g] = a["by_source"].get(g, 0) + pv
        for h, path, rh, n in day.get("clicks", []):
            if s <= t(h) < e:
                c = out["clicks"].setdefault(path, {"total": 0, "by_source": {}})
                c["total"] += n
                c["by_source"][ref_group(rh)] = c["by_source"].get(ref_group(rh), 0) + n
        for h, path, rp, n in day.get("events", []):
            if s <= t(h) < e and path != "/e/test/":
                out["events"][path] = out["events"].get(path, 0) + n
    # minute data: which arrivals were platforms' automatic link checks (studio.webquality), kept apart, never dropped
    from . import webquality
    rows = [r for day in store["days"].values() for r in day.get("minutes", []) if s <= t(r[0]) < e]
    flags = webquality.classify(rows)
    for i, r in enumerate(rows):
        if i in flags and r[1] in out["pages"]:
            a = out["pages"][r[1]]
            key = "internal_automated" if ref_group(r[2]) == "Internal" else "arrivals_automated"
            a[key] = a.get(key, 0) + r[8]
    for a in out["pages"].values():
        a["arrivals_likely_human"] = max(0, a["arrivals"] - a.get("arrivals_automated", 0))
        a["internal_likely_human"] = max(0, a["internal"] - a.get("internal_automated", 0))
    out["covered"] = bool(last and last >= e)
    return out


def load_sweeps(path=None):
    try:
        return json.loads(Path(path or SWEEPS).read_text()).get("days", {})
    except (OSError, ValueError):
        return {}


def spike_days(store, first, last, factor=3, min_pv=60, noref_share=0.8):
    """Days in first..last whose page views are >= factor x the median of the 14 stored days before, mostly with no
    referrer: the signature of a site-wide sweep (Dec 1 crawler, Dec 6 audit), not readers. A flag, never a verdict."""
    out = []
    for i in range((last - first).days + 1):
        day = first + dt.timedelta(days=i)
        d = store["days"].get(day.isoformat())
        if not d or not d.get("complete") or d["page_views"] < min_pv:
            continue
        before = sorted(store["days"][k]["page_views"] for k in
                        ((day - dt.timedelta(days=j)).isoformat() for j in range(1, 15)) if k in store["days"])
        if len(before) < 7:
            continue
        med = before[len(before) // 2]
        noref = (d.get("refs", {}).get("") or [0, 0])[0]
        if d["page_views"] >= factor * max(med, 1) and noref >= noref_share * d["page_views"]:
            out.append((day, d["page_views"], med))
    return out


def spike_lines(store, cur, prev, sweeps=None, comparable=True):
    """Week-over-week with verified sweeps taken out, and a warning for any spike nobody has explained yet.
    comparable=False (Dec 23, DH-3: a window with a partial or missing day) keeps the warnings, drops the comparison."""
    sweeps = load_sweeps() if sweeps is None else sweeps
    L, adj = [], {}
    for p in (cur, prev):
        first, last = dt.date.fromisoformat(p["first"]), dt.date.fromisoformat(p["last"])
        cut = {k: v for k, v in sweeps.items() if p["first"] <= k <= p["last"]}
        adj[p["first"]] = (p["page_views"] - sum(v["page_views"] for v in cut.values()),
                           p["visits"] - sum(v["visits"] for v in cut.values()), cut)
        for day, pv, med in spike_days(store, first, last):
            if day.isoformat() not in sweeps:
                L.append(f"⚠ {day:%b %-d}: {pv} page views, {pv / max(med, 1):.0f}x the usual {med}, mostly with no "
                         f"referrer: possibly an automated sweep. Break it down (minute/browser) before calling it a trend; "
                         f"record verified sweeps in content/learn/web-sweeps.json")
    (cpv, cvi, ccut), (ppv, pvi, pcut) = adj[cur["first"]], adj[prev["first"]]
    if (ccut or pcut) and comparable:
        what = "; ".join(f"{dt.date.fromisoformat(k):%b %-d} {v['page_views']} ({v['what']})" for k, v in sorted({**pcut, **ccut}.items()))
        L.append(f"Without verified automated sweeps ({what}): {cpv:,} vs {ppv:,} page views ({_pct(cpv, ppv)}), "
                 f"{cvi:,} vs {pvi:,} visits ({_pct(cvi, pvi)}); sweep sizes are estimates, small numbers")
    return L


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
    # Dec 23 (upgrade scan round 2 DH-3): no stored day = unavailable (it printed "0 page views, 0 visits"); a window
    # with a partial day was labelled "complete days" with "[only 7/7 days stored]" and compared week on week
    if not cur["days_stored"]:
        L = [f"Website, last 7 days ET ({lab(cur)}): {no_days_text(cur['first'] + '..' + cur['last'] + ' ET')}"]
    else:
        L = [f"Website, last 7 {'complete ' if cur['complete'] else ''}days ET ({lab(cur)}){est}: {cur['page_views']:,} page views, "
             f"{cur['visits']:,} visits (arrivals from outside, not people)"
             + ("" if cur["complete"] else f" [{window_note(cur)[2:] or 'not complete'}]")]
    comparable = cur["complete"] and prev["complete"]
    if prev["days_stored"] == 7 and comparable:
        L.append(f"Previous 7 days ({lab(prev)}): {prev['page_views']:,} page views, {prev['visits']:,} visits; change "
                 f"{_pct(cur['page_views'], prev['page_views'])} page views, {_pct(cur['visits'], prev['visits'])} visits")
    elif prev["days_stored"] == 7:
        L.append(f"Previous 7 days ({lab(prev)}): {prev['page_views']:,} page views, {prev['visits']:,} visits; change not "
                 f"computed (a partial or missing day is never compared with complete days: "
                 f"{(window_note(cur) or window_note(prev))[2:] or 'not complete'})")
    elif dt.date.fromisoformat(prev["first"]) < FIRST_DAY:
        L.append(f"Previous 7 days ({lab(prev)}): not comparable (data starts {FIRST_DAY:%b %-d}; {prev['days_stored']}/7 days)")
    else:   # Dec 23 (round 2 review, DH-3-b): "data starts Nov 18" was the wrong reason for a later window with gaps
        L.append(f"Previous 7 days ({lab(prev)}): not comparable (only {prev['days_stored']}/7 days stored; {REFRESHED_BY})")
    if prev["days_stored"] == 7:
        L += spike_lines(store, cur, prev, comparable=comparable)
    # counter health (Nov 29: every page now loads the counter through the "don't count me" loader; this container
    # can't reach Cloudflare's hosts to watch it fire, so the data itself is the check)
    loader_live = dt.datetime(2026, 11, 29, 22, 55, tzinfo=dt.timezone.utc)
    since = [d for d in store["days"].values() if dt.datetime.fromisoformat(d["window_et"][1]) > loader_live]
    if since and (now - loader_live) > dt.timedelta(hours=12):
        pv_after = sum(r[4] for d in since for r in d.get("funnel", []) if dt.datetime.fromisoformat(r[0].replace("Z", "+00:00")) >= loader_live)
        L.append(("Counter health: OK, " if pv_after else "⚠ Counter health: NO page views on the main pages since the loader change; check it, ")
                 + f"{pv_after} main-page views since Nov 29 5:55 PM ET")
    if today:
        L.append(f"Today (PARTIAL, through {dt.datetime.fromisoformat(today['window_et'][1]):%-I:%M %p} ET): "
                 f"{today['page_views']:,} page views, {today['visits']:,} visits")
    else:
        L.append("Today: unavailable (Cloudflare gave no data for it; never a 0)")
    if cur["days_stored"]:   # Dec 23 (DH-3): with no stored day these sums are not zeros, so they are not printed
        groups = sorted(((g, v) for g, (_, v) in cur["ref_groups"].items() if g != "Internal"), key=lambda x: -x[1])
        L.append("Visits by source: " + ", ".join(f"{g} {v}" for g, v in groups) + f" (sum {sum(v for _, v in groups)})")
        landing = sorted(((p, v) for p, (_, v) in cur["pages"].items() if v), key=lambda x: -x[1])[:6]
        L.append("Top landing pages (visits): " + ", ".join(f"{p} {v}" for p, v in landing))
        L.append(f"Spanish pages: {cur['spanish_page_views']} page views; redirect clicks (/v/ + typed short paths): "
                 f"{cur['redirect_clicks']}")
        ev = cur.get("events") or {}
        L.append("Tracker/map feature counts (page views where it was used, not people; live since Nov 29 evening): " +
                 (", ".join(f"{k.strip('/').split('/')[-1]} {v}" for k, v in sorted(ev.items())) if ev else "none in this period"))
    L.append(f"Not measurable: unique visitors {UNIQUE.split(' (')[0]}; returning visitors {RETURNING.split(' (')[0]}; "
             f"affiliate clicks {AFFILIATE.split(' (')[0]} (Associates report only)")
    from . import webquality
    days = [store["days"].get((end - dt.timedelta(days=i)).isoformat()) for i in range(7)]
    rows = [r for d in days if d for r in d.get("minutes", [])]
    if rows:
        raw, auto, _f = webquality.split(rows)
        L.append(f"Automated link checks: {auto} of the {raw} short-link and social page views look like platforms "
                 f"opening links the minute they appear (studio.webquality; likely, not certain), so they are not viewers")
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
    ap.add_argument("--refetch-funnel", type=int, metavar="DAYS", help="re-read only the funnel rows of stored complete days")
    a = ap.parse_args(argv)
    try:
        if a.refetch_funnel:
            _, done = refetch_funnel(a.refetch_funnel)
            print(f"funnel rows re-read for {len(done)} complete days: {', '.join(done) or 'none'}")
            return 0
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
