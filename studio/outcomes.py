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

from . import lessons, webstats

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


# Dec 23 (upgrade scan round 2 DH-3): moved to studio.webstats so funnel and lessons share it; the names stay here
COUNTING_STARTED = webstats.COUNTING_STARTED
tracker_value = webstats.tracker_value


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
        why = webstats.no_days_text(f["window"])   # Dec 23 (round 2 DH-3): one wording with funnel and lessons
        src = "Cloudflare Web Analytics (content/learn/web-daily.json)"
        return [_row("Visits (arrivals)", why, src, "arrivals, not people"), _row("Referrals", why, src),
                _row("Spanish page views", why, src), _row("Tracker interactions", why, src), affiliate]
    # Dec 23 (CAL-1): a window with missing days says so, and the Spanish row names its window like the others
    # Dec 23 (round 2 DH-3): ...and a stored day that is still partial (read before its day ended) is named too
    part = webstats.window_note(p)
    src = "Cloudflare Web Analytics, " + ("complete ET days" if p["complete"] else "ET days, not all complete (see the value)")
    refs = ", ".join(f"{k} {v[1]}" for k, v in sorted(p["ref_groups"].items(), key=lambda kv: -kv[1][1]) if v[1])
    social = sum(p["ref_groups"].get(k, [0, 0])[1] for k in ("Instagram", "Facebook", "YouTube", "TikTok"))
    spanish = p.get("spanish_page_views")
    return [
        _row("Visits (arrivals)", f"{p['visits']} visits, {p['page_views']} page views ({f['window']}{part})",
             src, "arrivals, not people; owner/test visits included unless switched off"),
        # Dec 23 (round 2 review, DH-3-a): Referrals and Tracker sum the same window, so they name it and its
        # missing / partial days too, like the Visits and Spanish rows
        _row("Referrals", f"{refs or 'none'} ({f['window']}{part})", "Cloudflare referrer groups",
             f"social/video referrals {social}; per-link likely-human clicks: python -m studio.webcampaigns"),
        _row("Spanish page views", NA if spanish is None else f"{spanish} ({f['window']}{part})", "Cloudflare, /es/ paths", ""),
        _row("Tracker interactions", f"{tracker_value(p)} ({f['window']}{part})",
             "feature counts /e/<name>/ (live since Nov 29 ~5:55 PM ET)", "once per page view; /e/test/ excluded"),
        affiliate,
    ]


# Dec 23 (upgrade scan round 2 DH-4): growth-audit.json is rewritten by python -m studio.growth in the 1:05 PM report
# (docs/AUTOMATION.md), so a current audit is under 24 h old; 48 h allows one missed daily run. Older = STALE: every
# reader (outcomes, lessons, targets, oppscore, cycle) shows the audit's date and age and never presents it as current.
GROWTH_MAX_AGE_H = 48
GROWTH_REFRESH = "python -m studio.growth"


def growth_age(g, now=None):
    """Age of one language block of growth-audit.json: {"at", "age_h", "stale", "label"}. No readable "at" = stale."""
    now = now or dt.datetime.now(dt.timezone.utc)
    at = (g or {}).get("at") if isinstance(g, dict) else None
    try:
        t = dt.datetime.fromisoformat(str(at).replace("Z", "+00:00"))
        t = t if t.tzinfo else t.replace(tzinfo=dt.timezone.utc)
    except ValueError:
        return {"at": at, "age_h": None, "age": "unknown", "stale": True,
                "label": f"growth audit date unknown: STALE, not current (refresh with {GROWTH_REFRESH})"}
    age_h = (now - t).total_seconds() / 3600
    age = f"{age_h:.0f} h" if age_h < 48 else f"{age_h / 24:.1f} d"
    stale = age_h > GROWTH_MAX_AGE_H
    return {"at": at, "age_h": round(age_h, 1), "age": age, "stale": stale,
            "label": f"growth audit {t.astimezone(dt.timezone.utc):%Y-%m-%d %H:%M} UTC, {age} old"
                     + (f": STALE, not current (over {GROWTH_MAX_AGE_H} h; refresh with {GROWTH_REFRESH})" if stale else "")}


def channel_growth(lang, audit=None, now=None):
    g = (audit if audit is not None else json.loads((LEARN / "growth-audit.json").read_text()))[lang]
    med = (g.get("medians") or {}).get("views")
    name = "English channel" if lang == "en" else "Spanish channel"
    age = growth_age(g, now)
    # Dec 23 (DH-4): a stale audit's "views 24 h / 7 d" are windows ending at the audit, not now: unavailable (stricter
    # than labelling them); levels (subscribers, totals, medians) stay, dated "as of" the audit
    def win(k):
        if age["stale"]:
            return f"{NA} (audit {age['age']} old)"
        return NA if g.get(k) is None else g.get(k)
    return _row(f"{name} growth",
                ("" if not age["stale"] else f"STALE, as of {str(age['at'] or '?')[:10]} ({age['age']} old): ")
                + f"{g.get('subscribers', NA)} subscribers; views 24 h {win('views_24h')}, "
                f"7 d {win('views_7d')}; total {g.get('total_views', NA)}; "
                f"median views per public Short (48 h+) {med if med is not None else NA}",
                f"studio.growth ({g.get('at', '?')}; {age['label']})", "YouTube Data/Analytics API; views are views, not people")


def tiktok_growth():
    snaps = sorted(LEARN.glob("tiktok-*.json"))
    if not snaps:
        return _row("TikTok", NA, "Windsor tiktok_organic", "no snapshot saved yet")
    from . import opportunities  # Impl 002.3 (Dec 6): every snapshot shape; views the connector didn't report stay n/a
    d = json.loads(snaps[-1].read_text())
    rows = opportunities.tiktok_videos(snaps[-1])
    views = [v["views"] for v in rows if v.get("views") is not None]
    fol = d.get("total_new_followers_30d_listed") if isinstance(d, dict) else None
    # Dec 26 (decision windsor-one-account-dec26): the owner paused TikTok in Windsor, so no new snapshot arrives; the
    # last one says its date and never reads as today's numbers
    at = snaps[-1].stem[len("tiktok-"):][:10]
    try:
        old = (dt.datetime.now(webstats.ET).date() - dt.date.fromisoformat(at)).days > 2
    except ValueError:
        old = True
    when = f"OLD, as of {at} (TikTok numbers are paused by the owner since Dec 26; nothing newer): " if old else ""
    return _row("TikTok", f"{when}{len(rows)} videos in the snapshot; top views {max(views) if views else NA}; "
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
    from . import approvals  # Dec 23 (howto-daily-dec23): routine + How-To slots, from the config (3 a day)
    cfgs = {p: approvals.auto_cfg(p) for p in ("youtube-en", "youtube-es")}  # the daily time for videos without GTA 6
    per = {p: len(set(c["slots"]) - set(c.get("lane_slots") or []) - set(c.get("trial_slots") or [])) for p, c in cfgs.items()}  # may stay empty: apart
    rate = (f"{per['youtube-en']} a day per channel = up to {per['youtube-en'] * days} each"
            if per["youtube-en"] == per["youtube-es"] else
            f"EN {per['youtube-en']} / ES {per['youtube-es']} a day = up to {per['youtube-en'] * days} / "
            f"{per['youtube-es'] * days}")
    return _row("Published content consistency",
                ", ".join(f"{k} {len(v)}" for k, v in sorted(pub.items())) + f" verified public since {since} "
                f"(slots: {rate}" + ("; + 1 a day without GTA 6, may stay empty" if any(c.get("lane_slots") for c in cfgs.values())
                                     else "") + ")",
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
