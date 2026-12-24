"""Watch readout (Dec 24; docs/EXPERIMENT-BACKLOG.md B3 "music bed on vs off" and B4 "how-to structure"): REPORT-ONLY,
free and offline (no network, no YouTube API). The measurement the Dec 23 verifiers asked for before ANY retention
claim about the fun-to-watch renderer change ("sound": 2 / "look": 2, content/episode-format.md "Fun to watch").

    python -m studio.watchreadout                  # both channels, printed
    python -m studio.watchreadout --lang es        # one channel
    python -m studio.watchreadout --save           # + content/learn/watch-readout.json + watch-readout.md
    python -m studio.watchreadout --json           # the whole readout as JSON
    python -m studio.watchreadout --help           # this text; changes nothing

Who is measured: every PUBLISHED Short in content/learn/uploads.json (English) / uploads-es.json (Spanish), each
language on its own, with its episodes/<slug>.json. Publish time: the YouTube publish time in growth-audit.json, else
the gate record's or the queue's slot (studio.howto), else the registry's publish_at, else content/learn/channel.json;
unknown = not measured (listed). Scheduled, retired (never public) and repeat uploads are left out.

Groups:
* sound plan of the PUBLISHED render: silent ("music": "none"), bed-on (the old mix with the music bed), sound-2
  ("sound": 2: voice levelled before the bed, tonal reveal hits, bar-aligned bed). sound-2 with nothing published
  yet reads "no data yet", never 0;
* look: look-1 (the old look) vs look-2 ("look": 2);
* How-Tos (studio.howto.is_howto) by length band and by sound plan;
* fair pairs: silent vs bed-on, sound-2 vs bed-on, sound-2 vs silent: same category (studio.mix), same length band,
  published at most 14 days apart, nearest first, each Short in at most one pair per pairing.
The keys of the published render come from the episode as committed before the publish time (git), because one
episode file serves both languages and can get the keys later for the OTHER language's re-render (Dec 23 worklist:
a published Spanish Short whose English twin is re-rendered with sound 2). Without that copy: the episode file now,
unless it carries sound/look 2 and the Short was published by Dec 23 (then "unknown", in no group). A Short published
by Dec 23 always counts as an old-engine render (the plans were released that night).

Metrics, at matched ages only:
* views at 24 h / 72 h / 7 d: studio.expreadout.measure on content/learn/history.jsonl WITHOUT Analytics (our
  snapshots, exact across a flat gap); an empty cell keeps its reason;
* English: average % viewed, still watching at 7 s (% of starting viewers, over 100 = rewatches), the 4-7 s drop and
  end kept, from content/learn/retention.json. retention.json holds each video's average over its life so far, not
  per age, so only Shorts at least 7 days old when it was written count (their first week is complete; each group
  shows the median age);
* Spanish: average % viewed only, from the window averages in content/learn/analytics-es.json (same 7-day rule): there
  is no per-second Spanish curve, so still watching at 7 s, the 4-7 s drop and end kept are n/a;
* "vs length fit": the % viewed residual against that language's least-squares line of % viewed by length, fitted on
  measured lengths only (YouTube's duration in retention.json, else the gate record's duration in approvals.json);
  a length derived from the averages themselves is used for the length band only;
* a 0-9 view video's retention is n/a (studio.growth rule); missing data is n/a (null), never 0.
Rules: n < 5 = preliminary; a group difference is a reading, never a cause (topic, length, slot and date move
together); Dec 23 straddle rule (docs/EXPERIMENT-BACKLOG.md): a pair or comparison whose renders differ in sound/look
keys, or in a known renderer code hash (the render's .inputs.json "engine", only while the render is on disk), is
flagged STRADDLE.
"""
import datetime as dt
import json
import os
import statistics
import subprocess
import sys
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parent.parent
LEARN = ROOT / "content" / "learn"
EPISODES = ROOT / "episodes"
OUT_JSON = LEARN / "watch-readout.json"
OUT_MD = LEARN / "watch-readout.md"
ET = ZoneInfo("America/New_York")
PT = ZoneInfo("America/Los_Angeles")  # YouTube Analytics days
LANGS = ("en", "es")
REGISTRY = {"en": "uploads.json", "es": "uploads-es.json"}
CHANGE_DAY = dt.date(2026, 12, 23)  # the renderer gained "sound": 2 / "look": 2 that night (ET)
AGES = (24, 72, 168)
AGE_LABEL = {24: "24h", 72: "72h", 168: "7d"}
PRELIM_N = 5
RET_MIN_AGE_D = 7
MIN_VIEWS = 10
PAIR_GAP_D = 14
SOUND_PLANS = ("silent", "bed-on", "sound-2")
LOOKS = ("look-1", "look-2")
PAIRINGS = (("silent", "bed-on"), ("sound-2", "bed-on"), ("sound-2", "silent"))
NOT_SHORTS = {"main", "short-repeat"}
NA = "n/a"
DERIVED = "derived"
RETENTION_KEYS = ("pct_viewed", "resid", "at_7s", "drop_4_7", "end_kept")
NO_ANALYTICS_NOTE = "(this readout reads no YouTube Analytics)"

USAGE = """usage: python -m studio.watchreadout [--lang en|es] [--save] [--json]
  report-only, offline readout of published Shorts by sound plan (silent / bed-on / sound-2), look and How-To length
  at matched ages; --save writes content/learn/watch-readout.json + watch-readout.md; -h/--help prints this and
  changes nothing (docs/EXPERIMENT-BACKLOG.md B3/B4)"""


def _read(path, default):
    try:
        return json.loads(Path(path).read_text())
    except (OSError, ValueError):
        return default


def _num(v):
    return v if isinstance(v, (int, float)) and not isinstance(v, bool) else None


def _med(xs):
    xs = [x for x in xs if _num(x) is not None]
    return round(statistics.median(xs), 1) if xs else None


def _cell(v):
    return NA if v is None else v


# ---- what the published render was ---------------------------------------------------------------------------------

def plan_of(keys):
    """(sound plan, look) for an episode's render keys."""
    sound = "silent" if keys.get("music") == "none" else "sound-2" if keys.get("sound") == 2 else "bed-on"
    return sound, ("look-2" if keys.get("look") == 2 else "look-1")


def git_episode(slug, before, root=None):
    """The episode file as last committed before `before` (git), or (None, why). Read-only, local."""
    root = Path(root or ROOT)
    rel = f"episodes/{slug}.json"
    try:
        log = subprocess.run(["git", "-C", str(root), "log", "-1", f"--before={before.isoformat()}", "--format=%h %cI",
                              "--", rel], capture_output=True, text=True, timeout=20)
        line = log.stdout.strip()
        if log.returncode or not line:
            return None, "no git copy before publishing"
        rev, when = line.split(" ", 1)
        show = subprocess.run(["git", "-C", str(root), "show", f"{rev}:{rel}"], capture_output=True, text=True, timeout=20)
        ep = json.loads(show.stdout) if not show.returncode else None
    except (OSError, ValueError, subprocess.SubprocessError):
        return None, "git unavailable"
    if not isinstance(ep, dict):
        return None, "git copy unreadable"
    return ep, f"episode as committed before publishing (git {rev}, {when[:10]})"


def _has_plan(ep):
    return ep.get("sound") == 2 or ep.get("look") == 2


def render_keys(published, current, history):
    """({music, sfx, sound, look} of the published render, where from) or (None, why unknown).

    Order: the episode as last committed before publishing (git); with no such copy, the file now when it carries no
    sound/look keys (or when the Short was published after the change: a new scaffold writes them at creation). Unknown
    (in no group): a Short published by the change day whose file now has the keys and no earlier copy (its music key
    may have changed with them), and a later Short whose keys are in the file now but not in its pre-publish commit
    (committed after publishing: the published render may or may not have had them)."""
    pre = published.astimezone(ET).date() <= CHANGE_DAY
    hist, why = history() if history else (None, "git not read")
    if isinstance(hist, dict):
        if not pre and _has_plan(current) and not _has_plan(hist):
            return None, (f"unknown: sound/look keys are in the episode now but not in its last commit before "
                          f"publishing ({why}); the published render may not have had them")
        src, base = why, hist
    elif not _has_plan(current):
        src, base = f"episode file now (no sound/look keys; {why})", current
    elif not pre:
        src, base = f"episode file now ({why}; a new scaffold carries its keys from the start)", current
    else:
        return None, (f"unknown: the episode got sound/look keys after this Short was published by "
                      f"{CHANGE_DAY:%b} {CHANGE_DAY.day}, and its earlier music key can't be read ({why})")
    keys = {k: base.get(k) for k in ("music", "sfx", "sound", "look")}
    if pre:  # rendered before the plans existed: whatever the file says, an old-engine render
        keys["sound"] = keys["look"] = None
        src += f"; published by {CHANGE_DAY:%b} {CHANGE_DAY.day}: old engine"
    return keys, src


def video_name(slug, item, lang):
    stem = f"{slug}-short" if item == "short" else f"{slug}-short-{item}"
    return stem + ("-es" if lang == "es" else "") + ".mp4"


def engine_code(slug, item, lang, published, output=None):
    """The renderer code hash of the published render while it is still on disk (output/ renders are deleted 2 days
    after upload): the .inputs.json "engine" record, only when written before the publish time; else None."""
    man = Path(output or ROOT / "output") / slug / video_name(slug, item, lang).replace(".mp4", ".inputs.json")
    try:
        if dt.datetime.fromtimestamp(man.stat().st_mtime, dt.timezone.utc) > published:
            return None  # re-rendered after publishing: not the file that went up
        eng = json.loads(man.read_text()).get("engine")
    except (OSError, ValueError, AttributeError):
        return None
    return str(eng["code"])[:12] if isinstance(eng, dict) and eng.get("code") else None


# ---- measurements ---------------------------------------------------------------------------------------------------

def band(length):
    if _num(length) is None or length <= 0:
        return None
    return "<15 s" if length < 15 else "15-20 s" if length <= 20 else "21-29 s" if length < 30 else "30 s+"


def retention_source(lang, learn=None):
    """(rows by video id, as-of datetime or None, label) for one language."""
    learn = Path(learn or LEARN)
    if lang == "en":
        f = learn / "retention.json"
        rows = _read(f, [])
        idx = {r.get("id"): r for r in rows if isinstance(r, dict) and r.get("id")} if isinstance(rows, list) else {}
        try:
            at = dt.datetime.fromtimestamp(f.stat().st_mtime, dt.timezone.utc)
        except OSError:
            at = None
        return idx, at, "content/learn/retention.json (lifetime averages + per-second curves)"
    doc = _read(learn / "analytics-es.json", {})
    rows = doc.get("videos") if isinstance(doc, dict) else None
    idx = {r.get("video"): r for r in rows or [] if isinstance(r, dict) and r.get("video")}
    try:  # the window's last PT day, complete at its end
        at = dt.datetime.combine(dt.date.fromisoformat(str(doc.get("to"))) + dt.timedelta(days=1), dt.time(), PT)
    except (ValueError, TypeError, AttributeError):
        at = None
    window = f"{doc.get('from')} to {doc.get('to')}" if isinstance(doc, dict) and doc.get("to") else "window unknown"
    return idx, at, f"content/learn/analytics-es.json (window averages {window}; no per-second curve)"


def length_of(lang, rec, audit_row, gate=None):
    """(seconds, source): English retention.json length_sec (YouTube's duration), else the gate record's duration of
    the evaluated file (approvals.json), else derived from an average view duration and % viewed (studio.growth.patterns
    rule, about +-2 s; DERIVED lengths never enter the length fit)."""
    if lang == "en" and isinstance(rec, dict) and _num(rec.get("length_sec")):
        return float(rec["length_sec"]), "retention.json length"
    if isinstance(gate, dict) and _num(gate.get("duration")):
        return round(float(gate["duration"]), 1), "gate record duration"
    for row, sec_k, pct_k, label in ((rec, "averageViewDuration", "averageViewPercentage", "analytics-es.json"),
                                     (rec, "avg_sec", "avg_pct", "retention.json"),
                                     (audit_row, "avg_sec", "avg_pct", "growth-audit.json")):
        if isinstance(row, dict) and _num(row.get(sec_k)) and _num(row.get(pct_k)):
            return round(row[sec_k] * 100 / row[pct_k]), f"{DERIVED} from {label} averages (+-2 s)"
    return None, "unknown"


def retention_of(lang, rec, published, at):
    """Retention cells for one Short (None = n/a) + a status when nothing could be read."""
    out = {k: None for k in RETENTION_KEYS}
    out["age_d"] = None
    if not isinstance(rec, dict):
        out["status"] = "no retention row"
        return out
    if at is None:
        out["status"] = "retention file date unknown"
        return out
    age = (at - published).total_seconds() / 86400
    out["age_d"] = round(age, 1)
    if age < RET_MIN_AGE_D:
        out["status"] = f"younger than {RET_MIN_AGE_D} d when the retention data was read"
        return out
    views = _num(rec.get("views"))
    if views is None or views < MIN_VIEWS:
        out["status"] = f"under {MIN_VIEWS} views: retention is noise, not 0"
        return out
    out["pct_viewed"] = _num(rec.get("avg_pct" if lang == "en" else "averageViewPercentage"))
    if lang == "en":
        secs = rec.get("per_second") if isinstance(rec.get("per_second"), list) else None
        if secs and len(secs) > 7 and all(_num(s) is not None for s in secs[4:8]):
            out["at_7s"] = secs[7]
            out["drop_4_7"] = secs[4] - secs[7]
        out["end_kept"] = _num(rec.get("end_kept_pct"))
    return out


def views_of(vid, published, now, snaps):
    """{age label: {"views": n or None, "status": why empty}} from our snapshots only (no Analytics)."""
    from . import expreadout
    ages = expreadout.measure(vid, published, now, snaps=snaps, analytics=None)
    out = {}
    for h in AGES:
        x = ages.get(h) or {}
        v = _num(x.get("views"))
        cell = {"views": v}
        if v is None:
            why = str(x.get("status") or x.get("views_status") or "unavailable")
            cell["status"] = why.replace(" and this run has no YouTube Analytics (--offline)", f" {NO_ANALYTICS_NOTE}") \
                .replace("(--offline)", NO_ANALYTICS_NOTE)
        out[AGE_LABEL[h]] = cell
    return out


def length_fit(rows):
    """% viewed against length (least squares) over one language's Shorts with a measured length (never a length derived
    from the same averages) and a % viewed; None below 3 Shorts or a single length."""
    pts = [(r["length"], r["retention"]["pct_viewed"]) for r in rows
           if _num(r.get("length")) is not None and not str(r.get("length_from", "")).startswith(DERIVED)
           and _num(r["retention"].get("pct_viewed")) is not None]
    if len(pts) < 3 or len({x for x, _ in pts}) < 2:
        return None
    slope, intercept = statistics.linear_regression([x for x, _ in pts], [y for _, y in pts])
    return {"n": len(pts), "slope_pts_per_s": round(slope, 3), "intercept": round(intercept, 2)}


# ---- groups, comparisons, pairs ------------------------------------------------------------------------------------

def _reading(n, what):
    return f"{what}: preliminary (n={n} < {PRELIM_N})" if n < PRELIM_N else f"{what}: n={n}"


def summary(rows):
    if not rows:
        return {"n": 0, "reading": "no data yet"}
    views = {}
    for lab in AGE_LABEL.values():
        xs = [r["views"][lab]["views"] for r in rows if r["views"][lab]["views"] is not None]
        views[lab] = {"median": _med(xs), "n": len(xs)}
    ret = {}
    for k in RETENTION_KEYS:
        xs = [r["retention"][k] for r in rows if _num(r["retention"].get(k)) is not None]
        ret[k] = {"median": _med(xs), "n": len(xs)}
    n_matched = sum(1 for r in rows if all(r["views"][lab]["views"] is not None for lab in ("72h", "7d")))
    sides = sorted({r["side"] for r in rows})
    return {"n": len(rows), "n_matched": n_matched, "views": views, "retention": ret,
            "retention_median_age_d": _med([r["retention"]["age_d"] for r in rows
                                            if r["retention"].get("pct_viewed") is not None]),
            "sides": sides, "mixed_sides": len(sides) > 1,
            "reading": "; ".join([_reading(n_matched, "views (72 h + 7 d)"),
                                  _reading(ret["pct_viewed"]["n"], "% viewed")])}


def _straddle(rows_a, rows_b):
    """Why two sets of renders straddle the Dec 23 change, or None."""
    keys = {(r["keys"].get("sound"), r["keys"].get("look")) for r in rows_a + rows_b}
    codes = {r["engine"] for r in rows_a + rows_b if r.get("engine")}
    why = []
    if len(keys) > 1:
        why.append("renders differ in sound/look keys")
    if len(codes) > 1:
        why.append("renders differ in renderer code hash")
    return "STRADDLE: " + " and ".join(why) + " (Dec 23 renderer change)" if why else None


def compare(name_a, rows_a, name_b, rows_b):
    """Group a next to group b at the same ages: views as a ratio of medians, retention as differences in points."""
    if not rows_a or not rows_b:
        return {"a": name_a, "b": name_b, "result": "no data yet" + (f" ({name_a}: none published)" if not rows_a else
                                                                       f" ({name_b}: none published)")}
    sa, sb = summary(rows_a), summary(rows_b)
    out = {"a": name_a, "b": name_b, "n_a": sa["n"], "n_b": sb["n"]}
    for lab in AGE_LABEL.values():
        x, y = sa["views"][lab]["median"], sb["views"][lab]["median"]
        out[f"views_ratio_{lab}"] = round(x / y, 2) if x is not None and y else None
    for k in RETENTION_KEYS:
        x, y = sa["retention"][k]["median"], sb["retention"][k]["median"]
        out[f"{k}_diff"] = round(x - y, 1) if x is not None and y is not None else None
    out["straddle"] = _straddle(rows_a, rows_b)
    out["reading"] = (f"{'preliminary' if min(sa['n_matched'], sb['n_matched']) < PRELIM_N else 'reading'} "
                      f"(views matched {sa['n_matched']} vs {sb['n_matched']}; % viewed "
                      f"{sa['retention']['pct_viewed']['n']} vs {sb['retention']['pct_viewed']['n']}); not a cause")
    return out


def pairs(rows_a, rows_b, gap_d=PAIR_GAP_D):
    """Fair pairs: same category and length band, at most `gap_d` days apart, nearest first, each Short once."""
    def ok(r):
        return r.get("band") and r.get("category")
    cand = sorted(((abs((a["_at"] - b["_at"]).total_seconds()) / 86400, i, j) for i, a in enumerate(rows_a) if ok(a)
                   for j, b in enumerate(rows_b) if ok(b) and a["band"] == b["band"] and a["category"] == b["category"]),
                  key=lambda t: (t[0], t[1], t[2]))
    used_a, used_b, out = set(), set(), []
    for gap, i, j in cand:
        if gap > gap_d or i in used_a or j in used_b:
            continue
        used_a.add(i)
        used_b.add(j)
        a, b = rows_a[i], rows_b[j]
        p = {"a": a["slug"], "b": b["slug"], "category": a["category"], "band": a["band"], "gap_d": round(gap, 1)}
        for lab in ("72h", "7d"):
            x, y = a["views"][lab]["views"], b["views"][lab]["views"]
            p[f"views_{lab}"] = [x, y]
            p[f"views_ratio_{lab}"] = round(x / y, 2) if x is not None and y else None
        for k in ("pct_viewed", "at_7s", "end_kept", "resid"):
            x, y = a["retention"][k], b["retention"][k]
            p[f"{k}_diff"] = round(x - y, 1) if x is not None and y is not None else None
        p["straddle"] = _straddle([a], [b])
        out.append(p)
    return sorted(out, key=lambda p: (p["category"], p["band"], p["a"]))


def pair_summary(ps):
    if not ps:
        return {"n": 0, "reading": "no data yet"}
    out = {"n": len(ps), "straddles": sum(1 for p in ps if p["straddle"])}
    for k in ("views_ratio_72h", "views_ratio_7d", "pct_viewed_diff", "at_7s_diff", "end_kept_diff", "resid_diff"):
        xs = [p[k] for p in ps if p[k] is not None]
        out[k] = {"median": round(statistics.median(xs), 2 if k.startswith("views") else 1) if xs else None,
                  "n": len(xs)}
    n = min(out["views_ratio_72h"]["n"], out["pct_viewed_diff"]["n"])
    out["reading"] = (f"preliminary (n={n} < {PRELIM_N} pairs with both views and % viewed)" if n < PRELIM_N
                      else f"n={n} pairs: a reading, not a cause")
    return out


# ---- the readout ---------------------------------------------------------------------------------------------------

def _published(vid, slug, lang, u, audit_by_id, approvals, queue, channel_videos):
    from . import howto
    at, src = howto._published_at(vid, slug, lang, audit_by_id, approvals, queue)
    if at is not None:
        return at, src
    for raw, label in ((u.get("publish_at"), "registry publish_at"),
                       ((channel_videos.get(vid) or {}).get("published"), "content/learn/channel.json")):
        if raw:
            try:
                t = dt.datetime.fromisoformat(str(raw).replace("Z", "+00:00"))
                return (t if t.tzinfo else t.replace(tzinfo=dt.timezone.utc)).astimezone(ET), label
            except ValueError:
                continue
    return None, src


def collect(lang, now, snaps, learn, episodes, config, history, output):
    from . import howto, mix
    reg = _read(learn / REGISTRY[lang], {})
    audit = _read(learn / "growth-audit.json", {})
    a_lang = audit.get(lang) if isinstance(audit, dict) and isinstance(audit.get(lang), dict) else {}
    audit_by_id = {s.get("id"): s for s in a_lang.get("shorts") or [] if isinstance(s, dict)}
    approvals = _read(learn / "approvals.json", {})
    queue = _read(learn / "approved_queue.json", {"items": []})
    chan = _read(learn / "channel.json", {}) if lang == "en" else {}
    channel_videos = {v.get("id"): v for v in (chan.get("videos") or []) if isinstance(v, dict)} if isinstance(chan, dict) else {}
    ret_idx, ret_at, ret_label = retention_source(lang, learn)
    rows, skipped, cache = [], [], {}
    for vid, u in (reg if isinstance(reg, dict) else {}).items():
        if not isinstance(u, dict) or not u.get("slug"):
            continue
        slug, item = u["slug"], u.get("item", "short")
        if item in NOT_SHORTS or str(item).startswith("long") or u.get("kind") == "long":
            continue
        ep = _read(Path(episodes) / f"{slug}.json", None)
        if not isinstance(ep, dict):
            skipped.append({"video": vid, "slug": slug, "why": "episode file missing"})
            continue
        if item != "short" and item not in {s.get("id") for s in ep.get("shorts") or [] if isinstance(s, dict)}:
            continue  # not a Short of this episode (tips video, long form)
        if u.get("retired"):
            skipped.append({"video": vid, "slug": slug, "why": "retired before going public"})
            continue
        at, src = _published(vid, slug, lang, u, audit_by_id, approvals, queue, channel_videos)
        if at is None:
            skipped.append({"video": vid, "slug": slug, "why": src})
            continue
        if at > now:
            skipped.append({"video": vid, "slug": slug, "why": f"scheduled for {at:%Y-%m-%d %I:%M %p} ET"})
            continue
        key = (slug, at)
        if key not in cache:
            cache[key] = render_keys(at, ep, (lambda s=slug, t=at: history(s, t)) if history else None)
        keys, keys_src = cache[key]
        if keys is None:
            skipped.append({"video": vid, "slug": slug, "why": keys_src})
            continue
        sound, look = plan_of(keys)
        rec = ret_idx.get(vid)
        length, length_src = length_of(lang, rec, audit_by_id.get(vid), approvals.get(f"{slug}:{item}:youtube-{lang}"))
        rows.append({"video": vid, "slug": slug, "item": item, "title": u.get("title"),
                     "published": at.isoformat(timespec="minutes"), "published_from": src,
                     "hidden": bool(u.get("hidden")), "howto": howto.is_howto(ep, config),
                     "category": mix.category(ep), "sound": sound, "look": look, "keys": keys, "keys_from": keys_src,
                     "side": "after" if keys.get("sound") == 2 or keys.get("look") == 2 else "before",
                     "engine": engine_code(slug, item, lang, at, output), "length": length, "length_from": length_src,
                     "band": band(length), "views": views_of(vid, at, now, snaps),
                     "retention": retention_of(lang, rec, at, ret_at), "_at": at})
    fit = length_fit(rows)
    for r in rows:
        p = r["retention"]["pct_viewed"]
        r["retention"]["resid"] = (round(p - (fit["slope_pts_per_s"] * r["length"] + fit["intercept"]), 1)
                                   if fit and p is not None and _num(r["length"]) is not None else None)
    return rows, skipped, {"source": ret_label, "as_of": ret_at.isoformat(timespec="minutes") if ret_at else None,
                           "length_fit": fit}


def readout(langs=LANGS, now=None, snaps=None, learn=None, episodes=None, config=None, history=git_episode,
            output=None):
    from . import growth, howto
    now = now or dt.datetime.now(ET)
    now = now if now.tzinfo else now.replace(tzinfo=ET)
    learn = Path(learn or LEARN)
    snaps = growth.snapshots() if snaps is None else snaps
    config = howto._config(config)
    res = {"at": now.isoformat(timespec="minutes"),
           "rule": (f"matched ages 24 h / 72 h / 7 d (views: our snapshots only); retention only for Shorts {RET_MIN_AGE_D} d+ "
                    f"old when the retention data was read; each language alone; n < {PRELIM_N} preliminary; missing "
                    "= null (n/a), never 0; a difference is a reading, never a cause; STRADDLE = renders on both sides "
                    "of the Dec 23 renderer change (sound/look keys or renderer code hash)"),
           "change_day": CHANGE_DAY.isoformat(), "langs": {}}
    for lang in langs:
        rows, skipped, ret = collect(lang, now, snaps, learn, Path(episodes or EPISODES), config, history, output)
        by = lambda key, val, pool=None: [r for r in (rows if pool is None else pool) if r[key] == val]
        howtos = [r for r in rows if r["howto"]]
        bands = sorted({r["band"] or "length n/a" for r in howtos}, key=lambda b: ["<15 s", "15-20 s", "21-29 s", "30 s+",
                                                                                   "length n/a"].index(b))
        blk = {"retention": ret, "published_measured": len(rows), "skipped": skipped,
               "spanish_note": ("Spanish: average % viewed only (analytics-es.json window averages); no per-second "
                                "curve, so still watching at 7 s, the 4-7 s drop and end kept are n/a")
               if lang == "es" else None,
               "sound": {p: summary(by("sound", p)) for p in SOUND_PLANS},
               "look": {lk: summary(by("look", lk)) for lk in LOOKS},
               "howto_length": {b: summary([r for r in howtos if (r["band"] or "length n/a") == b]) for b in bands},
               "howto_sound": {p: summary(by("sound", p, howtos)) for p in SOUND_PLANS},
               "comparisons": [compare(a, by("sound", a), b, by("sound", b)) for a, b in PAIRINGS] +
                              [compare("look-2", by("look", "look-2"), "look-1", by("look", "look-1")),
                               compare("How-To silent", by("sound", "silent", howtos), "How-To bed-on",
                                       by("sound", "bed-on", howtos))],
               "pairs": {}}
        for a, b in PAIRINGS:
            ps = pairs(by("sound", a), by("sound", b))
            blk["pairs"][f"{a} vs {b}"] = {"summary": pair_summary(ps), "pairs": ps}
        for r in rows:
            r.pop("_at", None)
        blk["rows"] = rows
        res["langs"][lang] = blk
    return res


# ---- text + files --------------------------------------------------------------------------------------------------

def _x(v):
    return NA if v is None else f"{v}x"


def _v(cell):
    cell = cell or {}
    return NA if cell.get("median") is None else f"{cell['median']} (n{cell.get('n', 0)})"


def text(res):
    lines = [f"# Watch readout ({res['at']}; studio.watchreadout, report-only)", "", f"Rules: {res['rule']}."]
    for lang, b in res["langs"].items():
        ret = b["retention"]
        lines += ["", f"## {'English' if lang == 'en' else 'Spanish'} channel",
                  f"- Published Shorts measured: {b['published_measured']}; not measured: {len(b['skipped'])} "
                  "(scheduled, retired, publish time or render keys unknown, episode missing)",
                  f"- Retention: {ret['source']}, as of {ret['as_of'] or 'unknown'}"]
        fit = ret["length_fit"]
        lines.append("- Length fit (% viewed by measured length): " + (
            f"{fit['slope_pts_per_s']} pts per second, n={fit['n']}" if isinstance(fit, dict) else
            "n/a (fewer than 3 Shorts with a measured length and % viewed)"))
        if b.get("spanish_note"):
            lines.append(f"- {b['spanish_note']}")
        head = ("| group | n (views matched 72h+7d) | views 24h / 72h / 7d | % viewed | vs length fit | at 7 s | "
                "4-7 s drop | end kept | median age (d) | sides | reading |")
        for title, key in (("Sound plan", "sound"), ("Look", "look"), ("How-Tos by length", "howto_length"),
                           ("How-Tos by sound plan", "howto_sound")):
            lines += ["", f"### {title}", head, "|---|---|---|---|---|---|---|---|---|---|---|"]
            if not b[key]:
                lines.append("| (no published How-To) | 0 | - | - | - | - | - | - | - | - | no data yet |")
            for g, s in b[key].items():
                if not s["n"]:
                    lines.append(f"| {g} | 0 | - | - | - | - | - | - | - | - | no data yet |")
                    continue
                v, r = s["views"], s["retention"]
                lines.append(f"| {g} | {s['n']} ({s['n_matched']}) | {_v(v['24h'])} / {_v(v['72h'])} / {_v(v['7d'])} | "
                             f"{_v(r['pct_viewed'])} | {_v(r['resid'])} | {_v(r['at_7s'])} | {_v(r['drop_4_7'])} | "
                             f"{_v(r['end_kept'])} | {_cell(s['retention_median_age_d'])} | {'+'.join(s['sides'])} | "
                             f"{s['reading']} |")
        lines += ["", "### Comparisons (medians at the same age; views as a ratio, retention in points)"]
        for c in b["comparisons"]:
            if "result" in c:
                lines.append(f"- {c['a']} vs {c['b']}: {c['result']}")
                continue
            lines.append(f"- {c['a']} ({c['n_a']}) vs {c['b']} ({c['n_b']}): views 24h / 72h / 7d "
                         f"{_x(c['views_ratio_24h'])} / {_x(c['views_ratio_72h'])} / {_x(c['views_ratio_7d'])}; "
                         f"% viewed {_cell(c['pct_viewed_diff'])} pts; at 7 s {_cell(c['at_7s_diff'])}; end kept "
                         f"{_cell(c['end_kept_diff'])}; vs length fit {_cell(c['resid_diff'])}; {c['reading']}"
                         + (f"; {c['straddle']}" if c["straddle"] else ""))
        lines += ["", f"### Fair pairs (same category + length band, at most {PAIR_GAP_D} days apart)"]
        for name, p in b["pairs"].items():
            s = p["summary"]
            if not s["n"]:
                lines.append(f"- {name}: no data yet (no pair)")
                continue
            lines.append(f"- {name}: {s['n']} pair(s), {s['straddles']} STRADDLE; median views ratio 72h "
                         f"{_x(s['views_ratio_72h']['median'])} (n{s['views_ratio_72h']['n']}), 7d "
                         f"{_x(s['views_ratio_7d']['median'])} (n{s['views_ratio_7d']['n']}); % viewed "
                         f"{_cell(s['pct_viewed_diff']['median'])} pts (n{s['pct_viewed_diff']['n']}); at 7 s "
                         f"{_cell(s['at_7s_diff']['median'])} (n{s['at_7s_diff']['n']}); {s['reading']}")
            for q in p["pairs"]:
                lines.append(f"  - {q['a']} vs {q['b']} ({q['category']}, {q['band']}, {q['gap_d']} d apart): views 72h "
                             f"{q['views_72h'][0] if q['views_72h'][0] is not None else NA} vs "
                             f"{q['views_72h'][1] if q['views_72h'][1] is not None else NA}; % viewed "
                             f"{_cell(q['pct_viewed_diff'])} pts" + (f"; {q['straddle']}" if q["straddle"] else ""))
    return "\n".join(lines) + "\n"


def _write(path, body):
    tmp = path.with_name(path.name + ".tmp")
    tmp.write_text(body)
    os.replace(tmp, path)


def save(res, json_path=None, md_path=None):
    """Write watch-readout.json + .md; a one-language run keeps the stored other language."""
    json_path, md_path = Path(json_path or OUT_JSON), Path(md_path or OUT_MD)
    old = _read(json_path, {})
    data = json.loads(json.dumps(res, ensure_ascii=False, default=str))
    if isinstance(old, dict) and isinstance(old.get("langs"), dict):
        data["langs"] = {**{k: v for k, v in old["langs"].items() if k not in data["langs"]}, **data["langs"]}
        data["langs"] = {k: data["langs"][k] for k in LANGS if k in data["langs"]}
    _write(json_path, json.dumps(data, ensure_ascii=False, indent=1) + "\n")
    _write(md_path, text(data))
    return data


def parse(argv):
    """(options, None) or (None, exit code). Lesson L-topicscan-help-scans: --help or an unknown option prints the
    usage and exits before anything is read or written."""
    if any(a in ("-h", "--help") for a in argv):
        return None, 0
    opts, rest = {"langs": list(LANGS), "save": False, "json": False}, list(argv)
    while rest:
        a = rest.pop(0)
        if a == "--lang":
            if not rest or rest[0] not in LANGS:
                return None, 2
            opts["langs"] = [rest.pop(0)]
        elif a in ("--save", "--json"):
            opts[a[2:]] = True
        else:
            return None, 2
    return opts, None


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    opts, code = parse(argv)
    if opts is None:
        print(USAGE)
        return code
    res = readout(opts["langs"])
    if opts["save"]:
        res = save(res)
    print(json.dumps(res, ensure_ascii=False, indent=1, default=str) if opts["json"] else text(res))
    if opts["save"]:
        print(f"saved: {OUT_JSON.relative_to(ROOT)} + {OUT_MD.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
