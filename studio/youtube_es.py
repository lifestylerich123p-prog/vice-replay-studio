"""Spanish channel: post the Spanish-voice versions of our Shorts to "Vice Replay en Español" (Nov 21, 2026).

    python -m studio.youtube_es whoami                                   # which channel YT_ES_REFRESH_TOKEN belongs to
    python -m studio.youtube_es brand                                    # Spanish description, keywords, banner
    python -m studio.youtube_es description ["why"]                      # only the description (site links), read back
    python -m studio.youtube_es trailer [VIDEO_ID ["why"]]               # trailer for non-subscribers (ours, public), read back
    python -m studio.youtube_es comment VIDEO_ID "texto"                 # pinned question, once the Short is public
    python -m studio.youtube_es recent [N]                               # newest N uploads (spot a by-hand post)
    python -m studio.youtube_es episodes/<slug>.json --approve short,news [--date YYYY-MM-DD] [--at "9:30 AM"]

studio.ship already renders `<name>-es.mp4` for every Short (Kokoro em_alex + text_es), and they were never posted.
Spanish GTA 6 Shorts are among the biggest in the market report (4-6M views each), so each Short gets a second chance
in a second feed at no extra production cost.

Setup (once, owner): create the channel in YouTube (Your channel -> Settings -> Add or manage channels -> Create a
channel), run tools/youtube_auth.py on the Mac and pick THAT channel on Google's screen, save the refresh token as
YT_ES_REFRESH_TOKEN in the environment settings, then run `whoami` and put the printed id in config/channel.json
("vice-replay-es" -> "channel_id"). Uploads refuse to run until the token's channel matches that id and is not the
English channel, so nothing Spanish can land on the main channel by mistake.

Same approval rule as the main channel: only items the owner approved in chat. Registry: content/learn/uploads-es.json
(kept apart so the main channel's stats, retention and dashboard stay clean).
"""
import argparse
import datetime as dt
import json
import sys
from pathlib import Path

from . import approvals, lanes, postguard
from .review_page import extra_time, times_for
from .youtube_upload import (ET, ROOT, SLOT_LEAD, add_to_playlist, clean_tags, comment, req, slot, srt_from_timings,
                             token, shorts_subtitles, token_for, upload, upload_caption, yt_safe)

import os

# YT_SPANISH_REFRESH_TOKEN wins when set (Nov 22: the settings page wouldn't take a second YT_ES_REFRESH_TOKEN line
# while the first one still held the English key from a wrong pick on Google's screen).
ENV = "YT_SPANISH_REFRESH_TOKEN" if os.environ.get("YT_SPANISH_REFRESH_TOKEN") else "YT_ES_REFRESH_TOKEN"
REGISTRY = ROOT / "content" / "learn" / "uploads-es.json"
PLAYLIST = "GTA 6 en Español"
TAGS_ES = ["GTA 6", "GTA 6 español", "GTA 6 en español", "noticias GTA 6", "GTA VI", "Grand Theft Auto VI", "Vice City"]
NOT_AFFILIATED = "Canal de fans: no afiliado a Rockstar Games ni a Take-Two Interactive."
EN_LINK = "🇺🇸 Vice Replay en inglés: https://www.youtube.com/@ViceReplayTV-q8s"
SITE_ES = "🌴 Guías de GTA 6 en español: https://vicereplay.com/es/"


# Nov 29 (owner: "AGGRESSIVE ORGANIC CUSTOMER ACQUISITION", ViceReplay.com links in the Spanish channel description
# authorized): leads with what the channel is now (map spots, secrets, guides; docs/ES-RECOVERY.md) and the free tools.
# Full https links (bare domains aren't reliably clickable) through counted /v/ paths (studio/sitelinks.CHANNEL_LINKS).
# No affiliate link here: YouTube isn't a listed Associates property (studio/affiliate.py).
# Dec 23 (OWNER-TODO #17 "actualiza el canal", decision approve-helpful-changes-dec23): says what the channel answers
# (dónde está / cómo se hace / secretos) and the real rhythm (2 Shorts a day on most days since Dec 9, not "cada
# semana"); the same 3 counted links (the conversion pilot's channel route), the English channel, the fan-channel line.
DESCRIPTION = (
    "GTA 6 en español, en respuestas cortas: dónde está cada cosa en el mapa de Leonida, cómo se hace (dinero, carros, "
    "ajustes de tu consola), secretos y easter eggs, y el Miami real detrás de Vice City. Cada dato se revisa en dos "
    "o más fuentes antes de publicar. Sin spoilers de la historia. 🌴\n\n"
    "🗺️ Mapa interactivo gratis de GTA 6: https://vicereplay.com/v/canal-es-mapa/\n"
    "✅ Lleva tu progreso (gratis, sin registrarte): https://vicereplay.com/v/canal-es-progreso/\n"
    "🌴 Todas las guías en español: https://vicereplay.com/v/canal-es-guias/\n\n"
    "Shorts nuevos casi todos los días: dónde está, cómo se hace y secretos de GTA 6. Suscríbete para no perderte el "
    "siguiente.\n\n"
    "🇺🇸 Vice Replay en inglés: @ViceReplayTV-q8s\n"
    "📩 Contacto: https://vicereplay.com/es/contacto/\n\n"
    "Canal de fans: no afiliado a Rockstar Games ni a Take-Two Interactive. Las imágenes oficiales pertenecen a sus "
    "dueños y las usamos con comentario propio.")
DESCRIPTION_MAX = 1000   # YouTube's limit for a channel description
# Never the channel trailer: held/private uploads (Dec 1: the tattoo Short y5GdfhrwDvM stays private, claims unsourced)
NOT_TRAILER = {"y5GdfhrwDvM"}
KEYWORDS = ['GTA 6', 'GTA VI', 'GTA 6 español', 'noticias GTA 6', 'GTA 6 en español', 'Grand Theft Auto VI', 'Vice City',
            'Leonida', 'Lucia', 'Jason', 'Rockstar Games', 'GTA 6 Shorts',
            # Nov 24 (owner: "target Miami's Latino community"): Vice City is Miami
            'GTA 6 Miami', 'Vice City Miami', 'GTA 6 Pequeña Habana', 'GTA 6 latino', 'GTA 6 Bad Bunny']
BANNER = ROOT / "assets" / "brand" / "youtube-banner-es-2560x1440.jpg"


def brand(tok, cid):
    """Description, keywords, language and banner for the Spanish channel (the profile picture is set by hand in
    Studio: the API can't change it)."""
    ch, _ = req("GET", "https://youtube.googleapis.com/youtube/v3/channels?part=brandingSettings&mine=true", tok)
    bs = ch["items"][0]["brandingSettings"]
    bs.setdefault("channel", {}).update(
        description=DESCRIPTION, defaultLanguage="es",
        keywords=" ".join(f'"{k}"' if " " in k else k for k in KEYWORDS))
    up, _ = req("POST", "https://www.googleapis.com/upload/youtube/v3/channelBanners/insert?uploadType=media", tok,
                BANNER.read_bytes(), ctype="image/jpeg")
    bs["image"] = {"bannerExternalUrl": up["url"]}
    r, _ = req("PUT", "https://youtube.googleapis.com/youtube/v3/channels?part=brandingSettings", tok,
               {"id": cid, "brandingSettings": {"channel": bs["channel"], "image": bs["image"]}})
    c = r["brandingSettings"]["channel"]
    print(f"Spanish channel branded: description {len(c.get('description', ''))} chars, keywords set, banner set.")


def set_description(tok, cid, why="youtube_es description"):
    """Only the channel description (keywords, banner and trailer untouched); reads it back. ~51 quota units."""
    if len(DESCRIPTION) > DESCRIPTION_MAX:
        sys.exit(f"refusing: the Spanish description is {len(DESCRIPTION)} characters (YouTube allows {DESCRIPTION_MAX})")
    ch, _ = req("GET", "https://youtube.googleapis.com/youtube/v3/channels?part=brandingSettings&mine=true", tok)
    bs = ch["items"][0]["brandingSettings"].setdefault("channel", {})
    before = bs.get("description")
    if before == DESCRIPTION:
        print("Spanish channel description already up to date: nothing sent.")
        return True
    bs["description"] = DESCRIPTION
    req("PUT", "https://youtube.googleapis.com/youtube/v3/channels?part=brandingSettings", tok,
        {"id": cid, "brandingSettings": {"channel": bs}})
    ok = _read_back(tok, "description", DESCRIPTION)
    print("Spanish channel description " + ("updated and read back: matches." if ok else "sent, but the read-back DIFFERS."))
    from .channel_en import log_branding
    log_branding("es", "description", before, DESCRIPTION, why + ("" if ok else " (sent; read-back DIFFERED)"))
    return ok


def _read_back(tok, key, want, waits=(0, 30, 60, 90)):
    """True once the channel's brandingSettings.channel[key] reads back as `want` (Nov 29: the first read right after an
    update can still show the old value)."""
    import time
    for wait in waits:
        time.sleep(wait)
        back, _ = req("GET", "https://youtube.googleapis.com/youtube/v3/channels?part=brandingSettings&mine=true", tok)
        if back["items"][0]["brandingSettings"].get("channel", {}).get(key) == want:
            return True
    return False


def trailer_problem(item, cid):
    """Why a video can't be the Spanish channel trailer (None = it can): it must be ours, public and not held."""
    if not item:
        return "not found"
    if item["id"] in NOT_TRAILER:
        return "held on purpose (never the trailer)"
    if item.get("snippet", {}).get("channelId") != cid:
        return "not a video of the Spanish channel"
    if item.get("status", {}).get("privacyStatus") != "public":
        return f"not public ({item.get('status', {}).get('privacyStatus')})"
    return None


def set_trailer(tok, cid, vid=None, why="youtube_es trailer"):
    """Channel trailer (what a visitor who isn't subscribed sees first). Default: the most-viewed public Spanish
    upload in the registry (~3 quota units to pick + 50 to set). Nov 24: the channel had none. Dec 23: the chosen video
    must be ours, public and not held; the change is read back and logged (channel-branding.json "history")."""
    if not vid:
        reg = json.loads(REGISTRY.read_text()) if REGISTRY.exists() else {}
        ids = [k for k, r in reg.items() if not r.get("hidden") and k not in NOT_TRAILER][-50:]
        v, _ = req("GET", "https://youtube.googleapis.com/youtube/v3/videos?part=snippet,status,statistics&id=" + ",".join(ids), tok)
        live = [it for it in v.get("items", []) if not trailer_problem(it, cid)]
        if not live:
            sys.exit("no public Spanish video yet: nothing to use as the trailer")
        vid = max(live, key=lambda it: int(it["statistics"].get("viewCount", 0)))["id"]
    v, _ = req("GET", f"https://youtube.googleapis.com/youtube/v3/videos?part=snippet,status&id={vid}", tok)
    problem = trailer_problem((v.get("items") or [None])[0], cid)
    if problem:
        print(f"Spanish channel trailer NOT changed: {vid} is {problem}.")
        return False
    ch, _ = req("GET", "https://youtube.googleapis.com/youtube/v3/channels?part=brandingSettings&mine=true", tok)
    bs = ch["items"][0]["brandingSettings"].setdefault("channel", {})
    before = bs.get("unsubscribedTrailer")
    if before == vid:
        print(f"Spanish channel trailer already {vid}: nothing sent.")
        return True
    bs["unsubscribedTrailer"] = vid
    req("PUT", "https://youtube.googleapis.com/youtube/v3/channels?part=brandingSettings", tok,
        {"id": cid, "brandingSettings": {"channel": bs}})
    ok = _read_back(tok, "unsubscribedTrailer", vid)
    print(f"Spanish channel trailer {'set and read back' if ok else 'sent, but the read-back DIFFERS'}: "
          f"https://www.youtube.com/watch?v={vid} (was {before})")
    from .channel_en import log_branding
    log_branding("es", "trailer", before, vid, why + ("" if ok else " (sent; read-back DIFFERED)"))
    return ok


def config():
    return json.loads((ROOT / "config" / "channel.json").read_text())["channels"]


def whoami(tok):
    r, _ = req("GET", "https://youtube.googleapis.com/youtube/v3/channels?part=snippet&mine=true", tok)
    it = (r.get("items") or [{}])[0]
    return it.get("id"), it.get("snippet", {}).get("title")


def recent_uploads(tok, n=15):
    """[(video id, added at UTC, title)] newest first: also shows Shorts the owner posted by hand (~2 units)."""
    ch, _ = req("GET", "https://youtube.googleapis.com/youtube/v3/channels?part=contentDetails&mine=true", tok)
    up = ch["items"][0]["contentDetails"]["relatedPlaylists"]["uploads"]
    r, _ = req("GET", "https://youtube.googleapis.com/youtube/v3/playlistItems?part=snippet"
                      f"&maxResults={max(1, min(n, 50))}&playlistId={up}", tok)
    return [(it["snippet"]["resourceId"]["videoId"], it["snippet"].get("publishedAt", "")[:16],
             it["snippet"]["title"]) for it in r.get("items", [])]


def check_channel(tok):
    """Refuse unless the Spanish token belongs to the registered Spanish channel (never the English one)."""
    cid, title = whoami(tok)
    cfg = config()
    want = cfg.get("vice-replay-es", {}).get("channel_id")
    if cid == cfg["vice-replay"]["channel_id"]:
        sys.exit(f"{ENV} belongs to the ENGLISH channel ({title}). Reconnect and pick the Spanish channel on Google's screen.")
    if not want:
        sys.exit(f"{ENV} belongs to '{title}' ({cid}). If that's the Spanish channel, put {cid} in config/channel.json "
                 f"(vice-replay-es -> channel_id), then run this again.")
    if cid != want:
        sys.exit(f"{ENV} belongs to '{title}' ({cid}), not the registered Spanish channel ({want}).")
    return cid


def final_description(ep, es):
    """The exact description this uploader sends for one Spanish Short (Dec 23, upgrade review: studio.desclinks checks
    these links; the rendered -es.txt is the TikTok/Instagram caption, not what YouTube gets). Dec 23 (upgrade scan
    round 2 GH-4): the youtube-es gate scans this text too and binds it to the approval (approvals.require)."""
    # Nov 26 (owner: connect Spanish videos with vicereplay.com): map Shorts point to the Spanish interactive map
    if ep.get("lane"):  # Dec 24 (decision brand-lanes-dec24): no GTA 6 lines on a video that isn't about it
        return yt_safe((es.get("description") or "").strip() + f"\n\n{lanes.subscribe_line('es')}\n"
                       f"🌴 Guías en español: https://vicereplay.com/es/\n{EN_LINK}\n\n{lanes.fan_line(ep, 'es')}")
    has_map = any((x.get("chart_es") or x.get("chart") or {}).get("type") == "map" for x in ep.get("short") or [])
    site = ("📍 Mapa interactivo de GTA 6 (todos los lugares): https://vicereplay.com/es/guias/mapa-gta-6/\n"
            if has_map else "") + SITE_ES
    return yt_safe((es.get("description") or "").strip() + f"\n\n{site}\n{EN_LINK}\n\n{NOT_AFFILIATED}")


def jobs(ep, approved):
    """[(key, video name, es meta, pinned comment)] for the approved Shorts that have a Spanish title."""
    shorts = ([{"id": "", "es": ep.get("short_es"), "pinned_comment_es": ep.get("short_pinned_comment_es")
                or ep.get("pinned_comment_es")}] if ep.get("short") else []) + ep.get("shorts", [])
    out = []
    for sh in shorts:
        key = sh.get("id") or "short"
        if "all" not in approved and key not in approved:
            continue
        if sh.get("replaced_by"):
            print(f"skip {key}: replaced by {sh['replaced_by']}")
            continue
        es = sh.get("es") or {}
        if not es.get("title"):
            print(f"skip {key}: no Spanish title in the episode (`short_es` / `es`)")
            continue
        name = f"{ep['slug']}-short" + (f"-{sh['id']}" if sh.get("id") else "") + "-es"
        out.append((key, name, es, sh.get("pinned_comment_es")))
    return out


def spanish_waits(ep_path):
    """True when the winners-only rule holds this episode's Spanish version back (Spanish-only Shorts and English
    Shorts already marked winners in content/learn/approved_queue.json go ahead)."""
    from . import spend
    if not spend.winners_rule():
        return False
    import json as _json
    from pathlib import Path as _P
    slug = _P(ep_path).stem
    try:
        items = [i for i in _json.loads(spend.QUEUE.read_text())["items"] if i.get("slug") == slug]
    except (OSError, ValueError, KeyError):
        items = []
    return not items or all(spend.es_waits(i) for i in items)


def record_found(slug, key, vid, title):
    """Reconcile a FAILED/UPLOADING Spanish gate record with the video found on the channel; when the record now holds
    that id, uploads-es.json gets it too. Returns the record."""
    before = (approvals._load().get(approvals.key_of(slug, key, "youtube-es")) or {}).get("state")
    rec = approvals.reconcile(slug, key, "youtube-es", found_id=vid)
    if before in ("FAILED", "UPLOADING") and vid and (rec or {}).get("video_id") == vid and \
            (rec or {}).get("state") == "SCHEDULED":
        reg = json.loads(REGISTRY.read_text()) if REGISTRY.exists() else {}
        if vid not in reg:
            from .safety import write_json
            reg[vid] = {"slug": slug, "item": key, "title": title,
                        "uploaded": dt.datetime.now(dt.timezone.utc).isoformat()[:19], "reconciled": True}
            write_json(REGISTRY, reg, trailing_newline=False)
    return rec


def reconcile_item(ep, key, tok=None, live=None):
    """Dec 22 (audit PC-2): `python -m studio.approvals reconcile ... --platform youtube-es`. A FAILED or UPLOADING
    Spanish gate record asks the Spanish channel (registry + the channel's upload list) and records the answer. Never
    uploads. Returns one report line."""
    slug = ep["slug"]
    rec = approvals._load().get(approvals.key_of(slug, key, "youtube-es")) or {}
    if rec.get("state") not in ("FAILED", "UPLOADING"):
        return f"{slug} ({key}) youtube-es is {rec.get('state')}: nothing to reconcile"
    if tok is None:
        es_id = config().get("vice-replay-es", {}).get("channel_id")
        tok = token_for(es_id, ENV) if es_id else token(ENV)
        check_channel(tok)
    reg = json.loads(REGISTRY.read_text()) if REGISTRY.exists() else {}
    vid = next((v for v, r in reg.items() if (r.get("slug"), r.get("item")) == (slug, key)), None)
    title = rec.get("title") or next((yt_safe(es["title"]) for k, _, es, _ in jobs(ep, {key}) if k == key), "")
    if not vid and title:
        live = live if live is not None else postguard.channel_titles(tok, req)
        vid = live.get(postguard.norm(title))
    rec = record_found(slug, key, vid, title) if vid else approvals.reconcile(slug, key, "youtube-es")
    if vid:
        return f"{slug} ({key}) youtube-es: already on the Spanish channel ({vid}): recorded as {rec.get('state')}"
    return (f"{slug} ({key}) youtube-es: not on the Spanish channel: {rec.get('state')}" +
            (" (the last attempt is under 30 min old: it may still be running and the channel's lists can lag; "
             "ask again later)" if rec.get("state") in ("FAILED", "UPLOADING") else ""))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("episode", help="episodes/<slug>.json, 'whoami', 'brand', 'description', 'trailer', 'comment' or 'recent'")
    ap.add_argument("rest", nargs="*", help="for comment: VIDEO_ID TEXT")
    ap.add_argument("--approve", default="", help="short, news, ... or all (owner approval in chat only)")
    ap.add_argument("--date", help="posting date YYYY-MM-DD (default today, ET)")
    ap.add_argument("--at", help='posting time for every item, e.g. "9:30 AM" (ET)')
    ap.add_argument("--force-es", action="store_true", help="post even if the winners-only rule says wait (owner asks)")
    a = ap.parse_args()
    if a.approve and a.episode.endswith(".json") and not a.force_es and spanish_waits(a.episode):
        print(f"SPANISH WAITS: {a.episode}: winners-only rule (owner Nov 23, config/channel.json spanish_winners_only). "
              "studio.spend books the Spanish version only if the English Short does well in its first 24 h. "
              "Nothing uploaded (add --force-es only if the owner asks for this one).")
        return
    if a.episode == "whoami":  # what the preferred setting holds, exactly
        cid, title = whoami(token(ENV))
        print(f"{ENV} belongs to: {title} ({cid})")
        return
    es_id = config().get("vice-replay-es", {}).get("channel_id")
    tok = token_for(es_id, ENV) if es_id else token(ENV)
    if a.episode == "whoami":
        cid, title = whoami(tok)
        print(f"{ENV} belongs to: {title} ({cid})")
        return
    cid = check_channel(tok)
    if a.episode == "recent":  # Nov 24: the owner may post a Short by hand; the upload runs check this before posting
        for vid, when, title in recent_uploads(tok, int(a.rest[0]) if a.rest else 15):
            print(f"{vid}  {when}Z  {title}")
        return
    if a.episode == "brand":
        brand(tok, cid)
        return
    if a.episode == "description":  # Nov 29: only the description (site links), nothing else on the channel page
        sys.exit(0 if set_description(tok, cid, *(["youtube_es description: " + a.rest[0]] if a.rest else [])) else 1)
    if a.episode == "trailer":  # python -m studio.youtube_es trailer [VIDEO_ID ["why"]]: the trailer for new visitors
        sys.exit(0 if set_trailer(tok, cid, a.rest[0] if a.rest else None,
                                  *(["youtube_es trailer: " + a.rest[1]] if len(a.rest) > 1 else [])) else 1)
    if a.episode == "comment":  # python -m studio.youtube_es comment VIDEO_ID "texto" (as the Spanish channel)
        vid, text = a.rest[0], a.rest[1]
        v, _ = req("GET", f"https://youtube.googleapis.com/youtube/v3/videos?part=status,snippet&id={vid}", tok)
        it = (v.get("items") or [{}])[0]
        if it.get("snippet", {}).get("channelId") != cid:
            sys.exit(f"{vid} is not a video of the Spanish channel: no comment posted.")
        if it.get("status", {}).get("privacyStatus") != "public":
            sys.exit(f"{vid} isn't public yet: post the comment after it goes live.")
        comment(tok, vid, text)
        print(f"commented on {vid} (Spanish channel)")
        return
    ep = json.loads(Path(a.episode).read_text())
    slug, out = ep["slug"], ROOT / "output" / ep["slug"]
    day = dt.date.fromisoformat(a.date) if a.date else dt.datetime.now(ET).date()
    _main_t, short_t, news_t = times_for(day)
    approved = {x.strip() for x in a.approve.split(",") if x.strip()}
    done_file = out / "uploaded-es.json"
    done = json.loads(done_file.read_text()) if done_file.exists() else {}
    reg = json.loads(REGISTRY.read_text()) if REGISTRY.exists() else {}
    live = postguard.channel_titles(tok, req)
    for k, (key, name, es, pin) in enumerate(jobs(ep, approved)):
        video = out / f"{name}.mp4"
        if not video.exists():
            print(f"skip {key}: {video.name} not rendered (python -m studio.make_video {a.episode} --short --es)")
            continue
        title = yt_safe(es["title"])
        seen = next((v for v, r in reg.items() if r.get("slug") == slug and r.get("item") == key), None)
        if key in done or seen:
            print(f"skip {key}: already on the Spanish channel")
            seen = seen or (done.get(key) or {}).get("id")
            if seen:  # Dec 22 (audit PC-2): a failed record learns the real id; without one it stays held
                record_found(slug, key, seen, title)
            continue
        if postguard.norm(title) in live:
            print(f"skip {key}: the Spanish channel already has '{title}'")
            record_found(slug, key, live[postguard.norm(title)], title)  # Dec 22 (audit PC-2): its real id
            continue
        when = a.at or (short_t if key == "short" else news_t if key == "news" else extra_time(day))
        publish_at = slot(day, when)
        desc = final_description(ep, es)
        # the topic's own Spanish tags first (es.tags / tags_es), then the channel basics (Nov 22: every Spanish
        # upload had the same 6 generic tags)
        tags = clean_tags(es.get("tags") or ep.get("tags_es"),
                          base=lanes.base_tags(ep, "es") if ep.get("lane") else TAGS_ES)
        # Owner Nov 26: Vice Replay en Español publishes on its own, ONLY through the publishing gate (studio/approvals.py)
        approvals.reconcile(slug, key, "youtube-es")
        try:
            # Dec 23 (upgrade scan round 2 GH-4): the description sent must be the one the gate checked
            approvals.require(slug, key, "youtube-es", title=title, video=video, publish=(day.isoformat(), when),
                              description=desc)
        except approvals.Blocked as e:
            print(f"BLOCKED {key} (es): {e}")
            continue
        if publish_at is None:  # Dec 22 (audit, publish chain): this channel has no --now; never public before its slot
            print(f"HOLD {key} (es): the {day} {when} ET slot is less than {int(SLOT_LEAD.total_seconds() // 60)} min "
                  f"away: too close to schedule, and it is never published early; nothing uploaded (book a later slot)")
            continue
        print(f"uploading {key} (es): {title} -> {'now' if not publish_at else when + ' ET'}")
        approvals.set_state(slug, key, "youtube-es", "UPLOADING", "upload started")
        try:
            v = upload(tok, video, title, desc, tags, publish_at, lang="es", notify=not ep.get("lane"))
        except BaseException as e:
            approvals.set_state(slug, key, "youtube-es", "FAILED", f"upload error: {str(e)[:160]}")
            approvals.upload_result(False, f"{slug} {key}: {str(e)[:100]}", "youtube-es")
            raise
        vid = v["id"]
        approvals.set_state(slug, key, "youtube-es", "SCHEDULED" if publish_at else "PUBLISHED",
                            f"uploaded, scheduled {day} {when} ET" if publish_at else "uploaded, public now", video_id=vid)
        approvals.upload_result(True, platform="youtube-es")
        done[key] = {"id": vid, "url": f"https://www.youtube.com/watch?v={vid}", "title": title,
                     "scheduled_et": when if publish_at else "published now"}
        done_file.write_text(json.dumps(done, indent=2, ensure_ascii=False))
        reg[vid] = {"slug": slug, "item": key, "title": title, "uploaded": dt.datetime.now(dt.timezone.utc).isoformat()[:19]}
        try:  # Phase 4: which voice spoke it, so retention can be compared by voice (studio.xplat, docs/EXPERIMENTS.md A2)
            from . import renderdeps
            reg[vid]["voice"] = json.loads(renderdeps.manifest_path(video).read_text()).get("voice")
        except (OSError, ValueError, NameError):
            pass
        from .safety import write_json  # Dec 1: atomic
        write_json(REGISTRY, reg, trailing_newline=False)
        srt = srt_from_timings(out / f"{name}.timings.json", "text")
        for step, fn in (("subtitles", lambda: srt and shorts_subtitles() and upload_caption(tok, vid, srt, lang="es",
                                                                                         name="Español")),
                         ("playlist", lambda: add_to_playlist(tok, vid, lanes.playlist(ep, "es") if ep.get("lane") else PLAYLIST)),
                         ("comment", lambda: pin and not publish_at and comment(tok, vid, pin))):
            try:
                fn()
                done[key][step] = "ok"
            except SystemExit as e:
                done[key][step] = f"failed: {e}"
        if pin and publish_at:
            done[key]["comment"] = f"pending: post after {when} ET: python -m studio.comments post {vid} --slug {slug} --lang es"
        done_file.write_text(json.dumps(done, indent=2, ensure_ascii=False))
    print(json.dumps(done, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
