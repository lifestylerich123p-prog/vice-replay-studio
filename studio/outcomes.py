"""Business outcomes on one screen (owner Nov 29, "Research-backed expansion" #11: "measure business outcomes, not
activity": organic search, qualified visits, tracker interactions, subscriber conversion, referrals, affiliate clicks,
commissions, first-pass quality, operating costs, repeated errors).

    python -m studio.outcomes          # the scorecard; every row names its source and window
    python -m studio.outcomes --json
    python -m studio.outcomes --save   # also stores today's snapshot in content/learn/business-baselines.json and
                                       # shows the change vs the Nov 30 baseline at 7 / 28 / 90 days when reached

Nothing here is new measurement: it reads what the other tools already store (Search Console snapshots, Cloudflare
daily store, feature counts, growth audit, Associates import/snapshot, approvals, credits, lessons). A row that can't
be computed says "unavailable" and why; it is never shown as zero. Visits are arrivals, not people; Search Console
lags ~2 days; zero Spanish impressions is "none yet", not proof of non-indexing.
"""
import argparse
import datetime as dt
import json
import sys
from pathlib import Path

from . import lessons

ROOT = Path(__file__).resolve().parent.parent
LEARN = ROOT / "content" / "learn"
NA = "unavailable"


def _row(name, value, source, note=""):
    return {"outcome": name, "value": value, "source": source, "note": note}


def _safe(name, source, fn):
    try:
        return fn()
    except Exception as e:  # noqa: BLE001 - one missing source never hides the others
        return _row(name, f"{NA} ({str(e)[:80]})", source)


def organic_search():
    snaps = sorted(LEARN.glob("searchconsole-[0-9][0-9][0-9][0-9]-[0-9][0-9]-[0-9][0-9].json"))
    if not snaps:
        return _row("Organic search", NA, "Search Console (Windsor)", "no snapshot saved yet")
    d = json.loads(snaps[-1].read_text())
    # Dec 8: the saved snapshots keep the 7-day sums under "totals" (no "7d" key) and many have no "pages_28d";
    # reading only "7d" showed "unavailable" for every snapshot, and a missing page list printed a false "0".
    w7 = d.get("7d") or d.get("totals") or {}
    window = w7.get("window") or ("7 d" if "last_7d" in d.get("source", "") or "7d" in d else "window not stated")
    if "pages_28d" in d:
        es = sum(1 for p in d["pages_28d"] if p.startswith("/es/"))
        es_txt = f"Spanish pages with impressions (28 d): {es}"
    elif "pages_7d" in d:
        es = sum(1 for p in d["pages_7d"] if p.startswith("/es/"))
        es_txt = f"pages with impressions (7 d): {len(d['pages_7d'])}, Spanish: {es}"
    else:
        es_txt = f"Spanish pages with impressions (28 d): {NA} (no page list in this snapshot)"
    age = (dt.date.today() - dt.date.fromisoformat(snaps[-1].stem.split("searchconsole-")[1])).days
    return _row("Organic search", f"{w7.get('clicks', NA)} clicks / {w7.get('impressions', NA)} impressions ({window}); {es_txt}",
                f"{snaps[-1].name} ({age} d old)",
                "Search Console lags ~2 days; 0 Spanish impressions = none yet, not proof of non-indexing")


COUNTING_STARTED = "2026-11-29"   # feature counts went live Nov 29 ~5:55 PM ET (docs/PRIVACY-FEATURE-COUNTS.md)


def tracker_value(p):
    """Feature counts for the window, or 'not measured' when the window ends before counting began (never a zero)."""
    if p.get("last", "") < COUNTING_STARTED or p.get("events") is None:
        return f"not measured in this window (counting started {COUNTING_STARTED} evening)"
    ev = p["events"]
    partial = " (window starts before counting began: partial)" if p.get("first", "") < COUNTING_STARTED else ""
    return (", ".join(f"{k} {v}" for k, v in sorted(ev.items())) or "0 counted") + partial


def visits_and_referrals():
    from . import funnel
    f = funnel.funnel()
    p = f["period"]
    affiliate = _row("Affiliate clicks -> orders -> commissions",
                     f"{f['amazon'].get('clicks', NA)} clicks, {f['amazon'].get('ordered', NA)} ordered, "
                     f"{f['amazon'].get('shipped', NA)} shipped, ${f['amazon'].get('earnings', NA)}",
                     f["amazon"].get("source", NA), "ordered is never earnings; a commission is confirmed only by an Associates report")
    if not p.get("days_stored"):
        # Dec 23 (upgrade scan CAL-1): when the Cloudflare store has no day in the window (7+ days without the 1:05 PM
        # refresh), period() sums nothing and every count came out 0: missing data is "unavailable", never 0
        why = f"{NA} (no stored days in {f['window']}; refreshed by python -m studio.webstats in the 1:05 PM report)"
        src = "Cloudflare Web Analytics (content/learn/web-daily.json)"
        return [_row("Visits (arrivals)", why, src, "arrivals, not people"), _row("Referrals", why, src),
                _row("Spanish page views", why, src), _row("Tracker interactions", why, src), affiliate]
    # Dec 23 (CAL-1): a window with missing days says so, and the Spanish row names its window like the others
    part = "" if p["days_stored"] == p["days"] else f"; only {p['days_stored']}/{p['days']} days stored"
    refs = ", ".join(f"{k} {v[1]}" for k, v in sorted(p["ref_groups"].items(), key=lambda kv: -kv[1][1]) if v[1])
    social = sum(p["ref_groups"].get(k, [0, 0])[1] for k in ("Instagram", "Facebook", "YouTube", "TikTok"))
    spanish = p.get("spanish_page_views")
    return [
        _row("Visits (arrivals)", f"{p['visits']} visits, {p['page_views']} page views ({f['window']}{part})",
             "Cloudflare Web Analytics, complete ET days", "arrivals, not people; owner/test visits included unless switched off"),
        _row("Referrals", refs or "none", "Cloudflare referrer groups",
             f"social/video referrals {social}; per-link likely-human clicks: python -m studio.webcampaigns"),
        _row("Spanish page views", NA if spanish is None else f"{spanish} ({f['window']}{part})", "Cloudflare, /es/ paths", ""),
        _row("Tracker interactions", tracker_value(p),
             "feature counts /e/<name>/ (live since Nov 29 ~5:55 PM ET)", "once per page view; /e/test/ excluded"),
        affiliate,
    ]


def channel_growth(lang):
    g = json.loads((LEARN / "growth-audit.json").read_text())[lang]
    med = (g.get("medians") or {}).get("views")
    name = "English channel" if lang == "en" else "Spanish channel"
    return _row(f"{name} growth",
                f"{g.get('subscribers', NA)} subscribers; views 24 h {g.get('views_24h') if g.get('views_24h') is not None else NA}, "
                f"7 d {g.get('views_7d') if g.get('views_7d') is not None else NA}; total {g.get('total_views', NA)}; "
                f"median views per public Short (48 h+) {med if med is not None else NA}",
                f"studio.growth ({g.get('at', '?')})", "YouTube Data/Analytics API; views are views, not people")


def tiktok_growth():
    snaps = sorted(LEARN.glob("tiktok-*.json"))
    if not snaps:
        return _row("TikTok", NA, "Windsor tiktok_organic", "no snapshot saved yet")
    from . import opportunities  # Impl 002.3 (Dec 6): every snapshot shape; views the connector didn't report stay n/a
    d = json.loads(snaps[-1].read_text())
    rows = opportunities.tiktok_videos(snaps[-1])
    views = [v["views"] for v in rows if v.get("views") is not None]
    fol = d.get("total_new_followers_30d_listed") if isinstance(d, dict) else None
    return _row("TikTok", f"{len(rows)} videos in the snapshot; top views {max(views) if views else NA}; "
                f"new followers (listed videos, 30 d) {fol if fol is not None else NA}",
                snaps[-1].name, "comments/shares/saves/profile visits: unavailable through the connector")


def instagram_growth():
    d = json.loads((LEARN / "ig-stats.json").read_text())
    likes = sorted(r.get("likes") or 0 for r in d)
    return _row("Instagram", f"{len(d)} posts; median likes {likes[len(likes) // 2] if likes else NA}; views/reach {NA}",
                "studio.ig_stats", "views and reach need the instagram_manage_insights permission (not granted)")


def guide_engagement(days=7):
    from . import webstats
    w = webstats.load()["days"]   # Dec 23 (CAL-1): the same store funnel reads, so a test can hand both one fixture
    done = sorted(k for k, v in w.items() if v.get("complete"))[-days:]
    if not done:
        return _row("Guide engagement", f"{NA} (no complete day stored)", "Cloudflare, complete ET days")
    en = es = 0
    for k in done:
        for path, n in (w[k].get("pages") or {}).items():
            n = n[0] if isinstance(n, list) else n
            if path.startswith("/es/guias/"):
                es += n
            elif path.startswith("/guides/"):
                en += n
    return _row("Guide engagement", f"guide page views {en} EN / {es} ES ({done[0] if done else '?'}..{done[-1] if done else '?'})",
                "Cloudflare, complete ET days", "page views incl. owner/test visits; not people")


def publishing_consistency(days=7):
    import datetime as dt
    since = (dt.date.today() - dt.timedelta(days=days)).isoformat()
    rows = [json.loads(x) for x in (LEARN / "publish-verify.jsonl").read_text().splitlines() if x.strip()]
    first = min((str(r.get("at", ""))[:10] for r in rows if r.get("at")), default="?")
    pub = {}
    for r in rows:
        if r.get("result") == "PUBLIC" and str(r.get("slot", ""))[:10] >= since:
            pub.setdefault(r["platform"], set()).add(r["video"])
    return _row("Published content consistency",
                ", ".join(f"{k} {len(v)}" for k, v in sorted(pub.items())) + f" verified public since {since} "
                f"(slots: 2 a day per channel = up to {2 * days} each)",
                "publish-verify.jsonl (YouTube status read back)",
                f"verification log starts {first}: earlier days are not counted (unavailable, not zero); "
                "owner-posted videos not counted")


def scorecard():
    rows = [_safe("English channel growth", "studio.growth", lambda: channel_growth("en")),
            _safe("Spanish channel growth", "studio.growth", lambda: channel_growth("es")),
            _safe("TikTok", "Windsor", tiktok_growth), _safe("Instagram", "studio.ig_stats", instagram_growth),
            _safe("Organic search", "Search Console", organic_search)]
    r = _safe("Visits", "Cloudflare", visits_and_referrals)
    rows += r if isinstance(r, list) else [r]
    m = lessons.metrics()
    rows += [
        _row("Subscriber conversion", m["subscriber_conversion"], "studio.growth audit (matched ages)"),
        _row("First-pass quality", m["first_pass_publishing_approval"], "approvals.json history"),
        _row("Corrections after production", m["factual_corrections_after_production"], "cut-claims.json"),
        _row("Repeated errors", f"{m['repeated_mistakes']}; recurrence rate {m['recurrence_rate']}", "lessons.json"),
        _row("Operating costs", m["operating_costs"], "studio.credits (verified balance or UNVERIFIED)",
             "development spend authorised: $0"),
    ]
    rows.insert(rows.index(next(r for r in rows if r["outcome"].startswith("Visits"))) + 1 if any(
        r["outcome"].startswith("Visits") for r in rows) else len(rows), _safe("Guide engagement", "Cloudflare", guide_engagement))
    rows.append(_safe("Published content consistency", "publish-verify.jsonl", publishing_consistency))
    return rows


BASELINES = LEARN / "business-baselines.json"
BASELINE_DAY = "2026-11-30"   # owner Nov 30: baselines, then 7 / 28 / 90-day comparisons


def save(rows, today=None, path=None):
    """Stores today's scorecard (one snapshot per day) and returns the checkpoints reached vs the baseline."""
    import datetime as dt
    path = Path(path or BASELINES)
    today = today or dt.date.today().isoformat()
    d = json.loads(path.read_text()) if path.exists() else {"_note": "studio.outcomes --save; baseline = " + BASELINE_DAY,
                                                             "snapshots": {}}
    d["snapshots"][today] = {r["outcome"]: {"value": r["value"], "source": r["source"]} for r in rows}
    path.write_text(json.dumps(d, indent=1, ensure_ascii=False) + "\n")
    base = dt.date.fromisoformat(BASELINE_DAY)
    age = (dt.date.fromisoformat(today) - base).days
    return [n for n in (7, 28, 90) if age >= n and (base + dt.timedelta(days=n)).isoformat() in d["snapshots"]]


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--save", action="store_true")
    a = ap.parse_args(argv)
    rows = scorecard()
    if a.save:
        reached = save(rows)
        print(f"saved to {BASELINES.name}; checkpoints reached vs the {BASELINE_DAY} baseline: "
              f"{', '.join(f'{n} d' for n in reached) or 'none yet'}")
    if a.json:
        print(json.dumps(rows, indent=1, ensure_ascii=False))
        return 0
    for r in rows:
        print(f"{r['outcome']}: {r['value']}")
        print(f"    source: {r['source']}" + (f" | {r['note']}" if r["note"] else ""))
    return 0


if __name__ == "__main__":
    sys.exit(main())
