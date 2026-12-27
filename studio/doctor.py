"""System doctor (free, no AI): find problems before they cost a post.

    python -m studio.doctor          # check everything -> content/learn/health.md (exit 1 if something needs action)
    python -m studio.doctor --fix    # also posts any missing pinned comment on public videos (already approved)

Checks:
1. YouTube connection: the refresh token still works, and days since the last reconnect (Google app in Testing mode
   expires it after 7 days; content/learn/youtube_connected.txt holds the date of the last reconnect).
2. Comments: every public upload from the last 7 days that we made from an episode has our pinned comment.
3. Website: home, gear, guides, live page and sitemap answer 200.
4. Disk: free space for renders.
5. Upload registry: content/learn/uploads.json exists and is current.
6. Instagram: the Reels token works, the account answers, today's publishing quota, overdue queued Reels.
7. How-To slot (owner Dec 23, decision howto-daily-dec23): tomorrow's How-To slot on each channel holds a booked How-To,
   and the How-To reserves are at their minimum (local files only).
"""
import argparse
import datetime as dt
import json
import os
import shutil
import subprocess
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LEARN = ROOT / "content" / "learn"
YT = "https://youtube.googleapis.com/youtube/v3/"



def queue_clashes():
    """Booked approved_queue items whose slug was already uploaded as a DIFFERENT video (the episode file was overwritten
    by a new Short): the uploader matches by slug and would skip the new one as already posted."""
    import re as _re
    ROOT = LEARN.parent.parent
    try:
        q = json.loads((LEARN / "approved_queue.json").read_text())["items"]
        ups = json.loads((LEARN / "uploads.json").read_text())
    except (OSError, ValueError, KeyError):
        return []
    norm = lambda s: _re.sub(r"#\w+|[^a-z0-9]+", " ", str(s).lower()).strip()

    def titles(obj, acc):
        if isinstance(obj, dict):
            for k, v in obj.items():
                if "title" in k:
                    for x in (v if isinstance(v, list) else [v]):
                        if isinstance(x, str):
                            acc.add(norm(x))
                titles(v, acc)
        elif isinstance(obj, list):
            for v in obj:
                titles(v, acc)
        return acc
    today = dt.date.today().isoformat()
    out = []
    for i in q:
        if i.get("es_only") or (i.get("en") or [""])[0] < today:
            continue
        uploaded = [u for u in ups.values() if (u.get("slug"), u.get("item")) == (i.get("slug"), i.get("item"))]
        if not uploaded:
            continue
        try:
            ep = json.loads((ROOT / "episodes" / f"{i['slug']}.json").read_text())
        except (OSError, ValueError):
            continue
        known = titles(ep, set())
        for u in uploaded:
            if norm(u.get("title", "")) not in known:
                out.append(f"Booked {i['slug']} {i['item']} ({i['en'][0]}) shares its slug with an older upload "
                           f"(\"{u.get('title', '')[:50]}\"): the uploader would skip it as already posted; rename the episode")
                break
    return out

def item_segments(ep, item):
    """The segments one booked queue item plays: the main video, the Short, or a named extra Short (news/tips/...)."""
    if item == "main":
        return ep.get("segments") or []
    if item == "short":
        sh = ep.get("short")
        return (sh.get("segments") if isinstance(sh, dict) else sh) or []
    extra = next((s for s in ep.get("shorts") or [] if isinstance(s, dict) and s.get("id") == item), {})
    return extra.get("segments") or []


def map_gaps(items, load_episode, start, days=7):
    """Days (ISO dates) from `start` with no English map Short booked. Owner, Nov 25: "Start posting the maps videos at
    least one a day". A map Short is a Short with an official-map card (chart type "map")."""
    have = set()
    for i in items:
        en = i.get("en")
        if not en or i.get("es_only") or i.get("item", "short") == "main":
            continue
        try:
            segs = item_segments(load_episode(i["slug"]), i.get("item", "short"))
        except (OSError, ValueError, KeyError):
            continue
        if any(isinstance(s.get("chart"), dict) and s["chart"].get("type") == "map" for s in segs):
            have.add(en[0])
    return [d for d in ((start + dt.timedelta(days=k)).isoformat() for k in range(days)) if d not in have]


def howto_slot_gaps(items, load_episode, day, cfg_by_lang, is_howto):
    """Owner Dec 23 (decision howto-daily-dec23): ["EN 12:00 PM", ...] How-To slots on `day` (ISO date) that hold no
    booked How-To. `cfg_by_lang` {lang: approvals.auto_cfg(...)}; `is_howto(ep)` the episode test. Pure, no network."""
    gaps = []
    for lang in ("en", "es"):
        for t in cfg_by_lang[lang].get("howto_slots") or []:
            holder = next((i for i in items if isinstance(i.get(lang), (list, tuple)) and list(i[lang][:2]) == [day, t]
                           and i.get("item", "short") == "short" and not (lang == "en" and i.get("es_only"))), None)
            ok = False
            if holder is not None:
                try:
                    ok = is_howto(load_episode(holder["slug"]))
                except (OSError, ValueError, KeyError):
                    ok = False
            if not ok:
                gaps.append(f"{lang.upper()} {t}" + (f" ({holder['slug']} is not a How-To)" if holder else ""))
    return gaps


def howto_lines(items, load_episode, tomorrow, cfg_by_lang, is_howto, reserve_line):
    """(warn, ok) lines for the How-To slot: tomorrow's How-To slot (EN and ES) without a booked How-To, and How-To
    reserves below their minimum (`reserve_line` = reserve.howto_brief_line()). No network."""
    warn, ok = [], []
    if not any(c.get("howto_slots") for c in cfg_by_lang.values()):
        return warn, ok
    gaps = howto_slot_gaps(items, load_episode, tomorrow, cfg_by_lang, is_howto)
    if gaps:
        warn.append(f"No How-To booked tomorrow ({tomorrow}) at the How-To slot: {', '.join(gaps)} (owner Dec 23: one "
                    "How-To a day per channel): python -m studio.schedule place <how-to-slug> --lang en|es --kind howto, "
                    "or python -m studio.reserve place <how-to-reserve> --lang en|es --slot \"<day> <How-To slot>\"")
    else:
        ok.append(f"Tomorrow's How-To slots hold a How-To ({tomorrow})")
    if "BELOW MINIMUM" in reserve_line or "unavailable" in reserve_line:
        warn.append(reserve_line[:1].upper() + reserve_line[1:] + ": make How-Tos (python -m studio.howto plan)")
    else:
        ok.append(reserve_line[:1].upper() + reserve_line[1:])
    return warn, ok


def lane_line(items, tomorrow, cfg_by_lang, is_lane):
    """(warn, ok) for tomorrow's slot of the videos without GTA 6 (owner Dec 24: "just put one daily in a different
    time"; decision brand-lanes-dec24). Empty = a reminder, never a reason for weak content. No network."""
    if not any(c.get("lane_slots") for c in cfg_by_lang.values()):
        return [], []
    gaps = [f"{lang.upper()} {t}" for lang in ("en", "es") for t in cfg_by_lang[lang].get("lane_slots") or []
            if not any(list(i.get(lang) or [])[:2] == [tomorrow, t] and is_lane(i["slug"]) for i in items)]
    if gaps:
        return [f"No video without GTA 6 booked tomorrow ({tomorrow}): {', '.join(gaps)} (python -m studio.schedule place "
                "<slug> --lang en|es --kind lane; an empty slot is better than weak content)"], []
    return [], [f"Tomorrow's videos without GTA 6 are booked ({tomorrow})"]


def readiness_lines(late):
    """(bad, warn) health lines for readiness.problems() rows. Dec 23 (upgrade scan round 2 GH-5): a long video whose
    local file isn't the one the independent review passed is a WARNING with the right fix (re-rendering makes yet
    another unreviewed file; studio.longform holds the video either way), a long video missing here stays red with the
    same advice; a missing Spanish render says to run the pronunciation check first (CLAUDE.md: before every Spanish
    render). Every other problem stays red: re-render it."""
    bad, warn = [], []
    for w, s, it, lang, msg in late:
        head = f"Booked {lang.upper()} {it} {s} ({w:%a %-I:%M %p})"
        # Dec 23 (round 2 review): the exact two readiness messages (studio/readiness.py), not any text with "review":
        # a future failing QC check named "... review" must stay red
        if it == "main" and (msg.startswith("local render is not the reviewed file")
                             or msg == "no independent long-form review recorded"):
            warn.append(f"{head}: {msg}. Don't re-render: run its publish from the container that holds the reviewed "
                        f"file, or get a new independent check (python -m studio.longform review); it is held until then")
        elif it == "main" and msg == "not rendered":  # stays red; a new render needs a new independent check too
            bad.append(f"{head} isn't ready: {msg} here. Run its publish from the container that holds the reviewed "
                       f"file, or re-render it and get a new independent check (python -m studio.longform review)")
        elif lang == "es" and it == "short" and msg == "not rendered":
            bad.append(f"{head} isn't ready: {msg}. Render it now: python -m studio.pronounce_check episodes/{s}.json "
                       f"--whisper, then python -m studio.make_video episodes/{s}.json --short --es, then read its "
                       f"check frames")
        else:
            bad.append(f"{head} isn't ready: {msg}. Re-render it now")
    return bad, warn


def site_soon_lines(root=ROOT, site_dir=None, today=None):
    """Dec 23 (round 2 review, DH-7/TB-2): warning lines for deal guides whose `expires` is within 7 days and for built
    pages stating a dated window near or past its end (studio.site_stale.expiring_soon / dated_claims); no scheduled
    job ran site_stale, so these reached nobody. Never raises: a failing check says unavailable, a missing site
    checkout says the dated-claim check did not run (never a silent 0)."""
    out = []
    try:
        from .site_stale import dated_claims, expiring_soon
    except Exception as e:  # noqa: BLE001 - the health check must not crash
        return [f"Website (soon): deal-expiry and dated-claim checks unavailable ({type(e).__name__})"]
    try:
        out += ["Website (soon): " + w for w in expiring_soon(root, today)]
    except Exception as e:  # noqa: BLE001
        out.append(f"Website (soon): deal-expiry check unavailable ({type(e).__name__})")
    site_dir = Path(site_dir) if site_dir else Path(root).parent / "vicereplay-site"
    if not site_dir.is_dir():
        out.append(f"Website: dated-claim check not run (site checkout not found: {site_dir})")
        return out
    try:
        out += [("Website (soon): " if lvl == "SOON" else "Website: ") + w for lvl, w in dated_claims(site_dir, today)]
    except Exception as e:  # noqa: BLE001
        out.append(f"Website: dated-claim check unavailable ({type(e).__name__})")
    return out


def growth_audit_line(now=None, path=None):
    """Dec 23 (round 2 review, DH-4): (level, line) from studio.cycle's growth-audit age row: ok when fresh, warn when
    stale (the audit sat at Dec 9 for two weeks while every reader showed it as current) or unavailable. Report only,
    never raises, never green for unreadable data."""
    try:
        from . import cycle
        _, status, ev = cycle.growth_audit_row(now, path)
    except Exception as e:  # noqa: BLE001 - the health check must not crash
        return "warn", f"Growth audit age: unavailable ({type(e).__name__})"
    if status == "PASS":
        return "ok", f"Growth audit fresh: {ev}"
    if status == "WARN":
        return "warn", (f"Growth audit STALE: {ev}: python -m studio.growth (1:05 PM report) refreshes "
                        "content/learn/growth-audit.json; until then outcomes/targets/oppscore read it as stale")
    return "warn", f"Growth audit age: {ev}"


def ci_line(runs=None):
    """(level, line) for the newest finished GitHub run of the `tests` workflow on main. Dec 24: the date-shift jobs
    caught a test that would have stopped every release from Dec 25, and 11 hours of red runs went unread. Report only:
    no gh here, no answer or an unknown shape is n/a (a warning is only a real failed run); never raises, and nothing is
    ever started or re-run on GitHub. `runs`: gh's list, newest first (tests)."""
    if runs is None:
        try:
            r = subprocess.run(["gh", "run", "list", "--workflow", "tests", "--branch", "main", "--limit", "10",
                                "--json", "conclusion,status,headSha,createdAt"], cwd=ROOT, capture_output=True,
                               text=True, timeout=30)
            runs = json.loads(r.stdout) if r.returncode == 0 else None
        except (OSError, ValueError, subprocess.SubprocessError):
            runs = None
    if not isinstance(runs, list):
        return "n/a", "GitHub tests: not readable from here"
    try:
        # a run replaced by a newer push is "cancelled": it says nothing about the code
        done = [x for x in runs if x["status"] == "completed" and x["conclusion"] not in ("cancelled", "skipped")]
        if not done:
            return "n/a", "GitHub tests: no finished run in the last 10"
        red = 0
        for x in done:
            if x["conclusion"] == "success":
                break
            red += 1
        if not red:
            return "ok", f"GitHub tests green on {done[0]['headSha'][:8]}"
        first = done[red - 1]
        return "warn", (f"GitHub tests FAILED on the newest {red} finished run{'s' if red > 1 else ''} (since "
                        f"{first['createdAt'][:16].replace('T', ' ')} UTC, {first['headSha'][:8]}): read it with "
                        f"`gh run list --workflow tests`; a date-shift failure stops our releases on that date")
    except (KeyError, TypeError, AttributeError):
        return "n/a", "GitHub tests: answer not understood"


def desc_links(check=None):
    """(level, line) of studio.desclinks for the health report: ok, warn or n/a (no site checkout); never raises."""
    try:
        from . import desclinks
        res = (check or desclinks.check)()
        return desclinks.summary(res)
    except Exception as e:  # noqa: BLE001 - the health check must not crash
        return "warn", f"Description-link check failed ({type(e).__name__}): python -m studio.desclinks"


def _branch_in_main(sha, branch, main="origin/main"):
    """True when the helper branch's tip (sha from ls-remote) is already contained in main (merged under any title)."""
    import subprocess
    try:
        subprocess.run(["git", "fetch", "-q", "origin", branch], cwd=ROOT, timeout=60, capture_output=True)
        r = subprocess.run(["git", "merge-base", "--is-ancestor", sha, main], cwd=ROOT, timeout=60, capture_output=True)
        return r.returncode == 0
    except Exception:  # noqa: BLE001 - an unknown answer stays "not merged" (the warning is the safe side)
        return False


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--fix", action="store_true")
    a = ap.parse_args()
    ok, warn, bad = [], [], []

    # 1. YouTube connection
    tok = None
    try:
        from .youtube_upload import req, token
        tok = token()
        ok.append("YouTube connection works")
    except SystemExit as e:
        bad.append(f"YouTube connection FAILED: {str(e)[:160]}. Reconnect: tools/youtube_auth.py, then update "
                   "YT_REFRESH_TOKEN in the environment settings.")
    # 1a. Booked Shorts that reuse an uploaded slug (Nov 24: a new "Dexter" map Short reused the slug of an old private
    # one, so the uploader would have treated it as already posted). Every booked item must be new.
    for msg in queue_clashes():
        bad.append(msg)
    # 1a2. At least one map Short a day (owner, Nov 25: "Start posting the maps videos at least one a day")
    try:
        root = LEARN.parent.parent
        gaps = map_gaps(json.loads((LEARN / "approved_queue.json").read_text())["items"],
                        lambda s: json.loads((root / "episodes" / f"{s}.json").read_text()), dt.date.today())
        if gaps:
            warn.append(f"No map Short booked on {', '.join(gaps)} (owner Nov 25: at least one map video a day): "
                        f"move one in from a day with two or more, or make a new \"where is X\" Short")
        else:
            ok.append("A map Short is booked every day for the next 7 days")
    except (OSError, ValueError, KeyError) as e:
        warn.append(f"Map-a-day check failed: {type(e).__name__}")
    # 1b2. The numbered map series (owner APPROVE, Nov 26): a booked spot's badge number must match its place
    try:
        from . import mapseries
        off = [dict(m, ch="EN") for m in mapseries.stale(mapseries.current("en"))] + \
            [dict(m, ch="ES") for m in mapseries.stale(mapseries.current("es"))]  # Phase 10: each channel's own series
        if off:
            warn.append("Map series numbers out of order (a Short was moved): " +
                        ", ".join(f"{m['ch']} {m['slug']} is #{m['n']}, says #{m['stored']}" for m in off[:4]) +
                        ": run `python -m studio.mapseries number`, then re-render with `python -m studio.ship`")
        else:
            ok.append("Map series numbers match the schedule")
    except (OSError, ValueError, KeyError) as e:
        warn.append(f"Map series check failed: {type(e).__name__}")
    # 1c. Booked videos in the next 48 h must be rendered, 30 fps and past their quality check (Nov 24)
    try:
        from . import readiness
        late = readiness.problems(hours=48)
        b, w_ = readiness_lines(late)
        bad += b
        warn += w_
        if not late:
            ok.append("Every video booked in the next 48 h is rendered and passed its checks")
    except Exception as e:  # noqa: BLE001 - the health check must not crash
        warn.append(f"Readiness check failed: {type(e).__name__}")
    # 1c2. Dec 23 (upgrade scan round 2 GH-1): gate records on a near slot their Short doesn't hold (a stray approval
    # counts toward that day's 2-a-day cap and the manual uploaders can send it); report only
    try:
        from . import reserve
        level, msg = reserve.strays_now()
        {"ok": ok, "warn": warn, "bad": bad}.get(level, warn).append(msg)
    except Exception as e:  # noqa: BLE001 - the health check must not crash
        warn.append(f"Unbooked gate-record check failed: {type(e).__name__}")
    # 1c3. Owner Dec 23 (decision howto-daily-dec23): tomorrow's How-To slot (EN + ES) holds a How-To; How-To reserves
    # at their minimum. Local files only
    try:
        from . import approvals, howto, reserve
        root = LEARN.parent.parent
        cfg_all = approvals._config_all()
        w_, o_ = howto_lines(json.loads((LEARN / "approved_queue.json").read_text())["items"],
                             lambda s: json.loads((root / "episodes" / f"{s}.json").read_text()),
                             (dt.datetime.now(approvals.ET).date() + dt.timedelta(days=1)).isoformat(),
                             {"en": approvals.auto_cfg("youtube-en"), "es": approvals.auto_cfg("youtube-es")},
                             lambda ep: howto.is_howto(ep, cfg_all), reserve.howto_brief_line(root))
        warn += w_
        ok += o_
        from . import lanes
        w_, o_ = lane_line(json.loads((LEARN / "approved_queue.json").read_text())["items"],
                           (dt.datetime.now(approvals.ET).date() + dt.timedelta(days=1)).isoformat(),
                           {"en": approvals.auto_cfg("youtube-en"), "es": approvals.auto_cfg("youtube-es")},
                           lambda s: lanes.is_lane_slug(s, root / "episodes"))
        warn += w_
        ok += o_
        from . import openslots  # Dec 27: nothing looked further ahead than tomorrow while slots were empty from Jan 13
        rows = openslots.now_gaps(root=root)
        warn += [f"{l} (python -m studio.openslots)" for l in openslots.lines(rows)]
        if not rows:
            ok.append(f"No empty publishing slot in the next {openslots.DAYS} days")
    except Exception as e:  # noqa: BLE001 - the health check must not crash
        warn.append(f"How-To slot check failed: {type(e).__name__}")
    # 1b0. Dec 23 (round 2 review, DH-4): the growth audit's age (studio.cycle's row), report only
    level, msg = growth_audit_line()
    (ok if level == "ok" else warn).append(msg)
    # 1b. The learner (Nov 23: it went 2 days without a refresh when the daily runs couldn't push)
    snap = LEARN / "channel.json"
    if snap.exists():
        try:
            checked = dt.datetime.fromisoformat(json.loads(snap.read_text())["checked"].replace("Z", "+00:00"))
            hrs = (dt.datetime.now(dt.timezone.utc) - checked).total_seconds() / 3600
            if hrs > 36:
                warn.append(f"Learner is {hrs / 24:.1f} days old (last refresh {checked:%b %-d}): run python -m "
                            f"studio.learn --mine so the scorecard sees the new Shorts")
            else:
                ok.append(f"Learner fresh ({hrs:.0f} h old)")
        except (ValueError, KeyError, OSError):
            warn.append("content/learn/channel.json can't be read: run python -m studio.learn --mine")
    stamp = LEARN / "youtube_connected.txt"
    if stamp.exists():
        try:
            text = stamp.read_text().strip()
            last = dt.date.fromisoformat(text[:10])
            days = (dt.date.today() - last).days
            due = last + dt.timedelta(days=7)
            if "production" in text:  # Nov 22: the Google app is published, so keys no longer expire after 7 days
                ok.append(f"YouTube keys from {last:%b %-d} (Google app in production: no 7-day expiry)")
            elif days >= 6:
                bad.append(f"YouTube connection expires around {due:%a %b %-d} ({days} days since reconnect): "
                           "reconnect today or uploads stop.")
            elif days >= 5:
                warn.append(f"YouTube connection expires around {due:%a %b %-d}: plan to reconnect.")
            else:
                ok.append(f"YouTube reconnect due around {due:%a %b %-d}")
        except ValueError:
            warn.append("content/learn/youtube_connected.txt has no valid date")
    else:
        warn.append("Unknown last YouTube reconnect date (write it to content/learn/youtube_connected.txt)")

    # 1a. Keys saved under the right names? (they're picked by channel, so a swap still works, but tidy it)
    try:
        from .youtube_upload import _owner_of, channel_ids
        if os.environ.get("YT_REFRESH_TOKEN") and _owner_of(token("YT_REFRESH_TOKEN")) != channel_ids()["en"]:
            warn.append("YT_REFRESH_TOKEN holds the Spanish channel's key (still works: keys are picked by channel). "
                        "Tidy the settings: English key in YT_REFRESH_TOKEN, Spanish key in YT_SPANISH_REFRESH_TOKEN.")
    except (SystemExit, Exception):  # noqa: BLE001 - informational only
        pass

    # 1b. Spanish channel (Vice Replay en Español): its own token, same 7-day expiry while the Google app is in Testing
    if os.environ.get("YT_SPANISH_REFRESH_TOKEN") or os.environ.get("YT_ES_REFRESH_TOKEN"):
        try:
            from . import youtube_es
            from .youtube_upload import channel_ids, token_for
            youtube_es.check_channel(token_for(channel_ids()["es"], youtube_es.ENV))
            ok.append("Spanish channel (Vice Replay en Español) connection works")
        except SystemExit as e:
            bad.append(f"Spanish channel connection FAILED: {str(e)[:160]}")
    else:
        warn.append("Spanish channel token not loaded in this session (it loads when a session starts)")

    # 2. Pinned comments on recent public uploads
    if tok:
        reg = json.loads((LEARN / "uploads.json").read_text()) if (LEARN / "uploads.json").exists() else {}
        ch, _ = req("GET", YT + "channels?part=id&mine=true", tok)
        cid = ch["items"][0]["id"]
        ids = list(reg)[-40:]
        missing = []
        if ids:
            v, _ = req("GET", YT + "videos?part=snippet,status&id=" + ",".join(ids), tok)
            now = dt.datetime.now(dt.timezone.utc)
            for x in v.get("items", []):
                if x["status"]["privacyStatus"] != "public":
                    continue
                pub = dt.datetime.fromisoformat(x["snippet"]["publishedAt"].replace("Z", "+00:00"))
                if (now - pub).days > 7 or (now - pub).total_seconds() < 20 * 60:
                    continue
                t, _ = req("GET", YT + f"commentThreads?part=snippet&videoId={x['id']}&maxResults=50", tok)
                mine = any(c["snippet"]["topLevelComment"]["snippet"].get("authorChannelId", {}).get("value") == cid
                           for c in t.get("items", []))
                if not mine:
                    missing.append((x["id"], x["snippet"]["title"]))
        for vid, title in missing:
            text = pinned_text(reg.get(vid, {}))
            if a.fix and text:
                from .youtube_upload import comment
                try:
                    comment(tok, vid, text)
                    ok.append(f"Posted the missing comment on '{title[:50]}'")
                except SystemExit as e:  # Dec 27: an emergency stop (or a refusal) must not end the health check here
                    warn.append(f"Missing comment on '{title[:50]}' ({vid}) not posted: {str(e)[:200]}")
            else:
                warn.append(f"No pinned comment on '{title[:50]}' ({vid})" + ("" if text else " and no text in its episode"))
        if not missing:
            ok.append("Every recent public upload has our comment")

    # 2b. Instagram (Reels posting): token works, account answers, daily publishing quota
    try:
        from .instagram_upload import call as ig_call, ig_user_id
        uid = ig_user_id()
        if uid:
            acct = ig_call("GET", uid, {"fields": "username,media_count,followers_count"})
            lim = ig_call("GET", f"{uid}/content_publishing_limit", {"fields": "quota_usage,config"}).get("data", [{}])[0]
            ok.append(f"Instagram @{acct.get('username')} works ({acct.get('media_count')} posts, "
                      f"{acct.get('followers_count')} followers; {lim.get('quota_usage', '?')}/100 posts used today)")
            qf = ROOT / "content" / "learn" / "reels_queue.json"
            if qf.exists():
                q = json.loads(qf.read_text())
                from zoneinfo import ZoneInfo
                et_now = dt.datetime.now(ZoneInfo("America/New_York")).strftime("%Y-%m-%d %H:%M")
                late = [i for i in q if not i.get("posted") and i["at"] < et_now]
                if len(late) > 2:
                    warn.append(f"{len(late)} Reels are overdue in reels_queue.json: run studio.instagram_upload --queue")
    except SystemExit as e:
        bad.append(f"Instagram connection FAILED: {str(e)[:160]} (token for graph.facebook.com in the environment's "
                   "network secrets; see content/archive/instagram-setup-2026-11-19.md)")

    # 2c. Uploads missing from the registry (Nov 24: two breaking-news runs posted the same story because the first
    # couldn't push uploads.json). Any public video of ours that the registry doesn't know is a blind spot.
    try:
        chan = json.loads((ROOT / "content/learn/channel.json").read_text())
        reg = json.loads((ROOT / "content/learn/uploads.json").read_text())
        tracker = (ROOT / "content/campaigns/tracker.md").read_text() if (ROOT / "content/campaigns/tracker.md").exists() else ""
        unknown = [v for v in chan.get("videos", []) if v["id"] not in reg and v["id"] not in tracker
                   and not any(k in v.get("title", "") for k in ("LACY", "Lacy", "KreekCraft", "Tomo"))
                   and v.get("published", "") >= "2026-11-21"]
        if unknown:
            warn.append(f"{len(unknown)} upload(s) not in content/learn/uploads.json (posted by a run that couldn't push?): "
                        + ", ".join(f"{v['id']} {v['title'][:40]!r}" for v in unknown[:4])
                        + ". Register them so the duplicate guard and flop review see them.")
    except (OSError, ValueError):
        pass

    # 3. Website
    for path in ("", "gear/", "guides/", "guides/gta-6-launch-live/", "sitemap.xml"):
        try:
            with urllib.request.urlopen(f"https://vicereplay.com/{path}", timeout=20) as r:
                if r.status != 200:
                    bad.append(f"vicereplay.com/{path} answered {r.status}")
        except Exception as e:  # noqa: BLE001 - report any failure
            bad.append(f"vicereplay.com/{path} is down ({type(e).__name__})")
    if not any("vicereplay.com" in b for b in bad):
        ok.append("Website is up")
    # 3a. Pre-launch wording left on the site ("comes out on November 19"...; owner Nov 24: "things are out of date")
    # Dec 23 (round 2 review, DH-7/TB-2): deal guides expiring within 7 days + dated windows (never raises); first
    # and outside the try below, so a broken live.json in freshness() can't skip them silently
    warn += site_soon_lines(ROOT)
    try:
        from .site_stale import freshness, scan
        for w in freshness(ROOT):
            warn.append("Website: " + w)
        stale = scan(ROOT.parent / "vicereplay-site")
        if stale:
            pages = sorted({p for p, _ in stale})
            warn.append(f"Website: {len(pages)} page(s) still use pre-launch wording ({', '.join(pages[:3])}): "
                        "fix in tools/site_guides.py or add a NOTICES note (python -m studio.site_stale lists them)")
    except FileNotFoundError as e:  # Dec 23 (round 2 review): say the wording check did not run, never a silent 0
        warn.append(f"Website: {e}: pre-launch wording check NOT run")
    except Exception:  # noqa: BLE001 - a missing site checkout must not break the health check
        pass
    # 3a2. Built-site audit (owner Nov 28 #7): broken links, canonical/hreflang/sitemap, affiliate tags + disclosure,
    # scripts, secrets, map pins (python -m studio.sitecheck lists everything; warnings stay in its own output)
    try:
        from .sitecheck import check_pins, check_site
        sc = check_site(ROOT.parent / "vicereplay-site")
        sc["problems"] += [w for w in check_pins() if "source" in w or "category" in w]
        if sc["problems"]:
            warn.append(f"Website check: {len(sc['problems'])} problem(s), e.g. {sc['problems'][0][:120]} "
                        "(python -m studio.sitecheck)")
        else:
            ok.append(f"Website check: {sc['pages']} pages, links/canonical/hreflang/sitemap/affiliate OK")
    except Exception:  # noqa: BLE001 - a missing site checkout must not break the health check
        pass
    # 3a3. Dec 23 (upgrade scan WEB-VLINK-2): the vicereplay.com links in descriptions booked in the next 72 h are
    # pages on the published site (four Spanish /v/<slug>-es/ links were 404s for days); a warning, never a block
    level, msg = ci_line()
    if level != "n/a":
        {"ok": ok, "warn": warn}[level].append(msg)
    level, msg = desc_links()
    (ok if level == "ok" else warn).append(msg)
    # 3a4. Dec 23: advisories for the hash-locked sets (requirements-lock.txt next to the backup publisher's keys,
    # config/audio-venv.lock); reads content/learn/dependency-advisories.json only, no network (studio.audiosec)
    try:
        from .audiosec import advisory_line
        level, msg = advisory_line()
    except Exception as e:  # noqa: BLE001 - the health check must not crash
        level, msg = "warn", f"Dependency advisories: check unavailable ({type(e).__name__})"
    (ok if level == "ok" else warn).append(msg)

    # 3b. Did today's 5 AM daily run save its work? (Nov 21: its push got a 403 and nobody noticed for hours)
    try:
        import subprocess
        from zoneinfo import ZoneInfo
        et = dt.datetime.now(ZoneInfo("America/New_York"))
        if et.hour >= 7:
            subprocess.run(["git", "fetch", "-q", "origin", "main"], cwd=ROOT, timeout=60, capture_output=True)
            since = et.replace(hour=0, minute=0, second=0, microsecond=0).isoformat()
            log = subprocess.run(["git", "log", "origin/main", f"--since={since}", "--grep=Daily run", "--format=%h"],
                                 cwd=ROOT, capture_output=True, text=True, timeout=60).stdout.strip()
            br = f"claude/daily-{et.date().isoformat()}"  # Phase 3: the helper run saves to its own branch
            on_gh = subprocess.run(["git", "ls-remote", "origin", f"refs/heads/{br}"], cwd=ROOT, capture_output=True,
                                   text=True, timeout=60).stdout.strip()
            merged = log or subprocess.run(["git", "log", "origin/main", f"--since={since}", f"--grep=Merge {br}",
                                            "--format=%h"], cwd=ROOT, capture_output=True, text=True,
                                           timeout=60).stdout.strip()
            if not merged and on_gh:
                # Dec 8: merges are titled "Merge daily run Dec 8" (no branch name, lower case), so the greps above
                # missed a merged run. The reliable test: the branch tip is already contained in origin/main.
                merged = _branch_in_main(on_gh.split()[0], br)
            if merged:
                ok.append("Today's daily run is saved on GitHub and merged")
            elif on_gh:
                warn.append(f"Today's daily run is on GitHub ({br}) but not merged yet: python -m studio.runsafe inbox, "
                            f"then python -m studio.runsafe merge {br}")
            else:
                warn.append(f"No daily run on GitHub today (no {br} branch): check the helper session's messages "
                            "(FAILED PUSH / BLOCKED preflight) and its .runsafe/state.json; its local commits are pushed "
                            "by python -m studio.runsafe recover on the next run")
    except Exception as e:  # noqa: BLE001 - a git problem must not stop the health check
        warn.append(f"Couldn't check today's daily run on GitHub ({type(e).__name__})")

    # 4. Disk
    free_gb = shutil.disk_usage(ROOT).free / 1e9
    (bad if free_gb < 2 else warn if free_gb < 5 else ok).append(f"Disk: {free_gb:.1f} GB free")

    lines = [f"# System health ({dt.datetime.now():%Y-%m-%d %H:%M} UTC, `python -m studio.doctor`)", ""]
    lines += [f"- 🔴 {b}" for b in bad] + [f"- 🟡 {w}" for w in warn] + [f"- 🟢 {o}" for o in ok]
    (LEARN / "health.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))
    raise SystemExit(1 if bad else 0)


def pinned_text(entry):
    """The approved pinned comment for an upload, from its episode file."""
    slug, item = entry.get("slug"), entry.get("item")
    f = ROOT / "episodes" / f"{slug}.json"
    if not slug or not f.exists():
        return ""
    ep = json.loads(f.read_text())
    if item in ("main", "short"):
        return ep.get("pinned_comment", "")
    sh = next((s for s in ep.get("shorts", []) if s.get("id") == item), {})
    return sh.get("pinned_comment", "")


if __name__ == "__main__":
    main()
