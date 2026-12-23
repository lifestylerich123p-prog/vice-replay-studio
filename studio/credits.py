"""Everygen credit accounting: provider-verified balances reconciled against the claim ledger (owner Nov 26, Phase 3:
"An estimate is not sufficient for automated financial management... never report an estimate as an exact balance").

Two sources, never mixed up:
* VERIFIED balance: what Everygen itself reports (the MCP tool `get_credit_balance`), recorded with the time it was
  read: `python -m studio.credits record --remaining 74 --purchased 74 --sub-remaining 0 --sub-used 500 --sub-max 500`
  (content/learn/credits.jsonl). A reading older than VERIFIED_H hours is shown as UNVERIFIED.
* LEDGER spends: every paid call is claimed and closed in studio.everygen_claim (branch claude/everygen-ledger), with
  the credits each request used. That gives per-request, per-episode, daily and monthly spending, plus pending
  (claimed, not closed) and failed/released requests.

Reconciliation: between two verified readings the balance should drop by the ledger's spends. A bigger drop is
"spent outside this ledger" (the account is shared with What If Arena and ClipCircuit) and is reported, not guessed.

    python -m studio.credits show            # balance (verified or not), spends, pending, reconciliation
    python -m studio.credits record --remaining N [--purchased N --sub-remaining N --sub-used N --sub-max N]
"""
import argparse
import datetime as dt
import json
import re
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SNAPS = ROOT / "content" / "learn" / "credits.jsonl"
VERIFIED_H = 24
# Dec 23 (upgrade scan round 2 DH-5): the monthly plan credits reset on this day (content/learn/everygen-audit.json
# plan_cycle._note: "500 plan credits per month, reset on the 12th"). A reading from before a reset is no basis for an
# estimate: the plan part changed by an amount nobody has read.
PLAN_RESET_DAY = 12
LEDGER_DOWN = "unavailable (claim ledger unreachable)"


def _now():
    return dt.datetime.now(dt.timezone.utc)


def _ts(s):
    return dt.datetime.fromisoformat(str(s).replace("Z", "+00:00"))


def snapshots(path=None):
    p = Path(path or SNAPS)
    out = []
    if p.exists():
        for line in p.read_text().splitlines():
            try:
                out.append(json.loads(line))
            except ValueError:
                pass
    return sorted(out, key=lambda r: r["t"])


def _refilled(r):
    """Dec 23 (round 2 review, DH-5a): the reading itself shows a full plan: subscription_remaining == subscription_max
    > 0 (or, when the remaining part wasn't reported, subscription_used == 0). Read before the reset, that plan had
    nothing to refill; read after it, the reset is already in the number: either way the reading stays a basis."""
    mx = (r or {}).get("subscription_max")
    if not mx:
        return False
    rem = r.get("subscription_remaining")
    return rem == mx if rem is not None else r.get("subscription_used") == 0


def plan_reset_since(snaps, read_at, now):
    """Dec 23 (upgrade scan round 2 DH-5): the first plan-credit reset day (UTC date) on or after the reading's day and
    on or before today, or None. Only when the account has a plan: the newest reading that reports subscription_max says
    more than 0. A reading taken ON the 12th counts (its time against the reset's is unknown): the stricter choice,
    unless that reading itself shows a full plan (_refilled; round 2 review DH-5a), so a fresh post-reset reading on the
    12th isn't UNVERIFIED until the 13th; the next reset is then next month's."""
    plan = next((x for x in reversed(snaps) if x.get("subscription_max") is not None), None)
    if not plan or not plan["subscription_max"]:
        return None
    start = _ts(read_at).astimezone(dt.timezone.utc).date()
    nxt = (start.replace(day=1) + dt.timedelta(days=32)).replace(day=PLAN_RESET_DAY)
    day = start.replace(day=PLAN_RESET_DAY) if start.day <= PLAN_RESET_DAY else nxt
    if day == start and _refilled(next((x for x in reversed(snaps) if x.get("t") == read_at), None)):
        day = nxt
    return day if day <= now.astimezone(dt.timezone.utc).date() else None


def _reset_why(reset, read_at):
    if reset == _ts(read_at).astimezone(dt.timezone.utc).date():
        return f"the plan's monthly credit reset falls on {reset}, the day of the last reading (before or after it: unknown)"
    return f"plan credits reset on {reset} since the last reading"


def _age(age_h):
    return f"{age_h:.0f} h old" if age_h < 48 else f"{age_h / 24:.0f} d old"


def brief_line(snaps, now=None):
    """Dec 23 (upgrade scan round 2 DH-5): the session brief's Everygen line, VERIFIED/UNVERIFIED with the reading's date
    (CLAUDE.md: "verified balance or UNVERIFIED, never an estimate as fact"). Local only: the claim ledger is a git fetch
    that can outlast the SessionStart hook's timeout, so paid calls since the reading are left to `studio.credits show`."""
    now = now or _now()
    if not snaps:
        return "Everygen: UNVERIFIED, no provider reading recorded (python -m studio.credits record ...)"
    last = snaps[-1]
    age_h = (now - _ts(last["t"])).total_seconds() / 3600
    reset = plan_reset_since(snaps, last["t"], now)
    when = f"{str(last['t'])[:16]}Z"
    if age_h <= VERIFIED_H and not reset:
        return (f"Everygen: {last['remaining']} credits at a provider reading {when} ({_age(age_h)}; VERIFIED only if no "
                f"paid call followed it: python -m studio.credits show)")
    return (f"Everygen: UNVERIFIED (last provider reading {last['remaining']} on {when}, {_age(age_h)}"
            + (f"; {_reset_why(reset, last['t'])}" if reset else "") + "; python -m studio.credits show)")


def record(remaining, purchased=None, sub_remaining=None, sub_used=None, sub_max=None, note="", path=None, t=None):
    """Store one provider-reported reading (call only with numbers Everygen returned)."""
    row = {"t": (t or _now()).strftime("%Y-%m-%dT%H:%M:%SZ"), "source": "everygen get_credit_balance",
           "remaining": int(remaining)}
    for k, v in (("purchased_remaining", purchased), ("subscription_remaining", sub_remaining),
                 ("subscription_used", sub_used), ("subscription_max", sub_max)):
        if v is not None:
            row[k] = int(v)
    if note:
        row["note"] = note
    p = Path(path or SNAPS)
    p.parent.mkdir(parents=True, exist_ok=True)
    with p.open("a") as f:
        f.write(json.dumps(row) + "\n")
    return row


def _slug(job):
    parts = job.split(":")
    return parts[1] if len(parts) > 2 or (len(parts) == 2 and parts[0] in ("voice", "image", "video")) else job


def ledger_summary(rows, now=None):
    """Spends (done), pending (open claims) and failed/released requests from the claim ledger rows."""
    now = now or _now()
    open_claims, spends, failed = {}, [], []
    for r in rows:
        job, act = r.get("job", ""), r.get("act")
        if act == "claim":
            open_claims[job] = r
        elif act == "done":
            c = open_claims.pop(job, {})
            spends.append({"t": r["t"], "job": job, "credits": int(r.get("credits") or c.get("credits") or 0),
                           "chat": r.get("chat"), "what": c.get("what", ""), "project": c.get("project", "vice-replay"),
                           "balance_reported": None if str(r.get("balance", "?")) in ("?", "", "None")
                           else r.get("balance")})
        elif act == "external":  # another project's spend, logged afterwards so the shared balance reconciles
            # "spent_at" = when the credits actually left the account (logging can be days later): balance math must
            # use it, or a spend that happened BEFORE a provider reading gets subtracted twice (Nov 29 fix)
            spends.append({"t": r.get("spent_at") or r["t"], "job": job, "credits": int(r.get("credits") or 0), "chat": r.get("chat"),
                           "what": "EXTERNAL: " + r.get("reason", ""), "project": r.get("project", "?"),
                           "balance_reported": None})
        elif act in ("release", "failed"):
            c = open_claims.pop(job, {})
            failed.append({"t": r["t"], "job": job, "act": act, "reason": r.get("reason", ""),
                           "credits_claimed": int(c.get("credits") or 0), "charged": int(r.get("credits") or 0)})
            if act == "failed" and int(r.get("credits") or 0) > 0:  # the provider still took credits
                spends.append({"t": r["t"], "job": job, "credits": int(r["credits"]), "chat": r.get("chat"),
                               "what": "FAILED: " + r.get("reason", ""), "project": c.get("project", "vice-replay"),
                               "balance_reported": None})
    spends = [s for s in spends if s["credits"] > 0 or s["job"].startswith(("voice:", "image:", "video:", "clips:"))]
    spends.sort(key=lambda s: s["t"])
    day, month, episode, project = defaultdict(int), defaultdict(int), defaultdict(int), defaultdict(int)
    for s in spends:
        project[s.get("project", "vice-replay")] += s["credits"]
        t = _ts(s["t"])
        day[t.strftime("%Y-%m-%d")] += s["credits"]
        month[t.strftime("%Y-%m")] += s["credits"]
        episode[_slug(s["job"])] += s["credits"]
    pending = [{"job": j, "credits": int(c.get("credits") or 0), "since": c["t"], "chat": c.get("chat"),
                "stale": (now - _ts(c["t"])).total_seconds() > 3 * 3600} for j, c in open_claims.items()
               if not j.startswith("setup:")]
    readings = [{"t": r["t"], "remaining": int(r["balance_seen"]), "source": "balance read for a claim"}
                for r in rows if r.get("act") == "claim" and r.get("balance_seen") is not None]
    return {"spends": spends, "pending": pending, "failed": failed, "per_day": dict(day), "per_month": dict(month),
            "per_episode": dict(episode), "per_project": dict(project), "reserved": sum(p["credits"] for p in pending),
            "readings": readings}


def reconcile(snaps, spends):
    """For each pair of verified readings: drop in balance vs credits the ledger says were spent in between."""
    out = []
    for a, b in zip(snaps, snaps[1:]):
        ta, tb = _ts(a["t"]), _ts(b["t"])
        logged = sum(s["credits"] for s in spends if ta < _ts(s["t"]) <= tb)
        drop = a["remaining"] - b["remaining"]
        out.append({"from": a["t"], "to": b["t"], "balance_drop": drop, "ledger_spent": logged,
                    "unexplained": drop - logged,
                    "note": ("matches the ledger" if drop == logged else
                             "balance went UP (top-up or monthly plan credits)" if drop < 0 else
                             f"{drop - logged} credits spent outside this ledger (What If Arena / ClipCircuit share "
                             "the account) or not logged" if drop > logged else
                             f"ledger says {logged - drop} more than the balance dropped (a refund or a failed request "
                             "logged as done)")})
    return out


def summary(rows=None, snaps=None, now=None):
    now = now or _now()
    if rows is None:
        from . import everygen_claim
        try:
            _, rows = everygen_claim.fetch_ledger()
        except Exception as e:  # GitHub out: say so, never guess
            rows, err = [], str(e) or type(e).__name__   # Dec 23 (upgrade scan round 2 DH-5): no message = still down
        else:
            err = ""
    else:
        err = ""
    snaps = snapshots() if snaps is None else snaps
    led = ledger_summary(rows, now)
    # Phase 4: the reading every paid claim must carry is a verified provider reading too
    snaps = sorted(snaps + [x for x in led["readings"] if x["t"] not in {y["t"] for y in snaps}], key=lambda r: r["t"])
    last = snaps[-1] if snaps else None
    # Dec 23 (round 2 review, DH-5b): spent_since starts as None (no reading = nothing to count from), and an
    # unreachable ledger is LEDGER_DOWN with or without a reading, so `credits show --json` never prints a 0 for it
    bal = {"verified": False, "remaining": None, "read_at": None, "spent_since": LEDGER_DOWN if err else None,
           "estimate": None}
    if last:
        age_h = (now - _ts(last["t"])).total_seconds() / 3600
        since = sum(s["credits"] for s in led["spends"] if _ts(s["t"]) > _ts(last["t"]))
        bal.update(read_at=last["t"], age_h=round(age_h, 1), spent_since=since, last_reading=last["remaining"],
                   subscription=last.get("subscription_remaining"), purchased=last.get("purchased_remaining"))
        # Dec 23 (upgrade scan round 2 DH-5): an unreachable ledger is not "0 spends", and a plan reset since the reading
        # leaves no basis for an estimate; both mean no number (and never VERIFIED: the stricter choice)
        reset = plan_reset_since(snaps, last["t"], now)
        why = ([f"ledger spends since the last reading {LEDGER_DOWN}"] if err else []) + \
            ([_reset_why(reset, last["t"])] if reset else [])
        if err:
            bal["spent_since"] = LEDGER_DOWN
        if reset:
            bal["plan_reset"] = reset.isoformat()
        if age_h <= VERIFIED_H and since == 0 and not why:
            bal.update(verified=True, remaining=last["remaining"])
        elif why:
            bal["estimate_why"] = "; ".join(why)
        else:
            bal["estimate"] = last["remaining"] - since
    try:
        au = audit_check()
    except Exception as e:  # noqa: BLE001 - a broken audit file is reported, never hides the balance
        au = {"closes": False, "problems": [f"audit unreadable: {e}"], "spent_since_start": 0, "start": "?",
              "end": "?", "by_project": {}, "plan": [], "failed": "?", "open": []}
    rec = reconcile(snaps, led["spends"])
    if err:  # Dec 23 (upgrade scan round 2 DH-5): reconciling against an empty list said "matches the ledger"
        for r in rec:
            r.update(ledger_spent=LEDGER_DOWN, unexplained=None, note=LEDGER_DOWN)
    return {"balance": bal, "ledger": led, "reconcile": rec, "ledger_error": err, "audit": au}


AUDIT = ROOT / "content" / "learn" / "everygen-audit.json"


def audit_check(path=None):
    """The Nov 30 provider-history audit (content/learn/everygen-audit.json): does its balance chain close at the
    verified end reading, do the project splits add up, and does the plan split total the plan? Missing file = None."""
    p = Path(path or AUDIT)
    if not p.exists():
        return None
    a = json.loads(p.read_text())
    ch = a["chain"]
    problems = []
    bal = ch["start"]["balance"]
    for st in ch["steps"]:
        bal -= st["credits"]
        if st.get("after") is not None and st["after"] != bal:
            problems.append(f"step {st['t']}: after {st['after']} but the arithmetic gives {bal}")
        if st.get("split") and sum(st["split"].values()) != st["credits"]:
            problems.append(f"step {st['t']}: split {sum(st['split'].values())} != {st['credits']}")
    if bal != ch["end"]["balance"]:
        problems.append(f"chain ends at {bal}, the verified reading is {ch['end']['balance']}")
    spent = ch["start"]["balance"] - ch["end"]["balance"]
    if sum(a["by_project_since_nov19"].values()) != spent:
        problems.append(f"projects since Nov 19 add to {sum(a['by_project_since_nov19'].values())}, not {spent}")
    plan = a["plan_cycle"]
    if sum(x["credits"] for x in plan["by_project"]) != plan["credits"]:
        problems.append("plan-cycle split doesn't add up to the plan")
    return {"closes": not problems, "problems": problems, "spent_since_start": spent, "start": ch["start"]["t"],
            "end": ch["end"]["t"], "by_project": a["by_project_since_nov19"], "plan": plan["by_project"],
            "failed": a["failures_and_retries"]["failed_generations"],
            "open": a.get("open_questions_for_owner", [])}


def lines(s):
    b, led = s["balance"], s["ledger"]
    out = []
    if b["verified"]:
        out.append(f"Everygen: {b['remaining']} credits VERIFIED (provider reading {b['read_at']}, "
                   f"{b.get('purchased')} purchased + {b.get('subscription')} plan)")
    elif b["read_at"] and b.get("estimate") is None:   # Dec 23 (upgrade scan round 2 DH-5): no basis for a number
        out.append(f"Everygen: UNVERIFIED, no estimate ({b.get('estimate_why')}). Last provider reading {b['read_at']} "
                   f"({b['age_h']} h ago): {b.get('last_reading')} credits then; the balance is unknown until "
                   "get_credit_balance is read and recorded")
    elif b["read_at"]:
        out.append(f"Everygen: UNVERIFIED. Last provider reading {b['read_at']} ({b['age_h']} h ago); ledger spends since "
                   f"then {b['spent_since']} -> ESTIMATE {b['estimate']} (read get_credit_balance and record it)")
    else:
        out.append("Everygen: UNVERIFIED, no provider reading recorded (python -m studio.credits record ...)")
    if s["ledger_error"]:   # Dec 23 (upgrade scan round 2 DH-5): said first, and nothing below reads it as 0
        out.append(f"  ledger unreachable: {s['ledger_error'][:100]}")
        out.append(f"  Shared ledger (all projects): today, this month and paid requests {LEDGER_DOWN}")
    else:
        month = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m")
        today = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d")
        out.append(f"  Shared ledger (all projects): today {led['per_day'].get(today, 0)}, this month "
                   f"{led['per_month'].get(month, 0)} credits; {len(led['spends'])} paid requests logged")
    if led["per_episode"]:
        top = sorted(led["per_episode"].items(), key=lambda x: -x[1])[:5]
        out.append("  per episode: " + ", ".join(f"{k} {v}" for k, v in top))
    if led.get("per_project"):
        out.append("  by project (ledger): " + ", ".join(f"{k} {v}" for k, v in sorted(led["per_project"].items())))
    if led.get("reserved"):
        out.append(f"  RESERVED by open claims (all projects): {led['reserved']} credits")
    for p in led["pending"]:
        out.append(f"  PENDING claim {p['job']} ({p['credits']} cr) since {p['since']}" + (" (stale: check it)" if p["stale"] else ""))
    for f in led["failed"][-3:]:
        out.append(f"  released/failed {f['job']} ({f['reason'][:60]})")
    for r in s["reconcile"][-2:]:
        out.append(f"  reconcile {r['from'][:16]} -> {r['to'][:16]}: balance -{r['balance_drop']}, ledger "
                   f"{r['ledger_spent']}: {r['note']}" if r.get("note") != LEDGER_DOWN else
                   f"  reconcile {r['from'][:16]} -> {r['to'][:16]}: balance -{r['balance_drop']}, ledger {LEDGER_DOWN}")
    au = s.get("audit")
    if au:
        out.append(f"  provider-history audit ({au['start'][:10]} -> {au['end'][:10]}): "
                   + ("chain CLOSES at the verified reading" if au["closes"] else "DOES NOT CLOSE: " + "; ".join(au["problems"]))
                   + f"; {au['spent_since_start']} purchased credits: "
                   + ", ".join(f"{k} {v}" for k, v in au["by_project"].items())
                   + f"; plan 500: " + ", ".join(f"{x['project']} {x['credits']}" for x in au["plan"])
                   + f"; failed generations {au['failed']}")
        for q in au["open"]:
            out.append(f"  open (owner): {q[:110]}")
    try:  # owner Nov 30: production vs experiment vs development, and credits per published video
        at = json.loads((ROOT / "content" / "learn" / "everygen-attribution.json").read_text())
        for prj, c in at["summary_by_project_and_purpose"].items():
            out.append(f"  attributed {prj}: " + ", ".join(f"{k} {v}" for k, v in c.items() if k != "total")
                       + f" (total {c['total']})")
        pv = at["per_published_video"]
        out.append(f"  per published video: What If Arena {pv['what-if-arena']['credits_per_published_video']} "
                   f"({pv['what-if-arena']['public_videos_matched']} public videos), Vice Replay Spanish voice "
                   f"{pv['vice-replay']['credits_per_published_video']} (4 public Shorts)")
    except (OSError, ValueError, KeyError):
        pass
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(prog="python -m studio.credits")
    sub = ap.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("record", help="store a reading Everygen's get_credit_balance returned")
    r.add_argument("--remaining", type=int, required=True)
    r.add_argument("--purchased", type=int)
    r.add_argument("--sub-remaining", type=int)
    r.add_argument("--sub-used", type=int)
    r.add_argument("--sub-max", type=int)
    r.add_argument("--note", default="")
    s = sub.add_parser("show")
    s.add_argument("--json", action="store_true")
    a = ap.parse_args(argv)
    if a.cmd == "record":
        print(json.dumps(record(a.remaining, a.purchased, a.sub_remaining, a.sub_used, a.sub_max, a.note)))
        return
    res = summary()
    print(json.dumps(res, indent=1) if a.json else "\n".join(lines(res)))


if __name__ == "__main__":
    main()
