"""Promotion campaigns -> website clicks at 24 h / 72 h / 7 days (owner Nov 29, "Website traffic, audience conversion
and revenue" #3). Reads the per-day store of studio.webstats (Cloudflare Web Analytics); never calls the network.

    python -m studio.webcampaigns                         # evaluate every placement -> content/learn/web-campaigns.json
    python -m studio.webcampaigns place /v/tracker-ig/ --at 2026-11-30T14:00:00Z --where "Instagram Reel caption: tracker demo"
    python -m studio.webcampaigns paths                   # campaign / owner-test / typed paths (studio.sitelinks)

A PLACEMENT is one link put somewhere at a known time (content/learn/campaign-placements.json). Its clicks are the
page views of its counted path (/v/<id>/ or a typed short path) from the placement hour on: hour resolution, because
Cloudflare's finest stored grouping here is the hour. A checkpoint is FINAL only when the stored data reaches past
it; before that it shows "so far". Clicks are split by referrer group (Instagram's bio link opened in a Facebook
browser shows as Facebook). Owner-test paths (/v/test-*) are reported apart and never counted as campaign results.
Shorts description links are NOT clickable: a Short's /v/ link is placed anyway, so its expected 0 is measured, not
assumed.
"""
import argparse
import datetime as dt
import json
from pathlib import Path

from . import webquality, webstats

ROOT = Path(__file__).resolve().parent.parent
LEARN = ROOT / "content" / "learn"
PLACEMENTS = LEARN / "campaign-placements.json"
RESULTS = LEARN / "web-campaigns.json"
CHECKS = (("24h", 24), ("72h", 72), ("7d", 168))


def _t(s):
    return dt.datetime.fromisoformat(str(s).replace("Z", "+00:00"))


def load_placements():
    return json.loads(PLACEMENTS.read_text()) if PLACEMENTS.exists() else []


def covered_until(store):
    """The latest moment the stored data covers continuously (end of the last complete day or a partial day's read)."""
    last = None
    for day, d in sorted(store["days"].items()):
        end = _t(d["window_et"][1])
        last = end if d["complete"] else min(end, _t(d["read_at_et"]))
        if not d["complete"]:
            break
    return last


def clicks(store, paths, start, end):
    """Page views of `paths` in hour buckets from start's hour up to (not including) end, split by referrer group."""
    s = start.replace(minute=0, second=0, microsecond=0)
    total, by = 0, {}
    paths = set(paths)
    for d in store["days"].values():
        for hour, path, ref, n in d.get("clicks", []):
            if path in paths and s <= _t(hour) < end:
                total += n
                g = webstats.ref_group(ref)
                by[g] = by.get(g, 0) + n
    return total, by


def evaluate(store=None, placements=None, now=None):
    store = store if store is not None else webstats.load()
    placements = placements if placements is not None else load_placements()
    now = now or dt.datetime.now(dt.timezone.utc)
    upto = covered_until(store) or now
    out = []
    for p in placements:
        start = _t(p["placed_utc"])
        rec = {k: p[k] for k in p}
        rec["checkpoints"] = {}
        for name, hours in CHECKS:
            end = start + dt.timedelta(hours=hours)
            stop = min(end, upto)
            n, by = clicks(store, p["paths"], start, stop)
            # minute data: the redirect often leaves before the counter loads, and platforms open new links
            # automatically; count clicks as max(redirect views, arrivals it sent) per minute, machines apart
            q = {"clicks": 0, "likely_automated": 0, "likely_human": 0}
            for path in p["paths"]:
                lc = webquality.link_clicks(store, path, start.replace(second=0), stop)
                for k in q:
                    q[k] += lc[k]
            final = upto >= end
            rec["checkpoints"][name] = {"clicks": max(n, q["clicks"]), "likely_automated": q["likely_automated"],
                                        "likely_human": max(n, q["clicks"]) - q["likely_automated"],
                                        "redirect_page_views": n, "by_source": by, "final": final,
                                        **({} if final else {"so_far_through": upto.astimezone(webstats.ET).isoformat(timespec="minutes")})}
        out.append(rec)
    tests = {}
    for d in store["days"].values():
        for _hour, path, _ref, n in d.get("clicks", []):
            if path.startswith("/v/test-"):
                tests[path] = tests.get(path, 0) + n
    return {"evaluated_at": now.isoformat(timespec="minutes"), "data_through": upto.isoformat(timespec="minutes"),
            "placements": out, "owner_test_clicks": tests}


def lines(res):
    L = []
    for p in res["placements"]:
        cps = []
        for name, _h in CHECKS:
            c = p["checkpoints"][name]
            src = ", ".join(f"{g} {n}" for g, n in sorted(c["by_source"].items(), key=lambda x: -x[1]))
            cps.append(f"{name} {c.get('likely_human', c['clicks'])} likely human / {c['clicks']} raw{'' if c['final'] else ' so far'}")
        placed = _t(p["placed_utc"]).astimezone(webstats.ET)
        L.append(f"{p['id']} [{p['platform']}, {p['topic']}] placed {placed:%b %-d %-I:%M %p} ET ({p['where']}): " + "; ".join(cps))
    if res["owner_test_clicks"]:
        L.append("Owner-test clicks (not campaign results): " + ", ".join(f"{k} {v}" for k, v in res["owner_test_clicks"].items()))
    return L or ["No campaign placements recorded yet (python -m studio.webcampaigns place ...)"]


def place(path, at, where, note=""):
    from . import sitelinks
    camp = sitelinks.campaign_links().get(path)
    if not camp and not path.startswith("/v/"):
        raise SystemExit(f"{path} is not a counted path (python -m studio.webcampaigns paths)")
    camp = camp or {"id": path.strip("/").split("/")[-1], "platform": "youtube-short", "topic": "video", "lang": "es" if path.rstrip("/").endswith("-es") else "en"}
    pl = load_placements()
    pl.append({"id": camp["id"], "paths": [path], "placed_utc": _t(at).astimezone(dt.timezone.utc).isoformat().replace("+00:00", "Z"),
               "where": where, "platform": camp["platform"], "topic": camp["topic"], "lang": camp["lang"], **({"note": note} if note else {})})
    PLACEMENTS.write_text(json.dumps(pl, indent=1, ensure_ascii=False) + "\n")
    return pl[-1]


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd")
    p = sub.add_parser("place")
    p.add_argument("path")
    p.add_argument("--at", required=True, help="when the link went live (ISO time; Z = UTC)")
    p.add_argument("--where", required=True)
    p.add_argument("--note", default="")
    sub.add_parser("paths")
    a = ap.parse_args(argv)
    if a.cmd == "place":
        print(json.dumps(place(a.path, a.at, a.where, a.note), ensure_ascii=False))
        return 0
    if a.cmd == "paths":
        from . import sitelinks
        for path, c in sitelinks.campaign_links().items():
            print(f"{path:34} {c['kind']:10} {c['platform']:10} {c['topic']:9} -> {c['target']}")
        return 0
    res = evaluate()
    RESULTS.write_text(json.dumps(res, indent=1, ensure_ascii=False) + "\n")
    print("\n".join(lines(res)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
