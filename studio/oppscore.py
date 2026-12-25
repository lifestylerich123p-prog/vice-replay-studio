"""Opportunity scoring for UNPRODUCED topics (owner Nov 28: "Build an intelligent opportunity-scoring system").

    python -m studio.oppscore            # ranks content/learn/map-candidates.json topics not yet produced, per language
    python -m studio.oppscore --no-news  # skip the Google News freshness lookups (offline)
    python -m studio.oppscore record <topic-key> <episode-slug> --lang en|es   # predicted score, BEFORE production
    python -m studio.oppscore evaluate   # predictions vs actual views at 72 h, per language (needs 8+ per language)

Weights live in config/channel.json "opportunity_weights" (owner's starting hypothesis: search 25, freshness 20,
history 20, usefulness 15, competition 10, website 5, monetization 5); tune them from results, not by feel.
Every factor is 0..1 from OUR data, or None when we have no data: a None factor is left out and the score is
re-weighted over what exists ("coverage" says how much of the weight had data). Never a made-up number.

  search      YouTube search terms that brought us views (the newest of search-terms.json / analytics.json for
              English, analytics-es.json for Spanish, growth-audit.json as the fallback) +
              Google/Bing autocomplete rank (latest content/learn/search-demand-*.md). No match = None (our data only
              covers top searches; absence isn't proof of zero demand).
  freshness   Google News headlines in the last 7 days mentioning the topic (free RSS), 0 = none found.
  history     this channel's median views for the topic's category (studio.growth patterns) vs the channel median.
  usefulness  heuristic by family (where/how answers and platform how-tos 1.0, creatures/secrets 0.6): a heuristic.
  competition None until the Sunday scout records coverage per topic.
  website     a Search Console page about the topic has impressions (0.5-1.0) or autocomplete marks it a GAP (1.0).
  monetization relevant gear/hardware topics 1.0, shopping/vehicles 0.3, else 0 (affiliate rules still apply).

Gates are NOT scored: fact verification (status verified + 2 sources), rights and production readiness are shown
as READY / RESEARCH_REQUIRED / NEEDS ... and a topic can't be produced until they pass, whatever its score.
"""
import datetime as dt
import json
import math
import re
import sys
import urllib.parse
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LEARN = ROOT / "content" / "learn"
OUT = LEARN / "opportunity-scores.json"
DEFAULT_W = {"search": 25, "freshness": 20, "history": 20, "usefulness": 15, "competition": 10, "website": 5,
             "monetization": 5}
# Dec 23 (owner: track GTA 6 on PC, decision pc-coverage-dec23): "platform" = how to play GTA 6 on a device it isn't
# sold for (PC, by Remote Play from your own console): a tutorial, fully useful, no monetization weight (no gear angle,
# no affiliate links during the licensing hold). Never "hardware", which scores as a ranking with monetization 1.0
USEFUL = {"shopping": 1.0, "vehicles": 1.0, "money": 1.0, "map": 1.0, "activities": 1.0, "hardware": 1.0,
          "platform": 1.0, "creatures": 0.6, "secrets": 0.6, "news": 0.2}
MONEY = {"hardware": 1.0, "gear": 1.0, "shopping": 0.3, "vehicles": 0.3, "platform": 0.0}
CATEGORY = {"shopping": "location", "vehicles": "location", "money": "location", "activities": "tutorial",
            "creatures": "secrets", "secrets": "secrets", "hardware": "ranking", "map": "location",
            "platform": "tutorial"}


def weights():
    try:
        w = json.loads((ROOT / "config" / "channel.json").read_text()).get("opportunity_weights") or DEFAULT_W
    except (OSError, ValueError):
        w = DEFAULT_W
    return {k: v for k, v in w.items() if not k.startswith("_")}


GENERIC = {"gta", "gta6", "6", "vi", "the", "in", "de", "en", "el", "la", "where", "to", "find", "location", "how",
           "dónde", "donde", "cómo", "como"}


def phrases(c):
    """The topic's own words: its keywords, plus its search phrases minus generic words ('gta 6', 'where')."""
    ks = [k.lower() for k in (c.get("keywords") or []) if k]
    for s in c.get("search") or []:
        core = " ".join(w for w in s.lower().split() if w not in GENERIC)
        if core:
            ks.append(core)
    return sorted(set(ks))


def _match(term, ps):
    t = term.lower()
    return any(p and p in t for p in ps)  # the topic phrase must appear in the search term, never the reverse


def search_factor(c, lang, yt_terms, autocomplete, backlog=None):
    ps = phrases(c)
    views = sum(r.get("views", 0) for r in yt_terms.get(lang, []) if _match(r.get("insightTrafficSourceDetail", ""), ps))
    ac = max([s for q, s in autocomplete.get(lang, []) if _match(q, ps)] or [0])
    # YouTube search suggestions from studio.topicscan: players typing this question (more days/hits = stronger)
    # Dec 23 (pc-coverage-dec23): a topic marked never_promote (scam / piracy / no-console intent) is never demand
    bl = [t for core_, t in (backlog or {}).items() if lang in t.get("langs", []) and not t.get("never_promote") and
          any(_match(e, ps) for e in t.get("examples", []) + [core_])]
    sug = max([min(0.8, 0.4 + 0.1 * (len(t.get("days", [])) - 1) + 0.05 * sum(t.get("hits", {}).values()))
               for t in bl] or [0])
    if not views and not ac and not sug:
        return None
    v = min(1.0, math.log10(1 + views) / 3.5) if views else 0  # ~3,000 search views = 1.0
    a = min(1.0, ac / 40) if ac else 0  # autocomplete score 40+ = a top search
    return round(max(v, a, sug), 2)


def freshness_factor(c, fetch):
    if fetch is None:
        return None
    ks = phrases(c)
    if not ks:
        return None
    q = f'"GTA 6" "{ks[0]}"'  # exact phrases: headlines that really are about this topic
    try:
        n = fetch(q)
    except Exception:  # noqa: BLE001 - offline / feed down: no data, not zero
        return None
    return round(min(1.0, n / 10), 2)


def history_factor(c, lang, patterns):
    p = (patterns.get(lang) or {}).get("category") or {}
    cat = CATEGORY.get(c.get("family"), "location")
    row = p.get(cat)
    allv = [r["views"] for k, r in p.items() if r.get("views") is not None and r.get("n", 0) >= 3 and not k.startswith("not GTA 6")]
    if not row or row.get("n", 0) < 3 or row.get("views") is None or not allv:
        return None
    med = sorted(allv)[len(allv) // 2] or 1
    return round(min(1.0, row["views"] / (2 * med)), 2)  # = channel median -> 0.5


def website_factor(c, sc_pages, gaps):
    ps = phrases(c)
    words = {w for p in ps for w in re.findall(r"[a-z]{4,}", p)} - {"gta", "where", "find", "location"}
    if any(_match(g, ps) for g in gaps):
        return 1.0
    hits = [p for p in sc_pages if words & set(re.findall(r"[a-z]{4,}", p.get("page", "").lower()))]
    if not hits:
        return None
    imp = sum(p.get("impressions", 0) for p in hits)
    return round(min(1.0, 0.5 + imp / 400), 2)


def episode_langs(root=None, es_uploads=None):
    """Dec 23 (upgrade scan TOPIC-1): which channel language(s) each episode covers. A Spanish-only episode (es_only,
    or a slug ending in -es) covers only 'es'; any other episode covers 'en', and 'es' too when it has a Spanish
    render (short_es) or was uploaded to the Spanish channel. Before this a -es Short marked English topics COVERED
    (radio-songs-list by gta6-bad-bunny-radio-es) and an English Short hid behind its Spanish twin."""
    root = Path(root or ROOT / "episodes")
    if es_uploads is None:
        try:
            data = json.loads((LEARN / "uploads-es.json").read_text())
            es_uploads = {r.get("slug") for r in (data.values() if isinstance(data, dict) else ()) if isinstance(r, dict)}
        except (OSError, ValueError):
            es_uploads = set()
    out = {}
    for p in sorted(root.glob("*.json")):
        try:
            ep = json.loads(p.read_text())
        except ValueError:
            ep = {}
        ep = ep if isinstance(ep, dict) else {}
        if ep.get("es_only") is True or p.stem.endswith("-es"):
            out[p.stem] = {"es"}
        else:
            out[p.stem] = {"en"} | ({"es"} if ep.get("short_es") or p.stem in es_uploads else set())
    return out


def _langs(slug, slugs):
    if isinstance(slugs, dict):
        return slugs.get(slug) or set()
    return {"es"} if slug.endswith("-es") else {"en", "es"}  # a bare slug list: only the -es suffix is known


VAGUE = GENERIC | {"howto", "spots", "spot", "guide", "stores", "store", "shops", "shop", "miami", "map", "mapa",
                   "rare", "best", "list"}
IDLIKE = re.compile(r"^(?:jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)\d+$|^\d+$|^(?:lead|loc|en|es)$")  # dec1-lead-2, dec6-en-1: ids, not topics
TEXT_STOP = {"what", "with", "your", "from", "that", "this", "after", "before", "does", "into", "only", "about",
             "which", "when", "they", "their", "there", "angle", "starts", "start", "today", "chapter", "where", "cómo",
             "dónde", "para", "están", "puede", "porque", "también", "cuál", "cheapest", "free", "easy", "many", "shown",
             "open", "locations", "location", "every", "working", "gratis", "todos", "todas"}


def _stems(w):
    return [w] + ([w[:-1]] if len(w) >= 5 and w.endswith("s") else [])


def _token_hit(w, slug):
    toks = slug.split("-")
    return any(s in toks or s + "s" in toks for s in _stems(w))


def topic_words(c, lang=None):
    """(words, from_key): the topic's own words. From its key (3+ letters, not generic, not an id like 'dec1-lead-2'),
    else its keywords/search phrases (the most specific word, as before Dec 23), else its topic/title text (the
    Spanish title only for Spanish rows)."""
    words = [w for w in c.get("key", "").lower().split("-") if len(w) >= 3 and w not in VAGUE and not IDLIKE.match(w)]
    if words:
        return words, True
    ps = phrases(c)
    if ps:
        return sorted({w for p in ps for w in re.findall(r"[a-zñ]{4,}", p) if w not in VAGUE},
                      key=lambda w: (len(w), w))[-1:], True
    keys = ("topic", "title_en") + (("title_es",) if lang != "en" else ())
    text = " ".join(str(c.get(k) or "") for k in keys) or str(c.get("title_es") or "")
    return sorted({w for w in re.findall(r"[a-záéíóúñü]{4,}", text.lower()) if w not in VAGUE | TEXT_STOP}), False


def _hit(w, slug, loose):
    """A topic word in an episode slug: a whole token (or its plural/singular); key words also match inside a token
    (as before Dec 23), free-text words only at a token's start ('treasure' -> 'treasures', not 'station' -> 'playstation')."""
    if _token_hit(w, slug):
        return True
    if len(w) < 4:
        return False
    if loose:
        return any(t in slug for t in _stems(w))
    return any(tok.startswith(t) for tok in slug.split("-") for t in _stems(w))


def duplicate(c, slugs, lang=None):
    """("COVERED", slug), ("POSSIBLE", slug) or (None, None) for the candidate in this language.
    COVERED: an explicit `covered_by` (a slug, or {"en": slug, "es": slug}), or an episode of the same language whose
    slug holds every word of the topic key (singulars too: Dec 8 'garages' vs gta6-garage-locations).
    POSSIBLE (Dec 23, upgrade scan TOPIC-1): an episode of the same language shares only some of the words (jewelry-
    store-rob-how vs gta6-sell-jewelry-where is SELLING, not robbing). Before, any shared word meant COVERED, which hid
    real gaps; it is never READY either, so a real duplicate can't get through: someone checks it and records
    covered_by, or `distinct_from: [slug]` when the episode is a different topic."""
    explicit = c.get("covered_by")
    if isinstance(explicit, dict):
        explicit = explicit.get(lang) if lang else next((v for v in explicit.values() if v), None)
    if explicit and explicit in slugs:
        return "COVERED", explicit
    distinct = set(c.get("distinct_from") or [])
    pool = [s for s in slugs if s not in distinct and (lang is None or lang in _langs(s, slugs))]
    words, from_key = topic_words(c, lang)
    if not words:
        return None, None
    if from_key:
        strong = next((s for s in pool if all(_token_hit(w, s) for w in words)), None)
        if strong:
            return "COVERED", strong
    best, hits = None, 0
    for s in pool:  # the episode sharing the most (and longest) topic words
        n = sum(len(w) for w in words if _hit(w, s, from_key))
        if n > hits:
            best, hits = s, n
    if not best and from_key and lang == "es":
        # Dec 24: Spanish topics have English keys (es-hurricane-unlock), their episodes Spanish slugs
        # (gta6-huracanes-desbloquear-es): two finished Shorts stayed READY. Two shared title words = check it.
        own = {w for k in ("topic", "title_es") for w in re.findall(r"[a-záéíóúñü]{4,}", str(c.get(k) or "").lower())
               if w not in VAGUE | TEXT_STOP}
        for s in pool:
            n = sum(_hit(w, s, False) for w in own)
            if n >= 2 and n > hits:
                best, hits = s, n
    return ("POSSIBLE", best) if best else (None, None)


def covered_by(c, slugs, lang=None):
    """An existing episode that already covers the topic in this language (duplicate prevention), else None.
    A partial match is not a cover but is still held: see duplicate() and gate()."""
    kind, slug = duplicate(c, slugs, lang)
    return slug if kind == "COVERED" else None


def gate(c, slugs=(), lang=None):
    if c.get("status") == "produced":
        return "PRODUCED"
    if c.get("needs_capture"):  # owner Dec 6: waits for the owner's own capture, never a research target or a dependency
        return "WAITS_FOR_CAPTURE (owner gameplay, rights/gameplay-shot-list.md)"
    kind, dup = duplicate(c, slugs, lang)
    if kind == "COVERED":
        return f"COVERED by {dup} (only a genuinely new angle)"
    if kind == "POSSIBLE":  # Dec 23 (TOPIC-1): held, never READY, until someone checks the episode
        return (f"POSSIBLE DUPLICATE: check {dup} (shares the topic's words; record covered_by, or distinct_from if it "
                "is a different topic, in map-candidates.json)")
    from .sources import topic_readiness  # owner Nov 29: fan wikis or a pile of source lines never make a topic ready
    state, why = topic_readiness(c)
    if state != "READY":
        return f"RESEARCH_REQUIRED ({why})"
    if not c.get("claim_status"):
        return "NEEDS claim_status"
    return "READY"


def score(factors, w):
    have = {k: v for k, v in factors.items() if v is not None}
    total = sum(w.get(k, 0) for k in have)
    if not total:
        return None, 0
    return round(100 * sum(w[k] * v for k, v in have.items()) / total), round(100 * total / sum(w.values()))


def newest_search_terms(learn=None):
    """Dec 23 (upgrade scan TOPIC-3): per language, the freshest YouTube search-terms list we store. Spanish came only
    from growth-audit.json (Dec 9), so the channel's top Spanish searches since then ('lugares para meditar gta 6' 16,
    'tommy vercetti' 13 in analytics-es.json, refreshed daily by studio.learn) counted as no data.
    Returns ({lang: terms}, {lang: "file (date)"}); a language with no list stays [] (n/a in the score)."""
    learn = Path(learn or LEARN)

    def read(name):
        try:
            return json.loads((learn / name).read_text())
        except (OSError, ValueError):
            return {}
    ga = read("growth-audit.json")
    found = {"en": [], "es": []}
    for lang, files in (("en", ("search-terms.json", "analytics.json")), ("es", ("analytics-es.json",))):
        for f in files:
            d = read(f)
            terms = d.get("terms") if isinstance(d.get("terms"), list) else d.get("search_terms")
            if isinstance(terms, list) and terms:
                found[lang].append((str(d.get("to") or "")[:10], terms, f"{f} (to {d.get('to') or '?'})"))
        g = ga.get(lang) if isinstance(ga.get(lang), dict) else {}
        if isinstance(g.get("search_terms"), list) and g["search_terms"]:  # the fallback: listed last, loses ties
            from .outcomes import growth_age   # Dec 23 (upgrade scan round 2 DH-4): its age, STALE past 48 h
            found[lang].append((str(g.get("at") or "")[:10], g["search_terms"],
                                f"growth-audit.json ({str(g.get('at') or '?')[:10]}; {growth_age(g)['label']})"))
    yt, src = {}, {}
    for lang, opts in found.items():
        best = max(opts, key=lambda o: o[0], default=None)  # newest window end; ties keep the first listed
        yt[lang], src[lang] = (best[1], best[2]) if best else ([], "none")
    return yt, src


def history_source(learn=None, now=None):
    """Dec 23 (upgrade scan round 2 DH-4): the history factor's category patterns come from growth-audit.json; say
    which audit, how old, and STALE past outcomes.GROWTH_MAX_AGE_H, per language."""
    from .outcomes import growth_age
    try:
        ga = json.loads((Path(learn or LEARN) / "growth-audit.json").read_text())
    except (OSError, ValueError) as e:
        return {lang: f"unavailable (growth-audit.json unreadable: {type(e).__name__})" for lang in ("en", "es")}
    return {lang: f"growth-audit.json ({growth_age(ga.get(lang), now)['label']})" for lang in ("en", "es")}


def load_inputs():
    yt, _src = newest_search_terms()
    patterns = {}
    try:
        ga = json.loads((LEARN / "growth-audit.json").read_text())
        patterns = {k: v.get("patterns") or {} for k, v in ga.items() if isinstance(v, dict)}
    except (OSError, ValueError):
        pass
    ac, gaps = {"en": [], "es": []}, []
    files = sorted(LEARN.glob("search-demand-*.md"))
    if files:
        lang = "en"
        for line in files[-1].read_text().splitlines():
            if line.startswith("## "):
                lang = "es" if "spanish" in line.lower() or "español" in line.lower() else "en"
            m = re.match(r"\|\s*\d+\s*\|\s*([^|]+?)\s*\|\s*(\d+)\s*\|\s*([^|]*)\|", line)
            if m:
                ac[lang].append((m.group(1), int(m.group(2))))
                if m.group(3).strip().upper().startswith("GAP"):
                    gaps.append(m.group(1))
    sc = []
    scf = sorted(LEARN.glob("searchconsole-[0-9][0-9][0-9][0-9]-[0-9][0-9]-[0-9][0-9].json"))
    if scf:
        try:
            sc = json.loads(scf[-1].read_text()).get("pages", [])
        except (OSError, ValueError):
            pass
    return yt, ac, gaps, sc, patterns


def news_count(q):
    import urllib.request
    import xml.etree.ElementTree as ET
    url = "https://news.google.com/rss/search?" + urllib.parse.urlencode(
        {"q": f"{q} when:7d", "hl": "en-US", "gl": "US", "ceid": "US:en"})
    with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"}), timeout=20) as r:
        return sum(1 for _ in ET.fromstring(r.read()).iter("item"))


def rank(candidates, inputs, fetch=news_count, w=None):
    w = w or weights()
    yt, ac, gaps, sc, patterns = inputs
    try:
        backlog = json.loads((LEARN / "topic-backlog.json").read_text()).get("topics", {})
    except (OSError, ValueError):
        backlog = {}
    slugs = episode_langs()  # Dec 23 (TOPIC-1): slug -> the language(s) it covers, so duplicates are per language
    rows = []
    for c in candidates:
        if c.get("status") == "produced":
            continue
        fresh = freshness_factor(c, fetch)
        for lang in [x for x in ("en", "es") if x in (c.get("rank_langs") or ("en", "es"))]:
            f = {"search": search_factor(c, lang, yt, ac, backlog), "freshness": fresh,
                 "history": history_factor(c, lang, patterns), "usefulness": USEFUL.get(c.get("family"), 0.5),
                 "competition": None, "website": website_factor(c, sc, gaps),
                 "monetization": MONEY.get(c.get("family"), 0.0)}
            s, cov = score(f, w)
            rank_value = round((s or 0) * cov / 100)  # thin data can't outrank well-measured topics
            g = gate(c, slugs, lang)
            rows.append({"key": c["key"], "lang": lang, "score": s, "coverage_pct": cov, "rank_value": rank_value,
                         "gate": g, "factors": f,
                         # owner Nov 28: ~10% of flexible content explores promising topics with little data, so
                         # missing data never shuts out every new opportunity
                         "explore": g == "READY" and cov < 50 and (s or 0) >= 60})
    rows.sort(key=lambda r: (r["gate"] != "READY", -r["rank_value"]))
    return rows


PRED = LEARN / "predictions.jsonl"
ACC = LEARN / "prediction-accuracy.json"
MIN_N = 8  # per language: from 8 an EXPLORATORY reading (owner Nov 28-29)
RELIABLE_N = 20  # an INITIAL evaluation sample, still not proof of reliability; check by category too


def record(key, slug, lang, rows=None, now=None):
    """Store the topic's predicted score BEFORE production (owner Nov 28), so results can be compared later."""
    rows = rows if rows is not None else json.loads(OUT.read_text()).get("rows", [])
    row = next((r for r in rows if r["key"] == key and r["lang"] == lang), None)
    if row is None:
        raise SystemExit(f"{key} ({lang}) isn't in {OUT.name}: run python -m studio.oppscore first")
    entry = {"at": (now or dt.datetime.now()).isoformat(timespec="minutes"), "key": key, "slug": slug, "lang": lang,
             "score": row["score"], "coverage_pct": row["coverage_pct"], "factors": row["factors"], "weights": weights()}
    with PRED.open("a") as f:
        f.write(json.dumps(entry, ensure_ascii=False) + "\n")
    return entry


def spearman(xs, ys):
    def ranks(v):
        order = sorted(range(len(v)), key=lambda i: v[i])
        r = [0.0] * len(v)
        i = 0
        while i < len(order):
            j = i
            while j + 1 < len(order) and v[order[j + 1]] == v[order[i]]:
                j += 1
            for k in range(i, j + 1):
                r[order[k]] = (i + j) / 2
            i = j + 1
        return r
    if len(xs) < 3:
        return None
    rx, ry = ranks(xs), ranks(ys)
    mx, my = sum(rx) / len(rx), sum(ry) / len(ry)
    cov = sum((a - mx) * (b - my) for a, b in zip(rx, ry))
    sx = math.sqrt(sum((a - mx) ** 2 for a in rx))
    sy = math.sqrt(sum((b - my) ** 2 for b in ry))
    return round(cov / (sx * sy), 2) if sx and sy else None


def evaluate(preds=None, audit=None, registries=None, now=None):
    """Predicted score vs actual results at matched ages, per language. Below MIN_N: 'insufficient', never a verdict.
    Dec 23 (upgrade scan round 2 DH-4): one prediction per (slug, lang) (the latest); a missing score is left out, not
    0; each factor is correlated only over the pairs that have it (n per factor, "n<8" below MIN_N); every language
    names the growth audit's date and age (STALE past outcomes.GROWTH_MAX_AGE_H) and how many uploaded predictions it
    doesn't hold yet, so a frozen audit can't pass for "too few predictions"."""
    from .outcomes import growth_age
    preds = preds if preds is not None else [json.loads(l) for l in PRED.read_text().splitlines() if l.strip()] \
        if PRED.exists() else []
    audit = audit if audit is not None else json.loads((LEARN / "growth-audit.json").read_text())
    if registries is None:
        registries = {}
        for lang, f in (("en", "uploads.json"), ("es", "uploads-es.json")):
            try:
                registries[lang] = json.loads((LEARN / f).read_text())
            except (OSError, ValueError):
                registries[lang] = {}
    latest = {}
    for p in preds:   # the latest prediction per (slug, lang) wins: a re-recorded topic is one video, not two pairs
        k = (p.get("slug"), p.get("lang"))
        if k not in latest or str(p.get("at") or "") >= str(latest[k].get("at") or ""):
            latest[k] = p
    preds = list(latest.values())
    out = {}
    for lang in ("en", "es"):
        by_slug = {r.get("slug"): vid for vid, r in registries.get(lang, {}).items()}
        ga = audit.get(lang) or {}
        age = growth_age(ga, now)
        shorts = {v["id"]: v for v in ga.get("shorts", [])}
        pairs, missing, young, no_score = [], [], [], []
        for p in preds:
            if p["lang"] != lang or p["slug"] not in by_slug:
                continue
            v = shorts.get(by_slug[p["slug"]])
            if not v:
                missing.append(p["slug"])          # uploaded, but the audit predates it (or doesn't list it)
            elif v.get("at_72h") is None:
                young.append(p["slug"])            # in the audit, not 72 h old at the audit
            elif p.get("score") is None:
                no_score.append(p["slug"])         # no score was recorded: left out, never counted as 0
            else:
                pairs.append((p, v))
        res = {"n": len(pairs), "min_n": MIN_N, "audit_at": ga.get("at") or "unknown", "audit_age": age["label"],
               "audit_stale": age["stale"], "uploaded_not_in_audit": len(missing), "in_audit_under_72h": len(young),
               "score_missing": len(no_score)}
        if missing:
            res["uploaded_not_in_audit_slugs"] = sorted(missing)
        if len(pairs) < MIN_N:
            res["verdict"] = f"insufficient (n={len(pairs)} < {MIN_N}): keep the starting weights"
            # Dec 23 (round 2 review, DH-4-a): a stale audit is named whatever the cause of the small n (it was named
            # only when uploads were missing from it), and missing uploads are named even when the audit is fresh
            if missing:
                res["verdict"] += f"; {len(missing)} uploaded prediction(s) aren't in the growth audit" + (
                    "" if age["stale"] else " yet")
            if age["stale"]:   # the label carries the date, the age, STALE and the refresh command
                res["verdict"] += f"; {age['label']}"
        else:
            ys = [v["at_72h"] for _, v in pairs]
            res["score_vs_views_72h"] = spearman([p["score"] for p, _ in pairs], ys)
            fac, fac_n = {}, {}
            for k in DEFAULT_W:
                have = [(p["factors"][k], v["at_72h"]) for p, v in pairs if (p.get("factors") or {}).get(k) is not None]
                if not have:
                    continue
                fac_n[k] = len(have)
                fac[k] = spearman([x for x, _ in have], [y for _, y in have]) if len(have) >= MIN_N else f"n<{MIN_N}"
            res["factors_vs_views_72h"], res["factors_n"] = fac, fac_n
            res["verdict"] = (f"initial evaluation sample (n={len(pairs)}): not proof; confirm across categories and "
                              "a larger sample before any weight change" if len(pairs) >= RELIABLE_N else
                              f"exploratory only (n={len(pairs)} < {RELIABLE_N}): no weight changes yet")
            if age["stale"]:
                res["verdict"] += f"; {age['label']}"
            from . import mix
            by_cat = {}
            for p_, v in pairs:
                try:
                    cat = mix.category(json.loads((ROOT / "episodes" / f"{p_['slug']}.json").read_text()))
                except (OSError, ValueError):
                    cat = "unknown"
                by_cat.setdefault(cat, []).append((p_["score"], v["at_72h"]))
            res["by_category"] = {k: {"n": len(xs), "score_vs_views_72h": spearman([a for a, _ in xs], [b for _, b in xs])
                                      if len(xs) >= 5 else "n<5"} for k, xs in by_cat.items()}
        out[lang] = res
    ACC.write_text(json.dumps(out, indent=1, ensure_ascii=False))
    return out


USAGE = """usage: python -m studio.oppscore [--no-news]            rank every candidate, rewrite content/learn/opportunity-scores.json
       python -m studio.oppscore record <key> <slug> [--lang en|es]   prediction before producing a scored topic
       python -m studio.oppscore evaluate                      prediction accuracy (n >= 8 per language)"""


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    # Dec 23 (lesson L-topicscan-help-scans, repeat): `--help` ran the full ranking and rewrote opportunity-scores.json;
    # help or an unknown option now prints the usage and changes nothing
    if any(a in ("-h", "--help") for a in argv) or (argv[:1] not in (["record"], ["evaluate"])
                                                   and any(a.startswith("-") and a != "--no-news" for a in argv)):
        print(USAGE)
        return 0 if any(a in ("-h", "--help") for a in argv) else 2
    if argv[:1] == ["record"]:
        lang = argv[argv.index("--lang") + 1] if "--lang" in argv else "en"
        print(json.dumps(record(argv[1], argv[2], lang), ensure_ascii=False))
        return
    if argv[:1] == ["evaluate"]:
        print(json.dumps(evaluate(), indent=1, ensure_ascii=False))
        return
    m = json.loads((LEARN / "map-candidates.json").read_text())
    # Dec 23 (TOPIC-1): the Spanish backlog is ranked for Spanish only (its English rows were 26 lines of noise)
    cands = list(m.get("candidates", [])) + [dict(x, status=x.get("status", "idea"), rank_langs=["es"])
                                              for x in m.get("es_backlog", []) if isinstance(x, dict) and x.get("key")]
    rows = rank(cands, load_inputs(), fetch=None if "--no-news" in argv else news_count)
    search_src = newest_search_terms()[1]
    history_src = history_source()
    OUT.write_text(json.dumps({"at": dt.datetime.now().isoformat(timespec="minutes"), "weights": weights(),
                               "search_terms_from": search_src, "history_from": history_src, "rows": rows},
                              indent=1, ensure_ascii=False))
    print(f"YouTube search terms: EN {search_src['en']}; ES {search_src['es']}")
    print(f"History factor (category patterns): EN {history_src['en']}; ES {history_src['es']}")
    print("| topic | lang | rank (score x coverage) | score | data coverage | gate | search | fresh | history | useful | web | money |")
    print("|---|---|---|---|---|---|---|---|---|---|---|---|")
    for r in rows:
        f = r["factors"]
        cell = lambda v: "n/a" if v is None else v
        print(f"| {r['key']} | {r['lang']} | {r['rank_value']} | {cell(r['score'])} | {r['coverage_pct']}% | {r['gate']} | {cell(f['search'])} | "
              f"{cell(f['freshness'])} | {cell(f['history'])} | {f['usefulness']} | {cell(f['website'])} | {f['monetization']} |")
    print("n/a = no data in our sources (left out, not counted as zero). Competition: n/a until the scout records it.")


if __name__ == "__main__":
    main()
