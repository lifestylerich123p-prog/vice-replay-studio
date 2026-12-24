"""Vice Replay's lessons registry, made measurable (owner Nov 29, "Promotional performance and continuous learning" #8-#9:
"learn from its mistakes... every verified lesson should improve future decisions; do not simply accumulate reports").

    python -m studio.lessons                 # metrics + lessons still open/monitoring + unenforced lessons
    python -m studio.lessons brief <area>    # the rules a run must follow before working in an area
    python -m studio.lessons check           # every lesson's prevention still exists (exit 1 if not)
    python -m studio.lessons repeat <id> --evidence "..."    # the same problem happened again
    python -m studio.lessons add --id L-x --areas a,b --title ... (see --help)

Registry: content/learn/lessons.json (structured; the narrative log stays in content/learn/lessons.md). A lesson
names the check that enforces it (a test, a code guard, a gate, or a process step); `check` fails when that check
disappears, so a lesson can't quietly stop applying. A repeat is appended to the lesson, never filed as new.
Areas: research, scripting, editing, scheduling, publishing, website, promotion, analytics, spanish, spending, operations.
"""
import argparse
import datetime as dt
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LEARN = ROOT / "content" / "learn"
REG = LEARN / "lessons.json"
NA = "unavailable"
AREAS = {"research", "scripting", "editing", "scheduling", "publishing", "website", "promotion", "analytics", "spanish",
         "spending", "operations"}


def load():
    return json.loads(REG.read_text())


def save(d):
    REG.write_text(json.dumps(d, indent=1, ensure_ascii=False) + "\n")


def enforced(lesson):
    """(True/False/None, detail). None = a process step (can't be checked by code)."""
    kind, ref = lesson["prevention"]["kind"], lesson["prevention"]["ref"]
    if kind == "process":
        return None, "process step: " + ref
    path, _, needle = ref.partition("::")
    f = ROOT / path
    if not f.exists():
        return False, f"{path} is missing"
    text = f.read_text(errors="ignore")
    if kind == "test":
        names = needle.split("::")
        for n in names:
            pat = rf"(class|def)\s+{re.escape(n)}\b"
            if not re.search(pat, text):
                return False, f"{path}: {n} not found"
        return True, ref
    return (needle in text, ref if needle in text else f"{path}: '{needle}' not found")


def check(d=None):
    d = d or load()
    out = []
    for les in d["lessons"]:
        ok, why = enforced(les)
        out.append((les["id"], ok, why))
    return out


def brief(area, d=None):
    d = d or load()
    rows = [x for x in d["lessons"] if area in x["areas"]]
    return [f"{x['id']}: {x['title']} -> {x['correction']}" + (f" (repeated {len(x['repeats'])}x)" if x["repeats"] else "")
            for x in rows]


# ---------------------------------------------------------------------------------------------- metrics
def _safe(fn):
    try:
        return fn()
    except Exception as e:  # noqa: BLE001 - a metric that can't be computed says so, it never breaks the report
        return f"{NA} ({str(e)[:70]})"


PROCESS_HOLDS = ("no claim ledger", "facts last re-checked", "facts not re-checked", "the test suite", "no publishing slot",
                 "switch", "slot in the past", "publishing paused")


def first_pass_approval():
    """Of the gate items that reached AUTO_APPROVED, how many never hit a QUALITY hold (QA, title, language, file,
    duplicate, unsupported claim) on the way. Timing holds (ledger or fact re-check not due yet, tests not yet run
    on new code, no slot) are part of the schedule, not quality, and are counted apart."""
    a = json.loads((LEARN / "approvals.json").read_text())
    approved = clean = 0
    quality_reasons = {}
    for rec in a.values():
        hist = [h for h in rec.get("history", []) if len(h) > 2]
        states = [h[2] for h in hist]
        if "AUTO_APPROVED" not in states:
            continue
        approved += 1
        q = [h[3] for h in hist[:states.index("AUTO_APPROVED")] if h[2] in ("NEEDS_REVIEW", "BLOCKED") and len(h) > 3
             and not h[3].startswith(PROCESS_HOLDS)]
        if not q:
            clean += 1
        for r in q:
            k = r.split(":")[0][:40]
            quality_reasons[k] = quality_reasons.get(k, 0) + 1
    if not approved:
        return NA
    top = ", ".join(f"{k} {v}" for k, v in sorted(quality_reasons.items(), key=lambda kv: -kv[1])[:3])
    return f"{clean}/{approved} ({clean / approved:.0%}) approved items never hit a quality hold" + (f" (quality holds: {top})" if top else "")


def cut_claims():
    c = json.loads((LEARN / "cut-claims.json").read_text())
    items = c if isinstance(c, list) else c.get("claims", c.get("cut", []))
    return f"{len(items)} claims cut after production (content/learn/cut-claims.json)"


def subscriber_conversion(g=None, now=None):
    from .outcomes import growth_age   # Dec 23 (upgrade scan round 2 DH-4): the audit's age, STALE past 48 h
    g = g if g is not None else json.loads((LEARN / "growth-audit.json").read_text())
    vals, ages = [], []
    for lang in ("en", "es"):
        med = ((g.get(lang) or {}).get("medians") or {}).get("subs_per_1k")
        vals.append(f"{lang.upper()} {med if med is not None else NA}")
        ages.append(growth_age(g.get(lang), now)["label"])
    if ages[0] == ages[1]:   # one audit run for both channels: say its age once
        return f"median subs per 1,000 engaged views per Short (studio.growth): {', '.join(vals)} ({ages[0]})"
    return "median subs per 1,000 engaged views per Short (studio.growth): " + ", ".join(
        f"{v} ({a})" for v, a in zip(vals, ages))


def website_conversion(f=None):
    from . import funnel, webstats
    f = f or funnel.funnel()
    p = f["period"]
    if not p.get("days_stored"):
        # Dec 23 (upgrade scan round 2 DH-3): no stored Cloudflare day in the window printed "0 visits": unavailable
        return webstats.no_days_text(f["window"])
    ev = sum((p.get("events") or {}).values())
    # Dec 23 (DH-3): after Nov 29 an empty window is a measured "0 counted", not "not measured"; partial days are named
    return (f"{f['window']}{webstats.window_note(p)}: {f['visits']} visits -> {f['buying_guide_page_views']} buying-guide "
            f"page views; feature counts {ev if ev else webstats.tracker_value(p)}")


def experiments(reg=None):
    """Registered vs closed with a recorded verdict (content/learn/experiments.json "results", owner Dec 7
    pedro-handoff-dec7: close existing experiments before registering more), running and on hold."""
    e = reg if reg is not None else json.loads((LEARN / "experiments.json").read_text())
    ex = e.get("experiments", [])
    closed = {r.get("id") for r in e.get("results", []) if r.get("closed")}
    closed |= {x["id"] for x in ex if x.get("winner") or x.get("result") or x.get("verdict")}
    held = [x for x in ex if str(x.get("status", "")).startswith("on hold") and x["id"] not in closed]
    winners = [r for r in e.get("results", []) if r.get("winner")]
    return (f"{len(ex)} experiments registered, {len(closed)} closed with a recorded verdict ({len(winners)} winner), "
            f"{len(held)} on hold, {len(ex) - len(closed) - len(held)} open (n >= 5 per arm before any winner)")


def costs():
    from . import credits
    return " / ".join(x.strip() for x in credits.lines(credits.summary()))[:160]


def recurrence_rate(les):
    """Share of lessons whose problem came back after the lesson was recorded (each repeat reopens it until the
    prevention is strengthened). Lessons younger than 7 days are counted apart: too new to have had a chance to recur."""
    import datetime as _dt
    today = _dt.date.today()
    old = [x for x in les if (today - _dt.date.fromisoformat(x["date"])).days >= 7]
    if not old:
        return f"{NA} until lessons are 7+ days old ({len(les)} recorded, all newer)"
    rep = [x for x in old if x["repeats"]]
    return f"{len(rep)}/{len(old)} ({len(rep) / len(old):.0%}) of lessons 7+ days old recurred; {len(les) - len(old)} newer not counted"


def metrics(d=None):
    d = d or load()
    les = d["lessons"]
    rep = [x for x in les if x["repeats"]]
    unenforced = [i for i, ok, _ in check(d) if ok is False]
    by_area = {}
    for x in les:
        for a in x["areas"]:
            by_area[a] = by_area.get(a, 0) + 1
    return {
        "lessons": len(les), "open_or_monitoring": sum(1 for x in les if x["status"] != "fixed"),
        "repeated_mistakes": f"{len(rep)} lessons repeated ({', '.join(x['id'] for x in rep) or 'none'})",
        "recurrence_rate": recurrence_rate(les),
        "unenforced_lessons": unenforced or "none",
        "by_area": dict(sorted(by_area.items(), key=lambda kv: -kv[1])),
        "first_pass_publishing_approval": _safe(first_pass_approval),
        "factual_corrections_after_production": _safe(cut_claims),
        "preflight_first_try": _safe(lambda: __import__("studio.preflight", fromlist=["stats"]).stats()),
        "duplicate_prevention_incidents": f"{NA} as a series (postguard blocks aren't logged yet); duplicates that reached YouTube since Nov 23: 0 known",
        "worker_failures": "from the 1 PM report's scheduled-job check (RECOVERED/UNRESOLVED); lessons logged: "
                           + str(sum(1 for x in les if "operations" in x["areas"])),
        "website_conversion": _safe(website_conversion),
        "subscriber_conversion": _safe(subscriber_conversion),
        "content_prediction_accuracy": "python -m studio.oppscore evaluate (insufficient below n=8 per language)",
        "successful_experiments": _safe(experiments),
        "production_time": f"{NA} (no timing log yet)",
        "operating_costs": _safe(costs),
    }


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd")
    b = sub.add_parser("brief")
    b.add_argument("area")
    sub.add_parser("check")
    r = sub.add_parser("repeat")
    r.add_argument("id")
    r.add_argument("--evidence", required=True)
    n = sub.add_parser("add")
    for f in ("id", "areas", "title", "what", "expected", "evidence", "cause", "correction", "prevention_ref", "measure"):
        n.add_argument("--" + f.replace("_", "-"), required=True)
    n.add_argument("--cause-status", choices=["confirmed", "suspected"], default="suspected")
    n.add_argument("--prevention-kind", choices=["test", "code", "gate", "process"], required=True)
    n.add_argument("--status", choices=["fixed", "open", "monitoring"], default="open")
    a = ap.parse_args(argv)
    d = load()
    if a.cmd == "brief":
        print("\n".join(brief(a.area, d)) or f"no lessons for '{a.area}' yet")
        return 0
    if a.cmd == "check":
        bad = 0
        for i, ok, why in check(d):
            print(f"{'OK  ' if ok else 'PROC' if ok is None else 'MISS'} {i}: {why}")
            bad += ok is False
        return 1 if bad else 0
    if a.cmd == "repeat":
        les = next((x for x in d["lessons"] if x["id"] == a.id), None)
        if not les:
            print(f"no lesson {a.id}")
            return 1
        les["repeats"].append({"date": dt.date.today().isoformat(), "evidence": a.evidence})
        les["status"] = "open"
        save(d)
        print(f"{a.id}: repeat #{len(les['repeats'])} recorded; status open until the prevention is strengthened")
        return 0
    if a.cmd == "add":
        if any(x["id"] == a.id for x in d["lessons"]):
            print(f"{a.id} exists: record a repeat instead")
            return 1
        unknown = sorted(set(a.areas.split(",")) - AREAS)
        if unknown:
            print(f"unknown area(s) {', '.join(unknown)}: use {', '.join(sorted(AREAS))}")
            return 1
        d["lessons"].append({"id": a.id, "date": dt.date.today().isoformat(), "areas": a.areas.split(","), "title": a.title,
                             "what_happened": a.what, "expected": a.expected, "evidence": a.evidence,
                             "root_cause": {"status": a.cause_status, "text": a.cause}, "correction": a.correction,
                             "prevention": {"kind": a.prevention_kind, "ref": a.prevention_ref}, "measurement": a.measure,
                             "repeats": [], "status": a.status})
        save(d)
        print(f"added {a.id}")
        return 0
    m = metrics(d)
    for k, v in m.items():
        print(f"{k}: {v}")
    for x in d["lessons"]:
        if x["status"] != "fixed":
            print(f"  [{x['status']}] {x['id']}: {x['title']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
