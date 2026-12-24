"""Booked backlog by kind (owner Nov 29: "Classify future content by time-sensitive, evergreen, search-driven,
experimental, connected tutorial, gameplay verification required").

    python -m studio.backlog            # writes content/learn/backlog-classes.md and prints the counts + freshness risks
    python -m studio.backlog --demand   # + YouTube autocomplete check per topic (EN + ES; free, cached)
    python -m studio.backlog opportunities  # each demand topic: phrase, intent, competition (~101 units), title/opening/site fit
    python -m studio.backlog proposals  # checks content/learn/proposals.json (12 fields each) + the 50/25/15/10 split

Read-only: it never moves a booking (protected bookings and the 2-swaps-a-week limit stay with studio.schedule). Classes
can overlap; "evergreen" = not time-sensitive. Evidence for each tag:
  time-sensitive        events / deals / patches / launch-week topics (they go stale; booked > 14 days out = a risk)
  search-driven         the topic matches a phrase people searched to find us (content/learn/search-terms.json)
                        or a recurring player question (content/learn/topic-backlog.json)
  experimental          marked experiment, or a ranking/quiz/tier format (owner: experiments only)
  connected tutorial    a how-to inside a content cluster (content/learn/clusters.json)
  gameplay verification the owner's capture list says real gameplay would show it (rights/gameplay-clips.json), or a
                        how-to whose instructions rest on guides only (no official/visual source in its ledger)
"""
import datetime as dt
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LEARN = ROOT / "content" / "learn"
TIMELY = re.compile(r"game-awards|black-friday|deal|patch|update|launch|week-one|first-to|record|stream|numbers|christmas", re.I)
EXPERIMENT = re.compile(r"tier|ranked|quiz|versus|-vs-|guess", re.I)
HOWTO = re.compile(r"how|howto|como|cómo|skip|switch|photo-mode|sell|keep|fast-travel|tutorial|checklist", re.I)
STOP = set("gta 6 vi in the a of to where is how what de el la en los las dónde donde cómo como".split())


def _load(p, default):
    try:
        return json.loads(Path(p).read_text())
    except (OSError, ValueError):
        return default


def _words(text):
    return {w for w in re.findall(r"[a-záéíóúñ0-9]+", (text or "").lower()) if w not in STOP and len(w) > 2}


def classify(item, ep, search_phrases, recurring, cluster_of, shot_slugs):
    slug = item["slug"]
    tags, why = [], {}
    if TIMELY.search(slug) or item.get("priority") == "timely":
        tags.append("time-sensitive"); why["time-sensitive"] = "event/deal/patch/launch topic"
    else:
        tags.append("evergreen")
    topic = _words(slug.replace("-", " ") + " " + (ep.get("short_title") or "") + " " + ((ep.get("short_es") or {}).get("title") or ""))
    hit = next((p for p in search_phrases if _words(p) and _words(p) <= topic), None)
    rec = next((q for q in recurring if _words(q) and len(_words(q) & topic) >= 2), None)
    if hit or rec:
        tags.append("search-driven"); why["search-driven"] = f"searched: {hit!r}" if hit else f"recurring question: {rec!r}"
    if ep.get("experiment") or item.get("experiment") or EXPERIMENT.search(slug):
        tags.append("experimental"); why["experimental"] = "experiment flag or ranking/quiz format"
    clusters = cluster_of.get(slug, set())
    if HOWTO.search(slug) and clusters:
        tags.append("connected tutorial"); why["connected tutorial"] = ", ".join(sorted(clusters))
    official = any(e.get("type") == "official" or e.get("checked") in ("direct", "visual")
                   for c in ep.get("claims") or [] for e in c.get("evidence") or [])
    if slug in shot_slugs or (HOWTO.search(slug) and ep.get("claims") and not official):
        tags.append("gameplay verification"); why["gameplay verification"] = (
            "on the owner's capture list" if slug in shot_slugs else "how-to backed by guides only")
    return tags, why


GENERIC = set("gta 6 vi where how what find location locations get to the a in de el la en los las dónde donde cómo "
               "como está esta encontrar ubicación shorts has have this that here your you is are can its it one "
               "más mas fácil facil del aquí aqui esconde tiene hay este eso son que qué por para una uno tu sus mejor "
               "primera primer nuevo existe así asi solo sólo".split())


def topic_words(slug, ep, lang):
    """The topic in plain words, from the title's lead phrase (what a viewer would type: 'GTA 6 helicopter location: the
    easiest...' -> helicopter location), falling back to the slug. Spanish uses the Spanish title."""
    title = (ep.get("short_es") or {}).get("title") if lang == "es" else ep.get("short_title")
    if title:
        lead = re.split(r"[:|—!?¿¡(]|\.\.\.", re.sub(r"#\S+", " ", title), maxsplit=1)
        lead = lead[0] if re.sub(r"gta ?(6|vi)", "", lead[0].lower()).strip(" ,") else " ".join(lead[:2])
        words = [w for w in re.findall(r"[a-záéíóúñü0-9]+", lead.lower()) if w not in GENERIC and len(w) > 2]
        if words:
            return words[:3]
    src = re.sub(r"^gta6?-|-(where|es|how|howto)$", "", slug).replace("-", " ")
    return [w for w in re.findall(r"[a-záéíóúñü0-9]+", src) if w not in GENERIC and len(w) > 2][:3]


def autocomplete(rows, suggest=None, cache=None):
    """Observed PUBLIC demand: does YouTube's autocomplete complete 'gta 6 <topic>' with the topic (EN + ES)?
    Free (suggestqueries.google.com). Cached per topic in content/learn/backlog-demand.json."""
    if suggest is None:
        from .topicscan import suggest
    persist = cache is None  # a test's cache is never written to the real file
    cache = cache if cache is not None else _load(LEARN / "backlog-demand.json", {})
    for r in rows:
        ep = _load(ROOT / "episodes" / f"{r['slug']}.json", {})
        for lang in ("en", "es"):
            words = topic_words(r["slug"], ep, lang)
            if not words:
                continue
            q = "gta 6 " + " ".join(words[:2])
            if q not in cache:
                try:
                    cache[q] = suggest(q, lang)
                except Exception as e:  # noqa: BLE001 - network refusal = unknown, never "no demand"
                    cache[q] = {"error": type(e).__name__}
            res = cache[q]
            if isinstance(res, dict):
                r.setdefault("autocomplete", {})[lang] = "unavailable"
            else:
                # only suggestions about GTA 6 itself count (not "gta 5" / "gta online" / other games)
                hits = [x for x in res if all(w in x.lower() for w in words[:2]) and re.search(r"gta ?(6|vi)\b", x.lower())]
                r.setdefault("autocomplete", {})[lang] = hits[:3]
    if persist:
        (LEARN / "backlog-demand.json").write_text(json.dumps(cache, indent=1, ensure_ascii=False) + "\n")
    return rows


def run(today=None, with_autocomplete=False):
    today = today or dt.date.today()
    q = _load(LEARN / "approved_queue.json", {"items": []})["items"]
    terms = _load(LEARN / "search-terms.json", {}).get("terms") or []
    search_phrases = [t.get("insightTrafficSourceDetail", "") for t in terms if (t.get("views") or 0) >= 20]
    bl = _load(LEARN / "topic-backlog.json", {})
    rec_src = bl.get("topics", bl) if isinstance(bl, dict) else {}
    # Dec 23 (pc-coverage-dec23 review): a never_promote topic (scam / piracy / no-console intent such as "free ps5")
    # is never a player question, so it never tags a booked Short "search-driven" (as in topicscan.main / oppscore)
    recurring = [k for k, v in (rec_src.items() if isinstance(rec_src, dict) else [])
                 if isinstance(v, dict) and v.get("recurring") and not v.get("never_promote")]
    cluster_of = {}
    for name, c in (_load(LEARN / "clusters.json", {}).get("clusters") or {}).items():
        if isinstance(c, dict):
            for key in ("booked", "published_en", "published_es", "unbooked_drafts"):
                for s in c.get(key) or []:
                    cluster_of.setdefault(s, set()).add(name)
    shots = _load(ROOT / "rights" / "gameplay-clips.json", {}).get("shot_list_to_videos") or {}
    shot_slugs = {s for v in shots.values() for s in v}
    rows = []
    for it in q:
        slots = [x for x in (it.get("en"), it.get("es")) if x and x[0] >= today.isoformat()]  # upcoming slots only
        if it.get("paused") or not slots:
            continue
        ep = _load(ROOT / "episodes" / f"{it['slug']}.json", {})
        tags, why = classify(it, ep, search_phrases, recurring, cluster_of, shot_slugs)
        first = min(dt.date.fromisoformat(s[0]) for s in slots)
        risk = "time-sensitive and booked 14+ days out" if "time-sensitive" in tags and (first - today).days > 14 else ""
        up = lambda x: x if x and x[0] >= today.isoformat() else None
        rows.append({"slug": it["slug"], "first": first.isoformat(), "en": up(it.get("en")), "es": up(it.get("es")),
                     "tags": tags, "why": why, "risk": risk})
    rows.sort(key=lambda r: r["first"])
    if with_autocomplete:
        autocomplete(rows)
        for r in rows:
            ac = r.get("autocomplete") or {}
            seen = [lang for lang, v in ac.items() if isinstance(v, list) and v]
            if seen and "search-driven" not in r["tags"]:
                r["tags"].append("search-driven")
            if seen:
                r["why"]["search-driven"] = (r["why"].get("search-driven", "") + "; " if "search-driven" in r["why"] else "") + \
                    "autocomplete " + "/".join(seen) + ": " + "; ".join(f"{ac[l][0]!r}" for l in seen)
            r["demand"] = ("observed: our search traffic" if "searched:" in r["why"].get("search-driven", "") else
                           "observed: YouTube autocomplete" if seen else
                           "unknown (autocomplete unavailable)" if "unavailable" in ac.values() else "none observed")
    counts = {}
    for r in rows:
        for t in r["tags"]:
            counts[t] = counts.get(t, 0) + 1
    lines = [f"# Booked backlog by kind ({today}; `python -m studio.backlog`, read-only)", "",
             f"{len(rows)} booked Shorts not yet past their slots. " + ", ".join(f"{k}: {v}" for k, v in sorted(counts.items())), "",
             "| First slot | Short | EN | ES | Kinds | Demand | Evidence | Risk |", "|---|---|---|---|---|---|---|---|"]
    for r in rows:
        lines.append(f"| {r['first']} | {r['slug']} | {' '.join(r['en'] or ['-'])} | {' '.join(r['es'] or ['-'])} | "
                     f"{', '.join(r['tags'])} | {r.get('demand', 'not checked')} | "
                     f"{'; '.join(f'{k}: {v}' for k, v in r['why'].items())} | {r['risk']} |")
    (LEARN / "backlog-classes.md").write_text("\n".join(lines) + "\n")
    return rows, counts


# --- Proposal records (owner Nov 29: "For every newly proposed Short, record ...") + the production-allocation test ---
PROPOSAL_FIELDS = ("audience", "question", "search_phrase", "demand", "competition", "facts", "usefulness", "related",
                   "website", "expected", "production", "primary")
DEMAND_TYPES = ("observed: our search traffic", "observed: YouTube autocomplete", "observed: Search Console",
                "competitor outlier", "estimated")
PRIMARY = {"search-demand": 50, "connected-tutorial": 25, "competitor": 15, "experiment": 10}  # provisional test


def check_proposals(items):
    """Problems per proposal (missing fields, unknown demand type/primary) and the share of each primary category."""
    probs, counts = [], {k: 0 for k in PRIMARY}
    for p in items:
        key = p.get("key", "?")
        miss = [f for f in PROPOSAL_FIELDS if not p.get(f)]
        if miss:
            probs.append(f"{key}: missing {', '.join(miss)}")
        d = p.get("demand") or {}
        if d and d.get("type") not in DEMAND_TYPES:
            probs.append(f"{key}: demand type must be one of {DEMAND_TYPES}")
        if p.get("primary") not in PRIMARY:
            probs.append(f"{key}: primary must be one of {tuple(PRIMARY)} (one per video, no double counting)")
        else:
            counts[p["primary"]] += 1
    n = sum(counts.values()) or 1
    share = {k: round(100 * v / n) for k, v in counts.items()}
    return probs, counts, share


# --- Search opportunities (owner Nov 29: "Convert search interest into actual traffic") ------------------------------
INTENT = [("how-to", re.compile(r"\b(how|cómo|como|guide|guía|tutorial|switch|skip|sell|keep|vender|cambiar)\b")),
          ("location", re.compile(r"\b(where|location|dónde|donde|ubicación|ubicacion|map|mapa|find)\b"))]


def intent_of(phrase):
    for name, rx in INTENT:
        if rx.search(phrase):
            return name
    return "topic (answer what/where it is)"


def competition(phrase, lang, call=None, published_after="2026-11-19T00:00:00Z"):
    """Who already answers it on YouTube: GTA 6 videos since launch whose title has the phrase's words; top views.
    ~101 units (search.list + videos.list). Never a volume estimate."""
    if call is None:
        from .learn import call
    words = [w for w in re.findall(r"[a-záéíóúñü0-9]+", phrase.lower()) if w not in GENERIC and len(w) > 2]
    s = call("search", part="snippet", q=phrase, type="video", maxResults=10, order="relevance",
             publishedAfter=published_after, relevanceLanguage=lang)
    ids = [i["id"]["videoId"] for i in s.get("items", [])]
    match = [i for i in s.get("items", []) if all(w in i["snippet"]["title"].lower() for w in words[:2])]
    views = {}
    if ids:
        v = call("videos", part="statistics,snippet", id=",".join(ids))
        views = {x["id"]: int(x["statistics"].get("viewCount", 0)) for x in v.get("items", [])}
    top = sorted((views.get(i["id"]["videoId"], 0) for i in match), reverse=True)
    return {"answering_videos": len(match), "of": len(ids), "top_views": top[:3]}


def opportunities(rows, call=None, cache=None):
    """One row per booked Short with OBSERVED demand: phrase, intent, competition, title fit, opening, demo, site."""
    persist = cache is None
    cache = cache if cache is not None else _load(LEARN / "search-competition.json", {})
    guides = " ".join(json.dumps(_load(f, {}).get("title", "")) for f in (ROOT / "site" / "guides").glob("*.json")).lower()
    pins = " ".join(p["en"]["t"] + " " + p.get("es", {}).get("t", "") + " " + " ".join(p.get("aliases", []))
                    for p in (_load(ROOT / "site" / "map-pins.json", {}).get("pins") or [])).lower()
    out = []
    for r in rows:
        ac = r.get("autocomplete") or {}
        for lang in ("en", "es"):
            hits = ac.get(lang)
            if not (isinstance(hits, list) and hits) or not r.get(lang):
                continue
            phrase = hits[0]
            ep = _load(ROOT / "episodes" / f"{r['slug']}.json", {})
            title = (ep.get("short_title") if lang == "en" else (ep.get("short_es") or {}).get("title")) or ""
            words = topic_words(r["slug"], ep, lang)[:2]
            key = f"{lang}:{phrase}"
            if key not in cache:
                try:
                    cache[key] = competition(phrase, lang, call=call)
                except BaseException as e:  # noqa: BLE001 - quota/network: unknown, never zero competition
                    cache[key] = {"error": type(e).__name__}
            comp = cache[key]
            seg0 = (ep.get("short") or [{}])[0]
            first = (seg0.get("headline_es" if lang == "es" else "headline") or "") + " " + (seg0.get("text_es" if lang == "es" else "text") or "")
            title_fit = ("leads with it" if all(w in title.lower()[:len(phrase) + 12] for w in words) else
                         "contains it" if all(w in title.lower() for w in words) else "missing the phrase")
            opening = "answer in the first line" if all(w in first.lower() for w in words) else "topic not named in the first line"
            demo = "owner gameplay planned" if "gameplay verification" in r["tags"] else "official map/photo cards"
            site = "guide/pin covers it" if any(w in guides or w in pins for w in words) else "no site page/pin yet"
            todo = []
            if title_fit == "missing the phrase":
                todo.append("title: use the searched phrase")
            if opening.startswith("topic not"):
                todo.append("opening: name the answer in line 1")
            if site.startswith("no site"):
                todo.append("site: add a FAQ/section or pin (2+ sources)")
            out.append({"slug": r["slug"], "lang": lang, "slot": " ".join(r[lang]), "phrase": phrase, "intent": intent_of(phrase),
                        "competition": comp, "title_fit": title_fit, "opening": opening, "demo": demo, "site": site,
                        "next": "; ".join(todo) or "ready as is"})
    if persist:
        (LEARN / "search-competition.json").write_text(json.dumps(cache, indent=1, ensure_ascii=False) + "\n")
    return out


def main():
    import sys
    # Dec 23 (lesson L-topicscan-help-scans): --help or an unknown option prints the usage and changes nothing
    if any(a.startswith("-") and a not in ("--demand",) for a in sys.argv[1:]):
        print(__doc__)
        raise SystemExit(0 if any(a in ("-h", "--help") for a in sys.argv[1:]) else 2)
    if sys.argv[1:2] == ["proposals"]:
        data = _load(LEARN / "proposals.json", {"proposals": []})
        probs, counts, share = check_proposals(data.get("proposals", []))
        for x in probs:
            print("! " + x)
        print("primary categories: " + ", ".join(f"{k} {counts[k]} ({share[k]}% vs target {PRIMARY[k]}%)" for k in PRIMARY))
        return
    if sys.argv[1:2] == ["opportunities"]:
        rows, _ = run(with_autocomplete=True)
        ops = opportunities(rows)
        lines = ["# Search opportunities in the booked backlog (python -m studio.backlog opportunities)", "",
                 "Observed demand = the phrase appears in YouTube autocomplete (search INTEREST, not verified volume) or in our own "
                 "search traffic. Competition = GTA 6 videos since Nov 19 whose title has the phrase (YouTube search, top 10). "
                 "Measure real discovery after publishing (YT_SEARCH views per Short at matched ages, studio.growth).", "",
                 "| Slot | Short | Lang | Phrase | Intent | Competition (answering/top10, top views) | Title | Opening | Demo | Site | Next |",
                 "|---|---|---|---|---|---|---|---|---|---|---|"]
        for o in sorted(ops, key=lambda x: x["slot"]):
            c = o["competition"]
            comp = (f"{c['answering_videos']}/{c['of']}, {', '.join(f'{v:,}' for v in c['top_views']) or '-'}"
                    if "answering_videos" in c else f"unavailable ({c.get('error')})")
            lines.append(f"| {o['slot']} | {o['slug']} | {o['lang']} | {o['phrase']} | {o['intent']} | {comp} | {o['title_fit']} | "
                         f"{o['opening']} | {o['demo']} | {o['site']} | {o['next']} |")
        (LEARN / "search-opportunities.md").write_text("\n".join(lines) + "\n")
        print(f"{len(ops)} demand opportunities -> content/learn/search-opportunities.md")
        return
    rows, counts = run(with_autocomplete="--demand" in sys.argv)
    print(f"{len(rows)} booked Shorts: " + ", ".join(f"{k} {v}" for k, v in sorted(counts.items())))
    for r in rows:
        if r["risk"]:
            print(f"  ! {r['slug']} ({r['first']}): {r['risk']}")
    print("-> content/learn/backlog-classes.md")


if __name__ == "__main__":
    main()
