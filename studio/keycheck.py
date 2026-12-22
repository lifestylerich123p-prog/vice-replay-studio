"""Do the backup publisher's YouTube keys work, and which channel does each open? (Dec 22, owner step #26)

The owner copied YT_CLIENT_ID, YT_CLIENT_SECRET, YT_REFRESH_TOKEN and YT_SPANISH_REFRESH_TOKEN by hand into GitHub's
protected 'publishing' environment for .github/workflows/publish-fallback.yml; nothing else tries them before a real
outage day. GitHub Actions workflow backup-keycheck (.github/workflows/backup-keycheck.yml, daily + Run workflow)
runs this in its job 'keys'; it also runs anywhere the four settings are present. Standard library only (the job installs nothing). Kept out of
studio/fallback.py on purpose: that module's run part never touches keys (tests/test_fallback.py ReadOnlyTest).

For each key: Google turns it into an access token; YouTube says which channel it opens (channels.list mine=true,
1 quota unit); Google's tokeninfo says what it may do (no quota). OK needs one of OUR channels plus the two permissions
the backup run uses: uploading videos (studio.spend upload) and managing playlists/comments (studio.mapseries sync,
pinned comments). Uploads nothing, writes nothing to YouTube, and never prints a key, a channel id or Google's error
text: only OK / FAIL per setting name, what it opens and what to do.

    python -m studio.keycheck                                  # print OK / FAIL per key (exit 1 on FAIL)
    python -m studio.keycheck --github-output "$GITHUB_OUTPUT"  # job 'keys': also hand ok + lines to 'report'
    python -m studio.keycheck --issue                          # job 'report' (no keys): switch + result -> issue

Runs daily in .github/workflows/backup-keycheck.yml; a problem opens ONE issue labelled backup-keys.
"""
import argparse
import datetime as dt
import json
import os
import sys
import urllib.error
import urllib.parse
import urllib.request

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
    from . import youtube_upload as yu  # here, not at the top: the report job never loads key code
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


LABEL = "backup-keys"
SWITCH_OFF = ("the repository variable PUBLISH_FALLBACK is not 'on', so the backup publisher never starts: Settings -> "
              "Secrets and variables -> Actions -> Variables -> Repository variables -> New repository variable "
              "(an Environment variable of that name is not read; docs/OWNER-TODO.md #26)")


def summary(switch, keys_result, keys_ok, keys_lines, run_url="", now=None):
    """The report job's view (no keys there): -> monitor-style result for monitor.sync_issue. Missing data is a
    problem, never a pass: a key job that didn't finish or left no lines is reported as such."""
    t = (now or dt.datetime.now(dt.timezone.utc)).isoformat(timespec="seconds")
    problems = []
    if (switch or "").strip().lower() != "on":
        problems.append({"level": "critical", "what": SWITCH_OFF})
    lines = [x for x in (keys_lines or "").splitlines() if x.strip()]
    bad = [x for x in lines if ": FAIL" in x or x.startswith(("missing", "RESULT: FAIL"))]
    if keys_ok == "true" and keys_result == "success" and not bad and any(x.startswith("RESULT: OK") for x in lines):
        pass  # a pass needs the check's own OK line, not just a green job
    elif bad:
        problems += [{"level": "critical", "what": "YouTube keys: " + x} for x in bad]
    else:
        problems.append({"level": "critical", "what": f"YouTube keys: the check did not finish (job result "
                                                      f"'{keys_result or 'unknown'}'); see the run log"})
    if problems and run_url:
        problems.append({"level": "info", "what": f"run: {run_url}"})
    return {"t": t, "mode": "daily", "problems": problems, "ok": not problems, "lines": lines}


def main(argv=None):
    ap = argparse.ArgumentParser(prog="python -m studio.keycheck", description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--github-output", help="also write ok=true|false and the lines to this file (GitHub Actions)")
    ap.add_argument("--issue", action="store_true", help="report job: switch + key result -> the backup-keys issue")
    a = ap.parse_args(argv)
    if a.issue:
        from . import monitor
        env = os.environ
        res = summary(env.get("SWITCH"), env.get("KEYS_RESULT"), env.get("KEYS_OK"), env.get("KEYS_LINES"),
                      env.get("RUN_URL", ""))
        print("\n".join(res["lines"]) or "(no lines from the key check)")
        print("switch PUBLISH_FALLBACK:", "on" if (env.get("SWITCH") or "").lower() == "on" else "NOT on")
        for p in res["problems"]:
            if p["level"] == "critical":
                print(f"::error::{p['what']}")
        token, repo = env.get("GITHUB_TOKEN") or env.get("GH_TOKEN"), env.get("GITHUB_REPOSITORY")
        if token and repo:
            print("issue:", monitor.sync_issue(res, LABEL, repo, token, prefix="Vice Replay backup publisher"))
        else:
            print("no GITHUB_TOKEN/GITHUB_REPOSITORY: issue step skipped")
        print("RESULT:", "OK, the backup publisher can start (switch on, both keys work)" if res["ok"] else "FAIL")
        return 0 if res["ok"] else 1
    ok, lines = keycheck()
    print("\n".join(lines))
    if not ok:  # also on the run's summary page (the lines hold no key, id or Google text)
        for line in lines:
            if "FAIL" in line or line.startswith("missing"):
                print(f"::error::{line}")
    if a.github_output:  # the report job decides red/green, so this job stays green and hands over its result
        with open(a.github_output, "a") as f:
            f.write(f"ok={'true' if ok else 'false'}\nlines<<KEYCHECK_EOF\n" + "\n".join(lines) + "\nKEYCHECK_EOF\n")
        return 0
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
