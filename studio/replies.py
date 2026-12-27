"""Comment replies for the Vice Replay channel (standing owner approval for auto-replies; see content/owner.md).

    python -m studio.replies list                  # unreplied comments on our videos -> output/replies.json
    python -m studio.replies post output/replies.json   # post the "reply" filled in for each item (skips empty)
    python -m studio.replies list --es / post output/replies-es.json --es   # the same on Vice Replay en Español

`list` writes [{"id", "video", "video_title", "author", "comment", "reply": ""}] for top-level comments from other
people that have no reply from our channel yet. Fill in "reply" (or set "skip": true for spam, hate or trolls so they never come back; an empty reply
without skip just waits for a later run), then
`post`. Posted ids are remembered in content/learn/replied.json so nothing is answered twice.

Dec 27 (security review): `post` checks every text in code (problems below: over 500 characters, '@', any link that
isn't vicereplay.com, affiliate rules, the same text a third time) and prints "REFUSED" for one that fails: it stays
unanswered, so reword it and run `post` again. At most MAX_PER_RUN replies a run; the emergency stop ends the run.
"""
import http.client
import json
import re
import sys
import unicodedata
from pathlib import Path

from . import safety
from .youtube_upload import reply, req, token

ROOT = Path(__file__).resolve().parent.parent
YT = "https://youtube.googleapis.com/youtube/v3/"
DONE = ROOT / "content" / "learn" / "replied.json"
MAX_CHARS = 500     # the same limit as studio.comments.check_text
MAX_PER_RUN = 40    # Dec 27: a normal run answers a handful; the rest waits for the next run
MAX_SAME = 2        # the same text at most twice in one run
# our own site, exactly vicereplay.com or www.vicereplay.com ("vicereplay.com.evil.com" and "x@..." never match)
OUR_LINK = re.compile(r"(?<![\w.@/\\-])(?:https?://)?(?:www\.)?vicereplay\.com(?![\w@-]|\.\w)(?:[/?#][\w/?#=&%+-]*)?", re.I)
# any other link or bare domain; the last part needs 2+ letters, so 1.003.001 and 7 p.m. aren't links
ANY_LINK = re.compile(r"://|\bwww\.|[\w-]\.(?:xn--|[^\W\d_]{2,})", re.I)
# never a domain: "EE.UU." and file names a PC answer needs (commandline.txt); none of these endings is a web address
NOT_LINK = re.compile(r"(?<![\w.@/\\-])(?:EE\.UU|[\w-]+\.(?:exe|dll|ini|cfg|txt|xml))(?![\w@/-]|\.\w)", re.I)


def problems(text, sent=()):
    """Why a reply may not go out ([] = fine). Dec 27: the text is written by a session that has just read strangers'
    comments, so links, mentions, length and repeats are checked here, not only in the instructions. `sent` = the texts
    already posted in this run."""
    from . import affiliate
    # what YouTube would show: full-width letters and dots folded, invisible characters dropped
    t = unicodedata.normalize("NFKC", text or "").replace("\u3002", ".")
    t = "".join(c for c in t if unicodedata.category(c) != "Cf")
    out = []
    if not t.strip():
        out.append("empty")
    if len(text or "") > MAX_CHARS:
        out.append(f"{len(text)} characters (keep it under {MAX_CHARS})")
    if "@" in t:
        out.append("contains '@' (no mentions or addresses)")
    if ANY_LINK.search(NOT_LINK.sub(" ", OUR_LINK.sub(" ", t))):
        out.append("a link that isn't vicereplay.com (or a missing space after a full stop)")
    out += affiliate.check(t)
    if list(sent).count(text) >= MAX_SAME:
        out.append(f"the same text was already sent {MAX_SAME} times in this run")
    return out


def load_done():
    return set(json.loads(DONE.read_text())) if DONE.exists() else set()


def save_done(done):
    safety.write_json(DONE, sorted(done), trailing_newline=False)


def send_all(tok, items, done, save):
    """Post items [{"id", "reply", "author"}] whose id isn't in `done` (a set, updated). Returns (posted, stopped why).
    Dec 27: `save()` runs BEFORE each request, so a dropped connection or a killed run can never answer the same viewer
    twice; only a clear refusal by YouTube takes the id out again."""
    texts = []
    for o in items:
        cid, text = o["id"], (o.get("reply") or "").strip()
        who = o.get("author") or cid
        if not text or cid in done:
            continue
        why = problems(text, texts)
        if why:
            print(f"! REFUSED reply to {who} (stays unanswered): {'; '.join(why)}")
            continue
        if len(texts) >= MAX_PER_RUN:
            print(f"! {MAX_PER_RUN} replies is the most per run: the rest waits for the next run")
            break
        try:
            safety.check("reply")
        except safety.Stopped as e:
            return len(texts), str(e)
        done.add(cid)
        save()
        try:
            reply(tok, cid, text)
        except SystemExit as e:
            if not re.match(r"YouTube error 5\d\d\b", str(e)):     # refused: nothing was posted, a later run may retry
                done.discard(cid)
                save()
                print(f"! reply to {who} failed: {e}")
                continue
            unknown = e
        except (OSError, http.client.HTTPException, ValueError) as e:  # URLError and timeouts are OSErrors
            unknown = e
        else:
            texts.append(text)
            print(f"replied to {who}: {text[:70]}")
            continue
        # stop here: on a dead connection every further try would write one more viewer off as "unknown"
        print(f"! RESULT UNKNOWN for the reply to {who} (comment {cid}): {unknown}. It is never sent again; look at that "
              "thread by hand. The rest waits for the next run")
        break
    return len(texts), None


def unreplied(tok):
    ch, _ = req("GET", YT + "channels?part=id&mine=true", tok)
    cid = ch["items"][0]["id"]
    done = load_done()
    r, _ = req("GET", YT + f"commentThreads?part=snippet,replies&allThreadsRelatedToChannelId={cid}&maxResults=100", tok)
    out = []
    for t in r.get("items", []):
        top = t["snippet"]["topLevelComment"]["snippet"]
        if top.get("authorChannelId", {}).get("value") == cid or t["id"] in done:
            continue
        if any(c["snippet"].get("authorChannelId", {}).get("value") == cid for c in t.get("replies", {}).get("comments", [])):
            continue
        out.append({"id": t["id"], "video": top["videoId"], "author": top["authorDisplayName"],
                    "comment": top["textOriginal"], "reply": ""})
    if out:
        ids = ",".join(sorted({o["video"] for o in out}))[:2000]
        v, _ = req("GET", YT + "videos?part=snippet&id=" + ids, tok)
        titles = {x["id"]: x["snippet"]["title"] for x in v.get("items", [])}
        for o in out:
            o["video_title"] = titles.get(o["video"], "")
    return out


def main():
    if len(sys.argv) < 2 or sys.argv[1] not in ("list", "post"):
        sys.exit(__doc__)
    # Nov 22 night (owner: "every posting credit must be used posting or answering comments"): --es answers the
    # Spanish channel (Vice Replay en Español) too; its own key, its own list file, the same replied.json.
    es = "--es" in sys.argv
    sys.argv = [x for x in sys.argv if x != "--es"]
    if es:
        from .youtube_upload import channel_ids, token_for
        tok = token_for(channel_ids()["es"], "YT_SPANISH_REFRESH_TOKEN")
    else:
        tok = token()
    path = ROOT / "output" / ("replies-es.json" if es else "replies.json")
    if sys.argv[1] == "list":
        items = unreplied(tok)
        path.parent.mkdir(exist_ok=True)
        path.write_text(json.dumps(items, indent=2, ensure_ascii=False))
        print(f"{len(items)} unreplied comment(s) -> {path}")
        for o in items:
            print(f"- {o['id']} | {o['video_title'][:40]} | {o['author']}: {o['comment'][:150]}")
        return
    items = json.loads(Path(sys.argv[2] if len(sys.argv) > 2 else path).read_text())
    done = load_done()
    skipped = 0
    for o in items:
        if o.get("skip") and o["id"] not in done:
            done.add(o["id"])  # spam/troll/hate: remembered so it never shows up again
            skipped += 1
    save_done(done)
    n, stopped = send_all(tok, items, done, lambda: save_done(done))
    print(f"{n} repl{'y' if n == 1 else 'ies'} posted" + (f", {skipped} skipped for good" if skipped else ""))
    if stopped:
        sys.exit(stopped)


if __name__ == "__main__":
    main()
