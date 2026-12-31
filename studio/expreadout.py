"""Experiment readout at matched ages (owner Nov 30: "measure performance at 24 hours, 72 hours and seven days ...
views, viewed versus swiped away, retention, subscribers gained, engagement per thousand views, search traffic and
website referrals. Do not make permanent format decisions based on seven videos alone").

    python -m studio.expreadout                   # every running experiment with slots: variant vs same-day control
    python -m studio.expreadout --exp en-opening-map-first [--json] [--save]

Arms: the Short in the experiment's slot that day (variant) and the Short in the channel's other slot that day
(control), from approved_queue.json + the upload registries. Per video and age (24 h / 72 h / 7 d):
* views: interpolated from our hourly snapshots (content/learn/history.jsonl; None when the age isn't bracketed);
  where the snapshots don't bracket that age (before Dec 7 they were ~1 a day, lesson L-snapshot-gap), from the
  video's YouTube Analytics daily totals (owner Dec 7, pedro-handoff-dec7: "resolve missing matched-age snapshots
  using the existing analytics system"): cumulative views at each Pacific-time day end (Analytics days are PT),
  interpolated inside the day, labelled `views_src`; a day Analytics hasn't finished yet = "pending", never 0;
  Dec 21 (L-snapshot-gap repeat: no snapshots Dec 17-19, Claude usage outage): a view count only grows, so when the
  snapshots on both sides of a longer gap show the same number (or a later one still shows 0), that number is exact
  (`views_src` = SRC_FLAT); an empty cell carries `views_status` ("pending: ..." until Analytics finishes the PT day it
  needs, else "unavailable: ..." with the reason and the snapshot bounds), an Analytics daily total outside those
  bounds is a contradiction, never a number, and one channel without Analytics access no longer stops the other
  channel's readout;
* engaged views, average % viewed, average view duration, subscribers gained, likes+comments+shares per 1,000 views,
  search share: YouTube Analytics over the day window [publish day, publish day + age], only once that window is
  older than Analytics' ~2-day lag ("pending" before that; a 0-9 view video's retention is "unavailable", never 0);
* viewed vs swiped away: NOT in the API ("Studio only": logged from screenshots with /stats when the owner sends one);
* website referrals: counted /v/ link placements for that video (python -m studio.webcampaigns), else "no counted link".
Verdict rules: fewer than 5 per arm = "preliminary"; a format decision needs 10+ per arm across at least two weeks
with the same direction at 72 h and 7 d, and the owner decides anything permanent. --save stores each checkpoint once
under the experiment's "readouts" in content/learn/experiments.json, only from a run that read its Analytics (an
--offline or keyless run only completes the views of stored empty cells); --baseline --save refuses to overwrite
content/learn/pilot-baselines.json when any checkpoint's Analytics couldn't be read.
"""
import argparse
import datetime as dt
import json
import re
import statistics
import sys
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parent.parent
LEARN = ROOT / "content" / "learn"
ET = ZoneInfo("America/New_York")
PT = ZoneInfo("America/Los_Angeles")  # YouTube Analytics day boundaries
SRC_SNAP = "our snapshots"
SRC_DAILY = "YouTube Analytics daily totals (PT days), interpolated within the day"
SRC_FLAT = "our snapshots, same count on both sides of a gap (exact)"
NO_ANALYTICS = "unavailable: our snapshots don't bracket this age and this run has no YouTube Analytics (--offline)"
OFFLINE = "unavailable: this run has no YouTube Analytics (--offline)"
AGES = (24, 72, 168, 672)  # owner Dec 1 (Autopilot #7): 24 h, 72 h, 7 d and 28 d
SLOTS = {"en": ("8:00 AM", "6:00 PM"), "es": ("12:30 PM", "7:00 PM")}
ANALYTICS_LAG_D = 2
PRELIM_N, DECIDE_N = 5, 10


def _load(name):
    p = LEARN / name
    return json.loads(p.read_text()) if p.exists() else {}


def by_day(exp):
    """This tool reads a morning slot against an evening slot of one channel, keyed by date. Dec 31: the test week keeps its
    slots per Short for both languages (lang "en+es ..."; read by studio.trial) and crashed the whole readout."""
    slots = exp.get("experiment_slots") or {}
    return bool(slots) and exp.get("lang", "en") in SLOTS and all(re.fullmatch(r"\d{4}-\d\d-\d\d", str(d)) for d in slots)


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
        if isinstance(vslot, dict):  # Dec 8: a {variant, control, slot} record crashed the 1 PM readout; read its slot
            vslot = vslot.get("slot")
        cslot = next(s for s in SLOTS[lang] if s != vslot)
        for arm, slot in (("variant", vslot), ("control", cslot)):
            slug = by_slot.get((day, slot))
            out.append((day, arm, slot, slug, vid_of.get(slug)))
    return out


def _published(day, slot):
    return dt.datetime.strptime(f"{day} {slot}", "%Y-%m-%d %I:%M %p").replace(tzinfo=ET)


def _slot_key(slot):
    try:
        return dt.datetime.strptime(str(slot).strip(), "%I:%M %p").strftime("%H:%M")
    except ValueError:
        return str(slot)


def applied_change(exp, day, slot, slug=None):
    """The 'applied' note for that day and slot. When several notes share it (an item was re-placed), the note for
    the Short that actually aired wins (Dec 7: es-title-natural's Dec 3 row read the jewelry note for the remote-play
    Short); with none for that Short, the first note for the slot."""
    notes = [a for a in exp.get("applied", []) if a.get("date") == day and _slot_key(a.get("slot")) == _slot_key(slot)]
    for a in notes:
        if slug and a.get("slug") == slug:
            return a.get("change", "")
    return notes[0].get("change", "") if notes else None


def title_style(title):
    """'old' = the pre-Nov 28 Spanish style (CAPS word + emoji + '#GTA6 #Shorts'), 'natural' = the variant style
    (search phrase, one hashtag). '#Shorts' is the marker every old-style title carries and no natural one does."""
    if not title:
        return None
    return "old" if "#shorts" in title.lower() else "natural"


def measure(vid, published, now, tok=None, snaps=None, analytics=None):
    """Metrics per age for one video. `analytics(vid, start, end)` returns a dict or None (injected in tests)."""
    from . import growth
    snaps = growth.snapshots() if snaps is None else snaps
    res = {}
    for h in AGES:
        if now < published + dt.timedelta(hours=h):
            res[h] = {"status": "not reached"}
            continue
        pub_utc = published.astimezone(dt.timezone.utc)
        r = {"views": growth.views_at(snaps, vid, pub_utc, h)}
        if r["views"] is not None:
            r["views_src"] = SRC_SNAP
        else:
            flat, (lo, hi) = views_flat(snaps, vid, pub_utc, h)
            lo, hi = (min(lo, hi), max(lo, hi)) if hi is not None else (lo, None)
            bounds = f" (snapshots bound it to {lo}-{hi})" if hi is not None else f" (snapshots: at least {lo})" if lo else ""
            clash = None
            if flat is not None:
                r.update(views=flat, views_src=SRC_FLAT)
            elif getattr(analytics, "daily", None):
                v = analytics.daily(vid, published, h)
                if v is not None and (v < lo or (hi is not None and v > hi)):
                    # Dec 21 checker: our own snapshots prove the count was inside the bounds (it only grows); a
                    # daily total outside them (e.g. a per-video row Analytics hasn't written yet, read as 0) would
                    # pair one counter against another in the medians, so the cell stays empty and says why
                    clash = f"unavailable: Analytics daily total {v} contradicts our snapshots"
                elif v is not None:
                    r.update(views=v, views_src=SRC_DAILY)
            if r["views"] is None:  # missing is never 0: say whether it will fill and what the snapshots allow
                why = getattr(analytics, "why", None)
                r["views_status"] = (clash or (why(vid, published, h) if why else NO_ANALYTICS if not analytics
                                     else "unavailable: our snapshots don't bracket this age; no Analytics daily totals")) + bounds
        start = published.date()
        end = start + dt.timedelta(days=max(0, h // 24 - 1))
        if (now.date() - end).days < ANALYTICS_LAG_D:
            r["analytics"] = "pending (Analytics lag ~2 days)"
        elif not analytics:  # --offline: say so, so --save never stores a checkpoint without its Analytics fields
            r["analytics"] = OFFLINE
        else:
            a = analytics(vid, start, end) or {}
            if a.get("error"):  # a failed read is unavailable, never "<10 views" or 0
                r["analytics"] = f"unavailable: {a['error']}"
                r["swiped_away"] = "Studio only"
                res[h] = r
                continue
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


def views_flat(snaps, vid, published, hours):
    """Exact views `hours` after `published` across a snapshot gap views_at() won't interpolate (> 36 h). A view count
    only grows (YouTube's rare spam-view removals aside), so when the last snapshot before that moment and the first
    one after it show the same number, the count was that number the whole time; with no snapshot before it, the floor
    is 0 (nothing before publishing), so a later snapshot still at 0 means exactly 0. Returns (views or None,
    (low, high)); high is None with no later snapshot. The bounds go into an empty cell's status, never its number."""
    target = published + dt.timedelta(hours=hours)
    lo, hi = 0, None
    for t, views in snaps:
        if vid not in views:
            continue
        if t <= target:
            lo = views[vid]
        else:
            hi = views[vid]
            break
    return (lo if hi is not None and hi == lo else None), (lo, hi)


def views_from_daily(rows, published, hours, through):
    """Views `hours` after `published` from YouTube Analytics daily rows [{"day": "YYYY-MM-DD", "views": n}] for ONE
    video. Analytics days are Pacific time: the cumulative total is known at each PT day end; between two of those
    moments (<= 24 h apart) it is interpolated, like views_at() does between snapshots. `through` = the last PT day the
    channel's Analytics has finished (a day up to it with no row had 0 views); a target after it returns None."""
    target = published + dt.timedelta(hours=hours)
    by_day = {}
    for r in rows or []:
        try:
            by_day[dt.date.fromisoformat(str(r["day"]))] = int(r.get("views") or 0)
        except (KeyError, ValueError, TypeError):
            return None
    if not through:
        return None
    pts = [(published, 0)]
    d, cum = published.astimezone(PT).date(), 0
    while d <= through:
        cum += by_day.get(d, 0)
        pts.append((dt.datetime.combine(d + dt.timedelta(days=1), dt.time(0), tzinfo=PT), cum))
        if pts[-1][0] >= target:
            break
        d += dt.timedelta(days=1)
    for (t0, v0), (t1, v1) in zip(pts, pts[1:]):
        if t0 <= target <= t1:
            return round(v0 + (v1 - v0) * ((target - t0) / (t1 - t0) if t1 > t0 else 0))
    return None


def _no_analytics(reason):
    """Stand-in when a channel's Analytics can't be read this run: every cell says so; nothing is guessed."""
    def fn(vid, start, end):
        return {"error": reason}
    fn.daily = lambda vid, published, hours: None
    fn.why = lambda vid, published, hours: f"unavailable: our snapshots don't bracket this age; {reason}"
    fn.unavailable = reason
    return fn


def _analytics_fn(lang):
    from .retention import report
    from .youtube_upload import channel_ids, token_for
    try:  # each channel with its own key; one missing key no longer ends the other channel's readout (Dec 21)
        tok = token_for(channel_ids()[lang], "YT_REFRESH_TOKEN" if lang == "en" else "YT_ES_REFRESH_TOKEN")
    except (SystemExit, Exception) as e:  # noqa: BLE001 - token_for exits when no key belongs to the channel
        return _no_analytics(f"no YouTube Analytics for the {lang.upper()} channel this run "
                             f"({(str(e) or type(e).__name__)[:90]})")
    cache = {}

    def through():
        """Last PT day with finished channel Analytics: the day before the newest one it returns (one read per run)."""
        if "through" not in cache:
            today = dt.datetime.now(PT).date()
            try:
                rows = report(tok, metrics="views", dimensions="day", sort="day",
                              startDate=(today - dt.timedelta(days=7)).isoformat(), endDate=today.isoformat())
                # the newest day Analytics returns can still be partial (Dec 7: EN Dec 4 = 381 views vs 557-899 on
                # Dec 1-3), so only days before it count as finished
                cache["through"] = (max(dt.date.fromisoformat(r["day"]) for r in rows) - dt.timedelta(days=1)) if rows else None
            except Exception:  # noqa: BLE001 - unknown = no fallback, never a guess
                cache["through"] = None
        return cache["through"]

    def daily(vid, published, hours):
        if vid not in cache:
            start = published.astimezone(PT).date()
            try:
                cache[vid] = report(tok, metrics="views", dimensions="day", sort="day", filters=f"video=={vid}",
                                    startDate=start.isoformat(),
                                    endDate=min(start + dt.timedelta(days=29), dt.datetime.now(PT).date()).isoformat())
            except Exception:  # noqa: BLE001
                cache[vid] = None
        return None if cache[vid] is None else views_from_daily(cache[vid], published, hours, through())

    def why(vid, published, hours):
        """Why daily() had no number for this cell: 'pending' (fills by itself once Analytics finishes the PT day
        the age ends in) or 'unavailable' (a failed read), so an empty cell is never read as missing data or 0."""
        need = (published + dt.timedelta(hours=hours) - dt.timedelta(microseconds=1)).astimezone(PT).date()
        if vid in cache and cache[vid] is None:
            return "unavailable: our snapshots don't bracket this age; the Analytics read for this video failed this run"
        last = through()
        if last is None:
            return "unavailable: our snapshots don't bracket this age; Analytics channel days not readable this run"
        if need > last:
            return f"pending: Analytics has finished PT days through {last}; this age needs PT {need}"
        return "unavailable: our snapshots don't bracket this age; no Analytics daily row for it"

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
    fn.daily = daily
    fn.why = why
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
    if variant.get("applied") is None:  # Dec 7: en-pinned-guide-link counted 3 "valid" pairs it never applied
        return "excluded (no record that the variant was applied)"
    ch = (variant.get("applied") or "").lower()
    if ch.startswith("n/a") or ch.startswith("reverted"):
        return "excluded (" + ch[:40] + ")"
    if exp.get("variable") == "title":  # Dec 7: a control that already aired a natural title isn't a control
        if variant.get("title") and title_style(variant["title"]) != "natural":
            return "excluded (variant aired the old title style)"
        if control.get("title") and title_style(control["title"]) != "old":
            return "excluded (control already aired a natural title)"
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
    """Medians per arm and age + the verdict label. Matched ages (readouts-matched-ages): at each age a day counts only
    when BOTH arms have views at that age (Dec 21: a cell filled for one arm, e.g. from Analytics or an unchanged
    count, must not compare different days); `pairs_<h>h` says how many same-day pairs each median uses."""
    out = {}
    valid = [r for r in rows if r.get("video") and r.get("pair") == "valid"]
    for arm in ("variant", "control"):
        out[arm] = {"n": len([r for r in valid if r["arm"] == arm])}
    for h in AGES:
        days = {}
        for r in valid:
            x = (r.get("ages") or {}).get(h)
            if isinstance(x, dict) and x.get("views") is not None:
                days.setdefault(r.get("date"), {})[r["arm"]] = x["views"]
        both = [d for d in days.values() if "variant" in d and "control" in d]
        for arm in ("variant", "control"):
            xs = [d[arm] for d in both]
            out[arm][f"views_{h}h"] = round(statistics.median(xs), 1) if xs else None
        out[f"pairs_{h}h"] = len(both)
    src = {}
    for r in rows:
        if r.get("pair") == "valid":
            for x in (r.get("ages") or {}).values():
                if isinstance(x, dict) and x.get("views_src"):
                    src[x["views_src"]] = src.get(x["views_src"], 0) + 1
    out["views_sources"] = src  # which view cells came from snapshots vs Analytics daily totals
    n = min(out["variant"]["n"], out["control"]["n"])
    out["verdict"] = ("insufficient (n=%d per arm)" % n if n < PRELIM_N else
                      "preliminary (n=%d per arm; a decision needs %d+ over two weeks)" % (n, DECIDE_N) if n < DECIDE_N else
                      "enough for the owner to decide if 72 h and 7 d agree")
    return out


def readout(exp, now=None, analytics=None, snaps=None):
    now = now or dt.datetime.now(ET)
    rows = []
    reg = _load("uploads.json" if exp.get("lang", "en") == "en" else "uploads-es.json")
    for day, arm, slot, slug, vid in arms(exp):
        r = {"date": day, "arm": arm, "slot": slot, "slug": slug, "video": vid,
             "title": (reg.get(vid) or {}).get("title") if vid else None,
             "applied": applied_change(exp, day, slot, slug) if arm == "variant" else None}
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


def save_readouts(exp, out, now=None):
    """Store each checkpoint once under exp["readouts"]. A new checkpoint is stored only by a run that read its
    YouTube Analytics (not --offline, not keyless, not a failed read), because a stored record is never completed
    later except for its views. A stored cell whose views were still unknown (None) is completed by any later run
    that measures them (snapshots, an unchanged count or Analytics daily totals: Dec 21 checker, an exact snapshot
    number needs no Analytics); a measured number is never overwritten."""
    now = now or dt.datetime.now(ET)
    stored = {(r["date"], r["arm"], r["age"]): r for r in exp.setdefault("readouts", [])}
    for r in out["rows"]:
        for h, x in (r.get("ages") or {}).items():
            if x.get("status"):  # age not reached
                continue
            no_analytics = str(x.get("analytics", "")).startswith(("pending", "unavailable"))
            old = stored.get((r["date"], r["arm"], h))
            if old is not None:
                if old.get("views") is None and x.get("views") is not None:
                    old.update(views=x["views"], views_src=x.get("views_src"),
                               views_filled_at=now.isoformat(timespec="minutes"))
                    old.pop("views_status", None)
                elif old.get("views") is None and x.get("views_status") and not no_analytics:
                    # still empty: keep today's reason; a run without Analytics only knows about itself, so the
                    # stored reason ("pending: ...") stays
                    old["views_status"] = x["views_status"]
                continue
            if no_analytics:  # not yet, or this run couldn't read Analytics: a run that can stores the full checkpoint
                continue
            rec = {"date": r["date"], "arm": r["arm"], "slug": r["slug"], "video": r["video"], "age": h,
                   **{k: v for k, v in x.items() if k != "swiped_away"}, "read_at": now.isoformat(timespec="minutes")}
            exp["readouts"].append(rec)
            stored[(r["date"], r["arm"], h)] = rec


def render_length(slug, lang):
    """Seconds of our local Short render (0 YouTube quota); None when there's no render."""
    import subprocess
    f = ROOT / "output" / slug / f"{slug}-short{'-es' if lang == 'es' else ''}.mp4"
    if not f.exists():
        return None
    try:
        out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of",
                              "default=nw=1:nk=1", str(f)], capture_output=True, text=True, timeout=30).stdout
        return round(float(out.strip()), 1)
    except (ValueError, OSError, subprocess.SubprocessError):
        return None


def is_location(slug, lang):
    """A numbered map-series Short (`spot` / `spot_es` in the episode) = a location Short."""
    p = ROOT / "episodes" / f"{slug}.json"
    if not p.exists():
        return False
    return json.loads(p.read_text()).get("spot_es" if lang == "es" else "spot") is not None


def comparables(slug, lang, now, n=5, tol=0.25, length=None, reg=None, audit=None, lengths=render_length, loc=is_location,
                min_age_d=1):
    """Owner Dec 7 (pedro-handoff-dec7 #3): the channel's own N most recent public location Shorts (numbered map series)
    of similar length (within +-tol of the pilot's), old enough for the 24 h checkpoint in Analytics. Each language alone;
    the medians report n per age, because the youngest comparables haven't reached 7 d yet (recompute at each checkpoint)."""
    reg = _load("uploads.json" if lang == "en" else "uploads-es.json") if reg is None else reg
    audit = (_load("growth-audit.json").get(lang) or {}) if audit is None else audit
    length = length or lengths(slug, lang)
    pub = {s.get("id"): s for s in audit.get("shorts") or []}

    def length_of(s, a):
        """Local render first; uploads' renders are tidied away, so else YouTube's own numbers: average view duration
        / average % viewed (growth-audit.json, lifetime; +-1 s from the whole-second duration)."""
        ln = lengths(s, lang)
        if ln is None and a.get("avg_sec") and a.get("avg_pct"):
            ln = round(a["avg_sec"] / (a["avg_pct"] / 100), 1)
        return ln
    out = []
    for vid, u in reg.items():
        s, a = u.get("slug"), pub.get(vid)
        if not s or s == slug or u.get("item") != "short" or not a or a.get("visibility") != "public" or not a.get("published"):
            continue
        published = dt.datetime.fromisoformat(a["published"])
        if now - published < dt.timedelta(days=min_age_d + ANALYTICS_LAG_D) or not loc(s, lang):
            continue
        ln = length_of(s, a)
        if length and (ln is None or abs(ln - length) > tol * length):
            continue
        out.append({"slug": s, "video": vid, "title": u.get("title"), "published": published, "length_s": ln})
    out.sort(key=lambda r: r["published"], reverse=True)
    return out[:n], length


def baseline(slug, lang, now=None, analytics=None, snaps=None, n=5, length=None, **kw):
    """Matched-age baseline for a pilot Short: medians of the comparables at 24 h / 72 h / 7 d. Website arrivals are
    not attributable to one Short (Shorts links aren't clickable; /map and /mapa are shared), so they stay a separate
    line (python -m studio.webstats), never a per-Short number."""
    now = now or dt.datetime.now(ET)
    # Dec 23 (round 2 review, DH-4): the comparables are picked from growth-audit.json (which Shorts are public, when
    # they went out), so the baseline names that audit's date and age, STALE past outcomes.GROWTH_MAX_AGE_H: Shorts
    # published after it can't be comparables, and a frozen audit must never pass for the channel's current list
    from .outcomes import growth_age
    if kw.get("audit") is None:
        kw["audit"] = _load("growth-audit.json").get(lang) or {}
    age = growth_age(kw["audit"], now)
    comp, ln = comparables(slug, lang, now, n=n, length=length, **kw)
    rows = []
    for c in comp:
        rows.append(dict(c, published=c["published"].isoformat(),
                         ages=measure(c["video"], c["published"], now, snaps=snaps, analytics=analytics)))
    med = {}
    for h in AGES[:3]:
        for k in ("views", "engaged", "pct_viewed", "subs"):
            xs = [r["ages"][h].get(k) for r in rows if isinstance(r["ages"][h].get(k), (int, float))]
            med[f"{k}_{h}h"] = {"median": round(statistics.median(xs), 1) if xs else None, "n": len(xs)}
    pilot = {"status": "not uploaded yet"}
    reg = _load("uploads.json" if lang == "en" else "uploads-es.json")
    vid = next((v for v, u in reg.items() if u.get("slug") == slug and u.get("item") == "short"), None)
    item = next((q for q in _load("approved_queue.json").get("items", []) if q.get("slug") == slug and q.get("item") == "short"), {})
    if vid and item.get(lang):
        published = _published(*item[lang])
        pilot = {"video": vid, "published": published.isoformat(),
                 "ages": measure(vid, published, now, snaps=snaps, analytics=analytics)}
    return {"slug": slug, "lang": lang, "length_s": ln, "n": len(rows), "computed": now.isoformat(timespec="minutes"),
            "comparables_from": f"growth-audit.json ({age['label']})" + (
                "; Shorts published after it can't be picked until it is refreshed" if age["stale"] else ""),
            "audit_stale": age["stale"], "pilot": pilot, "rows": rows, "medians": med,
            "stayed_to_watch": "Studio only (owner /stats screenshot)",
            "map_arrivals": "not attributable per Short: website arrivals reported separately (studio.webstats)",
            "verdict_rule": f"fewer than {PRELIM_N} comparables = no baseline; one pilot vs a median is a reading, not a result"}


def baseline_gaps(b):
    """Checkpoints (24 h / 72 h / 7 d, comparables + pilot) whose YouTube Analytics couldn't be read this run (--offline,
    no key for the channel, quota, a failed read): '<slug> <h>h: <reason>'. Any = the baseline isn't saved, because
    its engaged / % viewed / subscriber medians would be missing, not measured. Analytics still in its ~2-day lag is
    normal for young comparables and isn't a gap."""
    rows = list(b.get("rows") or [])
    if (b.get("pilot") or {}).get("ages"):
        rows.append(dict(b["pilot"], slug=f"{b.get('slug')} (pilot)"))
    out = []
    for r in rows:
        for h in AGES[:3]:
            x = (r.get("ages") or {}).get(h) or {}
            if str(x.get("analytics", "")).startswith("unavailable"):
                out.append(f"{r.get('slug')} {h}h: {x['analytics']}")
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(prog="python -m studio.expreadout", description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--baseline", metavar="SLUG", help="matched-age baseline of 5 similar-length location Shorts")
    ap.add_argument("--lang", default="en", choices=["en", "es"])
    ap.add_argument("--length", type=float, help="pilot length in seconds (default: its local render)")
    ap.add_argument("--exp")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--save", action="store_true")
    ap.add_argument("--offline", action="store_true", help="skip YouTube Analytics (views from snapshots only)")
    a = ap.parse_args(argv)
    if a.baseline:
        fn = None if a.offline else _analytics_fn(a.lang)
        if getattr(fn, "unavailable", None):
            print(f"(note: {fn.unavailable}; engaged views, % viewed and subscribers are unavailable this run)")
        b = baseline(a.baseline, a.lang, analytics=fn, length=a.length)
        print(f"== baseline for {a.baseline} ({a.lang}, {b['length_s']} s): {b['n']} comparable location Shorts")
        print(f"  comparables picked from {b['comparables_from']}")   # Dec 23 (round 2 review, DH-4): the audit's age
        for r in b["rows"]:
            print(f"  {r['published'][:10]} {r['slug']} ({r['length_s']} s): " + " | ".join(
                f"{h}h " + ("-" if r["ages"][h].get("status") else f"{r['ages'][h].get('views')}v, "
                            f"{r['ages'][h].get('engaged')} engaged, {r['ages'][h].get('pct_viewed')}%")
                for h in AGES[:3]))
        pl = b["pilot"]
        print("  PILOT: " + (pl.get("status") or " | ".join(
            f"{h}h " + ("-" if pl["ages"][h].get("status") else f"{pl['ages'][h].get('views')}v, "
                        f"{pl['ages'][h].get('engaged')} engaged, {pl['ages'][h].get('pct_viewed')}%") for h in AGES[:3])))
        for h in AGES[:3]:
            print(f"  median at {h}h: " + ", ".join(f"{k} {b['medians'][f'{k}_{h}h']['median']} (n={b['medians'][f'{k}_{h}h']['n']})"
                                                 for k in ("views", "engaged", "pct_viewed", "subs")))
        if a.save:
            p = LEARN / "pilot-baselines.json"
            gaps = baseline_gaps(b)
            if gaps:  # Dec 21 checker: unavailable data never overwrites a stored baseline (n=5 engaged/pct/subs)
                print(f"  NOT saved: {len(gaps)} checkpoint(s) without YouTube Analytics this run (first: {gaps[0]}); "
                      f"{p.relative_to(ROOT)} keeps its stored baseline. Re-run online with the "
                      f"{a.lang.upper()} channel's key to save.")
                return 1
            data = json.loads(p.read_text()) if p.exists() else {}
            data.setdefault(a.baseline, {})[a.lang] = b
            p.write_text(json.dumps(data, indent=1, ensure_ascii=False, default=str) + "\n")
            print(f"  saved: {p.relative_to(ROOT)}")
        return 0
    path = LEARN / "experiments.json"
    reg = json.loads(path.read_text())
    exps = [e for e in reg["experiments"] if by_day(e) and (not a.exp or e["id"] == a.exp)]
    outs, fns = [], {}
    for e in exps:
        lang = e.get("lang", "en")
        if not a.offline and lang not in fns:  # one reader (and one cache) per channel, its own key
            fns[lang] = _analytics_fn(lang)
            if getattr(fns[lang], "unavailable", None) and not a.json:
                print(f"(note: {fns[lang].unavailable}; {lang.upper()} view cells come from our snapshots only)")
        outs.append(readout(e, analytics=fns.get(lang)))
    if a.json:
        print(json.dumps(outs, indent=1, default=str, ensure_ascii=False))
    else:
        for o in outs:
            print(f"== {o['id']}: {o['summary']['verdict']}")
            empty = []
            for r in o["rows"]:
                if not r.get("video"):
                    print(f"  {r['date']} {r['arm']:7} {r['slot']:8} {r['slug'] or '(nothing booked)'}: not uploaded")
                    continue
                cells = []
                for h in AGES:
                    x = r["ages"][h]
                    if x.get("views_status"):  # empty cell: say why, never "None" or 0
                        empty.append(f"{r['date']} {r['arm']} {h}h: {x['views_status']}")
                    shown = (f"{x['views']}v" if x.get("views") is not None else
                             "pending" if str(x.get("views_status", "")).startswith("pending") else "n/a")
                    cells.append(f"{h}h " + ("-" if x.get("status") else shown
                                             + (f", {x['pct_viewed']}%" if isinstance(x.get('pct_viewed'), (int, float)) else "")
                                             + (f", +{x['subs']} subs" if x.get('subs') is not None else "")))
                note = (f" [{r['applied'][:40]}]" if r.get("applied") else "") + ("" if r.get("pair") == "valid" else f" <{r.get('pair')}>")
                print(f"  {r['date']} {r['arm']:7} {r['slot']:8} {r['slug']}{note}: " + " | ".join(cells))
            s = o["summary"]
            if s.get("views_sources"):
                print("  view cells by source: " + "; ".join(f"{k}: {v}" for k, v in s["views_sources"].items()))
            for line in empty:
                print(f"  empty view cell {line}")
            print("  medians (same-day pairs with both arms measured): "
                  + "; ".join(f"{arm} n={s[arm]['n']} " + ", ".join(f"{h}h {s[arm][f'views_{h}h']}" for h in AGES)
                              for arm in ("variant", "control"))
                  + "; pairs " + ", ".join(f"{h}h {s[f'pairs_{h}h']}" for h in AGES))
    if a.save:
        if (a.offline or any(getattr(f, "unavailable", None) for f in fns.values())) and not a.json:
            print("(note: checkpoints without YouTube Analytics aren't stored as new readouts; this run only completes "
                  "the view counts of stored empty cells)")
        for o in outs:
            save_readouts(next(x for x in reg["experiments"] if x["id"] == o["id"]), o)
        path.write_text(json.dumps(reg, indent=1, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
