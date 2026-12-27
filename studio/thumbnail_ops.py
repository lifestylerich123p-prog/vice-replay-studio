"""Custom thumbnails through YouTube's official thumbnails.set, with checks and a record of every attempt (owner Nov 30:
"channel identity verification, image format and size validation, thumbnail file hashes, duplicate prevention,
upload result verification, error classification, bounded retries, persistent operation records").

    python -m studio.thumbnail_ops set <videoId> <image> --lang en|es     # one checked attempt
    python -m studio.thumbnail_ops retry-blocked                           # re-try BLOCKED ones whose channel is now
                                                                           # verified (studio.ytcaps); never otherwise
    python -m studio.thumbnail_ops log                                     # the last attempts

Rules: the token's channel must own the video and match --lang; JPEG/PNG only, at most 2 MB, 16:9 within 2%, width
>= 640 (YouTube: 1280x720 recommended, 2 MB max); the same image (SHA-256) already set on the same video is skipped;
403 = BLOCKED (the channel can't use custom thumbnails yet: one owner action, no automatic retry until the channel's
verification status changes); 400 = INVALID; 404 = NOT_FOUND; 429/5xx = transient, retried at most twice with
backoff. Every attempt goes to content/learn/thumbnail-ops.jsonl. Official API only: no Studio automation, cookies
or private endpoints.
"""
import argparse
import datetime as dt
import hashlib
import json
import struct
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LOG = ROOT / "content" / "learn" / "thumbnail-ops.jsonl"
API = "https://youtube.googleapis.com/youtube/v3/"
UPLOAD = "https://www.googleapis.com/upload/youtube/v3/thumbnails/set?videoId="
MAX_BYTES = 2 * 1024 * 1024
RETRIES = 2
TRANSIENT = {429, 500, 502, 503, 504}


def image_info(path):
    """(kind, width, height) from the file header, or raises ValueError. No external libraries."""
    b = Path(path).read_bytes()
    if b[:8] == b"\x89PNG\r\n\x1a\n":
        w, h = struct.unpack(">II", b[16:24])
        return "png", w, h
    if b[:2] == b"\xff\xd8":
        i = 2
        while i < len(b) - 9:
            if b[i] != 0xFF:
                i += 1
                continue
            marker = b[i + 1]
            if marker in (0xC0, 0xC1, 0xC2, 0xC3, 0xC5, 0xC6, 0xC7, 0xC9, 0xCA, 0xCB, 0xCD, 0xCE, 0xCF):
                h, w = struct.unpack(">HH", b[i + 5:i + 9])
                return "jpeg", w, h
            seg = struct.unpack(">H", b[i + 2:i + 4])[0]
            i += 2 + seg
        raise ValueError("JPEG without a size header")
    raise ValueError("not a JPEG or PNG")


def validate(path):
    """List of problems (empty = fine)."""
    p = Path(path)
    if not p.exists():
        return [f"{path} doesn't exist"]
    out = []
    if p.stat().st_size > MAX_BYTES:
        out.append(f"{p.stat().st_size} bytes > 2 MB")
    try:
        kind, w, h = image_info(p)
    except ValueError as e:
        return out + [str(e)]
    if w < 640:
        out.append(f"width {w} < 640")
    if h and abs(w / h - 16 / 9) > 0.02 * 16 / 9:
        out.append(f"{w}x{h} isn't 16:9")
    return out


def sha256(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def history(path=None):
    p = Path(path or LOG)
    return [json.loads(x) for x in p.read_text().splitlines() if x.strip()] if p.exists() else []


def record(row, path=None):
    p = Path(path or LOG)
    p.parent.mkdir(parents=True, exist_ok=True)
    with p.open("a") as f:
        f.write(json.dumps({"t": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"), **row},
                           ensure_ascii=False) + "\n")


def already_set(video, digest, rows=None):
    rows = history() if rows is None else rows
    return any(r.get("video") == video and r.get("sha256") == digest and r.get("result") == "SUCCESS" for r in rows)


def classify(code, body=""):
    if code == 403:
        return "BLOCKED"
    if code == 400:
        return "INVALID"
    if code == 404:
        return "NOT_FOUND"
    if code in TRANSIENT:
        return "TRANSIENT"
    return "FAILED"


def _http(method, url, tok, data=None, ctype=None):
    h = {"Authorization": f"Bearer {tok}", **({"Content-Type": ctype} if ctype else {})}
    try:
        with urllib.request.urlopen(urllib.request.Request(url, data=data, method=method, headers=h), timeout=120) as r:
            raw = r.read()
            return r.status, (json.loads(raw) if raw else {})
    except urllib.error.HTTPError as e:
        return e.code, {"error": e.read().decode(errors="ignore")[:600]}


def token_for_lang(lang):
    if lang == "es":
        from . import youtube_es as y
        return y.token_for(y.config().get("vice-replay-es", {}).get("channel_id"), y.ENV)
    from . import youtube_upload
    return youtube_upload.token()


def expected_channel(lang):
    from . import youtube_es as y
    cfg = y.config()
    return cfg.get("vice-replay-es" if lang == "es" else "vice-replay", {}).get("channel_id")


def set_thumbnail(video, image, lang, tok=None, http=None, sleep=time.sleep, log_path=None):
    """One checked attempt (with bounded retries for transient errors). Returns the recorded row."""
    http = http or _http
    base = {"video": video, "lang": lang, "file": str(image)}
    probs = validate(image)
    if probs:
        row = {**base, "result": "INVALID_FILE", "reason": "; ".join(probs)}
        record(row, log_path)
        return row
    digest = sha256(image)
    base["sha256"] = digest
    if already_set(video, digest, history(log_path)):
        row = {**base, "result": "SKIPPED_DUPLICATE", "reason": "this exact image is already set on this video"}
        record(row, log_path)
        return row
    tok = tok or token_for_lang(lang)
    code, me = http("GET", API + "channels?part=id&mine=true", tok)
    mine = ((me.get("items") or [{}])[0]).get("id")
    code, v = http("GET", API + f"videos?part=snippet&id={video}", tok)
    owner = ((v.get("items") or [{}])[0]).get("snippet", {}).get("channelId")
    want = expected_channel(lang)
    if not owner or owner != mine or (want and mine != want):
        row = {**base, "result": "WRONG_CHANNEL", "reason": f"token channel {mine}, video channel {owner}, expected {want}"}
        record(row, log_path)
        return row
    data = Path(image).read_bytes()
    ctype = "image/png" if image_info(image)[0] == "png" else "image/jpeg"
    for attempt in range(RETRIES + 1):
        code, body = http("POST", UPLOAD + video, tok, data, ctype)
        if code == 200:
            items = body.get("items") or [{}]
            ok = bool(items[0].get("default") or items[0].get("high") or items[0].get("maxres"))
            row = {**base, "result": "SUCCESS" if ok else "UNVERIFIED", "attempts": attempt + 1,
                   "reason": "API returned the new thumbnail URLs" if ok else "200 without thumbnail URLs"}
            break
        kind = classify(code, str(body))
        if kind != "TRANSIENT" or attempt == RETRIES:
            row = {**base, "result": kind if kind != "TRANSIENT" else "TRANSIENT_FAILED", "http": code,
                   "attempts": attempt + 1, "reason": str(body.get("error", ""))[:300],
                   "retry_automatically": False if kind in ("BLOCKED", "INVALID", "NOT_FOUND") else kind == "TRANSIENT"}
            break
        sleep(2 + 4 * attempt)
    record(row, log_path)
    if row["result"] == "BLOCKED":
        from . import owner_actions
        owner_actions.add(f"verify:{lang}", lang, "Verify the channel (phone) so custom thumbnails work",
                          "https://www.youtube.com/verify",
                          "sign in as this channel, verify with a phone number; then the system re-tries the thumbnail itself",
                          1, why=f"thumbnails.set returned 403 for {video}")
    return row


def retry_blocked(caps=None):
    """Re-try BLOCKED thumbnails only for channels the capability registry now shows as verified."""
    from . import ytcaps
    caps = caps or ytcaps.load()
    rows = history()
    last = {}
    for r in rows:
        last[r["video"]] = r
    out = []
    for vid, r in last.items():
        if r.get("result") != "BLOCKED":
            continue
        if (caps.get(r["lang"], {}).get("verified") or {}).get("value") is not True:
            continue
        out.append(set_thumbnail(vid, r["file"], r["lang"]))
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(prog="python -m studio.thumbnail_ops", description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["set", "retry-blocked", "log"])
    ap.add_argument("video", nargs="?")
    ap.add_argument("image", nargs="?")
    ap.add_argument("--lang", choices=["en", "es"], default="en")
    from . import ytid
    a = ap.parse_args(ytid.argv(argv))
    if a.cmd == "set":
        row = set_thumbnail(a.video, a.image, a.lang)
        print(json.dumps(row, ensure_ascii=False))
        return 0 if row["result"] in ("SUCCESS", "SKIPPED_DUPLICATE") else 1
    if a.cmd == "retry-blocked":
        rows = retry_blocked()
        print(json.dumps(rows, ensure_ascii=False) if rows else "nothing to retry (no BLOCKED thumbnail on a verified channel)")
        return 0
    for r in history()[-10:]:
        print(f"{r['t']} {r['video']} {r['lang']} {r['result']} {r.get('reason', '')[:80]}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
