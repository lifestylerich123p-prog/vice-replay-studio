"""Videos that aren't about GTA 6 (owner Dec 24, decision brand-lanes-dec24: "look for a way that we do videos and short
that dont depend so much on gta6 and we can start expanding our brand without alienating views" + the computer lane).

An episode says `"lane": "console"` (or another name in config/channel.json `lanes.names`). Nothing in the gate gets
weaker for it: facts, rights, QA, duplicates, slots and daily caps are the same. Only what assumed GTA 6 changes:

- the title names its own subject (a word from the lane's list) instead of "GTA 6", and never uses GTA's name: these
  videos test whether people watch without it, and a borrowed name would be misleading metadata;
- no Rockstar material anywhere in it: no official screenshot, map, trailer or game capture, in a segment or behind a
  card (automatic card photos are off). Pictures are our own (media/art/, media/diagrams/, media/hardware/) or our set;
- its own hashtags, tags, playlist, follow badge, subscribe line and "not affiliated with" line;
- at most `lanes.max_per_week` such Shorts per language in any 7 days and `lanes.max_per_day` a day, so GTA 6 stays the
  core of the channel. They don't count as reserves and studio.howto fill never picks them: booked by hand, fixed dates.

    python -m studio.lanes                       # what is booked per lane and language, and the weekly limit
    python -m studio.lanes check episodes/<slug>.json
"""
import argparse
import datetime as dt
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CHANNEL = {"en": "https://www.youtube.com/@ViceReplayTV-q8s", "es": "https://www.youtube.com/@vicereplayes"}
GTA = re.compile(r"\bgta\s*\d*|\bgta(6|vi|v)\b|grand theft auto|rockstar|vice city|leonida", re.I)
ROCKSTAR_MEDIA = re.compile(r"media/(official|trailer|gameplay|site|campaign)/", re.I)
ROCKSTAR_CARDS = {"map", "route", "area"}  # cards drawn on Rockstar's official map (studio/mappins.py)


def cfg(config=None):
    """The `lanes` block with defaults (off when it is missing)."""
    if config is None:
        try:
            config = json.loads((ROOT / "config" / "channel.json").read_text())
        except (OSError, ValueError):
            config = {}
    c = config.get("lanes") or {}
    return {"on": bool(c.get("on")), "max_per_week": int(c.get("max_per_week", 2)),
            "max_per_day": int(c.get("max_per_day", 1)), "names": c.get("names") or {}}


def lane(ep):
    """The episode's lane name, or None for a GTA 6 video."""
    return str((ep or {}).get("lane") or "").strip().lower() or None


def _words(name, config=None):
    return [str(w) for w in (cfg(config)["names"].get(name) or {}).get("title_words") or []]


def title_problem(ep, title, config=None):
    """Why this title may not be used, or None. A GTA 6 video must say GTA (owner Nov 28); a lane video must name its
    own subject and leave GTA out."""
    name = lane(ep)
    title = title or ""
    if not name:
        return None if "GTA" in title.upper() else f"title doesn't mention GTA 6: {title!r}"
    hit = GTA.search(title)
    if hit:
        return f"title of a '{name}' video uses {hit.group(0)!r}: these videos stand on their own subject: {title!r}"
    words = _words(name, config)
    if not any(re.search(rf"(?<!\w){re.escape(w)}(?!\w)", title, re.I) for w in words):
        return f"title of a '{name}' video doesn't name its subject ({', '.join(words[:8])}): {title!r}"
    return None


def _segments(ep):
    yield from (("main", s) for s in ep.get("segments") or [])
    yield from (("short", s) for s in ep.get("short") or [])
    for sh in ep.get("shorts") or []:
        yield from ((sh.get("id") or "short", s) for s in sh.get("segments") or [])


def _strings(x):
    if isinstance(x, dict):
        for v in x.values():
            yield from _strings(v)
    elif isinstance(x, (list, tuple)):
        for v in x:
            yield from _strings(v)
    elif isinstance(x, str):
        yield x


def problems(ep, config=None):
    """Blockers for a lane video (an empty list for a GTA 6 video): switch, known lane, no Rockstar material, no GTA
    hashtags or tags."""
    name = lane(ep)
    if not name:
        return []
    c, out = cfg(config), []
    if not c["on"]:
        out.append("videos without GTA 6 are switched off (config/channel.json lanes.on)")
    if name not in c["names"]:
        out.append(f"unknown lane {name!r} (config/channel.json lanes.names: {', '.join(c['names']) or 'none'})")
    if ep.get("renderer") == "nightwalk":
        out.append("the night scenes are drawn after GTA 6 places: not in a video without GTA 6")
    for item, s in _segments(ep):
        for key in ("chart", "chart_es"):
            kind = (s.get(key) or {}).get("type")
            if kind in ROCKSTAR_CARDS or (s.get(key) or {}).get("pin"):
                out.append(f"{item}: a '{kind}' card is drawn on Rockstar's map: not in a video without GTA 6")
        bad = next((v for k, val in s.items() if not k.startswith("_") for v in _strings(val) if ROCKSTAR_MEDIA.search(v)), None)
        if bad:
            out.append(f"{item}: uses {bad}: no Rockstar material or game capture in a video without GTA 6")
    for key in ("thumbnail", "thumbnail_es"):
        bad = next((v for v in _strings(ep.get(key)) if ROCKSTAR_MEDIA.search(v)), None)
        if bad:
            out.append(f"{key}: uses {bad}: no Rockstar material in a video without GTA 6")
    named = [t for key in ("hashtags", "tiktok_hashtags", "tags", "tags_es") for t in ep.get(key) or [] if GTA.search(str(t))]
    named += [t for t in (ep.get("short_es") or {}).get("tags") or [] if GTA.search(str(t))]
    if named:
        out.append(f"hashtags or tags name GTA ({', '.join(map(str, named[:3]))}): misleading on a video without GTA 6")
    return list(dict.fromkeys(out))


MODS = re.compile(r"\bmods?\b|\bmodd(?:ed|ing)\b", re.I)
LINK = re.compile(r"https?://(?:www\.)?([a-z0-9.-]+)", re.I)
MOD_LINKS_OK = re.compile(r"(^|\.)(vicereplay\.com|youtube\.com|youtu\.be|rockstargames\.com|take2games\.com|playstation\.com|"
                          r"xbox\.com)$", re.I)


def mod_problems(ep, *texts):
    """Any video that talks about mods (GTA 6 or not; content/mods-rules.md, Dec 24): its public words link only to our
    own or the platform makers' pages, never to a mod, a mod site or a tool (accounts have been stolen through mods)."""
    words = [w for k in ("title", "short_title", "short_description", "pinned_comment", "short_pinned_comment_es", "short_es",
                         "description") for w in _strings(ep.get(k))] + [t for t in texts if t]
    if not any(MODS.search(w) for w in words):
        return []
    bad = sorted({h.lower() for w in words for h in LINK.findall(w) if not MOD_LINKS_OK.search(h)})
    return [f"a video about mods links to {', '.join(bad)}: only our own and official pages (content/mods-rules.md)"] if bad else []


def text_problems(ep, *texts):
    """Blockers for the final public words (title, description as sent) of a lane video: they never name the game or its
    makers, whichever code added the line (Dec 24: the skeptics found three such lines)."""
    if not lane(ep):
        return []
    hits = [m.group(0) for t in texts for m in (GTA.search(t or ""),) if m]
    return [f"the final text of a video without GTA 6 says {hits[0]!r}"] if hits else []


def _spec(ep, config=None):
    return cfg(config)["names"].get(lane(ep)) or {}


def _pick(ep, key, lang, default, config=None):
    v = _spec(ep, config).get(key)
    v = v.get(lang) if isinstance(v, dict) else v
    return v or default


def hashtags(ep, lang="en", config=None):
    return list(_pick(ep, "hashtags", lang, ["gaming"], config))


def base_tags(ep, lang="en", config=None):
    """The channel basics added after the video's own tags (GTA 6 videos: youtube_upload.BASE_TAGS / TAGS_ES)."""
    return list(_pick(ep, "tags", lang, ["gaming tips"] if lang == "en" else ["trucos gaming"], config)) + ["Vice Replay"]


def playlist(ep, lang="en", config=None):
    return _pick(ep, "playlist", lang, "Gaming Help" if lang == "en" else "Ayuda para tu consola y PC", config)


def badge(lang="en"):
    return "SÍGUENOS PARA MÁS" if lang == "es" else "FOLLOW FOR MORE"


def subscribe_line(lang="en"):
    return ("🔔 Suscríbete a Vice Replay: " if lang == "es" else "🔔 Subscribe to Vice Replay: ") \
        + CHANNEL[lang] + "?sub_confirmation=1"


def fan_line(ep, lang="en", config=None):
    """Who we are not: the brands this lane talks about, never Rockstar (nothing of theirs is in the video)."""
    who = (ep.get("not_affiliated") or {}).get(lang) or _pick(ep, "not_affiliated", lang, None, config)
    if lang == "es":
        return (f"Vice Replay es un canal independiente, no afiliado con {who or 'ninguna de las marcas mencionadas'}. "
                "Los nombres de productos son marcas de sus dueños.")
    return (f"Vice Replay is an independent channel, not affiliated with {who or 'any brand mentioned'}. "
            "Product names are trademarks of their owners.")


def booked_days(name_or_none, lang, day, skip=None, queue=None, episodes=None):
    """The dates of lane Shorts booked for `lang` within 6 days of `day`, without `skip` (a slug). name None = every lane."""
    episodes = episodes or ROOT / "episodes"
    if queue is None:
        try:
            queue = json.loads((ROOT / "content" / "learn" / "approved_queue.json").read_text()).get("items") or []
        except (OSError, ValueError):
            queue = []
    days = []
    for it in queue:
        slot = it.get(lang)
        if not slot or it.get("item") == "main" or it.get("slug") == skip:
            continue
        try:
            d = dt.date.fromisoformat(slot[0])
        except (TypeError, ValueError):
            continue
        if abs((d - day).days) > 6:
            continue
        try:
            ep = json.loads((Path(episodes) / f"{it['slug']}.json").read_text())
        except (OSError, ValueError):
            continue
        if lane(ep) and name_or_none in (None, lane(ep)):
            days.append(d)
    return days


def week_count(name_or_none, lang, day, skip=None, queue=None, episodes=None):
    """How many of them the busiest 7-day window holding `day` has."""
    days = booked_days(name_or_none, lang, day, skip, queue, episodes)
    return max((sum(1 for d in days if 0 <= (d - (day - dt.timedelta(days=6 - k))).days <= 6) for k in range(7)), default=0)


def slot_problem(ep, lang, when, config=None):
    """A lane Short takes only the daily How-To slot (`when` = the slot, a datetime in New York time): the other slots
    stay with GTA 6."""
    from . import howto
    if not lane(ep) or howto.is_howto_slot(lang, when.strftime("%I:%M %p").lstrip("0"), config):
        return None
    return f"a video without GTA 6 goes only in the {lang.upper()} How-To slot, not at {when.strftime('%I:%M %p').lstrip('0')}"


def week_problem(ep, lang, day, config=None, queue=None, episodes=None):
    """Why this lane Short may not take a slot on `day` (the weekly limit), or None."""
    if not lane(ep):
        return None
    cap, daily = cfg(config)["max_per_week"], cfg(config)["max_per_day"]
    if booked_days(None, lang, day, skip=ep.get("slug"), queue=queue, episodes=episodes).count(day) >= daily:
        return f"another video without GTA 6 is booked in {lang.upper()} on {day} (max {daily} a day)"
    n = week_count(None, lang, day, skip=ep.get("slug"), queue=queue, episodes=episodes)
    if n >= cap:
        return f"already {n} videos without GTA 6 booked in {lang.upper()} within 7 days of {day} (max {cap} a week)"
    return None


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="cmd")
    k = sub.add_parser("check")
    k.add_argument("episode")
    a = ap.parse_args(argv)
    c = cfg()
    if a.cmd == "check":
        ep = json.loads(Path(a.episode).read_text())
        bad = problems(ep)
        langs = ep.get("languages") or ["en", "es"]
        for lang, t in (("en", ep.get("short_title")), ("es", (ep.get("short_es") or {}).get("title"))):
            p = t and lang in langs and title_problem(ep, t)
            bad += [f"{lang}: {p}"] if p else []
        print(f"{ep.get('slug')}: lane {lane(ep) or 'none (GTA 6 video)'}: " + ("OK" if not bad else ""))
        for b in bad:
            print("  BLOCKER", b)
        return 1 if bad else 0
    print(f"videos without GTA 6: {'on' if c['on'] else 'OFF'}, max {c['max_per_week']} a week per language")
    try:
        items = json.loads((ROOT / "content" / "learn" / "approved_queue.json").read_text()).get("items") or []
    except (OSError, ValueError):
        items = []
    for it in items:
        f = ROOT / "episodes" / f"{it.get('slug')}.json"
        name = lane(json.loads(f.read_text())) if f.exists() else None
        if name:
            print(f"- {it['slug']} ({name}): " + ", ".join(f"{g.upper()} {' '.join(it[g])}" for g in ("en", "es") if it.get(g)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
