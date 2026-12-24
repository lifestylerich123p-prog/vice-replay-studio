"""Scorecard: turn raw YouTube numbers into "what works for US" (run automatically at the end of studio.learn).

    python -m studio.scorecard        # rebuild from content/learn/channel.json (+ analytics.json, history.jsonl)

Why: "views per hour since posting" flatters brand-new videos. Every learn run appends a snapshot to
content/learn/history.jsonl, so each upload gets a fair "views in its first 24 h" number. Each Short is tagged by
what we control (our own vs campaign clip, hook style, length, posting slot), and groups are compared by median.
Writes content/learn/scorecard.md (the daily run reads it before picking a topic): group table, best/worst
uploads, and auto "do more / do less" lines (only for groups with 3+ uploads, so one fluke doesn't steer us).
"""
import datetime as dt
import json
import re
import statistics
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parent.parent
LEARN = ROOT / "content" / "learn"
HIST = LEARN / "history.jsonl"
ET = ZoneInfo("America/New_York")


def ts(s):
    return dt.datetime.fromisoformat(s.replace("Z", "+00:00"))


def append_history(snap):
    line = {"t": snap["checked"], "views": {v["id"]: v["views"] for v in snap["videos"]}}
    with HIST.open("a") as f:
        f.write(json.dumps(line, separators=(",", ":")) + "\n")


def load_history():
    if not HIST.exists():
        return []
    out = []
    for line in HIST.read_text().splitlines():
        try:
            h = json.loads(line)
            out.append((ts(h["t"]), h["views"]))
        except (ValueError, KeyError):
            continue
    return sorted(out, key=lambda x: x[0])


def views_at(hist, vid, published, hours=24, slack=13):
    """Views at `hours` after publishing, interpolated between the two snapshots around it (None if no data)."""
    target = published + dt.timedelta(hours=hours)
    pts = [(t, v[vid]) for t, v in hist if vid in v]
    before = [p for p in pts if p[0] <= target]
    after = [p for p in pts if p[0] >= target]
    if before and after:
        (t0, v0), (t1, v1) = before[-1], after[0]
        if t1 == t0:
            return v0
        if (t1 - t0) > dt.timedelta(hours=2 * slack):
            return None
        return round(v0 + (v1 - v0) * (target - t0) / (t1 - t0))
    if after and after[0][0] - target <= dt.timedelta(hours=slack):  # first check came a little late: close enough
        return after[0][1]
    return None


def tags(v):
    t = v["title"]
    base = re.sub(r"#\w+|\bGTA\s?(6|VI)\b|\bGTA6\b", "", t, flags=re.I)  # "GTA 6" is in every title
    out = {"kind": "campaign clip" if re.search(r"\blacy\b|kreek", t, re.I) else "own Short"}
    low = base.lower()
    out["format"] = ("campaign clip" if out["kind"] == "campaign clip" else
                     "quiz" if re.search(r"guess|quiz|only real|\b\d/\d\b|can you name", t, re.I) else
                     "comparison" if re.search(r"gta ?5|gta v\b| vs |took away|never did|difference|\bmap\b.*\b(florida|real)", t, re.I) else
                     "streamer" if re.search(r"speed|kai|lacy|jynxzi|clix|streamer|tgg|kreek", low) else
                     "tips/discovery" if re.search(r"tip|how to|money|cheat|save|secret|hidden|first|setting|grind|replay", low) else
                     "news/facts")
    if re.search(r"catch", base, re.I):
        hook = "catch"
    elif re.search(r"\d|\$", base):
        hook = "number"
    elif "?" in base:
        hook = "question"
    else:
        hook = "statement"
    out["hook"] = hook
    s = v.get("seconds") or 0
    out["length"] = "<=15 s" if s <= 15 else "16-30 s" if s <= 30 else "31-60 s" if s <= 60 else "60+ s"
    h = ts(v["published"]).astimezone(ET).hour
    out["slot (ET)"] = "morning <12" if h < 12 else "afternoon 12-17" if h < 17 else "evening 17-21" if h < 21 else "late 21+"
    return out


def script_tags(vid, ups):
    """What the episode file says about a Short we made (Nov 22): its picture (our own `chart` graphics, owner
    gameplay, or trailer/screenshot footage only) and whether its first sentence is a question. This is the test of the
    Nov 22 switch to graph Shorts (YouTube's Oct 2026 originality update) and of the "statement, not question" hook."""
    u = ups.get(vid) or {}
    try:
        ep = json.loads((ROOT / "episodes" / f"{u['slug']}.json").read_text())
    except (OSError, ValueError, KeyError):
        return {}
    item = u.get("item")
    segs = ep.get("short") if item == "short" else next(
        (x.get("segments") for x in ep.get("shorts", []) if x.get("id") == item), None)
    if not segs:
        return {}
    media = json.dumps(segs)
    charts = [x.get("chart") for x in segs if x.get("chart")]
    vice = "vice" in str(ep.get("style", "")) or any(
        c.get("type") in VICE_TYPES or c.get("bg") == "vice" for c in charts)
    pic = ("lettering cards" if charts and vice and len(charts) == len(segs) else
           "graph (older charts)" if charts else
           "owner gameplay" if "media/gameplay" in media else "trailer/screenshots")
    first = re.split(r"(?<=[.?!])\s", (segs[0].get("text") or "").strip())[0]
    return {"picture": pic, "opener": "question" if first.endswith("?") else "statement", "card": card_type(charts)}


VICE_TYPES = {"kinetic", "countdown", "versus", "tier", "headline", "meter", "diagram"}
# Groups we no longer make: shown in the tables for the record, never turned into "DO MORE" advice (Nov 23).
RETIRED = {("picture", "trailer/screenshots"): "no trailer images in any video since Nov 23 (owner)",
           ("kind", "campaign clip"): "campaign clips post on ClipCircuit since Nov 20 (owner)",
           ("format", "campaign clip"): "campaign clips post on ClipCircuit since Nov 20 (owner)"}
LAUNCH_END = dt.datetime(2026, 11, 22, 5, 0, tzinfo=dt.timezone.utc)  # launch-week traffic lifted everything before


def card_type(charts):
    """The Short's main card: the most used chart type other than the kinetic hook/question cards (Nov 23)."""
    kinds = [c.get("type", "?") for c in charts if c.get("type") not in ("kinetic", "text")]
    if not kinds:
        return "kinetic only" if charts else "-"
    return max(dict.fromkeys(kinds), key=kinds.count)


def med(xs):
    xs = [x for x in xs if x is not None]
    return round(statistics.median(xs), 1) if xs else None


def build():
    snap = json.loads((LEARN / "channel.json").read_text())
    ana = {}
    if (LEARN / "analytics.json").exists():
        ana = {r["video"]: r for r in json.loads((LEARN / "analytics.json").read_text()).get("videos", [])}
    hist = load_history()
    try:
        ups = json.loads((LEARN / "uploads.json").read_text())
    except (OSError, ValueError):
        ups = {}
    now = ts(snap["checked"])
    rows = []
    for v in snap["videos"]:
        if v["type"] != "Short":
            continue
        pub = ts(v["published"])
        age = (now - pub).total_seconds() / 3600
        extra = script_tags(v["id"], ups) if "campaign" not in tags(v)["kind"] else {}
        r = {**v, **tags(v), "picture": extra.get("picture", "-"), "opener": extra.get("opener", "-"),
             "card": extra.get("card", "-"), "era": "launch week" if pub < LAUNCH_END else "after launch",
             "age_h": round(age, 1),
             "v3": views_at(hist, v["id"], pub, hours=3, slack=2) if age >= 3 else None,
             "v24": views_at(hist, v["id"], pub) if age >= 24 else None,
             "pct": ana.get(v["id"], {}).get("averageViewPercentage")}
        rows.append(r)
    # Nov 24 (owner: "search online how many videos we should be posting a day and go from there"): outside studies
    # disagree (1-3 Shorts/day is the usual advice; no official YouTube number), so measure it on this channel: how
    # many of our own Shorts went public that ET day, and how each of them did.
    per_day = {}
    for r in rows:
        if r["kind"] != "campaign clip":
            per_day[ts(r["published"]).astimezone(ET).date()] = per_day.get(ts(r["published"]).astimezone(ET).date(), 0) + 1
    for r in rows:
        n = per_day.get(ts(r["published"]).astimezone(ET).date(), 0)
        r["Shorts that day"] = "-" if r["kind"] == "campaign clip" else ("4+" if n >= 4 else str(n))
    lines = [f"# Scorecard (auto, {snap['checked'][:16]} UTC): what works for Vice Replay", "",
             "Fair numbers: **24 h views** = views in each Short's first 24 hours (from history snapshots; empty until a",
             "Short has been tracked across its first day). **v/h** = lifetime views per hour. **watched** = average %",
             "of the Short watched (YouTube Analytics, a few days behind). Medians per group; n = number of Shorts.", ""]
    overall = med([r["views_per_hour"] for r in rows])
    advice = []
    for key in ("era", "picture", "card", "format", "kind", "opener", "hook", "length", "slot (ET)", "Shorts that day"):
        groups = {}
        for r in rows:
            if r[key] == "-":  # campaign clips / Shorts without an episode file: no picture/opener tag
                continue
            groups.setdefault(r[key], []).append(r)
        lines += [f"## By {key}", "", "| Group | n | median v/h | median 3 h views | median 24 h views | median watched |",
                  "|---|---|---|---|---|---|"]
        for g, rs in sorted(groups.items(), key=lambda kv: -(med([r["views_per_hour"] for r in kv[1]]) or 0)):
            m = med([r["views_per_hour"] for r in rs])
            retired = RETIRED.get((key, g))
            lines.append(f"| {g}{' (retired)' if retired else ''} | {len(rs)} | {m} | "
                         f"{med([r['v3'] for r in rs]) if med([r['v3'] for r in rs]) is not None else '-'} | "
                         f"{med([r['v24'] for r in rs]) or '-'} | "
                         f"{(str(med([r['pct'] for r in rs])) + '%') if med([r['pct'] for r in rs]) else '-'} |")
            if retired or key == "era":
                continue
            if len(rs) >= 3 and overall and m is not None:
                if m >= 1.5 * overall:
                    advice.append(f"DO MORE: {key} = {g} (median {m} v/h vs {overall} overall, n={len(rs)})")
                elif m <= 0.5 * overall:
                    advice.append(f"DO LESS: {key} = {g} (median {m} v/h vs {overall} overall, n={len(rs)})")
        lines.append("")
    best = sorted(rows, key=lambda r: -r["views_per_hour"])
    fmt = lambda r: (f"- {r['views_per_hour']} v/h, {r['views']:,} views, 24 h: {r['v24'] if r['v24'] is not None else '-'}"
                     f" · {r['picture'] if r['picture'] != '-' else r['kind']}"
                     f"{', ' + r['card'] if r['card'] not in ('-',) else ''}, {r['hook']}, {r['length']} · {r['title'][:70]}")
    lines += ["## Best 5", ""] + [fmt(r) for r in best[:5]] + ["", "## Worst 5 (older than 24 h)", ""]
    lines += [fmt(r) for r in [r for r in best if r["age_h"] >= 24][-5:]] + [""]
    new_era = [r for r in rows if r["picture"] == "lettering cards"]
    if new_era:
        lines += ["## Lettering cards so far (the Nov 23 style), fastest first", ""]
        lines += [fmt(r) + f" · 3 h: {r['v3'] if r['v3'] is not None else '-'}"
                  for r in sorted(new_era, key=lambda r: -r["views_per_hour"])] + [""]
    lines += ["## Auto advice", ""] + ([f"- {a}" for a in advice] or ["- Not enough Shorts per group yet."])
    lines += ["- Ignored (we don't make these anymore): " + "; ".join(sorted(set(RETIRED.values()))),
              "- Launch week (before Nov 22) lifted every Short: compare formats within \"after launch\" when n allows.", ""]
    (LEARN / "scorecard.md").write_text("\n".join(lines))
    print("Scorecard: content/learn/scorecard.md" + ("".join(f"\n  {a}" for a in advice)))


if __name__ == "__main__":
    import sys
    # Dec 23 (lesson L-topicscan-help-scans): --help or an unknown option prints the usage and changes nothing
    if any(a.startswith("-") for a in sys.argv[1:]):
        print(__doc__)
        raise SystemExit(0 if any(a in ("-h", "--help") for a in sys.argv[1:]) else 2)
    build()
