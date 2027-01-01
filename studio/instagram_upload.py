"""Post an approved Short to Instagram as a Reel (Instagram API with Instagram Login; Creator/Business account).

    python -m studio.instagram_upload output/<slug>/<file>.mp4 --caption "..."        # post now
    python -m studio.instagram_upload --check                                          # test the connection
    python -m studio.instagram_upload --episode episodes/<slug>.json [--item news]     # post an episode's Short
    python -m studio.instagram_upload --queue        # post the next due Reel of content/learn/reels_queue.json
    python -m studio.instagram_upload --queue --drain 4   # post due items one by one, IG_MIN_GAP_MIN apart (run it in
                                                          # the background: it waits between posts; cap still applies)

Posting by hand (a file, --episode, --carousel) asks the same questions as the queue first: the 4-a-day cap, the spacing,
the same caption already posted, the Short public on YouTube. --force skips those four (only when the owner asked for
exactly that post), never the emergency stop.

Setup (once, owner): see content/archive/instagram-setup-2026-11-19.md. Needs:
- env var IG_USER_ID (the Instagram account's numeric id; not secret),
- a System User access token (Meta app > Instagram > API setup with unified login) saved as a network secret for
  graph.facebook.com (Authorization: Bearer) via request_credential, so it never appears in files or chat.
  (Older Instagram-Login apps: token for graph.instagram.com and IG_GRAPH_HOST=graph.instagram.com.)
Instagram fetches the video from a public URL, so the main chat puts the file on vicereplay.com/r/<random>.mp4
(GitHub Pages) for a few minutes and removes it after publishing. Same approval rules as YouTube: only post what
the owner approved (an approved Short may go to Reels too once the owner switched Reels posting on).
"""
import argparse
import contextlib
import fcntl
import hashlib
import json
import os
import re
import secrets
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

from . import lanes, safety

ROOT = Path(__file__).resolve().parent.parent
SITE = ROOT.parent / "vicereplay-site"
# Meta's newer apps use the unified login (Facebook Login for Business, System User token) on graph.facebook.com;
# older "Instagram Login" apps use graph.instagram.com. IG_GRAPH_HOST picks one (default: the unified login).
API = f"https://{os.environ.get('IG_GRAPH_HOST', 'graph.facebook.com')}/v21.0/"


CAPTION_MAX = 2200


def call(method, path, params=None):
    data = urllib.parse.urlencode(params or {}).encode() if method == "POST" else None
    url = API + path + ("?" + urllib.parse.urlencode(params) if method == "GET" and params else "")
    # The proxy injects "Authorization: Bearer <token>" for the Graph host; a dummy keeps clients happy.
    req = urllib.request.Request(url, data=data, method=method, headers={"Authorization": "Bearer proxy-injected"})
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        sys.exit(f"Instagram API {e.code}: {e.read().decode(errors='ignore')[:400]}")


class SiteGitError(RuntimeError):
    pushed = False  # True once a push was tried: the file may be public even though the command failed


SITE_TIP = "refs/vice-replay/instagram-tip"  # our own ref: another session's fetch can overwrite FETCH_HEAD in between
STILL_PUBLIC = []  # r/ files this run could not take down again


def _site_commit(msg, add=None, remove=(), tries=3):
    """Add ({"r/x.mp4": file}) or remove (["r/x.mp4"]) temporary files on the website's main branch. Dec 27 (security
    review F3): the commit is built on the REMOTE tip with a throwaway index, so the site checkout's branch, index and
    files are never touched; before, a commit + push of HEAD there put another session's unreleased build and staged
    files live. Never forced: when a release pushed in between, fetch and build again. Raises SiteGitError."""
    def git(*args, index=None):
        env = {**os.environ, "GIT_INDEX_FILE": index} if index else None
        r = subprocess.run(["git", "-C", str(SITE), "-c", "user.name=Vice Replay", "-c",
                            "user.email=noreply@anthropic.com", *args], capture_output=True, text=True, errors="replace",
                           timeout=900, env=env)
        if r.returncode:
            raise SiteGitError(f"git {args[0]} failed: {(r.stderr or r.stdout).strip()[-300:]}")
        return r.stdout.strip()
    blobs = {p: git("hash-object", "-w", "--no-filters", str(Path(f).resolve())) for p, f in (add or {}).items()}
    pushed = False
    for n in range(tries):
        if n:
            time.sleep(5 * n)
        try:
            git("fetch", "-q", "origin", f"+refs/heads/main:{SITE_TIP}")
            tip = git("rev-parse", "--verify", f"{SITE_TIP}^{{commit}}")
            there = set(git("ls-tree", "-r", "--name-only", tip, "--", "r/").splitlines())
            new, gone = [p for p in blobs if p not in there], [p for p in remove if p in there]
            if not new and not gone:  # also a push that went through although its answer was lost
                return
            with tempfile.TemporaryDirectory() as t:
                ix = str(Path(t) / "index")
                git("read-tree", tip, index=ix)
                for p in new:
                    git("update-index", "--add", "--cacheinfo", f"100644,{blobs[p]},{p}", index=ix)
                for p in gone:
                    git("update-index", "--force-remove", "--", p, index=ix)
                tree = git("write-tree", index=ix)
            sha = git("commit-tree", tree, "-p", tip, "-m", msg)
            pushed = True
            git("push", "-q", "origin", f"{sha}:refs/heads/main")
            return
        except (SiteGitError, subprocess.TimeoutExpired) as e:
            err = str(e)
    e = SiteGitError(f"{msg}: gave up after {tries} tries: {err}")
    e.pushed = pushed
    raise e


def host_publicly(video):
    """Put the video on vicereplay.com/r/<random>.mp4 via the site repo; returns (url, path to remove later)."""
    dest = SITE / "r" / (secrets.token_hex(8) + ".mp4")
    url = f"https://vicereplay.com/r/{dest.name}"
    try:
        _site_commit("Temporary Reel upload", add={f"r/{dest.name}": video})
        for _ in range(60):
            try:
                with urllib.request.urlopen(urllib.request.Request(url, method="HEAD"), timeout=15) as r:
                    if r.status == 200:
                        return url, dest
            except OSError:  # URLError, and the plain TimeoutError a slow answer raises (Dec 27)
                pass
            time.sleep(5)
        sys.exit("The temporary video URL never went live on vicereplay.com.")
    except BaseException as e:  # Dec 27: the caller's cleanup starts only after we return, so take it down here
        if getattr(e, "pushed", True):
            unhost(dest)
        raise


def host_many(files):
    """Put several files on vicereplay.com/r/ in one commit; returns ([urls], [paths to remove later])."""
    dests = [SITE / "r" / (secrets.token_hex(8) + Path(f).suffix.lower()) for f in files]
    urls = [f"https://vicereplay.com/r/{d.name}" for d in dests]
    try:
        _site_commit("Temporary Instagram upload", add={f"r/{d.name}": f for d, f in zip(dests, files)})
        for _ in range(60):
            try:
                if all(urllib.request.urlopen(urllib.request.Request(u, method="HEAD"), timeout=15).status == 200
                       for u in urls):
                    return urls, dests
            except OSError:
                pass
            time.sleep(5)
        sys.exit("The temporary files never went live on vicereplay.com.")
    except BaseException as e:  # as in host_publicly
        if getattr(e, "pushed", True):
            unhost_many(dests)
        raise


def _take_down(dests, msg):
    """Never raises: it runs in a finally, and an error here would lose the link of a post that did go up."""
    names = [f"r/{d.name}" for d in dests]
    try:
        _site_commit(msg, remove=names, tries=6)
    except Exception as e:  # noqa: BLE001
        STILL_PUBLIC.extend(names)
        print(f"WARNING: {', '.join(names)} may STILL BE PUBLIC on vicereplay.com: the removal failed ({e}). "
              "Delete it from the site repo's main branch by hand.", flush=True)


def _left_note():
    """Added to the "Posted" line, the one studio.wakeup reports."""
    return f" | WARNING: STILL PUBLIC on vicereplay.com, remove by hand: {', '.join(STILL_PUBLIC)}" if STILL_PUBLIC else ""


def unhost_many(dests):
    _take_down(dests, "Remove temporary Instagram upload")


class NotNow(SystemExit):
    """The last look right before publishing said no. Uncaught it ends the run like sys.exit(message)."""
    def __init__(self, status, msg, link=None, wait=0):
        super().__init__(msg)
        self.status, self.link, self.wait = status, link, wait


def _publish(uid, creation_id, last_look=None):
    """The one call that makes a post public. Dec 27 (security review F2, F7): hosting and processing take up to 15
    minutes, so the account (last_look) and the emergency stop are asked again right here, the stop last."""
    if last_look:
        last_look()
    try:
        safety.check("Instagram post")
    except safety.Stopped as e:
        raise NotNow("stopped", str(e)) from None
    return call("POST", f"{uid}/media_publish", {"creation_id": creation_id})


def post_carousel(uid, images, caption, first_comment="", last_look=None):
    """Post 2-10 JPEG cards as one carousel post; returns the permalink."""
    urls, dests = host_many(images)
    try:
        kids = [call("POST", f"{uid}/media", {"image_url": u, "is_carousel_item": "true"})["id"] for u in urls]
        c = call("POST", f"{uid}/media", {"media_type": "CAROUSEL", "children": ",".join(kids),
                                          "caption": caption[:CAPTION_MAX]})
        for _ in range(30):
            if call("GET", c["id"], {"fields": "status_code"}).get("status_code") == "FINISHED":
                break
            time.sleep(5)
        pub = _publish(uid, c["id"], last_look)
        info = call("GET", pub["id"], {"fields": "permalink"})
        if first_comment:
            try:
                call("POST", f"{pub['id']}/comments", {"message": first_comment[:2200]})
            except SystemExit as e:
                print(f"(first comment not posted: {e})")
        return info.get("permalink", pub["id"])
    finally:
        unhost_many(dests)


def post_image(uid, image, caption, first_comment="", last_look=None):
    """Post one JPEG as a single-image post; returns the permalink."""
    urls, dests = host_many([image])
    try:
        c = call("POST", f"{uid}/media", {"image_url": urls[0], "caption": caption[:CAPTION_MAX]})
        for _ in range(30):
            if call("GET", c["id"], {"fields": "status_code"}).get("status_code") == "FINISHED":
                break
            time.sleep(5)
        pub = _publish(uid, c["id"], last_look)
        info = call("GET", pub["id"], {"fields": "permalink"})
        if first_comment:
            try:
                call("POST", f"{pub['id']}/comments", {"message": first_comment[:2200]})
            except SystemExit as e:
                print(f"(first comment not posted: {e})")
        return info.get("permalink", pub["id"])
    finally:
        unhost_many(dests)


def unhost(dest):
    _take_down([dest], "Remove temporary Reel upload")


def _load_queue():
    return json.loads(QUEUE.read_text()) if QUEUE.exists() else []


def _save_item(it):
    """Write one item's result into the queue file as it is NOW. Dec 27 (security review F7): the list read at the start
    was written back whole after minutes of posting, so a Reel queued meanwhile vanished."""
    q = _load_queue()
    same = [i for i in q if all(i.get(k) == it.get(k) for k in ("episode", "item", "carousel", "image", "video"))]
    at = [i for i in same if i.get("at") == it.get("at")]
    hit = next((i for i in at if not i.get("posted")), None) or (at[0] if at else None) \
        or next((i for i in same if not i.get("posted")), None)  # its time was changed meanwhile
    if hit is None:
        if not str(it.get("posted", "")).startswith("http"):
            return  # taken out of the queue meanwhile: stays out
        q.append(it)  # but a post that went up is always on record
    else:
        hit.update({k: it[k] for k in ("posted", "posted_at", "found_on_instagram", "waiting") if k in it})
    safety.write_json(QUEUE, q, trailing_newline=False)  # Dec 1: atomic


@contextlib.contextmanager
def _one_run():
    """True when this is the only run posting from this checkout, False when another one is (as quota._one_writer: the
    lock file lives in the temp folder and is released when the process ends, also after a crash)."""
    name = hashlib.sha256(str(QUEUE.resolve()).encode()).hexdigest()[:12]
    with open(Path(tempfile.gettempdir()) / f"vice-replay-instagram-{name}.lock", "a") as f:
        try:
            fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            yield False
            return
        try:
            yield True
        finally:
            fcntl.flock(f, fcntl.LOCK_UN)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("video", nargs="?")
    ap.add_argument("--caption", default="")
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--episode", help="post this episode's Short (with --item news|tips for the extra Shorts)")
    ap.add_argument("--item", default="short")
    ap.add_argument("--queue", action="store_true", help="post the next due Reel from content/learn/reels_queue.json")
    ap.add_argument("--drain", type=int, default=0, metavar="N",
                    help="with --queue: post up to N due items, IG_MIN_GAP_MIN apart (waits between posts)")
    ap.add_argument("--carousel", help="post content/carousels/<slug>.json as a carousel (cards built by studio.ig_cards)")
    ap.add_argument("--force", action="store_true",
                    help="posting by hand: skip the cap, spacing, duplicate and public-on-YouTube checks (owner request only)")
    a = ap.parse_args()
    if a.force and a.queue:
        ap.error("--force is for posting by hand, the queue always keeps its checks")
    if not a.check:  # Dec 1: the emergency stop covers Instagram too
        try:
            safety.check("Instagram post")
        except safety.Stopped as e:
            sys.exit(str(e))
    uid = ig_user_id()
    if a.check:
        print(json.dumps(call("GET", "me", {"fields": "id,name"}), indent=1))
        if "facebook" in API:  # list the Instagram business accounts this token can post to
            pages = call("GET", "me/accounts", {"fields": "name,instagram_business_account{id,username}"})
            for pg in pages.get("data", []):
                ig = pg.get("instagram_business_account")
                print(f"Page {pg.get('name')}: Instagram {ig.get('username') + ' id ' + ig.get('id') if ig else 'not linked'}")
        if uid:
            print(json.dumps(call("GET", uid, {"fields": "username,media_count"}), indent=1))
        else:
            print("Set IG_USER_ID to the Instagram id above.")
        return
    if not uid:
        sys.exit("IG_USER_ID is not set: Instagram isn't connected yet (content/archive/instagram-setup-2026-11-19.md).")
    if a.queue:
        if a.drain > 1:
            drain(uid, a.drain)
        else:
            run_queue(uid)
        return
    with _one_run() as mine:
        if not mine:
            sys.exit("Another Instagram run is posting right now: nothing posted. Try again when it has finished.")
        post_by_hand(uid, a)


def post_by_hand(uid, a):
    """Dec 27 (security review): a file, --episode or --carousel posted straight away, without the queue's checks."""
    spec = json.loads(Path(a.carousel).read_text()) if a.carousel else None
    if a.episode and not spec:
        a.video, a.caption = episode_reel(a.episode, a.item)
    if not a.video and not spec:
        sys.exit("Give the video file.")
    caption = spec["caption"] if spec else a.caption
    if not a.force:
        why = _by_hand_problem(uid, caption, None if spec else a.video, a.episode, a.item)
        if why:
            sys.exit(f"Not posted: {why} (--force posts it anyway: only when the owner asked for exactly this post)")
    look = None if a.force else lambda: _last_look(uid, caption)
    if spec:
        from .ig_cards import build
        cards = [str(f) for f in build(a.carousel)]
        print(f"Posted carousel: {post_carousel(uid, cards, caption, spec.get('first_comment', ''), look)}{_left_note()}")
        return
    comment = episode_comment(a.episode, a.item) if a.episode else ""
    print(f"Posted Reel: {post_reel(uid, a.video, caption, comment, look)}{_left_note()}")


def _by_hand_problem(uid, caption, video=None, episode=None, item=None):
    """Why this post may not go up now (the same four questions run_queue asks), or None."""
    import datetime as dt
    from . import postguard
    if video and not episode:  # output/<slug>/<slug>-short[-item].mp4 is that episode's Short, also when given as a file
        slug, stem = Path(video).resolve().parent.name, Path(video).stem
        if stem.startswith(f"{slug}-short") and (ROOT / "episodes" / f"{slug}.json").exists():
            episode, item = ROOT / "episodes" / f"{slug}.json", stem[len(f"{slug}-short"):].lstrip("-")
    if episode:
        ok, why = youtube_public(str(Path(episode).resolve()), item)
        if not ok:
            return why
    try:
        recent = _last_look(uid, caption)
    except NotNow as e:
        return str(e)
    lasts = [t for t in (postguard.instagram_last_post(recent), _queue_last(_load_queue())) if t]
    wait = spacing_wait(max(lasts) if lasts else None, dt.datetime.now(dt.timezone.utc))
    return f"our last post was under {MIN_GAP_MIN} min ago; the next may go up in {wait // 60 + 1} min" if wait else None


def ig_user_id():
    """IG_USER_ID from the environment, else the id recorded in content/owner.md (env vars load on session start)."""
    import re
    uid = os.environ.get("IG_USER_ID")
    if not uid:
        m = re.search(r"IG_USER_ID (\d{10,})", (ROOT / "content" / "owner.md").read_text())
        uid = m.group(1) if m else None
    return uid


def post_reel(uid, video, caption, first_comment="", last_look=None):
    url, dest = host_publicly(video)
    try:
        c = call("POST", f"{uid}/media", {"media_type": "REELS", "video_url": url, "caption": caption[:CAPTION_MAX],
                                          "share_to_feed": "true"})
        cid = c["id"]
        for _ in range(60):
            st = call("GET", cid, {"fields": "status_code,status"})
            if st.get("status_code") == "FINISHED":
                break
            if st.get("status_code") == "ERROR":
                sys.exit(f"Instagram couldn't process the video: {st.get('status')}")
            time.sleep(10)
        pub = _publish(uid, cid, last_look)
        info = call("GET", pub["id"], {"fields": "permalink"})
        if first_comment:  # same question we pin on YouTube, to start the comments
            try:
                call("POST", f"{pub['id']}/comments", {"message": first_comment[:2200]})
            except SystemExit as e:
                print(f"(first comment not posted: {e})")
        return info.get("permalink", pub["id"])
    finally:
        unhost(dest)


def episode_comment(path, item="short"):
    ep = json.loads(Path(path).read_text())
    if item in (None, "", "short"):
        return ep.get("short_pinned_comment") or ep.get("pinned_comment", "")
    return next((x.get("pinned_comment", "") for x in ep.get("shorts", []) if x.get("id") == item), "")


def episode_reel(path, item="short"):
    """The English Short of an episode and an Instagram caption built from its title, description and hashtags."""
    ep = json.loads(Path(path).read_text())
    slug = ep["slug"]
    if item in (None, "", "short"):
        name, title, desc = f"{slug}-short", ep.get("short_title", ep["title"]), ep.get("short_description", "")
    else:
        sh = next(x for x in ep.get("shorts", []) if x.get("id") == item)
        name, title, desc = f"{slug}-short-{item}", sh.get("title", ep["title"]), sh.get("description", "")
    # Jan 1, 2027 (outside viewer: "a copy of YouTube"): no hashtags in the title line, no line about a YouTube playlist,
    # and the title + answer come first, because Instagram shows only about the first two lines. Every other sentence of
    # the description stays (hedges, disagreements and credits are never cut).
    title = re.sub(r"\s*#[^\W\d]\w*", "", title).strip()
    desc = "\n\n".join(p for p in desc.split("\n\n") if not re.search(r"\bMap Spot #\d+ of our\b.*playlist", p)).strip()
    if ep.get("lane"):  # Dec 24 (decision brand-lanes-dec24): no GTA 6 tags on a video that isn't about it
        tags = " ".join(ep.get("tiktok_hashtags") or ["#" + t for t in lanes.hashtags(ep)])
    else:
        tags = " ".join(dict.fromkeys(ep.get("tiktok_hashtags", ["#gta6", "#gtavi", "#gaming"]) + ["#gta6news"]))
    # Meta (help.instagram.com/761121959519495): realistic AI-made audio, e.g. an AI voiceover, must be disclosed; the
    # API can't set the "AI info" label, so the caption says it (Nov 23 research)
    # Nov 24 (studio.ig_stats): our best Reels were practical tips with a save/screenshot nudge ("First 3 settings"
    # 119 likes, "screenshot this" 41); where-to-find and how-to Reels get the nudge (since Jan 1 after the answer)
    save = ""
    if ep.get("series") in ("Map Spots", "How To") or any(w in title.lower() for w in ("where", "how to", "steps")):
        save = "📌 Save this for when you play.\n"
    end = (f"\n\n{save}🎙️ AI narration · our own graphics and research\n"
           f"Follow @vice.replaytv for {'more' if ep.get('lane') else 'GTA 6 every day'}.\n{tags}")
    room = CAPTION_MAX - len(title) - 2 - len(end)   # Instagram cuts at 2,200: a long description gives way, never the AI line
    if len(desc) > room:
        parts = desc.split("\n\n")
        while len(parts) > 2 and len("\n\n".join(parts)) > room:   # middle paragraphs go first: the last ones hold sources and "not affiliated"
            parts.pop(len(parts) // 2)
        desc = "\n\n".join(parts)
        if len(desc) > room:
            sys.exit(f"{slug}: the Reel caption doesn't fit {CAPTION_MAX} characters; shorten the description")
    caption = f"{title}\n\n{desc}{end}"
    return str(ROOT / "output" / slug / f"{name}.mp4"), caption


QUEUE = ROOT / "content" / "learn" / "reels_queue.json"


ASK_AGAIN_S = 20  # youtube_public: pause before asking YouTube a second time after a failed read


def _yt_privacy(video_id):
    """privacyStatus YouTube reports for one of our English videos (1 quota unit), or None if it isn't found."""
    from .youtube_upload import req, token
    got, _ = req("GET", f"https://youtube.googleapis.com/youtube/v3/videos?part=status&id={video_id}", token())
    items = got.get("items") or []
    return items[0]["status"].get("privacyStatus") if items else None


def youtube_public(episode, item=None, uploads=None, privacy=None, sleep=time.sleep):
    """(ok, why). Owner Dec 20: "Never cross-post a video that was held, replaced or has not been confirmed public on
    YouTube." A Reel is queued when its Short is UPLOADED (5 min after the scheduled slot), so a Short that was held or
    set private afterwards would still go out: right before posting, YouTube itself must report the English Short of
    this episode public. Not uploaded, private, unlisted, deleted or an API error = wait (never posted). Dec 24: one failed read ended an afternoon's drain
    while both videos were public, so a read that fails is asked once more after ASK_AGAIN_S; the error text is kept."""
    slug = json.loads((ROOT / episode).read_text() if not Path(episode).is_absolute() else Path(episode).read_text())["slug"]
    item = item or "short"
    reg = uploads if uploads is not None else (json.loads((ROOT / "content" / "learn" / "uploads.json").read_text())
                                               if (ROOT / "content" / "learn" / "uploads.json").exists() else {})
    ids = [vid for vid, r in reg.items() if r.get("slug") == slug and (r.get("item") or "short") == item]
    if not ids:
        return False, f"{slug} ({item}) has no YouTube upload on record"
    look = privacy or _yt_privacy
    seen = []
    for vid in reversed(ids):
        for again in (False, True):
            try:
                st = look(vid)
                break
            except (Exception, SystemExit) as e:  # noqa: BLE001 - any failure means "not confirmed"
                st = f"unknown ({type(e).__name__}: {' '.join(str(e).split())[:160]})"
                if not again:
                    sleep(ASK_AGAIN_S)
        if st == "public":
            return True, f"YouTube reports {vid} public"
        seen.append(f"{vid} {st or 'not found'}")
    return False, "YouTube doesn't report it public: " + ", ".join(seen)


MAX_PER_DAY = int(os.environ.get("IG_MAX_PER_DAY", "4"))
# Dec 7 (owner Week 2 directive, "within the established spacing"): never two of our posts closer than this, whoever
# posted (account timestamps + the queue). Before, "one item per run" was the only spacing, and a run repeated three
# times posted 3 Reels in 4 minutes (Dec 3 13:09-13:13).
MIN_GAP_MIN = int(os.environ.get("IG_MIN_GAP_MIN", "60"))
LAST_GAP_WAIT = [0]  # seconds the last "gap" answer of run_queue still had to wait (account + queue timestamps)


def spacing_wait(last, now, gap_min=None):
    """Seconds still to wait before the next post may go up (0 = may post now). last/now: aware datetimes."""
    gap_min = MIN_GAP_MIN if gap_min is None else gap_min
    if last is None:
        return 0
    return max(0, int((last - now).total_seconds() + gap_min * 60))


def _posted_today(q, recent):
    """Today's posts (ET): the queue's record or the real account's count, whichever is higher (another chat may have
    posted from its own copy of the queue)."""
    import datetime as dt
    from zoneinfo import ZoneInfo
    from . import postguard
    today = dt.datetime.now(ZoneInfo("America/New_York")).strftime("%Y-%m-%d")
    mine = sum(1 for i in q if str(i.get("posted_at", "")).startswith(today) and str(i.get("posted", "")).startswith("http"))
    return max(mine, postguard.instagram_posted_today(recent))


def _last_look(uid, caption, own=()):
    """Read the account again; NotNow when this caption is already there or the daily cap is reached. Asked right before
    publishing: the lock covers this checkout, this covers other machines. own: links this run posted itself (two campaign
    clips going out together may open with the same words). Returns the account's recent posts."""
    import datetime as dt
    from . import postguard
    try:
        recent = postguard.instagram_recent(call, uid)
    except (OSError, ValueError, SystemExit):  # one failed read must not end an afternoon's drain (as youtube_public)
        time.sleep(ASK_AGAIN_S)
        recent = postguard.instagram_recent(call, uid)
    dup = postguard.instagram_duplicate(caption, [r for r in recent if r[1] not in own])
    if dup:
        raise NotNow("duplicate", f"Already on Instagram (same caption, posted by another chat or run): {dup}. Not re-posted.",
                     dup, spacing_wait(postguard.instagram_last_post(recent), dt.datetime.now(dt.timezone.utc)))
    n = _posted_today(_load_queue(), recent)
    if n >= MAX_PER_DAY:
        raise NotNow("cap", f"Daily limit reached ({n}/{MAX_PER_DAY} posts today).")
    return recent


def _queue_last(q):
    """Latest posted_at in the queue (ET wall time) as an aware datetime, or None."""
    import datetime as dt
    from zoneinfo import ZoneInfo
    best = None
    for i in q:
        pa = str(i.get("posted_at", ""))
        if not str(i.get("posted", "")).startswith("http"):
            continue
        try:
            t = dt.datetime.strptime(pa, "%Y-%m-%d %H:%M").replace(tzinfo=ZoneInfo("America/New_York"))
        except ValueError:
            continue
        best = t if best is None or t > best else best
    return best


def due_count(q, now_str):
    """Unposted items whose time has come (now_str: 'YYYY-MM-DD HH:MM' ET)."""
    return sum(1 for i in q if not i.get("posted") and i.get("at", "9999") <= now_str)


def drain(uid, max_posts, sleep=time.sleep):
    """Post up to max_posts due items, one at a time, MIN_GAP_MIN apart (owner Dec 7: clear the backlog within the
    spacing and the 4-a-day cap, never a duplicate). Each post re-reads the account first (cap, duplicates, spacing)."""
    import datetime as dt
    from zoneinfo import ZoneInfo
    posted = 0
    for _ in range(max_posts * 3):  # bounded: a post, or a wait for the spacing, per step
        st = run_queue(uid)
        if st == "posted":
            posted += 1
            if posted >= max_posts:
                break
        elif st in ("gap", "busy"):  # busy (Dec 27): another run is posting, ask again in a few minutes
            pass
        else:  # nothing due, cap reached, emergency stop, or a skip that posted nothing
            break
        q = json.loads(QUEUE.read_text()) if QUEUE.exists() else []
        now = dt.datetime.now(ZoneInfo("America/New_York"))
        if not due_count(q, now.strftime("%Y-%m-%d %H:%M")):
            break
        # Dec 8: after a "gap" step, wait what THAT step measured (it includes the account's own, later timestamp);
        # the queue's minute-rounded time alone often reads 0 there, and the old fallback then slept a full hour
        # when 3 minutes were left (the 2nd Reel then fell past the run's timeout).
        gap = LAST_GAP_WAIT[0] if st == "gap" else 0
        LAST_GAP_WAIT[0] = 0
        wait = max(gap, spacing_wait(_queue_last(q), now)) or (5 * 60 if st in ("gap", "busy") else MIN_GAP_MIN * 60)
        print(f"waiting {wait // 60} min for the spacing rule before the next post ({posted} posted so far)", flush=True)
        sleep(wait + 30)
    print(f"drain finished: {posted} posted")
    return posted


def run_queue(uid):
    """Post the first due, unposted item of content/learn/reels_queue.json (one per run keeps Reels spaced out).
    Items: {"at": "2026-11-19 11:30" (ET), "video": path | "episode": path + "item", "caption": ..., "campaign": ...},
    {"at", "carousel": spec path} or {"at", "image": jpg path, "caption", "comment"}.
    Returns posted, gap, cap, none, stopped or busy. Dec 27 (security review F2): a drain runs for hours, so the
    emergency stop is asked at every run, not only when the program starts."""
    try:
        safety.check("Instagram post")
    except safety.Stopped as e:
        print(e)
        return "stopped"
    with _one_run() as mine:
        if not mine:
            print("Another Instagram run is posting right now: nothing posted by this one.")
            return "busy"
        return _run_queue(uid)


def _run_queue(uid):
    import datetime as dt
    from zoneinfo import ZoneInfo
    from . import postguard
    q = _load_queue()
    now = dt.datetime.now(ZoneInfo("America/New_York")).strftime("%Y-%m-%d %H:%M")
    recent = postguard.instagram_recent(call, uid)
    posted_today = _posted_today(q, recent)
    if posted_today >= MAX_PER_DAY:  # Nov 19: Meta restricted ads after 11 API posts on day one; new accounts go slow
        print(f"Daily limit reached ({posted_today}/{MAX_PER_DAY} posts today): due items wait for the next run tomorrow.")
        return "cap"
    nowdt = dt.datetime.now(ZoneInfo("America/New_York"))
    lasts = [t for t in (postguard.instagram_last_post(recent), _queue_last(q)) if t]
    wait = spacing_wait(max(lasts) if lasts else None, nowdt)
    if wait and due_count(q, now):
        print(f"Spacing: our last post was under {MIN_GAP_MIN} min ago; the next may go up in {wait // 60 + 1} min.")
        LAST_GAP_WAIT[0] = wait
        return "gap"
    late = None  # the last look before publishing said no
    done_at = None  # campaign clips sharing one time slot go out together (owner: "two at the time")
    for it in q:
        if it.get("posted") or it["at"] > now:
            continue
        if done_at and (it["at"] != done_at or not it.get("campaign")):
            break
        if it.get("carousel"):
            cap = json.loads((ROOT / it["carousel"]).read_text()).get("caption", "")
        elif it.get("episode"):
            from .vice import viewcheck
            ep = json.loads((ROOT / it["episode"]).read_text())
            item = it.get("item") or "short"
            segs = ep.get("short") if item == "short" else next(
                (x.get("segments") for x in ep.get("shorts", []) if x.get("id") == item), [])
            if viewcheck.footage_segments(ep, segs) or ep.get("paused"):
                it["posted"] = "skipped: the Short shows trailer images (owner Nov 23: lettering/modern cards only)"
                _save_item(it)
                print(f"skip {it['episode']}: trailer images (owner Nov 23 rule)")
                continue
            cap = episode_reel(it["episode"], it.get("item"))[1]
        else:
            cap = it.get("caption", "")
        if it.get("episode"):
            ok, why = youtube_public(it["episode"], it.get("item"))
            if not ok:  # keep it queued (not "posted"): it goes out once YouTube shows the Short public
                it["waiting"] = f"{now}: {why}"
                _save_item(it)
                print(f"wait {it['episode']}: {why} (never cross-posted before YouTube shows it public)")
                continue
        dup = postguard.instagram_duplicate(cap, recent)
        if dup:  # the same caption is already on the account: another chat/run posted it from its own queue copy
            it["posted"], it["found_on_instagram"] = dup, now
            _save_item(it)
            print(f"Already on Instagram (same caption, posted by another chat or run): {dup}. Not re-posted.")
            continue  # nothing was posted by this run, so the next due item may still go
        own = [i["posted"] for i in q if i.get("posted_at") == now]
        look = lambda cap=cap, own=own: _last_look(uid, cap, own)  # noqa: E731
        if it.get("carousel"):
            from .ig_cards import build
            spec = json.loads((ROOT / it["carousel"]).read_text())
            cards = [str(f) for f in build(ROOT / it["carousel"])]
            try:
                it["posted"] = post_carousel(uid, cards, spec["caption"], spec.get("first_comment", ""), look)
            except NotNow as e:
                late = e
                break
            it["posted_at"] = now
            _save_item(it)
            print(f"Posted carousel: {it['posted']}{_left_note()}")
            break
        if it.get("image"):  # single-image post: {"image": path, "caption": ..., "comment": ...}
            try:
                it["posted"] = post_image(uid, str(ROOT / it["image"]), it["caption"], it.get("comment", ""), look)
            except NotNow as e:
                late = e
                break
            it["posted_at"] = now
            _save_item(it)
            print(f"Posted image: {it['posted']}{_left_note()}")
            break
        video, caption = (episode_reel(it["episode"], it.get("item")) if it.get("episode")
                          else (str(ROOT / it["video"]), it["caption"]))
        if not Path(video).exists() and it.get("episode") and (ROOT / it["episode"]).exists():
            # output/ isn't committed: after a fresh container the Short is gone, so render it again from its episode
            print(f"{Path(video).name} is missing (new container?): rendering it again from {it['episode']}")
            import subprocess, sys as _sys
            subprocess.run([_sys.executable, "-m", "studio.make_video", str(ROOT / it["episode"]), "--short"],
                           cwd=ROOT, timeout=2400)
        if not Path(video).exists():
            it["posted"] = "skipped: file missing"
            _save_item(it)
            continue
        comment = episode_comment(it["episode"], it.get("item")) if it.get("episode") else it.get("comment", "")
        try:
            it["posted"] = post_reel(uid, video, caption, comment, look)
        except NotNow as e:
            late = e
            break
        it["posted_at"] = now
        _save_item(it)
        print(f"Posted Reel ({it.get('campaign') or 'Vice Replay'}): {it['posted']}{_left_note()}")
        if it.get("campaign"):
            print(f"CAMPAIGN: submit this Reel on the {it['campaign']} page within 30 minutes.")
            done_at = done_at or it["at"]
            continue
        break
    did = any(i.get("posted_at") == now and str(i.get("posted", "")).startswith("http") for i in q)
    if late:
        if late.link:  # another machine posted it while this run was preparing it
            it["posted"], it["found_on_instagram"] = late.link, now
            _save_item(it)
        print(f"{late}{_left_note()}")
    elif not did:
        print("No Reel due right now.")
    left = [i for i in _load_queue() if not i.get("posted")]
    print(f"{len(left)} Reel(s) still queued" + (f"; next at {min(i['at'] for i in left)} ET" if left else ""))
    if late and not did:
        if late.link:  # that post counts for the spacing too: a drain waits for it, then takes the next item
            LAST_GAP_WAIT[0] = late.wait
            return "gap"
        return late.status
    return "posted" if did else "none"


if __name__ == "__main__":
    main()
