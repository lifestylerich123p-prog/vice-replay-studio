"""Our own top comment on a video, posted safely (owner Nov 26, Phase 6 #8: "Permission preflight, correct channel
verification, existing-comment detection, duplicate prevention, relevant comment generation, affiliate compliance
checks, comment posting confirmation, failed-operation reporting... Do not claim that a comment has been pinned unless
pinning has actually been verified.").

    python -m studio.comments check <video_id> [--lang en|es]                  # preflight only, posts nothing
    python -m studio.comments post <video_id> --slug <episode> [--lang en|es]   # the episode's pinned-comment text
    python -m studio.comments post <video_id> --text "..." [--lang en|es]
    python -m studio.comments correct <video_id> --text "Correction: ..." [--lang en|es]   # owner Nov 30
    python -m studio.comments clean <video_id> [--dry-run]   # Dec 1: drop Amazon-link lines (channel not a listed property)

The emergency stop (studio.safety) refuses post, correct and clean. A correction or clean-up that is part of handling
the incident itself: add --during-stop (correct and clean only).

Steps (stops at the first failure, prints COMMENT FAILED: <step>: <why>, records it, exits 1):
  1 token: the token belongs to the expected channel (English: Vice Replay, Spanish: Vice Replay en Español)
  2 video: exists, is OURS on that channel, and is public
  3 duplicates: no top-level comment from our channel on it yet (YouTube) and none in content/learn/our-comments.json
  4 text: not empty, <= 500 characters, not generic; Amazon links only if studio.affiliate allows them for THIS video
  5 post, then read the comment back from YouTube (id + text) and record it
Pinning: YouTube's API has no pin call, so this never says "pinned"; the owner pins in YouTube Studio.
"""
import argparse
import datetime as dt
import json
import re
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LEDGER = ROOT / "content" / "learn" / "our-comments.json"  # comments.json = viewer comments (studio.learn)
API = "https://youtube.googleapis.com/youtube/v3"
GENERIC = ("great video", "check out my", "subscribe", "first!")


class Fail(Exception):
    def __init__(self, step, why):
        super().__init__(f"{step}: {why}")
        self.step, self.why = step, why


def channel_id(lang):
    cfg = json.loads((ROOT / "config" / "channel.json").read_text())["channels"]
    return cfg["vice-replay-es" if lang == "es" else "vice-replay"]["channel_id"]


def token(lang):
    if lang == "es":
        from . import youtube_es as y
        return y.token_for(channel_id("es"), y.ENV)
    from .youtube_upload import token as t
    return t()


def _req():
    from .youtube_upload import req
    return req


def ledger():
    try:
        return json.loads(LEDGER.read_text())
    except (OSError, ValueError):
        return {"posted": {}, "failed": []}


def save(led):
    LEDGER.parent.mkdir(parents=True, exist_ok=True)
    LEDGER.write_text(json.dumps(led, indent=1, ensure_ascii=False) + "\n")


def episode_text(slug, lang):
    ep = json.loads((ROOT / "episodes" / f"{slug}.json").read_text())
    text = ep.get("short_pinned_comment_es" if lang == "es" else "pinned_comment") or (
        ep.get("pinned_comment_es") if lang == "es" else None)
    from . import affiliate
    return text, affiliate.episode_text(ep)


def check_text(text, topic):
    if not text or not text.strip():
        raise Fail("text", "empty comment")
    if len(text) > 500:
        raise Fail("text", f"{len(text)} characters (keep it under 500)")
    if any(g in text.lower() for g in GENERIC):
        raise Fail("text", "generic/self-promo wording; the comment should add something about this video")
    from . import affiliate
    probs = affiliate.check(text, topic)
    if probs:
        raise Fail("affiliate", "; ".join(probs))


def preflight(vid, lang, req=None, tok=None):
    """Steps 1-3. Returns (tok, video snippet). Raises Fail."""
    req = req or _req()
    want = channel_id(lang)
    try:
        tok = tok or token(lang)
    except SystemExit as e:
        raise Fail("token", str(e))
    mine, _ = req("GET", f"{API}/channels?part=id&mine=true", tok)
    got = (mine.get("items") or [{}])[0].get("id")
    if got != want:
        raise Fail("token", f"the {lang.upper()} token belongs to {got}, not {want}")
    v, _ = req("GET", f"{API}/videos?part=status,snippet&id={vid}", tok)
    items = v.get("items") or []
    if not items:
        raise Fail("video", f"{vid} not found")
    sn, st = items[0]["snippet"], items[0]["status"]
    if sn.get("channelId") != want:
        raise Fail("video", f"{vid} belongs to channel {sn.get('channelId')}, not ours ({want})")
    if st.get("privacyStatus") != "public":
        raise Fail("video", f"{vid} is {st.get('privacyStatus')} (publishAt {st.get('publishAt')}): post after it goes public")
    if vid in ledger().get("posted", {}):
        raise Fail("duplicate", f"already commented on {vid} (content/learn/our-comments.json)")
    threads, _ = req("GET", f"{API}/commentThreads?part=snippet&maxResults=100&order=time&videoId={vid}", tok)
    for t in threads.get("items", []):
        top = t["snippet"]["topLevelComment"]["snippet"]
        if (top.get("authorChannelId") or {}).get("value") == want:
            raise Fail("duplicate", f"our channel already has a comment on {vid}: {top.get('textOriginal', '')[:60]!r}")
    return tok, sn


def stop_check(what):
    from . import safety
    try:
        safety.check(what)
    except safety.Stopped as e:
        raise Fail("stopped", str(e))


def post(vid, text, lang="en", topic="", req=None, tok=None, dry=False, during_stop=False):
    if not (dry or during_stop):     # during_stop: only correct() below, when nothing of ours is there to edit
        stop_check("comment")
    req = req or _req()
    tok, sn = preflight(vid, lang, req, tok)
    check_text(text, topic or sn.get("title", "") + " " + sn.get("description", "")[:300])
    if dry:
        return {"video": vid, "would_post": text}
    body = {"snippet": {"videoId": vid, "topLevelComment": {"snippet": {"textOriginal": text}}}}
    try:
        res, _ = req("POST", f"{API}/commentThreads?part=snippet", tok, body)
    except SystemExit as e:
        raise Fail("post", str(e))
    cid = res.get("id")
    if not cid:
        raise Fail("post", f"YouTube returned no comment id: {str(res)[:120]}")
    got = {}
    for wait in (0, 2, 4, 8):  # YouTube can take a few seconds to list a new comment (Nov 26: empty at 0 s)
        time.sleep(wait)
        back, _ = req("GET", f"{API}/commentThreads?part=snippet&id={cid}", tok)
        item = (back.get("items") or [{}])[0].get("snippet", {})
        if item.get("videoId") == vid:
            got = item.get("topLevelComment", {}).get("snippet", {})
            break
    if not got:  # posted (YouTube gave an id) but not listed yet: record it so nothing posts twice
        led = ledger()
        led.setdefault("posted", {})[vid] = {"comment_id": cid, "lang": lang, "text": text, "unconfirmed": True,
                                             "posted": dt.datetime.now(dt.timezone.utc).isoformat()[:19]}
        save(led)
        raise Fail("confirm", f"YouTube accepted comment {cid} but didn't list it within 14 s; recorded, NOT reposting")
    rec = {"comment_id": cid, "lang": lang, "text": got.get("textOriginal", text),
           "url": f"https://www.youtube.com/watch?v={vid}&lc={cid}", "posted": dt.datetime.now(dt.timezone.utc).isoformat()[:19],
           "pinned": "not verified (YouTube's API can't pin; pin it in YouTube Studio)"}
    led = ledger()
    led.setdefault("posted", {})[vid] = rec
    save(led)
    return rec


def keep_old_text(old, lang="en", c=None):
    """Dec 1: an edit re-publishes the old text, so it must pass today's rules: lines with an Amazon link are dropped
    while that YouTube channel isn't a listed Associates property (comments from before the Nov 26 affiliate gate)."""
    from . import affiliate
    if affiliate.active(c, prop=f"youtube-{lang}"):
        return old
    return affiliate.drop_affiliate_lines(old)[0]     # Dec 6: tagged affiliate lines only; ambiguous ones stay


def audit_open(rec):
    """Owner Dec 6: "Preserve the original text in an existing audit record before automatic corrections." The record
    (with "before") is saved in our-comments.json affiliate_cleanup BEFORE the edit is sent; audit_close finishes it."""
    rec = dict(rec, status="pending")
    rec["id"] = f"{rec['video']}:{rec.get('comment_id', 'description')}:{rec['at']}"
    led = ledger()
    led.setdefault("affiliate_cleanup", []).append(rec)
    save(led)
    return rec["id"]


def audit_close(rid, **fields):
    led = ledger()
    for r in led.get("affiliate_cleanup", []):
        if r.get("id") == rid:
            r.update(fields)
    save(led)


def correct(vid, correction, lang="en", req=None, tok=None, dry=False, during_stop=False):
    """A correction on a video that's already public (owner Nov 30: "a clear pinned correction ... do not delete or
    reupload"). Our existing top-level comment is EDITED so the correction comes first and the old text follows (a
    comment the owner already pinned stays pinned); with no comment of ours yet, one is posted. Channel, ownership and
    read-back as in post(); recorded under "corrections" in content/learn/our-comments.json. Never says "pinned".
    during_stop (Dec 27): a correction can be exactly what an incident needs; the caller has to ask for it."""
    if not (dry or during_stop):
        stop_check("correction")
    req = req or _req()
    want = channel_id(lang)
    try:
        tok = tok or token(lang)
    except SystemExit as e:
        raise Fail("token", str(e))
    mine, _ = req("GET", f"{API}/channels?part=id&mine=true", tok)
    if (mine.get("items") or [{}])[0].get("id") != want:
        raise Fail("token", f"the {lang.upper()} token isn't the {lang.upper()} channel")
    v, _ = req("GET", f"{API}/videos?part=status,snippet&id={vid}", tok)
    items = v.get("items") or []
    if not items or items[0]["snippet"].get("channelId") != want:
        raise Fail("video", f"{vid} isn't one of our videos on this channel")
    if not correction.lower().startswith(("correction", "corrección", "📌 correction", "📌 corrección")):
        raise Fail("text", "start with 'Correction:' / 'Corrección:' so viewers see it's a correction")
    check_text(correction, items[0]["snippet"].get("title", ""))
    threads, _ = req("GET", f"{API}/commentThreads?part=snippet&maxResults=100&order=time&videoId={vid}", tok)
    ours = [t["snippet"]["topLevelComment"] for t in threads.get("items", [])
            if (t["snippet"]["topLevelComment"]["snippet"].get("authorChannelId") or {}).get("value") == want]
    led = ledger()
    if any(c.get("video") == vid and c.get("text", "").startswith(correction[:40]) for c in led.get("corrections", [])):
        raise Fail("duplicate", f"this correction is already on {vid}")
    if not ours:
        if dry:
            return {"video": vid, "would_post": correction}
        rec = post(vid, correction, lang=lang, req=req, tok=tok, during_stop=during_stop)
        rec = {"video": vid, "comment_id": rec["comment_id"], "action": "posted", "text": rec["text"]}
    else:
        c = ours[-1]                                    # the oldest of ours (the one that may be pinned)
        old = c["snippet"].get("textOriginal", "")
        if old.startswith(correction[:40]):
            raise Fail("duplicate", f"our comment on {vid} already starts with this correction")
        old = keep_old_text(old, lang)
        new = (correction.rstrip() + "\n\n" + old).strip()
        if len(new) > 500:
            new = correction.strip()
        if dry:
            return {"video": vid, "would_edit": c["id"], "new_text": new}
        try:
            req("PUT", f"{API}/comments?part=snippet", tok, {"id": c["id"], "snippet": {"textOriginal": new}})
        except SystemExit as e:
            raise Fail("post", str(e))
        got = ""
        for wait in (0, 4, 8, 16):          # Nov 30: an edit reads back stale for ~10-20 s (it did land)
            time.sleep(wait)
            back, _ = req("GET", f"{API}/comments?part=snippet&id={c['id']}", tok)
            got = ((back.get("items") or [{}])[0].get("snippet") or {}).get("textOriginal", "")
            if got.startswith(correction.strip()[:40]):
                break
        if not got.startswith(correction.strip()[:40]):
            raise Fail("confirm", f"edited comment {c['id']} doesn't read back with the correction: {got[:80]!r}")
        rec = {"video": vid, "comment_id": c["id"], "action": "edited (correction first, old text kept)", "text": got}
        from . import affiliate
        amb = affiliate.drop_affiliate_lines(old)[2]
        if amb:                                   # Dec 6: an ambiguous link is kept and reported, never deleted here
            rec["ambiguous_kept"] = amb
            print(f"AMBIGUOUS link kept in our comment on {vid} (report to the owner): {' | '.join(amb)[:200]}")
    rec.update(url=f"https://www.youtube.com/watch?v={vid}&lc={rec['comment_id']}", lang=lang,
               at=dt.datetime.now(dt.timezone.utc).isoformat()[:19],
               pinned="not verified (YouTube's API can't pin; pin it in YouTube Studio)")
    led = ledger()
    led.setdefault("corrections", []).append(rec)
    save(led)
    return rec


def clean(vid, lang="en", req=None, tok=None, dry=False):
    """Dec 1: comments posted before the Nov 26 affiliate gate can still carry Amazon links on a YouTube channel that
    isn't a listed Associates property. Our own top-level comment is edited to drop ONLY the lines with an Amazon link
    (keep_old_text); nothing else changes, nothing is deleted, the original text is kept in the ledger, read back."""
    req = req or _req()
    want = channel_id(lang)
    try:
        tok = tok or token(lang)
    except SystemExit as e:
        raise Fail("token", str(e))
    mine, _ = req("GET", f"{API}/channels?part=id&mine=true", tok)
    if (mine.get("items") or [{}])[0].get("id") != want:
        raise Fail("token", f"the {lang.upper()} token isn't the {lang.upper()} channel")
    threads, _ = req("GET", f"{API}/commentThreads?part=snippet&maxResults=100&order=time&videoId={vid}", tok)
    ours = [t["snippet"]["topLevelComment"] for t in threads.get("items", [])
            if (t["snippet"]["topLevelComment"]["snippet"].get("authorChannelId") or {}).get("value") == want]
    done = []
    for c in ours:
        old = c["snippet"].get("textOriginal", "")
        new = keep_old_text(old, lang)
        if new == old:
            continue
        if not new:
            raise Fail("text", f"comment {c['id']} is only an affiliate link; left as is (decide by hand)")
        if dry:
            done.append({"video": vid, "would_edit": c["id"], "new_text": new})
            continue
        from . import affiliate
        _, removed, ambiguous = affiliate.drop_affiliate_lines(old)
        rec = {"video": vid, "comment_id": c["id"], "action": "affiliate line removed (property not listed)",
               "before": old, "removed": removed, "ambiguous_kept": ambiguous, "lang": lang,
               "at": dt.datetime.now(dt.timezone.utc).isoformat()[:19]}
        rid = audit_open(rec)                      # original saved before the edit is sent
        try:
            req("PUT", f"{API}/comments?part=snippet", tok, {"id": c["id"], "snippet": {"textOriginal": new}})
        except SystemExit as e:
            audit_close(rid, status="failed", error=str(e)[:200])
            raise Fail("post", str(e))
        got = ""
        for wait in (0, 4, 8, 16):
            time.sleep(wait)
            back, _ = req("GET", f"{API}/comments?part=snippet&id={c['id']}", tok)
            got = ((back.get("items") or [{}])[0].get("snippet") or {}).get("textOriginal", "")
            if got == new:
                break
        audit_close(rid, after=got, read_back_ok=got == new, status="done" if got == new else "read-back failed")
        if got != new:
            raise Fail("confirm", f"edited comment {c['id']} doesn't read back without the link: {got[:80]!r}")
        done.append(dict(rec, id=rid, after=got, read_back_ok=True, status="done"))
    return done


def main(argv=None):
    from . import decisions
    decisions.loaded()  # owner Nov 30: versioned decisions loaded by every job that posts
    ap = argparse.ArgumentParser(prog="python -m studio.comments")
    ap.add_argument("cmd", choices=["check", "post", "correct", "clean"])
    ap.add_argument("video")
    ap.add_argument("--lang", choices=["en", "es"], default="en")
    ap.add_argument("--slug")
    ap.add_argument("--text")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--during-stop", action="store_true",
                    help="correct/clean only: go ahead while the emergency stop is on (incident corrections)")
    from . import ytid
    a = ap.parse_args(ytid.argv(argv))
    if a.during_stop and a.cmd not in ("correct", "clean"):
        ap.error("--during-stop is only for correct and clean")
    text, topic = a.text, ""
    try:
        if a.slug:
            ep_text, topic = episode_text(a.slug, a.lang)
            text = text or ep_text
        if a.cmd == "check":
            _, sn = preflight(a.video, a.lang)
            if text:
                check_text(text, topic or sn.get("title", ""))
            print(f"PREFLIGHT OK: {a.video} is public on our {a.lang.upper()} channel, no comment of ours yet"
                  + (f"; text ok: {text!r}" if text else ""))
            return
        if a.cmd == "clean":
            if not (a.dry_run or a.during_stop):  # here, not in clean(): affscan --fix must remove links during a stop
                stop_check("comment clean-up")
            res = clean(a.video, a.lang, dry=a.dry_run)
            for r in res or [{"video": a.video, "note": "nothing to remove"}]:
                print(("DRY RUN: " if a.dry_run else "CLEANED: ") + json.dumps(
                    {k: r[k] for k in r if k not in ("before",)}, ensure_ascii=False))
            return
        if a.cmd == "correct":
            if not a.text:
                raise Fail("text", "correct needs --text \"Correction: ...\"")
            rec = correct(a.video, a.text, a.lang, dry=a.dry_run, during_stop=a.during_stop)
            if a.dry_run:
                print(f"DRY RUN OK: {json.dumps(rec, ensure_ascii=False)}")
                return
            print(f"CORRECTION ON YOUTUBE ({rec['action']}): {rec['url']}\n  text: {rec['text']!r}\n  pinned: {rec['pinned']}")
            return
        rec = post(a.video, text, a.lang, topic, dry=a.dry_run)
        if a.dry_run:
            print(f"DRY RUN OK: would post on {a.video}: {rec['would_post']!r}")
            return
        print(f"COMMENT POSTED (confirmed on YouTube): {rec['url']}\n  text: {rec['text']!r}\n  pinned: {rec['pinned']}")
        try:  # owner Nov 30: pinning has no public API -> one owner action per video, never asked twice
            from . import owner_actions
            owner_actions.add(f"pin:{a.video}", a.lang, f"Pin our comment on {a.video}",
                              f"https://studio.youtube.com/video/{a.video}/comments",
                              f"open the link (signed in as this channel), find our comment ({rec['text'][:40]!r}...), "
                              "⋮ > Pin", 2, why="the API posted it; only Studio can pin it")
        except Exception:  # noqa: BLE001 - the queue never blocks a posted comment
            pass
    except Fail as f:
        if a.cmd == "check":  # a preflight records nothing
            print(f"COMMENT FAILED: {f.step}: {f.why}")
            sys.exit(1)
        led = ledger()
        led.setdefault("failed", []).append({"video": a.video, "lang": a.lang, "step": f.step, "why": f.why,
                                             "at": dt.datetime.now(dt.timezone.utc).isoformat()[:19]})
        led["failed"] = led["failed"][-50:]
        save(led)
        print(f"COMMENT FAILED: {f.step}: {f.why}")
        sys.exit(1)


if __name__ == "__main__":
    main()
