"""Weekly growth targets set from actual performance (owner Dec 8, "Growth-phase strategy accepted" #6: "establish
measurable weekly growth targets based on actual performance"; decision growth-allocation-dec8).

    python -m studio.targets                    # this week's targets, progress so far, last week's result
    python -m studio.targets fetch              # refresh the YouTube daily store (Analytics) + Instagram follower count
    python -m studio.targets set [--week D]     # store targets for the week starting Monday D (default: this week)
    python -m studio.targets review [--week D]  # score a finished week (default: last week): HIT / MISS / PENDING / ...
    --json on any of them

Rules (each one is tested in tests/test_targets.py):
- Weeks run Monday-Sunday. Website lines use complete ET days (Cloudflare store, studio.webstats); YouTube lines use
  YouTube Analytics' own days, which arrive 2-3 days late, so a YouTube line stays PENDING until all 7 days are in.
- A baseline is the latest COMPLETE 7 days a source has, stated with its dates. A partial week is never scaled up.
- Target = ceil(baseline x (1 + rate)) and at least baseline + min_step (config/channel.json weekly_targets). Quality
  lines are floors: the week's new Shorts should at least match the channel's own median at the same age.
- Missing data stays missing: no target is set on it (NO BASELINE) and it is never scored as zero (UNAVAILABLE).
- Money lines come only from imported network reports (studio.revenue ledger), never from clicks or traffic.
- A target is never chased by loosening a gate, spending money, or posting beyond the slots (decisions
  growth-allocation-dec8, publish-through-gate, vice-replay-zero-spend).
"""
import argparse
import datetime as dt
import json
import math
import statistics
import sys
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parent.parent
LEARN = ROOT / "content" / "learn"
STORE = LEARN / "weekly-targets.json"
ET = ZoneInfo("America/New_York")
MAP_PATHS = ("/guides/gta-6-map-leonida-places/", "/es/guias/mapa-gta-6/", "/map/", "/mapa/")
SEARCH_HOSTS = ("google.", "bing.com", "duckduckgo.com", "yandex.", "yahoo.", "ecosia.org", "search.brave.com",
                "baidu.com", "naver.com", "startpage.com")
NOT_EXTERNAL = ("Direct / none", "Internal")

# key: (area, kind, label, source)
METRICS = {
    "yt_en_views": ("acquisition", "flow", "English YouTube views", "YouTube Analytics"),
    "yt_en_search_views": ("acquisition", "flow", "English views from YouTube search", "YouTube Analytics (YT_SEARCH)"),
    "yt_en_subs_net": ("acquisition", "flow", "English net subscribers", "YouTube Analytics"),
    "yt_es_views": ("acquisition", "flow", "Spanish YouTube views", "YouTube Analytics"),
    "yt_es_search_views": ("acquisition", "flow", "Spanish views from YouTube search", "YouTube Analytics (YT_SEARCH)"),
    "yt_es_subs_net": ("acquisition", "flow", "Spanish net subscribers", "YouTube Analytics"),
    "ig_followers": ("acquisition", "level", "Instagram followers (end of week)", "Instagram Graph API followers_count"),
    "yt_en_cohort_72h": ("quality", "floor", "Median views at 72 h, the week's English Shorts", "growth audit snapshots"),
    "yt_en_cohort_pct": ("quality", "floor", "Median % viewed, the week's English Shorts", "YouTube Analytics per video"),
    "yt_es_cohort_72h": ("quality", "floor", "Median views at 72 h, the week's Spanish Shorts", "growth audit snapshots"),
    "yt_es_cohort_pct": ("quality", "floor", "Median % viewed, the week's Spanish Shorts", "YouTube Analytics per video"),
    "web_external": ("website", "flow", "Website arrivals from outside sites (search, social, video, links)",
                     "Cloudflare Web Analytics"),
    "web_search": ("website", "flow", "Website arrivals from search engines", "Cloudflare Web Analytics"),
    "web_map": ("website", "flow", "Arrivals that land on the map pages (EN + ES)", "Cloudflare Web Analytics"),
    "web_es": ("website", "flow", "Spanish page views", "Cloudflare Web Analytics"),
    "amz_shipped": ("monetization", "flow", "Amazon items shipped", "imported Associates report (studio.revenue)"),
    "amz_earnings": ("monetization", "flow", "Amazon earnings, USD", "imported Associates report (studio.revenue)"),
    "longform": ("long_form", "milestone", "This week's long guide (config targets.longform_slug) rendered and QA-passed",
                 "output/<slug>/ or the gate's QA record"),
    "site_ok": ("infrastructure", "guard", "Website stayed up (no failed uptime run, no site-down issue)",
                "GitHub Actions site monitor"),
}
DEFAULT_CFG = {"rates": {}, "min_step": {}, "longform_slug": "gta6-shops-guide"}


def cfg(root=ROOT):
    try:
        c = json.loads((root / "config" / "channel.json").read_text()).get("weekly_targets") or {}
    except (OSError, ValueError):
        c = {}
    try:
        alloc = json.loads((root / "config" / "channel.json").read_text()).get("effort_allocation") or {}
    except (OSError, ValueError):
        alloc = {}
    return {**DEFAULT_CFG, **c, "allocation": {k: v for k, v in alloc.items() if not k.startswith("_")}}


def load(path=STORE):
    try:
        return json.loads(Path(path).read_text())
    except (OSError, ValueError):
        return {"weeks": {}, "youtube": {}, "ig_followers": []}


def save(store, path=STORE):
    Path(path).write_text(json.dumps(store, indent=1, ensure_ascii=False) + "\n")


def monday(d):
    return d - dt.timedelta(days=d.weekday())


def today_et(now=None):
    return (now or dt.datetime.now(dt.timezone.utc)).astimezone(ET).date()


def _d(s):
    return dt.date.fromisoformat(s) if isinstance(s, str) else s


def is_search(host):
    h = (host or "").lower()
    return any(k in h for k in SEARCH_HOSTS)


def target_for(kind, baseline, rate=0.0, min_step=0):
    """ceil(baseline x (1 + rate)), at least baseline + min_step; floors/milestones/guards keep their bar as is."""
    if baseline is None:
        return None
    if kind in ("floor", "milestone", "guard"):
        return baseline
    return max(math.ceil(baseline * (1 + rate) - 1e-9), baseline + min_step)


def status(kind, actual, target, complete):
    if target is None:
        return "NO BASELINE"
    if actual is None:
        return "PENDING" if not complete else "UNAVAILABLE"
    if not complete:
        return "PENDING"
    return "HIT" if actual >= target else "MISS"


# ---- measurements: each returns {"value", "complete", "window", "note"} -------------------------------------------
def _m(value, complete, first, last, note=""):
    return {"value": value, "complete": complete, "window": f"{first}..{last}", "note": note}


def yt_window(store, lang, field, first, last):
    yt = store.get("youtube", {}).get(lang) or {}
    days = yt.get("days") or {}
    through = yt.get("through")
    if not through:
        return _m(None, False, first, last, "no YouTube Analytics data stored (python -m studio.targets fetch)")
    if _d(through) < first:
        return _m(None, False, first, last, f"Analytics has days through {through} only")
    n = (last - first).days + 1
    vals = [days.get((first + dt.timedelta(days=i)).isoformat(), {}).get(field, 0) for i in range(n)]
    complete = _d(through) >= last
    note = "" if complete else f"Analytics has days through {through} (lags 2-3 days)"
    return _m(sum(vals), complete, first, last, note)


def cohort(audit, lang, field, first, last, now=None):
    from .outcomes import growth_age
    a = (audit or {}).get(lang) or {}
    if not a.get("shorts"):
        return _m(None, False, first, last, "growth audit unavailable")
    age = growth_age(a, now)   # Dec 23 (upgrade scan round 2 DH-4): the audit's age, STALE past outcomes.GROWTH_MAX_AGE_H
    if age["age_h"] is None:   # no readable "at": the Shorts' ages can't be known, so never complete
        return _m(None, False, first, last, age["label"])
    at = dt.datetime.fromisoformat(str(a["at"]).replace("Z", "+00:00"))
    at = at if at.tzinfo else at.replace(tzinfo=dt.timezone.utc)
    rows = [s for s in a["shorts"]
            if first <= dt.datetime.fromisoformat(s["published"]).astimezone(ET).date() <= last]
    vals = [s[field] for s in rows if s.get(field) is not None]
    end = dt.datetime.combine(last + dt.timedelta(days=1), dt.time(0), ET)
    complete = at >= end + dt.timedelta(hours=72) if field == "at_72h" else at >= end + dt.timedelta(hours=48)
    val = round(statistics.median(vals), 1) if vals else None
    note = f"n={len(vals)} of {len(rows)} public Shorts in the audit" + ("; n<5: preliminary" if len(vals) < 5 else "")
    if not complete and age["stale"]:
        # Dec 23 (DH-4): a Dec 9 audit kept every later week PENDING as "too early"; the cause is the old audit
        note += f"; {age['label']}: the week's Shorts can't be scored until it is refreshed"
    elif not complete:
        note += f"; audit at {a['at'][:16]}Z is too early for every Short to reach its age"
    elif age["stale"]:
        note += f"; {age['label']}"
    return _m(val, complete and bool(vals), first, last, note)


def web(wstore, key, first, last):
    from . import webstats
    p = webstats.period(wstore, first, last)
    if not p["days_stored"]:
        return _m(None, False, first, last, "no Cloudflare days stored")
    if key == "web_external":
        v = sum(vis for g, (_pv, vis) in p["ref_groups"].items() if g not in NOT_EXTERNAL)
    elif key == "web_search":
        v = sum(vis for h, (_pv, vis) in p["refs"].items() if is_search(h))
    elif key == "web_map":
        v = sum(p["pages"].get(m, [0, 0])[1] for m in MAP_PATHS)
    else:
        v = p["spanish_page_views"]
    note = "estimates (Cloudflare samples); visits are arrivals, not people"
    if not p["complete"]:   # Dec 23 (upgrade scan round 2 DH-3): name the missing / partial days, not "or"
        note += webstats.window_note(p) or f"; {p['days_stored']}/{p['days']} days stored or a day still partial"
    return _m(v, p["complete"], first, last, note)


def amazon(ledger, field, first, last):
    covers = [i for i in (ledger or {}).get("imports", {}).values()
              if i.get("range") and i.get("kind") in ("earnings", "tracking")
              and _d(i["range"][0]) <= first and _d(i["range"][1]) >= last]
    if not covers:
        return _m(None, True, first, last, "no imported Associates report covers this week (clicks are never revenue)")
    recs = [r for r in ledger["records"].values() if r.get("date") and first <= _d(r["date"]) <= last
            and r["kind"] in ("earnings", "tracking")]
    v = (sum(r["shipped"] - r["returned"] for r in recs) if field == "shipped"
         else round(sum(r["earnings"] for r in recs), 2))
    return _m(v, True, first, last, "imported Associates report")


def ig_level(store, first, last, now=None):
    snaps = sorted(store.get("ig_followers") or [])
    if not snaps:
        return _m(None, False, first, last, "no follower reading stored (python -m studio.targets fetch)")
    end = dt.datetime.combine(last + dt.timedelta(days=1), dt.time(12), ET)
    start = dt.datetime.combine(last, dt.time(0), ET)
    inwin = [(t, n) for t, n in snaps if start <= dt.datetime.fromisoformat(t) <= end]
    if inwin:
        return _m(inwin[-1][1], True, first, last, f"reading {inwin[-1][0][:16]}")
    before = [(t, n) for t, n in snaps if dt.datetime.fromisoformat(t) < start]
    if before:
        return _m(before[-1][1], False, first, last, f"latest reading so far {before[-1][0][:16]}")
    return _m(None, False, first, last, "no reading in or before the week")


def longform(slug, first, last, root=ROOT):
    mp4 = sorted((root / "output" / slug).glob("*.mp4")) if (root / "output" / slug).exists() else []
    main = [f for f in mp4 if "short" not in f.name.lower()]
    if not main:
        # Dec 14: the render may live in another worker's container (or be tidied away after upload); the gate's own
        # record of the main video passing QA is the evidence then (shops guide: QA-passed and published Dec 9)
        try:
            recs = json.loads((root / "content" / "learn" / "approvals.json").read_text())
        except (OSError, ValueError):
            recs = {}
        recs = recs.get("items", recs) if isinstance(recs, dict) else {}
        for key, r in sorted(recs.items()):
            if key.startswith(f"{slug}:main:") and isinstance(r, dict) and any(
                    len(h) > 2 and h[2] == "QA_PASSED" for h in r.get("history", [])):
                return _m(1, True, first, last, f"approvals: {key} QA-passed, now {r.get('state')}"
                          + (f" ({r['video_id']})" if r.get("video_id") else ""))
    return _m(1 if main else 0, today_et() > last or bool(main), first, last,
              f"{main[0].relative_to(root)}" if main else f"no render in output/{slug}/ yet")


def site_guard(store, first, last):
    """No site-down/site-functional issue open during the week and no failed uptime run in it (GitHub Actions monitor,
    read with `fetch`). Without a reading the line stays unavailable, never 'fine'."""
    h = (store or {}).get("site_health")
    if not h:
        return _m(None, False, first, last, "no monitor reading stored (python -m studio.targets fetch)")
    start = dt.datetime.combine(first, dt.time(0), ET)
    end = dt.datetime.combine(last + dt.timedelta(days=1), dt.time(0), ET)
    t = lambda s: dt.datetime.fromisoformat(s.replace("Z", "+00:00"))  # noqa: E731
    bad_issues = [i for i in h.get("issues", []) if i["label"] in ("site-down", "site-functional")
                  and t(i["created"]) < end and (not i.get("closed") or t(i["closed"]) >= start)]
    runs = [r for r in h.get("runs", []) if start <= t(r[0]) < end]
    failed = [r for r in runs if r[1] == "failure"]
    complete = t(h["at"]) >= end
    note = (f"{len(runs)} uptime runs, {len(failed)} failed; {len(bad_issues)} site-down/functional issue(s)"
            + ("" if complete else f"; reading {h['at'][:16]}Z, week not over"))
    if not runs:
        return _m(None, complete, first, last, note + "; no uptime runs recorded for the week")
    return _m(0 if (failed or bad_issues) else 1, complete, first, last, note)


def fetch_site(store, api=None, repo="lifestylerich123p-prog/vice-replay-studio"):
    """Monitor issues (all states) and recent uptime-workflow runs through the GitHub REST API (gh api)."""
    import subprocess
    if api is None:
        def api(path):
            r = subprocess.run(["gh", "api", path], capture_output=True, text=True, timeout=60)
            if r.returncode:
                raise RuntimeError(r.stderr.strip()[:200])
            return json.loads(r.stdout)
    try:
        issues = []
        for label in ("site-down", "site-functional", "site-check"):
            for i in api(f"repos/{repo}/issues?labels={label}&state=all&per_page=50"):
                issues.append({"label": label, "number": i["number"], "created": i["created_at"],
                               "closed": i.get("closed_at")})
        runs = [[r["created_at"], r.get("conclusion")] for r in
                api(f"repos/{repo}/actions/workflows/site-uptime.yml/runs?per_page=100")["workflow_runs"]]
    except Exception as e:  # noqa: BLE001 - GitHub unreachable: keep the old reading, report it
        return f"unavailable ({type(e).__name__}: {str(e)[:80]})"
    old = (store.get("site_health") or {}).get("runs", [])
    seen = {r[0] for r in runs}
    store["site_health"] = {"at": dt.datetime.now(dt.timezone.utc).isoformat(timespec="minutes"), "issues": issues,
                            "runs": sorted(runs + [r for r in old if r[0] not in seen])[-1000:]}
    return f"{len(issues)} monitor issues on record, {len(runs)} recent uptime runs"


def measure(key, first, last, ctx, now=None):
    # Dec 23 (round 2 review, DH-4-b): `now` reaches cohort(), so the audit's STALE label follows the caller's clock
    if key.startswith("yt_") and "cohort" not in key:
        lang = key.split("_")[1]
        field = "search" if "search" in key else ("subs_net" if "subs" in key else "views")
        return yt_window(ctx["store"], lang, field, first, last)
    if "cohort" in key:
        lang = key.split("_")[1]
        return cohort(ctx["audit"], lang, "at_72h" if key.endswith("72h") else "avg_pct", first, last, now=now)
    if key.startswith("web_"):
        return web(ctx["web"], key, first, last)
    if key.startswith("amz_"):
        return amazon(ctx["ledger"], "shipped" if key.endswith("shipped") else "earnings", first, last)
    if key == "ig_followers":
        return ig_level(ctx["store"], first, last)
    if key == "longform":
        return longform(ctx["cfg"]["longform_slug"], first, last, ctx["root"])
    return site_guard(ctx["store"], first, last)


# ---- baselines + targets --------------------------------------------------------------------------------------------
def baseline(key, week, ctx, now=None):
    """The latest complete 7 days before `week` that the metric's source has, or the channel median for floors.
    Dec 23 (round 2 review, DH-4-b): `now` reaches growth_age() / cohort(), so set_targets(week, ctx, now) labels the
    audit's age against the clock it was given, not the wall clock."""
    area, kind, _label, _src = METRICS[key]
    prev = week - dt.timedelta(days=7)
    if key.startswith("yt_") and "cohort" not in key:
        lang = key.split("_")[1]
        through = (ctx["store"].get("youtube", {}).get(lang) or {}).get("through")
        if not through:
            return None, "no Analytics data stored"
        last = min(_d(through), week - dt.timedelta(days=1))
        m = measure(key, last - dt.timedelta(days=6), last, ctx, now=now)
        return (m["value"], m["window"]) if m["complete"] else (None, m["note"])
    if "cohort" in key:
        from .outcomes import growth_age
        lang = key.split("_")[1]
        a = (ctx["audit"] or {}).get(lang) or {}
        med = a.get("medians") or {}
        v = med.get("at_72h" if key.endswith("72h") else "avg_pct")
        # Dec 23 (upgrade scan round 2 DH-4): the baseline names its audit's age and says STALE past 48 h
        return (v, f"channel median of public Shorts ({growth_age(a, now)['label']})") if v is not None else (
            None, "channel median unavailable")
    if kind == "level":
        snaps = sorted(ctx["store"].get("ig_followers") or [])
        return (snaps[-1][1], f"reading {snaps[-1][0][:16]}") if snaps else (None, "no follower reading")
    if kind in ("milestone", "guard"):
        return 1, "must be done / true this week"
    m = measure(key, prev, week - dt.timedelta(days=1), ctx, now=now)
    if key.startswith("amz_") and m["value"] is None:
        return None, m["note"]
    return (m["value"], m["window"]) if m["complete"] else (None, m["note"] or "previous week incomplete")


def context(root=ROOT, store=None):
    from . import revenue, webstats
    try:
        audit = json.loads((root / "content" / "learn" / "growth-audit.json").read_text())
    except (OSError, ValueError):
        audit = None
    return {"root": root, "cfg": cfg(root), "store": store if store is not None else load(),
            "audit": audit, "web": webstats.load(), "ledger": revenue.load()}


def set_targets(week, ctx, now=None):
    c = ctx["cfg"]
    out = {}
    for key, (area, kind, label, src) in METRICS.items():
        if key == "longform" and not c.get("longform_slug"):
            continue
        b, where = baseline(key, week, ctx, now=now)
        rate, step = c["rates"].get(key, 0.10), c["min_step"].get(key, 1)
        out[key] = {"area": area, "kind": kind, "label": label, "source": src, "baseline": b, "baseline_from": where,
                    "rate": rate if kind in ("flow", "level") else None, "target": target_for(kind, b, rate, step)}
    rec = ctx["store"].setdefault("weeks", {}).setdefault(week.isoformat(), {})
    rec.update({"set_at": (now or dt.datetime.now(dt.timezone.utc)).isoformat(timespec="minutes"),
                "week": f"{week}..{week + dt.timedelta(days=6)}", "targets": out,
                "allocation": {k: v for k, v in (c.get("allocation") or {}).items()}})
    return rec


def review(week, ctx, now=None):
    rec = ctx["store"].get("weeks", {}).get(week.isoformat())
    if not rec:
        return None
    last = week + dt.timedelta(days=6)
    res = {}
    for key, t in rec["targets"].items():
        m = measure(key, week, last, ctx, now=now)
        res[key] = {**m, "target": t["target"], "status": status(t["kind"], m["value"], t["target"], m["complete"])}
    rec["result"] = res
    rec["reviewed_at"] = (now or dt.datetime.now(dt.timezone.utc)).isoformat(timespec="minutes")
    rec["by_area"] = by_area(rec)
    rec["allocation_suggestion"] = suggest(rec["by_area"], ctx["cfg"].get("allocation") or {})
    return rec


def by_area(rec):
    out = {}
    for key, r in (rec.get("result") or {}).items():
        a = out.setdefault(rec["targets"][key]["area"], {"HIT": 0, "MISS": 0, "other": 0})
        a[r["status"] if r["status"] in ("HIT", "MISS") else "other"] += 1
    return out


def suggest(areas, alloc):
    """Report-only: move 5 points from the area that hit everything to the scored area that missed most. Needs 2+
    scored lines on both sides; never takes infrastructure below 5."""
    m = {"acquisition": "audience_acquisition", "quality": "content_quality_retention",
         "website": "website_traffic_monetization", "monetization": "website_traffic_monetization",
         "long_form": "long_form", "infrastructure": "infrastructure"}
    scored = {a: v for a, v in areas.items() if v["HIT"] + v["MISS"] >= 2}
    if not scored or not alloc:
        return "no change: fewer than 2 scored lines per area (or no allocation configured)"
    worst = max(scored, key=lambda a: v_miss(scored[a]))
    best = min(scored, key=lambda a: v_miss(scored[a]))
    if v_miss(scored[worst]) <= 0.5 or v_miss(scored[best]) > 0 or m[worst] == m[best]:
        return "no change: no area clearly behind while another is fully on target"
    src = m[best]
    if src == "infrastructure" and alloc.get(src, 0) <= 5:
        return "no change: infrastructure is already at its 5-point floor"
    return (f"move 5 points from {src} ({alloc.get(src)}%) to {m[worst]} ({alloc.get(m[worst])}%): {best} hit every "
            f"scored line, {worst} missed {scored[worst]['MISS']} of {scored[worst]['HIT'] + scored[worst]['MISS']}")


def v_miss(v):
    n = v["HIT"] + v["MISS"]
    return v["MISS"] / n if n else 0


# ---- fetch ------------------------------------------------------------------------------------------------------------
def fetch_youtube(store, days_back=28, report=None, tokens=None):
    """Daily views, YouTube-search views and net subscribers per channel from Analytics, merged into the store."""
    import urllib.error
    if report is None:
        from .retention import report
    if tokens is None:
        from .youtube_upload import channel_ids, token_for
        ids = channel_ids()
        tokens = {lang: token_for(ids[lang], "YT_REFRESH_TOKEN" if lang == "en" else "YT_ES_REFRESH_TOKEN")
                  for lang in ("en", "es") if ids.get(lang)}
    start = (dt.date.today() - dt.timedelta(days=days_back)).isoformat()
    out = {}
    for lang, tok in tokens.items():
        try:
            src = report(tok, metrics="views", dimensions="day,insightTrafficSourceType", startDate=start, sort="day")
            subs = report(tok, metrics="subscribersGained,subscribersLost", dimensions="day", startDate=start, sort="day")
        except urllib.error.HTTPError as e:
            out[lang] = f"Analytics {e.code}"
            continue
        yt = store.setdefault("youtube", {}).setdefault(lang, {"days": {}, "through": None})
        days = {}
        for r in src:
            d = days.setdefault(r["day"], {"views": 0, "search": 0, "subs_net": 0})
            d["views"] += r["views"]
            if r["insightTrafficSourceType"] == "YT_SEARCH":
                d["search"] += r["views"]
        for r in subs:
            days.setdefault(r["day"], {"views": 0, "search": 0, "subs_net": 0})["subs_net"] = \
                r["subscribersGained"] - r["subscribersLost"]
        yt["days"].update(days)
        through = max(days) if days else None
        if through and (not yt.get("through") or through > yt["through"]):
            yt["through"] = through
        yt["fetched_at"] = dt.datetime.now(dt.timezone.utc).isoformat(timespec="minutes")
        out[lang] = f"{len(days)} days through {through}"
    return out


def fetch_ig(store, call=None, uid="17841454790873754"):
    if call is None:
        from .instagram_upload import call
    try:
        r = call("GET", uid, {"fields": "followers_count"})
    except (Exception, SystemExit) as e:  # noqa: BLE001 - token or network: stays unavailable, never zero
        return f"unavailable ({type(e).__name__})"
    n = r.get("followers_count")
    if n is None:
        return "unavailable (no followers_count)"
    store.setdefault("ig_followers", []).append([dt.datetime.now(ET).isoformat(timespec="minutes"), int(n)])
    return f"{n} followers"


# ---- output -----------------------------------------------------------------------------------------------------------
def fmt(v):
    return "n/a" if v is None else (f"{v:g}" if isinstance(v, (int, float)) else str(v))


def lines(rec, title):
    out = [title]
    if not rec:
        return out + ["  no targets stored for this week (python -m studio.targets set)"]
    res = rec.get("result") or {}
    for key, t in rec["targets"].items():
        r = res.get(key)
        bar = ("floor " if t["kind"] == "floor" else "") + fmt(t["target"])
        row = f"  [{t['area']}] {t['label']}: target {bar} (baseline {fmt(t['baseline'])}, {t['baseline_from']})"
        if r:
            row += f" -> actual {fmt(r['value'])} {r['status']}" + (f" ({r['note']})" if r.get("note") else "")
        out.append(row)
    if rec.get("by_area"):
        out.append("  by area: " + "; ".join(f"{a} {v['HIT']} hit / {v['MISS']} miss / {v['other']} other"
                                             for a, v in rec["by_area"].items()))
        out.append("  allocation: " + rec.get("allocation_suggestion", ""))
    return out


def brief_line(store=None, now=None):
    store = store if store is not None else load()
    wk = monday(today_et(now))
    cur = store.get("weeks", {}).get(wk.isoformat())
    prev = store.get("weeks", {}).get((wk - dt.timedelta(days=7)).isoformat())
    s = f"weekly targets: week of {wk:%b %d} " + (f"{sum(t['target'] is not None for t in cur['targets'].values())} set"
                                                  if cur else "NOT SET (python -m studio.targets set)")
    if prev and prev.get("result"):
        c = {}
        for r in prev["result"].values():
            c[r["status"]] = c.get(r["status"], 0) + 1
        s += "; last week " + ", ".join(f"{v} {k}" for k, v in sorted(c.items()))
    return s


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("cmd", nargs="?", default="show", choices=["show", "fetch", "set", "review"])
    ap.add_argument("--week", help="Monday of the week (YYYY-MM-DD)")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args(argv)
    store = load()
    now = dt.datetime.now(dt.timezone.utc)
    this = monday(today_et(now))
    if a.cmd == "fetch":
        print("youtube:", fetch_youtube(store))
        print("instagram:", fetch_ig(store))
        print("site monitor:", fetch_site(store))
        save(store)
        return 0
    ctx = context(store=store)
    if a.cmd == "set":
        wk = monday(_d(a.week)) if a.week else this
        rec = set_targets(wk, ctx, now)
        save(store)
        print(json.dumps(rec, indent=1) if a.json else "\n".join(lines(rec, f"Targets set for the week of {wk}")))
        return 0
    if a.cmd == "review":
        wk = monday(_d(a.week)) if a.week else this - dt.timedelta(days=7)
        rec = review(wk, ctx, now)
        if rec is None:
            print(f"no targets were stored for the week of {wk}; nothing to score")
            return 1
        save(store)
        print(json.dumps(rec, indent=1) if a.json else "\n".join(lines(rec, f"Review: week of {wk}")))
        return 0
    cur = store.get("weeks", {}).get(this.isoformat())
    if cur:
        cur = review(this, ctx, now)   # progress so far (not saved: the week isn't over)
    prev = store.get("weeks", {}).get((this - dt.timedelta(days=7)).isoformat())
    if a.json:
        print(json.dumps({"this": cur, "last": prev}, indent=1))
    else:
        print("\n".join(lines(cur, f"This week ({this}), progress so far") + [""]
                        + lines(prev, f"Last week ({this - dt.timedelta(days=7)})")))
    return 0


if __name__ == "__main__":
    sys.exit(main())
