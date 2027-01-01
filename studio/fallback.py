"""Outage dry-run: could a no-Claude publisher keep the slots filled, and for how long? (Dec 21)

docs/OUTAGE-RESILIENCE-2026-12-20.md, "What can be done now without that decision", item 3: "A dry-run of the
deterministic chain (machine re-check + evaluate, no upload) to confirm it would have covered Dec 19 from the reserves
held then." Owner Dec 20 (dec20-ops-directive): "Prioritize deterministic local automation for routine operations."
`dryrun` only reads and reports. `run` (Dec 22, owner "Do what you think best" on the backup publisher, decision
backup-publisher-dec22) is the real thing, started by .github/workflows/publish-fallback.yml only when Claude's 3:45 AM
publish run left no log line today: it uses the YouTube keys from that workflow's protected environment and runs the
same commands as the Claude run (see run() below); it never re-words, edits a claim or lowers a check.

What it simulates, slot by slot (the gate's slots from config/channel.json, both languages: the routine slots + the
daily How-To slot, owner Dec 23 decision howto-daily-dec23), from --start for --days:
  1. a slot already uploaded and scheduled on YouTube = covered (nothing to do);
  2. a booked, not-yet-uploaded Short = the fallback would restore its render, machine re-check its quotes, evaluate and
     upload it (the same commands as the 3:45 AM run); a non-How-To booked at the How-To slot is HELD;
  3. a free slot = the fallback would place the next eligible reserve there (`studio.reserve place`, oldest first; the
     How-To slot only takes a How-To reserve, routine slots take other reserves first);
  4. nothing left = a GAP (the slot stays empty; a slot is never filled with weaker content).
Live mode (default) also runs the gate's checks (studio.approvals.checks, read-only, without the heavy QA pass, which
runs at upload) on every item it would upload, and sorts what they say into steps the fallback performs itself
(machine fact re-check, test run, deterministic render) and HOLDS (anything else: the slot stays empty). --recheck also
reads every quoted source again (no writes to episodes) to see whether the machine re-check would pass today.

    python -m studio.fallback dryrun [--start YYYY-MM-DD] [--days 4] [--recheck] [--json]
    python -m studio.fallback dryrun --rev <commit> --start 2026-12-17 --days 3   # replay a past outage from the
                                     # queue, registries and reserve records committed then (counting only, no checks)
    python -m studio.fallback should-run [--force]   # would the fallback run now? (stdlib only; the workflow's first step)
    python -m studio.fallback run [--force] [--budget-min 40]   # the fallback publishing run (GitHub Actions)
    python -m studio.keycheck   # can the backup start? (daily: .github/workflows/backup-keycheck.yml; uploads nothing)
"""
import argparse
import datetime as dt
import json
import re
import subprocess
import sys
import time
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parent.parent
ET = ZoneInfo("America/New_York")
PLATFORM = {"en": "youtube-en", "es": "youtube-es"}
FILES = {"queue": "content/learn/approved_queue.json", "reserves": "content/learn/reserves.json",
         "en": "content/learn/uploads.json", "es": "content/learn/uploads-es.json",
         "channel": "config/channel.json"}
DEFAULT_SLOTS = {"en": ["8:00 AM", "6:00 PM"], "es": ["12:30 PM", "7:00 PM"]}

# What the gate says that the fallback run fixes by itself (same commands as today's runs, never a looser rule)
STEPS = ((re.compile(r"^facts (not re-checked|last re-checked)"), "machine fact re-check (studio.sourcecheck episode --refresh --apply)"),
         (re.compile(r"test (suite|run)"), "test run (python -m studio.approvals tests)"),
         (re.compile(r"^no rendered video|artifact missing: run restore"), "deterministic render (studio.reserve restore / studio.make_video)"),
         (re.compile(r": what it's made of changed since it was rendered|--meta-only"), "deterministic re-render"))


def _read(name, rev=None, root=ROOT):
    """A state file now, or as committed at `rev` (git show). Missing = empty."""
    rel = FILES.get(name, name)
    try:
        if rev:
            txt = subprocess.run(["git", "-C", str(root), "show", f"{rev}:{rel}"], capture_output=True, text=True,
                                 check=True).stdout
        else:
            txt = (root / rel).read_text()
        return json.loads(txt)
    except (OSError, ValueError, subprocess.CalledProcessError):
        return {}


def slot_dt(day, time_s):
    return dt.datetime.strptime(f"{day} {time_s}", "%Y-%m-%d %I:%M %p").replace(tzinfo=ET)


def slots(start, days, times):
    """[(date, time)] for each day from `start` (a date) and each slot time, in time order."""
    out = []
    for i in range(days):
        d = (start + dt.timedelta(days=i)).isoformat()
        out += sorted(((d, t) for t in times), key=lambda x: slot_dt(*x))
    return out


def _routine_times(channel):
    auto = {"en": channel.get("auto_publish") or {}, "es": channel.get("auto_publish_es") or {}}
    return {lang: list(dict.fromkeys(str(t) for t in (auto[lang].get("slots") or DEFAULT_SLOTS[lang])))
            for lang in ("en", "es")}


def howto_times(channel):
    """{lang: [How-To slot times]} (owner Dec 23, decision howto-daily-dec23): from the config's `howto_slots` only
    (studio/howto.py; never hard-coded), whether the routine slots come from the config or DEFAULT_SLOTS. A time that is
    also a routine slot stays routine."""
    from . import howto
    routine = _routine_times(channel)
    return {lang: [t for t in dict.fromkeys(howto.howto_slots(lang, channel)) if t not in routine[lang]]
            for lang in ("en", "es")}


def slot_times(channel):
    """{lang: [every gate slot time]}: the routine slots (config, else DEFAULT_SLOTS) + the How-To slot(s) (config)."""
    routine, ht = _routine_times(channel), howto_times(channel)
    return {lang: routine[lang] + ht[lang] for lang in ("en", "es")}


def lane_times(channel):
    """{lang: [daily slot of the videos without GTA 6]} (owner Dec 24, decision brand-lanes-dec24): from the config's
    `lane_slots`. Kept apart from slot_times(): an empty one is never a GTA 6 gap and is never filled from the reserves.
    Dec 29 (decision test-week-dec29): + the test week's times while it lasts, so a booked test Short gets its fact
    re-check here too."""
    from . import lanes, trial
    st = slot_times(channel)
    return {lang: [t for t in dict.fromkeys([*lanes.lane_slots(lang, channel), *trial.slots(lang, channel)])
                   if t not in st[lang]] for lang in ("en", "es")}


def howto_pred(channel, root=None):
    """slug -> True when its episode is a How-To (category), read from `root`/episodes with `channel`'s How-To block."""
    from . import howto
    eps = Path(root or ROOT) / "episodes"
    return lambda slug: howto.is_howto_slug(slug, channel, eps)


def booked(queue, lang):
    """{(date, time): item} from approved_queue.json (paused items are not booked)."""
    out = {}
    for it in queue.get("items") or []:
        s = it.get(lang)
        if s and not (lang == "en" and it.get("es_only")):
            out.setdefault((s[0], s[1]), it)
    return out


def uploaded(registry):
    return {(r.get("slug"), r.get("item", "short")) for r in (registry or {}).values()}


def reserve_pool(reserves, registry, lang, eligible=None):
    """Unplaced reserves for `lang`, oldest registration first. `eligible` (a set of slugs from studio.reserve's full
    check) narrows it in live mode; a replay counts every unplaced, not-uploaded record."""
    up = uploaded(registry)
    rows = []
    for k, rec in (reserves.get("reserves") or {}).items():
        slug, l = k.rsplit(":", 1)
        if l != lang or rec.get("placed") or (slug, "short") in up:
            continue
        if eligible is not None and slug not in eligible:
            continue
        rows.append((rec.get("registered") or "", slug))
    return [s for _, s in sorted(rows)]


def timeline(queue, registries, reserves, start, days, now, times, eligible=None, howto_times=None, is_howto=None,
             lane_times=None, slot_tests=None):
    """{lang: [row]}; row = {slot, kind (uploaded|booked|reserve|gap|passed), slug[, howto]}. Pure: no files, no
    network (`is_howto` is the caller's predicate). Owner Dec 23 (decision howto-daily-dec23): a slot in `howto_times`
    {lang: [time]} is the How-To slot (row "howto": True): a free one takes only a How-To reserve (`is_howto(slug)`,
    oldest first), else it is a GAP (never weaker content); routine slots take non-How-To reserves first, a How-To
    reserve only when no other is left (it may run at a routine slot). Without howto_times every slot is routine.
    `lane_times` {lang: [time]} (Dec 24) adds the slots of the videos without GTA 6 (row "lane": True): booked ones are
    listed like any other, a free one stays empty (a reserve never fills it).
    `slot_tests` {lang: config slot_test} (Jan 1, for day counts further ahead only): after the test's last day the slot is
    at its old time again and a booking at either time holds it. The backup run itself never passes it."""
    is_howto = is_howto or (lambda slug: False)
    out = {}
    for lang in ("en", "es"):
        book, up = booked(queue, lang), uploaded(registries.get(lang))
        pool = reserve_pool(reserves, registries.get(lang), lang, (eligible or {}).get(lang) if eligible else None)
        booked_slugs = {it["slug"] for it in book.values()}
        pool = [s for s in pool if s not in booked_slugs]
        hset = set((howto_times or {}).get(lang) or ())
        pool_h = [s for s in pool if hset and is_howto(s)] if hset else []
        pool_r = [s for s in pool if s not in pool_h]
        test = (slot_tests or {}).get(lang)
        if test:
            from . import approvals
            book = {(d, approvals.time_on(d, t, test)): it for (d, t), it in book.items()}
        rows = []
        lset = [t for t in (lane_times or {}).get(lang) or () if t not in times[lang]]
        plan = slots(start, days, list(times[lang]) + lset)
        if test:
            plan = sorted(((d, approvals.time_on(d, t, test)) for d, t in plan), key=lambda x: slot_dt(*x))
        for s in plan:
            it = book.get(s)
            at_howto, at_lane = s[1] in hset, s[1] in lset
            if slot_dt(*s) <= now:
                kind, slug = "passed", it["slug"] if it else None
            elif it and (it["slug"], it.get("item", "short")) in up:
                kind, slug = "uploaded", it["slug"]
            elif it:
                kind, slug = "booked", it["slug"]
            elif at_lane:
                kind, slug = "gap", None
            elif at_howto and pool_h:
                kind, slug = "reserve", pool_h.pop(0)
            elif not at_howto and (pool_r or pool_h):
                kind, slug = "reserve", (pool_r or pool_h).pop(0)
            else:
                kind, slug = "gap", None
            row = {"slot": list(s), "kind": kind, "slug": slug}
            if at_howto:
                row["howto"] = True
            if at_lane:
                row["lane"] = True
            rows.append(row)
        out[lang] = rows
    return out


# Only when the render is stale anyway: what the re-render rewrites (title/description come from the episode)
RERENDER_FIXES = re.compile(r"^rendered title .* differs from the episode's|^rendered title/description missing")


def classify(blockers, reviews, render_status=None):
    """(steps the fallback performs itself, holds). A hold keeps the slot empty."""
    steps, holds = [], []
    stale = render_status in ("stale-package", "stale-video", "stale-mtime")
    for msg in list(blockers) + list(reviews):
        step = next((name for rx, name in STEPS if rx.search(msg)), None)
        if step is None and stale and RERENDER_FIXES.search(msg):
            step = "deterministic re-render"
        if step:
            if step not in steps:
                steps.append(step)
        else:
            holds.append(msg)
    return steps, holds


def cover(rows, slots_a_day=2):
    """(covered slots before the first gap or hold, days of cover at `slots_a_day`: the callers pass the timeline's
    own number of slot times, 3 a day since the Dec 23 How-To slot). Passed slots are skipped, and so is the slot of
    the videos without GTA 6 (Dec 24): it is no GTA 6 cover and an empty one is no gap."""
    n = 0
    for r in rows:
        if r["kind"] == "passed" or r.get("lane"):
            continue
        if r["kind"] == "gap" or r.get("holds"):
            break
        n += 1
    return n, n / (slots_a_day or 2)


def live_checks(tl, now, recheck=False):
    """Adds the gate's read-only verdict to every row the fallback would upload."""
    from . import approvals
    for lang, rows in tl.items():
        for r in rows:
            if r["kind"] not in ("booked", "reserve"):
                continue
            ep = ROOT / "episodes" / f"{r['slug']}.json"
            if not ep.exists():
                r["steps"], r["holds"] = [], ["episode file missing"]
                continue
            try:
                block, review, info = approvals.checks(ep, "short", PLATFORM[lang], tuple(r["slot"]), now, run_gate=False)
            except Exception as e:  # report, never guess
                block, review, info = [f"check failed: {type(e).__name__}: {e}"], [], {}
            r["steps"], r["holds"] = classify(block, review, info.get("render_status"))
            if recheck:
                from . import sourcecheck
                rows_q = sourcecheck.verify_episode(r["slug"], apply=False)
                missing = [x["url"] for x in rows_q if not x["found"]]
                # Dec 23 (first GitHub rehearsal: 95 of 120 quotes found there, 109 here): say whether a page could not
                # be read (blocked from that network) or was read without the quote (the page changed)
                unreadable = {x["url"]: x.get("status") or "unknown" for x in rows_q
                              if not x["found"] and x.get("status") != "readable"}
                # Dec 23 (upgrade scan round 2 F4): every page's status from this network, with its quotes found, so
                # the rehearsal can report per-host readability (successes too, not only failures)
                read = {}
                for x in rows_q:
                    d = read.setdefault(x["url"], {"status": x.get("status") or "unknown", "quotes": 0, "found": 0})
                    d["quotes"] += 1
                    d["found"] += 1 if x["found"] else 0
                # Dec 23 (upgrade scan round 2 F2): the HOLD only where run() does the machine re-check: always before
                # placing a reserve, for a booked Short only when its 2-day fact re-check is due (else run() leaves it
                # to the gate, so the miss is reported as information)
                due = r["kind"] == "reserve" or STEPS[0][1] in r["steps"]
                r["recheck"] = {"quotes": len(rows_q), "not_found": missing, "unreadable": unreadable, "read": read,
                                "due": due}
                if missing and due:
                    r["holds"].append(f"machine re-check would fail today: {len(missing)} of {len(rows_q)} quotes not "
                                      f"found ({missing[0]})")
    if recheck:
        twin_holds(tl)
    return tl


TWIN_PREFIX = "held with its twin: "


def twin_holds(tl, window_h=None):
    """Dec 23 (round 2 review, F2-dryrun-twin-mismatch): run() holds an episode on BOTH channels when one channel's
    machine re-check fails (shared evidence), so the dry-run holds the other channel's booked row too (when the two
    slots are within the upload horizon of each other), instead of counting it as covered."""
    if window_h is None:
        from .spend import HORIZON_H
        window_h = HORIZON_H
    fails = [(lang, r) for lang, rows in tl.items() for r in rows
             if r["kind"] in ("booked", "reserve") and (r.get("recheck") or {}).get("due")
             and r["recheck"].get("not_found")]
    for lang, r in fails:
        rc = r["recheck"]
        for other, rows in tl.items():
            if other == lang:
                continue
            for t in rows:
                if t["kind"] != "booked" or t["slug"] != r["slug"]:
                    continue
                if abs(slot_dt(*t["slot"]) - slot_dt(*r["slot"])) > dt.timedelta(hours=window_h):
                    continue
                holds = t.setdefault("holds", [])
                if any(h.startswith(("machine re-check would fail today", TWIN_PREFIX)) for h in holds):
                    continue
                holds.append(f"{TWIN_PREFIX}machine re-check would fail today on its {lang.upper()} {r['kind']} row "
                             f"{' '.join(r['slot'])} ({len(rc['not_found'])} of {rc.get('quotes')} quotes not found)")
    return tl


def eligible_reserves():
    """{lang: {slug}}: the same list the reserve check counts (Dec 25: a video without GTA 6 is never on it)."""
    from . import reserve
    return reserve.eligible_slugs(rows=reserve.listing())


def dryrun(start=None, days=4, rev=None, recheck=False, now=None):
    now = now or dt.datetime.now(ET)
    start = start or now.date()
    queue, reserves = _read("queue", rev), _read("reserves", rev)
    regs = {lang: _read(lang, rev) for lang in ("en", "es")}
    channel = _read("channel", rev)
    times, ht, pred = slot_times(channel), howto_times(channel), howto_pred(channel)  # Dec 23: + the How-To slot
    lt = lane_times(channel)  # Dec 24: + the slot of the videos without GTA 6
    if rev:  # a replay counts what was committed then; the gate's checks read today's files, so they don't run
        tl = timeline(queue, regs, reserves, start, days, now, times, None, ht, pred, lt)
    else:
        tl = live_checks(timeline(queue, regs, reserves, start, days, now, times, eligible_reserves(), ht, pred, lt), now,
                         recheck)
    per = {lang: len(times[lang]) or 2 for lang in times}
    return {"at": now.isoformat(timespec="minutes"), "start": start.isoformat(), "days": days, "rev": rev,
            "langs": {lang: {"rows": rows, "covered_slots": cover(rows, per[lang])[0],
                             "days_of_cover": cover(rows, per[lang])[1], "per_day": per[lang]}
                      for lang, rows in tl.items()}}


def report(res):
    head = f"Outage dry-run from {res['start']} for {res['days']} days" + (f" (replay of commit {res['rev']})" if res["rev"] else "")
    lines = [head, "Nothing was uploaded, booked or written; no keys were used."]
    for lang, d in res["langs"].items():
        lines.append(f"\n{lang.upper()}: {d['covered_slots']} slots covered before the first gap/hold "
                     f"(~{round(d['days_of_cover'], 1):g} days at {d.get('per_day', 2)} a day)")
        for r in d["rows"]:
            what = {"uploaded": "already scheduled on YouTube", "booked": "booked: fallback uploads it",
                    "reserve": "free: fallback places reserve", "gap": "GAP: nothing eligible",
                    "passed": "passed"}[r["kind"]]
            if r.get("howto"):  # Dec 23 (howto-daily-dec23): the How-To slot takes How-To Shorts only
                what = "How-To " + ("slot: GAP: no eligible How-To reserve" if r["kind"] == "gap" else what)
            if r.get("lane"):
                what = "extra slot (without GTA 6 / test week): " + ("nothing booked (stays empty)" if r["kind"] == "gap" else what)
            line = f"  {r['slot'][0]} {r['slot'][1]:>8}  {what}" + (f"  {r['slug']}" if r["slug"] else "")
            if r.get("holds"):
                line += "\n      HOLD: " + "\n      HOLD: ".join(h[:150] for h in r["holds"])
            elif r.get("steps"):
                line += "\n      steps: " + "; ".join(r["steps"])
            rc = r.get("recheck") or {}
            twin = any(h.startswith(TWIN_PREFIX) for h in r.get("holds") or [])  # Dec 23 (round 2 review): held anyway
            if rc.get("not_found") and not rc.get("due") and not twin:  # Dec 23 (round 2 F2): reported, not a hold
                line += (f"\n      info: {len(rc['not_found'])} of {rc.get('quotes')} quotes not found today; no "
                         "machine re-check is due for it, so the gate decides")
            lines.append(line)
    return "\n".join(lines)


# ---------------------------------------------------------------- Dec 22: the real fallback run (no AI)
# Owner Dec 22, asked "Which backup publisher should run if Claude is down: GitHub Actions or your Mac?": "Do what you
# think best" -> option A of docs/OUTAGE-RESILIENCE-2026-12-20.md (decision backup-publisher-dec22). It runs from
# .github/workflows/publish-fallback.yml ONLY when Claude's 3:45 AM publish run left no log line today, with the same
# commands, the same gate, the same publish lock and the same duplicate guard. It never re-words, never edits a claim,
# never lowers a check: anything the machine can't re-verify is HELD and the slot stays empty.
ALERTS = ROOT / "content" / "learn" / "ops-alerts.jsonl"
FALLBACK_BY = "github-actions-fallback"
FALLBACK_JOB = "publish-run-fallback"  # NOT "publish-run": the ops heartbeat keeps reporting Claude's missing run
FACT_STEP = STEPS[0][0]


def _alerts_text(root=ROOT, path=None, fetch=True):
    """ops-alerts.jsonl as GitHub main has it NOW (a line Claude pushed after our checkout counts), else the local copy.
    `path` (tests) reads that file instead."""
    if path is not None:
        try:
            return Path(path).read_text()
        except OSError:
            return ""
    if fetch and subprocess.run(["git", "-C", str(root), "fetch", "-q", "origin", "main"], capture_output=True,
                                text=True).returncode == 0:
        r = subprocess.run(["git", "-C", str(root), "show", "origin/main:content/learn/ops-alerts.jsonl"],
                           capture_output=True, text=True)
        if r.returncode == 0:
            return r.stdout
    try:
        return ALERTS.read_text()
    except OSError:
        return ""


def claude_ran(day, path=None, text=None):
    """The newest log line of Claude's publish run on `day` (ET date), or None. The fallback's own lines don't count."""
    if text is None:
        text = _alerts_text(path=path or ALERTS)
    for ln in reversed(text.splitlines()):
        try:
            d = json.loads(ln)
            at = dt.datetime.fromisoformat(str(d.get("at", "")))
        except (ValueError, TypeError, AttributeError):
            continue
        if not isinstance(d, dict) or d.get("job") != "publish-run" or d.get("by") == FALLBACK_BY:
            continue
        at = at if at.tzinfo else at.replace(tzinfo=ET)
        if at.astimezone(ET).date() == day:
            return d
    return None


LOCK_REF = "refs/remotes/origin/claude/publish-lock"
# Dec 23 (upgrade scan CAL-2): Claude's publish run must have logged by this time (ET). The ops heartbeat's own
# deadline (config/operators.json expected_jobs "publish-run") is read first; this is only the fallback for an
# unreadable file. Before it, Claude's 3:45 AM run may still be working, so the fallback never starts then unless forced.
CLAUDE_DEADLINE = "05:30"


def claude_deadline(root=ROOT):
    """(hour, minute) ET by which Claude's publish run logs: config/operators.json, else CLAUDE_DEADLINE."""
    try:
        jobs = json.loads((root / "config" / "operators.json").read_text()).get("expected_jobs") or []
        by = next(j["by"] for j in jobs if isinstance(j, dict) and j.get("job") == "publish-run")
        hh, mm = (int(x) for x in str(by).split(":"))
        if 0 <= hh < 24 and 0 <= mm < 60:
            return hh, mm
    except (OSError, ValueError, AttributeError, KeyError, StopIteration, TypeError):
        pass
    hh, mm = (int(x) for x in CLAUDE_DEADLINE.split(":"))
    return hh, mm


def upload_holds(day, root=ROOT, reader=None):
    """ET times at which an upload run took the publish lock on `day`, or None when the history can't be read.
    Dec 22 review: Claude's run writes its log line only at the END, but `studio.spend upload` pushes its lock hold
    BEFORE the first upload, so this also sees a Claude run that is uploading now, or that uploaded and then died
    (usage limit, lost container) before pushing anything else. read_lock() fetches the branch first."""
    if reader is None:
        r = subprocess.run(["git", "-C", str(root), "log", "-80", "--format=%cI%x09%s", LOCK_REF], capture_output=True,
                           text=True)
        if r.returncode:
            return [] if "unknown revision" in (r.stderr or "") or "bad revision" in (r.stderr or "") else None
        lines = r.stdout.splitlines()
    else:
        lines = reader()
        if lines is None:
            return None
    out = []
    for ln in lines:
        at, _, subject = ln.partition("\t")
        if not subject.startswith("publish lock: hold"):
            continue
        try:
            t = dt.datetime.fromisoformat(at).astimezone(ET)
        except ValueError:
            continue
        if t.date() == day:
            out.append(t.strftime("%H:%M ET"))
    return sorted(out)


def should_run(now=None, force=False, root=ROOT, lock_reader=None, alerts=None, stop=None, holds_reader=None):
    """(run?, why, alarm). alarm=True: skipped because something is wrong (the owner must hear of it; the workflow step
    fails so GitHub emails). Standard library only: the workflow asks this before it installs anything."""
    now = now or dt.datetime.now(ET)
    day = now.astimezone(ET).date()
    from . import safety
    st = stop if stop is not None else safety.stop_state()
    if st.get("stopped"):
        return False, f"emergency stop is on ({st.get('why') or 'no reason given'}): nothing uploaded", False
    if not force:
        # Dec 23 (upgrade scan CAL-2/GHA-2): GitHub starts scheduled runs hours late, so a retry cron (or yesterday's
        # late run, or a manual dispatch) can land between midnight and Claude's deadline, while Claude's own 3:45 AM
        # run may be rendering and hasn't logged or locked yet. Never race it: wait for the deadline (forced = by hand)
        hh, mm = claude_deadline(root)
        local = now.astimezone(ET)
        if (local.hour, local.minute) < (hh, mm):
            return False, (f"{local:%H:%M} ET is before Claude's publish-run deadline ({hh:02d}:{mm:02d} ET): its 3:45 AM "
                           "run may still be working, so the fallback stays out"), False
        line = claude_ran(day, text=_alerts_text(root, alerts))
        if line:
            return False, f"Claude's publish run logged today at {line.get('at')}: nothing to do", False
    from . import publock
    try:
        _, lock = (lock_reader or publock.read_lock)(root)
    except publock.Refused as e:
        return False, f"publish lock unreadable ({e}): not run", True
    held = publock.held_by_other(lock, now.astimezone(dt.timezone.utc))
    if held:
        return False, held + ": an upload run is active, so the fallback stays out", False
    if not force:
        holds = upload_holds(day, root, holds_reader)
        if holds is None:
            return False, "publish lock history unreadable: can't tell whether Claude's run uploaded today; not run", True
        if holds:
            return False, (f"an upload run took the publish lock today at {', '.join(holds)} (Claude's run uploaded; its "
                           "log line may not be pushed yet): not run"), False
    return True, "forced by hand" if force else "Claude's publish run left no log line and took no lock today", False


# Dec 23 (upgrade scan round 2 F7-transient-retry): page reads worth ONE more try after RETRY_S seconds: a timeout
# (curl 28), no answer (0), DNS (6), an empty reply (52), a server error (5xx). Never a block (bot-protected,
# login-required, not-found, 202, 3xx, proxy-refused, empty-page) and never a page read without the quote.
TRANSIENT = re.compile(r"error-(0|6|28|52|5\d\d)")
RETRY_S = 30


def machine_recheck(slug, verify=None, root=ROOT, apply=True, sleep=None):
    """The fallback's fact re-check: every claim needs a quoted source, and every quote must be found on the page read
    just now. (ok, note or reason). Only a full pass writes anything (so a site that blocks GitHub's machines never
    downgrades our evidence), and apply=False writes nothing at all; stricter than the Claude run, never looser.
    When every miss is a transient read error, the whole check runs once more after RETRY_S seconds (as studio.reserve
    place recovers once) and passes only if that second pass finds every quote."""
    if verify is None:
        from . import sourcecheck
        verify = sourcecheck.verify_episode
    try:
        ep = json.loads((root / "episodes" / f"{slug}.json").read_text())
    except (OSError, ValueError):
        return False, "episode file missing or unreadable"
    claims = ep.get("claims") or []
    if not claims:
        return False, "no claims ledger to re-check"
    bare = [i + 1 for i, c in enumerate(claims) if not any(e.get("quote") for e in c.get("evidence") or [])]
    if bare:
        return False, f"{len(bare)} claim(s) have no quoted source a machine can re-check (claim {bare[0]})"
    rows = verify(slug, apply=False, refresh=True)
    missing = [r for r in rows if not r.get("found")]
    if not rows:
        return False, "no quotes to re-check"
    retried = False
    if missing and all(TRANSIENT.fullmatch(str(r.get("status") or "")) for r in missing):
        (sleep or time.sleep)(RETRY_S)  # Dec 23 (upgrade scan round 2 F7): once, only when every miss is transient
        rows, retried = verify(slug, apply=False, refresh=True), True
        missing = [r for r in rows if not r.get("found")]
        if not rows:
            return False, "no quotes to re-check (second read)"
    if missing:
        return False, (f"{len(missing)} of {len(rows)} quotes not found on the live page ({missing[0].get('url')}"
                       f"{f', {RETRY_S} s retry included' if retried else ''}): held for Claude's next run")
    if apply:
        verify(slug, apply=True, refresh=False)  # records the pass (pages already read just now)
    return True, (f"fallback machine re-check ({FALLBACK_BY}, no AI): {len(rows)}/{len(rows)} quotes re-found on pages "
                  f"read just now; every claim has a quoted source")


def _group_run(cmd, cwd=None, capture_output=True, text=True, timeout=None):
    """subprocess.run in its own process group. On timeout: SIGINT to the whole group first (Python runs its `finally`,
    so `studio.spend upload` releases the publish lock), SIGKILL a minute later. Returns rc 124 on timeout."""
    import os
    import signal
    p = subprocess.Popen(cmd, cwd=cwd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
                         start_new_session=True)
    try:
        out, _ = p.communicate(timeout=timeout)
        return subprocess.CompletedProcess(cmd, p.returncode, out or "", "")
    except subprocess.TimeoutExpired:
        for sig, wait in ((signal.SIGINT, 60), (signal.SIGKILL, 10)):
            try:
                os.killpg(p.pid, sig)
            except (ProcessLookupError, PermissionError):
                break
            try:
                out, _ = p.communicate(timeout=wait)
                break
            except subprocess.TimeoutExpired:
                out = ""
        return subprocess.CompletedProcess(cmd, 124, (out or "") + f"\nTIMEOUT after {timeout} s: stopped", "")


def _sh(cmd, runner, log, timeout=None):
    try:
        r = runner([sys.executable, "-m", *cmd], cwd=ROOT, capture_output=True, text=True, timeout=timeout)
        rc, out = r.returncode, ((r.stdout or "") + (r.stderr or "")).strip()
    except subprocess.TimeoutExpired as e:  # a runner that raises instead of returning 124
        rc, out = 124, f"TIMEOUT after {timeout} s: {str(e)[:200]}"
    log.append({"cmd": " ".join(cmd), "rc": rc})
    print(f"$ python -m {' '.join(cmd)}  (exit {rc})\n{out[-2000:]}\n", flush=True)
    return rc, out


def due_rows(now, horizon_h, times=None, eligible=None):
    """Rows of the timeline whose slot is in the future and within the upload horizon."""
    queue, reserves = _read("queue"), _read("reserves")
    regs = {lang: _read(lang) for lang in ("en", "es")}
    channel = _read("channel")
    times = times or slot_times(channel)
    days = int(horizon_h // 24) + 2
    # Dec 23 (howto-daily-dec23): the How-To slot is filled only from How-To reserves (else it stays a GAP)
    tl = timeline(queue, regs, reserves, now.date(), days, now, times, eligible, howto_times(channel),
                  howto_pred(channel), lane_times(channel))
    end = now + dt.timedelta(hours=horizon_h)
    return {lang: [r for r in rows if now < slot_dt(*r["slot"]) <= end] for lang, rows in tl.items()}


def last_spend_run(path=None, day=None):
    """The newest run record studio.spend upload saved today (content/learn/spend-run.json): uploaded, held, failed,
    stopped_before. spend exits 0 even when an upload failed, so the fallback reads this instead of the exit code."""
    try:
        d = json.loads(Path(path or ROOT / "content" / "learn" / "spend-run.json").read_text())
    except (OSError, ValueError):
        return {}
    if not isinstance(d, dict) or (day and d.get("day") != day.isoformat()) or not d.get("runs"):
        return {}
    return d["runs"][-1]


def _keep_reserve_record(slug, lang, before, path=None):
    """A refused placement must not leave the runner's render hash in reserves.json (Spanish Piper renders differ per
    machine): put the record back as it was."""
    path = path or ROOT / FILES["reserves"]
    try:
        d = json.loads(path.read_text())
    except (OSError, ValueError):
        return
    key = f"{slug}:{lang}"
    if before is not None and (d.get("reserves") or {}).get(key) != before:
        d.setdefault("reserves", {})[key] = before
        path.write_text(json.dumps(d, ensure_ascii=False, indent=1) + "\n")


UPLOAD_TIMEOUT_MIN = 50  # < the publish lock's 60-min lease (publock.LEASE_MIN): an upload never outlives its lock


def run(now=None, force=False, budget_min=20, runner=None, recheck=None, stamp=None, checks=None, eligible=None,
        horizon_h=None, place_reserves=True, write_alert=True, tests_ok=None, fresh=None, progress=None, gate=None,
        reserves_path=None):
    """The fallback publishing run. Returns (exit code, summary dict). Exit 1 = something failed or was refused for a
    reason the owner must see (GitHub emails); a HOLD (gate or machine re-check said no) is not a failure."""
    now = now or dt.datetime.now(ET)
    runner = runner or _group_run
    ok, why, alarm = (gate or should_run)(now, force)
    print(("RUN: " if ok else "SKIP: ") + why, flush=True)
    if not ok:
        return (1 if alarm else 0), {"ran": False, "why": why}
    from . import approvals, lanes, publock, spend
    fresh = fresh or (lambda: publock.fresh(ROOT))
    log, held, stamped, placed, failed, notes = [], [], [], [], [], []
    uploaded, up_held, waiting, skip = [], [], [], set()  # skip: Dec 23 (upgrade scan round 2 F2), see step 2
    until_s = None  # Dec 23 (round 2 review, F2-horizon-edge-window): the end of steps 1-2's window, see step 3
    summary = {"ran": True, "why": why}

    def still_ours(step):
        good, msg = fresh()
        if not good:
            notes.append(f"stopped before {step}: {msg}")
        return good

    try:
        horizon_h = horizon_h if horizon_h is not None else spend.horizon_hours(now)
        # Dec 23 (round 2 review, F2-horizon-edge-window): steps 1-2 cover slots up to run start + horizon (due_rows);
        # spend starts later (verify, tests, placements, a first attempt) and would count its own 48 h from then. It
        # gets this end as --until, so a slot past it is `later` there, never uploaded without this run's re-check.
        until_s = ((now if now.tzinfo else now.replace(tzinfo=ET)) + dt.timedelta(hours=horizon_h)).isoformat(
            timespec="seconds")
        # Dec 23 (round 2 review, F2-twin-hold-reason-missing-in-alert): a failed machine re-check (a reserve in step 1
        # or a booked Short in step 2) holds the episode's other channel too (its evidence is shared): skipped in spend
        # and listed as HELD with the reason, so the alert never shows it under the gate's label
        failed_recheck = {}

        def hold_twins(slug, lang, note, rows_by_lang=None):
            failed_recheck.setdefault(slug, note)
            for other, platform in PLATFORM.items():
                if other == lang:
                    continue
                skip.add(f"{slug}:{platform}")
                rows_o = (rows_by_lang if rows_by_lang is not None else due_rows(now, horizon_h)).get(other) or []
                for t in rows_o:
                    if t["kind"] == "booked" and t["slug"] == slug:
                        held.append({"lang": other, "slot": t["slot"], "slug": slug,
                                     "why": "held with its twin: " + note})

        # 0. verified-public check of passed slots (recovery_hold only; never a re-upload)
        if not still_ours("approvals verify --fix"):
            raise StopIteration
        if _sh(["studio.approvals", "verify", "--fix"], runner, log, timeout=900)[0]:
            failed.append("approvals verify --fix")
        # 0b. the gate (and studio.reserve place) need a passing test run on this code within 36 h
        if not (tests_ok or approvals.tests_ok)()[0]:
            if _sh(["studio.approvals", "tests"], runner, log, timeout=3600)[0]:
                failed.append("approvals tests")
        # 1. a free slot inside the horizon takes the next eligible reserve: first the fallback's own strict re-check
        #    (every claim quoted, every quote found now; writes nothing), then all of studio.reserve place's checks
        recheck = recheck or machine_recheck
        if place_reserves:
            if eligible is None:
                eligible = eligible_reserves()
            for lang, rows in due_rows(now, horizon_h, eligible=eligible).items():
                for r in rows:
                    if r["kind"] != "reserve":
                        continue
                    row = {"lang": lang, "slot": r["slot"], "slug": r["slug"]}
                    if r["slug"] in failed_recheck:  # Dec 23 (round 2 review): its twin's re-check failed: not read
                        held.append(row | {"why": "reserve not placed: held with its twin: " + failed_recheck[r["slug"]]})
                        continue
                    good, note = recheck(r["slug"], apply=False)
                    if not good:
                        held.append(row | {"why": "reserve not placed: " + note})
                        hold_twins(r["slug"], lang, note)  # Dec 23 (round 2 review): its booked twin is held too
                        continue
                    before = (_read("reserves").get("reserves") or {}).get(f"{r['slug']}:{lang}")
                    code, out = _sh(["studio.reserve", "place", r["slug"], "--lang", lang, "--slot",
                                     f"{r['slot'][0]} {r['slot'][1]}"], runner, log, timeout=1500)
                    if code == 0:
                        placed.append(row)
                    else:
                        _keep_reserve_record(r["slug"], lang, before, reserves_path)
                        held.append(row | {"why": "reserve place refused: " + (out.strip().splitlines() or ["?"])[-1][:160]})
        # 2. machine fact re-check of every booked Short inside the horizon whose 2-day re-check is due
        checks = checks or (lambda ep, lang, slot: approvals.checks(ep, "short", PLATFORM[lang], tuple(slot), now,
                                                                     run_gate=False))
        stamp = stamp or approvals.stamp_factcheck
        # Dec 23 (upgrade scan round 2 F2-rule-not-binding-from-dec29): what step 2 holds is handed to step 3 as
        # --skip slug:platform, so studio.spend never evaluates or uploads it. Without this, from Dec 29
        # (fact_reread_gate_from) spend's own page re-read + the gate's per-claim rule (2 fresh quotes) could upload a
        # Short this re-check held (backup rule, decision backup-publisher-dec22: every quote found, else HELD).
        # Stricter choice: a failed machine re-check holds the episode on BOTH channels (its evidence is shared).
        booked_due = due_rows(now, horizon_h)
        for lang, rows in booked_due.items():
            for r in rows:
                if r["kind"] != "booked":
                    continue
                if f"{r['slug']}:{PLATFORM[lang]}" in skip:  # Dec 23 (round 2 review): already HELD with its twin
                    continue
                ep = ROOT / "episodes" / f"{r['slug']}.json"
                try:
                    block, review, _ = checks(ep, lang, r["slot"])
                except Exception as e:  # report, never guess
                    held.append({"lang": lang, "slot": r["slot"], "slug": r["slug"], "why": f"check failed: {e}"})
                    skip.add(f"{r['slug']}:{PLATFORM[lang]}")
                    continue
                not_howto = next((m for m in list(block) + list(review) if approvals.HOWTO_ONLY in m or
                                  lanes.LANE_ONLY in m or "goes only in its own" in m), None)
                if not_howto:
                    # Dec 23 (howto-daily-dec23): a non-How-To booked at the How-To slot is held here (never re-checked,
                    # stamped or handed to spend): the gate would hold it too; the slot stays empty
                    held.append({"lang": lang, "slot": r["slot"], "slug": r["slug"], "why": not_howto})
                    skip.add(f"{r['slug']}:{PLATFORM[lang]}")
                    continue
                if not any(FACT_STEP.search(m) for m in list(block) + list(review)):
                    continue
                # (its twin's failed re-check put this channel in `skip` above, so it is never read again)
                good, note = recheck(r["slug"])
                if good:
                    stamp(ep, note)
                    stamped.append(r["slug"])
                else:
                    held.append({"lang": lang, "slot": r["slot"], "slug": r["slug"], "why": note})
                    skip.add(f"{r['slug']}:{PLATFORM[lang]}")
                    hold_twins(r["slug"], lang, note, booked_due)
        # 3. the same upload command as the 3:45 AM run (gate, render, tests, duplicates, lock, stale-checkout refusal);
        #    resumed once when it stopped on its time budget. Its record (not its exit code) says what happened.
        #    Dec 23 (round 2 review, F2-horizon-edge-window): --until bounds spend's horizon by steps 1-2's window
        skip_args = [x for k in sorted(skip) for x in ("--skip", k)]
        for attempt in (1, 2):
            code, out = _sh(["studio.spend", "upload", "--budget-min", str(budget_min), "--until", until_s] + skip_args,
                            runner, log, timeout=UPLOAD_TIMEOUT_MIN * 60)
            rec = last_spend_run(progress, now.astimezone(ET).date())
            uploaded += [u for u in rec.get("uploaded") or [] if u not in uploaded]
            up_held += [h for h in rec.get("held") or [] if h not in up_held]
            waiting += [h for h in rec.get("daily_limit") or [] if h not in waiting]
            if code:
                failed.append(f"spend upload (exit {code})")
            if rec.get("failed"):
                failed.append(f"upload failed: {rec['failed']}")
            if code or rec.get("failed") or not (rec.get("stopped_before") or "TIME BUDGET" in out):
                break
        if rec.get("stopped_before"):
            notes.append(f"time budget: stopped before {rec['stopped_before']} (the next run picks it up)")
        if still_ours("mapseries sync") and _sh(["studio.mapseries", "sync"], runner, log, timeout=600)[0]:
            failed.append("mapseries sync")
    except StopIteration:
        pass
    except Exception as e:  # never die without the log line
        failed.append(f"fallback crashed: {type(e).__name__}: {str(e)[:200]}")
    finally:
        summary.update({"stamped": stamped, "placed": placed, "held": held, "uploaded": uploaded,
                        "upload_held": up_held, "failed_steps": failed, "notes": notes, "skip": sorted(skip),
                        "until": until_s})
        # Dec 23 (round 2 review): spend lists the --skip channels among its held ones; they are already under HELD
        # with this run's reason, so "gate held at upload" names only what the gate itself held
        gate_held = [h for h in up_held if str(h) not in skip and h not in waiting]
        # Jan 1, 2027: a full channel isn't a gate decision; those Shorts go up by themselves in a later run
        limit = "; waiting for YouTube's daily upload limit: " + ", ".join(map(str, waiting)) if waiting else ""
        if write_alert:
            what = (f"Claude's 3:45 AM publish run left no log line and took no publish lock today, so the GitHub "
                    f"Actions fallback ran it ({why}). Uploaded (scheduled, not yet public): {', '.join(uploaded) or 'none'}. "
                    f"Facts machine-re-checked + stamped: {', '.join(stamped) or 'none due'}. Reserves placed: "
                    f"{', '.join(p['slug'] + ' ' + ' '.join(p['slot']) for p in placed) or 'none'}. HELD: "
                    f"{'; '.join(h['slug'] + ' ' + ' '.join(h['slot']) + ': ' + h['why'][:120] for h in held) or 'none'}"
                    f"{'; gate held at upload: ' + ', '.join(map(str, gate_held)) if gate_held else ''}"
                    f"{limit}. "
                    f"Failed: {', '.join(failed) or 'none'}. {' '.join(notes)}").strip()
            line = {"at": now.isoformat(timespec="seconds"), "job": FALLBACK_JOB, "by": FALLBACK_BY, "what": what,
                    "needs_owner": True}
            with open(ALERTS, "a") as f:
                f.write(json.dumps(line, ensure_ascii=False) + "\n")
    return (1 if failed else 0), summary


def main(argv=None):
    ap = argparse.ArgumentParser(prog="python -m studio.fallback", description=__doc__.split("\n")[0])
    ap.add_argument("cmd", choices=["dryrun", "should-run", "run"])
    ap.add_argument("--force", action="store_true", help="run/should-run: even if Claude's publish run logged today")
    ap.add_argument("--budget-min", type=float, default=20, help="run: studio.spend upload time budget")
    ap.add_argument("--github-output", help="should-run: also write run=yes|no to this file (GitHub Actions)")
    ap.add_argument("--start", help="first day (YYYY-MM-DD, ET); default today")
    ap.add_argument("--days", type=int, default=4)
    ap.add_argument("--rev", help="replay from a past commit's queue, registries and reserve records")
    ap.add_argument("--now", help="simulated time the outage starts (ISO, ET if no offset); default now")
    ap.add_argument("--recheck", action="store_true", help="also re-read every quoted source (read-only)")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args(argv)
    now = None
    if a.now:
        now = dt.datetime.fromisoformat(a.now)
        now = now if now.tzinfo else now.replace(tzinfo=ET)
    if a.cmd == "should-run":
        ok, why, alarm = should_run(now, a.force)
        print(("RUN: " if ok else "SKIP: ") + why)
        if a.github_output:
            with open(a.github_output, "a") as f:
                f.write(f"run={'yes' if ok else 'no'}\n")
        return 1 if alarm else 0
    if a.cmd == "run":
        code, summary = run(now, a.force, a.budget_min)
        print(json.dumps(summary, ensure_ascii=False, indent=1))
        return code
    start = dt.date.fromisoformat(a.start) if a.start else None
    res = dryrun(start, a.days, a.rev, a.recheck, now)
    print(json.dumps(res, ensure_ascii=False, indent=1) if a.json else report(res))
    return 0


if __name__ == "__main__":
    sys.exit(main())
