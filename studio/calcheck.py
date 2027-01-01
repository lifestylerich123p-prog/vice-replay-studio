"""Calendar check for the publishing queue (owner Nov 26, Phase 5 #1: "November 30, 2026, is Monday, not Sunday. Check
the publishing queue for mismatches between calendar dates, weekday labels, time zones and scheduled timestamps").

    python -m studio.calcheck            # queue vs calendar vs gate records (free, no network)
    python -m studio.calcheck --live     # also YouTube's real publishAt for videos the gate marked SCHEDULED

Checks: every slot is a real date with a valid time; future gate-bound slots are plan slots (EN 8:00 AM / 6:00 PM,
ES 12:30 PM / 7:00 PM, + each channel's daily How-To slot from config howto_slots, Dec 23) and the How-To slot holds a
How-To (category "how-to"); the gate's approved slot matches the queue (else the upload would be refused); weekday words
written next to a date in notes ("Sat Nov 28") match the real weekday; ET -> UTC uses America/New_York (DST-safe).
Reports must name weekdays with `label(date)`, never by hand.
"""
import argparse
import datetime as dt
import json
import re
import sys
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parent.parent
ET = ZoneInfo("America/New_York")
QUEUE = ROOT / "content" / "learn" / "approved_queue.json"
# Dec 23 (upgrade scan round 2 TB-1): all 12 months (was Nov-Feb only, so notes from March 2027 went unchecked); the
# year comes from the item's own slot (note_date), not a hard-coded 2026
_MON = ("Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec")
WEEKDAY_NOTE = re.compile(r"\b(Mon|Tue|Wed|Thu|Fri|Sat|Sun)[a-z]*\.? (" + "|".join(_MON) + r") (\d{1,2})\b")
MONTHS = {m: i for i, m in enumerate(_MON, 1)}


def label(date_s):
    """'Mon Nov 30' from '2026-11-30' (use this in every report)."""
    d = dt.date.fromisoformat(date_s)
    return d.strftime("%a %b ") + str(d.day)


def to_utc(date_s, time_s):
    local = dt.datetime.strptime(f"{date_s} {time_s}", "%Y-%m-%d %I:%M %p").replace(tzinfo=ET)
    return local.astimezone(dt.timezone.utc)


def _anchor(it, now):
    """The item's earliest parseable slot date (EN or ES), else today: the date a year-less note is read against."""
    days = []
    for lang in ("en", "es"):
        try:
            days.append(dt.date.fromisoformat(it[lang][0]))
        except (KeyError, TypeError, IndexError, ValueError):
            pass
    return min(days) if days else now.date()


def note_date(mon, day, anchor, year=None):
    """Dec 23 (upgrade scan round 2 TB-1): the real date a note's "Nov 26" means: the candidate in the anchor's year or
    the year before/after nearest the anchor (an item's slot), or in `year` when given. None if it is no real date
    ("Nov 31", or "Feb 29" with no leap year in range)."""
    cands = []
    for y in ((year,) if year else (anchor.year - 1, anchor.year, anchor.year + 1)):
        try:
            cands.append(dt.date(y, mon, day))
        except ValueError:
            pass
    return min(cands, key=lambda c: abs((c - anchor).days)) if cands else None


def _is_howto(slug):
    from . import approvals, howto
    return howto.is_howto_slug(slug, approvals._config_all(), ROOT / "episodes")


def check(queue=None, store=None, now=None, year=None):
    from . import approvals, lanes, trial
    q = queue if queue is not None else json.loads(QUEUE.read_text())
    store = store if store is not None else approvals._load_store()   # Dec 27: damaged records stop here
    now = now or dt.datetime.now(ET)
    problems, rows = [], []
    cfgs = {"en": approvals.auto_cfg("youtube-en"), "es": approvals.auto_cfg("youtube-es")}
    slots = {lang: c["slots"] for lang, c in cfgs.items()}   # Dec 23: routine + How-To slots
    hslots = {lang: list(c.get("howto_slots") or []) for lang, c in cfgs.items()}
    lslots = {lang: list(c.get("lane_slots") or []) for lang, c in cfgs.items()}  # Dec 24: videos without GTA 6
    uploaded = {}
    for lang, f in (("en", "uploads.json"), ("es", "uploads-es.json")):
        try:
            reg = json.loads((ROOT / "content" / "learn" / f).read_text())
        except (OSError, ValueError):
            reg = {}
        uploaded[lang] = {(r.get("slug"), r.get("item", "short")) for r in reg.values()}
    for it in q["items"]:
        key = it.get("item", "short")
        for lang in ("en", "es"):
            s = it.get(lang)
            if not s:
                continue
            where = f"{it['slug']} ({lang})"
            try:
                when = dt.datetime.strptime(f"{s[0]} {s[1]}", "%Y-%m-%d %I:%M %p").replace(tzinfo=ET)
            except (ValueError, TypeError, IndexError):
                problems.append(f"{where}: not a valid date/time {s}")
                continue
            future = when > now
            rec = store.get(approvals.key_of(it["slug"], key, "youtube-es" if lang == "es" else "youtube-en"))
            already = (it["slug"], key) in uploaded[lang]  # uploaded before the gate: YouTube holds its time
            st = cfgs[lang].get("slot_test") or {}  # Dec 31: the old time is a plan slot again after a slot test's last day
            back = bool(st) and s[1] == st.get("old") and str(s[0]) > str(st.get("to"))
            if future and key == "short" and not already and s[1] not in slots[lang] and not back and not (
                    rec and rec.get("state") in ("SCHEDULED", "PUBLISHED")):
                problems.append(f"{where}: {label(s[0])} {s[1]} is not a plan slot ({' / '.join(slots[lang])}); "
                                "the gate will hold it")
            if future and key == "short" and not already and s[1] in hslots[lang] and not (
                    rec and rec.get("state") in ("SCHEDULED", "PUBLISHED")) and not _is_howto(it["slug"]):
                # owner Dec 23 (decision howto-daily-dec23): the How-To slot takes How-To Shorts only
                problems.append(f"{where}: {label(s[0])} {s[1]} is the How-To slot but {it['slug']} is not a How-To "
                                "(episode \"category\": \"how-to\"); the gate will hold it")
            if future and key == "short" and not already and s[1] in slots[lang] and not (
                    rec and rec.get("state") in ("SCHEDULED", "PUBLISHED")) and (
                    lanes.is_lane_slug(it["slug"]) != (s[1] in lslots[lang])) and not trial.is_trial_slug(it["slug"]):  # a test Short: checked below
                problems.append(f"{where}: {label(s[0])} {s[1]} " + (
                    f"{lanes.LANE_ONLY}, but {it['slug']} is about GTA 6" if s[1] in lslots[lang] else
                    f"belongs to GTA 6, but {it['slug']} is a video without GTA 6 (its slot: "
                    f"{' / '.join(lslots[lang]) or 'none configured'})") + "; the gate will hold it")
            at_trial = s[1] in (cfgs[lang].get("trial_slots") or [])
            if at_trial and not trial.in_week(s[0]):  # Dec 31: a test-week time on a later day is not a test slot
                at_trial = False
                if future and key == "short" and not already and not back:
                    problems.append(f"{where}: {label(s[0])} {s[1]} is a time of the test week only; the gate will hold it")
            if future and key == "short" and not already and (at_trial or trial.is_trial_slug(it["slug"])) and not (
                    rec and rec.get("state") in ("SCHEDULED", "PUBLISHED")):  # Dec 29 (test-week-dec29)
                try:
                    tp = trial.problem(json.loads((ROOT / "episodes" / f"{it['slug']}.json").read_text()), s[0], at_trial)
                except (OSError, ValueError):
                    tp = "its episode file can't be read"
                if tp:
                    problems.append(f"{where}: {label(s[0])} {s[1]}: {tp}; the gate will hold it")
            if rec and rec.get("publish") and rec["publish"] != "now" and list(rec["publish"]) != list(s) and \
                    rec.get("state") in ("AUTO_APPROVED", "UPLOADING", "SCHEDULED"):
                problems.append(f"{where}: queue says {label(s[0])} {s[1]} but the gate approved {rec['publish']} "
                                f"({rec['state']}): evaluate again before the upload")
            if future:
                rows.append((when, lang, it["slug"], label(s[0]), s[1], to_utc(*s).strftime("%Y-%m-%d %H:%M UTC")))
        anchor = _anchor(it, now)
        for k, v in it.items():
            if isinstance(v, str):
                for m in WEEKDAY_NOTE.finditer(v):
                    wd, mon, day = m.group(1), MONTHS[m.group(2)], int(m.group(3))
                    d = note_date(mon, day, anchor, year)
                    if d is None:   # Dec 23 (upgrade scan round 2 TB-1): "Mon Nov 31" crashed the whole check
                        problems.append(f"{it['slug']}: note '{m.group(0)}' in \"{k}\": not a real date")
                        continue
                    real = d.strftime("%a")
                    if real != wd[:3]:
                        problems.append(f"{it['slug']}: note '{m.group(0)}' in \"{k}\": {m.group(2)} {day} is a {real}")
    return problems, sorted(rows)


def live(store=None):
    """YouTube's real publishAt for SCHEDULED videos vs the approved slot."""
    from . import approvals
    store = store if store is not None else approvals._load_store()   # Dec 27: damaged records stop here
    out = []
    for k, r in store.items():
        if r.get("state") not in ("SCHEDULED",) or not r.get("video_id") or r.get("publish") in (None, "now"):
            continue
        plat = r.get("platform")
        try:
            if plat == "youtube-es":
                from . import youtube_es as y
                tok = y.token_for(y.config().get("vice-replay-es", {}).get("channel_id"), y.ENV)
            else:
                from .youtube_upload import token
                tok = token()
            from .youtube_upload import req
            v, _ = req("GET", "https://youtube.googleapis.com/youtube/v3/videos?part=status,snippet&id=" + r["video_id"], tok)
        except (SystemExit, Exception) as e:  # noqa: BLE001
            out.append(f"{k}: couldn't read YouTube ({str(e)[:80]})")
            continue
        items = v.get("items") or []
        if not items:
            out.append(f"{k}: video {r['video_id']} not found on YouTube")
            continue
        pa = items[0]["status"].get("publishAt")
        want = to_utc(*r["publish"]).strftime("%Y-%m-%dT%H:%M")
        if not pa and items[0]["status"].get("privacyStatus") == "public":
            # YouTube clears publishAt once a scheduled video goes public: fine if it went live within 30 min of the slot
            went = dt.datetime.fromisoformat(items[0]["snippet"]["publishedAt"].replace("Z", "+00:00"))
            if abs((went - to_utc(*r["publish"])).total_seconds()) <= 1800:
                continue
            out.append(f"{k}: public since {went:%Y-%m-%dT%H:%M} UTC, not at the approved {want} UTC")
            continue
        if not pa or not pa.startswith(want):
            out.append(f"{k}: YouTube publishAt {pa} != approved {want} UTC ({label(r['publish'][0])} {r['publish'][1]} ET)")
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(prog="python -m studio.calcheck")
    ap.add_argument("--live", action="store_true")
    ap.add_argument("--days", type=int, default=7)
    a = ap.parse_args(argv)
    problems, rows = check()
    end = dt.datetime.now(ET) + dt.timedelta(days=a.days)
    from . import approvals
    cf = {"en": approvals.auto_cfg("youtube-en"), "es": approvals.auto_cfg("youtube-es")}
    tag = {"howto": "  [How-To slot]", "lane": "  [without GTA 6]", "trial": "  [test week]"}
    print(f"Next {a.days} days (ET, with UTC):")
    for when, lang, slug, lab, t, utc in rows:
        if when <= end:
            print(f"  {lab} {t:>8} ET  {lang.upper()}  {slug}{tag.get(approvals.slot_kind(t, cf[lang]), '')}  ({utc})")
    if a.live:
        problems += live()
    print("\n".join(["PROBLEMS:"] + [f"  - {p}" for p in problems]) if problems else "calendar OK")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
