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
METHOD = 2  # 2 = one count per answer (since Dec 28, 2026); days without it were counted per transcript line (too high)
FIELDS = ("input_tokens", "cache_creation_input_tokens", "cache_read_input_tokens", "output_tokens")


def _files(base=PROJECTS):
    return sorted(Path(base).rglob("*.jsonl")) if Path(base).exists() else []


def scan(base=PROJECTS):
    """{day: {(kind, model): {calls, input_tokens, ...}}} plus per-session totals."""
    days = defaultdict(lambda: defaultdict(lambda: defaultdict(int)))
    seen, lines_seen = {}, set()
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
            # Dec 28: one answer is written as several lines (one per text / tool block), each with its own uuid and the
            # SAME usage block; counting lines gave 1.9 to 3.4 times the real use. One answer = one message id.
            line_key = d.get("uuid") or (str(f), d.get("timestamp"))
            if line_key in lines_seen:  # a line can be written twice (resume, compaction)
                continue
            lines_seen.add(line_key)
            key = m.get("id") or line_key
            ts = d.get("timestamp")
            try:
                day = dt.datetime.fromisoformat(ts.replace("Z", "+00:00")).astimezone(ET).date().isoformat()
            except Exception:
                day = "unknown"
            now = {k: u.get(k) for k in FIELDS if isinstance(u.get(k), int)}
            if key in seen:  # later lines of an answer: keep the largest value of each field, add no call
                where, had = seen[key]
                row = days[where[0]][where[1]]
                row["lines"] += 1
                for k, v in now.items():
                    if v > had.get(k, 0):
                        row[k] += v - had.get(k, 0)
                        had[k] = v
                continue
            where = (day, (kind, m["model"]))
            seen[key] = (where, now)
            row = days[day][where[1]]
            row["calls"] += 1
            row["lines"] += 1
            for k, v in now.items():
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
        out[day] = {"total": dict(tot), "by": by, "method": METHOD}
    return out


def _stored():
    try:
        return json.loads(OUT.read_text()).get("days") or {}
    except (OSError, ValueError):
        return {}


def merge(stored, fresh):
    """Dec 20: a new container only sees its own transcripts, so a save must never drop the days stored before
    (the Dec 20 save replaced 29 stored days with 2). Stored days are kept; a day seen in both keeps the fuller count
    (a fresh container may hold only part of a day). Dec 28: a stored day without "method" was counted per line, so it is
    compared with the fresh LINE count: same coverage = the corrected day replaces it; otherwise it stays, marked."""
    out = dict(stored or {})
    for day, v in fresh.items():
        old = out.get(day)
        same = "calls" if not old or old.get("method") == v.get("method") else "lines"
        if not old or (v.get("total", {}).get(same, 0) >= old.get("total", {}).get("calls", 0)):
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
                                            "no text). Vice Replay only; What If Arena is measured on its own machine. Days without "
                                            "method 2 were counted per transcript line: too high (1.9 to 3.4 times on the "
                                            "days that could be recounted); never compare them with method 2 days.",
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
