"""Swap the title of an underperforming upload to its next title option (owner's standing approval, content/owner.md).

    python -m studio.title_swap            # swap where it makes sense
    python -m studio.title_swap --dry-run  # only show what it would do
    python -m studio.title_swap --video ID --expect "live title" --to "new title" --why "reason" [--dry-run]
        # one approved title change on an English upload (Dec 23: OWNER-TODO #16); stops if the live title isn't
        # --expect; only the title changes; read back and logged like the automatic swaps

Rules (stateless, so it's safe to run from any session):
- Only our uploads with an episode file and output/<slug>/uploaded.json, public, 24-96 hours old.
- Underperforming = views per hour below 40% of the median of our same-kind uploads (Shorts vs long) from the last
  7 days, and fewer than 1,000 views.
- Only swaps once: the current title must still be the original (option 1). New title = option 2 from
  `title_options` (main video), `short_title_options` (main Short) or `title_options` inside a `shorts` item.
- Keeps description, tags, category and language exactly as they are.
- Owner Nov 30: "Do not automatically change titles based solely on one view or a very small sample": a swap also
  needs MIN_COMPARE_N+ same-kind uploads in the comparison window and a median pace that would have given at least
  MIN_EXPECTED_VIEWS views by this age (so a shortfall is a real gap, not noise). Every swap is logged with its
  numbers in content/learn/title-changes.jsonl (the history used to judge whether swaps help).
"""
import argparse
import datetime as dt
import json
import re
import statistics
from pathlib import Path

from . import lanes, trial
from .youtube_upload import req, stop_check, token

ROOT = Path(__file__).resolve().parent.parent
MIN_COMPARE_N = 5          # same-kind uploads in the last 7 days needed for a median worth comparing against
MIN_EXPECTED_VIEWS = 30    # median pace x this video's age must reach this, or the "shortfall" is noise
HISTORY = ROOT / "content" / "learn" / "title-changes.jsonl"


def video_kind(video_id, duration, reg):
    """"long" or "short" from our upload record, else from the length (YouTube Shorts: up to 3 minutes); never from the
    title. Dec 29: "#Shorts" in the title decided it, but our Shorts often carry only #GTA6, so they counted as long
    videos and One Night in Leonida, night 1, was judged against the Shorts' pace (47 views vs "~590 expected")."""
    item = (reg.get(video_id) or {}).get("item")
    if item:
        return "long" if item == "main" else "short"
    m = re.fullmatch(r"P(?:(\d+)D)?T?(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?", duration or "")
    d, h, mi, s = (int(g or 0) for g in m.groups()) if m else (0, 0, 0, 0)
    return "long" if d * 86400 + h * 3600 + mi * 60 + s > 180 else "short"


def should_swap(views, hours, vph, med, n):
    """(swap?, reason). Pure: tested without YouTube."""
    if n < MIN_COMPARE_N:
        return False, f"only {n} comparable uploads (need {MIN_COMPARE_N})"
    if not (24 <= hours <= 96):
        return False, "outside the 24-96 h window"
    expected = med * hours
    if expected < MIN_EXPECTED_VIEWS:
        return False, f"sample too small: the median pace gives {expected:.0f} views by now (need {MIN_EXPECTED_VIEWS})"
    if views >= 1000 or vph >= 0.4 * med:
        return False, "not underperforming"
    return True, f"{views} views vs ~{expected:.0f} expected at the median pace (n={n})"
YT = "https://youtube.googleapis.com/youtube/v3/"


def snippet_body(sn, new_title):
    """videos.update snippet that changes ONLY the title: description, tags, category and languages are sent back
    exactly as they are (fields left out of a snippet update are cleared)."""
    body = {"title": new_title[:100], "description": sn.get("description", ""), "categoryId": sn["categoryId"],
            "tags": sn.get("tags", []), "defaultLanguage": sn.get("defaultLanguage", "en")}
    if sn.get("defaultAudioLanguage"):
        body["defaultAudioLanguage"] = sn["defaultAudioLanguage"]
    return body


def retitle(tok, vid, new, expect, why, channel_id, lang="en", dry_run=False, history=None):
    """One approved title change on one of our public uploads (Dec 23, OWNER-TODO #16). Stops, changing nothing, when
    the video isn't on `channel_id` or its live title isn't `expect`. Only the title changes; when the video's
    default-language localization carries the same old title, that copy of the title follows (its description stays).
    Reads it back and appends to title-changes.jsonl. Returns (ok, message)."""
    new = new.strip()
    if not new or len(new) > 100:
        return False, f"refusing: the new title must be 1-100 characters (got {len(new)})"
    v, _ = req("GET", YT + f"videos?part=snippet,status,localizations&id={vid}", tok)
    items = v.get("items") or []
    if not items:
        return False, f"{vid}: not found"
    it = items[0]
    sn = it["snippet"]
    if sn.get("channelId") != channel_id:
        return False, f"{vid} is not a video of this channel: nothing changed"
    old = sn["title"]
    if old.strip() == new:
        return True, f"{vid} already titled '{new}': nothing sent"
    if old.strip() != expect.strip():
        return False, f"STOP: {vid}'s live title is '{old}', not the expected '{expect}': nothing changed"
    body = {"id": vid, "snippet": snippet_body(sn, new)}
    parts = "snippet"
    loc = it.get("localizations") or {}
    dl = sn.get("defaultLanguage")
    synced = dl in loc and (loc[dl].get("title") or "").strip() == old.strip()
    if synced:
        body["localizations"] = dict(loc, **{dl: dict(loc[dl], title=new)})
        parts += ",localizations"
    if dry_run:
        return True, f"WOULD RETITLE {vid}: '{old}' -> '{new}'" + (f" (+ its '{dl}' localization title)" if synced else "")
    stop_check("title change")
    req("PUT", YT + f"videos?part={parts}", tok, body)
    back, _ = req("GET", YT + f"videos?part=snippet,localizations&id={vid}", tok)
    b = (back.get("items") or [{}])[0]
    bsn = b.get("snippet", {})
    kept = all(bsn.get(k) == body["snippet"].get(k) for k in ("description", "categoryId", "defaultLanguage"))
    kept = kept and list(bsn.get("tags", [])) == list(body["snippet"]["tags"])
    loc_ok = not synced or (b.get("localizations") or {}).get(dl, {}).get("title") == new
    ok = bsn.get("title") == new and kept and loc_ok
    with Path(history or HISTORY).open("a") as f:
        f.write(json.dumps({"date": dt.datetime.now(dt.timezone.utc).date().isoformat(), "video": vid, "lang": lang,
                            "kind": "manual", "from": old, "to": new, "why": why,
                            "read_back": "title, description, tags, category, language match" if ok else "DIFFERS"},
                           ensure_ascii=False) + "\n")
    return ok, (f"RETITLED {vid}: '{old}' -> '{new}' (read back: " + ("matches)" if ok else "DIFFERS)"))


def candidates():
    out = {}
    for f in sorted((ROOT / "episodes").glob("*.json")):
        try:
            ep = json.loads(f.read_text())
        except ValueError:
            continue
        # Dec 25: judged at 7 days in its own test, never against the GTA 6 pace; Dec 29: nor a test-week Short, whose
        # test needs one title from start to end
        if ep.get("lane") or trial.kind_of(ep):
            continue
        reg = json.loads((ROOT / "content/learn/uploads.json").read_text()) if (ROOT / "content/learn/uploads.json").exists() else {}
        mine = {vid: r["item"] for vid, r in reg.items() if r.get("slug") == ep.get("slug")}
        for vid, key in mine.items():
            v = {"id": vid}
            if key == "main":
                opts = ep.get("title_options") or []
            elif key == "short":
                opts = ep.get("short_title_options") or []
            else:
                sh = next((s for s in ep.get("shorts", []) if s.get("id") == key), {})
                opts = sh.get("title_options") or []
            if len(opts) >= 2:
                out[v["id"]] = {"kind": "long" if key == "main" else "short", "options": opts, "slug": ep.get("slug")}
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--video", help="one approved title change: the video id (English channel)")
    ap.add_argument("--expect", help="with --video: the live title it must have now, or nothing changes")
    ap.add_argument("--to", help="with --video: the new title (only the title changes)")
    ap.add_argument("--why", help="with --video: the reason, logged in content/learn/title-changes.jsonl")
    a = ap.parse_args()
    if a.video and not (a.expect and a.to and a.why):
        ap.error("--video needs --expect, --to and --why")
    if not a.dry_run:
        stop_check("title change")  # Dec 27: studio.spend runs this after the uploads, also when the stop held them all
    tok = token()
    if a.video:
        from .youtube_upload import channel_ids
        ok, msg = retitle(tok, a.video, a.to, a.expect, a.why, channel_ids()["en"], dry_run=a.dry_run)
        print(msg)
        raise SystemExit(0 if ok else 1)
    ch, _ = req("GET", YT + "channels?part=contentDetails&mine=true", tok)
    up = ch["items"][0]["contentDetails"]["relatedPlaylists"]["uploads"]
    r, _ = req("GET", YT + f"playlistItems?part=contentDetails&maxResults=50&playlistId={up}", tok)
    ids = [i["contentDetails"]["videoId"] for i in r.get("items", [])]
    v, _ = req("GET", YT + "videos?part=snippet,statistics,status,contentDetails&id=" + ",".join(ids), tok)
    now = dt.datetime.now(dt.timezone.utc)
    f = ROOT / "content/learn/uploads.json"
    reg = json.loads(f.read_text()) if f.exists() else {}
    rows = []
    for x in v.get("items", []):
        if x["status"]["privacyStatus"] != "public":
            continue
        pub = dt.datetime.fromisoformat(x["snippet"]["publishedAt"].replace("Z", "+00:00"))
        hours = max(1.0, (now - pub).total_seconds() / 3600)
        views = int(x["statistics"].get("viewCount", 0))
        kind = video_kind(x["id"], x.get("contentDetails", {}).get("duration"), reg)
        rows.append({"x": x, "hours": hours, "views": views, "vph": views / hours, "kind": kind})
    cands = candidates()
    slug = lambda r: (reg.get(r["x"]["id"]) or {}).get("slug")
    rows = [r for r in rows if not lanes.is_lane_slug(slug(r)) and not trial.is_trial_slug(slug(r))]
    changed = 0
    for kind in ("short", "long"):
        recent = [r["vph"] for r in rows if r["kind"] == kind and r["hours"] <= 24 * 7]
        if not recent:
            continue
        med = statistics.median(recent)
        for r in rows:
            x = r["x"]
            c = cands.get(x["id"])
            if not c or r["kind"] != kind:
                continue
            ok, why = should_swap(r["views"], r["hours"], r["vph"], med, len(recent))
            if not ok:
                continue
            sn = x["snippet"]
            if sn["title"].strip() != c["options"][0].strip():
                continue  # already swapped (or edited by the owner): leave it
            new = c["options"][1][:100]
            print(f"{'WOULD SWAP' if a.dry_run else 'SWAP'} {x['id']} ({r['views']} views, {r['vph']:.1f}/h vs median "
                  f"{med:.1f}/h): '{sn['title']}' -> '{new}'")
            if not a.dry_run:
                req("PUT", YT + "videos?part=snippet", tok, {"id": x["id"], "snippet": snippet_body(sn, new)})
                changed += 1
                with HISTORY.open("a") as f:
                    f.write(json.dumps({"date": now.date().isoformat(), "video": x["id"], "lang": "en", "kind": kind,
                                        "from": sn["title"], "to": new, "why": "automatic title swap: " + why,
                                        "views": r["views"], "hours": round(r["hours"], 1), "median_vph": round(med, 2),
                                        "compared": len(recent)}, ensure_ascii=False) + "\n")
    print(f"{changed} title(s) swapped" if not a.dry_run else "dry run done")


if __name__ == "__main__":
    main()
