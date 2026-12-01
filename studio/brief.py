"""Session recovery brief (owner Dec 1, Autonomy 2.0 #4: "Every new Claude session and scheduled worker must recover:
permanent instructions, current production state, existing permissions, active holds, current financial limits,
previously completed tasks, pending work, recent corrections, next publishing slots, available research
opportunities").

Run at every session start by the SessionStart hook in .claude/settings.json (after studio.decisions --brief, which
prints the owner's standing decisions). Deterministic and local: no API calls, no tokens spent on rediscovery.

    python -m studio.brief
"""
import datetime as dt
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LEARN = ROOT / "content" / "learn"
ET = dt.timezone(dt.timedelta(hours=-5))


def _load(p, default):
    try:
        return json.loads(Path(p).read_text())
    except (OSError, ValueError):
        return default


def lines(root=ROOT, now=None):
    from . import safety, tasks
    learn = root / "content" / "learn"
    now = now or dt.datetime.now(ET)
    out = [f"STATE BRIEF {now:%a %b %d %I:%M %p} ET (python -m studio.brief; start of every session)"]
    s = safety.stop_state(learn / "emergency-stop.json")
    out.append("- EMERGENCY STOP ON: " + str(s.get("why")) if s.get("stopped") else "- emergency stop: off")
    cfg = _load(root / "config" / "channel.json", {})
    for key, plat in (("auto_publish", "EN"), ("auto_publish_es", "ES")):
        c = cfg.get(key) or {}
        out.append(f"- {plat} auto-publish: {'on' if c.get('on') else 'OFF'}"
                   + (f" (paused: {c.get('paused_reason')})" if c.get("paused_reason") else "")
                   + f", max {c.get('max_per_day', 2)}/day")
    q = _load(learn / "approved_queue.json", {"items": []})
    appr = _load(learn / "approvals.json", {})
    slots, holds = [], []
    today = now.strftime("%Y-%m-%d")
    for it in q.get("items", []):
        for lang in ("en", "es"):
            if it.get(lang) and it[lang][0] >= today:
                plat = "youtube-es" if lang == "es" else "youtube-en"
                st = (appr.get(f"{it['slug']}:{it.get('item', 'short')}:{plat}") or {}).get("state", "booked")
                when = f"{it[lang][0]} {_t(it[lang][1])}"
                if when >= now.strftime("%Y-%m-%d %H:%M"):
                    slots.append((it[lang][0], _t(it[lang][1]), lang.upper(), it["slug"], st))
            h = it.get(f"{lang}_held")
            if isinstance(h, dict) and h.get("slot", ["0"])[0] >= today:
                holds.append(f"{h['slot'][0]} {h['slot'][1]} {lang.upper()} {it['slug']}: {h.get('why', '')[:70]}")
    slots.sort()
    out.append("- next slots: " + "; ".join(f"{d[5:]} {t} {l} {s} [{st}]" for d, t, l, s, st in slots[:6]))
    if holds:
        out.append(f"- held ({len(holds)}): " + " | ".join(holds[:4]) + (" ..." if len(holds) > 4 else ""))
    pend = tasks.pending(path=learn / "task-ledger.json")
    out.append(f"- unfinished tasks: {len(pend)}" + ("".join(f"\n    {t.get('status')}: {k}" for k, t in pend[:6])))
    corr = [json.loads(x) for x in (learn / "corrections-log.jsonl").read_text().splitlines() if x.strip()] \
        if (learn / "corrections-log.jsonl").exists() else []
    if corr:
        out.append("- recent corrections: " + "; ".join(f"{c.get('fact')} -> {str(c.get('to'))[:50]}" for c in corr[-3:]))
    cred = [json.loads(x) for x in (learn / "credits.jsonl").read_text().splitlines() if x.strip()] \
        if (learn / "credits.jsonl").exists() else []
    if cred:
        c = cred[-1]
        out.append(f"- Everygen: {c.get('remaining')} credits (read {str(c.get('t'))[:16]}Z); additional spending $0")
    todo = root / "docs" / "OWNER-TODO.md"
    if todo.exists():
        n = len(re.findall(r"^#{2,3} \d+\.", todo.read_text(), re.M))
        out.append(f"- owner checklist: docs/OWNER-TODO.md ({n} numbered items); continuity: docs/CONTINUITY.md section 8")
    opp = sorted((root / "content" / "research").glob("*/opportunities-*.md"))
    if opp:
        out.append("- latest research: " + ", ".join(str(p.relative_to(root)) for p in opp[-2:]))
    out.append("- rule: don't redo finished work (python -m studio.tasks pending); wake-ups: python -m studio.wakeup")
    return out


def _t(s):
    try:
        return dt.datetime.strptime(s, "%I:%M %p").strftime("%H:%M")
    except ValueError:
        return s


def main():
    print("\n".join(lines()))


if __name__ == "__main__":
    main()
