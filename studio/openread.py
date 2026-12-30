"""What a Short's FIRST FRAME shows, and the reading of the opening test (experiment en-answer-drawing-2026-12).

    python -m studio.openread                  # the pairs: what is booked, what is public, the numbers that exist
    python -m studio.openread --labels en      # the first frame of every episode in the upload registry

Lesson L-first-frame-mislabelled (Dec 30): a lettering card over the next card's map was counted as "no map", because the
label came from the first card's own type. `first_frame` follows the renderer instead (studio/make_video.py "payoff").
stay = engaged views / views from the Shorts feed (YouTube Analytics), not Studio's "stayed to watch". Analytics counts
whole days (Pacific time), so both Shorts of a pair are read over their first 4 calendar days. No number = unavailable, never 0.
"""
import argparse
import datetime as dt
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LEARN = ROOT / "content" / "learn"
TEST = "en-answer-drawing-2026-12"
DAYS = 4


def _picture(chart):
    bg = str(chart.get("bg") or "")
    if chart.get("type") == "map":
        return "map"
    if chart.get("type") == "diagram" or "media/art/" in bg or "media/diagrams/" in bg:
        return "drawing"
    if chart.get("type") not in ("kinetic", "quote", None):
        return "board"
    if bg in ("vice", "synthwave"):
        return "plain"
    return "photo"  # an explicit official photo, or one the renderer picks


def first_frame(ep, lang="en"):
    """'map', 'drawing', 'board' (a finished list/number card), 'photo', 'plain' or 'footage': what a viewer sees at 0.0 s."""
    from .charts import PAYOFF_TYPES
    segs = ep.get("short") or ep.get("segments") or []
    if not segs:
        return None
    chart = lambda s: (s.get("chart_es") if lang == "es" else None) or s.get("chart") or {}
    a, b = chart(segs[0]), chart(segs[1]) if len(segs) > 1 else {}
    if not a:
        return "footage"
    if (a.get("type") == "kinetic" and b.get("type") in PAYOFF_TYPES and ep.get("payoff_hook", True)
            and segs[0].get("payoff", True)):
        return "map" if b["type"] == "map" else "board"
    return _picture(a)


def experiment(path=None):
    d = json.loads(Path(path or LEARN / "experiments.json").read_text())
    return next(e for e in d["experiments"] if e["id"] == TEST)


def rows(exp, registry, publish, feed, today):
    """One row per pair. registry: {video: {slug, item}}, publish: {video: aware datetime}, feed(video, start, end) ->
    (views, engaged) or None. A side is read only once its DAYS are over; a side not public yet has no number."""
    vid = {r.get("slug"): v for v, r in registry.items() if r.get("item", "short") == "short"}
    out = []
    for p in exp["pairs"]:
        row = {"variant": p["variant"], "control": p["control"], "diff": None}
        for arm in ("variant", "control"):
            v, side = vid.get(p[arm]), {"stay": None, "feed": None, "why": "not public yet"}
            at = publish.get(v)
            if at:
                planned = p[arm + "_slot"]
                start, end = at.date(), at.date() + dt.timedelta(days=DAYS - 1)
                if at.strftime("%Y-%m-%d %-I:%M %p") != planned:
                    side["why"] = f"published {at:%Y-%m-%d %-I:%M %p}, planned {planned}: pair dropped"
                elif today <= end + dt.timedelta(days=2):  # Analytics fills in 2-3 days late
                    side["why"] = f"read after {end + dt.timedelta(days=2)}"
                else:
                    got = feed(v, start, end)
                    if got and got[0]:
                        side = {"stay": round(100 * got[1] / got[0], 1), "feed": got[0], "why": None}
                    else:
                        side["why"] = "unavailable"
            row[arm + "_read"] = side
        a, b = row["variant_read"], row["control_read"]
        if a["stay"] is not None and b["stay"] is not None:
            row["diff"], row["ratio"] = round(a["stay"] - b["stay"], 1), round(a["feed"] / b["feed"], 2)
        out.append(row)
    return out


def t_p(t, df):
    """Two-sided p of Student's t (numerical integral of its density; no scipy here)."""
    c = math.exp(math.lgamma((df + 1) / 2) - math.lgamma(df / 2)) / math.sqrt(df * math.pi)
    n, x = 4000, abs(t)
    f = lambda u: c * (1 + u * u / df) ** (-(df + 1) / 2)
    s = f(0) + f(x) + sum((4 if i % 2 else 2) * f(x * i / n) for i in range(1, n))
    return max(0.0, 1 - 2 * s * x / n / 3)


def verdict(rs, planned):
    d = [r["diff"] for r in rs if r["diff"] is not None]
    if len(d) < 2:
        return {"n": len(d), "mean": d[0] if d else None, "p": None, "verdict": "too early"}
    m = sum(d) / len(d)
    sd = math.sqrt(sum((x - m) ** 2 for x in d) / (len(d) - 1))
    p = t_p(m / (sd / math.sqrt(len(d))), len(d) - 1) if sd else (0.0 if m else 1.0)
    pending = any("read after" in (r[a]["why"] or "") or "not public" in (r[a]["why"] or "")
                  for r in rs for a in ("variant_read", "control_read"))
    if pending:
        v = "too early"  # no decision before every pair is in or dropped
    elif len(d) >= 30:
        v = "WIN" if m >= 3 and p < .04 else "NO PROVEN EFFECT"
    else:
        v = "STOP" if m <= 0 else "WIN" if p < .01 else "NOT PROVEN: add pairs, up to 30"
    return {"n": len(d), "planned": planned, "mean": round(m, 1), "p": round(p, 3), "verdict": v}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--labels", choices=("en", "es"))
    a = ap.parse_args(argv)
    if a.labels:
        reg = json.loads((LEARN / ("uploads-es.json" if a.labels == "es" else "uploads.json")).read_text())
        for r in reg.values():
            f = ROOT / "episodes" / f"{r.get('slug')}.json"
            if r.get("item", "short") == "short" and f.exists():
                print(f"{first_frame(json.loads(f.read_text()), a.labels) or '-':8} {r['slug']}")
        return 0
    from . import trial
    from .retention import report
    from .youtube_upload import token
    tok = []

    def feed(v, start, end):
        tok or tok.append(token())
        for r in report(tok[0], metrics="views,engagedViews", dimensions="insightTrafficSourceType", filters=f"video=={v}",
                        startDate=start.isoformat(), endDate=end.isoformat()):
            if r.get("insightTrafficSourceType") == "SHORTS":
                return r["views"], r["engagedViews"]
        return None
    exp = experiment()
    rs = rows(exp, json.loads((LEARN / "uploads.json").read_text()), trial.published("en"), feed, dt.datetime.now(trial.ET).date())
    for r in rs:
        side = lambda k: f"{r[k]['stay']}% of {r[k]['feed']}" if r[k]["stay"] is not None else r[k]["why"]
        print(f"{r['variant'][5:]:28} {side('variant_read'):24} | {r['control'][5:]:28} {side('control_read'):24} | {r['diff'] if r['diff'] is not None else '-'}")
    print(json.dumps(verdict(rs, len(exp["pairs"]))), "| rule: experiments.json", TEST)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
