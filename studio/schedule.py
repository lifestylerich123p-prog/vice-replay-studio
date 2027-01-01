"""Flexible slots (owner Nov 26, Phase 4 #3/#11: "Reserve a flexible scheduling slot for timely, high-potential content.
Allow the scheduling engine to move weaker, unproduced concepts when a verified opportunity appears... Do not interfere
with videos that are already publicly scheduled without a documented reason").

    python -m studio.schedule place <slug> --lang en|es [--within 14] [--priority timely|followup|evergreen|experiment]
        [--free-only]   # Dec 20: take the first EMPTY slot only, never move an existing booking
        [--kind routine|howto]   # Dec 23: howto = the first EMPTY How-To slot (How-To episodes only; never moves
                                 # anything); routine (default) never offers the How-To slot
    python -m studio.schedule swap <slug_a> <slug_b> --lang en|es --kind <why-now> --evidence "..." --why "..."
        # exchange two unpublished slots; max 2 per language per 7 days, one move per item per week; logged

Puts an item into the earliest ROUTINE plan slot (EN 8:00 AM / 6:00 PM, ES 12:30 PM / 7:00 PM; config auto_publish*.slots;
the daily How-To slot, config howto_slots, only through --kind howto and only for a How-To)
that is free, or held by a WEAKER item that can still move: not uploaded (registry), not past the gate into
UPLOADING / SCHEDULED / PUBLISHED, no "pinned": true, not a numbered map-series Short and not already rendered
(owner Phase 4: only unproduced concepts move; Phase 10: never displace approved videos unnecessarily), and weaker = lower priority class or (same class) a category
that's over its content_mix target while the new one is under. The moved item goes to the first free plan slot after
the window, with "moved_by" + reason on it. Never touches an uploaded or scheduled video.
"""
import argparse
import datetime as dt
import json
from pathlib import Path

from . import approvals, mix

ROOT = Path(__file__).resolve().parent.parent
QUEUE = ROOT / "content" / "learn" / "approved_queue.json"
PRIORITY = {"timely": 1, "followup": 2, "evergreen": 3, "experiment": 4, "scheduled": 5}


def _registry(lang):
    try:
        reg = json.loads((ROOT / "content" / "learn" / ("uploads-es.json" if lang == "es" else "uploads.json")).read_text())
    except (OSError, ValueError):
        return set()
    return {(r.get("slug"), r.get("item", "short")) for r in reg.values()}


def _series_member(it):
    """A numbered map Short (studio/mapseries.py): moving it would renumber every later spot."""
    try:
        ep = json.loads((ROOT / "episodes" / f"{it['slug']}.json").read_text())
    except (OSError, ValueError):
        return False
    return ep.get("series") == "Map Spots" or ep.get("spot") is not None or ep.get("spot_es") is not None


def _rendered(it, lang):
    """The item's video for this language is already produced (owner Phase 4: only UNPRODUCED concepts may move)."""
    slug = it["slug"]
    return (ROOT / "output" / slug / f"{slug}-short{'-es' if lang == 'es' else ''}.mp4").exists()


def movable(it, lang, uploaded, store):
    if it.get("pinned") or (it["slug"], it.get("item", "short")) in uploaded:
        return False
    rec = store.get(approvals.key_of(it["slug"], it.get("item", "short"), "youtube-es" if lang == "es" else "youtube-en"))
    # anything that already passed the gate keeps its slot (its approval is bound to it)
    if rec and rec.get("state") in ("AUTO_APPROVED", "UPLOADING", "SCHEDULED", "PUBLISHED"):
        return False
    # Phase 10 (Nov 27: it moved the numbered, rendered tattoo Short #7 to Dec 15): never displace a numbered map Short
    # or a finished video; only weaker, unproduced concepts make way, otherwise the new item takes a free slot
    return not _series_member(it) and not _rendered(it, lang)


def category_of(slug):
    p = ROOT / "episodes" / f"{slug}.json"
    return mix.category(json.loads(p.read_text())) if p.exists() else "experimental"


def is_howto(slug):
    """The episode is a How-To (category, studio/howto.py), read with the gate's own config."""
    from . import howto
    return howto.is_howto_slug(slug, approvals._config_all(), ROOT / "episodes")


def is_lane(slug):
    """A video that isn't about GTA 6 (studio/lanes.py): only its own daily slot (owner Dec 24, brand-lanes-dec24)."""
    from . import lanes
    return lanes.is_lane_slug(slug, ROOT / "episodes")


KINDS_PLACE = ("routine", "howto", "lane")


def place(slug, lang="en", priority="evergreen", within=14, now=None, queue=None, uploaded=None, store=None,
          shares=None, targets=None, write=True, free_only=False, kind="routine"):
    """kind="routine" (default): the routine slots only (a non-How-To never lands in, or is moved into, a How-To slot).
    kind="howto" (owner Dec 23, decision howto-daily-dec23): the How-To slot(s) only, How-To slugs only, the first
    EMPTY one: never moves a booking (place_howto). kind="lane" (owner Dec 24, decision brand-lanes-dec24): the same for
    the daily slot of the videos without GTA 6; they go nowhere else."""
    if kind not in KINDS_PLACE:
        raise ValueError(f"kind must be one of {', '.join(KINDS_PLACE)}")
    if (kind == "lane") != is_lane(slug):
        raise ValueError(f"{slug} is about GTA 6: it can't take the slot of the videos without GTA 6" if kind == "lane" else
                         f"{slug} is a video without GTA 6: book it with --kind lane")
    from . import trial
    if trial.is_trial_slug(slug):  # Dec 29: the gate would refuse it in any slot this command knows
        raise ValueError(f"{slug} is a test-week Short: book it by hand at a `trial_week` time (config/channel.json)")
    now = now or dt.datetime.now(approvals.ET)
    q = queue if queue is not None else json.loads(QUEUE.read_text())
    uploaded = uploaded if uploaded is not None else _registry(lang)
    store = store if store is not None else approvals._load_store()   # Dec 27: damaged records stop here
    cfg = approvals.auto_cfg("youtube-es" if lang == "es" else "youtube-en")
    if kind in ("howto", "lane"):
        return place_howto(slug, lang, within, now, q, uploaded, store, cfg, write, kind)
    # Dec 23: routine slots only (the How-To slot is never offered here, so nothing weaker can land in it)
    slots = cfg.get("routine_slots") or [t for t in cfg["slots"] if t not in (cfg.get("howto_slots") or [])]
    targets = targets or mix.targets()
    if shares is None:
        c = mix.booked(within, now.replace(tzinfo=None))[lang]
        n = sum(c.values()) or 1
        shares = {k: 100 * c.get(k, 0) / n for k in targets}
    item = next((i for i in q["items"] if i["slug"] == slug and i.get("item", "short") == "short"), None)
    if item is None:
        item = {"slug": slug, "item": "short"}
        q["items"].append(item)
    mine_cat, mine_pri = category_of(slug), PRIORITY[priority]
    held = {tuple(i[lang]): i for i in q["items"] if i.get(lang) and i is not item}
    moved = None
    day0 = now.date()
    for d in range(1, within + 1):
        day = (day0 + dt.timedelta(days=d)).isoformat()
        for t in slots:
            other = held.get((day, t))
            if other is None:
                item[lang] = [day, t]
                return _done(q, item, None, write)
            if free_only or not movable(other, lang, uploaded, store):
                # free_only (owner Dec 20 "protect all existing bookings"): take an empty slot, never move a booking
                continue
            o_cat, o_pri = category_of(other["slug"]), PRIORITY.get(other.get("priority", "evergreen"), 3)
            over = shares.get(o_cat, 0) > targets.get(o_cat, 0)
            under = shares.get(mine_cat, 0) < targets.get(mine_cat, 0)
            # weaker: an experiment/low item below us, or a same-or-lower class item whose category is over target
            # while ours is under (booked verified items default to "evergreen")
            weaker = (o_pri >= 4 and o_pri > mine_pri) or (o_pri >= mine_pri and over and (under or o_pri > mine_pri))
            if weaker:
                item[lang] = [day, t]
                moved = other
                # the moved item takes the first free plan slot after the window
                taken = {tuple(i[lang]) for i in q["items"] if i.get(lang)}
                for k in range(within + 1, within + 60):
                    nd = (day0 + dt.timedelta(days=k)).isoformat()
                    free = [s for s in slots if (nd, s) not in taken]
                    if free:
                        other[lang] = [nd, free[0]]
                        other["moved_by"] = (f"{dt.date.today()}: studio.schedule gave {day} {t} to {slug} "
                                             f"({priority}, {mine_cat}); this one is {o_cat}"
                                             f"{' (over target)' if shares.get(o_cat, 0) > targets.get(o_cat, 0) else ''}"
                                             f" and wasn't uploaded yet")
                        break
                return _done(q, item, moved, write)
    raise ValueError(f"no free or movable {lang} slot in the next {within} days")


def place_howto(slug, lang, within, now, q, uploaded, store, cfg, write=True, kind="howto"):
    """The first EMPTY How-To slot (config howto_slots) from tomorrow within `within` days for a How-To slug. Never
    moves or replaces a booking; refuses a non-How-To, an uploaded item and one whose gate approval is bound to the slot
    it holds now. The gate evaluates it at that slot as always (studio.approvals: How-To category + every check).
    kind="lane" (Dec 24): the same for the daily slot of the videos without GTA 6 (place() checked the episode)."""
    name = "How-To slot" if kind == "howto" else "slot for videos without GTA 6"
    hslots = list(cfg.get(f"{kind}_slots") or [])
    if not hslots and kind == "lane":
        raise ValueError(f"no {lang} {name} configured (config/channel.json lane_slots, lanes.on)")
    if not hslots:
        raise ValueError(f"no {lang} How-To slot configured (config/channel.json howto_slots, howto.on)")
    if kind == "howto" and not is_howto(slug):
        raise ValueError(f"{slug} is not a How-To (episode \"category\": \"how-to\" or \"tutorial\"): only How-Tos take the How-To slot; "
                         f"book it with --kind routine")
    if (slug, "short") in uploaded:
        raise ValueError(f"{slug} is already uploaded on the {lang} channel")
    item = next((i for i in q["items"] if i["slug"] == slug and i.get("item", "short") == "short"), None)
    rec = store.get(approvals.key_of(slug, "short", "youtube-es" if lang == "es" else "youtube-en")) or {}
    if item is not None and item.get(lang) and rec.get("state") in ("AUTO_APPROVED", "UPLOADING", "SCHEDULED",
                                                                     "PUBLISHED"):
        raise ValueError(f"{slug} already passed the gate at {item[lang]} ({rec['state']}): its approval is bound to it")
    from . import howto
    # times normalised (review Dec 23: a '12:00 pm' holder was not seen and the slot was double-booked)
    held = {(str(i[lang][0]), howto.norm_time(i[lang][1]) or str(i[lang][1])) for i in q["items"]
            if i.get(lang) and i is not item and len(i[lang]) == 2}
    for d in range(1, within + 1):
        day = (now.date() + dt.timedelta(days=d)).isoformat()
        for t in hslots:
            if (day, t) not in held:
                if item is None:
                    item = {"slug": slug, "item": "short"}
                    q["items"].append(item)
                item[lang] = [day, t]
                return _done(q, item, None, write)
    raise ValueError(f"no free {lang} {name} in the next {within} days (bookings are never moved for one)")


def _done(q, item, moved, write):
    if write:
        raw = QUEUE.read_text()
        QUEUE.write_text(json.dumps(q, ensure_ascii=False, indent=1 if raw.startswith('{\n "') else 2) + "\n")
    return {"placed": item, "moved": moved}


LOG = ROOT / "content" / "learn" / "schedule-log.jsonl"


KINDS = ("patch", "trending-question", "new-location", "hardware-promotion", "limited-event", "search-demand",
         "seasonal", "time-sensitive-guide")
MAX_SWAPS_PER_WEEK = 2  # per language: prevents excessive rearrangement (owner Nov 28)


def _utc(t):
    """Dec 24: the log holds dates with and without a time zone (the Dec 20 missed-slot moves have one) and swap crashed
    comparing them. A date without one was written by a cloud container, whose clock is UTC."""
    return t if t.tzinfo else t.replace(tzinfo=dt.timezone.utc)


def _recent(log, lang, now, days=7):
    out = []
    for e in log:
        try:
            when = dt.datetime.fromisoformat(e["at"])
        except (KeyError, ValueError):
            continue
        if e.get("lang") == lang and _utc(now) - _utc(when) < dt.timedelta(days=days):
            out.append(e)
    return out


def _log_entries():
    if not LOG.exists():
        return []
    return [json.loads(l) for l in LOG.read_text().splitlines() if l.strip()]


def swap(slug_a, slug_b, lang, why, queue=None, uploaded=None, store=None, write=True, now=None, kind=None,
         evidence=None, log=None):
    """Exchange two unpublished items' slots in one language (owner Nov 28: "intelligently reposition unpublished
    evergreen content when justified... log every scheduling change"). Same publishing frequency, no duplicates.
    Refuses: an uploaded item, one already past the gate (AUTO_APPROVED/UPLOADING/SCHEDULED/PUBLISHED: its approval is
    bound to its slot), a numbered map-series Short (would renumber later spots), "pinned": true, an item whose
    episode "expires" before its new slot, a slot already in the past, and an empty reason."""
    if not why or len(why.strip()) < 10:
        raise ValueError("give the reason for the change (--why), it goes into the schedule log")
    if kind is not None and kind not in KINDS:
        raise ValueError(f"--kind must be one of {', '.join(KINDS)}")
    now_ = now or dt.datetime.now()
    recent = _recent(log if log is not None else _log_entries(), lang, now_)
    # the cap counts exchanges only: a missed Short put into an empty slot (kind "missed-slot") displaced nothing
    swaps = [e for e in recent if e.get("swap")]
    if len(swaps) >= MAX_SWAPS_PER_WEEK:
        raise ValueError(f"already {len(swaps)} {lang} swaps in the last 7 days (max {MAX_SWAPS_PER_WEEK}): "
                         "the plan stays stable; wait or make the case in the daily report")
    # one move per item per week counts every kind of move (Dec 24: missed-slot moves were not counted)
    moved = {m["slug"] for e in swaps for m in e["swap"]} | {e["slug"] for e in recent if e.get("slug")}
    for sl in (slug_a, slug_b):
        if sl in moved:
            raise ValueError(f"{sl} already moved in the last 7 days: one move per item per week")
    raw = QUEUE.read_text() if queue is None else None
    q = queue if queue is not None else json.loads(raw)
    uploaded = uploaded if uploaded is not None else _registry(lang)
    store = store if store is not None else approvals._load_store()   # Dec 27: damaged records stop here
    items = {it["slug"]: it for it in q["items"] if isinstance(it.get(lang), list)}
    now = now or dt.datetime.now()
    for slug in (slug_a, slug_b):
        it = items.get(slug)
        if it is None:
            raise ValueError(f"{slug} has no {lang} slot")
        if it.get("pinned") or (slug, it.get("item", "short")) in uploaded:
            raise ValueError(f"{slug} is pinned or already uploaded: it keeps its slot")
        rec = store.get(approvals.key_of(slug, it.get("item", "short"), "youtube-es" if lang == "es" else "youtube-en"))
        if rec and rec.get("state") in ("AUTO_APPROVED", "UPLOADING", "SCHEDULED", "PUBLISHED"):
            raise ValueError(f"{slug} already passed the gate ({rec['state']}): its approval is bound to its slot")
        if _series_member(it):
            raise ValueError(f"{slug} is a numbered map Short: moving it would renumber every later spot")
        if dt.datetime.strptime(it[lang][0] + " " + it[lang][1], "%Y-%m-%d %I:%M %p") <= now.replace(tzinfo=None):
            raise ValueError(f"{slug}'s slot is already in the past")
    a, b = items[slug_a], items[slug_b]
    cfg = approvals.auto_cfg("youtube-es" if lang == "es" else "youtube-en")
    for it, new in ((a, b[lang]), (b, a[lang])):
        # owner Dec 23 (decision howto-daily-dec23): a non-How-To never moves into the How-To slot
        if approvals.slot_kind(new[1], cfg) == "howto" and not is_howto(it["slug"]):
            raise ValueError(f"{it['slug']} is not a How-To: it can't take the How-To slot {new[0]} {new[1]}")
        from . import trial  # Dec 29 (test-week-dec29)
        test = trial.is_trial_slug(it["slug"], ROOT / "episodes")   # Jan 1: kept to test slots below, also without GTA 6
        if not test and (approvals.slot_kind(new[1], cfg) == "lane") != is_lane(it["slug"]):  # Dec 24 (brand-lanes-dec24)
            raise ValueError(f"{it['slug']} can't take {new[0]} {new[1]}: videos without GTA 6 have their own daily slot and "
                             "nothing else goes there")
        if (approvals.slot_kind(new[1], cfg) == "trial") != test:
            raise ValueError(f"{it['slug']} can't take {new[0]} {new[1]}: test Shorts and test-week slots belong together")
    for it, new in ((a, b[lang]), (b, a[lang])):
        try:
            exp = json.loads((ROOT / "episodes" / f"{it['slug']}.json").read_text()).get("expires")
        except (OSError, ValueError):
            exp = None
        if exp and new[0] > exp:
            raise ValueError(f"{it['slug']} expires {exp}, before its new slot {new[0]}")
    old_a, old_b = list(a[lang]), list(b[lang])
    a[lang], b[lang] = old_b, old_a
    entry = {"at": now.isoformat(timespec="minutes"), "lang": lang, "swap": [
        {"slug": slug_a, "from": old_a, "to": old_b}, {"slug": slug_b, "from": old_b, "to": old_a}], "why": why.strip(),
        "kind": kind, "evidence": evidence}
    for it in (a, b):
        it.setdefault("moves", []).append({"at": entry["at"], "lang": lang, "why": why.strip()[:200]})
    if write:
        QUEUE.write_text(json.dumps(q, ensure_ascii=False, indent=1 if raw and raw.startswith('{\n "') else 2) + "\n")
        with LOG.open("a") as f:
            f.write(json.dumps(entry, ensure_ascii=False) + "\n")
    return entry


def main(argv=None):
    ap = argparse.ArgumentParser(prog="python -m studio.schedule")
    sub = ap.add_subparsers(dest="cmd", required=True)
    w = sub.add_parser("swap")
    w.add_argument("slug_a")
    w.add_argument("slug_b")
    w.add_argument("--lang", choices=("en", "es"), default="en")
    w.add_argument("--why", required=True)
    w.add_argument("--kind", choices=KINDS, required=True, help="what makes the moved-earlier item time-sensitive")
    w.add_argument("--evidence", required=True, help="the data behind it: URL, search term + views, patch headline...")
    p = sub.add_parser("place")
    p.add_argument("slug")
    p.add_argument("--lang", choices=("en", "es"), default="en")
    p.add_argument("--priority", choices=list(PRIORITY), default="evergreen")
    p.add_argument("--free-only", action="store_true", help="only an empty slot: never move an existing booking")
    p.add_argument("--within", type=int, default=14)
    p.add_argument("--kind", choices=KINDS_PLACE, default="routine",
                   help="routine (default: routine slots), howto (the How-To slot, How-To episodes only, empty slots only) or "
                        "lane (the daily slot of the videos without GTA 6, empty slots only)")
    a = ap.parse_args(argv)
    if a.cmd in ("swap", "place"):   # owner Dec 20: never book from a checkout behind GitHub main (studio/publock.py)
        from . import publock
        publock.require_fresh(f"python -m studio.schedule {a.cmd}")
    if a.cmd == "swap":
        e = swap(a.slug_a, a.slug_b, a.lang, a.why, kind=a.kind, evidence=a.evidence)
        for m in e["swap"]:
            print(f"{m['slug']} ({a.lang}): {m['from'][0]} {m['from'][1]} -> {m['to'][0]} {m['to'][1]}")
        print(f"logged in {LOG.relative_to(ROOT)}: {e['why']}")
        return
    r = place(a.slug, a.lang, a.priority, a.within, free_only=a.free_only, kind=a.kind)
    print(f"{a.slug} -> {a.lang} {r['placed'][a.lang]}")
    if r["moved"]:
        print(f"moved {r['moved']['slug']} -> {r['moved'][a.lang]} ({r['moved']['moved_by']})")


if __name__ == "__main__":
    main()
