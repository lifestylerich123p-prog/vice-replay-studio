"""Related-video checklist (owner Nov 29): the strongest follow-up for every published Short, in ONE list.

YouTube Studio's "Related video" on a Short is owner-only (the API can't set or read it), so the owner works through
one checklist instead of being asked again and again. Free and offline: clusters (content/learn/clusters.json), our
upload registries and the latest view snapshot (history.jsonl). Strongest follow-up = a public LONG tutorial in the same
cluster (Nov 29 funnel: Shorts' description links aren't clickable, a long video's are, so Short -> tutorial -> site),
else the most-viewed other public video that shares the most clusters with the Short, else the map secrets guide.
Rows the owner already set are remembered (`done`), so the 1 PM report only lists NEW or CHANGED rows.

    python -m studio.related            # rebuild content/learn/related-videos.md and print what's new/changed
    python -m studio.related done <id>… # the owner set these (or `done all`; `<id>=<follow id>` = what was actually set)
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LEARN = ROOT / "content" / "learn"
STATE = LEARN / "related-videos.json"
OUT = LEARN / "related-videos.md"
LONG_GUIDE = {"en": "nbxIU7S67c4"}  # GTA 6 map secrets guide (public long video)


def _load(p, default):
    try:
        return json.loads(Path(p).read_text())
    except (OSError, ValueError):
        return default


def latest_views():
    last = {}
    f = LEARN / "history.jsonl"
    if f.exists():
        for line in f.read_text().splitlines():
            try:
                last.update(json.loads(line).get("views") or {})
            except ValueError:
                continue
    return last


def _base(slug):
    return slug[:-3] if slug.endswith("-es") else slug


def clusters_by_slug(clusters, lang, uploads=None):
    """slug -> cluster names. Spanish uploads usually reuse the English slug, so they inherit its clusters."""
    out = {}
    for name, c in clusters.items():
        if not isinstance(c, dict):
            continue
        for key in ([f"published_{lang}"] if lang == "en" else ["published_es", "published_en"]):
            for slug in c.get(key) or []:
                out.setdefault(slug, set()).add(name)
    if lang != "en" and uploads is not None:
        live = {r.get("slug") for r in uploads.values()}
        out = {s: (out.get(s) or out.get(_base(s))) for s in live if s and (s in out or _base(s) in out)}
    return out


def public_ids(lang, ids):
    """Video ids YouTube reports as PUBLIC right now (scheduled/private ones are never a follow-up yet). 1 unit / 50."""
    from .youtube_upload import req, token
    if lang == "es":
        from . import youtube_es as y
        tok = y.token_for(y.config().get("vice-replay-es", {}).get("channel_id"), y.ENV)
    else:
        tok = token()
    ids, out = list(ids), set()
    for i in range(0, len(ids), 50):
        res, _ = req("GET", "https://youtube.googleapis.com/youtube/v3/videos?part=status&id=" + ",".join(ids[i:i + 50]), tok)
        out |= {v["id"] for v in res.get("items", []) if v.get("status", {}).get("privacyStatus") == "public"}
    return out


def plan(lang, clusters, uploads, views, public=None):
    """[(video_id, title, follow_id, follow_title, why)] for every PUBLIC Short in a cluster (public=None: no live
    check, used by tests)."""
    by_slug = clusters_by_slug(clusters, lang, uploads)
    vids = {}  # slug -> (id, title, item) of the upload with the most views (no snapshot yet = 0)
    longs = {}  # slug -> (id, title) of a public long tutorial (its description links are clickable, Shorts' aren't)
    for vid, r in uploads.items():
        if public is not None and vid not in public:
            continue
        if not r.get("uploaded") and vid not in views:
            continue
        if r.get("item") == "main" and r.get("title"):
            longs[r.get("slug")] = (vid, r.get("title", ""))
        cur = vids.get(r.get("slug"))
        if not cur or views.get(vid, 0) > views.get(cur[0], 0):
            vids[r.get("slug")] = (vid, r.get("title", ""), r.get("item"))
    rows = []
    for slug, mine in sorted(by_slug.items()):
        if slug not in vids or vids[slug][2] != "short":
            continue
        vid, title, _ = vids[slug]
        # Nov 29 funnel (owner: Shorts -> complete tutorials -> vicereplay.com): a public long tutorial on the same
        # subject comes first, because its description carries clickable guide links; else the best Short
        tut = None
        for other, theirs in by_slug.items():
            if other in longs and longs[other][0] != vid and mine & theirs:
                key = (len(mine & theirs), views.get(longs[other][0], 0))
                if not tut or key > tut[0]:
                    tut = (key, other)
        if tut:
            o = longs[tut[1]]
            rows.append((vid, title, o[0], o[1], f"long tutorial on the same subject ({', '.join(sorted(mine & by_slug[tut[1]]))}): "
                         "its description links to the site guide"))
            continue
        best = None
        for other, theirs in by_slug.items():
            if other == slug or other not in vids or vids[other][0] == vid:
                continue
            shared = len(mine & theirs)
            if not shared:
                continue
            key = (shared, views.get(vids[other][0], 0))
            if not best or key > best[0]:
                best = (key, other)
        if best:
            o = vids[best[1]]
            n = views.get(o[0])
            why = f"same subject ({', '.join(sorted(mine & by_slug[best[1]]))}), " + (f"{n:,} views" if n is not None else "views n/a yet")
            rows.append((vid, title, o[0], o[1], why))
        elif LONG_GUIDE.get(lang) and LONG_GUIDE[lang] != vid:
            rows.append((vid, title, LONG_GUIDE[lang], "GTA 6 map secrets guide (long)", "no other public video in its cluster"))
    return rows


def leads_to(text, lang):
    """The first site guide a long video's description links to (Nov 29 owner: 'exact Short, related video and destination
    URL'). Shorts' description links aren't clickable, so a Short follow-up leads nowhere clickable."""
    import re
    pat = r"https://vicereplay\.com/es/guias/[a-z0-9-]+/" if lang == "es" else r"https://vicereplay\.com/guides/[a-z0-9-]+/"
    m = re.search(pat, text or "")
    return m.group(0) if m else ""


def destination(follow_id, uploads, lang):
    r = uploads.get(follow_id) or {}
    if r.get("item") != "main":
        return "(a Short: its links aren't clickable)"
    slug = r.get("slug") or ""
    for f in (ROOT / "episodes" / f"{slug}.json", ROOT / "episodes" / f"{_base(slug)}.json"):
        try:
            url = leads_to(f.read_text(), lang)
        except OSError:
            continue
        if url:
            return url
    return "https://vicereplay.com" + ("/es/guias/mapa-gta-6/" if lang == "es" else "/guides/gta-6-map-leonida-places/")


def by_views(rows, views):
    """Highest-viewed Shorts first (owner Nov 29: 'ordered by performance'); no snapshot yet = last, never zero."""
    return sorted(rows, key=lambda r: (views.get(r[0]) is None, -(views.get(r[0]) or 0)))


def pin_videos(pins, uploads_by_lang, public_by_lang):
    """Nov 29 (map audit: 'related video tutorials' per spot): pin id -> {lang: {"id", "long"}} = the first slug in the
    pin's 'videos' list that has a PUBLIC upload in that language (a Short first, then a long video under the same
    slug). Scheduled/private videos are never linked. 'yt:<id>' names one upload directly."""
    import re
    out = {}
    for p in pins:
        pid = p.get("id") or re.sub(r"[^a-z0-9]+", "-", p["en"]["t"].lower().replace("'", "")).strip("-")  # = the map's pin id
        for lang, ups in uploads_by_lang.items():
            pub = public_by_lang.get(lang) or set()
            for ref in p.get("videos") or []:
                hits = [(vid, r) for vid, r in ups.items() if vid in pub and not r.get("hidden") and not r.get("retired")
                        and (vid == ref[3:] if ref.startswith("yt:") else r.get("slug") == ref)]
                hits.sort(key=lambda h: h[1].get("item") != "short")
                if hits:
                    vid, r = hits[0]
                    out.setdefault(pid, {})[lang] = {"id": vid, "long": r.get("item") == "main"}
                    break
    return out


def video_status(ids):
    """{id: {"privacy", "title", "published", "duration"}} for videos on either channel (1 unit per 50 per channel).
    Nov 29 site audit: the English darts guide embedded a Short that had been set private ("Video unavailable")."""
    from .youtube_upload import req, token
    from . import youtube_es as y
    out, ids = {}, sorted(set(ids))
    for tok in (token(), y.token_for(y.config().get("vice-replay-es", {}).get("channel_id"), y.ENV)):
        for i in range(0, len(ids), 50):
            res, _ = req("GET", "https://youtube.googleapis.com/youtube/v3/videos?part=status,snippet,contentDetails&id="
                         + ",".join(ids[i:i + 50]), tok)
            for v in res.get("items", []):
                out[v["id"]] = {"privacy": v["status"]["privacyStatus"], "title": v["snippet"]["title"],
                                "published": v["snippet"]["publishedAt"], "duration": v["contentDetails"]["duration"]}
    for i in ids:
        out.setdefault(i, {"privacy": "missing"})
    return out


def guide_video_ids():
    """Every video the site embeds: guide JSON "video" fields + video("<id>", ...) calls in tools/site_guides.py."""
    import re
    ids = []
    for f in sorted((ROOT / "site" / "guides").glob("*.json")):
        v = _load(f, {}).get("video")
        if v:
            ids.append(v)
    try:
        ids += re.findall(r'video\("([A-Za-z0-9_-]{11})"', (ROOT / "tools" / "site_guides.py").read_text())
    except OSError:
        pass
    return ids


def build():
    clusters = _load(LEARN / "clusters.json", {}).get("clusters", {})
    views = latest_views()
    state = _load(STATE, {"done": {}})
    done = state.get("done", {})
    regs = {"en": _load(LEARN / "uploads.json", {}), "es": _load(LEARN / "uploads-es.json", {})}
    lines = ["# Related video checklist (owner-only in YouTube Studio; rebuilt by `python -m studio.related`)", "",
             "Studio -> Content -> Shorts -> the Short -> Details -> 'Related video'. One list, strongest follow-up per",
             "published Short: the most-viewed other public video on the same subject (shared cluster), else the long",
             "guide. Only videos YouTube reports as public are listed or suggested. Rows marked NEW/CHANGED are the only ones to do; tell the main chat when done",
             "(`python -m studio.related done <id>` or `done all`) so you're never asked again.",
             "Ordered by the Short's views (latest snapshot; n/a = no snapshot yet), so do the top rows first. 'Leads to' is",
             "the clickable site page in the follow-up's description (long videos only: Shorts' links aren't clickable).", ""]
    todo = []
    pub = {lang: public_ids(lang, regs[lang]) for lang in regs}
    vs = video_status(guide_video_ids())  # the site build only embeds videos YouTube reports public
    (ROOT / "site" / "video-status.json").write_text(json.dumps(
        {"about": "written by `python -m studio.related`: status of every video a site guide embeds (tools/site_guides.py skips "
                  "non-public ones and builds VideoObject data from public ones)", "videos": vs}, indent=1, ensure_ascii=False) + "\n")
    pins = _load(ROOT / "site" / "map-pins.json", {}).get("pins") or []
    (ROOT / "site" / "pin-videos.json").write_text(json.dumps(
        {"about": "written by `python -m studio.related` (public videos only); the map links each spot to our video",
         "pins": pin_videos(pins, regs, pub)}, indent=1, ensure_ascii=False) + "\n")
    for lang, label in (("en", "English channel"), ("es", "Spanish channel")):
        rows = by_views(plan(lang, clusters, regs[lang], views, pub[lang]), views)
        lines += [f"## {label} ({len(rows)} Shorts)", "",
                  "| # | Status | Views | Short | Video id | Set Related video to | Leads to | Why |",
                  "|---|---|---|---|---|---|---|---|"]
        for k, (vid, title, fid, ftitle, why) in enumerate(rows, 1):
            status = "set" if done.get(vid) == fid else ("CHANGED" if vid in done else "NEW")
            if status != "set":
                todo.append((lang, vid, fid))
            n = views.get(vid)
            lines.append(f"| {k} | {status} | {f'{n:,}' if n is not None else 'n/a'} | {title[:58]} | {vid} | "
                         f"{fid} ({ftitle[:42]}) | {destination(fid, regs[lang], lang)} | {why} |")
        if not rows:
            lines.append("| - | (no public Shorts in a cluster yet, or no view snapshot for them) | | | |")
        lines.append("")
    state["current"] = {vid: fid for _, vid, fid in todo} | {v: f for v, f in done.items()}
    STATE.write_text(json.dumps({"done": done, "todo": [{"lang": l, "video": v, "follow": f} for l, v, f in todo]},
                                indent=1) + "\n")
    OUT.write_text("\n".join(lines))
    return todo


def mark_done(ids):
    """`<id>` records the stored suggestion; `<id>=<follow id>` records what the owner actually set (Dec 7: the stored
    suggestion can be stale, e.g. made while the long video was still private)."""
    state = _load(STATE, {"done": {}, "todo": []})
    todo = {t["video"]: t["follow"] for t in state.get("todo", [])}
    for vid in (list(todo) if ids == ["all"] else ids):
        vid, _, follow = vid.partition("=")
        if follow or vid in todo:
            state.setdefault("done", {})[vid] = follow or todo[vid]
    STATE.write_text(json.dumps(state, indent=1) + "\n")
    return build()


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    # Dec 23 (lesson L-topicscan-help-scans): --help or an unknown option prints the usage and changes nothing. After
    # `done` every word is a video ID, and YouTube IDs can start with '-' (ours include one), so only -h/--help count
    # there (an 11-character ID is never either of them).
    helps = any(a in ("-h", "--help") for a in argv or ())
    if helps or any(a.startswith("-") for a in ([] if argv[:1] == ["done"] else argv or ())):
        print(__doc__)
        raise SystemExit(0 if helps else 2)
    todo = mark_done(argv[1:]) if argv[:1] == ["done"] else build()
    print(f"related-video checklist: {len(todo)} to set (NEW/CHANGED) -> {OUT.relative_to(ROOT)}")
    for lang, vid, fid in todo:
        print(f"  {lang} {vid} -> {fid}")


if __name__ == "__main__":
    main()
