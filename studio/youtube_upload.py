"""Uploads an APPROVED episode to YouTube and schedules each upload for its posting time.

    python -m studio.youtube_upload episodes/<slug>.json --approve all
    python -m studio.youtube_upload episodes/<slug>.json --approve main,short       # only some
    python -m studio.youtube_upload episodes/<slug>.json --approve all --title 2   # use title option 2
    python -m studio.youtube_upload --test                                         # private test upload

Every item must have passed its gate first (studio/approvals.py: Shorts; studio/longform.py: long videos, owner Dec 8
decision longform-autonomy-dec8); require() is asked again right before each upload. Campaign clips are never uploaded
by this script.
Needs YT_CLIENT_ID, YT_CLIENT_SECRET and YT_REFRESH_TOKEN (environment settings; get the refresh token
once with tools/youtube_auth.py on the owner's computer).
What it sets: title, description, tags, Gaming category, not made for kids, scheduled publish time
(status.publishAt, US Eastern posting schedule), custom thumbnail A on the main video, and the pinned-comment
text posted as the first comment (pinning is manual: YouTube's API can't pin). Not possible through the API:
Test & Compare thumbnails, "Related video" on Shorts, pinning. Results go to output/<slug>/uploaded.json, and a
second run skips anything already uploaded. Other chats/runs have their own output/ folder, so before each
upload studio/postguard.py also checks the registry on every GitHub branch and the channel's own video list
(scheduled ones included); --force overrides it for an intentional re-upload.
"""
import argparse
import datetime as dt
import json
from urllib.parse import parse_qs, urlparse
import os
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path
from zoneinfo import ZoneInfo

from . import approvals, lanes, postguard
from .review_page import extra_time, times_for

ROOT = Path(__file__).resolve().parent.parent
ET = ZoneInfo("America/New_York")


_BY_CHANNEL = {}
_GOT_AT = {}          # when each of those tokens was fetched
TOKEN_KEEP_S = 50 * 60  # Google's access tokens last an hour; a job that waits (the Instagram drain) needs a new one


def channel_ids():
    """{"en": Vice Replay id, "es": Vice Replay en Español id} from config/channel.json."""
    ch = json.loads((ROOT / "config" / "channel.json").read_text())["channels"]
    return {"en": ch["vice-replay"]["channel_id"], "es": ch.get("vice-replay-es", {}).get("channel_id", "")}


def _owner_of(access):
    """Channel id an access token belongs to (1 quota unit)."""
    rq = urllib.request.Request("https://youtube.googleapis.com/youtube/v3/channels?part=id&mine=true",
                                headers={"Authorization": f"Bearer {access}"})
    with urllib.request.urlopen(rq, timeout=30) as r:
        items = json.load(r).get("items") or [{}]
    from . import quota
    quota.spend("GET", "https://youtube.googleapis.com/youtube/v3/channels")
    return items[0].get("id")


SKIPPED = object()  # returned by an upload step that had nothing to do (see the steps list in main)


def shorts_subtitles():
    """Upload subtitle files on Shorts? (config/channel.json `shorts_subtitles`; off since Nov 22: owner wants every quota
    unit spent on posting or answering comments, and Shorts have burned-in captions.)"""
    try:
        return bool(json.loads((ROOT / "config" / "channel.json").read_text()).get("shorts_subtitles", True))
    except (OSError, ValueError):
        return True


def token_for(channel_id, prefer="YT_REFRESH_TOKEN"):
    """Access token for a given channel, whichever YT_*REFRESH_TOKEN setting holds it (Nov 22: the owner's settings
    ended up with the English and Spanish keys swapped; picking by channel, not by name, makes that harmless)."""
    import time
    if channel_id in _BY_CHANNEL and time.time() - _GOT_AT.get(channel_id, time.time()) < TOKEN_KEEP_S:
        return _BY_CHANNEL[channel_id]
    names = [prefer] + sorted(n for n in os.environ if re.fullmatch(r"YT_\w*REFRESH_TOKEN", n) and n != prefer)
    first_error = None
    for n in names:
        if not os.environ.get(n):
            continue
        owner = None
        for attempt in range(4):  # Nov 22: 2 of 6 checks hit a brief network error and reported "no key belongs"
            try:
                acc = token(n)
                owner = _owner_of(acc)
                break
            except SystemExit as e:
                first_error = first_error or e
                break
            except urllib.error.HTTPError as e:
                body = e.read().decode(errors="ignore")
                if e.code == 403 and ("quotaExceeded" in body or "dailyLimitExceeded" in body):
                    from . import quota
                    sys.exit(f"YOUTUBE DAILY QUOTA USED UP: the key is fine; it resets in {quota.reset_in()} "
                             "(midnight Pacific = 3 AM ET). Run the same command again after that.")
                import time
                time.sleep(2 * (attempt + 1))
            except (urllib.error.URLError, OSError):
                import time
                time.sleep(2 * (attempt + 1))
        if owner is None:
            continue
        if owner == channel_id:
            if n != prefer:
                why = "holds another channel's key" if os.environ.get(prefer) else "isn't set in this session"
                print(f"(note: {prefer} {why}; using {n}, which belongs to {channel_id})", file=sys.stderr)
            _BY_CHANNEL[channel_id] = acc
            _GOT_AT[channel_id] = time.time()
            return acc
    if first_error:
        raise first_error
    sys.exit(f"No saved YouTube key (YT_*REFRESH_TOKEN) belongs to channel {channel_id}. Reconnect it with "
             "tools/youtube_auth.py and save the key in the environment settings.")


def token(refresh_env=None):
    """Access token. With no argument: the English channel's key, found by channel (see token_for). With a setting
    name: exactly that setting's key (used to diagnose which channel a setting holds)."""
    if refresh_env is None:
        try:
            ids = channel_ids()
        except (OSError, ValueError, KeyError):
            ids = {}
        if ids.get("en"):
            return token_for(ids["en"], "YT_REFRESH_TOKEN")
        refresh_env = "YT_REFRESH_TOKEN"
    need = ["YT_CLIENT_ID", "YT_CLIENT_SECRET", refresh_env]
    missing = [k for k in need if not os.environ.get(k)]
    if missing:
        sys.exit("Missing " + ", ".join(missing) + ": add them in the environment's settings (see tools/youtube_auth.py).")
    data = urllib.parse.urlencode({"client_id": os.environ["YT_CLIENT_ID"], "client_secret": os.environ["YT_CLIENT_SECRET"],
                                   "refresh_token": os.environ[refresh_env], "grant_type": "refresh_token"}).encode()
    try:
        with urllib.request.urlopen(urllib.request.Request("https://oauth2.googleapis.com/token", data=data), timeout=30) as r:
            return json.load(r)["access_token"]
    except urllib.error.HTTPError as e:
        body = e.read().decode(errors="ignore")
        if "invalid_grant" in body:
            sys.exit("YOUTUBE CONNECTION EXPIRED: the weekly YouTube permission ran out. Reconnect on your Mac with "
                     "tools/youtube_auth.py (Terminal step) and paste the new YT_REFRESH_TOKEN into the environment "
                     "settings. Until then, upload by hand from the review page.")
        sys.exit(f"YouTube sign-in failed ({e.code}): {body[:300]}")


def oauth_url(url):
    """Signed-in Data API calls go to youtube.googleapis.com: the session's network proxy adds the read-only API key
    to www.googleapis.com, and YouTube then refuses writes with 401 "API keys are not supported" (Dec 20, a
    description correction). Upload endpoints (/upload/youtube/...) are left as they are."""
    return url.replace("https://www.googleapis.com/youtube/", "https://youtube.googleapis.com/youtube/", 1)


def req(method, url, tok, body=None, ctype="application/json", headers=None):
    url = oauth_url(url)
    data = json.dumps(body).encode() if isinstance(body, (dict, list)) else body
    h = {"Authorization": f"Bearer {tok}", **({"Content-Type": ctype} if data is not None else {}), **(headers or {})}
    from . import quota
    try:
        with urllib.request.urlopen(urllib.request.Request(url, data=data, method=method, headers=h), timeout=600) as r:
            raw = r.read()
            quota.spend(method, url)
            return (json.loads(raw) if raw else {}), r.headers
    except urllib.error.HTTPError as e:
        body = e.read().decode(errors="ignore")
        if e.code == 403 and ("quotaExceeded" in body or "dailyLimitExceeded" in body):
            quota.mark_exhausted()
            sys.exit(f"YOUTUBE DAILY QUOTA USED UP ({method} {url.split('?')[0].rsplit('/', 1)[-1]}): nothing was posted. "
                     f"It resets in {quota.reset_in()}; run the same command again after that.")
        quota.spend(method, url)  # YouTube charges failed calls too
        sys.exit(f"YouTube error {e.code} on {method} {url.split('?')[0]}: {body[:600]}")


def yt_safe(text):
    """YouTube rejects titles/descriptions containing < or > (400 invalidDescription, Nov 21: "Settings > Gameplay")."""
    return (text or "").replace(">", "→").replace("<", "‹")


BASE_TAGS = ["GTA 6", "GTA VI", "Grand Theft Auto VI", "GTA 6 Shorts"]


def clean_tags(tags, base=BASE_TAGS):
    """Tags for one video: the topic's own tags first, then the channel basics; no duplicates (any case), no < > #,
    within YouTube's 500-character budget (a tag with spaces counts 2 more for its quotes, plus 1 per comma).
    Nov 22: Shorts from Short-only episodes had gone up with no tags at all (tags.txt is written for main videos only)."""
    out, seen, total = [], set(), 0
    for t in list(tags or []) + list(base or []):
        t = " ".join(str(t).replace("<", "").replace(">", "").replace("#", "").split())
        if not t or t.lower() in seen:
            continue
        cost = len(t) + (2 if " " in t else 0) + (1 if out else 0)
        if total + cost > 500:
            continue
        out.append(t)
        seen.add(t.lower())
        total += cost
    return out


SUBSCRIBE = {  # Nov 24 (owner: "work on how to get subscribers"): a one-tap subscribe link (YouTube opens the
    # subscribe pop-up) right after the description's first paragraph, the part people see without expanding
    "en": "🔔 Subscribe for daily GTA 6: https://www.youtube.com/@ViceReplayTV-q8s?sub_confirmation=1",
    "es": "🔔 Suscríbete para GTA 6 cada día: https://www.youtube.com/@vicereplayes?sub_confirmation=1",
}


def with_subscribe(description, lang="en"):
    """description with the channel's subscribe link after its first paragraph (once)."""
    line = SUBSCRIBE.get(lang)
    if not line or "sub_confirmation" in description:
        return description
    head, sep, rest = description.partition("\n\n")
    return head.rstrip() + "\n\n" + line + ("\n\n" + rest if sep else "")


def upload(tok, path, title, description, tags, publish_at=None, privacy="public", es=None, lang="en", notify=True):
    """notify=False (Dec 24, decision brand-lanes-dec24): no subscriber alert for a video without GTA 6. YouTube sends at
    most 3 alerts per channel in 24 hours, so the daily GTA 6 Shorts keep theirs."""
    description = with_subscribe(description, lang)
    title, description = yt_safe(title), yt_safe(description)
    if es:
        es = {k: yt_safe(v) if isinstance(v, str) else v for k, v in es.items()}
    status = {"selfDeclaredMadeForKids": False, "embeddable": True}
    if publish_at:
        status.update(privacyStatus="private", publishAt=publish_at)
    else:
        status["privacyStatus"] = privacy
    meta = {"snippet": {"title": title[:100], "description": description[:4900], "tags": tags[:30],
                        "categoryId": "20", "defaultLanguage": lang, "defaultAudioLanguage": lang},
            "status": status}
    parts = "snippet,status"
    if es and es.get("title"):
        # Spanish title/description: YouTube shows them to Spanish-speaking viewers automatically
        meta["localizations"] = {"es": {"title": es["title"][:100], "description": (es.get("description") or "")[:4900]}}
        parts += ",localizations"
    size = Path(path).stat().st_size
    _, h = req("POST", f"https://www.googleapis.com/upload/youtube/v3/videos?uploadType=resumable&part={parts}"
                + ("" if notify else "&notifySubscribers=false"),
               tok, meta, headers={"X-Upload-Content-Type": "video/mp4", "X-Upload-Content-Length": str(size)})
    loc = h["Location"]
    with open(path, "rb") as f:
        video, _ = req("PUT", loc, tok, f.read(), ctype="video/mp4")
    return video


def set_thumbnail(tok, vid, jpg):
    if Path(jpg).exists():
        req("POST", f"https://www.googleapis.com/upload/youtube/v3/thumbnails/set?videoId={vid}", tok,
            Path(jpg).read_bytes(), ctype="image/jpeg")


def stop_check(what):
    """End with a clean message while the emergency stop is on. Dec 27 (decision emergency-stop): called where something
    goes out, not inside req(), because making a video private and removing links must keep working during a stop."""
    from . import safety
    try:
        safety.check(what)
    except safety.Stopped as e:
        sys.exit(str(e))


def comment(tok, vid, text):
    if text:
        stop_check("comment")
        req("POST", "https://youtube.googleapis.com/youtube/v3/commentThreads?part=snippet", tok,
            {"snippet": {"videoId": vid, "topLevelComment": {"snippet": {"textOriginal": text}}}})


def register_upload(slug, key, vid, title):
    """Committed registry (content/learn/uploads.json): YouTube id -> episode slug + item, so scheduled runs
    (title swaps, retention, dashboard) know which script made which video even without the output/ folder."""
    reg_file = ROOT / "content" / "learn" / "uploads.json"
    reg = json.loads(reg_file.read_text()) if reg_file.exists() else {}
    reg[vid] = {"slug": slug, "item": key, "title": title, "uploaded": dt.datetime.now(dt.timezone.utc).isoformat()[:19]}
    from .safety import write_json  # Dec 1: atomic
    write_json(reg_file, reg, trailing_newline=False)


def reply(tok, parent_id, text):
    req("POST", "https://youtube.googleapis.com/youtube/v3/comments?part=snippet", tok,
        {"snippet": {"parentId": parent_id, "textOriginal": text}})


def post_replies(tok, ep, done, done_file):
    """Post the approved comment_replies (each has the comment's url with &lc=<comment id>). Skips ones already sent
    (here or by studio.replies). Dec 27: same checks, cap, stop and one-send rule as studio.replies (send_all)."""
    from . import replies
    items = [{"id": parse_qs(urlparse(r.get("url", "")).query).get("lc", [None])[0], "reply": r.get("reply"),
              "author": r.get("author")} for r in ep.get("comment_replies", [])]
    seen = set(done.get("replies", [])) | replies.load_done()
    ids = set(done.get("replies", [])) | {i["id"] for i in items if i["id"]}

    def save():
        done["replies"] = sorted(ids & seen)
        done_file.parent.mkdir(parents=True, exist_ok=True)
        done_file.write_text(json.dumps(done, indent=2))
        replies.save_done(seen)
    _, stopped = replies.send_all(tok, [i for i in items if i["id"]], seen, save)
    if stopped:
        print(f"! {stopped}")
    save()


def spanish_srt(timings_file):
    """Spanish subtitles from the episode's per-segment Spanish text, timed to the narration."""
    return srt_from_timings(timings_file, "text_es")


def english_srt(timings_file):
    """English subtitles from the exact narration script. YouTube's auto-captions mangle names (BrycexD, Squalo,
    Leonida); captions are indexed for Shorts search, so our own track makes each Short findable by its real words."""
    return srt_from_timings(timings_file, "text")


def srt_from_timings(timings_file, key):
    if not timings_file or not Path(timings_file).exists():
        return None
    segs = [x for x in json.loads(Path(timings_file).read_text()) if x.get(key)]
    if not segs:
        return None

    def ts(t):
        ms = int(round(t * 1000))
        return f"{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}"
    cues, n = [], 0
    for sg in segs:
        words = sg[key].split()
        k = max(1, -(-len(words) // 8))  # number of lines, then split the words evenly across them
        size = -(-len(words) // k)
        chunks = [" ".join(words[i:i + size]) for i in range(0, len(words), size)]
        span, t = sg["end"] - sg["start"], sg["start"]
        total = sum(len(c) for c in chunks) or 1
        for c in chunks:
            d = span * len(c) / total
            n += 1
            cues.append(f"{n}\n{ts(t)} --> {ts(t + d)}\n{c}\n")
            t += d
    return "\n".join(cues)


def upload_caption(tok, vid, srt, lang="es", name="Español"):
    boundary = "vrboundary7f3a"
    meta = json.dumps({"snippet": {"videoId": vid, "language": lang, "name": name, "isDraft": False}})
    body = (f"--{boundary}\r\nContent-Type: application/json; charset=UTF-8\r\n\r\n{meta}\r\n"
            f"--{boundary}\r\nContent-Type: application/octet-stream\r\n\r\n{srt}\r\n--{boundary}--").encode()
    req("POST", "https://www.googleapis.com/upload/youtube/v3/captions?uploadType=multipart&part=snippet", tok, body,
        ctype=f"multipart/related; boundary={boundary}")


PLAYLISTS = {"main": "GTA 6 News & Guides", "short": "GTA 6 Shorts", "news": "GTA 6 Streamer & Breaking News"}
_playlist_cache = {}


def add_to_playlist(tok, vid, title):
    """Adds the video to the named playlist, creating the playlist (public) the first time."""
    yt = "https://youtube.googleapis.com/youtube/v3/"
    if not _playlist_cache:
        r, _ = req("GET", yt + "playlists?part=snippet&mine=true&maxResults=50", tok)
        _playlist_cache.update({p["snippet"]["title"]: p["id"] for p in r.get("items", [])})
    if title not in _playlist_cache:
        r, _ = req("POST", yt + "playlists?part=snippet,status", tok,
                   {"snippet": {"title": title, "description": f"{title} from Vice Replay: GTA's wildest moments. On replay."
                                if "GTA" in title.upper() else f"{title} · Vice Replay",
                                "defaultLanguage": "en"}, "status": {"privacyStatus": "public"}})
        _playlist_cache[title] = r["id"]
    try:  # a playlist created a moment ago can answer 404 here for a little while: treat it as empty
        existing, _ = req("GET", yt + f"playlistItems?part=id&playlistId={_playlist_cache[title]}&videoId={vid}", tok)
    except SystemExit:
        existing = {}
    if existing.get("items"):
        return  # already in this playlist
    # a brand-new playlist (or video) can briefly return 409/503; wait and retry a few times
    import time
    for attempt in range(4):
        try:
            req("POST", yt + "playlistItems?part=snippet", tok,
                {"snippet": {"playlistId": _playlist_cache[title], "resourceId": {"kind": "youtube#video", "videoId": vid}}})
            return
        except SystemExit:
            if attempt == 3:
                raise
            time.sleep(5 * (attempt + 1))


SLOT_LEAD = dt.timedelta(minutes=20)  # the upload and YouTube's processing must finish before the publish time


def slot(day, hhmm, now=None):
    """'3:30 PM' on day (ET) -> RFC3339 UTC, or None when that time is less than SLOT_LEAD away or has passed. Dec 22
    (audit, publish chain): None used to mean "publish now", so a late run made a Short public up to 20 minutes before
    its slot; callers now HOLD the item on None (only an explicit --now posts immediately)."""
    t = dt.datetime.strptime(hhmm, "%I:%M %p").time()
    when = dt.datetime.combine(day, t, ET)
    if when <= (now or dt.datetime.now(ET)) + SLOT_LEAD:
        return None
    return when.astimezone(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def live_id(slug, key, titles, guard):
    """Dec 22 (audit PC-3): the REAL YouTube id of this item when the registry (any branch) or the channel's own list
    (same title) has it, else None; approvals.json never gets a description where an id belongs."""
    reg, live = guard
    vid = next((v for v, r in reg.items() if (r.get("slug"), r.get("item")) == (slug, key)), None)
    return vid or next((live[postguard.norm(t)] for t in titles if t and postguard.norm(t) in live), None)


def record_found(slug, key, vid, title):
    """Reconcile a FAILED/UPLOADING gate record with the video found on the channel; when that record now holds the
    id, the registry gets it too (so the queue, verify and the map series see the upload). Returns the record."""
    before = (approvals._load().get(approvals.key_of(slug, key, "youtube-en")) or {}).get("state")
    rec = approvals.reconcile(slug, key, "youtube-en", found_id=vid)
    if before in ("FAILED", "UPLOADING") and vid and (rec or {}).get("video_id") == vid and \
            (rec or {}).get("state") == "SCHEDULED":
        reg_file = ROOT / "content" / "learn" / "uploads.json"
        reg = json.loads(reg_file.read_text()) if reg_file.exists() else {}
        if vid not in reg:
            register_upload(slug, key, vid, title)
    return rec


def reconcile_item(ep, key, tok=None, guard=None):
    """Dec 22 (audit PC-2): `python -m studio.approvals reconcile ... --platform youtube-en`. A FAILED or UPLOADING
    gate record asks YouTube (registry on every branch + the channel's upload list) and records the answer. Never
    uploads. Returns one report line."""
    slug = ep["slug"]
    rec = approvals._load().get(approvals.key_of(slug, key, "youtube-en")) or {}
    if rec.get("state") not in ("FAILED", "UPLOADING"):
        return f"{slug} ({key}) youtube-en is {rec.get('state')}: nothing to reconcile"
    tok = tok or token()
    guard = guard or (postguard.registry_entries(), postguard.channel_titles(tok, req))
    title = rec.get("title") or ""
    vid = live_id(slug, key, title_candidates(ep, key, title), guard)
    rec = record_found(slug, key, vid, title) if vid else approvals.reconcile(slug, key, "youtube-en")
    if vid:
        return f"{slug} ({key}) youtube-en: already on YouTube ({vid}): recorded as {rec.get('state')}"
    return (f"{slug} ({key}) youtube-en: not on YouTube: {rec.get('state')}" +
            (" (the last attempt is under 30 min old: it may still be running and the channel's lists can lag; "
             "ask again later)" if rec.get("state") in ("FAILED", "UPLOADING") else ""))


def title_candidates(ep, key, title):
    """The title being posted plus every title option of that item (a swap may have renamed the live one)."""
    if key == "main":
        opts = ep.get("title_options") or [ep.get("title")]
    elif key == "short":
        opts = ep.get("short_title_options") or [ep.get("short_title")]
    else:
        opts = next((s.get("title_options") or [s.get("title")] for s in ep.get("shorts", []) if s.get("id") == key), [])
    return [title] + [o for o in opts if o]


def parse_short_txt(p):
    txt = Path(p).read_text() if Path(p).exists() else ""
    title = txt.split("TITLE\n", 1)[-1].split("\n", 1)[0].strip() if "TITLE" in txt else ""
    desc = txt.split("DESCRIPTION\n", 1)[-1].strip() if "DESCRIPTION" in txt else ""
    return title, desc


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("episode", nargs="?")
    ap.add_argument("--approve", default="", help="all, or a comma list of: main, short, news, replies (or a Short id); all includes replies")
    ap.add_argument("--title", type=int, default=1, help="which title option to use for the main video (1-3)")
    ap.add_argument("--date", help="posting date YYYY-MM-DD (default today, ET)")
    ap.add_argument("--at", help='override the posting time for every approved item, e.g. "9:30 PM" (ET)')
    ap.add_argument("--now", action="store_true", help="publish immediately (public) instead of at the schedule times")
    ap.add_argument("--test", action="store_true", help="upload a 5-second private test video and report its status")
    ap.add_argument("--comment", nargs=2, metavar=("VIDEO_ID", "TEXT"), action="append",
                    help="post TEXT as a comment on VIDEO_ID (repeatable); use once the video is public")
    ap.add_argument("--captions-backfill", action="store_true",
                    help="add the English subtitle track to uploads in output/*/uploaded.json that don't have one yet")
    ap.add_argument("--backfill-limit", type=int, default=10,
                    help="max videos per --captions-backfill run (~450 quota units each; YouTube allows 10,000 a day)")
    ap.add_argument("--force", action="store_true",
                    help="upload even if another chat/run already posted this item (registry or same title on the channel)")
    a = ap.parse_args()
    tok = token()
    if not a.test:  # never post with a token that belongs to another channel (e.g. the Spanish one saved by mistake)
        mine, _ = req("GET", "https://youtube.googleapis.com/youtube/v3/channels?part=id&mine=true", tok)
        want = json.loads((ROOT / "config" / "channel.json").read_text())["channels"]["vice-replay"]["channel_id"]
        got = (mine.get("items") or [{}])[0].get("id")
        if got != want:
            sys.exit(f"YT_REFRESH_TOKEN belongs to channel {got}, not Vice Replay ({want}). Nothing was posted. "
                     f"The Spanish channel's token goes in YT_ES_REFRESH_TOKEN; reconnect Vice Replay with "
                     f"tools/youtube_auth.py (no --es).")

    if a.captions_backfill:
        # YouTube gives 10,000 quota units a day; each video here costs ~450 (list 50 + insert 400). Newest first and
        # at most --backfill-limit per day, so the day's uploads and pinned comments (50 each) still have quota.
        reg_file = ROOT / "content" / "learn" / "uploads.json"
        when = {vid: r.get("uploaded", "") for vid, r in (json.loads(reg_file.read_text()) if reg_file.exists() else {}).items()}
        todo = []
        for f in sorted((ROOT / "output").glob("*/uploaded.json")):
            for key, rec in json.loads(f.read_text()).items():
                if isinstance(rec, dict) and rec.get("id"):
                    todo.append((when.get(rec["id"], ""), f, key, rec))
        from . import quota
        try:  # new uploads in today's free slots come first; the backfill only gets what's left after them
            lane = set(quota.lane_slots("en"))  # that daily slot may stay empty: it holds no units back
            free_today = len([t for t in quota.free_slots(quota.scheduled(tok), 1)[0][1] if t not in lane])
        except SystemExit:
            free_today = 2
        limit = min(a.backfill_limit, quota.spare_units(free_today) // 450)
        print(f"Backfill budget: {limit} video(s) (quota left ~{quota.left_today():,}; {free_today} free slot(s) today "
              f"keep ~{free_today * quota.UPLOAD:,} for uploads).")
        added = 0
        for _, f, key, rec in sorted(todo, key=lambda t: t[0], reverse=True):
            if added >= limit:
                print(f"Stopped at {limit} today to keep quota for uploads; run again tomorrow for the rest.")
                break
            if key != "main" and not shorts_subtitles():  # Nov 26: no subtitle files on Shorts (owner's quota rule)
                continue
            slug = f.parent.name
            name = f"{slug}" if key == "main" else f"{slug}-short" + ("" if key == "short" else f"-{key}")
            en = english_srt(f.parent / f"{name}.timings.json")
            if not en:
                continue
            have, _ = req("GET", f"https://youtube.googleapis.com/youtube/v3/captions?part=snippet&videoId={rec['id']}", tok)
            if any(c["snippet"].get("language") == "en" and c["snippet"].get("trackKind") != "asr" for c in have.get("items", [])):
                continue
            upload_caption(tok, rec["id"], en, lang="en", name="English")
            added += 1
            print(f"English subtitles added: {rec['id']} ({slug} {key})")
        print(f"{added} English subtitle track(s) added.")
        return

    if a.comment:
        from . import comments  # Dec 27: every check of studio.comments (stop, public, ours, duplicate, text, links)
        for vid, text in a.comment:
            try:
                comments.post(vid, text, "en", req=req, tok=tok)
                print(f"commented on {vid}")
            except (comments.Fail, SystemExit) as e:
                print(f"! comment on {vid} failed: {e}")
        return

    if a.test:
        stop_check("test upload")
        clip = ROOT / "output" / "_upload_test.mp4"
        clip.parent.mkdir(exist_ok=True)
        os.system(f"ffmpeg -v error -y -f lavfi -i color=c=0x0d0717:s=1080x1920:d=5 -f lavfi -i anullsrc=r=48000:cl=stereo "
                  f"-t 5 -c:v libx264 -pix_fmt yuv420p -c:a aac '{clip}'")
        v = upload(tok, clip, "Vice Replay upload test (delete me)", "Test upload from the Vice Replay machine.", [],
                   privacy="unlisted")
        print(json.dumps({"id": v["id"], "requested": "unlisted", "got": v.get("status", {}).get("privacyStatus"),
                          "url": f"https://www.youtube.com/watch?v={v['id']}"}, indent=2))
        print("If 'got' is 'private' instead of 'unlisted', YouTube locks uploads from this API project until it passes "
              "the YouTube API audit.")
        return

    if not a.episode or not a.approve:
        sys.exit("Give the episode and --approve (each item must have passed its gate: studio.approvals evaluate).")
    ep = json.loads(Path(a.episode).read_text())
    if ep.get("es_only"):  # Nov 22: a whole episode made for the Spanish channel (e.g. gta6-money-chart-es)
        print(f"{ep['slug']}: Spanish channel only; nothing to upload on the English channel "
              f"(python -m studio.youtube_es {a.episode} --approve short ...)")
        return
    slug = ep["slug"]
    out = ROOT / "output" / slug
    day = dt.date.fromisoformat(a.date) if a.date else dt.datetime.now(ET).date()
    t_main, t_short, t_news = times_for(day)
    t_extra = extra_time(day)
    if a.at:
        t_main = t_short = t_news = t_extra = a.at
    want = {x.strip() for x in a.approve.split(",")}
    allow = lambda key: "all" in want or key in want
    done_file = out / "uploaded.json"
    done = json.loads(done_file.read_text()) if done_file.exists() else {}
    tags = [t.strip() for t in (out / "tags.txt").read_text().split(",")] if (out / "tags.txt").exists() else []

    jobs = []
    if allow("main") and (out / f"{slug}.mp4").exists():
        titles = ep.get("title_options") or [ep["title"]]
        title = titles[min(a.title, len(titles)) - 1]
        pin_main = ep.get("pinned_comment")
        aff_cfg = ROOT / "content" / "affiliate.json"
        from . import longform
        # Dec 8: licensing hold: no affiliate line on a long video until a written permission is saved
        if pin_main and ep.get("pin_affiliate", True) and aff_cfg.exists() and longform.licensing_cleared():
            from . import affiliate  # Dec 1: same property gate as descriptions (YouTube isn't a listed property)
            cfg = json.loads(aff_cfg.read_text())
            names = affiliate.sets_for(ep, cfg, prop="youtube-en")
            first = next((it for n in names for it in cfg["sets"].get(n, [])), None) if cfg.get("enabled") else None
            if first:
                url = first[1] + ("&" if "?" in first[1] else "?") + "tag=" + cfg["tag"]
                pin_main = f"{pin_main}\n\n{first[0]}: {url} (affiliate link)"
        jobs.append(("main", out / f"{slug}.mp4", title, (out / "description.txt").read_text(),
                     clean_tags(tags or ep.get("tags"), base=lanes.base_tags(ep) if ep.get("lane") else BASE_TAGS), t_main,
                     out / "thumbnail-a.jpg", pin_main, ep.get("es"), out / f"{slug}.timings.json",
                     ep.get("playlist") or (lanes.playlist(ep) if ep.get("lane") else PLAYLISTS["main"])))
    shorts = ([{"id": "", "pinned_comment": ep.get("short_pinned_comment") or ep.get("pinned_comment"),
                "playlist": ep.get("short_playlist")}]
              if ep.get("short") else []) + ep.get("shorts", [])
    for k, sh in enumerate(shorts):
        key = "short" if not sh.get("id") else sh["id"]
        name = f"{slug}-short" + (f"-{sh['id']}" if sh.get("id") else "")
        if not allow(key) or not (out / f"{name}.mp4").exists():
            continue
        if sh.get("replaced_by"):  # a newer version of this Short is its own episode (Nov 22: graph/evidence remakes)
            print(f"skip {key}: replaced by {sh['replaced_by']}")
            continue
        if sh.get("es_only"):  # owner's call per Short (Nov 22: the GTA 5 money Short goes to the Spanish channel only)
            print(f"skip {key}: Spanish channel only ({sh['es_only'] if isinstance(sh['es_only'], str) else 'es_only'})")
            continue
        title, desc = parse_short_txt(out / f"{name}.txt")
        es = sh.get("es") or (ep.get("short_es") if not sh.get("id") else None)
        playlist = sh.get("playlist") or (lanes.playlist(ep) if ep.get("lane") else
                                          PLAYLISTS["short"] if not sh.get("id") else PLAYLISTS["news"])
        jobs.append((key, out / f"{name}.mp4", title or sh.get("title") or ep["title"], desc,
                     clean_tags(sh.get("tags") or ep.get("tags") or tags,
                                base=lanes.base_tags(ep) if ep.get("lane") else BASE_TAGS),
                     # by name first, like studio.youtube_es (Nov 22: a "news" Short listed first landed on the
                     # 10 AM slot next to another IShowSpeed Short); position only for other ids
                     {"short": t_short, "news": t_news, "tips": t_extra}.get(
                         key, t_short if k == 0 else t_news if k == 1 else t_extra),
                     None, sh.get("pinned_comment"), es, out / f"{name}.timings.json",
                     playlist))

    # the site guide may spell the slug "gta-6-..." while the episode says "gta6-..."
    # Nov 22: only exact slug matches got a link, so almost no video sent viewers to the site. Now: the episode's own
    # "guide" (site/guides/<slug>.json), else a same-name guide, else the guides index.
    # Dec 8: one function (studio/longform.py) builds the sent description, so the long-form gate checks exactly it
    from . import longform
    guard = None
    recent = None
    passed, blocked = [], []     # what the gate said about each item, for the replies below
    for key, path, title, desc, tg, when, thumb, pin, es, timings, playlist in jobs:
        desc = longform.final_description(ep, desc, es_channel=bool(channel_ids().get("es")), root=ROOT)
        if key in done:
            passed.append(key)   # it went through the gate when it was uploaded
            print(f"skip {key}: already uploaded ({done[key]['url']})")
            continue
        if not a.force:  # other chats/runs have their own output/ folder: ask GitHub and the channel itself
            if guard is None:
                guard = (postguard.registry_entries(), postguard.channel_titles(tok, req))
            why = postguard.youtube_duplicate(slug, key, title_candidates(ep, key, title), *guard)
            if not why:  # Nov 24: same story under a different title (e.g. two breaking-news runs)
                if recent is None:
                    recent = postguard.channel_recent(tok, req)
                why = postguard.same_story(title_candidates(ep, key, title), recent)
            if why:
                print(f"skip {key}: {why}. Another chat or run already posted it; --force uploads anyway.")
                # Dec 22 (audit PC-3): the real id (registry or the same title on the channel); a same-story match
                # without one leaves a failed record held instead of storing a description as its video id
                found = live_id(slug, key, title_candidates(ep, key, title), guard)
                if found:
                    record_found(slug, key, found, title)
                continue
            approvals.reconcile(slug, key, "youtube-en")  # a failed earlier attempt that never reached YouTube
        # Directive v2.0 (Nov 26): only the exact package the owner approved, for this platform and this time
        try:
            approvals.require(slug, key, "youtube-en", title=title, video=path,
                              publish="now" if a.now else (day.isoformat(), when))
        except approvals.Blocked as e:
            print(f"BLOCKED {key}: {e}")
            blocked.append(key)
            continue
        passed.append(key)
        publish_at = None if a.now else slot(day, when)
        if publish_at is None and not a.now:  # Dec 22 (audit, publish chain): never public before its slot
            print(f"HOLD {key}: the {day} {when} ET slot is less than {int(SLOT_LEAD.total_seconds() // 60)} min away: "
                  f"too close to schedule, and it is never published early; nothing uploaded (book a later slot)")
            continue
        print(f"uploading {key}: {title}  ->  {'now' if not publish_at else when + ' ET'}")
        approvals.set_state(slug, key, "youtube-en", "UPLOADING", "upload started")
        try:
            v = upload(tok, path, title, desc, tg, publish_at, es=es, notify=not (ep.get("lane") or ep.get("trial")))
        except BaseException as e:  # timeouts included: the next run asks YouTube before trying again
            approvals.set_state(slug, key, "youtube-en", "FAILED", f"upload error: {str(e)[:160]}")
            approvals.upload_result(False, f"{slug} {key}: {str(e)[:100]}")
            raise
        vid = v["id"]
        approvals.set_state(slug, key, "youtube-en", "SCHEDULED" if publish_at else "PUBLISHED",
                            f"uploaded, scheduled {day} {when} ET" if publish_at else "uploaded, public now",
                            video_id=vid)
        approvals.upload_result(True)
        done[key] = {"id": vid, "url": f"https://www.youtube.com/watch?v={vid}", "title": title,
                     "scheduled_et": when if publish_at else "published now",
                     "privacy_returned": v.get("status", {}).get("privacyStatus")}
        done_file.write_text(json.dumps(done, indent=2))
        register_upload(slug, key, vid, title)
        srt, en_srt = spanish_srt(timings), english_srt(timings)
        # Nov 25: a step whose condition is false returns SKIPPED, so the report says "skipped" instead of a false
        # "ok" (the trivia upload reported subtitles "ok" when no timings file existed and nothing was sent).
        steps = [("thumbnail", lambda: set_thumbnail(tok, vid, thumb) if thumb else SKIPPED),
                 ("english_subtitles", lambda: upload_caption(tok, vid, en_srt, lang="en", name="English")
                  if en_srt and (key == "main" or shorts_subtitles()) else SKIPPED),
                 # Nov 22: Shorts also post on Vice Replay en Español, so the Spanish track on the English Short is
                 # redundant (400 quota units each; 13 caption uploads were ~30% of the day that ran out). Long videos
                 # stay English-only on YouTube, so they keep their Spanish subtitles.
                 ("spanish_subtitles", lambda: upload_caption(tok, vid, srt)
                  if srt and not (key != "main" and (channel_ids().get("es") or not shorts_subtitles())) else SKIPPED),
                 ("playlist", lambda: add_to_playlist(tok, vid, playlist))]
        done[key]["spanish_title"] = "yes" if es and es.get("title") else "no (episode has no 'es')"
        if publish_at:
            done[key]["comment"] = "pending: post after it goes live"
            done[key]["comment_text"] = pin or ""
        else:
            steps.append(("comment", lambda: comment(tok, vid, pin)))
        for step, fn in steps:
            try:
                done[key][step] = "skipped" if fn() is SKIPPED else "ok"
            except SystemExit as e:
                done[key][step] = f"failed: {e}"
                print(f"  ! {step} failed for {key}: {e}")
            done_file.write_text(json.dumps(done, indent=2))
    if allow("replies") and ep.get("comment_replies"):
        # Dec 27: they used to go out before any gate call, even when the video itself was then BLOCKED
        if not jobs:             # --approve replies: the video must have been uploaded (through the gate) before
            passed = [k for k, d in done.items() if isinstance(d, dict) and d.get("id")]
        if passed and not blocked:
            post_replies(tok, ep, done, done_file)
        else:
            print("HOLD replies: " + (f"{', '.join(blocked)} did not pass the gate" if blocked else
                                      "no item of this episode passed the gate here") +
                  "; no reply sent (python -m studio.replies answers comments on its own)")
    print(json.dumps(done, indent=2))
    later = [(d["id"], d["comment_text"], d["scheduled_et"]) for d in done.values()
             if isinstance(d, dict) and str(d.get("comment", "")).startswith("pending") and d.get("comment_text")]
    if later:
        last = max(later, key=lambda x: dt.datetime.strptime(x[2], "%I:%M %p"))[2]
        # Phase 6 #8: the safe comment tool (channel check, public check, no duplicate, affiliate policy, read-back)
        cmd = "\n".join(f"python -m studio.comments post {v} --text {json.dumps(t, ensure_ascii=False)}" for v, t, _ in later)
        print(f"\nCOMMENTS TO POST AFTER {last} ET (videos are private until then):\n{cmd}")


if __name__ == "__main__":
    main()
