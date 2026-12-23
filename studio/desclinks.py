"""Description links vs the website (Dec 23, upgrade scan WEB-VLINK-2): every vicereplay.com link in the rendered
description of a video booked in the next 72 h must be a page on the site before the 3:45 AM run uploads it. English:
the rendered .txt (what studio.youtube_upload sends). Spanish Shorts: the text studio.youtube_es builds from the episode
(youtube_es.final_description), since the rendered -es.txt is only the TikTok/Instagram caption.

Dec 22: four Spanish Shorts booked Dec 29-30 carried /v/<slug>-es/ links that 404 on the live site: the bookings came
after the last site publish, and nothing compared a description's links with the site. This is a warning only (studio.
doctor + studio.cycle); the gate is unchanged and the Short still publishes at its slot. The site is published from the
main chat (python -m studio.release site), so the warning says by when.

    python -m studio.desclinks              # booked items in the next 72 h
    python -m studio.desclinks --hours 168

A link counts as published when its file (<path>/index.html) is on the site checkout's origin/main (what GitHub Pages
serves); a checkout without git counts its files. No site checkout = "n/a" (never a pass, never a failure). No HTTP.
"""
import argparse
import datetime as dt
import json
import os
import re
import subprocess
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parent.parent
ET = ZoneInfo("America/New_York")
HOURS = 72
UPLOAD_RUN = (3, 45)  # the daily upload run (studio.spend upload), ET
# Dec 23 (review): scheme-less mentions ('vicereplay.com/regalos.') count too; trailing sentence punctuation is not path
URL = re.compile(r"(?<![\w.-])(?:https?://)?(?:www\.)?vicereplay\.com(/[^\s<>\"')\]]*)?", re.I)


def site_dir(root=ROOT):
    return Path(os.environ.get("VICEREPLAY_SITE") or Path(root).parent / "vicereplay-site")


def page_file(path):
    """'/v/x/' -> 'v/x/index.html', '' or '/' -> 'index.html', '/mapa' -> 'mapa/index.html', '/og/a.webp' -> itself."""
    path = re.split(r"[?#]", path or "/", maxsplit=1)[0].strip("/")
    if not path:
        return "index.html"
    return path if "." in path.rsplit("/", 1)[-1] else path + "/index.html"


def _slot(x):
    return dt.datetime.strptime(f"{x[0]} {x[1]}", "%Y-%m-%d %I:%M %p").replace(tzinfo=ET)


def upload_at(slot, horizon_h):
    """The first daily upload run (3:45 AM ET) whose horizon reaches the slot (studio.spend.due)."""
    t = slot - dt.timedelta(hours=horizon_h)
    run = t.replace(hour=UPLOAD_RUN[0], minute=UPLOAD_RUN[1], second=0, microsecond=0)
    return run if run >= t else run + dt.timedelta(days=1)


def _horizon(now):
    try:
        from . import spend
        return spend.horizon_hours(now)
    except Exception:  # noqa: BLE001 - the check still runs with the standing horizon
        return 48


def description_files(slug, item, lang, root=ROOT):
    """The rendered description file(s) of one booked item (the same names studio.approvals checks)."""
    out = Path(root) / "output" / slug
    if item == "main":
        return [out / "description.txt"]
    return [out / (f"{slug}-short" + ("" if item == "short" else f"-{item}") + ("-es" if lang == "es" else "") + ".txt")]


def es_meta(ep, item):
    """The Spanish metadata studio.youtube_es uploads for this item (its jobs() rule, without the prints), or None."""
    if item == "short":
        return ep.get("short_es") if ep.get("short") else None
    return next((sh.get("es") for sh in ep.get("shorts") or [] if sh.get("id") == item), None)


def youtube_text(slug, item, lang, root=ROOT):
    """Dec 23 (upgrade review): the Spanish channel's description is built by studio.youtube_es from the episode
    (short_es.description + the site lines), NOT from the rendered -es.txt (that is the TikTok/Instagram caption). None
    when the item has no Spanish title (the uploader skips it)."""
    if lang != "es" or item == "main":
        return None
    try:
        ep = json.loads((Path(root) / "episodes" / f"{slug}.json").read_text())
    except (OSError, ValueError):
        return None
    es = es_meta(ep, item) or {}
    if not es.get("title"):
        return None
    from . import youtube_es
    return youtube_es.final_description(ep, es)


def _text(f, slug, item, root):
    text = f.read_text(errors="ignore")
    if item == "main":  # the long video's sent description (guide link appended at upload: studio.longform)
        try:
            from . import longform
            ep = json.loads((Path(root) / "episodes" / f"{slug}.json").read_text())
            text = longform.final_description(ep, text, root=root)
        except Exception:  # noqa: BLE001 - the rendered text alone is still checked
            pass
    return text


def _published(site, rels):
    """{rel: 'published' | 'built, not pushed' | 'missing' | 'not verifiable (no origin/main)'}."""
    site = Path(site)
    on_main, git = None, (site / ".git").exists()
    if git:
        ok = subprocess.run(["git", "rev-parse", "-q", "--verify", "origin/main"], cwd=site, capture_output=True)
        if ok.returncode == 0:
            r = subprocess.run(["git", "cat-file", "--batch-check"], cwd=site, capture_output=True, text=True,
                               input="".join(f"origin/main:{x}\n" for x in rels))
            lines = r.stdout.splitlines()
            on_main = {x for x, line in zip(rels, lines) if not line.endswith("missing")}
    out = {}
    for x in rels:
        built = (site / x).exists()
        if on_main is None:  # Dec 23 (review): a git checkout without origin/main can't tell built from pushed
            out[x] = ("not verifiable (no origin/main)" if git else "published") if built else "missing"
        else:
            out[x] = "published" if x in on_main else ("built, not pushed" if built else "missing")
    return out


def check(now=None, hours=HOURS, root=ROOT, site=None, queue=None, horizon_h=None):
    """{"status": ok|warn|n/a, "site", "descriptions", "urls", "problems": [...], "unrendered": [...]}."""
    root = Path(root)
    now = now or dt.datetime.now(ET)
    site = Path(site) if site else site_dir(root)
    horizon_h = horizon_h or _horizon(now)
    if queue is None:
        try:
            queue = json.loads((root / "content" / "learn" / "approved_queue.json").read_text())
        except (OSError, ValueError):
            queue = {"items": []}
    found, unrendered, descs = [], [], 0
    for it in queue.get("items", []):
        item = it.get("item", "short")
        for lang in ("en", "es"):
            if not it.get(lang):
                continue
            slot = _slot(it[lang])
            if not now < slot <= now + dt.timedelta(hours=hours):
                continue
            texts = []
            if lang == "es" and item != "main":
                t = youtube_text(it["slug"], item, lang, root)
                if t is None:
                    unrendered.append(f"{it['slug']} {lang.upper()} {item} (no Spanish title)")
                else:
                    texts.append(t)
            else:
                for f in description_files(it["slug"], item, lang, root):
                    if not f.exists():
                        unrendered.append(f"{it['slug']} {lang.upper()} {item}")
                    else:
                        texts.append(_text(f, it["slug"], item, root))
            for text in texts:
                descs += 1
                for m in URL.finditer(text):
                    path = (m.group(1) or "/").rstrip(".,;:!?")
                    found.append({"slug": it["slug"], "item": item, "lang": lang, "slot": it[lang], "url": m.group(0),
                                  "file": page_file(path), "upload_at": upload_at(slot, horizon_h)})
    res = {"site": str(site), "descriptions": descs, "urls": len(found), "problems": [], "unrendered": unrendered,
           "hours": hours, "now": now.isoformat(timespec="minutes")}
    if not (site / "index.html").exists():
        res["status"] = "n/a"
        return res
    state = _published(site, sorted({x["file"] for x in found}))
    for x in found:
        if state[x["file"]] != "published":
            res["problems"].append(dict(x, state=state[x["file"]]))
    res["status"] = "warn" if res["problems"] else "ok"
    return res


def _deadline(p, now):
    slot = _slot(p["slot"])
    if p["upload_at"] > now:
        return f"publish the site before {p['upload_at']:%a %b %-d %-I:%M %p} ET (the upload run)"
    return f"publish the site before {slot:%a %b %-d %-I:%M %p} ET (already in the upload window: it goes public then)"


def summary(res, now=None):
    """(level, one line) for studio.doctor / studio.cycle: level ok | warn | n/a."""
    now = now or dt.datetime.fromisoformat(res["now"])
    h = res.get("hours", HOURS)
    if res["status"] == "n/a":
        return "n/a", (f"Description links: n/a (no site checkout at {res['site']}): {res['urls']} vicereplay.com "
                       f"link(s) in descriptions booked in the next {h} h NOT verified")
    left = res.get("unrendered") or []
    note = (f" ({len(left)} booked item(s) NOT checked: {', '.join(left[:3])}{' ...' if len(left) > 3 else ''})"
            if left else "")  # Dec 23 (review): what wasn't read is never part of a pass
    if res["status"] == "ok":
        if not res["urls"]:
            return "ok", (f"Description links: no vicereplay.com links in the {res['descriptions']} description(s) booked "
                          f"in the next {h} h{note}")
        return "ok", (f"Description links: all {res['urls']} vicereplay.com link(s) in the {res['descriptions']} "
                      f"description(s) booked in the next {h} h are pages on the site{note}")
    first = min(res["problems"], key=lambda p: (p["upload_at"], p["url"]))
    shown = "; ".join(f"{p['url']} ({p['slug']} {p['lang'].upper()} {p['slot'][0]} {p['slot'][1]}, {p['state']})"
                      for p in sorted(res["problems"], key=lambda p: (p["upload_at"], p["url"]))[:5])
    more = f" and {len(res['problems']) - 5} more" if len(res["problems"]) > 5 else ""
    return "warn", (f"Description links: {len(res['problems'])} link(s) in videos booked in the next {h} h are not on "
                    f"the live site: {shown}{more}: {_deadline(first, now)} (python -m studio.release site; "
                    f"python -m studio.desclinks lists them){note}")


def main(argv=None):
    ap = argparse.ArgumentParser(prog="python -m studio.desclinks", description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--hours", type=int, default=HOURS)
    a = ap.parse_args(argv)
    now = dt.datetime.now(ET)
    res = check(now=now, hours=a.hours)
    print(summary(res, now)[1])
    for p in sorted(res["problems"], key=lambda p: (p["upload_at"], p["url"])):
        print(f"  MISSING {p['url']} ({p['state']}) {p['slug']} {p['lang'].upper()} {p['slot'][0]} {p['slot'][1]}: "
              f"{_deadline(p, now)}")
    if res["unrendered"]:
        print(f"  not rendered yet (not checked): {', '.join(res['unrendered'])}")
    return 0  # report only: never blocks a run


if __name__ == "__main__":
    raise SystemExit(main())
