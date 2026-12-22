"""Outage dry-run: could a no-Claude publisher keep the slots filled, and for how long? (Dec 21)

docs/OUTAGE-RESILIENCE-2026-12-20.md, "What can be done now without that decision", item 3: "A dry-run of the
deterministic chain (machine re-check + evaluate, no upload) to confirm it would have covered Dec 19 from the reserves
held then." Owner Dec 20 (dec20-ops-directive): "Prioritize deterministic local automation for routine operations."
`dryrun` only reads and reports. `run` (Dec 22, owner "Do what you think best" on the backup publisher, decision
backup-publisher-dec22) is the real thing, started by .github/workflows/publish-fallback.yml only when Claude's 3:45 AM
publish run left no log line today: it uses the YouTube keys from that workflow's protected environment and runs the
same commands as the Claude run (see run() below); it never re-words, edits a claim or lowers a check.

What it simulates, slot by slot (the gate's slots from config/channel.json, both languages), from --start for --days:
  1. a slot already uploaded and scheduled on YouTube = covered (nothing to do);
  2. a booked, not-yet-uploaded Short = the fallback would restore its render, machine re-check its quotes, evaluate and
     upload it (the same commands as the 3:45 AM run);
  3. a free slot = the fallback would place the next eligible reserve there (`studio.reserve place`, oldest first);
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
"""
import argparse
import datetime as dt
import json
import re
import subprocess
import sys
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


def slot_times(channel):
    auto = {"en": channel.get("auto_publish") or {}, "es": channel.get("auto_publish_es") or {}}
    return {lang: list(auto[lang].get("slots") or DEFAULT_SLOTS[lang]) for lang in ("en", "es")}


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


def timeline(queue, registries, reserves, start, days, now, times, eligible=None):
    """{lang: [row]}; row = {slot, kind (uploaded|booked|reserve|gap|passed), slug}. Pure: no files, no network."""
    out = {}
    for lang in ("en", "es"):
        book, up = booked(queue, lang), uploaded(registries.get(lang))
        pool = reserve_pool(reserves, registries.get(lang), lang, (eligible or {}).get(lang) if eligible else None)
        booked_slugs = {it["slug"] for it in book.values()}
        pool = [s for s in pool if s not in booked_slugs]
        rows = []
        for s in slots(start, days, times[lang]):
            it = book.get(s)
            if slot_dt(*s) <= now:
                kind, slug = "passed", it["slug"] if it else None
            elif it and (it["slug"], it.get("item", "short")) in up:
                kind, slug = "uploaded", it["slug"]
            elif it:
                kind, slug = "booked", it["slug"]
            elif pool:
                kind, slug = "reserve", pool.pop(0)
            else:
                kind, slug = "gap", None
            rows.append({"slot": list(s), "kind": kind, "slug": slug})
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


def cover(rows):
    """(covered slots before the first gap or hold, days of cover). Passed slots are skipped."""
    n = 0
    for r in rows:
        if r["kind"] == "passed":
            continue
        if r["kind"] == "gap" or r.get("holds"):
            break
        n += 1
    return n, n / 2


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
                r["recheck"] = {"quotes": len(rows_q), "not_found": missing}
                if missing:
                    r["holds"].append(f"machine re-check would fail today: {len(missing)} of {len(rows_q)} quotes not "
                                      f"found ({missing[0]})")
    return tl


def eligible_reserves():
    from . import reserve
    out = {"en": set(), "es": set()}
    for k, probs in reserve.listing():
        slug, lang = k.rsplit(":", 1)
        if lang in out and all(p == reserve.RESTORABLE for p in probs):
            out[lang].add(slug)
    return out


def dryrun(start=None, days=4, rev=None, recheck=False, now=None):
    now = now or dt.datetime.now(ET)
    start = start or now.date()
    queue, reserves = _read("queue", rev), _read("reserves", rev)
    regs = {lang: _read(lang, rev) for lang in ("en", "es")}
    times = slot_times(_read("channel", rev))
    if rev:  # a replay counts what was committed then; the gate's checks read today's files, so they don't run
        tl = timeline(queue, regs, reserves, start, days, now, times)
    else:
        tl = live_checks(timeline(queue, regs, reserves, start, days, now, times, eligible_reserves()), now, recheck)
    return {"at": now.isoformat(timespec="minutes"), "start": start.isoformat(), "days": days, "rev": rev,
            "langs": {lang: {"rows": rows, "covered_slots": cover(rows)[0], "days_of_cover": cover(rows)[1]}
                      for lang, rows in tl.items()}}


def report(res):
    head = f"Outage dry-run from {res['start']} for {res['days']} days" + (f" (replay of commit {res['rev']})" if res["rev"] else "")
    lines = [head, "Nothing was uploaded, booked or written; no keys were used."]
    for lang, d in res["langs"].items():
        lines.append(f"\n{lang.upper()}: {d['covered_slots']} slots covered before the first gap/hold "
                     f"(~{d['days_of_cover']:g} days at 2 a day)")
        for r in d["rows"]:
            what = {"uploaded": "already scheduled on YouTube", "booked": "booked: fallback uploads it",
                    "reserve": "free: fallback places reserve", "gap": "GAP: nothing eligible",
                    "passed": "passed"}[r["kind"]]
            line = f"  {r['slot'][0]} {r['slot'][1]:>8}  {what}" + (f"  {r['slug']}" if r["slug"] else "")
            if r.get("holds"):
                line += "\n      HOLD: " + "\n      HOLD: ".join(h[:150] for h in r["holds"])
            elif r.get("steps"):
                line += "\n      steps: " + "; ".join(r["steps"])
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


def claude_ran(day, path=None):
    """The newest log line of Claude's publish run on `day` (ET date), or None. The fallback's own lines don't count."""
    try:
        lines = Path(path or ALERTS).read_text().splitlines()
    except OSError:
        return None
    for ln in reversed(lines):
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


def should_run(now=None, force=False, root=ROOT, lock_reader=None, alerts=None, stop=None):
    """(run?, why). Standard library only: the workflow asks this before it installs anything."""
    now = now or dt.datetime.now(ET)
    from . import safety
    st = stop if stop is not None else safety.stop_state()
    if st.get("stopped"):
        return False, f"emergency stop is on ({st.get('why') or 'no reason given'}): nothing uploaded"
    if not force:
        line = claude_ran(now.astimezone(ET).date(), alerts)
        if line:
            return False, f"Claude's publish run logged today at {line.get('at')}: nothing to do"
    from . import publock
    try:
        _, lock = (lock_reader or publock.read_lock)(root)
    except publock.Refused as e:
        return False, f"publish lock unreadable: {e}"
    held = publock.held_by_other(lock, now.astimezone(dt.timezone.utc))
    if held:
        return False, held + ": try again later"
    return True, "forced by hand" if force else "Claude's publish run left no log line today"


def machine_recheck(slug, verify=None, root=ROOT):
    """The fallback's fact re-check: every claim needs a quoted source, and every quote must be found on the page read
    just now. (ok, note or reason). Only a full pass writes anything (so a site that blocks GitHub's machines never
    downgrades our evidence); stricter than the Claude run, never looser."""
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
    if missing:
        return False, (f"{len(missing)} of {len(rows)} quotes not found on the live page ({missing[0].get('url')}): "
                       "held for Claude's next run")
    verify(slug, apply=True, refresh=False)  # records the pass (pages already read just now)
    return True, (f"fallback machine re-check ({FALLBACK_BY}, no AI): {len(rows)}/{len(rows)} quotes re-found on pages "
                  f"read just now; every claim has a quoted source")


def _sh(cmd, runner, log, timeout=None):
    r = runner([sys.executable, "-m", *cmd], cwd=ROOT, capture_output=True, text=True, timeout=timeout)
    out = ((r.stdout or "") + (r.stderr or "")).strip()
    log.append({"cmd": " ".join(cmd), "rc": r.returncode, "tail": out[-1500:]})
    print(f"$ python -m {' '.join(cmd)}  (exit {r.returncode})\n{out[-3000:]}\n", flush=True)
    return r.returncode, out


def due_rows(now, horizon_h, times=None, eligible=None):
    """Rows of the timeline whose slot is in the future and within the upload horizon."""
    queue, reserves = _read("queue"), _read("reserves")
    regs = {lang: _read(lang) for lang in ("en", "es")}
    times = times or slot_times(_read("channel"))
    days = int(horizon_h // 24) + 2
    tl = timeline(queue, regs, reserves, now.date(), days, now, times, eligible)
    end = now + dt.timedelta(hours=horizon_h)
    return {lang: [r for r in rows if now < slot_dt(*r["slot"]) <= end] for lang, rows in tl.items()}


def run(now=None, force=False, budget_min=40, runner=subprocess.run, recheck=None, stamp=None, checks=None,
        eligible=None, horizon_h=None, place_reserves=True, write_alert=True, tests_ok=None):
    """The fallback publishing run. Returns (exit code, summary dict)."""
    now = now or dt.datetime.now(ET)
    ok, why = should_run(now, force)
    print(("RUN: " if ok else "SKIP: ") + why, flush=True)
    if not ok:
        return 0, {"ran": False, "why": why}
    from . import approvals, spend
    log, held, stamped, placed = [], [], [], []
    horizon_h = horizon_h if horizon_h is not None else spend.horizon_hours(now)
    # 0. verified-public check of passed slots (recovery_hold only; never a re-upload)
    _sh(["studio.approvals", "verify", "--fix"], runner, log, timeout=900)
    # 0b. the gate (and studio.reserve place) need a passing test run on this code within 36 h
    if not (tests_ok or approvals.tests_ok)()[0]:
        _sh(["studio.approvals", "tests"], runner, log, timeout=3600)
    # 1. a free slot inside the horizon takes the next eligible reserve (all of studio.reserve place's checks)
    if place_reserves:
        if eligible is None:
            eligible = eligible_reserves()
        for lang, rows in due_rows(now, horizon_h, eligible=eligible).items():
            for r in rows:
                if r["kind"] != "reserve":
                    continue
                code, out = _sh(["studio.reserve", "place", r["slug"], "--lang", lang, "--slot",
                                 f"{r['slot'][0]} {r['slot'][1]}"], runner, log, timeout=1500)
                (placed if code == 0 else held).append(
                    {"lang": lang, "slot": r["slot"], "slug": r["slug"]} | ({} if code == 0 else {"why": out[-200:]}))
    # 2. machine fact re-check of every booked Short inside the horizon whose 2-day re-check is due
    checks = checks or (lambda ep, lang, slot: approvals.checks(ep, "short", PLATFORM[lang], tuple(slot), now,
                                                                 run_gate=False))
    recheck = recheck or machine_recheck
    stamp = stamp or approvals.stamp_factcheck
    for lang, rows in due_rows(now, horizon_h).items():
        for r in rows:
            if r["kind"] != "booked":
                continue
            ep = ROOT / "episodes" / f"{r['slug']}.json"
            try:
                block, review, _ = checks(ep, lang, r["slot"])
            except Exception as e:  # report, never guess
                held.append({"lang": lang, "slot": r["slot"], "slug": r["slug"], "why": f"check failed: {e}"})
                continue
            if not any(FACT_STEP.search(m) for m in list(block) + list(review)):
                continue
            good, note = recheck(r["slug"])
            if good:
                stamp(ep, note)
                stamped.append(r["slug"])
            else:
                held.append({"lang": lang, "slot": r["slot"], "slug": r["slug"], "why": note})
    # 3. the same upload command as the 3:45 AM run (gate, render, tests, duplicates, lock); resume once on a time budget
    code, out = _sh(["studio.spend", "upload", "--budget-min", str(budget_min)], runner, log, timeout=(budget_min + 25) * 60)
    if "TIME BUDGET" in out:
        code, out = _sh(["studio.spend", "upload", "--budget-min", str(budget_min)], runner, log,
                        timeout=(budget_min + 25) * 60)
    _sh(["studio.mapseries", "sync"], runner, log, timeout=600)
    failed = [x["cmd"] for x in log if x["rc"] != 0]
    summary = {"ran": True, "why": why, "stamped": stamped, "placed": placed, "held": held, "failed_steps": failed,
               "upload_tail": out[-600:]}
    if write_alert:
        what = (f"Claude's 3:45 AM publish run left no log line, so the GitHub Actions fallback ran it ({why}). "
                f"Facts machine-re-checked + stamped: {', '.join(stamped) or 'none due'}. Reserves placed: "
                f"{', '.join(p['slug'] + ' ' + ' '.join(p['slot']) for p in placed) or 'none'}. HELD: "
                f"{'; '.join(h['slug'] + ' ' + ' '.join(h['slot']) + ': ' + h['why'][:120] for h in held) or 'none'}. "
                f"Failed steps: {', '.join(failed) or 'none'}. Upload run: {out[-300:]}")
        line = {"at": now.isoformat(timespec="seconds"), "job": FALLBACK_JOB, "by": FALLBACK_BY, "what": what,
                "needs_owner": True}
        with open(ALERTS, "a") as f:
            f.write(json.dumps(line, ensure_ascii=False) + "\n")
    return (1 if failed else 0), summary


def main(argv=None):
    ap = argparse.ArgumentParser(prog="python -m studio.fallback", description=__doc__.split("\n")[0])
    ap.add_argument("cmd", choices=["dryrun", "should-run", "run"])
    ap.add_argument("--force", action="store_true", help="run/should-run: even if Claude's publish run logged today")
    ap.add_argument("--budget-min", type=float, default=40, help="run: studio.spend upload time budget")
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
        ok, why = should_run(now, a.force)
        print(("RUN: " if ok else "SKIP: ") + why)
        if a.github_output:
            with open(a.github_output, "a") as f:
                f.write(f"run={'yes' if ok else 'no'}\n")
        return 0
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
