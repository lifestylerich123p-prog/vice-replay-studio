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
    if not keys:   # Dec 23 (round 2 review, DH-3-b): it said "no complete day since Dec 9", false once days were stored
        return f"not measured yet (no complete stored day with the click count in {max(first, AFF_COUNT_SINCE)}..{last})"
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


def without_sweeps(bg, first, last, sweeps=None):
    """Buying-guide page views minus the verified automated loads recorded per page in web-sweeps.json (Dec 28: Dec 19-21
    made two store pages look busy). None when no recorded sweep of the window says which pages it loaded."""
    sweeps = webstats.load_sweeps() if sweeps is None else sweeps
    cut = {}
    for day, sw in sweeps.items():
        if first <= day <= last:
            for path, n in (sw.get("paths") or {}).items():
                if path in bg:
                    cut[path] = cut.get(path, 0) + n
    return {k: max(0, v - cut.get(k, 0)) for k, v in bg.items()} if cut else None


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
    clicks = site_affiliate_clicks(store.get("days") or {}, p["first"], p["last"])
    return {"money": money(store, p["first"], p["last"], clicks),
            "window": f"{p['first']}..{p['last']} ET", "complete": p["complete"], "exact": p["exact"],
            "visits": p["visits"], "page_views": p["page_views"],
            "from_youtube": {"referrer_visits": yt, "counted_link_clicks": yt_links},
            # every counted /v/ link (Shorts, bio, channel): redirect loads vs the arrivals they sent; the larger is the
            # better count of taps (same rule as studio.webcampaigns); only funnel pages report referring paths
            "video_link_taps": {"redirect_loads": sum(c[3] for c in p["clicks"] if c[1].startswith("/v/") and not c[1].startswith("/v/test-")),
                                "arrivals_from_v_links": p.get("v_referred_page_views", 0)},
            "site_affiliate_clicks": clicks,
            "buying_guide_page_views": sum(bg.values()), "buying_guides": {k: v for k, v in bg.items() if v},
            "buying_guides_without_sweeps": without_sweeps(bg, p["first"], p["last"]),
            "buying_guide_count": len(guides), "hub_page_views_with_picks": hub_pv, "amazon": amz, "period": p}


MONEY = {"English": ("/guides/gta-6-deals/", "/gear/"), "Spanish": ("/es/guias/ofertas-gta-6/", "/es/equipo/")}
DEALS_LIVE = "2027-01-02"   # first complete ET day with the new deals pages (experiments.json site-deals-game-first-2027-01)


def money(store, first, last, site_clicks, sweeps=None):
    """Jan 1 2027 (owner's January plan): the buying path per language, each count with its own base, never one ratio
    over two sources. Verified automated loads are taken out (web-sweeps.json), a missing day is unavailable, and our
    store-click count stays "unverified" until it has recorded a click even once: a counter that never counted isn't 0."""
    days = {k: d for k, d in (store.get("days") or {}).items() if d.get("complete")}
    sweeps = webstats.load_sweeps() if sweeps is None else sweeps
    span = [(dt.date.fromisoformat(first) + dt.timedelta(days=i)).isoformat()
            for i in range((dt.date.fromisoformat(last) - dt.date.fromisoformat(first)).days + 1)]
    have = [k for k in span if k in days]
    from .sitelinks import AFF_EVENTS
    proven = any(e[1] in AFF_EVENTS for d in days.values() for e in d.get("events") or [])
    views = lambda ks, path: sum(max(0, (days[k].get("pages") or {}).get(path, [0, 0])[0]  # noqa: E731
                                     - ((sweeps.get(k) or {}).get("paths") or {}).get(path, 0)) for k in ks)
    out = {"days": len(have), "of": len(span), "languages": {}}
    for lang, (deals, gear) in MONEY.items():
        since = [k for k in days if k >= DEALS_LIVE]
        by = site_clicks["by_page"] if isinstance(site_clicks, dict) else {}
        out["languages"][lang] = None if not have else {
            "deals_views": views(have, deals), "gear_views": views(have, gear),
            "deals_to_gear": sum(r[4] for k in have for r in days[k].get("funnel") or [] if r[1] == gear and r[3] == deals),
            "deals_views_since_change": views(since, deals) if since else None,
            "store_click_views": sum(v["amazon"] + v["razer"] for pg, v in by.items() if pg.startswith("/es/") == (lang == "Spanish"))
            if proven and isinstance(site_clicks, dict) else None}
    return out


def money_lines(m, window):
    L = []
    for lang, v in m["languages"].items():
        if v is None:
            L.append(f"Money, {lang} ({window}): {NA} (no stored day)")
            continue
        part = "" if m["days"] == m["of"] else f", {m['days']} of {m['of']} days stored"
        since = v["deals_views_since_change"]
        L.append(f"Money, {lang} ({window}{part}): deals page {v['deals_views']} views, {v['deals_to_gear']} of them went on to the gear page "
                 f"({v['gear_views']} gear views in all); page views with a store click: "
                 + ("unverified (our counter has never recorded one)" if v["store_click_views"] is None else str(v["store_click_views"]))
                 + "; since the deals page changed: " + ("no complete day yet" if since is None else f"{since} of the 50 views needed for a first look"))
    return L


def goals(f):
    p = f["period"]
    yt = p["ref_groups"].get("YouTube", [0, 0])[1] + sum(c[3] for c in p["clicks"] if "-yt-" in c[1] or "/channel-" in c[1]
                                                         or "/canal-es-" in c[1])
    tracker = sum(p["pages"].get(x, [0, 0])[0] for x in ("/progress/", "/es/progreso/"))
    earn = f["amazon"].get("earnings")
    commission = ("First verified affiliate commission", "not yet" if not earn else f"${earn:,.2f} ({f['amazon']['source']})")
    if not p.get("days_stored"):
        # Dec 23 (upgrade scan round 2 DH-3): no stored Cloudflare day in the window printed "0 (0%)": unavailable, never 0
        na = webstats.no_days_text(f["window"])
        return [(k, na) for k in ("500 weekly page views", "300 weekly visits", "Spanish discovery",
                                  "Measurable YouTube website referrals", "Useful tracker interactions")] + [commission]
    ev = p.get("events") or {}
    if ev:
        tr = (f"{sum(ev.values())} feature counts (" + ", ".join(f"{k.strip('/').split('/')[-1]} {v}" for k, v in sorted(ev.items()))
              + f"); tracker page views {tracker}")
    elif p["last"] < webstats.COUNTING_STARTED:
        tr = f"not measured before Nov 29 evening (feature counts start then); tracker page views {tracker}"
    else:   # Dec 23 (DH-3): a window after counting began with no event is a measured 0, not "not measured"
        tr = f"{webstats.tracker_value(p)}; tracker page views {tracker}"
    return [
        ("500 weekly page views", f"{f['page_views']} ({f['page_views'] / GOALS['weekly_page_views']:.0%})"),
        ("300 weekly visits", f"{f['visits']} ({f['visits'] / GOALS['weekly_visits']:.0%})"),
        ("Spanish discovery", f"{p['spanish_page_views']} Spanish page views (Search Console Spanish impressions: see the report)"),
        ("Measurable YouTube website referrals", f"{yt} (YouTube referrer visits + YouTube campaign/channel link clicks)"),
        ("Useful tracker interactions", tr),
        commission,
    ]


def lines(f=None):
    from .sitelinks import AFF_COUNT_NOTE
    f = f or funnel()
    a = f["amazon"]
    show = lambda v, money=False: NA if v is None else (f"${v:,.2f}" if money else f"{v:,}")  # noqa: E731
    top = ", ".join(f"{k} {v}" for k, v in sorted(f["buying_guides"].items(), key=lambda x: -x[1])[:4]) or "none viewed"
    sa = f["site_affiliate_clicks"]
    sa_txt = sa if isinstance(sa, str) else (
        f"Amazon {sa['amazon']}, Razer {sa['razer']} page views with an affiliate-link click ({sa['days']}"
        + (f"; {sa['partial']}" if sa.get("partial") else "") + "; by page: "
        + (", ".join(f"{pg} {v['amazon'] + v['razer']}" for pg, v in sorted(sa["by_page"].items(), key=lambda x: -(x[1]['amazon'] + x[1]['razer']))[:5]) or "none")
        + f"; our count, not Amazon's, never revenue; {AFF_COUNT_NOTE})")
    clean = f.get("buying_guides_without_sweeps")
    clean_txt = "" if clean is None else (
        f"; without verified automated loads at most about {sum(clean.values())} ("
        + (", ".join(f"{k} {v}" for k, v in sorted(clean.items(), key=lambda x: -x[1])[:4] if v) or "none") + "), an estimate")
    yt = f["from_youtube"]
    amazon_line = (f"Funnel, Amazon side ({a['source']}): affiliate clicks {show(a.get('clicks'))} -> ordered {show(a.get('ordered'))} -> "
                   f"shipped {show(a.get('shipped'))} -> earnings {show(a.get('earnings'), True)} (ordered items are not earnings)")
    p = f["period"]
    if not p.get("days_stored"):
        # Dec 23 (upgrade scan round 2 DH-3): no stored Cloudflare day in the window: every website-side count is
        # unavailable (it printed "0 visits", "0 taps" and "0 (0%)"); the Amazon side has its own source and stays
        na = webstats.no_days_text(f["window"])
        return [f"Funnel, video -> site: {na}", f"Funnel, all counted /v/ links: {na}", f"Funnel, website side: {na}",
                f"Funnel, on-site affiliate clicks: {sa_txt}", amazon_line,
                "Milestones (experimental): " + "; ".join(f"{k}: {v}" for k, v in goals(f))]
    win = f["window"] + webstats.window_note(p)   # Dec 23 (DH-3): missing or partial days are named, never "complete"
    L = [f"Funnel, video -> site ({win}): {yt['referrer_visits']} visits with a YouTube referrer + "
         f"{yt['counted_link_clicks']} clicks on our counted video/channel links (/v/...); YouTube views: studio.learn / Studio",
         f"Funnel, all counted /v/ links ({win}): {max(f['video_link_taps']['redirect_loads'], f['video_link_taps']['arrivals_from_v_links'])} taps "
         f"(larger of {f['video_link_taps']['redirect_loads']} redirect loads and {f['video_link_taps']['arrivals_from_v_links']} arrivals they sent; "
         "taps, not people)",
         f"Funnel, website side ({win}{'' if f['exact'] else ', ESTIMATE'}): {f['visits']} visits -> "
         f"{f['buying_guide_page_views']} buying-guide page views ({f['buying_guide_count']} guides with affiliate links: {top}{clean_txt}); "
         f"home + links pages, which also carry a few picks: {f['hub_page_views_with_picks']} page views",
         f"Funnel, on-site affiliate clicks: {sa_txt}", *money_lines(f["money"], win),
         amazon_line,
         ("Milestones (experimental, last 7 complete days): " if p["complete"] else f"Milestones (experimental, {win}): ")
         + "; ".join(f"{k}: {v}" for k, v in goals(f))]
    return L


if __name__ == "__main__":
    print("\n".join(lines()))
