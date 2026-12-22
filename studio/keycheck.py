"""Do the backup publisher's YouTube keys work, and which channel does each open? (Dec 22, owner step #26)

The owner copied YT_CLIENT_ID, YT_CLIENT_SECRET, YT_REFRESH_TOKEN and YT_SPANISH_REFRESH_TOKEN by hand into GitHub's
protected 'publishing' environment for .github/workflows/publish-fallback.yml; nothing else tries them before a real
outage day. GitHub Actions -> publish-fallback -> Run workflow with check_keys = yes runs this (job 'keycheck'); it also
runs anywhere the four settings are present. Standard library only (the job installs nothing). Kept out of
studio/fallback.py on purpose: that module's run part never touches keys (tests/test_fallback.py ReadOnlyTest).

For each key: Google turns it into an access token; YouTube says which channel it opens (channels.list mine=true,
1 quota unit); Google's tokeninfo says what it may do (no quota). OK needs one of OUR channels plus the two permissions
the backup run uses: uploading videos (studio.spend upload) and managing playlists/comments (studio.mapseries sync,
pinned comments). Uploads nothing, writes nothing to YouTube, and never prints a key, a channel id or Google's error
text: only OK / FAIL per setting name, what it opens and what to do.

    python -m studio.keycheck
"""
import json
import os
import sys
import urllib.error
import urllib.parse
import urllib.request

from . import youtube_upload as yu

KEY_NAMES = ("YT_REFRESH_TOKEN", "YT_SPANISH_REFRESH_TOKEN")
# What the backup run needs from each key (tools/youtube_auth.py asks for these; "youtube" is the scope that covers both)
NEEDED = {"youtube.upload": "upload videos", "youtube.force-ssl": "manage playlists and comments"}
NEW_KEY = "make a new key with tools/youtube_auth.py (tick every box on Google's screen) and replace this secret"


def granted(access):
    """Short scope names an access token carries (Google's tokeninfo: no YouTube quota)."""
    url = "https://oauth2.googleapis.com/tokeninfo?" + urllib.parse.urlencode({"access_token": access})
    with urllib.request.urlopen(url, timeout=30) as r:
        return {s.rsplit("/", 1)[-1] for s in (json.load(r).get("scope") or "").split()}


def _why_http(e):
    """What an HTTP error from YouTube/Google means, without its body, URL or headers."""
    try:
        body = e.read().decode(errors="ignore")
    except Exception:
        body = ""
    if e.code == 403 and ("quotaExceeded" in body or "dailyLimitExceeded" in body):
        return "YouTube's daily quota is used up (it resets at 3 AM ET): run the check again after that"
    if e.code in (401, 403):
        return f"HTTP {e.code}: Google won't let this key read the channel; {NEW_KEY}"
    return f"HTTP {e.code} from Google (try again later)"


def keycheck(env=None, access=None, owner=None, ids=None, scopes=None):
    """-> (ok, [lines]). Both channels must be opened by a key with the needed permissions. The uploaders pick keys by
    channel (youtube_upload.token_for), so swapped names still work and are only noted."""
    env = os.environ if env is None else env
    ids = ids or yu.channel_ids()
    access = access or yu.token
    owner = owner or yu._owner_of
    scopes = scopes or granted
    missing = [n for n in ("YT_CLIENT_ID", "YT_CLIENT_SECRET") + KEY_NAMES if not env.get(n)]
    if missing:
        return False, [f"missing in the 'publishing' environment: {', '.join(missing)} (docs/OWNER-TODO.md #26)"]
    name = {ids["en"]: "the English channel", ids.get("es") or "-": "the Spanish channel"}
    want = {"YT_REFRESH_TOKEN": ids["en"], "YT_SPANISH_REFRESH_TOKEN": ids.get("es")}
    res, opens = {}, {}
    for n in KEY_NAMES:
        try:
            acc = access(n)
            who = owner(acc)
            have = scopes(acc)
        except SystemExit as e:  # token() exits with Google's message; keep only what it means
            res[n] = ("expired, revoked or not copied whole (invalid_grant): copy it again; if that fails, " + NEW_KEY
                      if "EXPIRED" in str(e) else
                      "Google refused it: check that YT_CLIENT_ID, YT_CLIENT_SECRET and this key were each copied whole")
            continue
        except urllib.error.HTTPError as e:
            res[n] = _why_http(e)
            continue
        except (urllib.error.URLError, OSError):
            res[n] = "network error while asking Google about this key (try again later)"
            continue
        except Exception as e:  # anything else: name the kind only
            res[n] = f"{type(e).__name__} while asking Google about this key (try again later)"
            continue
        if who not in name:
            res[n] = "it opens a channel that is not Vice Replay or Vice Replay en Español"
            continue
        lacking = [what for sc, what in NEEDED.items() if sc not in have and "youtube" not in have]
        if lacking:
            res[n] = f"opens {name[who]} but may not {' or '.join(lacking)}; {NEW_KEY}"
            continue
        opens[n] = who
    lines = []
    for n in KEY_NAMES:
        if n not in opens:
            lines.append(f"{n}: FAIL, {res[n]}")
            continue
        who, other = opens[n], [k for k in KEY_NAMES if k != n][0]
        if who == want[n]:
            note = ""
        elif opens.get(other) == want[n]:
            note = " (name swapped with the other key: still works, keys are picked by channel)"
        elif opens.get(other) == who:
            note = " (the same channel as the other key)"
        else:
            note = f" (expected {name.get(want[n] or '-', 'the other channel')})"
        lines.append(f"{n}: OK, opens {name[who]}{note}")
    opened = set(opens.values())
    ok = ids["en"] in opened and bool(ids.get("es")) and ids["es"] in opened
    if ok:
        lines.append("RESULT: OK, the backup publisher can reach both channels (nothing was uploaded)")
    else:
        lacking = [name[c] for c in (ids["en"], ids.get("es")) if c and c not in opened]
        lines.append("RESULT: FAIL, no working key for " + " and ".join(lacking or ["the Spanish channel (no id in config)"]))
    return ok, lines


def main():
    ok, lines = keycheck()
    print("\n".join(lines))
    if not ok:  # also on the run's summary page (the lines hold no key, id or Google text)
        for line in lines:
            if "FAIL" in line or line.startswith("missing"):
                print(f"::error::{line}")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
