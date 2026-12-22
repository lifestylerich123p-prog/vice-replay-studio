"""Claude usage meter (owner Dec 1, "December — final intensive development month": "Measure AI usage and operating
efficiency across each project independently ... Prepare and test a lower-cost operating mode before January").

Deterministic: reads the session transcripts Claude Code writes in this container (~/.claude/projects/**/*.jsonl,
main session + subagents) and sums the `usage` block of every assistant message, by ET day, model and kind
(main / subagent). Nothing is estimated and no prices are invented: the subscription has no per-token bill, so the
report shows tokens, calls and context size per call (the number that grows when routine jobs run inside one long
session).

    python -m studio.usage                 # today + last 7 days, by model and kind
    python -m studio.usage --save          # also writes content/learn/ai-usage.json (daily rollup, no text)
    python -m studio.usage --days 30

Project attribution: every session in this container works on Vice Replay (EN + ES + site). What If Arena runs on the
owner's computer and is measured there, never from here (owner: keep the projects independent).
"""
import argparse
import datetime as dt
import json
from collections import defaultdict
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "content" / "learn" / "ai-usage.json"
PROJECTS = Path.home() / ".claude" / "projects"
ET = ZoneInfo("America/New_York")  # Dec 22 (audit OPS-8): was a fixed UTC-5, an hour wrong from Mar 8, 2027 (EDT)
FIELDS = ("input_tokens", "cache_creation_input_tokens", "cache_read_input_tokens", "output_tokens")


def _files(base=PROJECTS):
    return sorted(Path(base).rglob("*.jsonl")) if Path(base).exists() else []


def scan(base=PROJECTS):
    """{day: {(kind, model): {calls, input_tokens, ...}}} plus per-session totals."""
    days = defaultdict(lambda: defaultdict(lambda: defaultdict(int)))
    seen = set()
    for f in _files(base):
        kind = "subagent" if "subagents" in f.parts else "main"
        try:
            lines = f.open(errors="ignore")
        except OSError:
            continue
        for line in lines:
            if '"usage"' not in line:
                continue
            try:
                d = json.loads(line)
            except ValueError:
                continue
            m = d.get("message") or {}
            u = m.get("usage") if isinstance(m, dict) else None
            if not u or m.get("model") in (None, "<synthetic>"):
                continue
            key = d.get("uuid") or (str(f), d.get("timestamp"))
            if key in seen:  # a message can be written twice (resume, compaction)
                continue
            seen.add(key)
            ts = d.get("timestamp")
            try:
                day = dt.datetime.fromisoformat(ts.replace("Z", "+00:00")).astimezone(ET).date().isoformat()
            except Exception:
                day = "unknown"
            row = days[day][(kind, m["model"])]
            row["calls"] += 1
            for k in FIELDS:
                v = u.get(k)
                if isinstance(v, int):
                    row[k] += v
    return days


def rollup(days):
    out = {}
    for day, rows in sorted(days.items()):
        tot = defaultdict(int)
        by = {}
        for (kind, model), r in rows.items():
            by[f"{kind}:{model}"] = dict(r)
            for k, v in r.items():
                tot[k] += v
        calls = tot["calls"] or 1
        tot["context_per_call"] = round((tot["cache_read_input_tokens"] + tot["cache_creation_input_tokens"]
                                         + tot["input_tokens"]) / calls)
        out[day] = {"total": dict(tot), "by": by}
    return out


def _stored():
    try:
        return json.loads(OUT.read_text()).get("days") or {}
    except (OSError, ValueError):
        return {}


def merge(stored, fresh):
    """Dec 20: a new container only sees its own transcripts, so a save must never drop the days stored before
    (the Dec 20 save replaced 29 stored days with 2). Stored days are kept; a day seen in both keeps the fuller count
    (a fresh container may hold only part of a day)."""
    out = dict(stored or {})
    for day, v in fresh.items():
        old = out.get(day)
        if not old or (v.get("total", {}).get("calls", 0) >= old.get("total", {}).get("calls", 0)):
            out[day] = v
    return dict(sorted(out.items()))


def report(days=7, save=False):
    r = rollup(scan())
    keep = sorted(r)[-days:]
    lines = [f"Claude usage in this container (Vice Replay), last {len(keep)} day(s); tokens, not dollars "
             "(subscription: no per-token bill)"]
    for d in keep:
        t = r[d]["total"]
        lines.append(f"  {d}: {t.get('calls', 0):6} calls | out {t.get('output_tokens', 0):>11,} | context read "
                     f"{t.get('cache_read_input_tokens', 0):>14,} | new context {t.get('cache_creation_input_tokens', 0):>12,}"
                     f" | ~{t.get('context_per_call', 0):,} tokens/call")
        for k, v in sorted(r[d]["by"].items()):
            lines.append(f"      {k:36} {v.get('calls', 0):6} calls, out {v.get('output_tokens', 0):,}")
    if save:
        OUT.write_text(json.dumps({"_note": "Built by python -m studio.usage from local transcripts (usage blocks only, "
                                            "no text). Vice Replay only; What If Arena is measured on its own machine.",
                                   "days": merge(_stored(), r)}, indent=1) + "\n")
        lines.append(f"saved {OUT.relative_to(ROOT)}")
    return "\n".join(lines)


def main(argv=None):
    ap = argparse.ArgumentParser(prog="python -m studio.usage")
    ap.add_argument("--days", type=int, default=7)
    ap.add_argument("--save", action="store_true")
    a = ap.parse_args(argv)
    print(report(a.days, a.save))


if __name__ == "__main__":
    main()
