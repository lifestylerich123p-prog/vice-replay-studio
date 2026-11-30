"""Impact of new or substantially improved guides (owner Nov 30, "CONTENT DISTRIBUTION AND GROWTH PHASE" #8: record
today's publication baseline; evaluate after 24 h, 72 h, 7 d and 28 d; English and Spanish separately; don't judge new
SEO pages prematurely).

    python -m studio.guidelaunch            # every launch batch, per page and per language, at each checkpoint reached
    python -m studio.guidelaunch --json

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
    pv = arr = internal = from_videos = to_map = 0
    for k in days:
        v = (web[k].get("pages") or {}).get(path) or [0, 0]
        pv, arr = pv + v[0], arr + v[1]
        for row in web[k].get("funnel") or []:
            _, dest, host, refpath = row[0], row[1], row[2], row[3]
            if dest == path and host == "vicereplay.com" and refpath.startswith("/v/"):
                from_videos += row[4]   # our counted video/social links (/v/<topic>/); likely-human split: studio.webquality
            elif dest == path and host == "vicereplay.com" and refpath and refpath != path:
                internal += row[4]
            if refpath == path and ("map" in dest or "mapa" in dest or "progress" in dest or "progreso" in dest):
                to_map += row[4]
    return {"page_views": pv, "arrivals": arr, "internal_arrivals": internal, "from_video_links": from_videos, "to_map_or_tracker": to_map,
            "days": f"{days[0]}..{days[-1]}"}


def evaluate(batch, web, sc, today):
    pub = dt.date.fromisoformat(batch["published_at"][:10])
    rows = []
    for p in batch["pages"]:
        r = {"path": p["path"], "lang": p["lang"], "kind": p["kind"], "baseline": p.get("baseline"), "checkpoints": {}}
        for name, n in CHECKPOINTS:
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
    a = ap.parse_args(argv)
    launches, web, sc = load()
    today = dt.date.today()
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
