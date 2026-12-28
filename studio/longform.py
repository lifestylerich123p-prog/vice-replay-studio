"""Long-form release gate (owner Dec 8, decision longform-autonomy-dec8).

The owner gave permanent autonomy for long-form production inside the approved channel strategy: research, scripting,
rendering, editing, thumbnails, metadata and quality checks need no per-video approval. A long video PUBLISHES
automatically only when this gate passes: the release gates, factual verification, licensing requirements and an
independent quality check. studio/approvals.py calls checks() for every main (long) video on the English channel, so the
same state machine, fingerprint and SHA-256 binding as the Shorts gate apply (evaluate -> AUTO_APPROVED -> require()).

    python -m studio.longform check episodes/<slug>.json --at "2026-12-09 7:00 AM"   # dry run, nothing recorded
    python -m studio.longform review episodes/<slug>.json --verdict pass --reviewer "..." --findings f.json
    python -m studio.longform status

Checks (blockers must be fixed; reviews hold the video as NEEDS_REVIEW):
  release   switch on (config/channel.json auto_publish_longform), English channel, a long-form slot in the future,
            at most max_per_week long videos per week; emergency stop + paused switch are checked again at upload
  facts     2+ sources, a claim ledger with no blockers (studio.sources), facts re-checked within 2 days of the slot,
            no removed/cut claim in the render or on the page it links to
  format    a searchable guide/tutorial (owner: never a compilation of Shorts), title mentions GTA 6, <= 100 chars
  render    current render (newer than the episode), 1920x1080, audio stream, duration inside the configured range,
            1280x720 custom thumbnail; studio.vice publish (rights, safety, QC: frames, loudness, captions, silent start);
            no card or line that names a vehicle over a photo of a different one (studio.vehicle_photos)
  licensing the description as it will be sent keeps the not-affiliated line and carries no affiliate, Amazon,
            sponsor, paid-promotion or discount-code text (Take-Two request unanswered: no new commercial use); the
            episode is not marked monetized/sponsored; the pinned comment gets the same scan
  duplicates nothing with this slug or this exact title in the upload registry
  review    an independent quality check (fresh-context reviewer that did not make the video; an AI assessment, never
            called a human listen) passed on THIS video file (SHA-256) within review_max_age_days
  tests     the full test suite passed on the current code
"""
import argparse
import datetime as dt
import hashlib
import json
import os
import re
import sys
from pathlib import Path

from . import approvals as ap

ET = ap.ET
NOT_AFFILIATED = re.compile(r"not affiliated with Rockstar Games", re.I)
# licensing hold (owner Nov 29): no affiliate links, sponsorships, paid promotion or discount codes on official-asset
# videos until Take-Two answers in writing
COMMERCIAL = re.compile(r"amazon\.|amzn\.|[?&]tag=|irclickid|\baffiliate link|\bsponsor(ed|ship)?\b|paid promotion|"
                        r"\b#ad\b|\buse (my |our )?code\b|\bpromo code\b|\bdiscount code\b|\bcommission\b", re.I)
DEFAULTS = {"on": False, "slots": ["7:00 AM"], "max_per_week": 2, "min_seconds": 90, "max_seconds": 1500,
            "review_max_age_days": 7, "formats": ["guide", "tutorial"]}
LIVE = ("AUTO_APPROVED", "UPLOADING", "SCHEDULED", "PUBLISHED")


def cfg():
    try:
        c = json.loads(ap.CONFIG.read_text()).get("auto_publish_longform") or {}
    except (OSError, ValueError):
        c = {}
    out = {**DEFAULTS, **{k: v for k, v in c.items() if not k.startswith("_")}}
    out["on"] = bool(out.get("on"))
    return out


def reviews_path():
    return ap.ROOT / "content" / "learn" / "longform-reviews.json"


def _sha(p):
    p = Path(p)
    return hashlib.sha256(p.read_bytes()).hexdigest() if p.exists() else None


def guide_link(ep, root=None):
    """(url, slug) of the website guide a long video links to: the episode's own guide, else a same-name guide, else
    the guides index. Shared with studio.youtube_upload so the gate checks the description exactly as it is sent."""
    root = Path(root or ap.ROOT)
    slug = ep["slug"]
    g = next((x for x in (ep.get("guide"), slug, slug.replace("gta6-", "gta-6-", 1))
              if x and (root / "site" / "guides" / f"{x}.json").exists()), "")
    return (f"https://vicereplay.com/guides/{g}/" if g else "https://vicereplay.com/guides/"), g


def final_description(ep, desc, es_channel=True, root=None):
    """The description as studio.youtube_upload sends it (guide link + Spanish-channel line appended)."""
    url, g = guide_link(ep, root)
    # Dec 20 (docs/YOUTUBE-TO-SITE-2026-12-20.md): the video's OWN counted /v/<slug>/ link already routes to its guide;
    # a second, uncounted guide link would split the clicks the YouTube -> site measurement relies on. (A /v/ link to
    # something else, e.g. the map, still gets the guide link.)
    if "vicereplay.com/guides" not in desc and f"vicereplay.com/v/{ep['slug']}/" not in desc:
        desc = desc.rstrip() + (f"\n\nFull guide: {url}" if g else
                                 f"\n\n{'More guides' if ep.get('lane') else 'More GTA 6 guides'}: {url}")
    if es_channel and "vicereplayes" not in desc.lower():
        desc = desc.rstrip() + "\n🇪🇸 En español: https://www.youtube.com/@vicereplayes"
    return desc


V_LINK = re.compile(r"https?://(?:www\.)?vicereplay\.com/v/([a-z0-9-]+)/?")


def unpublished_links(text, site=None):
    """Dec 20 (review 2 of the rare-car guide: the description's counted link was built but never pushed, a 404 on the
    live site): every vicereplay.com/v/<x>/ link a long video sends must be a page on the site's pushed main branch.
    Returns (missing, note): the paths not on origin/main, and a note when the site checkout can't be checked."""
    import subprocess
    site = Path(site or os.environ.get("VICEREPLAY_SITE") or ap.ROOT.parent / "vicereplay-site")
    paths = sorted({f"v/{m.group(1)}/index.html" for m in V_LINK.finditer(text or "")})
    if not paths:
        return [], None
    if not (site / ".git").exists():
        return [], f"site checkout {site} not found: counted links {', '.join(paths)} not verified"
    missing = []
    for path in paths:
        r = subprocess.run(["git", "cat-file", "-e", f"origin/main:{path}"], cwd=site, capture_output=True)
        if r.returncode != 0:
            missing.append("/" + path.rsplit("/", 1)[0] + "/")
    return missing, None


def commercial_hits(text):
    return sorted({m.group(0).strip() for m in COMMERCIAL.finditer(text or "")})


def licensing_cleared(root=None):
    """True only once a rights holder's written answer granting permission is saved (rights/licensing-requests.json).
    Until then studio.youtube_upload adds no affiliate line to a long video's first comment."""
    try:
        reqs = json.loads((Path(root or ap.ROOT) / "rights" / "licensing-requests.json").read_text()).get("requests", [])
    except (OSError, ValueError):
        return False
    return any(r.get("permission_granted") is True and r.get("response") for r in reqs)


def title_of(ep):
    titles = ep.get("title_options") or [ep.get("title")]
    return (titles[0] or "").strip()


def week_of(day):
    start = day - dt.timedelta(days=day.weekday())
    return start, start + dt.timedelta(days=6)


def checks(ep_path, publish=None, now=None, run_gate=True, store=None, platform="youtube-en"):
    """(blockers, reviews, info) for one long video. Same contract as approvals.checks()."""
    from . import lanes  # first: the slot check below already needs it
    ep_path = Path(ep_path)
    ep = json.loads(ep_path.read_text())
    slug, now = ep["slug"], now or dt.datetime.now(ET)
    c = cfg()
    block, review, info = [], [], {"gate": "long-form"}
    # release: scope, switch, slot, weekly cap
    if platform != "youtube-en":
        review.append("long-form auto-publishing covers the English channel only")
    if not c["on"]:
        review.append("long-form auto-publishing is off (config/channel.json auto_publish_longform)")
    when = ap._when(publish)
    if publish is None:
        review.append("no publishing slot")
    elif publish == "now":
        review.append("long videos are scheduled into a long-form slot, never posted 'now' automatically")
    elif when <= now:
        review.append(f"the slot {publish} has passed: never post a missed slot automatically")
    if when is not None and when.strftime("%-I:%M %p") not in c["slots"]:
        review.append(f"{publish[1]} is not a long-form slot ({' / '.join(c['slots'])})")
    if when is not None and ap.slot_kind(when.strftime("%-I:%M %p"), ap.auto_cfg(platform)) == "howto":
        # owner Dec 23 (decision howto-daily-dec23): the daily How-To slot is for How-To Shorts only, never a long video
        review.append(f"{publish[1]} {ap.HOWTO_ONLY}: long videos never take it (long-form slot: "
                      f"{' / '.join(c['slots'])})")
    if when is not None and ap.slot_kind(when.strftime("%-I:%M %p"), ap.auto_cfg(platform)) == "lane":
        review.append(f"{publish[1]} {lanes.LANE_ONLY} (Shorts): long videos never take it (long-form slot: "
                      f"{' / '.join(c['slots'])})")
    if when is not None:
        d = store if store is not None else ap._load_store()
        lo, hi = week_of(when.date())
        same_week = [k for k, r in d.items() if r.get("item") == "main" and r.get("platform") == platform
                     and r.get("state") in LIVE and k != ap.key_of(slug, "main", platform)
                     and isinstance(r.get("publish"), list)
                     and lo.isoformat() <= str(r["publish"][0]) <= hi.isoformat()]
        if len(same_week) >= c["max_per_week"]:
            review.append(f"already {len(same_week)} long video(s) in the week of {lo} (max {c['max_per_week']})")
    # facts
    if len(ep.get("sources") or []) < 2:
        block.append("fewer than 2 sources in the episode")
    from . import sources
    if not ep.get("claims"):
        block.append("no claim ledger (python -m studio.sources episodes/<slug>.json): required for every long video")
    else:
        block.extend("sources: " + b for b in sources.evaluate(ep)["blockers"])
    fc = (ap._load(ap.FACTS).get(slug) or {}).get("date") or ep.get("facts_checked")
    target = (when or now).date()
    if not fc:
        review.append("facts not re-checked before posting (python -m studio.approvals factcheck ...)")
    elif dt.date.fromisoformat(fc) > now.astimezone(ET).date():  # Dec 27 (F13): as in approvals.checks
        review.append(f"facts last re-checked {fc}, a date in the future: re-check (python -m studio.approvals "
                      f"factcheck ...)")
    elif (target - dt.date.fromisoformat(fc)).days > 2:
        review.append(f"facts last re-checked {fc}: re-check within 2 days of the slot")
    # format
    if ep.get("format") not in c["formats"]:
        review.append(f"format {ep.get('format')!r}: long videos are searchable guides/tutorials only "
                      f"({', '.join(c['formats'])}), never compilations of Shorts")
    if ep.get("compilation"):
        block.append("marked as a compilation: long videos are never compilations of Shorts")
    ok, why = ap.tests_ok(now)
    if not ok:
        review.append(why)
    # licensing (episode flags)
    for k in ("monetized", "sponsored", "paid_promotion", "affiliate_links"):
        if ep.get(k):
            block.append(f"episode marked {k}: no new commercial use of official assets while the Take-Two request "
                         "is unanswered (rights/licensing-requests.json)")
    # render
    out = ap.ROOT / "output" / slug
    video = out / f"{slug}.mp4"
    title = title_of(ep)
    info["title"] = title
    if not video.exists():
        block.append(f"no rendered video {video.name}")
    else:
        info["video"] = str(video.relative_to(ap.ROOT))
        if video.stat().st_mtime < ep_path.stat().st_mtime:
            block.append(f"{video.name} is older than the episode: re-render (python -m studio.make_video "
                         f"episodes/{slug}.json)")
        block.extend("sources: " + p for p in sources.rendered_claim_problems(ep, video))
        block.extend("sources: " + p for p in sources.site_claim_problems(ep, ("en",)))
        from . import vehicle_photos  # reviews 2 + 4 of the vehicles guide (lesson L-named-vehicle-wrong-photo)
        block.extend("card photo: " + p for p in vehicle_photos.problems(ep, slug))
        p = ap._probe(video) or {}
        info["duration"] = round(p.get("dur", 0), 1)
        if (p.get("w"), p.get("h")) != (1920, 1080):
            block.append(f"video is {p.get('w')}x{p.get('h')}, not 1920x1080")
        if not p.get("audio"):
            block.append("no audio stream")
        if not c["min_seconds"] <= p.get("dur", 0) <= c["max_seconds"]:
            block.append(f"duration {p.get('dur', 0):.0f} s is outside {c['min_seconds']}-{c['max_seconds']} s")
        thumb = out / "thumbnail-a.jpg"
        if not thumb.exists():
            block.append("no custom thumbnail (output/<slug>/thumbnail-a.jpg)")
        else:
            try:
                from PIL import Image
                with Image.open(thumb) as im:
                    if im.size != (1280, 720):
                        block.append(f"thumbnail is {im.size[0]}x{im.size[1]}, not 1280x720")
            except (ImportError, OSError):
                review.append("thumbnail could not be opened to check its size")
    # title + description as sent
    if lanes.lane(ep):  # the owner asked for one daily SHORT; a long one needs the decision changed first
        block.append("a video without GTA 6 is a daily Short for now, never a long video (decision brand-lanes-dec24)")
    if not title:
        block.append("no title")
    else:
        if lanes.title_problem(ep, title):
            review.append(lanes.title_problem(ep, title))
        block += lanes.problems(ep)
        if len(title) > 100:
            block.append("title longer than 100 characters")
    dfile = out / "description.txt"
    if not dfile.exists():
        block.append("no description (output/<slug>/description.txt)")
    else:
        desc = final_description(ep, dfile.read_text(), root=ap.ROOT)
        info["description"] = desc
        if ep.get("lane"):  # Dec 24: it names its own brands, never Rockstar
            block += lanes.text_problems(ep, title, desc)
            if "not affiliated with" not in desc.lower():
                block.append("description lacks the 'not affiliated with ...' line")
        elif not NOT_AFFILIATED.search(desc):
            block.append("description lacks the 'not affiliated with Rockstar Games' line")
        hits = commercial_hits(desc)
        if hits:
            block.append(f"licensing: commercial text in the description {hits[:3]} (no affiliate/sponsor/promo on "
                         "official-asset videos while the Take-Two request is unanswered)")
        from . import affscan
        aff = affscan.gate_problem(desc, "en")
        if aff:
            block.append(aff)
    block += lanes.mod_problems(ep, title, info.get("description"))  # the text as sent, its SOURCES list included
    # counted links must be live (pushed to the site's main branch), or viewers told "the link is below" get a 404
    missing, note = unpublished_links((info.get("description") or "") + "\n" + (ep.get("pinned_comment") or ""))
    if missing:
        block.append(f"link: {', '.join(missing)} is not on the published site yet (build with python -m "
                     "studio.sitelinks build, then python -m studio.release site)")
    elif note:
        review.append(note)
    pin_hits = commercial_hits(ep.get("pinned_comment") or "")
    if pin_hits:
        block.append(f"licensing: commercial text in the pinned comment {pin_hits[:3]}")
    # duplicates
    reg = ap._registry(platform)
    if any((r.get("slug"), r.get("item")) == (slug, "main") for r in reg.values()):
        block.append("already uploaded (registry)")
    if title and any((r.get("title") or "").strip() == title for r in reg.values()):
        block.append("a video with this exact title is already on the channel")
    # Dec 25 (L-absence-claims repeat 1, L-quote-cut-before-limit): numbers of guides, and the words right after a quote
    from . import countcheck
    wrong, unread = countcheck.problems(ep)
    block += [f"count of guides: {x}" for x in wrong]
    if unread:
        review.append(f"{len(unread)} line(s) count or compare guides and nobody recorded searching the other pages: read them, read "
                      f"what follows each quote (python -m studio.countcheck episodes/{ep_path.name} --tails), then --record; first: {unread[0]}")
    # independent quality check, bound to this exact file
    rv = (ap._load(reviews_path()).get(slug) or {})
    vsha = _sha(video) if video.exists() else None
    if not rv:
        block.append("no independent quality check (python -m studio.longform review ...)")
    elif rv.get("verdict") != "pass":
        block.append(f"independent quality check verdict {rv.get('verdict')!r}: "
                     + "; ".join(rv.get("must_fix") or [])[:160])
    elif vsha and rv.get("video_sha256") != vsha:
        block.append("the independent quality check reviewed a different render (SHA-256): review this file")
    else:
        age = (now.date() - dt.date.fromisoformat(rv["date"])).days
        if age > c["review_max_age_days"]:
            review.append(f"independent quality check is {age} days old (max {c['review_max_age_days']})")
        info["independent_review"] = {k: rv.get(k) for k in ("date", "reviewer", "verdict")}
    # rights, safety, QC (frames, loudness, captions vs speech, silent start)
    if run_gate and not block:
        b, advice = ap.gate(ep_path, platform)
        block += [f"QA: {x}" for x in b]
        info["advice"] = advice
    return block, review, info


def record_review(ep_path, verdict, reviewer, findings=None, must_fix=None, scores=None, now=None):
    """Store an independent quality check bound to the current render's SHA-256."""
    ep = json.loads(Path(ep_path).read_text())
    slug = ep["slug"]
    video = ap.ROOT / "output" / slug / f"{slug}.mp4"
    if not video.exists():
        raise SystemExit(f"no render to review: {video}")
    if verdict not in ("pass", "fail"):
        raise SystemExit("verdict must be pass or fail")
    if not reviewer or "human" in reviewer.lower():
        raise SystemExit("name the reviewer (an AI reviewer is never described as a human listen)")
    d = ap._load(reviews_path())
    d[slug] = {"date": (now or dt.datetime.now(ET)).date().isoformat(), "verdict": verdict, "reviewer": reviewer,
               "kind": "AI assessment (fresh context, not the producer); not a human listen",
               "video_sha256": _sha(video), "findings": findings or [], "must_fix": must_fix or [],
               "scores": scores or {}}
    ap._save(d, reviews_path())
    return d[slug]


def main():
    try:
        _main()
    except ap.Blocked as e:  # Dec 27 (F4): approvals.json is damaged
        sys.exit(f"BLOCKED: {e}")


def _main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("cmd", choices=["check", "review", "status"])
    p.add_argument("episode", nargs="?")
    p.add_argument("--at", help='"YYYY-MM-DD H:MM AM" (ET)')
    p.add_argument("--no-gate", action="store_true", help="check: skip studio.vice publish (faster dry run)")
    p.add_argument("--verdict", choices=["pass", "fail"])
    p.add_argument("--reviewer", default="")
    p.add_argument("--findings", help="review: JSON file {findings: [...], must_fix: [...], scores: {...}}")
    a = p.parse_args()
    if a.cmd == "status":
        c = cfg()
        print(f"long-form auto-publishing: {'ON' if c['on'] else 'OFF'}; slots {' / '.join(c['slots'])}; "
              f"max {c['max_per_week']}/week; {c['min_seconds']}-{c['max_seconds']} s")
        for k, r in sorted(ap._load_store().items()):
            if r.get("item") == "main":
                print(f"  {r.get('state', '?'):14} {k:48} {r.get('publish')}  {(r.get('title') or '')[:50]}")
        for slug, r in sorted(ap._load(reviews_path()).items()):
            print(f"  review {slug}: {r['verdict']} {r['date']} ({r['reviewer']})")
        return
    if not a.episode:
        sys.exit("give the episode")
    if a.cmd == "review":
        extra = json.loads(Path(a.findings).read_text()) if a.findings else {}
        r = record_review(a.episode, a.verdict, a.reviewer, extra.get("findings"), extra.get("must_fix"),
                          extra.get("scores"))
        print(f"independent review recorded: {r['verdict']} ({r['reviewer']}) video {r['video_sha256'][:12]}")
        return
    at = tuple(a.at.split(" ", 1)) if a.at else None
    b, rv, info = checks(a.episode, at, run_gate=not a.no_gate)
    print(f"{'BLOCKED' if b else 'NEEDS_REVIEW' if rv else 'PASS'}: {info.get('title')} {at or ''}")
    for x in b + rv:
        print("  -", x)
    sys.exit(1 if b or rv else 0)


if __name__ == "__main__":
    main()
