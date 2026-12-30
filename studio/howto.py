"""How-To daily slot: shared definitions (owner Dec 23 "VICE REPLAY - DAILY HOW-TO CONTENT EXPANSION",
decision howto-daily-dec23).

Each channel (English, Spanish) publishes at least one dedicated How-To Short a day at its own How-To slot, in addition
to its 2 routine slots (unchanged). The numbers live in config/channel.json: `auto_publish.howto_slots`,
`auto_publish_es.howto_slots` and the `howto` block (category, per_day, reserve_minimum). Change them there, never here.

Rules every caller follows:
- only an episode whose "category" is "how-to" may take a How-To slot; routine slots still take any qualifying Short,
  How-Tos included;
- a How-To slot goes through every normal gate check (studio/approvals.py); a How-To that fails stays held and the slot
  stays empty: it is never filled with weaker content to make the quota;
- keep >= reserve_minimum eligible, unbooked How-To reserves per language.

This module only holds the shared definitions (no network, no writes). The commands are added below the marker.
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CONFIG = ROOT / "config" / "channel.json"
EPISODES = ROOT / "episodes"
CATEGORY = "how-to"
LANGS = ("en", "es")
_PUBLISH_KEY = {"en": "auto_publish", "es": "auto_publish_es"}


def _config(config=None):
    if config is not None:
        return config
    try:
        return json.loads(CONFIG.read_text())
    except (OSError, ValueError):
        return {}


def lang_of(platform_or_lang):
    """'youtube-es' / 'es' -> 'es'; anything else -> 'en'."""
    return "es" if str(platform_or_lang).endswith("es") else "en"


def settings(config=None):
    """The `howto` block with defaults: on, category, per_day, reserve_minimum {en, es}."""
    h = dict(_config(config).get("howto") or {})
    rm = h.get("reserve_minimum") or {}
    cat = str(h.get("category") or CATEGORY).strip().lower()
    cats = [str(c).strip().lower() for c in (h.get("categories") or [cat]) if str(c).strip()]
    return {"on": bool(h.get("on", False)), "category": cat, "categories": list(dict.fromkeys([cat] + cats)),
            "per_day": int(h.get("per_day", 1)), "since": h.get("since"),
            "reserve_minimum": {lang: int(rm.get(lang, 7)) for lang in LANGS}}


def howto_slots(lang="en", config=None):
    """The How-To slot times ("12:00 PM" style) for a language; [] when the How-To slot is off."""
    lang = lang_of(lang)
    c = _config(config)
    if not settings(c)["on"]:
        return []
    block = c.get(_PUBLISH_KEY[lang]) or {}
    routine = {norm_time(t) for t in block.get("slots") or []}
    # normalised ("12:00 pm" -> "12:00 PM"); an unreadable time is dropped (review Dec 23: '12:00PM' crashed the backup
    # publisher's slot parsing for every Short); a time that is also a routine slot stays routine (auto_cfg does the same)
    out = []
    for t in block.get("howto_slots") or []:
        n = norm_time(t)
        if n and n not in routine and n not in out:
            out.append(n)
    return out


def norm_time(t):
    """'12:00 PM' for '12:00 pm' / ' 12:00 PM'; None when it is not an 'H:MM AM/PM' time."""
    import datetime as _dt
    try:
        return _dt.datetime.strptime(" ".join(str(t).strip().upper().split()), "%I:%M %p").strftime("%-I:%M %p")
    except ValueError:
        return None


def is_howto_slot(lang, time_str, config=None):
    return norm_time(time_str) in howto_slots(lang, config)


def reserve_minimum(lang="en", config=None):
    return settings(config)["reserve_minimum"][lang_of(lang)]


def is_howto(ep, config=None):
    """True when the episode dict is a How-To: its "category" is one of the configured How-To categories (config
    howto.categories: "how-to" and "tutorial", the step-by-step guides the owner listed)."""
    if not isinstance(ep, dict):
        return False
    return str(ep.get("category") or "").strip().lower() in settings(config)["categories"]


def is_howto_slug(slug, config=None, episodes=None):
    try:
        ep = json.loads(((episodes or EPISODES) / f"{slug}.json").read_text())
    except (OSError, ValueError):
        return False
    return is_howto(ep, config)


# ---- commands (studio.howto plan / fill / status / learn) are added below -------------------------------------------
#
#     python -m studio.howto status [--days 7] [--check] [--json]
#     python -m studio.howto plan [--lang en|es] [--n 7] [--leads 5] [--json]
#     python -m studio.howto fill [--days 3] [--lang en|es] [--dry-run]
#     python -m studio.howto learn [--save] [--offline] [--json]
#
# status  each language's How-To slot time(s) (config/channel.json, never hardcoded); the next N days' How-To slots with
#         the booked slug, whether it is a How-To and its gate state (approved_queue.json + approvals.json, read-only);
#         gaps; How-To reserves vs the minimum. --check exits 1 on an empty How-To slot within 3 days, a non-How-To on a
#         How-To slot, a double booking, or How-To reserves below the minimum or not countable. Missing = n/a, never 0.
# plan    How-To topics to produce next, per language: unproduced How-To-type candidates ranked by studio.oppscore
#         (offline, so freshness is n/a), READY first, then RESEARCH_REQUIRED; COVERED / POSSIBLE DUPLICATE / PRODUCED /
#         WAITS_FOR_CAPTURE never. The learning readout moves a family's rank (+-10%) only when it is sustained (n >= 8
#         matched How-Tos in that family and 72 h + 7 d agree); below that it says "preliminary" and changes nothing.
#         Recurring How-To questions from studio.topicscan that no episode or candidate covers follow as unscored leads.
# fill    each FREE How-To slot in the next N days gets the best eligible How-To reserve through studio.reserve.place
#         (it evaluates the exact file at the exact slot and books it; a refusal is reported held with its reason).
#         Never displaces a booking; avoids the neighbouring days' topic family when another reserve is available.
#         --dry-run prints the picks only (nothing evaluated, nothing booked).
# learn   every published How-To Short (registries uploads.json / uploads-es.json, each language alone) at matched ages
#         24 h / 72 h / 7 d (studio.expreadout.measure: our view snapshots, YouTube Analytics % viewed, YT_SEARCH share,
#         likes + comments per 1,000 views from the same Analytics row), grouped by topic family, next to the non-How-To
#         Shorts of the same ages published over the same weeks. --save writes content/learn/howto-learning.json.
#         n < 5 = preliminary; a comparison is a reading, never a cause (topic, slot, length and date all differ).

import argparse
import datetime as dt
import os
import re
import statistics
import sys
from zoneinfo import ZoneInfo

ET = ZoneInfo("America/New_York")
LEARN = ROOT / "content" / "learn"
QUEUE = LEARN / "approved_queue.json"
APPROVALS = LEARN / "approvals.json"
CANDIDATES = LEARN / "map-candidates.json"
BACKLOG = LEARN / "topic-backlog.json"
PREDICTIONS = LEARN / "predictions.jsonl"
RESERVE_CHECK = LEARN / "reserve-check.json"
LEARNING = LEARN / "howto-learning.json"
REGISTRY = {"en": "uploads.json", "es": "uploads-es.json"}
PLATFORM = {"en": "youtube-en", "es": "youtube-es"}
DONE_STATES = {"UPLOADING", "SCHEDULED", "PUBLISHED"}
CHECK_DAYS = 3            # status --check: an empty How-To slot this close is a failure
RESERVE_CHECK_MAX_H = 12  # a full `studio.reserve list` result younger than this may stand in for the count
AGES = (24, 72, 168)
AGE_LABEL = {24: "24h", 72: "72h", 168: "7d"}
METRICS = ("views", "pct_viewed", "search_pct", "engagement_per_1k")
PRELIM_N = 5              # below this a learning reading is "preliminary"
SUSTAINED_N = 8           # = studio.oppscore.MIN_N: from here a family's reading may move the plan
ADJUST = 0.10             # how far a sustained reading moves a family's rank (+-10%)
RATIO_UP, RATIO_DOWN = 1.1, 0.9
FILL_TRIES = 3            # reserves tried per free slot before the slot is reported held
# a refusal about the SLOT (another run booked it meanwhile, the How-To cap is reached), not about the reserve: the
# reserve stays available for later slots and this slot is not tried again
SLOT_REFUSAL = re.compile(r"is held by|already \d+ How-To Short|How-To Short\(s\) at the How-To slot|slot .* (?:taken|booked)",
                          re.I)
COMPARE_MAX = 20          # non-How-To Shorts measured as the comparison group, newest first
COMPARE_LEAD_D = 14       # ... published from this many days before the first How-To
NA = "n/a"
HOWTO_FAMILIES = {"howto", "platform"}
HOWTO_TEXT = re.compile(r"\bhow\s+(?:to|do|does|can)\b|\bhowto\b|\bc[oó]mo\b|\btutorial\b|\bcan\s+you\b|"
                        r"\bse\s+puede\b|\bpuedes\b|\bwhy\s+can'?t\b|\bfix\b|\btroubleshoot", re.I)
HOWTO_KEY = re.compile(r"(?:^|-)how(?:to)?(?:-|$)")
LEAD_TEXT = {"en": re.compile(r"\bhow\s+(?:to|do|does|can)\b|\bcan\s+you\b|\bwhy\s+can'?t\b|\bfix\b", re.I),
             "es": re.compile(r"\bc[oó]mo\b|\bse\s+puede\b|\bpuedes\b|\bno\s+puedo\b", re.I)}


def _read(path, default):
    try:
        return json.loads(Path(path).read_text())
    except (OSError, ValueError):
        return default


def _now(now=None):
    now = now or dt.datetime.now(ET)
    return now if now.tzinfo else now.replace(tzinfo=ET)


def _time_key(t):
    """'12:00 PM' for '12:00 pm' / '12:00 PM ' (the queue and the gate write the same slot several ways)."""
    try:
        return dt.datetime.strptime(str(t).strip().upper(), "%I:%M %p").strftime("%-I:%M %p")
    except ValueError:
        return str(t).strip()


def _slot_dt(day, t):
    return dt.datetime.strptime(f"{str(day).strip()} {_time_key(t)}", "%Y-%m-%d %I:%M %p").replace(tzinfo=ET)


def _episode(slug, episodes=None):
    ep = _read((episodes or EPISODES) / f"{slug}.json", None)
    return ep if isinstance(ep, dict) else None


def _num(v):
    return v if isinstance(v, (int, float)) and not isinstance(v, bool) else None


def _cell(v):
    return NA if v is None else v


def _bookings(queue, lang):
    """{(date, time): [slug, ...]} of the Shorts holding a `lang` slot in approved_queue.json."""
    out = {}
    for i in (queue or {}).get("items") or []:
        if not isinstance(i, dict) or i.get("item", "short") != "short" or not i.get(lang):
            continue
        try:
            d, t = i[lang][0], i[lang][1]
        except (IndexError, KeyError, TypeError):
            continue
        out.setdefault((str(d), _time_key(t)), []).append(i.get("slug"))
    return out


def _gate_state(rec, day, t):
    """The gate state of a booked How-To (approvals.json), saying so when the record is for another slot."""
    if not rec:
        return "not evaluated"
    st = rec.get("state") or "unknown"
    pub = rec.get("publish")
    if isinstance(pub, (list, tuple)) and len(pub) == 2 and (str(pub[0]), _time_key(pub[1])) != (str(day), _time_key(t)):
        return f"{st} (gate record is for {pub[0]} {pub[1]}, not this slot: evaluated again at the slot)"
    return st


def _as_count(v):
    if isinstance(v, bool):
        return None
    if isinstance(v, int):
        return v
    if isinstance(v, (list, tuple, set, dict)):
        return len(v)
    return None


def reserve_counts(now=None, config=None, episodes=None, reserve_mod=None, check=None):
    """({lang: n or None}, source). studio.reserve.howto_counts() first; else the last full `studio.reserve list`
    (content/learn/reserve-check.json, younger than RESERVE_CHECK_MAX_H) filtered to How-Tos; else None = unknown,
    never 0."""
    now = _now(now)
    why = "studio.reserve.howto_counts not available"
    if reserve_mod is None:
        try:
            from . import reserve as reserve_mod
        except Exception as e:  # noqa: BLE001 - the count is then unknown, never 0
            reserve_mod, why = None, f"studio.reserve not importable ({type(e).__name__})"
    fn = getattr(reserve_mod, "howto_counts", None)
    if callable(fn):
        try:
            c = fn() or {}
            return {lang: _as_count(c.get(lang)) for lang in LANGS}, "studio.reserve.howto_counts"
        except (Exception, SystemExit) as e:  # noqa: BLE001
            why = f"studio.reserve.howto_counts failed ({type(e).__name__}: {str(e)[:80]})"
    rec = _read(check or RESERVE_CHECK, {})
    try:
        at = dt.datetime.fromisoformat(rec["at"])
        if (now - at).total_seconds() <= RESERVE_CHECK_MAX_H * 3600 and isinstance(rec.get("eligible"), dict):
            have = {lang: len([s for s in rec["eligible"].get(lang) or [] if is_howto_slug(s, config, episodes)])
                    for lang in LANGS}
            return have, (f"last full reserve check {at.astimezone(ET):%b %d %I:%M %p} ET, How-To reserves only "
                          f"({why})")
    except (KeyError, ValueError, TypeError):
        pass
    return {lang: None for lang in LANGS}, f"unavailable: {why}; no full reserve check in the last {RESERVE_CHECK_MAX_H} h"


def slot_rows(lang, days=7, now=None, config=None, queue=None, approvals=None, registries=None, episodes=None):
    """Each How-To slot from today for `days` days: date, time, past, and either gap=True or the booked slug with
    howto (is it a How-To), gate (approvals.json state) and uploaded (in the registry)."""
    now, cfg = _now(now), _config(config)
    queue = queue if queue is not None else _read(QUEUE, {"items": []})
    approvals = approvals if approvals is not None else _read(APPROVALS, {})
    reg = (registries or {}).get(lang) if registries is not None else _read(LEARN / REGISTRY[lang], {})
    uploaded = {u.get("slug") for u in (reg or {}).values() if isinstance(u, dict) and u.get("item", "short") == "short"}
    booked = _bookings(queue, lang)
    rows = []
    for d in range(days):
        day = (now.date() + dt.timedelta(days=d)).isoformat()
        for t in howto_slots(lang, cfg):
            row = {"date": day, "time": _time_key(t), "past": _slot_dt(day, t) <= now}
            holders = booked.get((day, _time_key(t))) or []
            if holders:
                slug = holders[0]
                row.update(slug=slug, howto=is_howto_slug(slug, cfg, episodes), uploaded=slug in uploaded,
                           gate=_gate_state(approvals.get(f"{slug}:short:{PLATFORM[lang]}"), day, t))
                if len(holders) > 1:
                    row["also_booked"] = holders[1:]
            else:
                row["gap"] = True
            rows.append(row)
    return rows


def status(days=7, now=None, config=None, queue=None, approvals=None, registries=None, counts=None, episodes=None,
           reserve_mod=None):
    now, cfg = _now(now), _config(config)
    on = settings(cfg)["on"]
    if counts is None:
        have, src = reserve_counts(now, cfg, episodes, reserve_mod) if on else ({lang: None for lang in LANGS}, "How-To off")
    else:
        have, src = {lang: _as_count(counts.get(lang)) for lang in LANGS}, "given"
    out = {"at": now.isoformat(timespec="minutes"), "on": on, "days": days, "reserves_from": src, "langs": {},
           "problems": []}
    soon = (now.date() + dt.timedelta(days=CHECK_DAYS)).isoformat()
    for lang in LANGS:
        rows = slot_rows(lang, days, now, cfg, queue, approvals, registries, episodes) if on else []
        upcoming = [r for r in rows if not r["past"]]
        gaps = [r for r in upcoming if r.get("gap")]
        need = reserve_minimum(lang, cfg)
        blk = {"times": howto_slots(lang, cfg), "rows": rows, "gaps": [f"{r['date']} {r['time']}" for r in gaps],
               "gaps_within_check": [f"{r['date']} {r['time']}" for r in gaps if r["date"] < soon],
               "not_howto": [f"{r['date']} {r['time']} {r['slug']}" for r in upcoming if r.get("slug") and not r["howto"]],
               "double_booked": [f"{r['date']} {r['time']} {r['slug']} + {', '.join(r['also_booked'])}"
                                 for r in upcoming if r.get("also_booked")],
               "reserves": have.get(lang), "reserve_minimum": need}
        out["langs"][lang] = blk
        if not on:
            continue
        L = lang.upper()
        if not blk["times"]:
            out["problems"].append(f"{L}: How-To is on but config/channel.json has no howto_slots for this channel")
        if blk["gaps_within_check"]:
            out["problems"].append(f"{L}: empty How-To slot within {CHECK_DAYS} days: {', '.join(blk['gaps_within_check'])}")
        if blk["not_howto"]:
            out["problems"].append(f"{L}: a non-How-To holds a How-To slot: {'; '.join(blk['not_howto'])}")
        if blk["double_booked"]:
            out["problems"].append(f"{L}: How-To slot double-booked: {'; '.join(blk['double_booked'])}")
        if blk["reserves"] is None:
            out["problems"].append(f"{L}: How-To reserves not countable ({src})")
        elif blk["reserves"] < need:
            out["problems"].append(f"{L}: How-To reserves {blk['reserves']} < minimum {need}")
    return out


def status_text(st):
    if not st["on"]:
        return "How-To slot: OFF (config/channel.json howto.on is false)"
    lines = ["How-To slots (owner Dec 23, decision howto-daily-dec23; config/channel.json howto_slots): " +
             " / ".join(f"{lang.upper()} {', '.join(st['langs'][lang]['times']) or 'none'} ET" for lang in LANGS)]
    for lang in LANGS:
        b = st["langs"][lang]
        lines.append(f"\n{lang.upper()} How-To slot, next {st['days']} days:")
        for r in b["rows"]:
            day = dt.date.fromisoformat(r["date"]).strftime("%a %b %d")
            if r.get("gap"):
                what = "EMPTY (past)" if r["past"] else "EMPTY: free How-To slot (python -m studio.howto fill)"
            else:
                what = (f"{r['slug']}  {'How-To' if r['howto'] else 'NOT A HOW-TO'}  gate {r['gate']}"
                        + ("  uploaded" if r["uploaded"] else "") + ("  (past)" if r["past"] else "")
                        + (f"  ALSO BOOKED: {', '.join(r['also_booked'])}" if r.get("also_booked") else ""))
            lines.append(f"  {day} {r['time']}  {what}")
        n, need = b["reserves"], b["reserve_minimum"]
        lines.append(f"  How-To reserves: {_cell(n)} eligible, minimum {need}" +
                     ("  NOT COUNTABLE" if n is None else "  BELOW MINIMUM" if n < need else ""))
    lines.append(f"\nreserve count from: {st['reserves_from']}")
    lines.append("problems: none" if not st["problems"] else "problems:\n  " + "\n  ".join(st["problems"]))
    return "\n".join(lines)


# ---- topic families + candidates (plan, fill, learn) ----------------------------------------------------------------

def _families(doc=None):
    doc = doc if doc is not None else _read(CANDIDATES, {})
    return {k: [str(w).lower() for w in (v.get("keywords") or [])]
            for k, v in (doc.get("families") or {}).items() if isinstance(v, dict)}


def _valid_families(fams):
    try:
        from .oppscore import USEFUL
        extra = set(USEFUL)
    except Exception:  # noqa: BLE001
        extra = set()
    return set(fams) | extra | HOWTO_FAMILIES


def family_by_words(text, fams):
    """The first map-candidates family whose keyword is a whole word/phrase of `text` ('map' last: its words 'where' /
    'location' are in most titles); None when none matches."""
    t = " " + re.sub(r"[^a-z0-9áéíóúñü']+", " ", str(text).lower()) + " "
    for f in [f for f in fams if f != "map"] + (["map"] if "map" in fams else []):
        if any(w and f" {w} " in t for w in fams[f]):
            return f
    return None


def candidate_family(c, fams):
    f = str(c.get("family") or "").strip().lower()
    if f in _valid_families(fams):
        return f
    text = " ".join(str(c.get(k) or "") for k in ("key", "title_en", "title_es", "topic")) + " " + \
        " ".join(str(k) for k in c.get("keywords") or [])
    return family_by_words(text.replace("-", " "), fams) or "unassigned"


def _all_candidates(doc):
    cands = [c for c in doc.get("candidates") or [] if isinstance(c, dict)]
    # the Spanish backlog is ranked for Spanish only (as in studio.oppscore.main)
    cands += [dict(x, status=x.get("status", "idea"), rank_langs=["es"]) for x in doc.get("es_backlog") or []
              if isinstance(x, dict) and x.get("key")]
    return cands


def is_howto_candidate(c):
    """A map-candidates topic that is a How-To: category how-to/tutorial, family howto/platform, a key ending in
    '-how'/'-howto', or a how-to question in its key/titles/search phrases."""
    if not isinstance(c, dict):
        return False
    if str(c.get("category") or "").strip().lower() in {CATEGORY, "tutorial", "map_tutorial"}:
        return True
    if str(c.get("family") or "").strip().lower() in HOWTO_FAMILIES:
        return True
    if HOWTO_KEY.search(str(c.get("key") or "")):
        return True
    text = " ".join(str(c.get(k) or "") for k in ("key", "title_en", "title_es", "topic")) + " " + \
        " ".join(str(s) for s in c.get("search") or [])
    return bool(HOWTO_TEXT.search(text.replace("-", " ")))


def _predictions(path=None):
    out = []
    try:
        for line in Path(path or PREDICTIONS).read_text().splitlines():
            try:
                out.append(json.loads(line))
            except ValueError:
                continue
    except OSError:
        pass
    return out


def _pred_index(preds):
    """{(slug, lang): the latest prediction} (studio.oppscore record, made BEFORE production)."""
    idx = {}
    for p in preds or []:
        if not isinstance(p, dict):
            continue
        k = (p.get("slug"), p.get("lang"))
        if k not in idx or str(p.get("at") or "") >= str(idx[k].get("at") or ""):
            idx[k] = p
    return idx


def episode_family(slug, ep=None, doc=None, preds=None):
    """Topic family of a produced Short: the episode's own `family`; else the map-candidates topic it was made from
    (covered_by / produced_en / slug, or its oppscore prediction's key); else keywords; else 'unassigned'."""
    doc = doc if doc is not None else _read(CANDIDATES, {})
    fams = _families(doc)
    f = str((ep or {}).get("family") or "").strip().lower()
    if f in _valid_families(fams):
        return f
    cands = _all_candidates(doc)
    for c in cands:
        cov = c.get("covered_by")
        vals = list(cov.values()) if isinstance(cov, dict) else [cov]
        made = " ".join(str(c.get(k) or "") for k in ("produced_en", "produced_es"))
        if slug in vals or c.get("slug") == slug or f"episodes/{slug}.json" in made:
            fam = candidate_family(c, fams)
            if fam != "unassigned":
                return fam
    keys = {p.get("key") for p in (preds or []) if isinstance(p, dict) and p.get("slug") == slug}
    for c in cands:
        if c.get("key") in keys:
            fam = candidate_family(c, fams)
            if fam != "unassigned":
                return fam
    ep = ep or {}
    text = " ".join([slug.replace("-", " "), str(ep.get("short_title") or ""), str((ep.get("short_es") or {}).get("title") or "")
                     if isinstance(ep.get("short_es"), dict) else ""])
    return family_by_words(text, fams) or "unassigned"


def learning_adjustment(learning, lang, family):
    """(adjustment, why). Only a SUSTAINED reading moves a rank: n >= SUSTAINED_N matched How-Tos in the family and the
    view ratio vs non-How-To Shorts on the same side of 1 at 72 h AND 7 d. Anything less is 'preliminary': 0."""
    fam = ((((learning or {}).get("langs") or {}).get(lang) or {}).get("families") or {}).get(family)
    if not fam:
        return 0.0, "no How-To learning data for this family yet"
    n = int(fam.get("n_matched") or 0)
    if n < SUSTAINED_N:
        return 0.0, f"preliminary (n={n} < {SUSTAINED_N} matched How-Tos): no adjustment"
    r = fam.get("views_ratio") or {}
    r72, r7d = _num(r.get("72h")), _num(r.get("7d"))
    if r72 is None or r7d is None:
        return 0.0, f"n={n}, but no 72 h + 7 d comparison with non-How-To Shorts: no adjustment"
    if r72 >= RATIO_UP and r7d >= RATIO_UP:
        return ADJUST, f"sustained (n={n}): {r72}x / {r7d}x the non-How-To median at 72 h / 7 d: +{int(ADJUST * 100)}%"
    if r72 <= RATIO_DOWN and r7d <= RATIO_DOWN:
        return -ADJUST, f"sustained (n={n}): {r72}x / {r7d}x the non-How-To median at 72 h / 7 d: -{int(ADJUST * 100)}%"
    return 0.0, f"n={n}: 72 h ({r72}x) and 7 d ({r7d}x) don't agree: no adjustment"


# ---- plan -------------------------------------------------------------------------------------------------------------

def _gate_kind(g):
    m = re.match(r"[A-Z_ ]+", str(g or ""))
    return (m.group().strip() if m else "") or "unknown"


def backlog_leads(lang, backlog=None, slugs=None, cands=None):
    """Recurring How-To questions (studio.topicscan, content/learn/topic-backlog.json) in `lang` that no episode and
    no map-candidates topic covers (studio.oppscore.duplicate on both). Unscored: research them first."""
    from . import oppscore
    topics = (backlog if backlog is not None else _read(BACKLOG, {})).get("topics") or {}
    slugs = slugs if slugs is not None else oppscore.episode_langs()
    keys = {str(c.get("key")): {"en", "es"} for c in cands or [] if isinstance(c, dict) and c.get("key")}
    rows = []
    for core, t in topics.items():
        if (not isinstance(t, dict) or lang not in (t.get("langs") or []) or t.get("never_promote") or t.get("covered")
                or not t.get("recurring")):
            continue
        ex = [e for e in t.get("examples") or [] if LEAD_TEXT[lang].search(str(e))]
        if not ex:
            continue
        c = {"key": re.sub(r"[^a-z0-9áéíóúñü]+", "-", str(core).lower()).strip("-"), "search": ex}
        if oppscore.duplicate(c, slugs, lang)[0] or (keys and oppscore.duplicate(c, keys, lang)[0]):
            continue
        rows.append({"question": ex[0], "topic": core, "days": len(t.get("days") or []),
                     "hits": sum(v for v in (t.get("hits") or {}).values() if isinstance(v, (int, float))),
                     "last_seen": t.get("last_seen")})
    rows.sort(key=lambda r: (-r["days"], -r["hits"], str(r["topic"])))
    return rows


def plan(lang=None, n=7, rows=None, candidates_doc=None, learning=None, backlog=None, slugs=None, leads=5):
    """{lang: {"topics": [...], "more": k, "excluded": {gate kind: count}, "leads": [...]}}."""
    from . import oppscore
    doc = candidates_doc if candidates_doc is not None else _read(CANDIDATES, {})
    cands = _all_candidates(doc)
    if rows is None:
        rows = oppscore.rank(cands, oppscore.load_inputs(), fetch=None)  # offline: freshness n/a, never a guess
    learning = learning if learning is not None else _read(LEARNING, {})
    fams = _families(doc)
    by_key = {}
    for c in cands:
        by_key.setdefault(c.get("key"), c)  # map-candidates first; an es_backlog row with the same key doesn't replace it
    out = {}
    for L in ([lang] if lang else list(LANGS)):
        picks, excluded = [], {}
        for r in rows:
            c = by_key.get(r.get("key"))
            if r.get("lang") != L or not c or not is_howto_candidate(c):
                continue
            g = str(r.get("gate") or "")
            tier = "READY" if g == "READY" else "RESEARCH_REQUIRED" if g.startswith(("RESEARCH_REQUIRED", "NEEDS")) else None
            if tier is None:   # COVERED / POSSIBLE DUPLICATE / PRODUCED / WAITS_FOR_CAPTURE: never planned
                k = _gate_kind(g)
                excluded[k] = excluded.get(k, 0) + 1
                continue
            fam = candidate_family(c, fams)
            adj, why = learning_adjustment(learning, L, fam)
            base = _num(r.get("rank_value"))
            picks.append({"key": r["key"], "lang": L, "tier": tier, "gate": g, "family": fam,
                          "title": (c.get("title_es") if L == "es" else c.get("title_en")) or c.get("title_en")
                          or c.get("topic") or r["key"],
                          "rank_value": base, "score": r.get("score"), "coverage_pct": r.get("coverage_pct"),
                          "adjusted": None if base is None else round(base * (1 + adj), 1), "learning": why,
                          "explore": bool(r.get("explore"))})
        picks.sort(key=lambda p: (p["tier"] != "READY", -(p["adjusted"] if p["adjusted"] is not None else -1), p["key"]))
        out[L] = {"topics": picks[:n], "more": max(0, len(picks) - n), "excluded": excluded,
                  "leads": backlog_leads(L, backlog, slugs, cands)[:leads] if leads else []}
    return out


def plan_text(p, n=7):
    lines = []
    for L, b in p.items():
        lines.append(f"{L.upper()} How-To plan (studio.oppscore offline: freshness n/a; READY first, then RESEARCH_REQUIRED;"
                     " COVERED / POSSIBLE DUPLICATE never):")
        for i, t in enumerate(b["topics"], 1):
            lines.append(f"  {i}. [{t['tier']}] {t['key']}: {t['title']}  family {t['family']}  rank {_cell(t['adjusted'])}"
                         f" (score {_cell(t['score'])}, data coverage {_cell(t['coverage_pct'])}%)"
                         + ("  explore" if t["explore"] else "") + f"  learning: {t['learning']}")
            if t["tier"] != "READY":
                lines.append(f"     gate: {t['gate']}")
        if not b["topics"]:
            lines.append("  (no unproduced How-To topic in content/learn/map-candidates.json)")
        if b["more"]:
            lines.append(f"  + {b['more']} more (--n)")
        if b["excluded"]:
            lines.append("  never planned: " + ", ".join(f"{k} {v}" for k, v in sorted(b["excluded"].items())))
        if len(b["topics"]) < n:
            lines.append(f"  only {len(b['topics'])} scored How-To topic(s): research the leads below into "
                         "map-candidates.json (2+ sources, claim_status), then re-run")
        if b["leads"]:
            lines.append("  research leads (recurring How-To questions from studio.topicscan; no episode or candidate covers "
                         "them; unscored, unverified):")
            for x in b["leads"]:
                lines.append(f"   - \"{x['question']}\" (topic '{x['topic']}', seen {x['days']} days, last {x['last_seen']})")
        lines.append("")
    return "\n".join(lines).rstrip()


# ---- fill -------------------------------------------------------------------------------------------------------------

def rank_reserves(slugs, lang, preds=None, learning=None, family_of=None, registered=None):
    """Eligible How-To reserves best first: the topic's oppscore prediction (score x coverage, recorded before
    production), moved by a sustained learning reading for its family; reserves without a prediction after those;
    ties: the longest-waiting reserve first (`registered`: {slug: ISO time}, from reserves.json), then the slug."""
    idx = _pred_index(preds)
    registered = registered or {}
    out = []
    for s in slugs:
        p = idx.get((s, lang))
        base = None
        if p and _num(p.get("score")) is not None:
            base = round(p["score"] * (_num(p.get("coverage_pct")) or 0) / 100)
        fam = family_of(s) if family_of else "unassigned"
        adj, why = learning_adjustment(learning, lang, fam)
        out.append({"slug": s, "family": fam, "value": None if base is None else round(base * (1 + adj), 1),
                    "prediction": p.get("key") if p else None, "learning": why,
                    "registered": registered.get(s)})
    out.sort(key=lambda r: (r["value"] is None, -(r["value"] or 0), r["registered"] is None, str(r["registered"] or ""),
                            r["slug"]))
    return out


def _why(e):
    msg = str(e.code if isinstance(e, SystemExit) and e.code is not None else e) or type(e).__name__
    return re.sub(r"\s+", " ", msg)[:300]


def _eligible_pool(lang, reserve_mod, config=None, episodes=None):
    fn = getattr(reserve_mod, "howto_eligible_slugs", None)
    if callable(fn):
        return list(fn(lang) or []), "studio.reserve.howto_eligible_slugs"
    elig = reserve_mod.eligible_slugs()
    return (sorted(s for s in elig.get(lang, ()) if is_howto_slug(s, config, episodes)),
            "studio.reserve.eligible_slugs, How-To reserves only")


def fill(days=3, lang=None, dry_run=False, now=None, place=None, eligible=None, config=None, queue=None,
         approvals=None, registries=None, episodes=None, preds=None, learning=None, candidates_doc=None,
         reserve_mod=None, reserves=None):
    """Book each FREE How-To slot from now through `days` days after today with the best eligible How-To reserve, through
    studio.reserve.place (the exact file evaluated at the exact slot). Never passes --replace: a booked slot is never
    touched. Returns {"langs": {lang: {"entries": [...], "pool": [...], "pool_from": ...}}}."""
    now, cfg = _now(now), _config(config)
    if not settings(cfg)["on"]:
        return {"at": now.isoformat(timespec="minutes"), "dry_run": dry_run, "on": False, "langs": {}}
    if reserve_mod is None and (place is None or eligible is None):
        from . import reserve as reserve_mod
    place = place or reserve_mod.place
    queue = queue if queue is not None else _read(QUEUE, {"items": []})
    doc = candidates_doc if candidates_doc is not None else _read(CANDIDATES, {})
    preds = preds if preds is not None else _predictions()
    learning = learning if learning is not None else _read(LEARNING, {})
    fam_cache = {}

    def fam(slug):
        if slug not in fam_cache:
            fam_cache[slug] = episode_family(slug, _episode(slug, episodes), doc, preds)
        return fam_cache[slug]
    out = {"at": now.isoformat(timespec="minutes"), "dry_run": dry_run, "on": True, "langs": {}}
    for L in ([lang] if lang else list(LANGS)):
        times = {_time_key(t) for t in howto_slots(L, cfg)}
        by_day = {}   # the How-To on each day's How-To slot (booked before this run, or booked by it)
        for (d, t), holders in _bookings(queue, L).items():
            if t in times and holders:
                by_day.setdefault(d, holders[0])
        rows = slot_rows(L, days + 1, now, cfg, queue, approvals, registries, episodes)  # today .. today + days
        if eligible is not None:
            pool, src = list(eligible.get(L) or []), "given"
        else:
            try:
                pool, src = _eligible_pool(L, reserve_mod, cfg, episodes)
            except (Exception, SystemExit) as e:  # noqa: BLE001 - no pool = every free slot held, said why
                pool, src = [], f"unavailable: {_why(e)}"
        store = _read(getattr(reserve_mod, "STORE", None) or LEARN / "reserves.json", {}) if reserves is None else reserves
        reg_at = {k.rsplit(":", 1)[0]: str(v.get("registered") or "") or None
                  for k, v in ((store or {}).get("reserves") or {}).items() if k.endswith(f":{L}") and isinstance(v, dict)}
        ranked = rank_reserves(pool, L, preds, learning, fam, reg_at)
        used, entries = set(), []
        for r in rows:
            slot = f"{r['date']} {r['time']}"
            if r["past"]:
                continue
            if r.get("gap") and r["date"] <= now.date().isoformat():
                # review Dec 23: the day's only upload run (3:45 AM studio.spend upload) is over by the time fill runs
                # (10:23 AM ES director, 2:37 PM inventory), so a booking for today would never be uploaded
                entries.append({"slot": slot, "result": "held", "why": "today: no upload run left before the slot "
                                "(fill books from tomorrow; the 3:45 AM run uploads them)"})
                continue
            if not r.get("gap"):
                entries.append({"slot": slot, "result": "already booked", "slug": r["slug"],
                                "why": "never displaced" + ("" if r["howto"] else "; NOT A HOW-TO: check it")})
                continue
            day = dt.date.fromisoformat(r["date"])
            near = {fam(by_day[x]) for x in ((day - dt.timedelta(days=1)).isoformat(), (day + dt.timedelta(days=1)).isoformat())
                    if by_day.get(x)} - {"unassigned"}
            options = [x for x in ranked if x["slug"] not in used]
            if not options:
                entries.append({"slot": slot, "result": "held", "why": "no eligible How-To reserve left: produce one "
                                "(python -m studio.howto plan), then register it (python -m studio.reserve register)"})
                continue
            other = [x for x in options if x["family"] not in near]
            order = other + [x for x in options if x not in other]
            attempts, done = [], None
            for x in order[:FILL_TRIES]:
                if dry_run:
                    done = dict(x, state="dry run: not evaluated, not booked")
                    break
                try:
                    res = place(x["slug"], L, slot=slot) or {}
                except (Exception, SystemExit) as e:  # noqa: BLE001 - the gate or the queue refused: held, with why
                    attempts.append({"slug": x["slug"], "why": _why(e)})
                    if SLOT_REFUSAL.search(_why(e)):
                        break             # the slot, not the reserve: keep the reserve for later slots
                    used.add(x["slug"])
                    continue
                done = dict(x, state=res.get("state"), note=res.get("note") or "")
                break
            if done:
                used.add(done["slug"])
                by_day[r["date"]] = done["slug"]
                e = {"slot": slot, "result": "would book" if dry_run else "booked", "slug": done["slug"],
                     "family": done["family"], "state": done.get("state"), "note": done.get("note", "")}
                if done["family"] in near:
                    e["family_note"] = f"same family as a neighbouring day ({done['family']}): no other family available"
                if attempts:
                    e["refused_first"] = attempts
                entries.append(e)
            else:
                entries.append({"slot": slot, "result": "held", "attempts": attempts,
                                "why": f"{len(attempts)} reserve(s) refused; the slot stays empty (never weaker content)"})
        out["langs"][L] = {"pool": ranked, "pool_from": src, "entries": entries}
    return out


def fill_text(res):
    if not res.get("on"):
        return "How-To slot: OFF (config/channel.json howto.on is false): nothing to fill"
    lines = [f"How-To fill{' (DRY RUN: nothing evaluated, nothing booked)' if res['dry_run'] else ''}:"]
    for L, b in res["langs"].items():
        lines.append(f"{L.upper()}: {len(b['pool'])} eligible How-To reserve(s) ({b['pool_from']})")
        for e in b["entries"]:
            if e["result"] in ("booked", "would book"):
                lines.append(f"  {e['slot']}: {e['result'].upper()} {e['slug']} (family {e['family']}; gate {e.get('state')})"
                             + (f" {e['note']}" if e.get("note") else "") + (f"  {e['family_note']}" if e.get("family_note") else ""))
                for a in e.get("refused_first") or []:
                    lines.append(f"     refused first: {a['slug']}: {a['why']}")
            elif e["result"] == "already booked":
                lines.append(f"  {e['slot']}: already booked: {e['slug']} ({e['why']})")
            else:
                lines.append(f"  {e['slot']}: HELD: {e['why']}")
                for a in e.get("attempts") or []:
                    lines.append(f"     {a['slug']}: {a['why']}")
        if not b["entries"]:
            lines.append("  no How-To slot ahead in the window")
    return "\n".join(lines)


# ---- learn ------------------------------------------------------------------------------------------------------------

def _capturing(fn):
    """Wrap an expreadout analytics function to keep each raw Analytics row (likes, comments) it returns."""
    raw = {}
    if not fn:
        return fn, raw

    def wrapped(vid, start, end):
        a = fn(vid, start, end)
        raw[(vid, start, end)] = a
        return a
    for attr in ("daily", "why", "unavailable"):
        if hasattr(fn, attr):
            setattr(wrapped, attr, getattr(fn, attr))
    return wrapped, raw


def _likes_comments_per_1k(a):
    if not isinstance(a, dict) or a.get("error"):
        return None
    v = _num(a.get("views"))
    likes, comments = _num(a.get("likes")), _num(a.get("comments"))
    if not v or v <= 0 or (likes is None and comments is None):
        return None
    return round(1000 * ((likes or 0) + (comments or 0)) / v, 1)


def measure(vid, published, now, snaps=None, analytics=None):
    """One Short at 24 h / 72 h / 7 d with studio.expreadout.measure (views from our snapshots or Analytics daily
    totals; % viewed and YT_SEARCH share from Analytics) + likes + comments per 1,000 views from the same Analytics row.
    Missing = None with the helper's own reason, never 0."""
    from . import expreadout
    fn, raw = _capturing(analytics)
    ages = expreadout.measure(vid, published, now, snaps=snaps, analytics=fn)
    out = {}
    for h in AGES:
        x = ages.get(h) or {}
        if x.get("status"):
            out[AGE_LABEL[h]] = {"status": x["status"]}
            continue
        start = published.date()
        end = start + dt.timedelta(days=max(0, h // 24 - 1))
        cell = {"views": _num(x.get("views")), "pct_viewed": _num(x.get("pct_viewed")),
                "search_pct": _num(x.get("search_pct")),
                "engagement_per_1k": _likes_comments_per_1k(raw.get((vid, start, end)))}
        for k in ("views_src", "views_status", "analytics"):
            if isinstance(x.get(k), str):
                cell[k] = x[k]
        if isinstance(x.get("pct_viewed"), str):
            cell["pct_viewed_status"] = x["pct_viewed"]
        out[AGE_LABEL[h]] = cell
    return out


def _published_at(vid, slug, lang, audit_by_id, approvals, queue):
    a = audit_by_id.get(vid) or {}
    if a.get("visibility") == "public" and a.get("published"):
        try:
            return dt.datetime.fromisoformat(a["published"]).astimezone(ET), "growth-audit.json (YouTube publish time)"
        except ValueError:
            pass
    rec = approvals.get(f"{slug}:short:{PLATFORM[lang]}") or {}
    pub = rec.get("publish")
    if rec.get("state") in DONE_STATES and isinstance(pub, (list, tuple)) and len(pub) == 2:
        try:
            return _slot_dt(*pub), "gate record's publish slot"
        except ValueError:
            pass
    for i in (queue or {}).get("items") or []:
        if isinstance(i, dict) and i.get("slug") == slug and i.get("item", "short") == "short" and i.get(lang):
            try:
                return _slot_dt(i[lang][0], i[lang][1]), "queue slot"
            except (ValueError, IndexError, TypeError):
                break
    return None, "publish time unknown"


def _summary(entries):
    out = {}
    for h in AGES:
        lab = AGE_LABEL[h]
        cell = {}
        for m in METRICS:
            xs = [e["ages"][lab][m] for e in entries if _num((e["ages"].get(lab) or {}).get(m)) is not None]
            cell[m] = {"median": round(statistics.median(xs), 1) if xs else None, "n": len(xs)}
        out[lab] = cell
    return out


def _versus(h_sum, o_sum):
    """How-To medians next to the non-How-To medians at the SAME age: views and engagement as ratios, % viewed and
    search share as differences in points. None where either side has no data."""
    out = {}
    for h in AGES:
        lab = AGE_LABEL[h]
        a, b = h_sum[lab], o_sum[lab]
        row = {}
        for m in ("views", "engagement_per_1k"):
            x, y = a[m]["median"], b[m]["median"]
            row[f"{m}_ratio"] = round(x / y, 2) if x is not None and y else None
        for m in ("pct_viewed", "search_pct"):
            x, y = a[m]["median"], b[m]["median"]
            row[f"{m}_diff_pts"] = round(x - y, 1) if x is not None and y is not None else None
        out[lab] = row
    return out


def _reading(n):
    if n < PRELIM_N:
        return f"preliminary (n={n} < {PRELIM_N})"
    if n < SUSTAINED_N:
        return f"early reading (n={n} < {SUSTAINED_N}): topic selection unchanged"
    return f"n={n}: studio.howto plan moves this family only when 72 h and 7 d agree"


def _howto_like(slug, ep):
    """How-To by name only: the slug or title reads like a How-To, but the episode has no How-To category."""
    text = " ".join([slug.replace("-", " "), str(ep.get("short_title") or ""), str(ep.get("title") or "")])
    return bool(HOWTO_KEY.search(slug) or re.search(r"\bhow\s+to\b|\bc[oó]mo\b", text, re.I))


def _matched(entries):
    """How-Tos with views at BOTH 72 h and 7 d (the ages a sustained reading needs)."""
    return [e for e in entries if all(_num((e["ages"].get(lab) or {}).get("views")) is not None for lab in ("72h", "7d"))]


def learn(now=None, analytics_for=None, offline=False, snaps=None, registries=None, audit=None, approvals=None,
          queue=None, episodes=None, candidates_doc=None, preds=None, compare_max=COMPARE_MAX, config=None):
    """The How-To learning readout, each language alone (see the command notes above)."""
    from . import expreadout, growth
    now, cfg = _now(now), _config(config)
    snaps = growth.snapshots() if snaps is None else snaps
    audit = audit if audit is not None else _read(LEARN / "growth-audit.json", {})
    approvals = approvals if approvals is not None else _read(APPROVALS, {})
    queue = queue if queue is not None else _read(QUEUE, {"items": []})
    doc = candidates_doc if candidates_doc is not None else _read(CANDIDATES, {})
    preds = preds if preds is not None else _predictions()
    out = {"at": now.isoformat(timespec="minutes"),
           "rule": (f"matched ages 24 h / 72 h / 7 d; each language alone; n < {PRELIM_N} preliminary; studio.howto plan "
                    f"moves a family only from n >= {SUSTAINED_N} matched How-Tos with 72 h and 7 d agreeing; a "
                    "comparison is a reading, never a cause (topic, slot, length and publish date all differ); missing "
                    "data is null (n/a), never 0"),
           "metrics": {"views": "views at that age (our snapshots, else YouTube Analytics daily totals; expreadout)",
                       "pct_viewed": "YouTube Analytics average % viewed over the age's day window (10+ views)",
                       "search_pct": "share of views from YouTube search (YT_SEARCH), same window",
                       "engagement_per_1k": "(likes + comments) per 1,000 views, same Analytics row"},
           "langs": {}}
    for lang in LANGS:
        reg = (registries or {}).get(lang) if registries is not None else _read(LEARN / REGISTRY[lang], {})
        a_lang = (audit.get(lang) or {}) if isinstance(audit, dict) else {}
        audit_by_id = {s.get("id"): s for s in a_lang.get("shorts") or [] if isinstance(s, dict)}
        if offline:
            analytics, why = None, "not read (--offline)"
        elif analytics_for is not None:
            analytics = analytics_for(lang)
            why = getattr(analytics, "unavailable", None) if analytics else "not read"
        else:
            analytics = expreadout._analytics_fn(lang)
            why = getattr(analytics, "unavailable", None)
        howtos, others, skipped = [], [], []
        for vid, u in (reg or {}).items():
            if not isinstance(u, dict) or u.get("item", "short") != "short" or not u.get("slug"):
                continue
            slug = u["slug"]
            ep = _episode(slug, episodes)
            if ep is None:
                skipped.append({"video": vid, "slug": slug, "why": "episode file missing"})
                continue
            if ep.get("lane"):  # Dec 24: a video that isn't about GTA 6 is its own test (studio/lanes.py), in neither group
                skipped.append({"video": vid, "slug": slug, "why": "not about GTA 6 (read in its own test)"})
                continue
            if ep.get("trial"):  # Dec 29 (test-week-dec29): a new kind of video at an extra time, in neither group
                skipped.append({"video": vid, "slug": slug, "why": "test-week Short (read by studio.trial)"})
                continue
            published, src = _published_at(vid, slug, lang, audit_by_id, approvals, queue)
            if published is None:
                skipped.append({"video": vid, "slug": slug, "why": src})
                continue
            if published > now:
                skipped.append({"video": vid, "slug": slug, "why": f"scheduled for {published:%Y-%m-%d %I:%M %p} ET"})
                continue
            row = {"video": vid, "slug": slug, "title": u.get("title"), "published": published.isoformat(timespec="minutes"),
                   "published_from": src, "visibility": (audit_by_id.get(vid) or {}).get("visibility"), "_at": published}
            if is_howto(ep, cfg):
                row["family"] = episode_family(slug, ep, doc, preds)
                howtos.append(row)
            elif _howto_like(slug, ep):
                # review Dec 23: an untagged how-to ("...-how-to-raise") is neither group: tag it to count it
                skipped.append({"video": vid, "slug": slug, "why": "How-To by its name but no How-To category: not "
                                "compared (add \"category\": \"how-to\" to the episode to count it)"})
            else:
                others.append(row)
        blk = {"analytics": "read" if analytics and not why else f"unavailable: {why}",
               "analytics_read": bool(analytics) and not why, "howto_published": len(howtos), "skipped": skipped}
        if howtos:
            first = min(r["_at"] for r in howtos) - dt.timedelta(days=COMPARE_LEAD_D)
            pool = sorted([r for r in others if first <= r["_at"] <= now - dt.timedelta(hours=AGES[0])],
                          key=lambda r: r["_at"], reverse=True)[:compare_max]
        else:
            pool = []
        since = settings(cfg).get("since")
        before, after = [], []
        if since:
            try:
                s_dt = _slot_dt(since, "12:00 AM")
            except ValueError:
                s_dt = None
            if s_dt is not None:
                before = sorted([r for r in others if s_dt - dt.timedelta(days=COMPARE_LEAD_D) <= r["_at"] < s_dt],
                                key=lambda r: r["_at"], reverse=True)[:compare_max]
                after = sorted([r for r in others if s_dt <= r["_at"] <= now - dt.timedelta(hours=AGES[0])],
                               key=lambda r: r["_at"], reverse=True)[:compare_max]
        seen = {}
        for r in howtos + pool + before + after:
            if r["video"] not in seen:
                seen[r["video"]] = measure(r["video"], r["_at"], now, snaps=snaps, analytics=analytics)
            r["ages"] = seen[r["video"]]
        if since:
            # owner Dec 23 caveat (Dec 8 frequency review): does the extra daily Short hurt the routine Shorts? The routine
            # (non-How-To) Shorts published in the 14 days before the How-To slot began vs those published since, same ages
            b_sum, a_sum = _summary(before), _summary(after)
            nb, na = len(_matched(before)), len(_matched(after))
            blk["routine_since_howto_slot"] = {
                "since": since, "before": {"n": len(before), "n_matched": nb, "summary": b_sum},
                "after": {"n": len(after), "n_matched": na, "summary": a_sum},
                "after_vs_before": _versus(a_sum, b_sum), "reading": _reading(min(nb, na)),
                "note": "different weeks: season, topics and launch age differ; a drop is a signal to review, not proof"}
        for r in howtos + pool + others:
            r.pop("_at", None)
        o_sum = _summary(pool)
        h_sum = _summary(howtos)
        blk["non_howto"] = {"n": len(pool), "summary": o_sum,
                            "chosen": f"up to {compare_max} newest non-How-To Shorts 24 h+ old, published from "
                                      f"{COMPARE_LEAD_D} days before the first How-To (same weeks; compared age by age)"}
        nm_all = len(_matched(howtos))
        blk["all_howto"] = {"n": len(howtos), "n_matched": nm_all, "summary": h_sum,
                            "vs_non_howto": _versus(h_sum, o_sum), "reading": _reading(nm_all)}
        fams = {}
        for r in howtos:
            fams.setdefault(r["family"], []).append(r)
        blk["families"] = {}
        for f, rows in sorted(fams.items()):
            s = _summary(rows)
            vs = _versus(s, o_sum)
            nm = len(_matched(rows))
            blk["families"][f] = {"n": len(rows), "n_matched": nm, "summary": s, "vs_non_howto": vs,
                                  "views_ratio": {lab: vs[lab]["views_ratio"] for lab in ("24h", "72h", "7d")},
                                  "reading": _reading(nm), "slugs": [r["slug"] for r in rows]}
        blk["howtos"] = howtos
        blk["non_howto_rows"] = pool
        out["langs"][lang] = blk
    return out


def save_learning(res, path=None):
    """Write content/learn/howto-learning.json atomically. A language whose run couldn't read YouTube Analytics keeps
    a stored readout that could (its % viewed / search / engagement would otherwise turn into n/a)."""
    path = Path(path or LEARNING)
    old = _read(path, {})
    data = json.loads(json.dumps(res, ensure_ascii=False, default=str))
    for lang, blk in list(data.get("langs", {}).items()):
        prev = (old.get("langs") or {}).get(lang) if isinstance(old, dict) else None
        if not blk.get("analytics_read") and isinstance(prev, dict) and prev.get("analytics_read"):
            data["langs"][lang] = dict(prev, kept=(f"kept the readout of {old.get('at')}: the {res.get('at')} run had no "
                                                   f"YouTube Analytics ({blk.get('analytics')})"))
    tmp = path.with_name(path.name + ".tmp")
    tmp.write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n")
    os.replace(tmp, path)
    return data


def learn_text(res):
    def v(cell):
        return _cell((cell or {}).get("median"))

    def vn(cell):   # a views median with its n (each age has its own n: younger Shorts haven't reached 7 d)
        cell = cell or {}
        return NA if cell.get("median") is None else f"{cell['median']} (n{cell.get('n', 0)})"

    def x(r):
        return NA if r is None else f"{r}x"
    lines = [f"How-To learning ({res['rule']})"]
    for lang, b in res["langs"].items():
        lines.append(f"\n{lang.upper()}: YouTube Analytics {b['analytics']}; {b['howto_published']} published How-To "
                     f"Short(s); comparison: {b['non_howto']['n']} non-How-To Shorts ({b['non_howto']['chosen']})")
        if b.get("kept"):
            lines.append(f"  {b['kept']}")
        if not b["howto_published"]:
            lines.append("  no published How-To Short yet: nothing to learn from (n=0)")
            continue
        lines.append("  | group | n (matched 72h+7d) | views 24h / 72h / 7d | % viewed 72h | search % 72h | "
                     "likes+comments per 1k 72h | views vs non-How-To 72h / 7d | reading |")
        lines.append("  |---|---|---|---|---|---|---|---|")
        groups = [("all How-Tos", b["all_howto"])] + [(f, x) for f, x in b["families"].items()]
        for name, g in groups:
            s, vs = g["summary"], g["vs_non_howto"]
            lines.append(f"  | {name} | {g['n']} ({g['n_matched']}) | {vn(s['24h']['views'])} / {vn(s['72h']['views'])} / "
                         f"{vn(s['7d']['views'])} | {v(s['72h']['pct_viewed'])} | {v(s['72h']['search_pct'])} | "
                         f"{v(s['72h']['engagement_per_1k'])} | {x(vs['72h']['views_ratio'])} / "
                         f"{x(vs['7d']['views_ratio'])} | {g['reading']} |")
        o = b["non_howto"]["summary"]
        lines.append(f"  | non-How-To | {b['non_howto']['n']} | {vn(o['24h']['views'])} / {vn(o['72h']['views'])} / "
                     f"{vn(o['7d']['views'])} | {v(o['72h']['pct_viewed'])} | {v(o['72h']['search_pct'])} | "
                     f"{v(o['72h']['engagement_per_1k'])} | - | comparison group |")
        rs = b.get("routine_since_howto_slot")
        if rs:
            r72, r7 = rs["after_vs_before"]["72h"]["views_ratio"], rs["after_vs_before"]["7d"]["views_ratio"]
            lines.append(f"  routine Shorts since the How-To slot began ({rs['since']}): {rs['after']['n']} after vs "
                         f"{rs['before']['n']} in the 14 days before; views 72h {vn(rs['after']['summary']['72h']['views'])}"
                         f" vs {vn(rs['before']['summary']['72h']['views'])} ({x(r72)}), 7d ratio {x(r7)}; {rs['reading']}"
                         f" ({rs['note']})")
        if b["skipped"]:
            lines.append(f"  not measured: {len(b['skipped'])} upload(s) (scheduled, publish time unknown, no episode file, "
                         "or How-To by name without the category)")
    return "\n".join(lines)


def main(argv=None):
    ap = argparse.ArgumentParser(prog="python -m studio.howto", description="Daily How-To slot: status / plan / fill / learn "
                                 "(owner Dec 23, decision howto-daily-dec23; docs/HOWTO.md)")
    sub = ap.add_subparsers(dest="cmd")
    s = sub.add_parser("status")
    s.add_argument("--days", type=int, default=7)
    s.add_argument("--check", action="store_true")
    s.add_argument("--json", action="store_true")
    p = sub.add_parser("plan")
    p.add_argument("--lang", choices=LANGS)
    p.add_argument("--n", type=int, default=7)
    p.add_argument("--leads", type=int, default=5)
    p.add_argument("--json", action="store_true")
    f = sub.add_parser("fill")
    f.add_argument("--days", type=int, default=3)
    f.add_argument("--lang", choices=LANGS)
    f.add_argument("--dry-run", action="store_true")
    f.add_argument("--json", action="store_true")
    lr = sub.add_parser("learn")
    lr.add_argument("--save", action="store_true")
    lr.add_argument("--offline", action="store_true")
    lr.add_argument("--json", action="store_true")
    a = ap.parse_args(sys.argv[1:] if argv is None else argv)
    if a.cmd == "status":
        st = status(days=a.days)
        print(json.dumps(st, ensure_ascii=False, indent=1) if a.json else status_text(st))
        if a.check and st["problems"]:
            raise SystemExit(1)
    elif a.cmd == "plan":
        res = plan(lang=a.lang, n=a.n, leads=a.leads)
        print(json.dumps(res, ensure_ascii=False, indent=1) if a.json else plan_text(res, a.n))
    elif a.cmd == "fill":
        res = fill(days=a.days, lang=a.lang, dry_run=a.dry_run)
        print(json.dumps(res, ensure_ascii=False, indent=1, default=str) if a.json else fill_text(res))
    elif a.cmd == "learn":
        res = learn(offline=a.offline)
        if a.save:
            res = save_learning(res)
        print(json.dumps(res, ensure_ascii=False, indent=1, default=str) if a.json else learn_text(res))
        if a.save:
            print(f"\nsaved: {LEARNING.relative_to(ROOT)}")
    else:
        ap.print_help()


if __name__ == "__main__":
    main()
