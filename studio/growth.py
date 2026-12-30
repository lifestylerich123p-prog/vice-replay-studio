"""Growth audit (owner Nov 28, "Audience growth recovery"): free, deterministic, read-only, per channel.

    python -m studio.growth            # both channels -> content/learn/growth-audit.json + growth-audit.md
    python -m studio.growth --lang es  # one channel

What it collects (YouTube Data + Analytics APIs, the channel's own token): subscribers, total views, views in the last
24 h / 48 h / 7 d (our own view snapshots in history.jsonl; Analytics lags 2-3 days), engaged views, median views per
Short, Shorts-feed share of views, engagement ratio (engaged views / views; owner Dec 6: a separate metric, never an estimate of Studio's stayed-to-watch), average view duration and % viewed,
retention curves for the 10 strongest and 10 weakest Shorts, search terms, traffic sources, subscriber conversion,
visibility (public / scheduled / private, made-for-kids, region blocks, rejected uploads). Matched age: views at 24 h,
72 h and 7 d after publishing from the snapshots (None when no snapshot brackets that age; never guessed).

Each public Short older than 48 h gets ONE likely problem (owner's A-G list; heuristic, compared with the channel's own
medians, small samples marked): A barely shown, B shown but swiped, C starts but leaves before the payoff, D watches but
doesn't engage/subscribe, G visibility or policy restriction. E (low demand) and F (competitors better) need topic and
competitor research, so they are left for the weekly scout, never inferred here. Missing data stays None
(a 0-view video is "no data", not 0% retention). Not available through the API: impressions in the Shorts feed
("shown in feed"), Studio's exact viewed-vs-swiped number, returning viewers, copyright claims: reported as unavailable.
"""
import datetime as dt
import json
import statistics
import sys
import urllib.error
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parent.parent
LEARN = ROOT / "content" / "learn"
ET = ZoneInfo("America/New_York")
API = "https://youtube.googleapis.com/youtube/v3"
UNAVAILABLE = ["Shorts feed impressions (shown in feed)", "Studio's exact viewed-vs-swiped-away %", "returning viewers",
               "copyright claims (Studio only)"]


def _med(xs):
    xs = [x for x in xs if x is not None]
    return round(statistics.median(xs), 1) if xs else None


def snapshots():
    out = []
    f = LEARN / "history.jsonl"
    if f.exists():
        for line in f.read_text().splitlines():
            try:
                r = json.loads(line)
                out.append((dt.datetime.fromisoformat(r["t"]), r.get("views") or {}))
            except (ValueError, KeyError):
                continue
    return sorted(out, key=lambda x: x[0])


def snapshot(fetch=None, learn=LEARN, now=None):
    """Append one view snapshot of every public English AND Spanish upload to history.jsonl; returns how many.

    Dec 7 (lesson L-snapshot-gap): snapshots were only written when a report ran (about once a day, English only), so
    views_at() found gaps over 36 h and every 24 h/72 h experiment cell was empty. studio.wakeup now calls this after
    each slot (4 a day, both channels). videos.list costs 1 unit per 50 ids."""
    ids, reg = [], {}
    for name in ("uploads.json", "uploads-es.json"):
        f = learn / name
        if f.exists():
            try:
                reg.update(json.loads(f.read_text()))
            except ValueError:
                continue
    ids = list(reg)
    if not ids:
        return 0
    if fetch is None:
        from .status import yt_videos as fetch
    got = {vid: x for vid, x in fetch(ids).items() if x.get("status", {}).get("privacyStatus") == "public"}
    views = {vid: int(x.get("statistics", {}).get("viewCount", 0)) for vid, x in got.items()}
    if not views:
        return 0
    now = now or dt.datetime.now(dt.timezone.utc)
    t = now.isoformat(timespec="minutes")
    # Dec 30 (owner: "improve ... views and likes"): the likes of the last 45 days' uploads, in the same call; a count
    # YouTube doesn't give is left out, never 0
    since = (now - dt.timedelta(days=45)).date().isoformat()
    likes = {vid: int(x["statistics"]["likeCount"]) for vid, x in got.items() if "likeCount" in x.get("statistics", {})
             and str((reg.get(vid) or {}).get("uploaded") or "") >= since}
    with (learn / "history.jsonl").open("a") as fh:
        fh.write(json.dumps({"t": t, "views": views, **({"likes": likes} if likes else {})}, separators=(",", ":")) + "\n")
    return len(views)


def views_at(snaps, vid, published, hours):
    """Views `hours` after publishing, interpolated between the two snapshots around that moment; None if not bracketed."""
    target = published + dt.timedelta(hours=hours)
    before = after = None
    for t, views in snaps:
        if vid not in views:
            continue
        if t <= target:
            before = (t, views[vid])
        elif after is None:
            after = (t, views[vid])
            break
    if not before or not after:
        return None
    (t0, v0), (t1, v1) = before, after
    if (t1 - t0) > dt.timedelta(hours=36):  # too far apart to say what happened at that age
        return None
    frac = (target - t0) / (t1 - t0) if t1 > t0 else 0
    return round(v0 + (v1 - v0) * frac)


def classify(v, med):
    """One likely problem for a public Short >= 48 h old (see module doc). Returns (code, why)."""
    if v["visibility"] != "public" or v.get("restricted"):
        return "G", v.get("restricted") or v["visibility"]
    if v["views"] is None or v["views"] < max(50, 0.25 * (med["views"] or 0)):
        return "A", f"{v['views']} views vs channel median {med['views']}: YouTube barely tested it"
    if v["stayed_pct"] is not None and med["stayed_pct"] is not None and v["stayed_pct"] < med["stayed_pct"] - 10:
        return "B", f"engagement ratio {v['stayed_pct']}% vs median {med['stayed_pct']}%: opening frame/hook loses people"
    if v["avg_pct"] is not None and v["avg_pct"] < 50:
        return "C", f"{v['avg_pct']}% viewed: they leave before the payoff"
    if v["subs_per_1k"] is not None and med["subs_per_1k"] and v["subs_per_1k"] < 0.5 * med["subs_per_1k"]:
        return "D", f"{v['subs_per_1k']} subs per 1,000 engaged views vs median {med['subs_per_1k']}"
    return "OK", "at or above the channel's own medians"


def rank(shorts):
    """Shorts 72 h+ old, strongest first by matched-age views (72 h when known, else views per day). A Short whose
    views YouTube doesn't give yet (None) can't be placed, so it's left out: missing is never 0 and never a crash."""
    known = [v for v in shorts if v["age_h"] >= 72 and (v["at_72h"] is not None or v["views"] is not None)]
    return sorted(known, key=lambda v: v["at_72h"] if v["at_72h"] is not None else 72 * v["views"] / max(v["age_h"], 1),
                  reverse=True)


def audit(lang):
    from .retention import curve, curve_points, report
    from .youtube_upload import channel_ids, req, token_for
    cid = channel_ids().get(lang)
    if not cid:
        return {"lang": lang, "error": "channel not configured"}
    tok = token_for(cid, "YT_REFRESH_TOKEN" if lang == "en" else "YT_ES_REFRESH_TOKEN")
    now = dt.datetime.now(dt.timezone.utc)
    today = dt.date.today()
    ch, _ = req("GET", f"{API}/channels?part=statistics,contentDetails&id={cid}", tok)
    item = ch["items"][0]
    st = item["statistics"]
    pl = item["contentDetails"]["relatedPlaylists"]["uploads"]
    ids, page = [], ""
    while len(ids) < 250:
        d, _ = req("GET", f"{API}/playlistItems?part=contentDetails&maxResults=50&playlistId={pl}"
                   + (f"&pageToken={page}" if page else ""), tok)
        ids += [i["contentDetails"]["videoId"] for i in d.get("items", [])]
        page = d.get("nextPageToken")
        if not page:
            break
    meta = {}
    for i in range(0, len(ids), 50):
        d, _ = req("GET", f"{API}/videos?part=snippet,statistics,status,contentDetails&id={','.join(ids[i:i + 50])}", tok)
        meta.update({v["id"]: v for v in d.get("items", [])})

    def safe(**p):
        try:
            return report(tok, **p)
        except urllib.error.HTTPError as e:
            return {"error": f"Analytics {e.code}"}
    per = safe(metrics="views,engagedViews,averageViewDuration,averageViewPercentage,subscribersGained,likes,shares,"
                       "comments", dimensions="video", sort="-views", maxResults=200)
    per = {r["video"]: r for r in per} if isinstance(per, list) else {}
    start28 = (today - dt.timedelta(days=28)).isoformat()
    sources = safe(metrics="views,engagedViews", dimensions="insightTrafficSourceType", sort="-views", startDate=start28)
    terms = safe(metrics="views", dimensions="insightTrafficSourceDetail", filters="insightTrafficSourceType==YT_SEARCH",
                 sort="-views", maxResults=25, startDate=start28)
    daily = safe(metrics="views,engagedViews,subscribersGained,subscribersLost", dimensions="day", sort="day",
                 startDate=(today - dt.timedelta(days=14)).isoformat())
    snaps = snapshots()
    vids = []
    for vid, m in meta.items():
        s, status, cd = m["snippet"], m["status"], m.get("contentDetails", {})
        pub = dt.datetime.fromisoformat((status.get("publishAt") if status.get("privacyStatus") == "private"
                                         and status.get("publishAt") else s["publishedAt"]).replace("Z", "+00:00"))
        a = dict(per.get(vid, {}))
        if a.get("views", 0) < 10:  # owner Nov 28: retention of a 0-9 view video is noise, not 0%: keep it unavailable
            for k in ("engagedViews", "averageViewPercentage", "averageViewDuration"):
                a.pop(k, None)
        views = int(m.get("statistics", {}).get("viewCount", 0))
        engaged = a.get("engagedViews")
        restricted = ("made for kids" if status.get("madeForKids") else None) or \
                     ("region-blocked" if cd.get("regionRestriction") else None) or \
                     (f"upload {status.get('uploadStatus')}" if status.get("uploadStatus") not in ("processed", "uploaded")
                      else None)
        dur = cd.get("duration", "")
        vids.append({
            "id": vid, "title": s["title"], "published": pub.isoformat(), "age_h": round((now - pub).total_seconds() / 3600),
            "short": "#shorts" in s["title"].lower() or dur.startswith("PT") and "M" not in dur.replace("PT", "")[:3],
            "visibility": ("scheduled" if status.get("privacyStatus") == "private" and status.get("publishAt")
                           else status.get("privacyStatus")),
            "restricted": restricted, "views": views if a or views else (views or None),
            "engaged": engaged, "stayed_pct": round(100 * engaged / a["views"]) if engaged is not None and a.get("views") else None,
            "avg_pct": round(a["averageViewPercentage"], 1) if a.get("averageViewPercentage") is not None else None,
            "avg_sec": a.get("averageViewDuration"),
            "subs": a.get("subscribersGained"), "likes": a.get("likes"), "comments": a.get("comments"),
            "shares": a.get("shares"),
            "subs_per_1k": round(1000 * a["subscribersGained"] / engaged, 2) if engaged and a.get("subscribersGained") is not None else None,
            "at_24h": views_at(snaps, vid, pub, 24), "at_72h": views_at(snaps, vid, pub, 72),
            "at_7d": views_at(snaps, vid, pub, 168)})
    public_shorts = [v for v in vids if v["short"] and v["visibility"] == "public" and v["age_h"] >= 48]
    med = {"views": _med([v["views"] for v in public_shorts]), "stayed_pct": _med([v["stayed_pct"] for v in public_shorts]),
           "avg_pct": _med([v["avg_pct"] for v in public_shorts]), "subs_per_1k": _med([v["subs_per_1k"] for v in public_shorts]),
           "at_24h": _med([v["at_24h"] for v in public_shorts]), "at_72h": _med([v["at_72h"] for v in public_shorts]),
           "at_7d": _med([v["at_7d"] for v in public_shorts])}
    for v in public_shorts:
        v["problem"], v["why"] = classify(v, med)
    # strongest / weakest by matched age (72 h when known, else views per day), only Shorts at least 72 h old
    ranked = rank(public_shorts)
    top, bottom = ranked[:10], ranked[-10:][::-1] if len(ranked) > 10 else []
    for v in top + bottom:
        if (v["views"] or 0) >= 30:
            pts = curve(tok, v["id"])
            v["hook_kept_pct"], v["end_kept_pct"] = curve_points(pts) if pts else (None, None)

    def total_delta(hours):
        cut = now - dt.timedelta(hours=hours)
        past = next((views for t, views in reversed(snaps) if t <= cut), None)
        if not past:
            return None
        mine = [v["id"] for v in vids]
        if not any(i in past for i in mine):
            return None
        born = {v["id"] for v in vids if dt.datetime.fromisoformat(v["published"]) > cut}  # new since then: all views
        return sum(int(meta[i]["statistics"].get("viewCount", 0)) - past.get(i, 0) for i in mine
                   if (i in past or i in born) and "statistics" in meta[i])

    shorts_src = next((r for r in sources if r.get("insightTrafficSourceType") == "SHORTS"), {}) if isinstance(sources, list) else {}
    src_total = sum(r["views"] for r in sources) if isinstance(sources, list) else 0
    counts = {}
    for v in public_shorts:
        counts[v["problem"]] = counts.get(v["problem"], 0) + 1
    return {
        "lang": lang, "channel": cid, "at": now.isoformat(timespec="minutes"),
        "subscribers": int(st.get("subscriberCount", 0)), "total_views": int(st.get("viewCount", 0)),
        "videos": len(vids), "public": sum(v["visibility"] == "public" for v in vids),
        "scheduled": sum(v["visibility"] == "scheduled" for v in vids),
        "private": sum(v["visibility"] == "private" for v in vids),
        "unlisted": sum(v["visibility"] == "unlisted" for v in vids),
        "restricted": [(v["id"], v["restricted"]) for v in vids if v["restricted"]],
        "views_24h": total_delta(24), "views_48h": total_delta(48), "views_7d": total_delta(168),
        "daily": daily if isinstance(daily, list) else daily,
        "shorts_feed_share_pct": round(100 * shorts_src.get("views", 0) / src_total) if src_total else None,
        "sources": sources, "search_terms": terms, "medians": med, "n_shorts": len(public_shorts),
        "problems": counts, "top": top, "bottom": bottom, "shorts": public_shorts,
        "unavailable": UNAVAILABLE}


def patterns(r):
    """What wins on THIS channel (owner Nov 28 learning engine): medians by content category (studio.mix, from our
    episode files) and by length, at matched ages. Each language on its own; n shown; n < 5 = preliminary."""
    from . import mix
    reg_f = LEARN / ("uploads-es.json" if r["lang"] == "es" else "uploads.json")
    try:
        reg = json.loads(reg_f.read_text())
    except (OSError, ValueError):
        reg = {}
    out = {"category": {}, "length": {}, "cluster": {}}
    try:  # owner Nov 29: clustered vs standalone Shorts (content/learn/clusters.json)
        cl = json.loads((LEARN / "clusters.json").read_text()).get("clusters", {})
    except (OSError, ValueError):
        cl = {}
    slug_cluster = {}
    for name, c in cl.items():
        for key in ("published_en", "published_es", "booked"):
            for sl in c.get(key) or []:
                slug_cluster.setdefault(sl, name)
    for v in r.get("shorts", []):
        slug = (reg.get(v["id"]) or {}).get("slug")
        try:
            ep = json.loads((ROOT / "episodes" / f"{slug}.json").read_text()) if slug else {}
            cat = mix.category(ep) if slug else "unknown"
        except (OSError, ValueError):
            ep, cat = {}, "unknown"
        v["category"] = "not GTA 6" if ep.get("lane") else cat  # read by slots()
        if ep.get("trial"):  # Dec 29 (test-week-dec29): each kind on test in a row of its own, never in the topic ranking
            v["category"] = "test"
            out["category"].setdefault(f"test: {ep['trial']}", []).append(v)
            continue
        if ep.get("lane"):  # Dec 25: a row of its own, so these numbers never rank GTA 6 topics
            out["category"].setdefault(f"not GTA 6 ({ep['lane']})", []).append(v)
            continue
        length = round(v["avg_sec"] * 100 / v["avg_pct"]) if v.get("avg_sec") and v.get("avg_pct") else None
        band = None if length is None else ("<=18 s" if length <= 18 else "19-30 s" if length <= 30 else "31 s+")
        for dim, key in (("category", cat), ("length", band or "unknown"),
                         ("cluster", "clustered" if slug_cluster.get(slug) else "standalone")):
            out[dim].setdefault(key, []).append(v)
    table = {}
    for dim, groups in out.items():
        table[dim] = {k: {"n": len(vs), "views_72h": _med([x["at_72h"] for x in vs]), "views": _med([x["views"] for x in vs]),
                          "stayed_pct": _med([x["stayed_pct"] for x in vs]), "avg_pct": _med([x["avg_pct"] for x in vs]),
                          "subs_per_1k": _med([x["subs_per_1k"] for x in vs]),
                          # owner Nov 30: engagement next to retention (likes + comments + shares per 1,000 views)
                          "eng_per_1k": _med([round(1000 * ((x.get("likes") or 0) + (x.get("comments") or 0) + (x.get("shares") or 0))
                                                    / x["views"], 1) for x in vs if x.get("views") and x.get("likes") is not None])}
                 for k, vs in groups.items()}
    return table


MAPS = ("location", "secrets", "map_tutorial", "map_scale")


def slots(shorts, kind, now=None, days=28, at=("08 AM", "06 PM")):
    """First-day views per posting hour (ET) of the last `days` days. Dec 29: since Dec 20 the 6 PM Shorts had a median of
    148 against 681 at 8 AM, but most of them were console tutorials. So the reading compares map Shorts only, needs 5 in
    both slots, and is a reading, never a cause. kind(short) = its category."""
    now = now or dt.datetime.now(dt.timezone.utc)
    rows, maps = {}, {}
    for v in shorts:
        born = dt.datetime.fromisoformat(v["published"])
        if v.get("at_24h") is None or now - born > dt.timedelta(days=days):
            continue
        hour = born.astimezone(ET).strftime("%I %p")
        rows.setdefault(hour, []).append(v["at_24h"])
        if kind(v) in MAPS:
            maps.setdefault(hour, []).append(v["at_24h"])
    out = {"hours": {h: {"n": len(x), "at_24h": _med(x), "maps_n": len(maps.get(h, [])), "maps_24h": _med(maps.get(h, []))}
                     for h, x in rows.items()}}
    a, b = (maps.get(h, []) for h in at)
    if min(len(a), len(b)) < 5:
        out["reading"] = f"map Shorts at {at[0]} n={len(a)}, at {at[1]} n={len(b)}: 5 of each needed before comparing the hours"
    elif max(_med(a), _med(b)) < 50:
        out["reading"] = f"map Shorts: {_med(a)} at {at[0]} vs {_med(b)} at {at[1]}: too few views to compare the hours"
    else:
        low, high = sorted((_med(a), _med(b)))
        out["reading"] = (f"map Shorts: {_med(a)} at {at[0]} (n={len(a)}) vs {_med(b)} at {at[1]} (n={len(b)}): " + (
            f"{at[1] if _med(b) == low else at[0]} gets less than half with the same kind of Short: propose another hour to "
            "the owner" if low < 0.5 * high else "no big difference, the hour isn't the problem"))
    return out


def slot_test(shorts, kind, test):
    """The owner's posting-hour test (config auto_publish.slot_test, decision en-10am-test-dec29). Map Shorts only, median
    views at 24 h. PASS, fixed before the start = 10+ at the new hour, above the old hour's 28 days before, and at least
    half of what the hour beside it gets on the same days (so a channel that grows as a whole doesn't pass the test)."""
    start, end = dt.date.fromisoformat(test["from"]), dt.date.fromisoformat(test["to"])
    got = {"new": [], "beside": [], "old": [], "beside_before": []}
    for v in shorts:
        if v.get("at_24h") is None or kind(v) not in MAPS:
            continue
        born = dt.datetime.fromisoformat(v["published"]).astimezone(ET)
        hour, day = born.strftime("%-I:00 %p"), born.date()
        if start <= day <= end:
            key = {test["new"]: "new", test["beside"]: "beside"}.get(hour)
        elif start - dt.timedelta(days=28) <= day < start:
            key = {test["old"]: "old", test["beside"]: "beside_before"}.get(hour)
        else:
            key = None
        if key:
            got[key].append(v["at_24h"])
    out = {k: {"n": len(x), "at_24h": _med(x)} for k, x in got.items()}
    new, old, beside = out["new"], out["old"], out["beside"]
    if new["n"] < 10 or not old["n"] or not beside["n"]:
        out["result"] = f"NOT READY ({new['n']} of 10 at {test['new']})"
    else:
        out["result"] = "PASS" if new["at_24h"] > old["at_24h"] and new["at_24h"] >= 0.5 * beside["at_24h"] else "NO PASS"
    return out


def md(r):
    if r.get("error"):
        return f"## {r['lang'].upper()}: {r['error']}\n"
    m = r["medians"]
    prelim = " (preliminary: n < 10)" if r["n_shorts"] < 10 else ""
    lines = [f"## {'English' if r['lang'] == 'en' else 'Spanish'} channel ({r['at']})",
             f"- Subscribers {r['subscribers']}, total views {r['total_views']}, videos {r['videos']} "
             f"(public {r['public']}, scheduled {r['scheduled']}, private {r['private']}, unlisted {r['unlisted']})",
             f"- Views last 24 h / 48 h / 7 d (our snapshots): {r['views_24h']} / {r['views_48h']} / {r['views_7d']}",
             f"- Public Shorts 48 h+: {r['n_shorts']}{prelim}. Medians: views {m['views']}, at 24 h {m['at_24h']}, "
             f"72 h {m['at_72h']}, 7 d {m['at_7d']}; engagement ratio (engaged/views) {m['stayed_pct']}%; % viewed {m['avg_pct']}; "
             f"subs per 1,000 engaged views {m['subs_per_1k']}",
             f"- Shorts feed share of views (28 d): {r['shorts_feed_share_pct']}%",
             "- Likely problem per Short: " + ", ".join(f"{k} {n}" for k, n in sorted(r["problems"].items())),
             "- Traffic sources (28 d): " + (", ".join(f"{s['insightTrafficSourceType']} {s['views']}" for s in r["sources"][:6])
                                             if isinstance(r["sources"], list) else str(r["sources"])),
             "- Search terms (28 d): " + (", ".join(f"{t['insightTrafficSourceDetail']} {t['views']}" for t in r["search_terms"][:10])
                                          if isinstance(r["search_terms"], list) and r["search_terms"] else "none / unavailable"),
             f"- Restrictions: {r['restricted'] or 'none found'}",
             "", "| Strongest (72 h views or rate) | views | 72 h | eng. ratio | % viewed | hook kept | subs |", "|---|---|---|---|---|---|---|"]
    row = lambda v: (f"| {v['title'][:55]} | {v['views']} | {v['at_72h']} | {v['stayed_pct']} | {v['avg_pct']} | "
                     f"{v.get('hook_kept_pct')} | {v['subs']} |")
    lines += [row(v) for v in r["top"]]
    lines += ["", "| Weakest | views | 72 h | eng. ratio | % viewed | hook kept | problem |", "|---|---|---|---|---|---|---|"]
    lines += [f"| {v['title'][:55]} | {v['views']} | {v['at_72h']} | {v['stayed_pct']} | {v['avg_pct']} | "
              f"{v.get('hook_kept_pct')} | {v.get('problem')} |" for v in r["bottom"]]
    for dim, rows in (r.get("patterns") or {}).items():
        lines += ["", f"| By {dim} | n | median views | at 72 h | eng. ratio | % viewed | subs/1k | engagement/1k |", "|---|---|---|---|---|---|---|---|"]
        for k, m in sorted(rows.items(), key=lambda kv: -(kv[1]["views"] or 0)):
            lines.append(f"| {k}{' (prelim.)' if m['n'] < 5 else ''} | {m['n']} | {m['views']} | {m['views_72h']} | "
                         f"{m['stayed_pct']} | {m['avg_pct']} | {m['subs_per_1k']} | {m.get('eng_per_1k')} |")
    if r.get("slots"):
        lines += ["", "| Posted at (ET, last 28 days) | n | median at 24 h | map Shorts n | map Shorts at 24 h |", "|---|---|---|---|---|"]
        lines += [f"| {h} | {x['n']} | {x['at_24h']} | {x['maps_n']} | {x['maps_24h']} |" for h, x in
                  sorted(r["slots"]["hours"].items(), key=lambda kv: -kv[1]["n"])]
        lines += ["", "Posting time: " + r["slots"]["reading"]]
    if r.get("slot_test"):
        t, c = r["slot_test"], r["slot_test"]["config"]
        lines += ["", f"Slot test {c['from']} to {c['to']} (map Shorts, median at 24 h): {t['result']}. " + "; ".join(
            f"{name} {t[k]['at_24h']} (n={t[k]['n']})" for k, name in (
                ("new", c["new"]), ("beside", f"{c['beside']} same days"), ("old", f"{c['old']} 28 days before"),
                ("beside_before", f"{c['beside']} 28 days before")))]
    lines += ["", "Unavailable through the API: " + "; ".join(r["unavailable"]) + "."]
    return "\n".join(lines) + "\n"


USAGE = """usage: python -m studio.growth [--lang en|es]
  audits both channels (or one) through the YouTube Data + Analytics APIs and rewrites
  content/learn/growth-audit.json + growth-audit.md; -h/--help prints this and changes nothing"""


def parse(argv):
    """(langs, None) or (None, exit code). Dec 23 (lesson L-topicscan-help-scans, repeat): `--help` ran the full audit
    (about 18 YouTube Data API units) and rewrote growth-audit.*; help or an unknown option now only prints the usage."""
    if any(a in ("-h", "--help") for a in argv):
        return None, 0
    langs, rest = ["en", "es"], list(argv)
    if "--lang" in rest:
        i = rest.index("--lang")
        if i + 1 >= len(rest) or rest[i + 1] not in ("en", "es"):
            return None, 2
        langs = [rest[i + 1]]
        del rest[i:i + 2]
    return (langs, None) if not rest else (None, 2)


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    langs, code = parse(argv)
    if langs is None:
        print(USAGE)
        return code
    out = {lang: audit(lang) for lang in langs}
    for r in out.values():
        if not r.get("error"):
            r["patterns"] = patterns(r)
            r["slots"] = slots(r["shorts"], lambda v: v.get("category"), at=("12 PM", "07 PM") if r["lang"] == "es" else ("08 AM", "06 PM"))
            test = (json.loads((ROOT / "config" / "channel.json").read_text()).get(
                "auto_publish_es" if r["lang"] == "es" else "auto_publish") or {}).get("slot_test")
            if test:
                r["slot_test"] = {**slot_test(r["shorts"], lambda v: v.get("category"), test), "config": test}
    old = json.loads((LEARN / "growth-audit.json").read_text()) if (LEARN / "growth-audit.json").exists() else {}
    old.update(out)
    (LEARN / "growth-audit.json").write_text(json.dumps(old, indent=1, ensure_ascii=False, default=str))
    text = "# Growth audit (studio.growth; heuristic problem codes, the channel's own medians)\n\n" + \
           "\n".join(md(old[k]) for k in ("en", "es") if k in old)
    (LEARN / "growth-audit.md").write_text(text)
    print(text)


if __name__ == "__main__":
    sys.exit(main())
