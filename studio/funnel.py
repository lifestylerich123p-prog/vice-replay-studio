"""Traffic -> revenue funnel and the owner's growth milestones (owner Nov 29, "Website traffic, audience conversion and
revenue" #10-#11). Reads what we already store; no network.

    python -m studio.funnel            # funnel stages + milestone progress (last 7 complete ET days)

Stages, each with its own source and period, never mixed:
  video -> site                               YouTube-referred visits + clicks on our counted /v/ links (Cloudflare)
  website visits / buying-guide page views   Cloudflare (studio.webstats store), last 7 complete ET days
  on-site affiliate clicks (Dec 8)            page views with an Amazon/Razer link click, per page (/e/aff/, /e/affrz/;
                                              our count, not Amazon's; "not measured" before it went live)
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


def site_affiliate_clicks(days, first, last):
    """Dec 8 (owner, Amazon monetization recovery): page views with an affiliate-link click on OUR pages, per merchant
    and per page, from the blank counted pages /e/aff/ (Amazon) and /e/affrz/ (Razer) (studio.sitelinks.AFF_COUNT_JS).
    Not Amazon's click count (browsers with "don't count my visits" are missing here; Amazon filters some clicks), never
    revenue. Days before the count went live are "not measured", never 0; a window that starts earlier says so."""
    from .sitelinks import AFF_COUNT_SINCE, AFF_EVENTS
    if last < AFF_COUNT_SINCE:
        return f"not measured (the on-page affiliate click count starts {AFF_COUNT_SINCE})"
    keys = [k for k in sorted(days) if max(first, AFF_COUNT_SINCE) <= k <= last and days[k].get("complete") and "events" in days[k]]
    if not keys:
        return f"not measured yet (no complete day since {AFF_COUNT_SINCE})"
    out = {"amazon": 0, "razer": 0, "by_page": {}, "days": f"{keys[0]}..{keys[-1]}"}
    for k in keys:
        for _h, path, rp, n in days[k].get("events") or []:
            m = AFF_EVENTS.get(path)
            if not m:
                continue
            out[m] += n
            pg = out["by_page"].setdefault(rp or "(page unknown)", {"amazon": 0, "razer": 0})
            pg[m] += n
    if first < AFF_COUNT_SINCE:
        out["partial"] = f"measured from {AFF_COUNT_SINCE} only"
    return out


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
    yt = p["ref_groups"].get("YouTube", [0, 0])[1]
    yt_links = sum(c[3] for c in p["clicks"] if "-yt-" in c[1] or "/channel-" in c[1] or "/canal-es-" in c[1])
    return {"window": f"{p['first']}..{p['last']} ET", "complete": p["complete"], "exact": p["exact"],
            "visits": p["visits"], "page_views": p["page_views"],
            "from_youtube": {"referrer_visits": yt, "counted_link_clicks": yt_links},
            # every counted /v/ link (Shorts, bio, channel): redirect loads vs the arrivals they sent; the larger is the
            # better count of taps (same rule as studio.webcampaigns); only funnel pages report referring paths
            "video_link_taps": {"redirect_loads": sum(c[3] for c in p["clicks"] if c[1].startswith("/v/") and not c[1].startswith("/v/test-")),
                                "arrivals_from_v_links": p.get("v_referred_page_views", 0)},
            "site_affiliate_clicks": site_affiliate_clicks(store.get("days") or {}, p["first"], p["last"]),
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
    sa = f["site_affiliate_clicks"]
    sa_txt = sa if isinstance(sa, str) else (
        f"Amazon {sa['amazon']}, Razer {sa['razer']} page views with an affiliate-link click ({sa['days']}"
        + (f"; {sa['partial']}" if sa.get("partial") else "") + "; by page: "
        + (", ".join(f"{pg} {v['amazon'] + v['razer']}" for pg, v in sorted(sa["by_page"].items(), key=lambda x: -(x[1]['amazon'] + x[1]['razer']))[:5]) or "none")
        + "; our count, not Amazon's, never revenue)")
    yt = f["from_youtube"]
    L = [f"Funnel, video -> site ({f['window']}): {yt['referrer_visits']} visits with a YouTube referrer + "
         f"{yt['counted_link_clicks']} clicks on our counted video/channel links (/v/...); YouTube views: studio.learn / Studio",
         f"Funnel, all counted /v/ links ({f['window']}): {max(f['video_link_taps']['redirect_loads'], f['video_link_taps']['arrivals_from_v_links'])} taps "
         f"(larger of {f['video_link_taps']['redirect_loads']} redirect loads and {f['video_link_taps']['arrivals_from_v_links']} arrivals they sent; "
         "taps, not people)",
         f"Funnel, website side ({f['window']}{'' if f['exact'] else ', ESTIMATE'}): {f['visits']} visits -> "
         f"{f['buying_guide_page_views']} buying-guide page views ({f['buying_guide_count']} guides with affiliate links: {top}); "
         f"home + links pages, which also carry a few picks: {f['hub_page_views_with_picks']} page views",
         f"Funnel, on-site affiliate clicks: {sa_txt}",
         f"Funnel, Amazon side ({a['source']}): affiliate clicks {show(a.get('clicks'))} -> ordered {show(a.get('ordered'))} -> "
         f"shipped {show(a.get('shipped'))} -> earnings {show(a.get('earnings'), True)} (ordered items are not earnings)",
         "Milestones (experimental, last 7 complete days): " + "; ".join(f"{k}: {v}" for k, v in goals(f))]
    return L


if __name__ == "__main__":
    print("\n".join(lines()))
