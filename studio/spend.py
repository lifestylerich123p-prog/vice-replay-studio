"""Use the rest of the day's YouTube quota (owner, Nov 22 night: "every posting credit must be used posting or answering
comments").

    python -m studio.spend           # plan: units left today, which approved Shorts fit, how many comments wait
    python -m studio.spend upload    # MAIN CHAT: upload the approved Shorts due within 48 h, earliest slot first
                                     # (--skip slug:platform, repeatable: held, never evaluated; the backup run's holds)
                                     # (--until <ISO time+offset>: the horizon ends there; the backup run's window)
    python -m studio.spend regen     # optional, idle time: re-render later Shorts whose episode changed (no uploads)
    python -m studio.spend horizon   # the current upload horizon (48 h, or a temporary owner override up to 72 h)

Owner Nov 29 (publishing-worker efficiency): the 3:45 AM upload does the IMMEDIATE obligations only (slots within
HORIZON_H); Shorts booked weeks out are never rendered or evaluated there (their 2-day fact re-check isn't due, so the
gate would hold them anyway). A time budget (--budget-min, default BUDGET_MIN) stops between items, never mid-upload;
the next run resumes, and uploads already done are never repeated (the upload registries + studio.ship /
studio.youtube_es duplicate guards against the live channel). Progress of the day's runs: content/learn/spend-run.json.

Order: (1) approved Shorts from content/learn/approved_queue.json that aren't up yet, uploaded early and scheduled
for their own slots, the daily How-To slot included (owner Dec 23, decision howto-daily-dec23: same horizon, same gate,
which also checks the How-To category there; an EN How-To gets its Instagram Reel at slot + 5 min like any EN Short)
(each upload is checked with `studio.vice publish` first; studio.ship's duplicate guard skips
anything already posted); (2) every unanswered comment on both channels (`studio.replies list` / `list --es`, the
standing auto-reply approval). Subtitle files on Shorts are off (config/channel.json `shorts_subtitles`), so a Short
costs ~1,750 units per channel. Facts are re-checked by the chat right before running `upload`.
"""
import datetime as dt
import json
import subprocess
import sys
import time
from pathlib import Path

from . import quota, safety

ROOT = Path(__file__).resolve().parent.parent
LEARN = ROOT / "content" / "learn"
QUEUE = LEARN / "approved_queue.json"
PER_CHANNEL = 160  # videos.insert is billed to its own uploads bucket (100/day) since 2026; playlist 50 + thumbnail 50 + reads
KEEP = 300          # left for comments posted after Shorts go live
HORIZON_H = 48      # owner Nov 29: the upload run handles slots within the next 48 h only
HORIZON_MAX_H = 72  # an override never reaches past what the gate allows (fact re-check within 2 days of the slot)
BUDGET_MIN = 20     # stop starting new items after this many minutes (the scheduled run's command limit is ~25)
PROGRESS = LEARN / "spend-run.json"


def _registry(name):
    try:
        return {(r.get("slug"), r.get("item")) for r in json.loads((LEARN / name).read_text()).values()}
    except (OSError, ValueError):
        return set()


def winners_rule():
    """config/channel.json `spanish_winners_only` (owner Nov 23): Spanish versions only for English Shorts that did well."""
    try:
        r = json.loads((ROOT / "config" / "channel.json").read_text()).get("spanish_winners_only") or {}
    except (OSError, ValueError):
        return None
    return r if r.get("on") else None


def es_paused_until():
    """config/channel.json `spanish_youtube_paused_until` (owner Nov 26 "DO IT": the Spanish YouTube channel had 37 views
    in 12 videos, so no Spanish YouTube uploads for a week; Spanish goes to TikTok). A date "YYYY-MM-DD" or None."""
    try:
        d = json.loads((ROOT / "config" / "channel.json").read_text()).get("spanish_youtube_paused_until")
    except (OSError, ValueError):
        return None
    return d if d and d > dt.date.today().isoformat() else None


def es_paused(it):
    """True when this item's Spanish slot falls inside the pause (it is not uploaded; studio.doctor lists it)."""
    until = es_paused_until()
    return bool(until and it.get("es") and it["es"][0] < until)


def es_waits(it):
    """True while a Spanish version still has to prove itself on the English channel (winners-only rule)."""
    if it.get("es_only") or not winners_rule():
        return False
    return not str(it.get("es_status", "")).startswith("winner")


def es_threshold(rule, days=7):
    """max(rule min, median views at 24 h of our English Shorts from the last `days` days)."""
    import statistics
    from . import scorecard
    try:
        snap = json.loads((LEARN / "channel.json").read_text())
    except (OSError, ValueError):
        return rule.get("min_views_24h", 150)
    hist, now, v24 = scorecard.load_history(), dt.datetime.now(dt.timezone.utc), []
    for v in snap.get("videos", []):
        pub = scorecard.ts(v["published"])
        if v.get("type") == "Short" and dt.timedelta(hours=24) <= now - pub <= dt.timedelta(days=days):
            x = scorecard.views_at(hist, v["id"], pub)
            if x is not None:
                v24.append(x)
    med = statistics.median(v24) if len(v24) >= 3 else 0
    return max(rule.get("min_views_24h", 150), int(med))


def es_times():
    """The Spanish channel's ROUTINE slots = the gate's `auto_publish_es.slots` (Nov 26: 12:30 PM / 7:00 PM ET test
    slots), so a winner is never booked at a time the gate would hold; never the How-To slot (Dec 23: How-Tos only)."""
    from . import approvals
    cfg = approvals.auto_cfg("youtube-es")
    return tuple(cfg.get("routine_slots") or cfg["slots"])


def slot_label(slot, lang):
    """'2026-12-24 12:00 PM (How-To)' for a booking at the channel's How-To slot, '(without GTA 6)' at the lane slot
    (display only)."""
    from . import approvals
    cfg = approvals.auto_cfg("youtube-es" if lang == "es" else "youtube-en")
    return " ".join(slot) + {"howto": " (How-To)", "lane": " (without GTA 6)", "trial": " (test week)"}.get(approvals.slot_kind(slot[1], cfg), "")


def next_es_slot(after, taken):
    """First free Spanish daytime slot at or after `after` (ET datetime), not in `taken` {(date, time)}; never inside a
    Spanish YouTube pause (`spanish_youtube_paused_until`)."""
    until = es_paused_until()
    if until:
        after = max(after, dt.datetime.strptime(until, "%Y-%m-%d").replace(tzinfo=quota.ET))
    day = after.date()
    for _ in range(14):
        for t in es_times():
            when = dt.datetime.strptime(f"{day} {t}", "%Y-%m-%d %I:%M %p").replace(tzinfo=quota.ET)
            if when >= after and (str(day), t) not in taken:
                return [str(day), t]
        day += dt.timedelta(days=1)
    return None


def es_review(fetch=None, now=None):
    """Winners-only rule: for each queued Short whose Spanish version waits, look at the English Short once it's 24 h
    old. Winner -> book the Spanish version in the next free Spanish slot; below the bar -> skip it (logged in the queue)."""
    rule = winners_rule()
    if not rule:
        return []
    q = json.loads(QUEUE.read_text())
    es_done = _registry("uploads-es.json")
    try:
        reg = json.loads((LEARN / "uploads.json").read_text())
    except (OSError, ValueError):
        reg = {}
    now = now or dt.datetime.now(quota.ET)
    taken = {tuple(i["es"]) for i in q["items"] if i.get("es") and str(i.get("es_status", "")).startswith("winner")}
    taken |= {tuple(i["es"]) for i in q["items"] if i.get("es") and i.get("es_only")}
    notes, bar = [], None
    for it in q["items"]:
        key = (it["slug"], it.get("item", "short"))
        if not it.get("es") or it.get("es_only") or key in es_done or it.get("es_status"):
            continue
        vid = next((v for v, r in reg.items() if (r.get("slug"), r.get("item")) == key), None)
        if not vid:
            continue  # English not up yet
        pub, views = (fetch or _en_stats)(vid)
        if pub is None or now - pub < dt.timedelta(hours=24):
            continue
        bar = bar if bar is not None else es_threshold(rule)
        if views >= bar:
            slot = next_es_slot(max(now, pub + dt.timedelta(hours=24)) + dt.timedelta(hours=1), taken)
            it["es"], it["es_status"] = slot, f"winner: {views} views at {int((now - pub).total_seconds() // 3600)} h (bar {bar})"
            taken.add(tuple(slot))
            notes.append(f"ES winner: {it['slug']} -> {slot[0]} {slot[1]} ({views} views, bar {bar})")
            try:
                segs = json.loads((ROOT / "episodes" / f"{it['slug']}.json").read_text()).get("short") or []
                if segs and not all(x.get("audio_es") for x in segs):
                    notes.append(f"  needs the Viral Adam Spanish voice first: one line per segment (CLAUDE.md), then "
                                 f"python -m studio.make_video episodes/{it['slug']}.json --short --es")
            except (OSError, ValueError):
                pass
        else:
            it["es_status"] = f"skipped: {views} views at {int((now - pub).total_seconds() // 3600)} h (bar {bar})"
            notes.append(f"ES skipped: {it['slug']} ({views} views < {bar})")
    if notes:
        QUEUE.write_text(json.dumps(q, indent=1, ensure_ascii=False))
    return notes


def _en_stats(vid):
    """(publish time ET, views) of an English video (owner token, 1 unit)."""
    from .youtube_upload import req, token
    r = req("GET", f"https://youtube.googleapis.com/youtube/v3/videos?part=status,snippet,statistics&id={vid}", token())
    d = r[1] if isinstance(r, tuple) and isinstance(r[1], dict) else (r[0] if isinstance(r, tuple) else r)
    items = (d or {}).get("items") or []
    if not items or items[0]["status"].get("privacyStatus") != "public":
        return None, 0
    pub = dt.datetime.fromisoformat(items[0]["snippet"]["publishedAt"].replace("Z", "+00:00")).astimezone(quota.ET)
    return pub, int(items[0]["statistics"].get("viewCount", 0))


def pending():
    """Approved queue items with the channels still to upload: [(item, needs_en, needs_es)], earliest slot first."""
    q = json.loads(QUEUE.read_text())["items"]
    en, es = _registry("uploads.json"), _registry("uploads-es.json")
    out = []
    for it in q:
        key = (it["slug"], it.get("item", "short"))
        need_en = bool(it.get("en")) and not it.get("es_only") and key not in en
        need_es = bool(it.get("es")) and key not in es and not es_waits(it) and not es_paused(it)
        if need_en or need_es:
            out.append((it, need_en, need_es))
    # Dec 22 (audit Q5): by the earliest slot among the channels still to upload (a Spanish slot days out was sorted
    # by its English slot that is already up, ahead of Shorts due the same morning)
    first = lambda it, ne, ns: min(dt.datetime.strptime(f"{d} {t}", "%Y-%m-%d %I:%M %p") for d, t in
                                   [x for x, need in ((it.get("en"), ne), (it.get("es"), ns)) if need and x])
    return sorted(out, key=lambda x: first(*x))


def plan(with_rest=False):
    """Approved Shorts that fit today's units (printed); with_rest=True returns (fits, rest, units left)."""
    for n in es_review():
        print(n)
    left = quota.left_today()
    print(f"YouTube units left today: ~{left:,} (resets in {quota.reset_in()})")
    budget = left - KEEP
    fits, todo = [], pending()
    for it, ne, ns in todo:
        cost = PER_CHANNEL * (ne + ns)
        if cost <= budget:
            fits.append((it, ne, ns))
            budget -= cost
    rest = [x for x in todo if x not in fits]
    for it, ne, ns in fits:  # Dec 23: How-To-slot bookings upload like any other (labelled; the gate checks the kind)
        print(f"- FITS: {it['slug']} ({'EN ' + slot_label(it['en'], 'en') if ne else ''}{' + ' if ne and ns else ''}"
              f"{'ES ' + slot_label(it['es'], 'es') if ns else ''})")
    for it, ne, ns in rest:
        print(f"- waits: {it['slug']}")
    print(f"After uploads: ~{max(0, budget):,} units for comment replies (50 each): run python -m studio.replies list "
          f"and list --es, answer every real comment, then post.")
    return (fits, rest, left) if with_rest else fits


def commands(it, ne, ns):
    ep = f"episodes/{it['slug']}.json"
    key = it.get("item", "short")
    cmds = []  # always one command per channel, also when both slots are the same time (Dec 25: the 9:00 PM slot)
    if ne:  # Dec 22 (audit PC-5): --no-es: the Spanish render, checks and upload go through studio.youtube_es and its
        # own gate, so a Spanish-only pre-render problem never stops an English upload (and the rest of the run)
        cmds.append(["python", "-m", "studio.ship", ep, "--upload", key, "--date", it["en"][0], "--at", it["en"][1],
                     "--no-es", "--no-es-upload"])
    if ns:
        cmds.append(["python", "-m", "studio.youtube_es", ep, "--approve", key, "--date", it["es"][0], "--at", it["es"][1]])
    return cmds


def renders_needed(it, ne, ns):
    """Short videos the upload needs that aren't on disk (output/ isn't committed; a fresh container has none).
    Everything to rebuild them is committed: the episode, its cards and any voice files in media/voice/."""
    slug, key = it["slug"], it.get("item", "short")
    out = ROOT / "output" / slug
    if key == "main":  # the weekly hub video (Nov 23)
        return [] if (out / f"{slug}.mp4").exists() else [["python", "-m", "studio.make_video", f"episodes/{slug}.json"]]
    if key != "short":
        return []
    need = []
    src = ROOT / "episodes" / f"{slug}.json"
    from . import renderdeps
    ep = json.loads(src.read_text()) if src.exists() else {}
    # Phase 3 #10: each language's render is checked against its own inputs (studio/renderdeps.py): an English-only
    # edit doesn't re-render the Spanish video, and a title/description change only rewrites the .txt
    for flag, lang, video in ((ne, "en", out / f"{slug}-short.mp4"), (ns, "es", out / f"{slug}-short-es.mp4")):
        if not flag:
            continue
        st = renderdeps.status(video, ep, "short", lang, src if src.exists() else None)
        cmd = ["python", "-m", "studio.make_video", f"episodes/{slug}.json", "--short"] + (["--es"] if lang == "es" else [])
        if renderdeps.needs_render(st):
            need.append(cmd)
        elif st == "stale-package":
            need.append(cmd + ["--meta-only"])
    return need


def _slot(x):
    return dt.datetime.strptime(f"{x[0]} {x[1]}", "%Y-%m-%d %I:%M %p").replace(tzinfo=quota.ET)


def _registered(it, platform):
    """Dec 22 (audit PC-4): the channel's registry has this item (what a finished upload writes; a BLOCKED, held or
    skipped item leaves the upload command with exit 0 and no entry)."""
    name = "uploads-es.json" if platform == "youtube-es" else "uploads.json"
    return (it["slug"], it.get("item", "short")) in _registry(name)


def due(it, ne, ns, now, horizon_h=HORIZON_H, until=None):
    """(needs_en, needs_es) narrowed to the channels whose slot falls within the horizon (past slots count: late).
    `until` (an aware datetime) ends the horizon earlier: Dec 23 (round 2 review, F2-horizon-edge-window), the backup
    run passes the end of the window its machine re-check covered, so a slot just past it is `later`, never uploaded."""
    lim = now + dt.timedelta(hours=horizon_h)
    if until is not None:
        lim = min(lim, until)
    return (bool(ne and it.get("en") and _slot(it["en"]) <= lim), bool(ns and it.get("es") and _slot(it["es"]) <= lim))


def _progress(now):
    """Today's run record (ET day): what each run did, so a run after a timeout reports what it recovered."""
    day = now.strftime("%Y-%m-%d")
    try:
        p = json.loads(PROGRESS.read_text())
    except (OSError, ValueError):
        p = {}
    if p.get("day") != day:
        p = {"day": day, "runs": [], "done": {}}
    return p


def _save_progress(p):
    try:
        PROGRESS.write_text(json.dumps(p, indent=1, ensure_ascii=False) + "\n")
    except OSError:
        pass


def horizon_hours(now=None, cfg=None):
    """Upload horizon in hours: HORIZON_H, or a TEMPORARY owner override from config/channel.json
    `upload_horizon_override` {"hours", "until" (ISO time), "why"} while `now` is before `until` (owner Dec 16: prepare
    in case the weekly Claude usage runs out before Sunday, so Shorts are already scheduled on YouTube). Capped at
    HORIZON_MAX_H; every upload still needs the gate (facts re-checked within 2 days of its slot, QA, duplicates)."""
    now = now or dt.datetime.now(quota.ET)
    if cfg is None:
        try:
            cfg = json.loads((ROOT / "config" / "channel.json").read_text()).get("upload_horizon_override") or {}
        except (OSError, ValueError):
            cfg = {}
    try:
        until = dt.datetime.fromisoformat(cfg["until"])
        hours = int(cfg["hours"])
    except (KeyError, TypeError, ValueError):
        return HORIZON_H
    if until.tzinfo is None:
        until = until.replace(tzinfo=quota.ET)
    if now.tzinfo is None:
        now = now.replace(tzinfo=quota.ET)
    return max(HORIZON_H, min(hours, HORIZON_MAX_H)) if now < until else HORIZON_H


def regen(budget_min=BUDGET_MIN, now=None, run=subprocess.run, clock=time.monotonic, items=None):
    """Re-render Shorts booked AFTER the upload horizon whose episode changed (no evaluation, no upload), within a time
    budget. Optional idle-time job; renders are also redone at the item's own upload run if this never runs."""
    now, t0, done = now or dt.datetime.now(quota.ET), clock(), 0
    for it, ne, ns in (items if items is not None else pending()):
        dne, dns = due(it, ne, ns, now)
        later_en, later_es = ne and not dne, ns and not dns
        if not (later_en or later_es):
            continue
        for cmd in renders_needed(it, later_en, later_es):
            if budget_min and (clock() - t0) / 60 >= budget_min:
                print(f"TIME BUDGET: regen stopped after {done} render(s); the rest wait for the next idle run")
                return done
            print("$", " ".join(cmd), "(later Short: episode changed)")
            run(cmd, cwd=ROOT)
            done += 1
    print(f"regen: {done} later Short(s) re-rendered")
    return done


def reread_pages(it, ne, ns, reread=None, config=None):
    """Dec 22 (audit F3): for a Short about to be uploaded whose slot falls on or after config/channel.json
    `fact_reread_gate_from`, read its quoted pages again now when the gate would find a claim not re-read within 2 days
    (sourcecheck.reread: records only quotes found, never downgrades evidence, never stamps a fact check). The gate
    then decides as always. Returns (found, total) or None when nothing was read."""
    try:
        cfg = config if config is not None else json.loads((ROOT / "config" / "channel.json").read_text())
    except (OSError, ValueError):
        return None
    start = cfg.get("fact_reread_gate_from")
    days = [it[lang][0] for lang, need in (("en", ne), ("es", ns)) if need and it.get(lang)]
    if not start or not days or min(days) < start:
        return None
    from . import sourcecheck
    try:
        ep = json.loads((ROOT / "episodes" / f"{it['slug']}.json").read_text())
        if not sourcecheck.stale_claims(ep, min(days)):
            return None
        found, total = (reread or sourcecheck.reread)(it["slug"])
    except Exception as e:  # a failed read leaves the evidence as it was; the gate holds what isn't fresh
        print(f"! {it['slug']}: quoted pages not read again ({type(e).__name__}); the gate decides")
        return None
    print(f"{it['slug']}: quoted pages read again for the gate: {found}/{total} quotes found")
    return found, total


# Dec 23 (upgrade scan round 2 F2-rule-not-binding-from-dec29): why a --skip item is held (the GitHub backup's run)
SKIP_WHY = ("the backup's machine re-check held it (every quote must be found on the live page, decision "
            "backup-publisher-dec22): never evaluated or uploaded in this run")
LIMIT_WHY = ("the channel has no new uploads left for now (YouTube counts them over about 24 h); the next upload run "
             "tries again by itself")


def upload(horizon_h=None, budget_min=BUDGET_MIN, now=None, run=subprocess.run, clock=time.monotonic, items=None,
           guard=None, reread=None, skip=None, until=None):
    """`skip` = {"slug:platform"} the caller's own check held (studio.fallback run): never rendered, re-read,
    evaluated or uploaded here, only listed as held. `until` (aware datetime, studio.fallback run's --until) ends the
    horizon at the end of the window the caller's own re-check covered; anything later counts as `later`."""
    skip = set(skip or ())
    now, t0 = now or dt.datetime.now(quota.ET), clock()
    if horizon_h is None:
        horizon_h = horizon_hours(now)
        if horizon_h != HORIZON_H:
            print(f"upload horizon {horizon_h} h (temporary owner override in config/channel.json upload_horizon_override)")
    if until is not None and until < now + dt.timedelta(hours=horizon_h):
        # Dec 23 (round 2 review, F2-horizon-edge-window): the backup's step 2 re-checked slots up to `until` only
        print(f"upload horizon ends at {until.astimezone(quota.ET):%a %b %d %I:%M %p} ET (--until: the end of the window "
              "the backup run's machine re-check covered)")
    prog = _progress(now)
    this = {"started": now.strftime("%H:%M ET"), "uploaded": [], "held": [], "later": 0, "stopped_before": None}
    prog["runs"].append(this)
    # Nov 26 (owner APPROVE ALL: numbered map series): number the spots right before uploading, so a Short booked in
    # between renumbers only the ones not uploaded yet; renders_needed() then re-renders those (episode is newer)
    try:
        from . import mapseries
        for m in mapseries.number():
            print(f"map series: {m['slug']} is now spot #{m['n']} (re-rendered before upload)")
    except (OSError, ValueError, KeyError) as e:
        print(f"! map series numbering skipped: {type(e).__name__}")
    # Owner, Nov 26 ("Autonomous publishing authorization update"): a video posts automatically only when every
    # mandatory check passes (studio/approvals.py); anything uncertain is held for review, never posted.
    from . import approvals

    def damaged(e):  # Dec 27 (F4): never render, approve or upload on gate records that can't be read
        print(f"! {e}; stopping, nothing more is uploaded in this run")
        this["failed"] = "approvals.json"
        _save_progress(prog)
        return this
    try:
        approvals._load_store()
    except approvals.Blocked as e:
        return damaged(e)
    ok, why = approvals.tests_ok()
    if not ok:
        print(f"$ python -m studio.approvals tests ({why})")
        passed, tail = approvals.run_tests()
        print(("tests passed: " if passed else "! tests FAILED (nothing posts until they pass): ") + tail)
    held, stopped, full = [], False, set()   # full: channels that reached YouTube's daily limit for new videos in this run

    def waits(it, platform):  # Jan 1, 2027: one full channel never stops the other one
        lang = "es" if platform == "youtube-es" else "en"
        print(f"! hold {it['slug']} {platform} (DAILY LIMIT): {LIMIT_WHY}")
        held.append((dict(it, en=it[lang]), LIMIT_WHY))
        this["held"].append(f"{it['slug']}:{platform}")
        this.setdefault("daily_limit", []).append(f"{it['slug']}:{platform}")   # the backup's alert names the real reason
    if items is None:
        items, waiting, left = plan(with_rest=True)
        for it, ne, ns in waiting:  # Dec 22 (audit PC-8): a due Short the local unit estimate leaves out is reported
            for lang, need, platform in zip(("en", "es"), due(it, ne, ns, now, horizon_h, until),
                                            ("youtube-en", "youtube-es")):
                if need:
                    why = (f"waits for YouTube units (~{left:,} left today by the local estimate, which other runs' "
                           f"calls make a floor; python -m studio.quota)")
                    if f"{it['slug']}:{platform}" in skip:  # Dec 23 (upgrade scan round 2 F2): the real reason
                        why = SKIP_WHY
                    print(f"! hold {it['slug']} {platform} ({'BACKUP RE-CHECK' if why == SKIP_WHY else 'QUOTA'}): {why}")
                    held.append((dict(it, en=it[lang]), why))
                    this["held"].append(f"{it['slug']}:{platform}")
    for it, ne, ns in items:
        ne, ns = due(it, ne, ns, now, horizon_h, until)  # Dec 23 (round 2 review): bounded by --until when given
        if not (ne or ns):
            this["later"] += 1  # booked beyond the horizon: its own run renders/evaluates it (owner Nov 29)
            continue
        # Dec 23 (upgrade scan round 2 F2): a channel the backup's own re-check held is dropped here, before any render,
        # page re-read, booking guard or gate evaluation (the per-claim gate rule must never upload what it held)
        for lang, need, platform in (("en", ne, "youtube-en"), ("es", ns, "youtube-es")):
            if need and f"{it['slug']}:{platform}" in skip:
                print(f"! hold {it['slug']} {platform} (BACKUP RE-CHECK): {SKIP_WHY}")
                held.append((dict(it, en=it[lang]), SKIP_WHY))
                this["held"].append(f"{it['slug']}:{platform}")
                if lang == "en":
                    ne = False
                else:
                    ns = False
        if ne and "youtube-en" in full:
            waits(it, "youtube-en")
            ne = False
        if ns and "youtube-es" in full:
            waits(it, "youtube-es")
            ns = False
        if not (ne or ns):
            continue
        if budget_min and (clock() - t0) / 60 >= budget_min:
            print(f"TIME BUDGET ({budget_min} min): stopped before {it['slug']}; run `python -m studio.spend upload` again "
                  f"to resume (uploads already done are never repeated)")
            this["stopped_before"], stopped = it["slug"], True
            break
        for cmd in renders_needed(it, ne, ns):
            print("$", " ".join(cmd), "(video missing or older than its episode: rendering it first)")
            run(cmd, cwd=ROOT)
        reread_pages(it, ne, ns, reread)
        # each channel is checked on its own (English: 8 AM / 6 PM map plan; Spanish: its own identity, owner Nov 26)
        for lang, need, platform in (("en", ne, "youtube-en"), ("es", ns, "youtube-es")):
            if not need:
                continue
            clash = guard.check(it, lang) if guard is not None else ""   # owner Dec 20: another container's booking
            if clash:
                print(f"! hold {it['slug']} {platform} (BOOKING CHANGED ON GITHUB): {clash}")
                held.append((dict(it, en=it[lang]), clash))
                this["held"].append(f"{it['slug']}:{platform}")
                if lang == "en":
                    ne = False
                else:
                    ns = False
                continue
            k = approvals.key_of(it["slug"], it.get("item", "short"), platform)
            try:
                last = (approvals._load_store().get(k) or {}).get("state")
            except approvals.Blocked as e:
                return damaged(e)
            if last in ("FAILED", "UPLOADING"):
                # Dec 22 (audit PC-2): only YouTube can say whether the last attempt reached it, and the gate refuses
                # both states, so ask first (this never uploads; the gate and the uploader's checks still follow)
                cmd = ["python", "-m", "studio.approvals", "reconcile", f"episodes/{it['slug']}.json", "--item",
                       it.get("item", "short"), "--platform", platform]
                print("$", " ".join(cmd), f"(the last upload attempt is {last})")
                run(cmd, cwd=ROOT)
                try:
                    rec = approvals._load_store().get(k) or {}
                except approvals.Blocked as e:
                    return damaged(e)
                if rec.get("state") in ("SCHEDULED", "PUBLISHED"):
                    print(f"{it['slug']} {platform}: already on YouTube ({rec.get('video_id')}): recorded, nothing "
                          f"uploaded")
                    this.setdefault("reconciled", []).append(f"{it['slug']}:{platform}")
                    if lang == "en":
                        ne = False
                    else:
                        ns = False
                    continue
            try:
                rec = approvals.evaluate(ROOT / "episodes" / f"{it['slug']}.json", it.get("item", "short"), platform,
                                         tuple(it[lang]))
            except approvals.Blocked as e:
                rec = {"state": "BLOCKED", "blockers": [str(e)]}
            if rec["state"] != "AUTO_APPROVED":
                reasons = "; ".join(rec.get("blockers") or rec.get("reviews") or [])
                print(f"! hold {it['slug']} {platform} ({rec['state']}): {reasons[:300]}")
                held.append((dict(it, en=it[lang]), reasons))
                this["held"].append(f"{it['slug']}:{platform}")
                if lang == "en":
                    ne = False
                else:
                    ns = False
                continue
            print(f"AUTO_APPROVED {it['slug']} {platform} for {slot_label(it[lang], lang)} ET: all publishing conditions "
                  f"passed")
        if not (ne or ns):
            continue
        for cmd in commands(it, ne, ns):
            print("$", " ".join(cmd))
            r = run(cmd, cwd=ROOT)
            one = "youtube-es" if "studio.youtube_es" in cmd else "youtube-en"
            try:
                limit = bool(r.returncode) and approvals.hit_daily_limit(it["slug"], it.get("item", "short"), one)
            except approvals.Blocked as e:
                return damaged(e)
            if limit:
                full.add(one)
                waits(it, one)
                continue
            if r.returncode:
                print(f"! {it['slug']}: upload step failed (exit {r.returncode}); stopping")
                this["failed"] = it["slug"]
                _save_progress(prog)
                return this
            for plat in (["youtube-en"] if "studio.ship" in cmd and "--no-es-upload" in cmd else
                         ["youtube-es"] if "studio.youtube_es" in cmd else
                         ["youtube-en"] + (["youtube-es"] if ns else [])):
                if not _registered(it, plat):  # Dec 22 (audit PC-4): exit 0 doesn't mean it went up
                    why = "the upload command ended without registering it (BLOCKED, HOLD or skip: see its output above)"
                    print(f"! hold {it['slug']} {plat}: {why}")
                    held.append((dict(it, en=it["es" if plat == "youtube-es" else "en"]), why))
                    this["held"].append(f"{it['slug']}:{plat}")
                    continue
                prog["done"][f"{it['slug']}:{plat}"] = "uploaded"
                this["uploaded"].append(f"{it['slug']}:{plat}")
        _save_progress(prog)
    _save_progress(prog)
    if held:
        print(f"\nHELD FOR REVIEW ({len(held)}): " + "; ".join(f"{h['slug']} {' '.join(h['en'])}" for h, _ in held))
    print(f"later Shorts skipped (booked beyond {horizon_h} h{' or past --until' if until is not None else ''}): "
          f"{this['later']}")
    if stopped:
        return this
    # Nov 24: the backup titles (option 2, a "catch" angle on the map Shorts) were never used because nothing ran the
    # swap. Underperformers 24-96 h old get their option-2 title once (owner's standing approval; ~60 units each).
    try:
        if safety.stop_state().get("stopped"):  # Dec 27 (F1): the stop covers title changes too
            print("title swap skipped: the emergency stop is on")
        elif quota.left_today() > 800:   # module-level import: a local "from . import quota" here made quota local to the
            # whole function and crashed upload() at its first line (UnboundLocalError, Nov 30 3:45 AM run)
            print("$ python -m studio.title_swap")
            run(["python", "-m", "studio.title_swap"], cwd=ROOT)
        else:
            print("title swap skipped tonight: under 800 units left")
    except Exception as e:  # noqa: BLE001 - never block the upload run on the swap
        print(f"title swap skipped ({type(e).__name__})")
    print("Done. Schedule each printed COMMENTS TO POST for 10 min after its slot, commit uploads*.json, quota.json.")
    return this


def _budget(argv):
    if "--budget-min" in argv:
        return float(argv[argv.index("--budget-min") + 1])
    return BUDGET_MIN


SKIP_PLATFORMS = ("youtube-en", "youtube-es")


def _skips(argv):
    """Dec 23 (upgrade scan round 2 F2): every `--skip slug:platform` (repeatable; studio.fallback run passes them)."""
    out = set()
    for i, x in enumerate(argv):
        if x == "--skip":
            if i + 1 >= len(argv) or argv[i + 1].startswith("--") or ":" not in argv[i + 1]:
                raise SystemExit("--skip needs slug:platform (e.g. gta6-x:youtube-en)")
            # Dec 23 (round 2 review): a typo or renamed platform would match nothing and silently drop the hold
            slug, _, platform = argv[i + 1].rpartition(":")
            if not slug or platform not in SKIP_PLATFORMS:
                raise SystemExit(f"--skip {argv[i + 1]!r}: needs slug:platform with platform one of "
                                 f"{', '.join(SKIP_PLATFORMS)}")
            out.add(argv[i + 1])
    return out


def _until(argv):
    """Dec 23 (round 2 review, F2-horizon-edge-window): `--until <ISO time with UTC offset>` (studio.fallback run passes
    the end of its machine re-check window). None when absent; malformed, missing its value or without an offset =
    SystemExit (before the lock). Given twice, the earlier time wins (the narrower window)."""
    out = None
    for i, x in enumerate(argv):
        if x == "--until":
            v = argv[i + 1] if i + 1 < len(argv) else ""
            try:
                t = dt.datetime.fromisoformat(v)
            except ValueError:
                raise SystemExit(f"--until needs an ISO time with a UTC offset (e.g. 2026-12-24T05:50:00-05:00), "
                                 f"got {v!r}") from None
            if t.tzinfo is None:
                raise SystemExit(f"--until {v!r}: needs a UTC offset (e.g. -05:00)")
            out = t if out is None else min(out, t)
    return out


if __name__ == "__main__":
    a = sys.argv[1:]
    if {"-h", "--help"} & set(a):  # Dec 29: `upload --help` started a real upload run; asking for help never does anything
        print(__doc__)
        raise SystemExit(0)
    if a[:1] == ["upload"]:
        # owner Dec 20 (lesson L-worker-stale-queue-dec20): never from a checkout behind GitHub main, never two upload
        # runs at once across containers, and a slot re-booked elsewhere during the run is held (studio/publock.py)
        from . import publock
        skips = _skips(a)  # Dec 23 (upgrade scan round 2 F2): parsed before the lock, so a bad flag takes nothing
        until = _until(a)  # Dec 23 (round 2 review, F2-horizon-edge-window): likewise before the lock
        publock.require_fresh("python -m studio.spend upload")
        publock.acquire("spend upload")
        try:
            upload(budget_min=_budget(a), guard=publock.QueueGuard(), skip=skips, until=until)
        finally:
            publock.release()
    elif a[:1] == ["regen"]:
        regen(budget_min=_budget(a))
    elif a[:1] == ["horizon"]:
        h = horizon_hours()
        print(f"upload horizon: {h} h (slots up to {(dt.datetime.now(quota.ET) + dt.timedelta(hours=h)):%a %b %d %I:%M %p} ET)"
              + ("" if h == HORIZON_H else " - temporary override, config/channel.json upload_horizon_override"))
    else:
        plan()
