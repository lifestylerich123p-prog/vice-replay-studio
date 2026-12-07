"""Video side of a route launch (owner Dec 7, OWNER-TODO #22 done: "monitor long-video views and watch time, traffic
sources, subscriber conversion, buying-guide traffic, affiliate clicks, verified orders and commissions. Do not
attribute conversions without supporting evidence").

A batch in content/learn/guide-launches.json may carry
    "videos": {"long": "<id>", "activated_at": "<ISO time>", "shorts": {"<id>": {"status": "...", ...}}}
At each of the batch's checkpoints (24 h / 72 h / 7 d) this reads YouTube Analytics for the Pacific-time day window
[activation day .. activation day + age] (Analytics days are PT; the long video was private before the activation, so
every view in the window came after it):
* long video: views, watch minutes, average view duration and %, subscribers gained / lost and per 1,000 views;
* where its views came from (traffic source types) and the RELATED_VIDEO detail (which video sent them). A linked Short
  in that detail is evidence its Related-video link sends viewers; its absence is not proof the link is missing (the
  API has no field for a Short's Related video, and youtube.com is not reachable from the cloud sessions);
* each linked Short's own views in the same window (the audience that could tap; taps themselves are Studio-only).
A window Analytics hasn't finished (~2-day lag) is "pending", never 0. Buying-guide arrivals come from the batch's
page lines (studio.guidelaunch); affiliate clicks, orders, returns and commissions are site-wide and come only from
imported reports (studio.revenue): they are printed as such and never attributed to this route.

    python -m studio.videoroute <batch id>     # every checkpoint reached so far, nothing saved
Called by `python -m studio.guidelaunch --due [--save]` (1:05 PM report, step 6b) for batches with "videos".
"""
import datetime as dt
import json
import sys
from zoneinfo import ZoneInfo

PT = ZoneInfo("America/Los_Angeles")
METRICS = "views,estimatedMinutesWatched,averageViewDuration,averageViewPercentage,subscribersGained,subscribersLost"
NO_ATTRIBUTION = ("money: affiliate clicks, orders, returns and commissions are site-wide, only from imported reports, "
                  "never attributed to this route")


def reporter():
    """YouTube Analytics for the English channel (the upload connection's yt-analytics.readonly permission)."""
    import urllib.parse
    import urllib.request
    from .youtube_upload import token
    tok = token()

    def report(**p):
        q = {"ids": "channel==MINE", **p}
        r = urllib.request.Request("https://youtubeanalytics.googleapis.com/v2/reports?" + urllib.parse.urlencode(q),
                                   headers={"Authorization": f"Bearer {tok}"})
        with urllib.request.urlopen(r, timeout=30) as resp:
            d = json.load(resp)
        cols = [c["name"] for c in d.get("columnHeaders", [])]
        return [dict(zip(cols, row)) for row in d.get("rows", [])]
    return report


def window(videos, n):
    """(first, last) PT days of the checkpoint of n days."""
    first = dt.datetime.fromisoformat(videos["activated_at"]).astimezone(PT).date()
    return first, first + dt.timedelta(days=n)


def data_through(report, today):
    """Newest PT day YouTube Analytics already has for the channel (None = nothing in the last 10 days)."""
    rows = report(startDate=(today - dt.timedelta(days=10)).isoformat(), endDate=today.isoformat(),
                  metrics="views", dimensions="day", sort="day")
    return max((r["day"] for r in rows), default=None)


def readout(videos, n, report, today):
    first, last = window(videos, n)
    thru = data_through(report, today)
    if not thru or thru < last.isoformat():
        return f"pending (Analytics has days through {thru or 'none'}; window {first}..{last} PT)"
    span = {"startDate": first.isoformat(), "endDate": last.isoformat()}
    f = f"video=={videos['long']}"
    tot = (report(metrics=METRICS, filters=f, **span) or [{}])[0]
    views = int(tot.get("views") or 0)
    long_ = {k: tot.get(k, 0) for k in METRICS.split(",")}
    long_["subs_per_1000_views"] = round(1000 * (tot.get("subscribersGained") or 0) / views, 1) if views else "n/a (0 views)"
    sources = {r["insightTrafficSourceType"]: r["views"] for r in
               report(metrics="views", dimensions="insightTrafficSourceType", filters=f, sort="-views", **span)}
    related = {r["insightTrafficSourceDetail"]: r["views"] for r in
               report(metrics="views", dimensions="insightTrafficSourceDetail", sort="-views", maxResults=25,
                      filters=f + ";insightTrafficSourceType==RELATED_VIDEO", **span)}
    shorts = list(videos.get("shorts") or {})
    sviews = {r["video"]: r["views"] for r in
              report(metrics="views", dimensions="video", filters="video==" + ",".join(shorts), **span)} if shorts else {}
    links = {}
    for s in shorts:
        seen = related.get(s)
        links[s] = {"placement": (videos["shorts"][s] or {}).get("status", "?"),
                    "short_views": sviews.get(s, 0),
                    "evidence": f"{seen} long-video views came from it (RELATED_VIDEO)" if seen else
                    "not seen in the RELATED_VIDEO detail (not proof the link is missing)"}
    return {"window": f"{first}..{last} PT", "long": long_, "sources": sources, "related_from": related,
            "shorts": links}


def money_line():
    """Site-wide money status from imported reports only; Not available is never 0."""
    try:
        from . import revenue
        a, snap = revenue.summary(), revenue.latest_snapshot("amazon")
    except Exception as e:  # noqa: BLE001 - a missing register never stops the readout
        return f"{NO_ATTRIBUTION} (revenue register unreadable: {str(e)[:80]})"
    if a:
        amz = (f"Amazon imported report {a['dates'][0]}..{a['dates'][1]}: clicks {a['clicks']}, ordered {a['ordered']}, "
               f"shipped {a['shipped']}, returns {a['returned']}, verified earnings {a['verified_earnings_usd']}")
    else:
        amz = "Amazon: no Associates report imported (clicks, orders, returns, earnings Not available)"
    if snap:
        amz += f"; last owner-reported dashboard snapshot {snap['as_of']} ({snap['period']})"
    return f"{NO_ATTRIBUTION}. {amz}"


def due_lines(launches, today, save=False, report=None):
    """Lines for every video checkpoint reached and not yet read out; `save` records the complete ones."""
    lines = []
    today = today or dt.datetime.now(PT).date()
    for b in launches.get("batches", []):
        v = b.get("videos")
        if not v or not v.get("activated_at"):
            continue
        done = set(b.get("video_read_out") or [])
        for name, n in [tuple(c) for c in b.get("checkpoints") or ()]:
            if name in done or window(v, n)[1] >= today:   # the window's last PT day isn't over yet
                continue
            try:
                report = report or reporter()
                r = readout(v, n, report, today)
            except (Exception, SystemExit) as e:  # noqa: BLE001 - unavailable, never 0
                r = f"unavailable ({str(e)[:120]})"
            lines.append(f"{b['id']} {name} video {v['long']}: {json.dumps(r, ensure_ascii=False)}")
            if isinstance(r, dict):
                lines.append(f"    {money_line()}")
                if save:
                    b.setdefault("video_read_out", []).append(name)
                    b.setdefault("video_readouts", {})[name] = r
    return lines


def main(argv=None):
    from .guidelaunch import LAUNCHES
    argv = sys.argv[1:] if argv is None else argv
    if not argv:
        print(__doc__)
        return 2
    launches = json.loads(LAUNCHES.read_text())
    b = next((x for x in launches["batches"] if x["id"] == argv[0]), None)
    if not b or not b.get("videos"):
        print(f"no batch {argv[0]!r} with videos")
        return 2
    b = dict(b, video_read_out=[])
    today = dt.datetime.now(PT).date()
    print("\n".join(due_lines({"batches": [b]}, today)) or "no video checkpoint reached yet")
    return 0


if __name__ == "__main__":
    sys.exit(main())
