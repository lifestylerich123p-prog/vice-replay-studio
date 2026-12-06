"""Affiliate-link scanner across everything we publish (owner Dec 1, Autopilot #3: "Extend affiliate scanning to all
descriptions, comments, scheduled uploads, templates and correction tools").

Rule (owner Nov 26; studio/affiliate.py): an Amazon link may appear only on a property listed in Associates Central.
Today that is vicereplay.com only; YouTube EN/ES and Instagram are unverified, so no Amazon links there.

    python -m studio.affscan                 # local: episodes, rendered descriptions, IG queue/captions, templates
    python -m studio.affscan --live          # + our YouTube descriptions (every video) and our comments (public videos)
    python -m studio.affscan --live --fix    # + remove ONLY the Amazon-link lines from our YouTube descriptions/comments
                                             #   (read back; originals kept in content/learn/our-comments.json)

Nothing on the website is touched here (vicereplay.com is listed; studio.sitecheck covers its rules). Read-only by
default; --fix edits only our own descriptions/comments and never deletes a video or a comment.
"""
import argparse
import datetime as dt
import json
import re
import time
from pathlib import Path

from . import affiliate

ROOT = Path(__file__).resolve().parent.parent
LINK = affiliate.LINK
# Text that goes to YouTube/Instagram, by episode field (website fields are excluded on purpose).
EP_FIELDS = ("description", "short_description", "pinned_comment", "short_pinned_comment", "comment", "caption",
             "ig_caption")
TEMPLATES = ("config/channel.json", "content/episode-format.md", "content/auto-replies.md")


def _texts(obj, path=""):
    """(path, text) for every string under obj."""
    if isinstance(obj, str):
        yield path, obj
    elif isinstance(obj, dict):
        for k, v in obj.items():
            yield from _texts(v, f"{path}.{k}" if path else k)
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            yield from _texts(v, f"{path}[{i}]")


def prop_for(lang):
    return "youtube-es" if lang == "es" else "youtube-en"


def allowed(prop, c=None):
    return affiliate.active(c, prop=prop)


def scan_episode(ep, name="", c=None):
    """Amazon links in an episode's YouTube/Instagram text. Website-only fields (site guides) are not in episodes."""
    out = []
    for key in EP_FIELDS:
        for p, t in _texts(ep.get(key), key):
            if LINK.search(t) and not allowed("youtube-en", c):
                out.append((name, p, "youtube-en"))
    for key in ("es", "short_es"):
        for f in EP_FIELDS + ("title",):
            for p, t in _texts((ep.get(key) or {}).get(f), f"{key}.{f}"):
                if LINK.search(t) and not allowed("youtube-es", c):
                    out.append((name, p, "youtube-es"))
    return out


def scan_local(root=ROOT, c=None):
    """Problems as (file, where, property)."""
    probs = []
    for f in sorted((root / "episodes").glob("*.json")):
        try:
            ep = json.loads(f.read_text())
        except ValueError:
            continue
        probs += scan_episode(ep, str(f.relative_to(root)), c)
    for f in sorted((root / "output").glob("*/description*.txt")):
        lang = "es" if "-es" in f.name or f.name.endswith("_es.txt") else "en"
        if LINK.search(f.read_text(errors="ignore")) and not allowed(prop_for(lang), c):
            probs.append((str(f.relative_to(root)), "rendered description", prop_for(lang)))
    q = root / "content" / "learn" / "reels_queue.json"
    if q.exists():
        data = json.loads(q.read_text())
        for p, t in _texts(data):
            if LINK.search(t) and not allowed("instagram", c):
                probs.append(("content/learn/reels_queue.json", p, "instagram"))
    for f in sorted((root / "content" / "carousels").glob("*.json")):
        for p, t in _texts(json.loads(f.read_text())):
            if LINK.search(t) and not allowed("instagram", c):
                probs.append((str(f.relative_to(root)), p, "instagram"))
    for rel in TEMPLATES:
        f = root / rel
        if f.exists() and LINK.search(f.read_text(errors="ignore")):
            probs.append((rel, "template text", "youtube/instagram"))
    return probs


def gate_problem(desc, lang="en", c=None):
    """For studio.approvals: a rendered description with an Amazon link on a channel that isn't a listed property."""
    if desc and LINK.search(desc) and not allowed(prop_for(lang), c):
        return f"Amazon link in the description, but {prop_for(lang)} isn't a listed Associates property (studio.affscan)"
    return ""


def strip_links(text):
    """Owner Dec 6: only clearly tagged affiliate lines go (affiliate.link_kind); ambiguous links and disclosures stay."""
    return affiliate.drop_affiliate_lines(text)[0]


def _kinds(text):
    _, removed, ambiguous = affiliate.drop_affiliate_lines(text)
    return removed, ambiguous


def _channel(lang):
    from .youtube_upload import req, token
    if lang == "es":
        from . import youtube_es as y
        return req, y.token_for(y.config().get("vice-replay-es", {}).get("channel_id"), y.ENV)
    return req, token()


def _with_channel_uploads(req, tok, api, channel_id, ids, found):
    """Registry ids + every video in the channel's uploads list (Dec 6: two hand-uploaded long videos were missing from
    the registry, so their Amazon links were never scanned). Order kept, no duplicates."""
    out, seen, page = list(ids), set(ids), ""
    while True:
        r, _ = req("GET", api + "playlistItems?part=contentDetails&maxResults=50&playlistId=UU" + channel_id[2:]
                   + (f"&pageToken={page}" if page else ""), tok)
        found["units"] += 1
        for it in r.get("items", []):
            vid = it["contentDetails"]["videoId"]
            if vid not in seen:
                seen.add(vid)
                out.append(vid)
        page = r.get("nextPageToken")
        if not page:
            return out


def scan_live(fix=False, langs=("en", "es")):
    """Our YouTube descriptions (every privacy status) and our top comments on public videos."""
    from . import comments
    api = "https://youtube.googleapis.com/youtube/v3/"
    found = {"descriptions": [], "comments": [], "ambiguous": [], "fixed": [], "units": 0}
    for lang in langs:
        reg = ROOT / "content" / "learn" / ("uploads-es.json" if lang == "es" else "uploads.json")
        ids = list(json.loads(reg.read_text()).keys())
        req, tok = _channel(lang)
        me = req("GET", api + "channels?part=id&mine=true", tok)[0]["items"][0]["id"]
        found["units"] += 1
        ids = _with_channel_uploads(req, tok, api, me, ids, found)
        live = {}
        for i in range(0, len(ids), 50):
            r, _ = req("GET", api + "videos?part=snippet,status&id=" + ",".join(ids[i:i + 50]), tok)
            found["units"] += 1
            live.update({v["id"]: v for v in r.get("items", []) if v["snippet"]["channelId"] == me})
        if allowed(prop_for(lang)):
            continue
        for vid, v in live.items():
            sn, priv = v["snippet"], v["status"]["privacyStatus"]
            removed, ambiguous = _kinds(sn.get("description", ""))
            if ambiguous:                        # Dec 6: reported for the owner, never deleted automatically
                found["ambiguous"].append({"lang": lang, "video": vid, "where": "description", "privacy": priv,
                                           "lines": [a[:120] for a in ambiguous]})
            if removed:
                found["descriptions"].append({"lang": lang, "video": vid, "privacy": priv, "title": sn["title"][:60]})
                if fix:
                    found["fixed"].append(fix_description(req, tok, vid, sn, api))
                    found["units"] += 52
            if priv != "public":
                continue
            try:
                t, _ = req("GET", api + f"commentThreads?part=snippet&maxResults=50&videoId={vid}", tok)
            except SystemExit:
                continue
            found["units"] += 1
            for th in t.get("items", []):
                c = th["snippet"]["topLevelComment"]
                if (c["snippet"].get("authorChannelId") or {}).get("value") != me:
                    continue
                removed, ambiguous = _kinds(c["snippet"].get("textOriginal", ""))
                if ambiguous:
                    found["ambiguous"].append({"lang": lang, "video": vid, "where": f"comment {c['id']}",
                                               "privacy": priv, "lines": [a[:120] for a in ambiguous]})
                if removed:
                    found["comments"].append({"lang": lang, "video": vid, "comment": c["id"]})
                    if fix:
                        found["fixed"] += [{"video": vid, "comment": r["comment_id"], "action": r["action"]}
                                           for r in comments.clean(vid, lang, req=req, tok=tok)]
    return found


def fix_description(req, tok, vid, sn, api):
    """Drop only the tagged affiliate lines from one description (ambiguous links and disclosures stay); same
    title/tags/category. Owner Dec 6: the original is saved in the audit record BEFORE the edit is sent; read back."""
    from . import comments
    new, removed, ambiguous = affiliate.drop_affiliate_lines(sn["description"])
    rid = comments.audit_open({"video": vid, "where": "description",
                               "action": "affiliate lines removed (property not listed)", "before": sn["description"],
                               "removed": removed, "ambiguous_kept": ambiguous,
                               "at": dt.datetime.now(dt.timezone.utc).isoformat()[:19]})
    body = {"id": vid, "snippet": {k: sn[k] for k in ("title", "categoryId", "tags", "defaultLanguage",
                                                      "defaultAudioLanguage") if k in sn}}
    body["snippet"]["description"] = new
    try:
        req("PUT", api + "videos?part=snippet", tok, body)
    except (SystemExit, Exception) as e:
        comments.audit_close(rid, status="failed", error=str(e)[:200])
        return {"video": vid, "where": "description", "read_back_ok": False, "error": str(e)[:200]}
    got, back = "", {"items": [{"snippet": {}}]}
    for wait in (2, 4, 8):
        time.sleep(wait)
        back, _ = req("GET", api + f"videos?part=snippet&id={vid}", tok)
        got = back["items"][0]["snippet"]["description"]
        if not _kinds(got)[0]:
            break
    ok = not _kinds(got)[0] and back["items"][0]["snippet"].get("title") == sn["title"]
    comments.audit_close(rid, after=got, read_back_ok=ok, status="done" if ok else "read-back failed")
    return {"video": vid, "where": "description", "read_back_ok": ok}


def main(argv=None):
    ap = argparse.ArgumentParser(prog="python -m studio.affscan")
    ap.add_argument("--live", action="store_true")
    ap.add_argument("--fix", action="store_true")
    a = ap.parse_args(argv)
    probs = scan_local()
    print(f"LOCAL: {len(probs)} Amazon link(s) where the property isn't listed")
    for f, where, prop in probs:
        print(f"  {f}: {where} ({prop})")
    if a.live:
        res = scan_live(fix=a.fix)
        print(f"LIVE (~{res['units']} API units): {len(res['descriptions'])} description(s), "
              f"{len(res['comments'])} comment(s) with a tagged Amazon affiliate link")
        for d in res["descriptions"]:
            print(f"  description {d['lang']} {d['video']} ({d['privacy']}): {d['title']}")
        for d in res["comments"]:
            print(f"  comment {d['lang']} {d['video']} {d['comment']}")
        print(f"AMBIGUOUS (reported, never deleted automatically): {len(res['ambiguous'])}")
        for d in res["ambiguous"]:
            print(f"  {d['lang']} {d['video']} {d['where']} ({d['privacy']}): {' | '.join(d['lines'])}")
        for d in res["fixed"]:
            print(f"  FIXED {json.dumps(d, ensure_ascii=False)}")
    out = ROOT / "content" / "learn" / "affscan.json"
    out.write_text(json.dumps({"checked_at": dt.datetime.now(dt.timezone.utc).isoformat()[:19] + "Z",
                               "local": [list(p) for p in probs]}, indent=1) + "\n")
    return 1 if probs else 0


if __name__ == "__main__":
    raise SystemExit(main())
