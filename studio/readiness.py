"""Is every booked video ready to upload? (owner, Nov 24, 2026: "organize and see what's missing").

For each item in content/learn/approved_queue.json from today on that isn't uploaded yet: the rendered file exists,
plays at 30 fps, and its last quality check (the .qc.json studio.vice publish writes) passed.

    python -m studio.readiness          # table of every booked item, problems first
    from studio import readiness; readiness.problems(hours=48)   # what studio.doctor warns about
"""
import datetime as dt
import json
import subprocess
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parent.parent
LEARN = ROOT / "content" / "learn"
ET = ZoneInfo("America/New_York")
SUFFIX = {"short": "-short", "news": "-short-news", "tips": "-short-tips", "main": ""}


def _when(day, slot):
    t = dt.datetime.strptime(f"{day} {slot}", "%Y-%m-%d %I:%M %p")
    return t.replace(tzinfo=ET)


def booked():
    """[(when, slug, item, lang, path)] for queue items not uploaded yet, soonest first.

    Dec 23 (upgrade scan round 2 GH-5): one row per LANGUAGE slot. The old either/or skipped the Spanish slot of
    every item that also had an English one, so a missing Spanish render (gta6-skip-time-sleep, Dec 25 12:30 PM)
    reported '0 need work'."""
    q = json.loads((LEARN / "approved_queue.json").read_text())["items"]
    ups = json.loads((LEARN / "uploads.json").read_text())
    upes = json.loads((LEARN / "uploads-es.json").read_text())
    done_en = {(u.get("slug"), u.get("item")) for u in ups.values()}
    done_es = {(u.get("slug"), u.get("item")) for u in (upes.values() if isinstance(upes, dict) else [])}
    now = dt.datetime.now(ET) - dt.timedelta(hours=1)
    out = []
    for i in q:
        slug, item = i.get("slug"), i.get("item", "short")
        suffix = SUFFIX.get(item, "-short")
        slots = [("es", i.get("es"), done_es, f"{slug}{suffix}-es.mp4")]
        if not i.get("es_only"):
            slots.insert(0, ("en", i.get("en"), done_en, f"{slug}{suffix}.mp4"))
        for lang, slot, done, name in slots:
            if not slot or (slug, item) in done:
                continue
            when = _when(*slot)
            if when >= now:
                out.append((when, slug, item, lang, ROOT / "output" / slug / name))
    return sorted(out)


def _review_sha(slug):
    """video_sha256 of the long-form independent review for this slug, or None."""
    try:
        return (json.loads((LEARN / "longform-reviews.json").read_text()).get(slug) or {}).get("video_sha256")
    except (OSError, ValueError):
        return None


def _sha(path):
    import hashlib
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def check(path):
    """'' when ready, else the problem."""
    if not path.exists():
        return "not rendered"
    rate = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=r_frame_rate",
                           "-of", "csv=p=0", str(path)], capture_output=True, text=True).stdout.strip()
    if rate not in ("30/1", "30000/1001"):
        return f"frame rate {rate}"
    qc = path.with_suffix(".qc.json")
    if qc.exists():
        try:
            d = json.loads(qc.read_text())
            if qc.stat().st_mtime >= path.stat().st_mtime - 5 and not d.get("passed", True):
                fails = [c["check"] for c in d.get("checks", []) if c.get("status") == "fail"]
                return "quality check failed: " + ", ".join(fails)
        except (OSError, ValueError):
            pass
    return ""


def check_row(slug, item, path):
    """check() plus, for a long video, whether this exact file is the one the independent review passed
    (Dec 23, GH-5: studio.longform holds any other render for a new review, so say so before the publish run)."""
    msg = check(path)
    if msg or item != "main":
        return msg
    want = _review_sha(slug)
    if not want:
        return "no independent long-form review recorded"
    if _sha(path) != want:
        return f"local render is not the reviewed file (review {want[:12]})"
    return ""


def problems(hours=None):
    rows = booked()
    if hours is not None:
        limit = dt.datetime.now(ET) + dt.timedelta(hours=hours)
        rows = [r for r in rows if r[0] <= limit]
    return [(w, s, it, lang, msg) for w, s, it, lang, p in rows for msg in [check_row(s, it, p)] if msg]


def main():
    rows = booked()
    print(f"# Booked videos not uploaded yet: {len(rows)}\n")
    bad = 0
    for w, s, it, lang, p in rows:
        msg = check_row(s, it, p)
        bad += bool(msg)
        print(f"{'❌' if msg else '✅'} {w:%a %b %d %I:%M %p} {lang.upper()} {it:5} {s}{'  ← ' + msg if msg else ''}")
    print(f"\n{len(rows) - bad} ready, {bad} need work")


if __name__ == "__main__":
    main()
