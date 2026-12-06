"""Impact of new or substantially improved guides (owner Nov 30, "CONTENT DISTRIBUTION AND GROWTH PHASE" #8: record
today's publication baseline; evaluate after 24 h, 72 h, 7 d and 28 d; English and Spanish separately; don't judge new
SEO pages prematurely).

    python -m studio.guidelaunch            # every launch batch, per page and per language, at each checkpoint reached
    python -m studio.guidelaunch --json
    python -m studio.guidelaunch --due      # only checkpoints reached and not yet read out (the 1:05 PM report line)
    python -m studio.guidelaunch --due --save   # ... and record them as read out (each checkpoint reported once)
    python -m studio.guidelaunch --baseline <batch> --end YYYY-MM-DD   # store the same-length windows BEFORE a release

A batch may set its own "checkpoints" ([["7 d", 7], ["14 d", 14], ["30 d", 30]]; Impl 002.2, owner Dec 6: comparable 7-,
14- and 30-day periods) and "published_at": null until it is deployed ("not deployed yet", never zero).

Reads only what is already stored: content/learn/guide-launches.json (the batch: page, language, new/improved,
published time, baseline), content/learn/web-daily.json (Cloudflare, complete ET days only), the newest
content/learn/searchconsole-*.json (per-page clicks/impressions, 28-day window, ~2-day lag). Nothing unavailable is
shown as zero: a checkpoint not reached says "not yet", Search Console before its lag says "not yet (lag)".
Page views include owner/test visits unless switched off; visits are arrivals, not people.
"""
import argparse
import datetime as dt
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LEARN = ROOT / "content" / "learn"
LAUNCHES = LEARN / "guide-launches.json"
CHECKPOINTS = (("24 h", 1), ("72 h", 3), ("7 d", 7), ("28 d", 28))
SC_LAG_DAYS = 2


def _days(web, first, last):
    """Complete ET days first..last inclusive that the store has."""
    return [k for k in sorted(web) if first <= k <= last and web[k].get("complete")]


def page_window(web, path, first, last):
    """Page views, arrivals, internal arrivals (from another vicereplay.com page) and clicks from this page to the map
    or tracker, over complete days. None when no complete day is stored yet (never 0)."""
    days = _days(web, first, last)
    if not days:
        return None
    pv = arr = internal = from_videos = to_map = from_home = from_links = 0
    for k in days:
        v = (web[k].get("pages") or {}).get(path) or [0, 0]
        pv, arr = pv + v[0], arr + v[1]
        for row in web[k].get("funnel") or []:
            _, dest, host, refpath = row[0], row[1], row[2], row[3]
            if dest == path and host == "vicereplay.com" and refpath.startswith("/v/"):
                from_videos += row[4]   # our counted video/social links (/v/<topic>/); likely-human split: studio.webquality
            elif dest == path and host == "vicereplay.com" and refpath and refpath != path:
                internal += row[4]
                from_home += row[4] if refpath in ("/", "/es/") else 0     # Impl 002.2: homepage -> this page
                from_links += row[4] if refpath == "/links/" else 0        # bio link page -> this page
            if refpath == path and ("map" in dest or "mapa" in dest or "progress" in dest or "progreso" in dest):
                to_map += row[4]
    out = {"page_views": pv, "arrivals": arr, "internal_arrivals": internal, "from_video_links": from_videos, "to_map_or_tracker": to_map,
           "days": f"{days[0]}..{days[-1]}", "complete_days": len(days)}
    # referring-page rows exist only for pages in studio.webstats FUNNEL_PATHS, on days read after the page joined it
    # (stored per day as funnel_paths); a day without them makes the count unavailable, never 0
    missing = [k for k in days if path not in (web[k].get("funnel_paths") or [])]
    if not missing:
        out.update({"from_home": from_home, "from_links": from_links})
    else:
        why = f"unavailable (referring-page rows not collected on {len(missing)} of {len(days)} days)"
        out.update({"from_home": why, "from_links": why})
    return out


def checkpoints(batch):
    return [tuple(c) for c in batch.get("checkpoints") or CHECKPOINTS]


def baseline(batch, web, end):
    """The same-length windows that END on `end` (the last complete day before the release), per page."""
    last = dt.date.fromisoformat(end)
    out = {}
    for p in batch["pages"]:
        out[p["path"]] = {name: (page_window(web, p["path"], (last - dt.timedelta(days=n - 1)).isoformat(), end)
                                 or "unavailable (no complete day stored)") for name, n in checkpoints(batch)}
    return out


def evaluate(batch, web, sc, today):
    if not batch.get("published_at"):
        return [{"path": p["path"], "lang": p["lang"], "kind": p["kind"], "baseline": p.get("baseline"),
                 "checkpoints": {name: "not deployed yet" for name, _ in checkpoints(batch)}} for p in batch["pages"]]
    pub = dt.date.fromisoformat(batch["published_at"][:10])
    rows = []
    for p in batch["pages"]:
        r = {"path": p["path"], "lang": p["lang"], "kind": p["kind"], "baseline": p.get("baseline"), "checkpoints": {}}
        for name, n in checkpoints(batch):
            end = pub + dt.timedelta(days=n)
            if today <= end:   # the window's last full day isn't over yet
                r["checkpoints"][name] = "not yet"
                continue
            w = page_window(web, p["path"], (pub + dt.timedelta(days=1)).isoformat(), end.isoformat())
            c = {"site": w if w is not None else "unavailable (no complete day stored)"}
            if sc and sc.get("_day") and dt.date.fromisoformat(sc["_day"]) - dt.timedelta(days=SC_LAG_DAYS) >= end:
                c["search_28d"] = sc.get("pages_28d", {}).get(p["path"], "no impressions yet (not proof of non-indexing)")
            else:
                c["search_28d"] = "not yet (Search Console lags ~2 days; pull a new snapshot)"
            r["checkpoints"][name] = c
        rows.append(r)
    return rows


def load():
    launches = json.loads(LAUNCHES.read_text()) if LAUNCHES.exists() else {"batches": []}
    web = json.loads((LEARN / "web-daily.json").read_text())["days"]
    snaps = sorted(LEARN.glob("searchconsole-*.json"))
    sc = None
    if snaps:
        sc = json.loads(snaps[-1].read_text())
        sc["_day"] = snaps[-1].stem.split("searchconsole-")[1]
    return launches, web, sc


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--due", action="store_true", help="only checkpoints reached and not yet read out")
    ap.add_argument("--save", action="store_true", help="with --due: record them as read out")
    ap.add_argument("--baseline", metavar="BATCH", help="store the pre-release windows of this batch")
    ap.add_argument("--end", metavar="YYYY-MM-DD", help="with --baseline: last complete day before the release")
    a = ap.parse_args(argv)
    launches, web, sc = load()
    today = dt.date.today()
    if a.baseline:
        b = next((x for x in launches["batches"] if x["id"] == a.baseline), None)
        if not b or not a.end:
            print("usage: --baseline <batch id> --end YYYY-MM-DD (batch must exist)")
            return 2
        base = baseline(b, web, a.end)
        b["baseline_windows"] = {"end": a.end, "computed": today.isoformat(), "pages": base}
        LAUNCHES.write_text(json.dumps(launches, indent=1, ensure_ascii=False) + "\n")
        print(json.dumps(b["baseline_windows"], indent=1, ensure_ascii=False))
        return 0
    if a.due:
        lines = []
        for b in launches["batches"]:
            done = set(b.get("read_out") or [])
            for name, n in checkpoints(b):
                if name in done or not b.get("published_at"):
                    continue
                rows = evaluate(b, web, sc, today)
                if all(r["checkpoints"].get(name) == "not yet" for r in rows):
                    continue
                for r in rows:
                    c, base = r["checkpoints"][name], ((b.get("baseline_windows") or {}).get("pages") or {}).get(r["path"], {}).get(name)
                    lines.append(f"{b['id']} {name} [{r['lang']}] {r['path']}: {json.dumps(c, ensure_ascii=False)} | before: "
                                 f"{json.dumps(base, ensure_ascii=False) if base else 'no baseline stored'}")
                if a.save:
                    b.setdefault("read_out", []).append(name)
        if a.save and lines:
            LAUNCHES.write_text(json.dumps(launches, indent=1, ensure_ascii=False) + "\n")
        print("\n".join(lines) if lines else "no launch checkpoint due")
        return 0
    out = {b["id"]: evaluate(b, web, sc, today) for b in launches["batches"]}
    if a.json:
        print(json.dumps(out, indent=1, ensure_ascii=False))
        return 0
    for bid, rows in out.items():
        print(f"== {bid}")
        for lang in ("en", "es"):
            for r in (x for x in rows if x["lang"] == lang):
                print(f"  [{lang}] {r['path']} ({r['kind']}; baseline {r['baseline']})")
                for name, c in r["checkpoints"].items():
                    print(f"      {name}: {c}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
