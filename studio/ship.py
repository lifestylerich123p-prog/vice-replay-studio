"""One command from episode JSON to finished files (and optionally YouTube), so runs spend tokens on writing, not steps.

    python -m studio.ship episodes/<slug>.json                 # gameplay pull + render everything + check sheet
    python -m studio.ship episodes/<slug>.json --upload all    # ...then upload/schedule (owner approval only!)
    python -m studio.ship episodes/<slug>.json --upload short --now
    python -m studio.ship episodes/<slug>.json --tiktok        # (main chat only) push Shorts to the tiktok-files branch

What it does, skipping anything already up to date:
1. `python -m studio.gameplay` (owner's newest gameplay = Short backgrounds; failures are ignored).
2. Renders the main video (if the episode has segments), every Short, and the Spanish-voice Shorts. Dec 24: a
   Spanish-only episode ("es_only": true) renders only its Spanish Short (the English one is never used), the Spanish
   render is the one that must succeed, and no check sheet, rendercheck or TikTok push looks for an English Short.
3. Writes output/<slug>/check.jpg: the opening frame and every card at a readable size (Dec 28), to be read once
   (captions readable, headlines not clipped, no black bars or black frames). More videos or many cards continue on
   check-2.jpg ...: read every page ship prints. The Spanish renders get check-es.jpg, check-es-2.jpg ... (Dec 23).
3b. Dec 23 (fun-to-watch P7): `python -m studio.rendercheck` on every render this run made (English and Spanish) and on
   any render without a current <video>.watch.json: motion per card, still opening, visible cuts, dead air, bed level,
   renderer code hash. REPORT-ONLY: it prints warnings to read and never stops ship, QC or the gate.
4. Prints a short summary: files, durations, titles, and the TikTok captions.
5. With --upload: runs studio.youtube_upload with the same flags and prints the "COMMENTS TO POST" command.
6. Runs studio.tidy.
"""
import argparse
import fcntl
import json
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent.parent
PY = sys.executable


def run(args, check=False):
    r = subprocess.run(args, cwd=ROOT, capture_output=True, text=True)
    if check and r.returncode:
        sys.exit(f"failed: {' '.join(args)}\n{r.stdout[-1500:]}\n{r.stderr[-1500:]}")
    return r


def duration(p):
    r = run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(p)])
    try:
        return float(r.stdout.strip())
    except ValueError:
        return 0.0


def one_at_a_time(out):
    """Only one render of an episode at a time (Dec 25: two shared a work folder; the first to finish deleted the other's
    cards). A second one waits, then sees the finished files and has nothing to do. The lock ends with the process."""
    out.mkdir(parents=True, exist_ok=True)
    lock = open(out / ".render.lock", "w")
    try:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except BlockingIOError:
        print(f"another render of {out.name} is running: waiting for it", flush=True)
        fcntl.flock(lock, fcntl.LOCK_EX)
    return lock


def stale(out, src):
    return not out.exists() or out.stat().st_mtime < src.stat().st_mtime


TILE = {True: (378, 672), False: (640, 360)}  # upright / wide: big enough to read the lettering (Dec 28: 152 px wide was not)
PAGE = 12       # tiles on one sheet
MOST = 35       # cards shown one by one (three sheets); a longer video gets four moments, and the sheet says so


def card_times(timings, d):
    """The opening frame plus one moment per card, a fifth of a second before the card leaves (a route card lands on its
    last pin at 90%); None when the saved card times are missing, too many, or belong to another render."""
    try:
        ends = [(float(c["start"]), float(c["end"])) for c in timings]
    except (TypeError, KeyError, ValueError):
        return None
    if not 1 <= len(ends) <= MOST or ends[-1][1] > d + 0.5 or ends[-1][1] < d * 0.6:
        return None
    return [0.0] + [round(max(s, min(e + 0.05, d - 0.1)), 2) for s, e in ends]


def video_sheets(video, folder):
    """Readable sheets of one video, a tile per card with its time; [] = no frame could be read."""
    d = duration(video)
    try:
        timings = json.loads(video.with_name(video.stem + ".timings.json").read_text())
    except (OSError, ValueError):
        timings = None
    times, note = card_times(timings, d), "opening + every card"
    if not times:
        times, note = [0.0, d * 0.35, d * 0.65, max(0.0, d - 1.5)], "ONLY 4 MOMENTS, not every card"
    frames = []
    for t in times:
        f = folder / "_frame.jpg"
        f.unlink(missing_ok=True)
        run(["ffmpeg", "-v", "error", "-y", "-ss", f"{t:.2f}", "-i", str(video), "-frames:v", "1", "-q:v", "2", str(f)])
        im = None
        if f.exists():
            im = Image.open(f).convert("RGB")
            im = im.resize(TILE[im.height > im.width])
            f.unlink()
        frames.append((t, im))
    size = next((im.size for _, im in frames if im), None)
    if not size:
        return []
    (w, h), sheets = size, []
    for first in range(0, len(frames), PAGE):
        part = frames[first:first + PAGE]
        cols = min(len(part), 2 if w > h else 4)
        sheet = Image.new("RGB", (cols * w, 20 + -(-len(part) // cols) * (h + 16)), "black")
        draw = ImageDraw.Draw(sheet)
        draw.text((4, 4), f"{video.name}  {d:.0f}s  {note}  {first + 1}-{first + len(part)} of {len(frames)}", fill="yellow")
        for k, (t, im) in enumerate(part):
            x, y = k % cols * w, 20 + k // cols * (h + 16)
            draw.text((x + 4, y + 2), f"{t:.1f}s" + ("" if im else "  NO FRAME"), fill="yellow")
            if im:
                sheet.paste(im, (x, y + 16))
        sheets.append(sheet)
    return sheets


def check_sheet(videos, dest):
    """check.jpg, then check-2.jpg ... when one page isn't enough (several videos, many cards). Returns the pages. Pages of an
    earlier render go first, so an old picture is never read as today's; a video that can't be read is named."""
    for old in [dest, *dest.parent.glob(f"{dest.stem}-[0-9]*{dest.suffix}")]:
        old.unlink(missing_ok=True)
    made = []
    for v in videos:
        sheets = video_sheets(v, dest.parent)
        if not sheets:
            print(f"CHECK SHEET FAILED: {v.name}: no frame could be read, so this video is NOT checked")
        for im in sheets:
            page = dest if not made else dest.with_name(f"{dest.stem}-{len(made) + 1}{dest.suffix}")
            im.save(page, quality=88)
            made.append(page)
    return made


def sheet_line(label, pages, dest, what):
    """What to read, or that there is nothing to read. None = a stand-in made no list (tests): the usual line."""
    if pages is not None and not pages:
        return f"{label}: NONE, nothing was checked"
    return f"{label}: {dest}  ({what})" + "".join(f"\n  + {p}" for p in (pages or [])[1:])


def watch(videos, ep_path=None, check=None):
    """studio.rendercheck on each video, report-only: prints its warnings; any failure is printed, never raised."""
    done = []
    for v in videos:
        try:
            if check is None:
                from .rendercheck import check
            rep = check(v, ep_path)
            note = "; ".join(rep.get("warnings") or []) or "no warnings"
            print(f"WATCH {v.name}: {note}  ({v.with_suffix('.watch.json').name}; report-only)")
            done.append(v)
        except Exception as e:  # noqa: BLE001 - report-only: a measuring problem never stops a render run
            print(f"WATCH {v.name}: rendercheck failed ({type(e).__name__}: {str(e)[:160]}); report-only, ship goes on")
    return done


def needs_watch(v, before):
    """Rendered in this run (new or changed file) or without a .watch.json newer than the video."""
    w = v.with_suffix(".watch.json")
    try:
        mtime = v.stat().st_mtime
        return before.get(v) != mtime or not w.exists() or w.stat().st_mtime < mtime
    except OSError:
        return False


def unneeded_english(v, ep):
    """True for an English Short render of a Spanish-only episode (Dec 24): never rendered, checked or pushed by ship
    (a leftover from an earlier run may still sit in the folder; it is listed, nothing else)."""
    return bool(ep.get("es_only")) and v.name.startswith(f"{ep['slug']}-short") and not v.name.endswith("-es.mp4")


def free_reel_time(q, at, step_min=15):
    """First time at or after `at` that no other unposted, non-campaign item in the Instagram queue holds. The queue
    posts ONE due item per wake-up, so two Reels at the same minute put every later Reel one run behind (Nov 27)."""
    import datetime as dt
    taken = {i.get("at") for i in q if not i.get("posted") and not i.get("campaign")}
    while at.strftime("%Y-%m-%d %H:%M") in taken:
        at += dt.timedelta(minutes=step_min)
    return at


def queue_reels(ep_path, upload_txt, date=None, uploaded=None):
    """Every uploaded Short also goes to Instagram Reels (owner approved Nov 19): add it to
    content/learn/reels_queue.json 5 minutes after its YouTube time and print the wake-ups to schedule. `uploaded`
    (Dec 22, audit PC-4): the items YouTube actually took (output/<slug>/uploaded.json); an "uploading" line whose
    upload then failed queues nothing. Dec 24 (decision brand-lanes-dec24): a video without GTA 6 stays on YouTube; it
    would take one of Instagram's 4 posts a day from a GTA 6 Reel or the daily picture post."""
    import datetime as dt
    import json
    import re
    from zoneinfo import ZoneInfo
    et = ZoneInfo("America/New_York")
    day = dt.date.fromisoformat(date) if date else dt.datetime.now(et).date()
    qf = ROOT / "content" / "learn" / "reels_queue.json"
    q = json.loads(qf.read_text()) if qf.exists() else []
    added = []
    from . import lanes, trial  # Dec 29 (test-week-dec29): a test Short stays on YouTube too, for the same reason
    if lanes.is_lane_slug(Path(ep_path).stem, Path(ep_path).parent) or trial.is_trial_slug(Path(ep_path).stem, Path(ep_path).parent):
        return
    for m in re.finditer(r"uploading (\S+): .*?->\s+(now|\d{1,2}:\d{2} [AP]M)", upload_txt):
        key, when = m.group(1), m.group(2)
        if key in ("main", "replies") or (uploaded is not None and key not in uploaded):
            continue
        if when == "now":
            at = dt.datetime.now(et) + dt.timedelta(minutes=2)
        else:
            at = dt.datetime.combine(day, dt.datetime.strptime(when, "%I:%M %p").time(), et) + dt.timedelta(minutes=5)
        at = free_reel_time(q, at)
        item = {"at": at.strftime("%Y-%m-%d %H:%M"), "episode": str(Path(ep_path).relative_to(ROOT)), "item": key}
        if not any(i.get("episode") == item["episode"] and i.get("item") == key for i in q):
            q.append(item)
            added.append(item["at"])
    if added:
        q.sort(key=lambda i: (i["at"], 0 if i.get("campaign") else 1))
        qf.write_text(json.dumps(q, indent=1, ensure_ascii=False))
        print("REELS QUEUED (schedule a send_later wake-up running `python -m studio.instagram_upload --queue` at each):",
              ", ".join(sorted(added)))


def spanish_ready():
    """Vice Replay en Español is connected (config) and its token is loaded in this session."""
    import os
    cfg = json.loads((ROOT / "config" / "channel.json").read_text())["channels"].get("vice-replay-es", {})
    have = os.environ.get("YT_SPANISH_REFRESH_TOKEN") or os.environ.get("YT_ES_REFRESH_TOKEN")
    return cfg.get("status") == "connected" and cfg.get("channel_id") and have


def upload_spanish(ep_path, a):
    """Owner, Nov 22: "manage both channels" -> one approval also posts the Spanish versions of the approved Shorts
    (same slots) on Vice Replay en Español. Long videos stay English-only. Returns the uploader's exit code."""
    items = [x.strip() for x in a.upload.split(",") if x.strip() and x.strip() not in ("main", "replies")]
    if a.no_es_upload or not items:
        return 0
    if not spanish_ready():
        print("SPANISH: not posted (Spanish channel token not loaded in this session); run "
              f"python -m studio.youtube_es {ep_path} --approve {','.join(items)} later.")
        return 0
    cmd = [PY, "-m", "studio.youtube_es", str(ep_path), "--approve", ",".join(items)]
    for flag, val in (("--date", a.date), ("--at", a.at)):
        if val:
            cmd += [flag, str(val)]
    r = run(cmd)
    lines = [l for l in r.stdout.splitlines() if any(k in l for k in ("uploading", "skip", '"url"', "scheduled_et", "QUOTA", "WAITS"))]
    print("\nSPANISH UPLOAD:\n" + "\n".join(lines))
    if r.returncode:
        print(r.stderr[-1000:])
    return r.returncode


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("episode")
    ap.add_argument("--upload", help="all, or main,short,news,replies,<short id> (owner approval only)")
    ap.add_argument("--now", action="store_true")
    ap.add_argument("--date")
    ap.add_argument("--at")
    ap.add_argument("--title", type=int)
    ap.add_argument("--no-es", action="store_true", help="skip the Spanish-voice Shorts")
    ap.add_argument("--no-es-upload", action="store_true", help="with --upload: don't post the Spanish versions")
    ap.add_argument("--tiktok", action="store_true", help="push the Shorts to the tiktok-files branch (main chat)")
    ap.add_argument("--skip-preflight", metavar="WHY", help="render although the pre-render check fails (logged; the "
                    "publishing gate still runs every check on the rendered file)")
    ap.add_argument("--again", action="store_true", help="render every Short of this episode again even when its script "
                    "did not change (Dec 25: after a fix in the renderer the old file was silently kept)")
    a = ap.parse_args()
    ep_path = (ROOT / a.episode).resolve() if not Path(a.episode).is_absolute() else Path(a.episode)
    ep = json.loads(ep_path.read_text())
    slug = ep["slug"]
    out = ROOT / "output" / slug

    # owner Dec 8 (growth-monetization-dec8): claims and the gate's text checks BEFORE rendering (studio/preflight.py)
    from . import preflight
    block, _adv = preflight.check(ep, ("en",) if a.no_es else ("en", "es"))
    preflight.log(slug, block, skipped=a.skip_preflight if block else None)
    if block and not a.skip_preflight:
        print("PREFLIGHT: not rendering; fix these first (the gate would hold them after the render):")
        for b in block:
            print("-", b)
        sys.exit(2)
    if block:
        print(f"PREFLIGHT: {len(block)} problem(s) skipped ({a.skip_preflight}); the gate will still hold them")

    _lock = one_at_a_time(out)  # noqa: F841 (held until this run ends)
    before = {p: p.stat().st_mtime for p in out.glob("*.mp4")} if out.exists() else {}
    r = run([PY, "-m", "studio.gameplay"])
    print("gameplay:", (r.stdout.strip().splitlines() or ["(nothing new)"])[-1][:120])
    if ep.get("segments") and stale(out / f"{slug}.mp4", ep_path):
        run([PY, "-m", "studio.make_video", str(ep_path)], check=True)
    from . import renderdeps
    es_only = bool(ep.get("es_only"))  # Dec 24: a Spanish-channel-only episode needs no English Short at all
    if es_only and a.no_es:
        print("es_only episode: --no-es leaves no Short to render")
    for lang in ("en", "es"):  # Phase 3 #10: each language against its own inputs (studio/renderdeps.py)
        if not (ep.get("short") or ep.get("shorts")) or (lang == "es" and a.no_es) or (lang == "en" and es_only):
            continue
        sfx = "-es" if lang == "es" else ""
        first, key = ((out / f"{slug}-short{sfx}.mp4", "short") if ep.get("short") else
                      (out / f"{slug}-short-{ep['shorts'][0]['id']}{sfx}.mp4", ep["shorts"][0]["id"]))
        st = renderdeps.status(first, ep, key, lang, ep_path)
        cmd = [PY, "-m", "studio.make_video", str(ep_path), "--short"] + (["--es"] if lang == "es" else [])
        if a.again or renderdeps.needs_render(st):  # the episode's own language must render (English; Spanish for es_only)
            done = run(cmd, check=(lang == ("es" if es_only else "en")))
            if getattr(done, "returncode", 0):  # Dec 28: this used to pass without a word, next to a sheet of the old file
                print(f"RENDER FAILED ({lang.upper()}): any {sfx or 'English'} file below is an OLDER render, not this script\n  "
                      + "\n  ".join((done.stderr or "").strip().splitlines()[-4:]))
        elif st == "stale-package":
            done = run(cmd + ["--meta-only"])
            if getattr(done, "returncode", 0):
                print(f"TITLE/DESCRIPTION REFRESH FAILED ({lang.upper()}): the {sfx or 'English'} .txt below is an OLDER one\n  "
                      + "\n  ".join((done.stderr or "").strip().splitlines()[-4:]))
    for w in out.glob("work*"):
        run(["rm", "-rf", str(w)])

    videos = sorted(p for p in out.glob("*.mp4") if "preview" not in p.name)
    english = [v for v in videos if not v.name.endswith("-es.mp4") and not unneeded_english(v, ep)]
    if english or not es_only:
        pages = check_sheet(english, out / "check.jpg")
    spanish = [v for v in videos if v.name.endswith("-es.mp4")]
    if spanish:
        pages_es = check_sheet(spanish, out / "check-es.jpg")
    print(f"\nFILES ({out.relative_to(ROOT)}):")
    for v in videos:
        note = "  (not needed: Spanish-only episode; not checked)" if unneeded_english(v, ep) else ""
        print(f"- {v.name}  {duration(v):.0f}s{note}")
    if english or not es_only:
        print(sheet_line("CHECK SHEET", pages, out / "check.jpg", "read it once: captions, headlines, black bars"))
    else:
        print("CHECK SHEET: no English render (Spanish-only episode); read the Spanish sheet")
    if spanish:
        print(sheet_line("CHECK SHEET (Spanish)", pages_es, out / "check-es.jpg", "same read for the Spanish renders"))
    watch([v for v in videos if needs_watch(v, before) and not unneeded_english(v, ep)], ep_path)
    for t in sorted(out.glob("*.txt")):
        if t.name in ("tags.txt",):
            continue
        lines = t.read_text().splitlines()
        title = lines[1] if len(lines) > 1 else ""
        print(f"TIKTOK {t.stem}: {title.replace('#Shorts', '').strip()}")

    rc = 0
    if a.upload:
        cmd = [PY, "-m", "studio.youtube_upload", str(ep_path), "--approve", a.upload]
        for flag, val in (("--date", a.date), ("--at", a.at), ("--title", a.title)):
            if val:
                cmd += [flag, str(val)]
        if a.now:
            cmd.append("--now")
        r = run(cmd)
        txt = r.stdout
        summary = [l for l in txt.splitlines() if any(k in l for k in ('"id"', "scheduled_et", "privacy_returned",
                                                                        "uploading", "COMMENTS", "--comment", "!",
                                                                        "BLOCKED", "HOLD", "skip "))]
        print("\nUPLOAD:\n" + "\n".join(summary))
        if r.returncode:
            print(r.stderr[-1500:])
            rc = r.returncode
        try:
            uploaded = set(json.loads((out / "uploaded.json").read_text()))
        except (OSError, ValueError):
            uploaded = set()
        queue_reels(ep_path, txt, a.date, uploaded=uploaded)
        rc = upload_spanish(ep_path, a) or rc

    if a.tiktok:
        shorts = [v for v in videos if "-short" in v.name and not unneeded_english(v, ep)]
        tmp = ROOT.parent / "_tt"
        run(["rm", "-rf", str(tmp)])
        remote = run(["git", "remote", "get-url", "origin"]).stdout.strip()
        subprocess.run(["git", "clone", "-q", "--depth", "1", "-b", "tiktok-files", remote, str(tmp)])
        subprocess.run(["git", "rm", "-q", "-r", "--ignore-unmatch", "v"], cwd=tmp)
        (tmp / "v").mkdir(exist_ok=True)
        for v in shorts:
            subprocess.run(["cp", str(v), str(tmp / "v" / v.name)])
        subprocess.run(["git", "add", "v"], cwd=tmp)
        subprocess.run(["git", "-c", "user.name=Vice Replay", "-c", "user.email=noreply@anthropic.com", "commit", "-qm",
                        f"TikTok files: {slug} (temporary)"], cwd=tmp)
        subprocess.run(["git", "push", "-q", "origin", "tiktok-files"], cwd=tmp, capture_output=True)
        run(["rm", "-rf", str(tmp)])
        print("TIKTOK: pushed", ", ".join(v.name for v in shorts), "to branch tiktok-files (folder v/)")

    run([PY, "-m", "studio.tidy"])
    if rc:  # Dec 22 (audit PC-4): a failed upload is a failed command (studio.spend stops on it)
        sys.exit(rc)


if __name__ == "__main__":
    main()
