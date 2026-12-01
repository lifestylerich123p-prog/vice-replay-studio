"""Experiment readout at matched ages (owner Nov 30: "measure performance at 24 hours, 72 hours and seven days ...
views, viewed versus swiped away, retention, subscribers gained, engagement per thousand views, search traffic and
website referrals. Do not make permanent format decisions based on seven videos alone").

    python -m studio.expreadout                   # every running experiment with slots: variant vs same-day control
    python -m studio.expreadout --exp en-opening-map-first [--json] [--save]

Arms: the Short in the experiment's slot that day (variant) and the Short in the channel's other slot that day
(control), from approved_queue.json + the upload registries. Per video and age (24 h / 72 h / 7 d):
* views: interpolated from our hourly snapshots (content/learn/history.jsonl; None when the age isn't bracketed);
* engaged views, average % viewed, average view duration, subscribers gained, likes+comments+shares per 1,000 views,
  search share: YouTube Analytics over the day window [publish day, publish day + age], only once that window is
  older than Analytics' ~2-day lag ("pending" before that; a 0-9 view video's retention is "unavailable", never 0);
* viewed vs swiped away: NOT in the API ("Studio only": logged from screenshots with /stats when the owner sends one);
* website referrals: counted /v/ link placements for that video (python -m studio.webcampaigns), else "no counted link".
Verdict rules: fewer than 5 per arm = "preliminary"; a format decision needs 10+ per arm across at least two weeks
with the same direction at 72 h and 7 d, and the owner decides anything permanent. --save stores each checkpoint once
under the experiment's "readouts" in content/learn/experiments.json.
"""
import argparse
import datetime as dt
import json
import statistics
import sys
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parent.parent
LEARN = ROOT / "content" / "learn"
ET = ZoneInfo("America/New_York")
AGES = (24, 72, 168, 672)  # owner Dec 1 (Autopilot #7): 24 h, 72 h, 7 d and 28 d
SLOTS = {"en": ("8:00 AM", "6:00 PM"), "es": ("12:30 PM", "7:00 PM")}
ANALYTICS_LAG_D = 2
PRELIM_N, DECIDE_N = 5, 10


def _load(name):
    p = LEARN / name
    return json.loads(p.read_text()) if p.exists() else {}


def arms(exp, queue=None, uploads=None):
    """[(date, arm, slot, slug, video_id)] for every experiment slot already in the queue."""
    lang = exp.get("lang", "en")
    queue = queue if queue is not None else _load("approved_queue.json").get("items", [])
    uploads = uploads if uploads is not None else _load("uploads.json" if lang == "en" else "uploads-es.json")
    by_slot = {tuple(i[lang]): i["slug"] for i in queue if isinstance(i, dict) and i.get(lang) and i.get("item", "short") == "short"}
    vid_of = {}
    for vid, u in uploads.items():
        if u.get("item", "short") == "short":
            vid_of.setdefault(u.get("slug"), vid)
    out = []
    for day, vslot in sorted((exp.get("experiment_slots") or {}).items()):
        cslot = next(s for s in SLOTS[lang] if s != vslot)
        for arm, slot in (("variant", vslot), ("control", cslot)):
            slug = by_slot.get((day, slot))
            out.append((day, arm, slot, slug, vid_of.get(slug)))
    return out


def _published(day, slot):
    return dt.datetime.strptime(f"{day} {slot}", "%Y-%m-%d %I:%M %p").replace(tzinfo=ET)


def applied_change(exp, day, slot):
    for a in exp.get("applied", []):
        if a.get("date") == day and a.get("slot") == slot:
            return a.get("change", "")
    return None


def measure(vid, published, now, tok=None, snaps=None, analytics=None):
    """Metrics per age for one video. `analytics(vid, start, end)` returns a dict or None (injected in tests)."""
    from . import growth
    snaps = growth.snapshots() if snaps is None else snaps
    res = {}
    for h in AGES:
        if now < published + dt.timedelta(hours=h):
            res[h] = {"status": "not reached"}
            continue
        r = {"views": growth.views_at(snaps, vid, published.astimezone(dt.timezone.utc), h)}
        start = published.date()
        end = start + dt.timedelta(days=max(0, h // 24 - 1))
        if (now.date() - end).days < ANALYTICS_LAG_D:
            r["analytics"] = "pending (Analytics lag ~2 days)"
        elif analytics:
            a = analytics(vid, start, end) or {}
            v = a.get("views") or 0
            r.update(engaged=a.get("engagedViews"), subs=a.get("subscribersGained"),
                     eng_per_1k=round(1000 * sum(a.get(k, 0) or 0 for k in ("likes", "comments", "shares")) / v, 1) if v else None,
                     search_pct=a.get("search_pct"))
            if v >= 10:
                r.update(pct_viewed=a.get("averageViewPercentage"), avg_s=a.get("averageViewDuration"))
            else:
                r.update(pct_viewed="unavailable (<10 views)", avg_s="unavailable (<10 views)")
        r["swiped_away"] = "Studio only"
        res[h] = r
    return res


def _analytics_fn(lang):
    from .retention import report
    from .youtube_upload import channel_ids, token_for
    tok = token_for(channel_ids()[lang], "YT_REFRESH_TOKEN" if lang == "en" else "YT_ES_REFRESH_TOKEN")

    def fn(vid, start, end):
        base = dict(startDate=start.isoformat(), endDate=end.isoformat(), filters=f"video=={vid}")
        try:
            rows = report(tok, metrics="views,engagedViews,averageViewPercentage,averageViewDuration,subscribersGained,"
                                       "likes,comments,shares", **base)
            src = report(tok, metrics="views", dimensions="insightTrafficSourceType", **base)
        except Exception as e:  # noqa: BLE001 - one failed read is reported, not fatal
            return {"error": str(e)[:80]}
        a = dict(rows[0]) if rows else {}
        tot = sum(r["views"] for r in src)
        a["search_pct"] = round(100 * sum(r["views"] for r in src if r["insightTrafficSourceType"] == "YT_SEARCH") / tot, 1) if tot else None
        return a
    return fn


def opening(slug):
    """'map' when the Short opens on a map card, else the first card's type (None if unknown)."""
    try:
        ep = json.loads((ROOT / "episodes" / f"{slug}.json").read_text())
    except (OSError, ValueError, TypeError):
        return None
    c = ((ep.get("short") or [{}])[0].get("chart") or {})
    return c.get("type") or "statement"


def pair_status(exp, variant, control):
    """Is this day's pair a fair comparison for the experiment's variable? Only the opening-frame experiment can be
    checked from the files; others count unless their 'applied' note says n/a."""
    ch = (variant.get("applied") or "").lower()
    if ch.startswith("n/a") or ch.startswith("reverted"):
        return "excluded (" + ch[:40] + ")"
    if exp.get("variable") == "opening frame":
        if opening(variant["slug"]) != "map":
            return "excluded (variant doesn't open on a map card)"
        if opening(control["slug"]) == "map":
            return "excluded (control also opens on a map card)"
    return "valid"


def site_refs(slug):
    camp = _load("web-campaigns.json")
    rows = [p for p in (camp.get("placements") or []) if slug and slug in json.dumps(p)]
    return f"{len(rows)} counted link(s): python -m studio.webcampaigns" if rows else "no counted link"


def summarize(rows):
    """Medians per arm and age (views only where measured) + the verdict label."""
    out = {}
    for arm in ("variant", "control"):
        rs = [r for r in rows if r["arm"] == arm and r.get("video") and r.get("pair") == "valid"]
        out[arm] = {"n": len(rs)}
        for h in AGES:
            xs = [r["ages"][h].get("views") for r in rs if isinstance(r["ages"].get(h), dict) and r["ages"][h].get("views") is not None]
            out[arm][f"views_{h}h"] = round(statistics.median(xs), 1) if xs else None
    n = min(out["variant"]["n"], out["control"]["n"])
    out["verdict"] = ("insufficient (n=%d per arm)" % n if n < PRELIM_N else
                      "preliminary (n=%d per arm; a decision needs %d+ over two weeks)" % (n, DECIDE_N) if n < DECIDE_N else
                      "enough for the owner to decide if 72 h and 7 d agree")
    return out


def readout(exp, now=None, analytics=None, snaps=None):
    now = now or dt.datetime.now(ET)
    rows = []
    for day, arm, slot, slug, vid in arms(exp):
        r = {"date": day, "arm": arm, "slot": slot, "slug": slug, "video": vid,
             "applied": applied_change(exp, day, slot) if arm == "variant" else None}
        if vid:
            r["ages"] = measure(vid, _published(day, slot), now, snaps=snaps, analytics=analytics)
            r["site"] = site_refs(slug)
        rows.append(r)
    by_day = {}
    for r in rows:
        by_day.setdefault(r["date"], {})[r["arm"]] = r
    for d in by_day.values():
        st = pair_status(exp, d["variant"], d["control"]) if d["variant"].get("slug") and d["control"].get("slug") else "incomplete"
        for r in d.values():
            r["pair"] = st
    return {"id": exp["id"], "rows": rows, "summary": summarize(rows)}


def main(argv=None):
    ap = argparse.ArgumentParser(prog="python -m studio.expreadout", description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--exp")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--save", action="store_true")
    ap.add_argument("--offline", action="store_true", help="skip YouTube Analytics (views from snapshots only)")
    a = ap.parse_args(argv)
    path = LEARN / "experiments.json"
    reg = json.loads(path.read_text())
    exps = [e for e in reg["experiments"] if e.get("experiment_slots") and (not a.exp or e["id"] == a.exp)]
    outs = []
    for e in exps:
        fn = None if a.offline else _analytics_fn(e.get("lang", "en"))
        outs.append(readout(e, analytics=fn))
    if a.json:
        print(json.dumps(outs, indent=1, default=str, ensure_ascii=False))
    else:
        for o in outs:
            print(f"== {o['id']}: {o['summary']['verdict']}")
            for r in o["rows"]:
                if not r.get("video"):
                    print(f"  {r['date']} {r['arm']:7} {r['slot']:8} {r['slug'] or '(nothing booked)'}: not uploaded")
                    continue
                cells = []
                for h in AGES:
                    x = r["ages"][h]
                    cells.append(f"{h}h " + ("-" if x.get("status") else f"{x.get('views')}v"
                                             + (f", {x['pct_viewed']}%" if isinstance(x.get('pct_viewed'), (int, float)) else "")
                                             + (f", +{x['subs']} subs" if x.get('subs') is not None else "")))
                note = (f" [{r['applied'][:40]}]" if r.get("applied") else "") + ("" if r.get("pair") == "valid" else f" <{r.get('pair')}>")
                print(f"  {r['date']} {r['arm']:7} {r['slot']:8} {r['slug']}{note}: " + " | ".join(cells))
            s = o["summary"]
            print("  medians: " + "; ".join(f"{arm} n={s[arm]['n']} " + ", ".join(f"{h}h {s[arm][f'views_{h}h']}" for h in AGES)
                                            for arm in ("variant", "control")))
    if a.save:
        for o in outs:
            e = next(x for x in reg["experiments"] if x["id"] == o["id"])
            seen = {(r["date"], r["arm"], r["age"]) for r in e.setdefault("readouts", [])}
            for r in o["rows"]:
                for h, x in (r.get("ages") or {}).items():
                    if x.get("status") or (r["date"], r["arm"], h) in seen or str(x.get("analytics", "")).startswith("pending"):
                        continue
                    e["readouts"].append({"date": r["date"], "arm": r["arm"], "slug": r["slug"], "video": r["video"],
                                          "age": h, **{k: v for k, v in x.items() if k != "swiped_away"},
                                          "read_at": dt.datetime.now(ET).isoformat(timespec="minutes")})
        path.write_text(json.dumps(reg, indent=1, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
