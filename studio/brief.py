"""Session recovery brief (owner Dec 1, Autonomy 2.0 #4: "Every new Claude session and scheduled worker must recover:
permanent instructions, current production state, existing permissions, active holds, current financial limits,
previously completed tasks, pending work, recent corrections, next publishing slots, available research
opportunities").

Run at every session start, including after a context compaction, by the SessionStart hook in .claude/settings.json
and, for sessions rooted in the folder above the repos (the main control chat), by the one tools/install_session_hooks.py
writes there (after studio.decisions --brief, which prints the owner's standing decisions). Deterministic and local: no
API calls, no tokens spent on rediscovery.

Owner Dec 5 ("protected against context compaction"): permissions, spending limits, security rules and quality gates come
from files and code gates, never from conversation history; `--save` keeps docs/STATE.md (completed work, pending tasks,
blockers, next actions) for anyone reading the repo, refreshed by the nightly prep and the 1:05 PM report.

    python -m studio.brief            # the short brief (session start)
    python -m studio.brief --save     # also rewrite docs/STATE.md
"""
import datetime as dt
import json
import re
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parent.parent
LEARN = ROOT / "content" / "learn"
ET = ZoneInfo("America/New_York")  # Dec 22 (audit OPS-8): was a fixed UTC-5, an hour wrong from Mar 8, 2027 (EDT)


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
    hslots, lslots = howto_slots(cfg), lane_slots(cfg)
    for key, plat in (("auto_publish", "EN"), ("auto_publish_es", "ES")):
        c = cfg.get(key) or {}
        hs = hslots[plat.lower()]
        out.append(f"- {plat} auto-publish: {'on' if c.get('on') else 'OFF'}"
                   + (f" (paused: {c.get('paused_reason')})" if c.get("paused_reason") else "")
                   + f", max {c.get('max_per_day', 2)}/day"
                   # owner Dec 23 (decision howto-daily-dec23): the daily How-To slot, on top of the routine cap
                   + (f" + {howto_per_day(cfg)} How-To at {' / '.join(hs)}" if hs else "")
                   # owner Dec 24 (decision brand-lanes-dec24): the daily video without GTA 6, a slot of its own
                   + (f" + 1 without GTA 6 at {' / '.join(lslots[plat.lower()])}" if lslots[plat.lower()] else ""))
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
                    tag = " How-To" if it[lang][1] in hslots[lang] else " no-GTA-6" if it[lang][1] in lslots[lang] else ""
                    slots.append((it[lang][0], _t(it[lang][1]), lang.upper() + tag, it["slug"], st))
            h = it.get(f"{lang}_held")
            if isinstance(h, dict) and h.get("slot", ["0"])[0] >= today:
                holds.append(f"{h['slot'][0]} {h['slot'][1]} {lang.upper()} {it['slug']}: {h.get('why', '')[:70]}")
    slots.sort()
    out.append("- next slots: " + "; ".join(f"{d[5:]} {t} {l} {s} [{st}]" for d, t, l, s, st in slots[:6]))
    if holds:
        out.append(f"- held ({len(holds)}): " + " | ".join(holds[:4]) + (" ..." if len(holds) > 4 else ""))
    try:  # rolling reserve minimum (owner Dec 8 'Growth phase'): the last full check (2:37 PM job) when fresh, else the fast count labelled unchecked
        from . import reserve
        if root == ROOT:
            out.append("- " + reserve.brief_line(root))
            out.append("- " + reserve.howto_brief_line(root))  # Dec 23 (howto-daily-dec23): How-To reserves vs minimum
            out.append("- " + reserve.runway_line(root))  # Dec 23 (upgrade scan RUNWAY-1): days of cover + first gap
    except Exception as e:  # the brief never fails
        out.append(f"- reserves: unavailable ({type(e).__name__})")
    # Dec 23 (round 2 review, F5): how many of the next 7 days' booked + reserve Shorts the GitHub backup could re-check
    # itself (rehearsal host readability); "unavailable" when content/learn/backup-access.json is missing; never raises
    try:
        from . import reserve
        out.append("- " + reserve.backup_checkable_line(root, now))
    except Exception as e:  # the brief never fails
        out.append(f"- backup-checkable: unavailable ({type(e).__name__})")
    try:  # weekly growth targets (owner Dec 8 'Growth-phase strategy accepted' #6; studio.targets)
        if root == ROOT:
            from . import targets
            out.append("- " + targets.brief_line())
    except Exception as e:  # the brief never fails
        out.append(f"- weekly targets: unavailable ({type(e).__name__})")
    try:  # Dec 23 (decision pc-coverage-dec23): GTA 6 on PC, from the nightly patchwatch read
        out.append("- " + pc_line(root, now))
    except Exception as e:  # the brief never fails
        out.append(f"- PC status: unavailable ({type(e).__name__})")
    pend = tasks.pending(path=learn / "task-ledger.json")
    out.append(f"- unfinished tasks: {len(pend)}" + ("".join(f"\n    {t.get('status')}: {k}" for k, t in pend[:6])))
    corr = [json.loads(x) for x in (learn / "corrections-log.jsonl").read_text().splitlines() if x.strip()] \
        if (learn / "corrections-log.jsonl").exists() else []
    if corr:
        out.append("- recent corrections: " + "; ".join(f"{c.get('fact')} -> {str(c.get('to'))[:50]}" for c in corr[-3:]))
    # Dec 23 (upgrade scan round 2 DH-5): the last reading was printed as a plain balance ("56 credits", 15 days old,
    # across a plan reset); now VERIFIED/UNVERIFIED with its date, as CLAUDE.md requires. Local only: credits.summary()
    # would fetch the claim ledger (git, retries ~30 s), longer than the SessionStart hook's timeout.
    try:
        if (learn / "credits.jsonl").exists():
            from . import credits
            out.append(f"- {credits.brief_line(credits.snapshots(learn / 'credits.jsonl'), now)}; additional spending $0")
    except Exception as e:  # the brief never fails
        out.append(f"- Everygen: unavailable ({type(e).__name__})")
    todo = root / "docs" / "OWNER-TODO.md"
    if todo.exists():
        n = len(re.findall(r"^#{2,3} \d+\.", todo.read_text(), re.M))
        out.append(f"- owner checklist: docs/OWNER-TODO.md ({n} numbered items); continuity: docs/CONTINUITY.md section 8")
    opp = sorted((root / "content" / "research").glob("*/opportunities-*.md"))
    if opp:
        out.append("- latest research: " + ", ".join(str(p.relative_to(root)) for p in opp[-2:]))
    try:  # Dec 22 (audit OPS-1, OPS-4): a missing paid-call hook or an empty private denylist is said, never silent
        if root == ROOT:
            warn = rails(root)
            if warn:
                out.append("- WARNING safety rails: " + "; ".join(warn))
    except Exception as e:  # the brief never fails
        out.append(f"- safety rails: unchecked ({type(e).__name__})")
    out.append("- rule: don't redo finished work (python -m studio.tasks pending); wake-ups: python -m studio.wakeup")
    return out


def pc_line(root=ROOT, now=None):
    """Dec 23 (decision pc-coverage-dec23): one line from the 2:04 AM read of Rockstar's GTA VI page and the Xbox Store
    (studio.patchwatch, saved as content/learn/patches.json["pc"]). Only what that read found: no record, an unreadable
    file, a failed read or an unknown status say "unavailable", never a remembered or typed value. A read older than
    yesterday is marked with its age; after 3:00 AM ET, a read from before tonight's 2:04 AM run says that run's read
    is missing (Dec 23 review: a missed night went unflagged until it was 2 days old). Leads from the official pages
    and tonight's new headline leads are counted (never facts: python -m studio.patchwatch prints them)."""
    now = now or dt.datetime.now(ET)
    now = now.replace(tzinfo=ET) if now.tzinfo is None else now.astimezone(ET)
    store = _load(Path(root) / "content" / "learn" / "patches.json", {})
    rec = store.get("pc") if isinstance(store, dict) else None
    if not isinstance(rec, dict) or not rec.get("status"):
        return "PC status: unavailable (no patchwatch PC read in content/learn/patches.json)"
    day = str(rec.get("checked") or "")[:10]
    try:
        age = (now.date() - dt.date.fromisoformat(day)).days
    except ValueError:
        return "PC status: unavailable (the PC read has no valid date)"
    old = f", {age} d old: python -m studio.patchwatch" if age > 1 else ""
    if not old and _missed_nightly(rec.get("checked"), age, now):
        old = ", missed tonight's 2:04 AM read: python -m studio.patchwatch"
    n_page = len(rec["leads"]) if isinstance(rec.get("leads"), list) else 0
    n_head = len(rec["headline_leads"]) if isinstance(rec.get("headline_leads"), list) else 0
    counts = [f"{n_page} official-page"] * bool(n_page) + [f"{n_head} headline (not facts)"] * bool(n_head)
    leads = f"; leads to verify: {', '.join(counts)}" if counts else ""
    st = rec["status"]
    if st == "no change":
        return f"PC status: no change (read {day}{old}){leads}"
    if st == "change":
        what = "; ".join(str(c) for c in rec.get("changes") or [])[:160]
        return (f"PC status: CHANGE (read {day}{old}): {what} -> re-read the official pages (docs/GTA6-PC-READINESS.md)"
                + leads)
    if st == "unavailable":
        last = rec.get("last_ok") if isinstance(rec.get("last_ok"), dict) else {}
        return (f"PC status: unavailable (tried {day}{old})"
                + (f"; last complete read {last['date']}: {last.get('status')}" if last.get("date") else "") + leads)
    return f"PC status: unavailable (unknown status {str(st)[:30]!r})"


def _missed_nightly(checked, age, now):
    """True after 3:00 AM ET when the newest PC read is older than tonight's 2:04 AM nightly-prep run. A read stamped
    with a day only counts as missed from the next day (its time is unknown)."""
    if now < now.replace(hour=3, minute=0, second=0, microsecond=0):
        return False  # tonight's run may still be going
    try:
        when = dt.datetime.fromisoformat(str(checked)) if len(str(checked)) > 10 else None
    except ValueError:
        when = None
    if when is None:
        return age >= 1
    when = when.replace(tzinfo=ET) if when.tzinfo is None else when.astimezone(ET)
    return when < now.replace(hour=2, minute=4, second=0, microsecond=0)


def rails(root=ROOT):
    """Machine-local protections that live outside git: the parent folder's hooks (tools/install_session_hooks.py) and
    the private denylist (studio.guard). Returns problems, [] when both are in place."""
    import importlib.util
    from . import guard
    spec = importlib.util.spec_from_file_location("install_session_hooks", root / "tools" / "install_session_hooks.py")
    ish = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(ish)
    out = []
    probs = ish.installed(repo=root)
    if probs:
        out.append(f"{root.parent}/.claude/settings.json: {', '.join(probs)} (fix: python3 tools/install_session_hooks.py)")
    if not guard._denylist():
        out.append("private denylist EMPTY: exact private values are NOT checked before commits/pushes (restore "
                   "~/.config/vice-replay/denylist.txt or set VR_PRIVATE_DENYLIST_VALUES)")
    return out


def lane_slots(cfg):
    """{lang: [daily slot of the videos without GTA 6]} (studio/lanes.py); [] when off or unreadable."""
    try:
        from . import lanes
        return {lang: lanes.lane_slots(lang, cfg) for lang in ("en", "es")}
    except Exception:  # noqa: BLE001 - the brief never fails
        return {"en": [], "es": []}


def howto_slots(cfg):
    """{lang: [How-To slot times]} from the config's How-To block (studio/howto.py); [] when off or unreadable."""
    try:
        from . import howto
        out = {}
        for lang, key in (("en", "auto_publish"), ("es", "auto_publish_es")):
            routine = (cfg.get(key) or {}).get("slots") or []
            out[lang] = [t for t in howto.howto_slots(lang, cfg) if t not in routine]
        return out
    except Exception:  # noqa: BLE001 - the brief never fails
        return {"en": [], "es": []}


def howto_per_day(cfg):
    try:
        from . import howto
        return howto.settings(cfg)["per_day"]
    except Exception:  # noqa: BLE001
        return 1


def _t(s):
    try:
        return dt.datetime.strptime(s, "%I:%M %p").strftime("%H:%M")
    except ValueError:
        return s


SOURCES_OF_TRUTH = [
    ("standing owner decisions (versioned)", "config/decisions.json -> python -m studio.decisions --brief"),
    ("publishing switch, slots, daily limits", "config/channel.json (auto_publish, auto_publish_es)"),
    ("publishing gate, 10 conditions", "studio/approvals.py (+ studio.vice publish QA)"),
    ("duplicate-post guard", "studio/postguard.py + content/learn/uploads*.json + approvals.json states"),
    ("spending ($0) and paid-call claims", "config/budgets.json + studio/everygen_claim.py (PreToolUse hook)"),
    ("security: pushes and secrets", "python -m studio.release (tests, studio.guard, checks) + .githooks"),
    ("source rules for every claim", "content/learn/source-policy.json -> studio.sources"),
    ("bookings and holds", "content/learn/approved_queue.json"),
    ("owner decisions waiting", "docs/OWNER-TODO.md"),
]


def _jsonl(p, n):
    try:
        rows = [json.loads(x) for x in Path(p).read_text().splitlines() if x.strip()]
    except (OSError, ValueError):
        return []
    return rows[-n:]


def state_md(root=ROOT, now=None):
    """docs/STATE.md: the brief plus completed work, every hold, pending owner decisions and next actions."""
    now = now or dt.datetime.now(ET)
    learn = root / "content" / "learn"
    out = [f"# Vice Replay state (generated {now:%Y-%m-%d %I:%M %p} ET by `python -m studio.brief --save`; do not edit)",
           "",
           "Recovery after a restart or context compaction: `python -m studio.decisions --brief && python -m studio.brief`",
           "(the SessionStart hook runs both). Nothing below grants a permission: permissions, spending limits, security rules",
           "and quality gates live only in these files and code gates, never in conversation history:", ""]
    out += [f"- {what}: {where}" for what, where in SOURCES_OF_TRUTH]
    out += ["", "## Now", ""] + lines(root, now)[1:]
    out += ["", "## Completed recently (content/learn/ops-alerts.jsonl)", ""]
    for r in reversed(_jsonl(learn / "ops-alerts.jsonl", 10)):
        out.append(f"- {str(r.get('at', ''))[:16]} {r.get('by', '?')} · {r.get('job', '')}: {str(r.get('what', ''))[:220]}")
    out += ["", "## Blockers and holds (content/learn/approved_queue.json, approvals.json)", ""]
    q = _load(learn / "approved_queue.json", {"items": []})
    appr = _load(learn / "approvals.json", {})
    today = now.strftime("%Y-%m-%d")
    for it in q.get("items", []):
        for lang in ("en", "es"):
            h = it.get(f"{lang}_held")
            if isinstance(h, dict) and (h.get("slot") or ["0"])[0] >= today:
                out.append(f"- HELD {lang.upper()} {it['slug']} (place {' '.join(h['slot'])}): {str(h.get('why', ''))[:300]}")
            if it.get(lang) and it[lang][0] >= today:
                plat = "youtube-es" if lang == "es" else "youtube-en"
                r = appr.get(f"{it['slug']}:{it.get('item', 'short')}:{plat}") or {}
                if r.get("state") == "BLOCKED":
                    out.append(f"- BLOCKED {lang.upper()} {it['slug']} ({' '.join(it[lang])}): {'; '.join(r.get('blockers') or [])[:200]}")
    out += ["", "## Pending", ""]
    from . import tasks
    pend = tasks.pending(path=learn / "task-ledger.json")
    out.append(f"- unfinished tasks: {len(pend)}" + "".join(f"; {t.get('status')}: {k}" for k, t in pend[:10]))
    todo = root / "docs" / "OWNER-TODO.md"
    rows, on = [], False
    for ln in (todo.read_text().splitlines() if todo.exists() else []):  # only the "| # | Decision |" table
        on = ("| # | Decision" in ln) or (on and ln.startswith("|"))
        m = re.match(r"^\| (\d+) \| ([^|]+)\|", ln) if on else None
        if m:
            rows.append(m.groups())
    if rows:
        out.append("- owner decisions waiting (docs/OWNER-TODO.md): " + "; ".join(f"#{n} {t.strip()[:60]}" for n, t in rows))
    out += ["", "## Next actions", "",
            "- publishing: the slots above publish only if studio/approvals.py passes at the 3:45 AM run (worker); "
            "facts re-checked by the 2:04 AM nightly prep",
            "- every scheduled job, its owner session and time: docs/AUTOMATION.md and docs/OPS-JOBS.md",
            "- before research: `python -m studio.sources lookup <words>` (reuse verified claims) and "
            "`python -m studio.tasks pending` (don't redo finished work)"]
    return "\n".join(out) + "\n"


def main(argv=None):
    import sys
    argv = sys.argv[1:] if argv is None else argv
    print("\n".join(lines()))
    if "--save" in argv:
        (ROOT / "docs" / "STATE.md").write_text(state_md())
        print("saved docs/STATE.md")


if __name__ == "__main__":
    main()
