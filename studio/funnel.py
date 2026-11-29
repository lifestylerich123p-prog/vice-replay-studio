"""Traffic -> revenue funnel and the owner's growth milestones (owner Nov 29, "Website traffic, audience conversion and
revenue" #10-#11). Reads what we already store; no network.

    python -m studio.funnel            # funnel stages + milestone progress (last 7 complete ET days)

Stages, each with its own source and period, never mixed:
  website visits / buying-guide page views   Cloudflare (studio.webstats store), last 7 complete ET days
  affiliate clicks / ordered / shipped / earnings   Amazon Associates: an imported report (studio.revenue) or, failing
                                                    that, the owner's latest dashboard snapshot, labelled with ITS period
Ordered items are not earnings; only shipped, non-returned items earn, and a commission is "confirmed" only when an
Associates report shows it. No ratio is computed across stages that cover different periods.
"""
import datetime as dt
import json
import re
from pathlib import Path

from . import webstats

ROOT = Path(__file__).resolve().parent.parent
SITE = ROOT.parent / "vicereplay-site"
GOALS = {   # owner Nov 29 #11: experimental milestones, not forecasts; reviewed weekly
    "weekly_page_views": 500, "weekly_visits": 300,
}
NA = "not available"


def buying_guides(site=SITE):
    """Pages that carry an Amazon affiliate link in the live build (the place an affiliate click can happen)."""
    out = set()
    for f in Path(site).rglob("index.html"):
        if "/v/" in str(f) or "/r/" in str(f):
            continue
        if "tag=vicereplay-20" in f.read_text(errors="ignore"):
            rel = "/" + str(f.parent.relative_to(site)).replace("\\", "/").strip(".") + "/"
            out.add(re.sub(r"/+", "/", rel))
    return sorted(out)


def funnel(store=None, now=None, site=SITE):
    store = store if store is not None else webstats.load()
    now = now or dt.datetime.now(dt.timezone.utc)
    end = webstats.last_complete(store, now)
    p = webstats.period(store, end - dt.timedelta(days=6), end)
    linked = buying_guides(site)
    hubs = [g for g in linked if g in ("/", "/links/", "/es/")]          # home + bio pages also carry a few picks
    guides = [g for g in linked if g not in hubs]
    bg = {g: p["pages"].get(g, [0, 0])[0] for g in guides}
    hub_pv = sum(p["pages"].get(g, [0, 0])[0] for g in hubs)
    from . import revenue
    a = revenue.summary()
    snap = revenue.latest_snapshot("amazon")
    amz = ({"source": f"imported Associates report {a['dates'][0]}..{a['dates'][1]}", "clicks": a.get("clicks"),
            "ordered": a.get("ordered"), "shipped": a.get("shipped"), "earnings": a.get("verified_earnings_usd")}
           if a else {"source": f"owner dashboard snapshot {snap['as_of']} ({snap['period']})", "clicks": snap.get("clicks"),
                      "ordered": snap.get("ordered"), "shipped": snap.get("shipped"), "earnings": snap.get("earnings")}
           if snap else {"source": NA})
    return {"window": f"{p['first']}..{p['last']} ET", "complete": p["complete"], "exact": p["exact"],
            "visits": p["visits"], "page_views": p["page_views"],
            "buying_guide_page_views": sum(bg.values()), "buying_guides": {k: v for k, v in bg.items() if v},
            "buying_guide_count": len(guides), "hub_page_views_with_picks": hub_pv, "amazon": amz, "period": p}


def goals(f):
    p = f["period"]
    yt = p["ref_groups"].get("YouTube", [0, 0])[1] + sum(c[3] for c in p["clicks"] if "-yt-" in c[1] or "/channel-" in c[1]
                                                         or "/canal-es-" in c[1])
    tracker = sum(p["pages"].get(x, [0, 0])[0] for x in ("/progress/", "/es/progreso/"))
    earn = f["amazon"].get("earnings")
    return [
        ("500 weekly page views", f"{f['page_views']} ({f['page_views'] / GOALS['weekly_page_views']:.0%})"),
        ("300 weekly visits", f"{f['visits']} ({f['visits'] / GOALS['weekly_visits']:.0%})"),
        ("Spanish discovery", f"{p['spanish_page_views']} Spanish page views (Search Console Spanish impressions: see the report)"),
        ("Measurable YouTube website referrals", f"{yt} (YouTube referrer visits + YouTube campaign/channel link clicks)"),
        ("Useful tracker interactions", (lambda ev: (f"{sum(ev.values())} feature counts ("
                                                    + ", ".join(f"{k.strip('/').split('/')[-1]} {v}" for k, v in sorted(ev.items()))
                                                    + f"); tracker page views {tracker}") if ev else
                                                   f"not measured before Nov 29 evening (feature counts start then); tracker page views {tracker}")(p.get("events") or {})),
        ("First verified affiliate commission", "not yet" if not earn else f"${earn:,.2f} ({f['amazon']['source']})"),
    ]


def lines(f=None):
    f = f or funnel()
    a = f["amazon"]
    show = lambda v, money=False: NA if v is None else (f"${v:,.2f}" if money else f"{v:,}")  # noqa: E731
    top = ", ".join(f"{k} {v}" for k, v in sorted(f["buying_guides"].items(), key=lambda x: -x[1])[:4]) or "none viewed"
    L = [f"Funnel, website side ({f['window']}{'' if f['exact'] else ', ESTIMATE'}): {f['visits']} visits -> "
         f"{f['buying_guide_page_views']} buying-guide page views ({f['buying_guide_count']} guides with affiliate links: {top}); "
         f"home + links pages, which also carry a few picks: {f['hub_page_views_with_picks']} page views",
         f"Funnel, Amazon side ({a['source']}): affiliate clicks {show(a.get('clicks'))} -> ordered {show(a.get('ordered'))} -> "
         f"shipped {show(a.get('shipped'))} -> earnings {show(a.get('earnings'), True)} (ordered items are not earnings)",
         "Milestones (experimental, last 7 complete days): " + "; ".join(f"{k}: {v}" for k, v in goals(f))]
    return L


if __name__ == "__main__":
    print("\n".join(lines()))
