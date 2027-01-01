"""The channel home pages, kept in order from config/channel-home.json (owner Jan 1, 2027: outside viewers couldn't find the
secrets or the PS5 help, and the second row was old streamer news).

    python -m studio.channel_home                 # what is different from the config (about 10 quota units per channel)
    python -m studio.channel_home apply           # both channels: playlists, missing videos, home rows; then read back
    python -m studio.channel_home apply --lang es # one channel
    python -m studio.channel_home sync            # only add newly public videos to these playlists (after a new secret goes public)

Adds and reorders; never deletes a playlist or a video and never removes a video from a playlist. A home row that isn't
in the config is taken off the page (the playlist stays); the whole old layout is logged in
content/learn/channel-branding.json first. Only public videos are added. Each write costs 50 units: --max caps them.
"""
import json
import re
import sys
import time
from pathlib import Path

from .channel_en import log_branding
from .youtube_es import config as channels
from .youtube_upload import req, token, token_for

ROOT = Path(__file__).resolve().parent.parent
API = "https://youtube.googleapis.com/youtube/v3"
CONFIG = ROOT / "config" / "channel-home.json"
REG = {"en": "uploads.json", "es": "uploads-es.json"}
KEY = {"en": "vice-replay", "es": "vice-replay-es"}
MAX_WRITES = 70
ROW_TITLE = {"vice-replay-es": "Vice Replay en Español", "vice-replay": "Vice Replay (English)"}   # as channel_layout set them


def load(path=CONFIG):
    return json.loads(Path(path).read_text())


def members(rule, registry):
    """Video ids (upload registry order, newest first for a pattern; config order for a list) that belong in a playlist."""
    if rule.get("slugs"):
        by = {}
        for vid, r in registry.items():
            by.setdefault(r.get("slug"), vid)   # the first upload of a slug: extra items of it stay out
        return [by[s] for s in rule["slugs"] if s in by]
    pat, no = re.compile(rule["match"]), set(rule.get("not", []))
    return [v for v, r in reversed(list(registry.items())) if pat.search(r.get("slug") or "") and r.get("slug") not in no]


def row_key(section, names, ids):
    """A home row as the config writes it: playlist title, 'popularuploads' or 'channel:<key>'; None = something else."""
    kind, c = section["snippet"]["type"].lower(), section.get("contentDetails") or {}
    if kind == "singleplaylist":
        return names.get((c.get("playlists") or [None])[0])
    if kind == "multiplechannels":
        return next((f"channel:{k}" for k, i in ids.items() if c.get("channels") == [i]), None)
    return kind


def plan_rows(want, have):
    """(rows to add, rows to take off, True when the order differs). `have` = list of row keys in page order."""
    keep = [k for k in have if k in want]
    return [k for k in want if k not in have], [k for k in have if k not in want], keep != [k for k in want if k in have]


def row_body(k, n, names, ids):
    sn = {"type": "popularuploads", "position": n}
    body = {"snippet": sn}
    if k.startswith("channel:"):
        other = k.split(":", 1)[1]
        sn.update(type="multiplechannels", title=ROW_TITLE[other])
        body["contentDetails"] = {"channels": [ids[other]]}
    elif k != "popularuploads":
        sn["type"] = "singleplaylist"
        body["contentDetails"] = {"playlists": [next(i for i, t in names.items() if t == k)]}
    return body


def _rows(tok):
    r, _ = req("GET", f"{API}/channelSections?part=snippet,contentDetails&mine=true", tok)
    return sorted(r.get("items", []), key=lambda s: s["snippet"]["position"])


def _all(tok, path):
    out, page = [], ""
    while True:
        r, _ = req("GET", f"{API}/{path}&maxResults=50{page}", tok)
        out += r.get("items", [])
        if not r.get("nextPageToken"):
            return out
        page = "&pageToken=" + r["nextPageToken"]


def public(tok, vids):
    ok = set()
    for i in range(0, len(vids), 50):
        r, _ = req("GET", f"{API}/videos?part=status&id={','.join(vids[i:i + 50])}", tok)
        ok |= {v["id"] for v in r.get("items", []) if v["status"]["privacyStatus"] == "public"}
    return [v for v in vids if v in ok]


def run(lang, apply=False, rows=True, cap=MAX_WRITES, tok=None):
    cfg, ids = load()[lang], {k: v["channel_id"] for k, v in channels().items() if v.get("channel_id")}
    tok = tok or (token() if lang == "en" else token_for(ids[KEY["es"]], "YT_SPANISH_REFRESH_TOKEN"))
    me, _ = req("GET", f"{API}/channels?part=id&mine=true", tok)
    if me["items"][0]["id"] != ids[KEY[lang]]:
        sys.exit(f"refusing: this token is not the {lang} channel")
    left, todo = [cap], []

    def write(label, method, path, body=None):
        if not apply:
            todo.append(label)
            return None
        if left[0] <= 0:
            print(f"  NOT DONE (limit of {cap} writes): {label}")
            return None
        left[0] -= 1
        tries = 4 if path.startswith("playlistItems") and body["snippet"]["playlistId"] not in lists else 1
        for n in range(tries):   # a playlist made a moment ago can answer 404/409/503 for a little while
            try:
                r, _ = req(method, f"{API}/{path}", tok, body)
                break
            except SystemExit:
                if n == tries - 1:
                    raise
                time.sleep(5 * (n + 1))
        todo.append(label)
        return r

    lists = {p["id"]: p["snippet"] for p in _all(tok, "playlists?part=snippet&mine=true")}
    names = {i: sn["title"] for i, sn in lists.items()}
    waiting = [o for o in cfg.get("renamed", {}) if o in names.values()]
    if apply and not rows and waiting:
        sys.exit(f"{lang}: run `apply` first: {waiting} still has its old name, and sync would make a second playlist")
    if rows:
        for old, new in cfg.get("renamed", {}).items():
            pid = next((i for i, t in names.items() if t == old), None)
            if pid and new in names.values():
                print(f"  LOOK: both '{old}' and '{new}' exist (an upload made the new one before the rename); nothing renamed")
            elif pid:
                r = cfg["playlists"].get(new, {})
                if apply:
                    log_branding(lang, "playlist", {"title": old, "description": lists[pid].get("description", "")},
                                 {"title": new, "description": r.get("description", "")}, "channel_home apply")
                write(f"rename playlist '{old}' -> '{new}'", "PUT", "playlists?part=snippet",
                      {"id": pid, "snippet": {"title": new, "description": r.get("description", "")}})
                names[pid] = new
    registry = json.loads((ROOT / "content" / "learn" / REG[lang]).read_text())
    for title, rule in cfg["playlists"].items():
        vids = public(tok, members(rule, registry))
        pid = next((i for i, t in names.items() if t == title), None)
        if not pid and vids:
            r = write(f"new playlist '{title}'", "POST", "playlists?part=snippet,status",
                      {"snippet": {"title": title, "description": rule["description"]}, "status": {"privacyStatus": "public"}})
            pid = (r or {}).get("id")
            if pid:
                names[pid] = title
        inside = {i["contentDetails"]["videoId"] for i in _all(tok, f"playlistItems?part=contentDetails&playlistId={pid}")} \
            if pid in lists else set()   # made a moment ago: empty, and it can answer 404 for a little while
        for v in [v for v in vids if v not in inside]:
            write(f"'{title}' + {registry[v].get('slug')}", "POST", "playlistItems?part=snippet",
                  {"snippet": {"playlistId": pid, "resourceId": {"kind": "youtube#video", "videoId": v}}})
    if rows:
        sec = _rows(tok)
        have = []
        for s in sec:   # a second row for the same thing counts as an unknown row, so it comes off
            k = row_key(s, names, ids)
            have.append(None if k in have else k)
        want = [k for k in cfg["home"] if k in names.values() or k == "popularuploads" or k.startswith("channel:")]
        add, off, order = plan_rows(want, have)
        if add or off or order:
            need = len(add) + len(off) + len(want)   # new rows + old rows + at most one move per row
            if apply and left[0] < need:
                print(f"  HOME ROWS NOT TOUCHED: they need up to {need} writes and {left[0]} are left; run again")
                return todo
            if apply:   # the full old rows, so the page can be put back by hand
                log_branding(lang, "home rows", [{"type": s["snippet"]["type"], "title": s["snippet"].get("title", ""),
                                                  "position": s["snippet"]["position"], "row": k,
                                                  "contentDetails": s.get("contentDetails", {})} for s, k in zip(sec, have)],
                             want, "channel_home apply")
            # new rows first, then the old ones go: a stop in between leaves too many rows, never an empty page
            for k in add:
                write(f"home: {want.index(k) + 1}. {k} (new row)", "POST", "channelSections?part=snippet,contentDetails",
                      row_body(k, want.index(k), names, ids))
            for s, k in zip(sec, have):
                if k not in want:
                    write(f"home: take off '{k or s['snippet'].get('title') or s['snippet']['type']}' (the playlist stays)",
                          "DELETE", f"channelSections?id={s['id']}")
            if apply:
                for n, k in enumerate(want):   # read after every move: each one shifts the others
                    now = _rows(tok)
                    keys = [row_key(s, names, ids) for s in now]
                    if k in keys and keys.index(k) != n:
                        write(f"home: {k} to place {n + 1}", "PUT", "channelSections?part=snippet,contentDetails",
                              {"id": now[keys.index(k)]["id"], **row_body(k, n, names, ids)})
                now = [row_key(s, names, ids) for s in _rows(tok)]
                print(f"{lang} home rows read back: {'match' if now == want else 'DIFFER'}: {now}")
            elif order:
                todo.append("home: put the rows in the config's order")
    print(f"{lang}: {len(todo)} change(s) {'made' if apply else 'to make'}")
    for t in todo:
        print("  " + t)
    return todo


def main(argv):
    if any(a in ("-h", "--help") for a in argv) or (argv and argv[0] not in ("apply", "sync")):
        print(__doc__)
        return 0 if any(a in ("-h", "--help") for a in argv) else 2
    rest, i = argv[1:], 0
    while i < len(rest):   # a typing mistake must never turn into a real write
        ok = (rest[i] == "--lang" and rest[i + 1:i + 2] in (["en"], ["es"])) or (rest[i] == "--max" and rest[i + 1:] and rest[i + 1].isdigit())
        if not ok:
            print(f"unknown option {rest[i]!r}\n{__doc__}")
            return 2
        i += 2
    langs = [argv[argv.index("--lang") + 1]] if "--lang" in argv else ["en", "es"]
    cap = int(argv[argv.index("--max") + 1]) if "--max" in argv else MAX_WRITES
    for lang in langs:
        run(lang, apply=bool(argv), rows=argv[:1] != ["sync"], cap=cap)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
