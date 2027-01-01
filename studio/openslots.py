"""Which publishing slots ahead hold no booked Short (owner Dec 27, decision full-autonomy-dec27).

    python -m studio.openslots                 # the next 21 days, EN and ES
    python -m studio.openslots --days 28 --lang es
    python -m studio.openslots --check         # exit 1 when a routine or How-To slot in the window is empty

Why: on Dec 27 routine slots were empty from Jan 13 and no scheduled job looked further than tomorrow (`calcheck` said
"calendar OK", `reserve list` counts unbooked spares as if they were placed). Local files only, writes nothing. An empty
slot is a reason to book a qualified reserve or to make a verified Short, never a reason for weak content.
"""
import argparse
import datetime as dt
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DAYS, LANE_DAYS = 21, 21
KINDS = (("routine", "routine_slots"), ("How-To", "howto_slots"), ("without GTA 6", "lane_slots"))


def gaps(items, today, cfg_by_lang, days=DAYS, lane_days=LANE_DAYS):
    """[(date iso, time, lang, kind)] empty slots from tomorrow on, soonest date first. Pure."""
    from .approvals import time_on
    test = {l: cfg_by_lang.get(l, {}).get("slot_test") for l in ("en", "es")}
    taken = {(l, i[l][0], time_on(i[l][0], i[l][1], test[l])) for i in items for l in ("en", "es")
             if isinstance(i.get(l), (list, tuple)) and len(i[l]) >= 2 and i.get("item", "short") == "short"
             and not (l == "en" and i.get("es_only"))}
    out = []
    for k in range(1, max(days, lane_days) + 1):
        day = (today + dt.timedelta(days=k)).isoformat()
        for lang in ("en", "es"):
            for kind, key in KINDS:
                if k <= (lane_days if key == "lane_slots" else days):
                    at = [time_on(day, t, test[lang]) for t in cfg_by_lang.get(lang, {}).get(key) or []]
                    out += [(day, t, lang, kind) for t in at if (lang, day, t) not in taken]
    return out


def lines(rows, days=DAYS, lane_days=LANE_DAYS):
    """One line per language and kind that has a gap: how many, the first date."""
    out = []
    for lang in ("en", "es"):
        for kind, key in KINDS:
            mine = [r for r in rows if r[2] == lang and r[3] == kind]
            if mine:
                n = lane_days if key == "lane_slots" else days
                out.append(f"{lang.upper()} {kind}: {len(mine)} empty slot(s) in the next {n} days, first {mine[0][0]} {mine[0][1]}")
    return out


def now_gaps(days=DAYS, lane_days=LANE_DAYS, root=ROOT):
    from . import approvals
    items = json.loads((Path(root) / "content" / "learn" / "approved_queue.json").read_text())["items"]
    return gaps(items, dt.datetime.now(approvals.ET).date(),
                {"en": approvals.auto_cfg("youtube-en"), "es": approvals.auto_cfg("youtube-es")}, days, lane_days)


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--days", type=int, default=DAYS)
    p.add_argument("--lane-days", type=int, default=LANE_DAYS)
    p.add_argument("--lang", choices=("en", "es"))
    p.add_argument("--check", action="store_true")
    a = p.parse_args(argv)
    rows = [r for r in now_gaps(a.days, a.lane_days) if not a.lang or r[2] == a.lang]
    for l in lines(rows, a.days, a.lane_days) or ["No empty slot in the window"]:
        print(l)
    for day, t, lang, kind in rows:
        print(f"  {day} {t} {lang.upper()} {kind}")
    return int(a.check and any(r[3] != "without GTA 6" for r in rows))


if __name__ == "__main__":
    raise SystemExit(main())
