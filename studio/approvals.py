"""The publishing gate (owner, Nov 26, 2026, "Autonomous publishing authorization update": a finished video publishes
automatically at its slot ONLY when every mandatory check passes; anything uncertain is held, never published).

    RESEARCHED -> VERIFIED -> PRODUCED -> RENDERED -> QA_PASSED -> AUTO_APPROVED -> SCHEDULED -> PUBLISHED
    any critical problem -> BLOCKED (must be fixed) or NEEDS_REVIEW (a person/next run must decide); FAILED = an upload
    error (the platform is asked before any retry, so nothing is ever posted twice).

evaluate() runs the owner's 10 conditions for one video, platform and slot:
  1 facts: 2+ sources in the episode and a fact re-check stamped within 2 days of the slot (`factcheck` command)
  2-5 spoilers/safety/copyright, visual/technical defects, narration vs captions, audio: `studio.vice publish`
      (rights registry, fact flags, QC: black/frozen frames, loudness, captions vs speech, hooks) + 1080x1920, audio
      stream, 8-60 s
  6 title + description final (rendered .txt = episode title, mentions "GTA 6", <= 100 chars, description present)
  7 no duplicate (registry on every branch is checked again by the uploader; here: slug/item and title not posted)
  8 real value: a map/location card, a how-to/tutorial, or an episode marked "experiment" (14-day plan: 70% location
    guides, 20% map tutorials, 10% experiments); generic tier/versus/headline Shorts go to NEEDS_REVIEW
  9 the test suite passed on the current code (`tests` command; cached by a hash of the code)
 10 limits: auto-publishing switched on (config/channel.json `auto_publish`), the slot in the future, at most
    `max_per_day` auto-published Shorts that day, only at the plan's slot times (`slots`: EN 8:00 AM / 6:00 PM,
    ES 12:30 PM / 7:00 PM), YouTube only: English (`auto_publish`) and Vice Replay en Español (`auto_publish_es`, its
    own switch, Spanish render + title); TikTok and Instagram keep their own arrangements. Owner Dec 23 (decision
    howto-daily-dec23): each channel also has its daily How-To slot (`howto_slots`, times only in config): only a
    How-To (episode "category" "how-to") may take it, at most `howto` per_day a day, counted apart from the routine
    cap; a How-To at a routine slot counts as routine. Long videos never take a How-To slot (studio/longform.py)
The approval is bound to a fingerprint of the content (spec_hash): change the script, cards, pins, sources,
description, pinned comment, series number or a voice file and it must be evaluated again before it can post.
Two upload failures in a row switch auto-publishing off and tell the owner (directive section 7).

    python -m studio.approvals evaluate episodes/<slug>.json --at "2026-11-28 8:00 AM"
        # Dec 23: at a Short slot under 45 days ahead that the item doesn't hold in approved_queue.json it is a dry run
        # (nothing written, exit 1): book it first, or evaluate an unbooked reserve at `studio.reserve parking`
    python -m studio.approvals factcheck episodes/<slug>.json --note "re-checked: GTABase + Game8 still agree"
    python -m studio.approvals tests            # run the suite now and record the result
    python -m studio.approvals status           # every video's state
    python -m studio.approvals verify           # SCHEDULED videos whose slot passed: public on YouTube? -> PUBLISHED
    python -m studio.approvals reconcile episodes/<slug>.json --platform youtube-en   # FAILED/UPLOADING: ask YouTube
    python -m studio.approvals pause "why" | resume
"""
import argparse
import contextlib
import datetime as dt
import fcntl
import hashlib
import json
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path
from zoneinfo import ZoneInfo
from . import renderdeps

ROOT = Path(__file__).resolve().parent.parent
STORE = ROOT / "content" / "learn" / "approvals.json"
TESTS = ROOT / "content" / "learn" / "tests_status.json"
FACTS = ROOT / "content" / "learn" / "factchecks.json"  # {slug: {"date", "note"}}: kept outside the episode so a
# re-check doesn't make the rendered video look older than its episode
CONFIG = ROOT / "config" / "channel.json"
# Dec 23 (upgrade scan round 2 GH-1, GH-6): the bookings the evaluate command and verify read (tests point it elsewhere)
QUEUE = ROOT / "content" / "learn" / "approved_queue.json"
ET = ZoneInfo("America/New_York")
PLATFORMS = ("youtube-en", "youtube-es", "instagram")
ALLOWED = {
    "RESEARCHED": {"VERIFIED", "BLOCKED", "NEEDS_REVIEW"},
    "VERIFIED": {"PRODUCED", "RENDERED", "BLOCKED", "NEEDS_REVIEW"},
    "PRODUCED": {"RENDERED", "BLOCKED", "NEEDS_REVIEW"},
    "RENDERED": {"QA_PASSED", "BLOCKED", "NEEDS_REVIEW"},
    "QA_PASSED": {"AUTO_APPROVED", "BLOCKED", "NEEDS_REVIEW"},
    "AUTO_APPROVED": {"UPLOADING", "RENDERED", "BLOCKED", "NEEDS_REVIEW"},
    "UPLOADING": {"SCHEDULED", "PUBLISHED", "FAILED"},
    "SCHEDULED": {"PUBLISHED", "BLOCKED"},
    "PUBLISHED": set(),
    "BLOCKED": {"RENDERED"},
    "NEEDS_REVIEW": {"RENDERED"},
    "FAILED": {"AUTO_APPROVED", "SCHEDULED", "PUBLISHED", "RENDERED"},  # via reconcile(): the platform is asked first
}
DONE = {"UPLOADING", "SCHEDULED", "PUBLISHED"}
# Dec 22 (audit PC-7): an approval to post right away ("--at now") is good for this long only (facts, tests and the
# day's cap were judged at that moment); after it the video must be evaluated again
NOW_WINDOW = dt.timedelta(minutes=30)
# Dec 22 (audit PC-2): an UPLOADING record older than this, with nothing on the platform, was an interrupted run (an
# upload is two requests of at most 10 minutes each), never one still in progress
UPLOAD_LEASE = dt.timedelta(minutes=30)
_VIDEO_ID = re.compile(r"[A-Za-z0-9_-]{11}")   # Dec 22 (audit PC-3): what YouTube ids look like (verify reads only these)
_SAFE_ID = re.compile(r"[A-Za-z0-9_-]+")       # never a description ("on the channel (same title)") in video_id
# fields that don't change the video or its package (internal notes, unused title options, rule texts, stamps)
IGNORED = {"series", "facts_note", "title_rule", "comment_rule", "short_title_options", "title_options",
           "voice_es_note", "style", "moved", "moved_8am", "facts_checked", "facts_checked_note"}


class Blocked(Exception):
    """This video must not be uploaded now; the message says why."""


# ---------- storage, config, state machine ----------

def _load(path=None):
    path = path or STORE  # looked up at call time (tests point STORE elsewhere)
    try:
        return json.loads(path.read_text())
    except (OSError, ValueError):
        return {}


def _load_store():
    """The gate records. Dec 27 (F4): a damaged approvals.json (conflict markers) read as empty opened the daily cap,
    and the next save replaced every record with one. Only a missing file is empty; anything else stops here."""
    try:
        d = json.loads(STORE.read_text())
    except FileNotFoundError:
        return {}
    except (OSError, ValueError):
        d = None
    if not isinstance(d, dict):
        raise Blocked(f"{STORE.name} is unreadable: restore it from git (nothing was changed)")
    return d


@contextlib.contextmanager
def _store_lock():
    """One load-change-save of the gate records at a time on this machine, like quota._one_writer (Dec 27, F8). Never
    held during a network call, and never taken twice in one call chain (flock would wait for itself)."""
    name = hashlib.sha256(str(STORE.resolve()).encode()).hexdigest()[:12]
    with open(Path(tempfile.gettempdir()) / f"vice-replay-approvals-{name}.lock", "a") as f:
        fcntl.flock(f, fcntl.LOCK_EX)
        try:
            yield
        finally:
            fcntl.flock(f, fcntl.LOCK_UN)


def _save(d, path=None):
    path = path or STORE
    from .safety import write_json  # Dec 1: atomic (a crash mid-write can't corrupt the gate's state)
    write_json(path, d)


def _config_all():
    """The whole config/channel.json (read at call time: tests point CONFIG elsewhere); {} when unreadable."""
    try:
        c = json.loads(CONFIG.read_text())
    except (OSError, ValueError):
        return {}
    return c if isinstance(c, dict) else {}


def auto_cfg(platform="youtube-en"):
    """auto_publish (English) / auto_publish_es (Vice Replay en Español, owner Nov 26: its own autonomous channel).
    Owner Dec 23 (decision howto-daily-dec23): `slots` = the routine slots + the daily How-To slot(s) (config
    `howto_slots`, studio/howto.py; [] while the How-To block is off), no duplicates; `routine_slots` / `howto_slots`
    keep them apart. `max_per_day` stays the ROUTINE cap; `howto_per_day` caps the How-To slot (0 without one). A time
    configured as both stays routine (any qualifying Short may take it). Owner Dec 24 (decision brand-lanes-dec24): +
    `lane_slots`, the daily time of the videos without GTA 6 (studio/lanes.py), with its own cap `lane_per_day`."""
    from . import howto, lanes, trial
    key = "auto_publish_es" if platform == "youtube-es" else "auto_publish"
    full = _config_all()
    c = full.get(key) or {}
    default = ["12:30 PM", "7:00 PM"] if platform == "youtube-es" else ["8:00 AM", "6:00 PM"]
    routine = list(dict.fromkeys(str(t) for t in (c.get("slots") or default)))
    hs = list(dict.fromkeys(t for t in howto.howto_slots("es" if platform == "youtube-es" else "en", full)
                            if t not in routine))
    ls = [t for t in lanes.lane_slots("es" if platform == "youtube-es" else "en", full) if t not in routine + hs]
    # Dec 29 (decision test-week-dec29): the test week's extra times, gone by themselves after its last day
    ts = [t for t in trial.slots("es" if platform == "youtube-es" else "en", full) if t not in routine + hs + ls]
    return {"on": bool(c.get("on")), "max_per_day": int(c.get("max_per_day", 2)), "paused_reason": c.get("paused_reason"),
            "failures": int(c.get("consecutive_failures", 0)), "slots": routine + hs + ls + ts, "routine_slots": routine,
            "howto_slots": hs, "howto_per_day": howto.settings(full)["per_day"] if hs else 0,
            "lane_slots": ls, "lane_per_day": lanes.cfg(full)["max_per_day"] if ls else 0,
            "trial_slots": ts, "trial_per_day": trial.cfg(full)["per_day"] if ts else 0,
            "slot_test": c.get("slot_test") or {}}


def time_on(day, t, test):
    """The plan time a routine slot has on `day` (ISO date) while the config holds a posting-time test
    (auto_publish.slot_test): after the test's last day its `new` time is the `old` one again. Jan 1: the 5:13 AM helper
    booked "empty" 10:00 AM slots on Jan 28 and 29 whose 6:00 PM slots were already taken. Counting only; the gate reads
    the config's times."""
    test = test or {}
    return test["old"] if test.get("old") and t == test.get("new") and str(day) > str(test.get("to")) else t


def owner_extra(slug, item, platform, day, config=None, decisions_doc=None):
    """Dec 28 (owner: "Let try to post a how the app works video today"): one named Short the owner asked for in the main
    chat may be posted right away on that one day although the day's two routine places are taken. Returns the entry of
    config/channel.json `owner_extras` or None. It lifts the daily cap and nothing else: every fact, rights, QA,
    duplicate, test and title check still decides, and the slot rules are untouched ("now" only, see checks()). An entry
    counts only with the exact slug, item, platform and date, the owner's words, and a decision that exists."""
    config = _config_all() if config is None else config
    for x in config.get("owner_extras") or []:
        if (x.get("slug"), x.get("item"), x.get("platform"), x.get("date")) != (slug, item, platform, day):
            continue
        if not (x.get("owner_words") or "").strip():
            continue
        from . import decisions
        d = decisions_doc if decisions_doc is not None else decisions.load()
        if any(r.get("id") == x.get("decision") for r in d.get("decisions") or []):
            return x
    return None


def slot_kind(time_s, cfg):
    """'howto' when `time_s` ("12:00 PM") is one of the channel's How-To slots in `cfg` (auto_cfg), 'lane' at the daily
    slot of the videos without GTA 6 (Dec 24), else 'routine'."""
    from . import howto
    t = howto.norm_time(time_s) or str(time_s)
    return "howto" if t in (cfg.get("howto_slots") or []) else "lane" if t in (cfg.get("lane_slots") or []) else (
        "trial" if t in (cfg.get("trial_slots") or []) else "routine")


HOWTO_ONLY = "is the How-To slot"  # the gate's wording; studio.fallback / calcheck / schedule / reserve match on it


def howto_slot_problem(ep, platform, time_s, cfg=None, config=None):
    """Owner Dec 23 (decision howto-daily-dec23): the reason a Short may NOT take the slot `time_s` because it is the
    channel's How-To slot and the episode is not a How-To (its "category" is not the configured How-To category);
    "" when the slot is not a How-To slot or the episode is a How-To. A How-To at a routine slot is fine (routine)."""
    from . import howto
    cfg = cfg if cfg is not None else auto_cfg(platform)
    if slot_kind(time_s, cfg) != "howto" or howto.is_howto(ep, config if config is not None else _config_all()):
        return ""
    lang = "Spanish" if platform == "youtube-es" else "English"
    return (f"{time_s} {HOWTO_ONLY} ({lang} channel): only a How-To Short (episode \"category\": \"how-to\") may take "
            f"it; book a routine slot ({' / '.join(cfg.get('routine_slots') or [])}) or a How-To")


def _rec_kind(rec, cfg):
    """The cap a gate record counts toward: the slot kind stored at its evaluation, else its slot's kind now ("now"
    approvals have no slot: routine)."""
    if rec.get("slot_kind") in ("howto", "routine", "lane", "trial"):
        return rec["slot_kind"]
    p = rec.get("publish")
    return slot_kind(p[1], cfg) if isinstance(p, (list, tuple)) and len(p) == 2 else "routine"


def cfg_line(cfg):
    """'max 2/day + 1 How-To at 12:00 PM' (status / brief wording)."""
    hs = cfg.get("howto_slots") or []
    return f"max {cfg.get('max_per_day', 2)}/day" + (
        f" + {cfg.get('howto_per_day', 1)} How-To at {' / '.join(hs)}" if hs else "") + (
        f" + {cfg.get('lane_per_day', 1)} without GTA 6 at {' / '.join(cfg['lane_slots'])}" if cfg.get("lane_slots") else "") + (
        f" + {cfg.get('trial_per_day', 0)} test Shorts at {' / '.join(cfg['trial_slots'])}" if cfg.get("trial_slots") else "")


def _set_cfg(platform="youtube-en", **kw):
    raw = CONFIG.read_text()
    cfg = json.loads(raw)
    cfg.setdefault("auto_publish_es" if platform == "youtube-es" else "auto_publish", {}).update(kw)
    indent = 2 if raw.startswith('{\n  "') else (1 if raw.startswith('{\n "') else None)
    CONFIG.write_text(json.dumps(cfg, ensure_ascii=False, indent=indent) + "\n")


def key_of(slug, item, platform):
    return f"{slug}:{item}:{platform}"


def transition(rec, new, note=""):
    old = rec.get("state") or "PRODUCED"
    if new not in ALLOWED.get(old, set()):
        raise Blocked(f"invalid state change {old} -> {new}")
    rec["state"] = new
    rec.setdefault("history", []).append([dt.datetime.now(ET).strftime("%Y-%m-%d %H:%M ET"), old, new, note[:200]])
    del rec["history"][:-30]
    return rec


@_store_lock()
def set_state(slug, item, platform, new, note="", **info):
    d = _load_store()
    rec = d.setdefault(key_of(slug, item, platform), {"slug": slug, "item": item, "platform": platform,
                                                       "state": "PRODUCED"})
    transition(rec, new, note)
    rec.update(info)
    _save(d)
    return rec


# ---------- fingerprints ----------

def _file_hash(p):
    p = Path(p) if Path(p).is_absolute() else ROOT / p
    return hashlib.sha256(p.read_bytes()).hexdigest() if p.exists() else None


def item_spec(ep, item):
    """The parts of an episode that make up one video item and its package."""
    if item == "short":
        return {k: v for k, v in ep.items() if k not in IGNORED and k not in ("shorts", "segments", "title",
                                                                              "description", "es", "thumbnail")}
    if item == "main":
        return {k: v for k, v in ep.items() if k not in IGNORED and k not in ("short", "shorts", "short_title",
                                                                              "short_description", "short_es")}
    sh = next((s for s in ep.get("shorts", []) if s.get("id") == item), None)
    if sh is None:
        raise KeyError(f"no item {item!r} in {ep.get('slug')}")
    return {"item": {k: v for k, v in sh.items() if k not in IGNORED}, "sources": ep.get("sources"),
            "tags": ep.get("tags")}


EN_PACKAGE = ("short_title", "short_description", "tags", "hashtags", "pinned_comment", "related_video")
ES_PACKAGE = ("short_es", "short_pinned_comment_es", "pinned_comment_es")


def spec_hash(ep, item, platform=None):
    """Fingerprint of what one channel would post. With a YouTube platform and the main Short it covers only what that
    language uses (Phase 3 #10): that render's inputs (studio/renderdeps.py), its title/description/tags/pinned comment,
    and the shared facts (sources, claim status). An English-only wording fix leaves the Spanish approval valid; a
    shared change (cards, pictures, sources, spot number) invalidates both."""
    if platform in ("youtube-en", "youtube-es") and item == "short":
        lang = "es" if platform == "youtube-es" else "en"
        spec = {"video": renderdeps.video_inputs(ep, item, lang),
                "package": {k: ep.get(k) for k in (ES_PACKAGE if lang == "es" else EN_PACKAGE)},
                "facts": {k: ep.get(k) for k in ("sources", "claim_status", "claims")}}
        return hashlib.sha256(json.dumps(spec, sort_keys=True, ensure_ascii=False).encode()).hexdigest()
    spec = item_spec(ep, item)
    audio = sorted(set(re.findall(r'"audio(?:_es)?": "([^"]+)"', json.dumps(spec))))
    blob = json.dumps({"spec": spec, "audio": {a: _file_hash(a) for a in audio}}, sort_keys=True, ensure_ascii=False)
    return hashlib.sha256(blob.encode()).hexdigest()


def sent_description_sha256(desc, lang="es"):
    """Dec 23 (upgrade scan round 2 GH-4): fingerprint of the description YouTube really gets for `desc` (what
    studio.youtube_upload.upload sends: the subscribe line after the first paragraph, YouTube-safe characters, the first
    4,900 characters). evaluate() stores it for the Spanish channel; require(description=...) compares it."""
    from .youtube_upload import with_subscribe, yt_safe
    return hashlib.sha256(yt_safe(with_subscribe(desc or "", lang))[:4900].encode()).hexdigest()


def es_upload_meta(ep, item="short"):
    """The Spanish title/description block studio.youtube_es.jobs() uploads for one item: short_es for the main Short,
    shorts[].es for an extra one (never the episode-level `es`, which the uploader doesn't send)."""
    if item == "short":
        return ep.get("short_es") or {}
    return next((x.get("es") for x in ep.get("shorts", []) if x.get("id") == item), None) or {}


def code_hash():
    """The code the tests ran against: studio/ and tools/ Python files (a change means the tests must run again)."""
    h = hashlib.sha256()
    for p in sorted([*(ROOT / "studio").rglob("*.py"), *(ROOT / "tools").glob("*.py")]):
        h.update(p.relative_to(ROOT).as_posix().encode())
        h.update(p.read_bytes())
    return h.hexdigest()


# ---------- checks ----------

def _when(publish):
    if publish in (None, "now"):
        return None
    d, t = publish
    return dt.datetime.strptime(f"{d} {t}", "%Y-%m-%d %I:%M %p").replace(tzinfo=ET)


def _evaluated(rec):
    """When the record's last evaluation ran (ET), or None."""
    try:
        return dt.datetime.fromisoformat(rec["evaluated_iso"])
    except (KeyError, TypeError, ValueError):
        pass
    try:
        return dt.datetime.strptime(str(rec.get("evaluated_at")), "%Y-%m-%d %H:%M ET").replace(tzinfo=ET)
    except ValueError:
        return None


def _day_of(rec, now):
    """The ET day a record counts toward in the daily cap: its booked slot's day; Dec 22 (audit PC-7): a "now"
    approval counts on its evaluation day once sent, or while it can still be used (NOW_WINDOW)."""
    p = rec.get("publish")
    if isinstance(p, (list, tuple)) and p:
        return str(p[0])
    if p == "now":
        at = _evaluated(rec)
        if at is not None and (rec.get("state") != "AUTO_APPROVED" or now - at <= NOW_WINDOW):
            return at.astimezone(ET).date().isoformat()
    return None


def _video_path(slug, item, platform="youtube-en"):
    out = ROOT / "output" / slug
    if item == "main":
        return out / f"{slug}.mp4"
    return out / (f"{slug}-short" + ("" if item == "short" else f"-{item}") + ("-es" if platform == "youtube-es" else "")
                  + ".mp4")


def postguard_norm(t):
    import re as _re
    return _re.sub(r"[^a-z0-9áéíóúñü$%']+", " ", _re.sub(r"#\w+", "", (t or "").lower())).strip()


def _title_desc(video):
    p = video.with_suffix(".txt")
    if not p.exists():
        return None, None
    m = re.search(r"TITLE\n(.+?)\n\nDESCRIPTION\n(.*)", p.read_text(), re.S)
    return (m.group(1).strip(), m.group(2).strip()) if m else (None, None)


def _probe(video):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=codec_type,width,height:format=duration",
                        "-of", "json", str(video)], capture_output=True, text=True)
    try:
        j = json.loads(r.stdout)
    except ValueError:
        return None
    v = next((s for s in j.get("streams", []) if s.get("codec_type") == "video"), {})
    return {"w": v.get("width"), "h": v.get("height"), "audio": any(s.get("codec_type") == "audio" for s in j.get("streams", [])),
            "dur": float(j.get("format", {}).get("duration") or 0)}


def segments(ep, item):
    if item == "short":
        return ep.get("short") or []
    if item == "main":
        return ep.get("segments") or []
    return next((s.get("segments", []) for s in ep.get("shorts", []) if s.get("id") == item), [])


def plan_format_ok(ep, item, platform="youtube-en"):
    """Condition 8. English (directive v2.0 allocation): location guides, map tutorials, or a marked experiment.
    Spanish (owner Nov 26, its own identity): secrets, guides, tips, quizzes, comparisons, Miami vs Vice City,
    Latino humour... anything with a real angle; only bare headline/news cards are held."""
    types = {(s.get("chart") or {}).get("type") for s in segments(ep, item)}
    if platform == "youtube-es":
        return bool(types - {None, "headline"}) or bool(ep.get("experiment"))
    return "map" in types or ep.get("format") in ("tips", "tutorial") or bool(ep.get("experiment"))


def _registry(platform="youtube-en"):
    name = "uploads-es.json" if platform == "youtube-es" else "uploads.json"
    try:
        return json.loads((ROOT / "content" / "learn" / name).read_text())
    except (OSError, ValueError):
        return {}


def tests_ok(now=None):
    t = _load(TESTS)
    if not t.get("passed") or t.get("code") != code_hash():
        return False, "the test suite hasn't passed on the current code (python -m studio.approvals tests)"
    when = dt.datetime.fromisoformat(t["at"])
    if (now or dt.datetime.now(ET)) - when > dt.timedelta(hours=36):
        return False, "the last passing test run is older than 36 h (python -m studio.approvals tests)"
    return True, ""


def site_checkout_state(site=None):
    """Fingerprint of the website checkout the built-site tests read: HEAD + every changed/untracked path + a hash of the
    tracked changes and of the untracked files' bytes, so a test that touches an already-modified file still shows.
    None when there is no git checkout there."""
    site = Path(site or os.environ.get("VICEREPLAY_SITE") or ROOT.parent / "vicereplay-site")
    if not (site / ".git").exists():
        return None
    git = lambda *a: subprocess.run(["git", *a], cwd=site, capture_output=True).stdout  # noqa: E731
    h = hashlib.sha256(git("diff", "HEAD", "--binary"))
    for f in sorted(git("ls-files", "--others", "--exclude-standard", "-z").split(b"\0")):
        if f and (site / f.decode()).is_file():
            h.update(f + (site / f.decode()).read_bytes())
    return {"head": git("rev-parse", "HEAD").decode().strip(),
            "status": git("status", "--porcelain", "--untracked-files=all").decode(), "content": h.hexdigest()}


# Commit messages studio.instagram_upload uses for its temporary hosting of a Reel/carousel under r/ (added, posted,
# removed). Lesson L-ig-drain-during-tests (Dec 20, repeated the same day): a drain running during a release moved HEAD
# and stopped the release although the test run had changed nothing.
IG_TEMP_COMMITS = {"Temporary Reel upload", "Remove temporary Reel upload",
                   "Temporary Instagram upload", "Remove temporary Instagram upload"}


def _only_ig_temp_commits(before, after, site):
    """True when HEAD moved ONLY by the Instagram uploader's temporary-hosting commits: same working tree state, the
    old HEAD is an ancestor, every new commit carries one of IG_TEMP_COMMITS and touches only files under r/."""
    if before["status"] != after["status"] or before["content"] != after["content"]:
        return False
    git = lambda *a: subprocess.run(["git", *a], cwd=site, capture_output=True, text=True)  # noqa: E731
    if git("merge-base", "--is-ancestor", before["head"], after["head"]).returncode != 0:
        return False
    log = git("log", "--format=%x00%s", "--name-only", f"{before['head']}..{after['head']}")
    if log.returncode != 0:
        return False
    commits = [c for c in log.stdout.split("\0") if c.strip()]
    if not commits:
        return False
    for c in commits:
        lines = [ln for ln in c.splitlines() if ln.strip()]
        if not lines or lines[0] not in IG_TEMP_COMMITS or not all(p.startswith("r/") for p in lines[1:]):
            return False
    return True


def checkout_change(before, after, site=None):
    """'' when the checkout is as it was; otherwise what changed + how to keep it safely (Dec 7 lesson
    L-test-imported-site-builder: stash, never `git checkout -- .`, so legitimate uncommitted work survives).
    HEAD moved only by the Instagram uploader's temporary r/ commits (a drain running alongside) is not a change made
    by the test run."""
    if before == after:
        return ""
    site = site or os.environ.get("VICEREPLAY_SITE") or ROOT.parent / "vicereplay-site"
    if before is not None and after is not None and before["head"] != after["head"] \
            and _only_ig_temp_commits(before, after, site):
        return ""
    if before is None or after is None:
        what = "the checkout appeared or disappeared"
    elif before["head"] != after["head"]:
        what = f"HEAD moved {before['head'][:7]} -> {after['head'][:7]}"
    else:
        was = set(before["status"].splitlines())
        new = [ln[3:] for ln in after["status"].splitlines() if ln not in was]
        what = (f"{len(new)} file(s) changed ({', '.join(new[:3])}{'...' if len(new) > 3 else ''})" if new
                else "already-modified files changed again")
    return (f"the test run changed the website checkout: {what}. Nothing may deploy from it. Keep everything with "
            f"git -C {site} stash push --include-untracked -m 'test-run leftovers', then inspect the stash")


def run_tests(cmd=None, site=None, save=True):
    """The full suite (or `cmd`, for this function's own tests). Dec 7: the run fails when it changed the website
    checkout, whatever pytest says: tests may read the built site, never write it."""
    env = dict(os.environ, OPENAI_API_KEY="", PEXELS_API_KEY="", PIXABAY_API_KEY="")
    before = site_checkout_state(site)
    if cmd:
        r = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True, env=env, timeout=1800)
        tail, passed = (r.stdout.strip().splitlines() or [""])[-1], r.returncode == 0
    else:  # Dec 26: every test file still runs, in parts side by side (9 minutes as one process)
        from . import testrun
        passed, tail = testrun.run(root=ROOT, env=env)
    changed = checkout_change(before, site_checkout_state(site), site)
    ok = passed and not changed
    if changed:
        tail = f"{tail} | FAIL: {changed}"
    if save:
        _save({"passed": ok, "summary": tail, "code": code_hash(),
               "at": dt.datetime.now(ET).isoformat(timespec="seconds")}, TESTS)
    return ok, tail


def gate(ep_path, platform="youtube-en"):
    """studio.vice publish -> (blockers, advice). Any blocker fails conditions 2-5. The Spanish channel's QA runs on
    the Spanish render (QC: frames, loudness, Spanish captions vs Spanish speech)."""
    lang = ["--lang", "es"] if platform == "youtube-es" else []
    r = subprocess.run([sys.executable, "-m", "studio.vice", "publish", str(ep_path), *lang], cwd=ROOT,
                       capture_output=True, text=True)
    out = r.stdout + r.stderr
    try:
        j = json.loads(out[out.find("{"):out.rfind("}") + 1])
        return j.get("blockers", []), j.get("advice", [])
    except ValueError:
        return [f"publish check did not run: {out[-200:]}"], []


# Everyday English words that never belong on a Spanish card (place/brand names like "Little Cuba", "Downtown",
# "Port Vice City", "Chuck's Tackle and Shot" are allowed: they're the game's own names)
_EN_WORDS = re.compile(r"\b(the|and|where|how|your|you|what|this|that|next|find|first|best|here|from|with|free|"
                       r"spots?|airport|store|shop|money|cars?|map|secret|location|guides?|follow|comment|according|"
                       r"reportedly|is|are|it|its|to|of|in|on|for|not|one|only|near|after|before|still|says?)\b", re.I)
_NAMES = re.compile(r"\b(little cuba|downtown|port vice city|vice city|vice-dale|vice beach|key lento|leonida|"
                    r"chuck's tackle (and|&) shot|gta|vcia|vice replay|ultimate|mod shops?|"
                    r"xbox one|xbox series x\|s|xbox series [xs]|ps portal|playstation plus premium|game pass|remote play)\b", re.I)  # Nov 30: product names


def _strings(x):
    """Every text in a card entry ([label, tag], tier rows ["S", [items]], versus sides, {"name"/"label": ...})."""
    if isinstance(x, str):
        return [x]
    if isinstance(x, (list, tuple)):
        return [t for y in x for t in _strings(y)]
    if isinstance(x, dict):
        return [t for k in ("label", "name") for t in _strings(x.get(k))]
    return []


def english_on_spanish(segs):
    """Lines a Spanish viewer sees (headline_es and every lettered field of the card) that are still English. The
    headline falls back to the English one when headline_es is missing, so a missing one counts too. Dec 22 (audit
    RV-7): so does the card: without chart_es the Spanish render shows the English chart (make_video), and map labels,
    list items, steps, notes and the versus sides are on screen as well."""
    out = []
    for i, s in enumerate(segs or []):
        src = "chart_es" if s.get("chart_es") else "chart (no chart_es)"
        card = s.get("chart_es") or s.get("chart") or {}
        shown = [("headline_es", s.get("headline_es") or s.get("headline") or "")]
        shown += [(src, str(card.get(k) or "")) for k in ("text", "title", "sub", "label", "from_label", "note",
                                                           "kicker", "ticker", "who", "q", "question", "answer")]
        shown += [(src, str(x)) for x in card.get("lines") or []]
        shown += [(src, t) for k in ("vs", "a", "b", "items", "rows", "steps") for t in _strings(card.get(k))]
        for where, t in shown:
            if t and _EN_WORDS.search(_NAMES.sub(" ", t)):
                out.append(f"segment {i + 1} {where}: {t[:40]!r}")
    return out


# Dec 7 (bank-vault pilot check sheet): the card fonts have no emoji glyphs, so an emoji on a card renders as an empty
# box. Emoji stay fine in titles, descriptions and comments; on screen we write the words instead.
_EMOJI = re.compile("[\U0001F000-\U0001FAFF☀-➿⬀-⯿️]")


def emoji_on_card(segs):
    """On-screen card text (headline, the card's lines/text/title/sub/label/items, both languages) holding an emoji."""
    out = []
    for i, s in enumerate(segs or []):
        shown = [("headline", s.get("headline") or ""), ("headline_es", s.get("headline_es") or "")]
        for key in ("chart", "chart_es"):
            card = s.get(key) or {}
            shown += [(key, str(card.get(k) or "")) for k in ("text", "title", "sub", "label", "question", "answer")]
            for k in ("lines", "items", "rows", "labels"):
                shown += [(key, json.dumps(x, ensure_ascii=False) if not isinstance(x, str) else x) for x in card.get(k) or []]
        for where, t in shown:
            if t and _EMOJI.search(t):
                out.append(f"segment {i + 1} {where}: {t[:40]!r}")
    return out


# Words the free Piper es_MX voice says unclearly (Nov 30: "según las guías" heard as "según las vidas/guidas" in
# 0 of 22 Whisper takes; "según las fuentes" 2/2). Lines a pre-recorded voice file says (audio_es) aren't affected.
PIPER_UNCLEAR = {r"\bgu[ií]as?\b": "Piper says 'guía(s)' unclearly (heard 'vidas'): write 'según las fuentes' / 'las fuentes dicen'"}


def piper_unclear(segs, voice_es):
    if not str(voice_es or "").startswith("piper:"):
        return []
    out = []
    for i, s in enumerate(segs or []):
        if s.get("audio_es"):
            continue
        for pat, why in PIPER_UNCLEAR.items():
            if re.search(pat, s.get("text_es") or "", re.I):
                out.append(f"segment {i + 1}: {why}")
    return out


def checks(ep_path, item="short", platform="youtube-en", publish=None, now=None, run_gate=True, store=None):
    """The 10 conditions. Returns (blockers, reviews, info): blockers = must be fixed; reviews = must be decided."""
    if item == "main":  # owner Dec 8 (decision longform-autonomy-dec8): long videos have their own release gate
        from . import longform
        return longform.checks(ep_path, publish, now, run_gate, store, platform)
    ep_path = Path(ep_path)
    ep = json.loads(ep_path.read_text())
    slug, now = ep["slug"], now or dt.datetime.now(ET)
    block, review, info = [], [], {}
    cfg = auto_cfg(platform)
    # 10: scope and switches
    if platform not in ("youtube-en", "youtube-es"):
        review.append("auto-publishing covers YouTube only (TikTok and Instagram keep their own arrangements)")
    if not cfg["on"]:
        review.append(f"auto-publishing is paused ({cfg['paused_reason'] or 'switched off'})")
    when = _when(publish)
    if publish is None:
        review.append("no publishing slot")
    elif when is not None and when <= now:
        review.append(f"the slot {publish} has passed: never post a missed slot automatically")
    if when is not None and when.strftime("%-I:%M %p") not in cfg["slots"]:
        # Nov 26: the authorization covers the plan's slots only (EN 8:00 AM / 6:00 PM, ES 12:30 PM / 7:00 PM; Dec 23:
        # + each channel's How-To slot)
        review.append(f"{publish[1]} is not an auto-publishing slot ({' / '.join(cfg['slots'])}): book a plan slot")
    # Owner Dec 23 (decision howto-daily-dec23): the How-To slot takes How-To Shorts only; each kind has its own cap
    kind = slot_kind(when.strftime("%-I:%M %p"), cfg) if when is not None else "routine"
    info["slot_kind"] = kind
    if kind == "howto":
        hp = howto_slot_problem(ep, platform, when.strftime("%-I:%M %p"), cfg)
        if hp:
            review.append(hp)
    if publish is not None:  # Dec 22 (audit PC-7): "now" counts against today's cap too (it skipped the cap before)
        day = (when or now).date().isoformat()
        d = store if store is not None else _load_store()
        # Dec 23 (upgrade scan CAP-1): unbooked AUTO_APPROVED records count ON PURPOSE: youtube_upload --now, ship --upload
        # and youtube_es --approve upload without reading approved_queue.json (tests/test_reserve_dec23.py pins it);
        # reserves are evaluated at a far parking slot instead (python -m studio.reserve parking)
        same_day = [r for k, r in d.items() if r.get("platform") == platform and r.get("item") != "main" and r.get("state") in
                    ("AUTO_APPROVED", "UPLOADING", "SCHEDULED", "PUBLISHED") and _day_of(r, now) == day
                    and k != key_of(slug, item, platform) and _rec_kind(r, cfg) == kind
                    # Dec 28: an extra the owner asked for stands beside the day's booked Shorts, never in place of one
                    and not (r.get("publish") == "now" and owner_extra(r.get("slug"), r.get("item"), platform, day))]
        if kind == "howto":
            if len(same_day) >= cfg["howto_per_day"]:
                review.append(f"already {len(same_day)} How-To Short(s) at the How-To slot on {day} "
                              f"(max {cfg['howto_per_day']})")
        elif kind == "lane":  # its own cap: it never uses up a GTA 6 place
            if len(same_day) >= cfg["lane_per_day"]:
                review.append(f"already {len(same_day)} video(s) without GTA 6 on {day} (max {cfg['lane_per_day']})")
        elif kind == "trial":  # Dec 29 (test-week-dec29): beside the day's Shorts, with a cap of its own
            if len(same_day) >= cfg["trial_per_day"]:
                review.append(f"already {len(same_day)} test Short(s) on {day} (max {cfg['trial_per_day']})")
            held = [r["slug"] for k, r in d.items() if r.get("platform") == platform and k != key_of(slug, item, platform)
                    and r.get("state") in ("UPLOADING", "SCHEDULED", "PUBLISHED") and r.get("publish") == list(publish)]
            if held:  # Dec 30: 6:00 PM still belonged to a routine Short uploaded before the week began
                review.append(f"{held[0]} already goes out at this time")
        elif len(same_day) >= cfg["max_per_day"] and not (publish == "now" and owner_extra(slug, item, platform, day)):
            review.append(f"already {len(same_day)} auto-published Shorts on {day} (max {cfg['max_per_day']})")
        from . import lanes, trial  # Dec 24 (decision brand-lanes-dec24): GTA 6 stays the core of both channels
        tp = item != "main" and trial.problem(ep, day, kind == "trial", _config_all())
        if tp:
            review.append(tp)
        wp = item != "main" and lanes.week_problem(ep, "es" if platform == "youtube-es" else "en",
                                                   dt.date.fromisoformat(day), _config_all())
        if wp:
            review.append(wp)
        sp = item != "main" and when and lanes.slot_problem(ep, "es" if platform == "youtube-es" else "en", when,
                                                              _config_all())
        if sp:
            review.append(sp)
        if publish == "now" and lanes.lane(ep):
            review.append("a video without GTA 6 is never posted right away: only in its own booked daily slot")
    from . import lanes
    block.extend(lanes.problems(ep))
    # 1: facts
    if len(ep.get("sources") or []) < 2:
        block.append("fewer than 2 sources in the episode")
    # Phase 6 #5: claim-level ledger (studio/sources.py): unsupported material claims or non-confirmed claims said as
    # fact are held; from `claims_required_from` on, a Short needs its ledger (written at the 2-day re-check)
    from . import sources
    if ep.get("claims"):
        sv = sources.evaluate(ep)
        block.extend("sources: " + b for b in sv["blockers"])
    else:
        try:
            req_from = json.loads((ROOT / "config" / "channel.json").read_text()).get("claims_required_from")
        except (OSError, ValueError):
            req_from = None
        if req_from and (when or now).date().isoformat() >= req_from:
            review.append("no claim ledger (\"claims\": source type, direct or search-summary, independence, "
                          "confidence, wording; python -m studio.sources episodes/<slug>.json)")
    fc = (_load(FACTS).get(slug) or {}).get("date") or ep.get("facts_checked")
    target = (when or now).date()
    if not fc:
        review.append("facts not re-checked before posting (python -m studio.approvals factcheck ...)")
    elif dt.date.fromisoformat(fc) > now.astimezone(ET).date():  # Dec 27 (F13): a mistyped year never expired
        review.append(f"facts last re-checked {fc}, a date in the future: re-check (python -m studio.approvals "
                      f"factcheck ...)")
    elif (target - dt.date.fromisoformat(fc)).days > 2:
        review.append(f"facts last re-checked {fc}: re-check within 2 days of the slot")
    else:
        # Dec 22 (audit F3, staged): a typed stamp alone doesn't show any page was read again. From the date in
        # config/channel.json `fact_reread_gate_from`, each claim's quoted pages must also have been read again within
        # 2 days of the slot (studio.spend upload re-reads them for the Shorts it is about to upload; the outage
        # fallback's machine re-check does too). Same "facts last re-checked" wording, so the fallback treats it as
        # its fact step.
        try:
            reread_from = json.loads(CONFIG.read_text()).get("fact_reread_gate_from")
        except (OSError, ValueError):
            reread_from = None
        if reread_from and target.isoformat() >= reread_from:
            from . import sourcecheck
            st = sourcecheck.stale_claims(ep, target)
            if st:
                review.append(f"facts last re-checked {fc} without reading the pages again: {len(st)} claim(s) "
                              f"({st[0]}); python -m studio.sourcecheck episode {slug} --refresh --apply")
    # 8: plan / value
    if not plan_format_ok(ep, item, platform):
        review.append("format outside the 14-day plan (location guide, map tutorial or marked experiment)")
    # 9: tests
    ok, why = tests_ok(now)
    if not ok:
        review.append(why)
    # render: exists, fresh, 1080x1920, audio, 8-60 s
    video = _video_path(slug, item, platform)
    if platform == "youtube-es":  # the Spanish channel only ever gets a Spanish render with Spanish text everywhere
        segs = segments(ep, item)
        if not segs or not all(x.get("text_es") for x in segs):
            block.append("a segment has no Spanish line (text_es): no Spanish render possible")
        missing = [x["audio_es"] for x in segs if x.get("audio_es") and not _file_hash(x["audio_es"])]
        if missing:
            block.append(f"Spanish voice files missing: {missing[:2]}")
        es_meta = (ep.get("short_es") if item == "short" else
                   next((x.get("es") for x in ep.get("shorts", []) if x.get("id") == item), None)) or ep.get("es") or {}
        if not es_meta.get("title"):
            block.append("no Spanish title (short_es.title)")
        eng = english_on_spanish(segs)  # owner Nov 29: "THE AIRPORT" reached a Spanish render
        if eng:
            block.append("English words on the Spanish Short's screen: " + "; ".join(eng[:3]))
        try:
            cfg_voice = json.loads((ROOT / "config" / "channel.json").read_text()).get("voice_es")
        except (OSError, ValueError):
            cfg_voice = "piper:es_MX"                     # the channel's default free voice
        unclear = piper_unclear(segs, ep.get("voice_es") or cfg_voice)   # lesson L-piper-guias (Nov 30)
        if unclear:
            block.append("Spanish narration the free voice can't say clearly: " + "; ".join(unclear[:2]))
        # Dec 23 (upgrade scan round 2 GH-4): the rendered -es.txt (checked below) is the TikTok/Instagram caption;
        # YouTube gets studio.youtube_es.final_description() + the subscribe line. That text is scanned TOO (never
        # instead) and bound to the approval: require(description=...) refuses any other text until evaluated again.
        try:
            from . import affscan, youtube_es
            from .youtube_upload import with_subscribe
            sent_desc = youtube_es.final_description(ep, es_upload_meta(ep, item))
            sent = with_subscribe(sent_desc, "es")
        except Exception as e:  # noqa: BLE001 - a text the gate can't build is never approved
            block.append(f"sent description: could not be built ({type(e).__name__}): nothing is approved unchecked")
        else:
            block.extend(lanes.text_problems(ep, sent))
            aff = affscan.gate_problem(sent, "es")
            if aff:
                block.append("sent description: " + aff)
            block.extend(f"sent description: cut claim {ph!r} (content/learn/cut-claims.json)"
                         for ph in sources.cut_hits(sent))
            for c in ep.get("claims_removed") or []:
                hit = sources._claim_hit(c, sent)
                if hit:
                    block.append(f"sent description: removed claim {c.get('claim')!r} (keyword {hit!r})")
            info["sent_description_sha256"] = sent_description_sha256(sent_desc, "es")
    emo = emoji_on_card(segments(ep, item))  # lesson L-emoji-on-card (Dec 7): empty boxes on screen
    if emo:
        block.append("emoji on a card (the card fonts have no emoji glyphs; write the words): " + "; ".join(emo[:3]))
    if not video.exists():
        block.append(f"no rendered video {video.name}")
    else:
        # Phase 3: per-language inputs (studio/renderdeps.py); an English-only edit no longer stales the Spanish video
        lang = "es" if platform == "youtube-es" else "en"
        st = renderdeps.status(video, ep, item, lang, ep_path) if item != "main" else (
            "stale-mtime" if video.stat().st_mtime < ep_path.stat().st_mtime else "current-mtime")
        info["render_status"] = st
        if st in ("stale-video", "stale-mtime"):
            block.append(f"{video.name}: what it's made of changed since it was rendered: re-render (python -m "
                         f"studio.make_video {ep_path.relative_to(ROOT) if ep_path.is_relative_to(ROOT) else ep_path} "
                         f"--short{' --es' if lang == 'es' else ''})")
        elif st == "stale-package":
            block.append(f"{video.name}: title/description changed: python -m studio.make_video "
                         f"episodes/{slug}.json --short{' --es' if lang == 'es' else ''} --meta-only")
        # Impl 002.3 #4 (Dec 6): a corrected script never approves an outdated render: removed / cut claims are looked
        # for in the render's own files (.txt, timings, on-screen snapshot) and on the page the video links to
        from . import sources as _src
        block.extend("sources: " + p for p in _src.rendered_claim_problems(ep, video))
        block.extend("sources: " + p for p in _src.site_claim_problems(ep, (lang,)))
        p = _probe(video) or {}
        if (p.get("w"), p.get("h")) != (1080, 1920) and item != "main":
            block.append(f"video is {p.get('w')}x{p.get('h')}, not 1080x1920")
        if not p.get("audio"):
            block.append("no audio stream")
        if item != "main" and not 8 <= p.get("dur", 0) <= 60:
            block.append(f"duration {p.get('dur', 0):.1f} s is outside 8-60 s")
        info["video"], info["duration"] = str(video.relative_to(ROOT)), round(p.get("dur", 0), 1)
        # 6: title and description
        title, desc = _title_desc(video)
        if ep.get("lane") and desc and platform == "youtube-en":  # + the lines youtube_upload adds when it sends it
            from .longform import final_description
            from .youtube_upload import with_subscribe
            desc_sent = with_subscribe(final_description(ep, desc, root=ROOT), "en")
        else:
            desc_sent = desc
        block.extend(lanes.text_problems(ep, title, desc_sent) + lanes.mod_problems(ep, title, desc_sent))
        want = ep.get("short_title") if item == "short" and platform == "youtube-en" else None
        if platform == "youtube-es":
            want = ((ep.get("short_es") or {}).get("title") if item == "short" else None)
            if title and title.strip() == (ep.get("short_title") or "").strip():
                block.append("the Spanish render carries the English title")
        if not title or not desc:
            block.append("rendered title/description missing (render with studio.ship)")
        else:
            from . import lanes  # owner Nov 28: natural titles may put "GTA 6" anywhere, never leave it out; Dec 24:
            tp = lanes.title_problem(ep, title)  # except in a marked lane video, which must name its own subject
            if tp:
                review.append(tp)
            if len(title) > 100:
                block.append("title longer than 100 characters")
            if want and title.strip() != want.strip() and postguard_norm(title) != postguard_norm(want):
                block.append(f"rendered title {title!r} differs from the episode's {want!r}: re-render")
            from . import affscan  # Dec 1: no Amazon link on a channel that isn't a listed Associates property
            aff = affscan.gate_problem(desc, "es" if platform == "youtube-es" else "en")
            if aff:
                block.append(aff)
        info["title"], info["description"] = title, desc
    # 7: duplicates
    reg = _registry(platform)
    if any((r.get("slug"), r.get("item")) == (slug, item) for r in reg.values()):
        block.append("already uploaded (registry)")
    if info.get("title") and any((r.get("title") or "").strip() == info["title"].strip() for r in reg.values()):
        block.append("a video with this exact title is already on the channel")
    # 2-5: rights, spoilers/safety, QC (frames, loudness, captions vs speech), hooks
    if run_gate and not block:
        b, advice = gate(ep_path, platform)
        block += [f"QA: {x}" for x in b]
        info["advice"] = advice
    return block, review, info


def evaluate(ep_path, item="short", platform="youtube-en", publish=None, now=None, run_gate=True):
    """Runs the checks and records the verdict: AUTO_APPROVED, BLOCKED or NEEDS_REVIEW (with the reasons)."""
    ep = json.loads(Path(ep_path).read_text())
    now = now or dt.datetime.now(ET)
    return _record(ep, item, platform, publish, now, *checks(ep_path, item, platform, publish, now, run_gate))


@_store_lock()  # Dec 27 (F8): only the save, after the checks (they take minutes)
def _record(ep, item, platform, publish, now, block, review, info):
    """evaluate()'s verdict, written into the gate records."""
    slug = ep["slug"]
    d = _load_store()
    k = key_of(slug, item, platform)
    rec = d.get(k) or {"slug": slug, "item": item, "platform": platform, "state": "PRODUCED"}
    if rec.get("state") in DONE:
        raise Blocked(f"{slug} ({item}) is already {rec['state']} on {platform}")
    if rec["state"] in ("FAILED",):
        raise Blocked(f"{slug} ({item}): the last upload failed; reconcile with the platform first")
    if rec["state"] != "RENDERED":
        transition(rec, "RENDERED", "evaluating")
    rec.update({"publish": "now" if publish == "now" else list(publish) if publish else None,
                "title": info.get("title"), "video": info.get("video"), "duration": info.get("duration"),
                "spec_hash": spec_hash(ep, item, platform), "evaluated_at": dt.datetime.now(ET).strftime("%Y-%m-%d %H:%M ET"),
                # Dec 22 (audit PC-7): the moment the checks were judged against (a "now" approval expires after
                # NOW_WINDOW)
                "evaluated_iso": now.isoformat(timespec="seconds"),
                "blockers": block, "reviews": review, "advice": info.get("advice", [])})
    if item != "main":  # Dec 23 (howto-daily-dec23): which daily cap the record counts toward (routine / howto)
        rec["slot_kind"] = info.get("slot_kind", "routine")
    if info.get("video"):
        rec["video_sha256"] = _file_hash(info["video"])
    if platform == "youtube-es" and item != "main":
        # Dec 23 (upgrade scan round 2 GH-4): the exact description youtube_es sends (None = none could be built)
        rec["sent_description_sha256"] = info.get("sent_description_sha256")
    if block:
        transition(rec, "BLOCKED", "; ".join(block)[:200])
    elif review:
        transition(rec, "QA_PASSED", "technical checks passed")
        transition(rec, "NEEDS_REVIEW", "; ".join(review)[:200])
    else:
        transition(rec, "QA_PASSED", "all technical checks passed")
        transition(rec, "AUTO_APPROVED", "all long-form release checks passed" if item == "main" else
                   "all 10 publishing conditions passed")
    d[k] = rec
    _save(d)
    return rec


@_store_lock()
def require(slug, item, platform, title=None, publish=None, video=None, ep=None, now=None, store=None, description=None):
    """What every uploader asks right before sending. Returns the record or raises Blocked. `description`: the text the
    Spanish uploader is about to send (before the subscribe line); it must be the one the gate checked."""
    d = store if store is not None else _load_store()
    rec = d.get(key_of(slug, item, platform))
    cfg = auto_cfg(platform)
    from . import safety  # Dec 1: one emergency stop for every channel
    try:
        safety.check(f"upload to {platform}")
    except safety.Stopped as e:
        raise Blocked(str(e))
    if not cfg["on"]:
        raise Blocked(f"auto-publishing is paused ({cfg['paused_reason'] or 'switched off'})")
    if item == "main":
        from . import longform
        if not longform.cfg()["on"]:
            raise Blocked("long-form auto-publishing is off (config/channel.json auto_publish_longform)")
    if not rec:
        raise Blocked(f"{slug} ({item}) has not passed the publishing gate on {platform} (python -m studio.approvals "
                      f"evaluate ...)")
    if rec.get("state") == "FAILED":
        raise Blocked(f"{slug} ({item}): the last upload failed; reconcile with {platform} first (never upload blindly)")
    if rec.get("state") != "AUTO_APPROVED":
        raise Blocked(f"{slug} ({item}) on {platform} is {rec.get('state')}: "
                      f"{'; '.join(rec.get('blockers') or rec.get('reviews') or []) or 'not approved'}")
    ep = ep if ep is not None else json.loads((ROOT / "episodes" / f"{slug}.json").read_text())
    if spec_hash(ep, item, platform) != rec.get("spec_hash"):
        transition(rec, "NEEDS_REVIEW", "content changed after the gate passed: evaluate again")
        if store is None:
            _save(d)
        raise Blocked(f"{slug} ({item}) changed after it passed the gate: evaluate it again")
    if video is not None and rec.get("video_sha256") and _file_hash(video) != rec["video_sha256"]:
        # Phase 3 #15: the file being sent must be byte-for-byte the one that passed QA
        transition(rec, "NEEDS_REVIEW", "video file changed after the gate passed (SHA-256 mismatch)")
        if store is None:
            _save(d)
        raise Blocked(f"{slug} ({item}): the video file differs from the one that passed QA (SHA-256): evaluate again")
    if description is not None and platform == "youtube-es" and \
            rec.get("sent_description_sha256") != sent_description_sha256(description, "es"):
        # Dec 23 (upgrade scan round 2 GH-4): a code change to final_description / SITE_ES / NOT_AFFILIATED / SUBSCRIBE
        # after the evaluation changed what is posted without a new check; a record without the hash (evaluated before
        # Dec 23) is evaluated again too (fail closed; studio.spend evaluates right before every upload anyway)
        transition(rec, "NEEDS_REVIEW", "the description to send differs from the one the gate checked")
        if store is None:
            _save(d)
        raise Blocked(f"{slug} ({item}): the description YouTube would get is not the one the gate checked: evaluate again")
    if title is not None and title.strip() != (rec.get("title") or "").strip():
        raise Blocked(f"title {title!r} differs from the checked {rec.get('title')!r}")
    if publish is not None and str(publish if publish == "now" else list(publish)) != str(rec.get("publish")):
        raise Blocked(f"slot {publish} differs from the checked {rec.get('publish')}")
    if item != "main" and _rec_kind(rec, cfg) == "howto":
        # Dec 23 (howto-daily-dec23): the YouTube fingerprint doesn't cover "category", so a How-To-slot approval is
        # re-checked here: an episode no longer marked How-To never takes the How-To slot
        from . import howto
        if not howto.is_howto(ep, _config_all()):
            why = f"booked at the How-To slot {rec.get('publish')} but the episode is no longer a How-To (category)"
            transition(rec, "NEEDS_REVIEW", why)
            if store is None:
                _save(d)
            raise Blocked(f"{slug} ({item}): {why}: evaluate again at a routine slot")
    why = lane_hold(ep, item, platform, rec.get("publish"))
    if why:  # Dec 25 (slot review): switched off, or its own slot changed, after the approval
        transition(rec, "NEEDS_REVIEW", why)
        if store is None:
            _save(d)
        raise Blocked(f"{slug} ({item}): {why}")
    if rec.get("publish") == "now":
        # Dec 22 (audit PC-7): "now" has no slot to expire with, so it expires on its own: facts, tests and the day's
        # cap were judged at evaluation time, never days later
        at = _evaluated(rec)
        if at is None or (now or dt.datetime.now(ET)) - at > NOW_WINDOW:
            raise Blocked(f"{slug} ({item}): the approval to post now ({rec.get('evaluated_at')}) is older than "
                          f"{int(NOW_WINDOW.total_seconds() // 60)} min: evaluate it again right before posting")
        if at.astimezone(ET).date() != (now or dt.datetime.now(ET)).astimezone(ET).date():  # Dec 28 review
            raise Blocked(f"{slug} ({item}): the approval to post now was given on another day: evaluate it again")
    when = _when(rec.get("publish"))
    if when is not None and when <= (now or dt.datetime.now(ET)):
        raise Blocked(f"the slot {rec['publish']} has passed: a missed slot is never posted automatically")
    return rec


def allowed(slug, item, platform, **kw):
    try:
        require(slug, item, platform, **kw)
        return True, ""
    except Blocked as e:
        return False, str(e)


def _since_last_change(rec, now):
    try:
        at = dt.datetime.strptime(rec["history"][-1][0], "%Y-%m-%d %H:%M ET").replace(tzinfo=ET)
    except (KeyError, IndexError, TypeError, ValueError):
        return None
    return now - at


@_store_lock()
def reconcile(slug, item, platform, found_id=None, now=None):
    """After a failed or timed-out upload the caller asked the platform: found -> SCHEDULED/PUBLISHED with that id,
    not found -> back to AUTO_APPROVED so the same checked package can be sent once. Dec 22 (audit PC-2): "not found"
    is trusted once the last attempt is UPLOAD_LEASE old (younger, the record stays as it is); an UPLOADING record (the
    run was killed mid-upload, so nothing recorded the failure) then becomes FAILED (counted toward the 2-failure
    pause) before AUTO_APPROVED."""
    d = _load_store()
    rec = d.get(key_of(slug, item, platform))
    if not rec or rec.get("state") not in ("FAILED", "UPLOADING"):
        return rec
    if found_id and not _SAFE_ID.fullmatch(str(found_id)):
        return rec  # Dec 22 (audit PC-3): only a real video id is recorded; anything else leaves the record held
    interrupted = False
    if found_id:
        transition(rec, "SCHEDULED", f"reconciled: already on {platform} ({found_id})")
        rec["video_id"] = found_id
    else:
        # Dec 22 (audit PC-2): "not there" counts only once the last attempt is UPLOAD_LEASE old (an upload may still
        # be running elsewhere, and the channel's own lists can lag a fresh upload): never a blind retry
        age = _since_last_change(rec, now or dt.datetime.now(ET))
        if age is None or age < UPLOAD_LEASE:
            return rec
        if rec["state"] == "UPLOADING":
            transition(rec, "FAILED", f"reconciled: the upload started {int(age.total_seconds() // 60)} min ago never "
                                      f"finished and isn't on {platform}")
            interrupted = True
        transition(rec, "AUTO_APPROVED", f"reconciled: not on {platform}; the checked package may be sent once")
    _save(d)
    if interrupted:
        upload_result(False, f"{slug} {item}: upload interrupted (reconciled)", platform)
    return rec


def reconcile_live(ep_path, item="short", platform="youtube-en"):
    """Dec 22 (audit PC-2): `approvals reconcile`: a FAILED or UPLOADING record asks the platform itself (the
    uploader's own lookup: registry + the channel's upload list) and records the answer. Nothing is uploaded here; a
    record that is not found goes back through evaluate() and the uploader's own checks before anything is sent."""
    ep = json.loads(Path(ep_path).read_text())
    rec = _load_store().get(key_of(ep["slug"], item, platform)) or {}
    if rec.get("state") not in ("FAILED", "UPLOADING"):
        return f"{ep['slug']} ({item}) on {platform} is {rec.get('state') or 'not in the gate'}: nothing to reconcile"
    if platform == "youtube-es":
        from . import youtube_es as up
    elif platform == "youtube-en":
        from . import youtube_upload as up
    else:
        return f"{platform}: reconcile covers youtube-en and youtube-es only"
    return up.reconcile_item(ep, item)


DAILY_LIMIT = "uploadLimitExceeded"   # YouTube's own word for "this channel has no uploads left today"


def upload_failed(slug, item, platform, error):
    """Record an upload that ended in an error. YouTube's daily limit for new videos is not a fault (Jan 1, 2027: the
    Spanish channel was refused after 10 uploads in 24 h): it refuses before anything is sent, so the Short only waits
    for a later run and the limit never counts toward the two failures that pause a channel. True = it was the limit."""
    full = DAILY_LIMIT in str(error)
    set_state(slug, item, platform, "FAILED",
              "waits: the channel reached YouTube's daily limit for new videos; nothing was sent" if full
              else f"upload error: {str(error)[:160]}", daily_limit=full)
    if not full:
        upload_result(False, f"{slug} {item}: {str(error)[:100]}", platform)
    return full


def hit_daily_limit(slug, item, platform):
    """Did this Short's last upload attempt end at the channel's daily limit?"""
    rec = _load_store().get(key_of(slug, item, platform)) or {}
    return rec.get("state") == "FAILED" and bool(rec.get("daily_limit"))


def upload_result(ok, note="", platform="youtube-en"):
    """Count failures in a row; two pause that channel's auto-publishing (directive section 7)."""
    cfg = auto_cfg(platform)
    if ok:
        if cfg["failures"]:
            _set_cfg(platform, consecutive_failures=0)
        return
    n = cfg["failures"] + 1
    if n >= 2:
        _set_cfg(platform, consecutive_failures=n, on=False, paused_reason=f"{n} upload failures in a row: {note[:120]}")
    else:
        _set_cfg(platform, consecutive_failures=n)


VERIFY_LOG = ROOT / "content" / "learn" / "publish-verify.jsonl"
_STATUS_READ_ONLY = {"uploadStatus", "failureReason", "rejectionReason", "publishAt", "madeForKids"}


def diagnose(v, now):
    """Why a video that should be public isn't, from YouTube's own fields (owner Nov 30: "If something fails to
    publish, investigate and correct it immediately without compromising quality")."""
    if not v:
        return "missing", "not found on the channel (deleted, or the id is wrong): reconcile the registry; never re-upload blindly"
    st = v.get("status", {})
    up, pa = st.get("uploadStatus"), st.get("publishAt")
    if up in ("rejected", "failed", "deleted"):
        return "upload-" + up, (f"YouTube {up} it ({st.get('rejectionReason') or st.get('failureReason')}): don't re-upload "
                                "automatically; fix the cause, re-render, re-run the gate and book a free slot")
    if up == "uploaded":
        return "processing", "still processing on YouTube: check again in 15 minutes"
    if st.get("privacyStatus") == "private" and pa:
        late = (now - dt.datetime.fromisoformat(pa.replace("Z", "+00:00")).astimezone(ET)).total_seconds() / 60
        if late < 10:
            return "not-yet", f"publish time was {late:.0f} min ago: YouTube flips it within minutes, check again in 10"
        return "missed-schedule", f"still private {late:.0f} min after its publish time (processed): safe fix = make it public"
    if st.get("privacyStatus") == "private":
        return "unscheduled", "private with no publish time (unscheduled by hand?): ask the owner before publishing"
    return st.get("privacyStatus") or "unknown", "unexpected state: report it"


def lane_hold(ep, item, platform, publish):
    """Why an approved Short may no longer take its slot under the rules for videos without GTA 6 (studio/lanes.py), or
    None. Asked right before an upload and before a scheduled video is made public by hand."""
    from . import lanes
    if item == "main":
        return None
    config = _config_all()
    if lanes.lane(ep) and not lanes.cfg(config)["on"]:
        return "videos without GTA 6 are switched off (config/channel.json lanes.on)"
    when = _when(publish) if publish and publish != "now" else None
    return lanes.slot_problem(ep, "es" if platform == "youtube-es" else "en", when, config) if when else None


def recovery_hold(r, v, now):
    """Owner Nov 30: "Before performing automatic visibility recovery, verify the current authorization, eligibility,
    intended publication time and absence of an applicable hold." Returns why NOT to recover, or None."""
    from . import safety  # Dec 22 (audit PC-6): the emergency stop covers making a video public too
    try:
        safety.check(f"making {r.get('video_id')} public")
    except safety.Stopped as e:
        return str(e)
    cfg = auto_cfg(r.get("platform", "youtube-en"))
    if not cfg["on"]:
        return f"auto-publishing is off for {r.get('platform')} ({cfg['paused_reason'] or 'switched off'})"
    if r.get("state") != "SCHEDULED":
        return f"gate state is {r.get('state')}, not SCHEDULED"
    pa = (v or {}).get("status", {}).get("publishAt")
    want = _when(r.get("publish"))
    if not pa or not want or abs((dt.datetime.fromisoformat(pa.replace("Z", "+00:00")).astimezone(ET) - want).total_seconds()) > 120:
        return f"YouTube's publish time {pa} isn't the booked slot {' '.join(r.get('publish') or [])}"
    try:
        q = json.loads((ROOT / "content" / "learn" / "approved_queue.json").read_text())
        if any((p.get("slug") if isinstance(p, dict) else p) == r.get("slug") for p in q.get("paused") or []):
            return "the item is on the queue's paused list"
    except (OSError, ValueError, AttributeError):  # Dec 27 (F12): no readable paused list = no proof of "no hold"
        return "approved_queue.json unreadable: not recovering"
    try:
        ep = json.loads((ROOT / "episodes" / f"{r.get('slug')}.json").read_text())
    except (OSError, ValueError):
        return "episode file unreadable: not recovering"
    return lane_hold(ep, r.get("item", "short"), r.get("platform", "youtube-en"), r.get("publish"))


def queue_holds(queue=None):
    """Dec 23 (upgrade scan round 2 GH-6): {(slug, item, platform): hold} for the queue's deliberate holds
    (`en_held` / `es_held` with a reason and the slot it was taken off)."""
    if queue is None:
        try:
            queue = json.loads(QUEUE.read_text())
        except (OSError, ValueError):
            queue = {}
    out = {}
    for i in queue.get("items") or []:
        for lang, plat in (("en", "youtube-en"), ("es", "youtube-es")):
            h = i.get(f"{lang}_held") if isinstance(i, dict) else None
            if isinstance(h, dict) and str(h.get("why") or "").strip() and h.get("slot"):
                out[(i.get("slug"), i.get("item", "short"), plat)] = h
    return out


def held_on_purpose(r, kind, holds):
    """The queue hold that explains a NOT PUBLIC result, or None: only a private video with no publish time
    ("unscheduled"), only for the exact slot the hold took it off. Anything else YouTube shows is reported as before."""
    h = holds.get((r.get("slug"), r.get("item", "short"), r.get("platform")))
    if kind != "unscheduled" or not h:
        return None
    try:
        same = _when(tuple(h["slot"])) == _when(tuple(r.get("publish") or ()))
    except (TypeError, ValueError):
        return None
    return h if same else None


def verify(now=None, fix=False):
    """Directive section 6: never report a video as published without checking the platform. SCHEDULED videos whose
    slot passed are looked up on YouTube; public ones become PUBLISHED. Not public: diagnosed from YouTube's fields;
    with fix=True ONLY the safe correction runs (a processed, gate-approved video still private 10+ minutes after its
    publish time is made public, then read back). Every result is appended to content/learn/publish-verify.jsonl.
    Returns report lines."""
    from .youtube_upload import req, token
    d, now = _load_store(), now or dt.datetime.now(ET)
    due = {k: r for k, r in d.items() if r.get("platform") in ("youtube-en", "youtube-es") and r.get("state") == "SCHEDULED"
           and r.get("video_id") and (_when(r.get("publish")) or now) <= now}
    lines = []
    for k in [k for k, r in due.items() if not _VIDEO_ID.fullmatch(str(r["video_id"]))]:
        # Dec 22 (audit PC-3): a video_id that isn't a YouTube id (a placeholder) made the whole lookup crash for both
        # channels; it is reported and left alone, the other videos are still verified
        r = due.pop(k)
        lines.append(f"! BAD VIDEO ID {r['video_id']!r} on {k}: not a YouTube id; check the channel and fix the record "
                     f"by hand (approvals.json)")
        with open(VERIFY_LOG, "a") as fh:
            fh.write(json.dumps({"at": now.isoformat()[:16], "platform": r.get("platform"), "video": r["video_id"],
                                 "title": r.get("title"), "result": "BAD VIDEO ID"}, ensure_ascii=False) + "\n")
    if not due:
        return lines
    live, toks = {}, {}
    for plat in ("youtube-en", "youtube-es"):  # each channel is read with its own key (Nov 28: Spanish was skipped)
        ids = ",".join(r["video_id"] for r in due.values() if r.get("platform") == plat)
        if not ids:
            continue
        if plat == "youtube-es":
            from . import youtube_es as y
            tok = y.token_for(y.config().get("vice-replay-es", {}).get("channel_id"), y.ENV)
        else:
            tok = token()
        res, _ = req("GET", f"https://youtube.googleapis.com/youtube/v3/videos?part=status,snippet&id={ids}", tok)
        live.update({v["id"]: v for v in res.get("items", [])})
        toks[plat] = tok
    holds, by_design, public = queue_holds(), [], {}
    for k, r in due.items():
        v = live.get(r["video_id"])
        status = (v or {}).get("status", {}).get("privacyStatus")
        entry = {"at": now.isoformat()[:16], "platform": r.get("platform"), "video": r["video_id"], "title": r.get("title"),
                 "slot": " ".join(r.get("publish") or [])}
        if status != "public":
            kind, why = diagnose(v, now)
            hold = held_on_purpose(r, kind, holds)
            if hold:
                # Dec 23 (upgrade scan round 2 GH-6): taken off its slot on purpose (approved_queue *_held) and YouTube
                # confirms it is private with no publish time: one summary line, no NOT PUBLIC line or log row every
                # run, and the record is left exactly as it is (only YouTube's own answer can change it)
                by_design.append(f"{r['video_id']} ({str(hold.get('why'))[:70]})")
                continue
            entry.update(result="NOT PUBLIC", kind=kind, why=why)
            hold = recovery_hold(r, v, now) if fix and kind == "missed-schedule" else None
            if hold:
                entry.update(fix_refused=hold)
            if fix and kind == "missed-schedule" and not hold:
                tok = toks[r["platform"]]
                body = {"id": r["video_id"], "status": {kk: vv for kk, vv in v["status"].items() if kk not in _STATUS_READ_ONLY}}
                body["status"]["privacyStatus"] = "public"
                req("PUT", "https://youtube.googleapis.com/youtube/v3/videos?part=status", tok, body)
                back, _ = req("GET", f"https://youtube.googleapis.com/youtube/v3/videos?part=status&id={r['video_id']}", tok)
                status = ((back.get("items") or [{}])[0].get("status") or {}).get("privacyStatus")
                entry.update(fix="made public (missed schedule)", after=status)
        if status == "public":
            public[k] = r["video_id"]
            entry["result"] = "PUBLIC" if "fix" not in entry else "PUBLIC after fix"
            lines.append(f"PUBLISHED {r['publish'][0]} {r['publish'][1]} ET  https://youtube.com/shorts/{r['video_id']}  "
                         f"{r.get('title')}" + ("  (fixed: missed schedule, made public)" if "fix" in entry else ""))
        else:
            lines.append(f"! NOT PUBLIC ({entry.get('kind')}): {r.get('title')} ({r['video_id']}): {entry.get('why')}"
                         + (f"; not fixed: {entry['fix_refused']}" if entry.get("fix_refused") else ""))
        with open(VERIFY_LOG, "a") as fh:
            fh.write(json.dumps(entry, ensure_ascii=False) + "\n")
    if by_design:
        lines.append(f"{len(by_design)} held private by design (approved_queue.json en_held/es_held; YouTube: private, no "
                     f"publish time): {'; '.join(by_design)}: not public on purpose, record unchanged")
    try:
        _save_public(public, now)
    except Blocked as e:  # damaged while YouTube was asked: keep the report, the next run records it
        lines.append(f"! gate records not updated: {e}")
    return lines


@_store_lock()
def _save_public(public, now):
    """Dec 27 (F8): verify saved the copy it had loaded before asking YouTube, which erased an upload recorded in
    between. `public` = {key: video_id}: only those records change, in the store as it is now, and only while they are
    still SCHEDULED with that video."""
    d = _load_store() if public else {}
    recs = [d[k] for k, vid in public.items() if (d.get(k) or {}).get("state") == "SCHEDULED" and d[k].get("video_id") == vid]
    for r in recs:
        transition(r, "PUBLISHED", "verified public on YouTube")
        r["published_verified"] = now.strftime("%Y-%m-%d %H:%M ET")
    if recs:
        _save(d)


def unbooked_near(slug, item, platform, at, today=None, queue=None):
    """Dec 23 (upgrade scan round 2 GH-1): why the evaluate command must not write a record at `at`, or ''. A Short
    evaluated at a real slot (less than reserve.PARK_DAYS days ahead, or passed) that its item doesn't hold in
    approved_queue.json is a stray: approved, it counts toward that day's 2-a-day cap and the manual uploaders can send
    it. `--at now` (its own NOW_WINDOW), a record with no slot, long videos (item main) and other platforms are left to
    the gate as before. Calendar days in ET, so the parking slot itself (exactly PARK_DAYS ahead) is allowed."""
    if at in (None, "now") or item == "main" or platform not in ("youtube-en", "youtube-es"):
        return ""
    from . import reserve
    try:
        slot = reserve.norm_slot(at)
    except (TypeError, ValueError):
        return ""  # evaluate() itself refuses a slot that doesn't parse
    today = today or dt.datetime.now(ET).date()
    days = (dt.date.fromisoformat(slot[0]) - today).days
    if days >= reserve.PARK_DAYS:
        return ""
    if queue is None:
        try:
            queue = json.loads(QUEUE.read_text())
        except (OSError, ValueError):
            queue = {}
    lang = "es" if platform == "youtube-es" else "en"
    for i in queue.get("items") or []:
        if i.get("slug") == slug and i.get("item", "short") == item and i.get(lang):
            try:
                if reserve.norm_slot(i[lang]) == slot:
                    return ""
            except (TypeError, ValueError):
                continue
    # Dec 23 (round 2 review): a passed slot read "that slot is -3 day(s) away"
    when = (f"slot has passed ({slot[0]})" if days < 0 else f"slot is {days} day(s) away (under {reserve.PARK_DAYS})")
    return (f"{slug} ({item}) does not hold the {lang.upper()} slot {slot[0]} {slot[1]} in approved_queue.json, and that "
            f"{when}")


def stamp_factcheck(ep_path, note):
    """Record that the episode's facts were re-checked today against its sources (condition 1)."""
    slug = json.loads(Path(ep_path).read_text())["slug"]
    d = _load(FACTS)
    d[slug] = {"date": dt.datetime.now(ET).date().isoformat(), "note": note[:300]}
    _save(d, FACTS)


def main():
    try:
        _main()
    except Blocked as e:  # Dec 27 (F4): a damaged approvals.json is one line in every command, never a traceback
        sys.exit(f"BLOCKED: {e}")


def _main():
    from . import decisions
    decisions.loaded()  # owner Nov 30: every scheduled job loads the versioned decisions (prints one line)
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["evaluate", "factcheck", "tests", "status", "pause", "resume", "verify", "reconcile"])
    ap.add_argument("--fix", action="store_true", help="verify: apply the one safe correction (missed schedule -> public)")
    ap.add_argument("target", nargs="?")
    ap.add_argument("--item", default="short")
    ap.add_argument("--platform", default="youtube-en")
    ap.add_argument("--at", help='"YYYY-MM-DD H:MM AM" (ET) or "now"')
    ap.add_argument("--note", default="")
    a = ap.parse_args()
    if a.cmd == "evaluate":
        at = "now" if a.at == "now" else (tuple(a.at.split(" ", 1)) if a.at else None)
        slug = json.loads(Path(a.target).read_text())["slug"]
        if at is None:  # Dec 6: a diagnostic evaluate without --at erased the booked slot (lesson L-evaluate-keeps-slot)
            booked = (_load_store().get(key_of(slug, a.item, a.platform)) or {}).get("publish")
            if isinstance(booked, list) and len(booked) == 2:
                at = tuple(booked)
                print(f"no --at: evaluating at the record's slot {booked[0]} {booked[1]}")
        stray = unbooked_near(slug, a.item, a.platform, at)
        if stray:
            # Dec 23 (upgrade scan round 2 GH-1): 16 unbooked reserve records sat on real Dec 28-Jan 1 slots; one
            # diagnostic evaluate near the slot could approve one there (the Dec 21 CAP-1 hold). A dry run instead:
            # the same checks, nothing written to approvals.json, exit 1
            block, review, _ = checks(a.target, a.item, a.platform, at)
            verdict = "BLOCKED" if block else "NEEDS_REVIEW" if review else "AUTO_APPROVED"
            print(f"DRY RUN: {stray}. Nothing written; the gate would say {verdict}")
            for x in block + review:
                print("  -", x)
            lang = "es" if a.platform == "youtube-es" else "en"
            sys.exit(f"not evaluated at a slot the item doesn't hold: book it first (approved_queue.json, or python -m "
                     f"studio.reserve place {slug} --lang {lang} --slot \"<slot>\"), or for an unbooked reserve use its "
                     f"parking slot: python -m studio.reserve parking {slug} --lang {lang}")
        try:
            r = evaluate(a.target, a.item, a.platform, at)
        except Blocked as e:
            sys.exit(f"BLOCKED: {e}")
        print(f"{r['state']}: {r['slug']} ({r['item']}) {r.get('publish')}  {r.get('title')}")
        for x in r.get("blockers", []) + r.get("reviews", []):
            print("  -", x)
    elif a.cmd == "factcheck":
        if not a.note.strip():
            sys.exit("say what was re-checked (--note)")
        stamp_factcheck(a.target, a.note)
        print(f"facts re-checked today: {a.target}")
    elif a.cmd == "tests":
        ok, tail = run_tests()
        print(("PASSED: " if ok else "FAILED: ") + tail)
        sys.exit(0 if ok else 1)
    elif a.cmd == "verify":
        for line in verify(fix=a.fix) or ["nothing due to verify"]:
            print(line)
    elif a.cmd == "reconcile":  # Dec 22 (audit PC-2): asks the platform; never uploads
        if not a.target:
            sys.exit("give the episode: python -m studio.approvals reconcile episodes/<slug>.json --platform youtube-en")
        print(reconcile_live(a.target, a.item, a.platform))
    elif a.cmd == "pause":
        _set_cfg(a.platform, on=False, paused_reason=a.target or "paused by hand")
        print(f"auto-publishing paused ({a.platform})")
    elif a.cmd == "resume":
        _set_cfg(a.platform, on=True, paused_reason=None, consecutive_failures=0)
        print(f"auto-publishing on ({a.platform})")
    else:
        for pf in ("youtube-en", "youtube-es"):
            cfg = auto_cfg(pf)
            print(f"auto-publishing {pf}: {'ON' if cfg['on'] else 'PAUSED: ' + str(cfg['paused_reason'])}, "
                  f"{cfg_line(cfg)}")
        for k, r in sorted(_load_store().items(), key=lambda kv: str(kv[1].get("publish"))):
            print(f"{r.get('state', '?'):14} {k:52} {r.get('publish')}  {(r.get('title') or '')[:50]}")
            for x in (r.get("blockers") or []) + (r.get("reviews") or []):
                print(f"{'':16}- {x[:110]}")


if __name__ == "__main__":
    # Dec 27: run the imported module, not this second copy of it: longform and the uploaders raise studio.approvals.Blocked,
    # which the copy's `except Blocked` doesn't know (a long video's evaluate ended in a traceback)
    from studio import approvals
    approvals.main()
