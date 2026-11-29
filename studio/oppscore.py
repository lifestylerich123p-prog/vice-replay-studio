"""Opportunity scoring for UNPRODUCED topics (owner Nov 28: "Build an intelligent opportunity-scoring system").

    python -m studio.oppscore            # ranks content/learn/map-candidates.json topics not yet produced, per language
    python -m studio.oppscore --no-news  # skip the Google News freshness lookups (offline)

Weights live in config/channel.json "opportunity_weights" (owner's starting hypothesis: search 25, freshness 20,
history 20, usefulness 15, competition 10, website 5, monetization 5); tune them from results, not by feel.
Every factor is 0..1 from OUR data, or None when we have no data: a None factor is left out and the score is
re-weighted over what exists ("coverage" says how much of the weight had data). Never a made-up number.

  search      YouTube search terms that brought us views (content/learn/search-terms.json; Spanish: growth-audit) +
              Google/Bing autocomplete rank (latest content/learn/search-demand-*.md). No match = None (our data only
              covers top searches; absence isn't proof of zero demand).
  freshness   Google News headlines in the last 7 days mentioning the topic (free RSS), 0 = none found.
  history     this channel's median views for the topic's category (studio.growth patterns) vs the channel median.
  usefulness  heuristic by family (where/how answers 1.0, creatures/secrets 0.6): labelled as a heuristic.
  competition None until the Sunday scout records coverage per topic.
  website     a Search Console page about the topic has impressions (0.5-1.0) or autocomplete marks it a GAP (1.0).
  monetization relevant gear/hardware topics 1.0, shopping/vehicles 0.3, else 0 (affiliate rules still apply).

Gates are NOT scored: fact verification (status verified + 2 sources), rights and production readiness are shown
as READY / NEEDS ... and a topic can't be produced until they pass, whatever its score.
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
USEFUL = {"shopping": 1.0, "vehicles": 1.0, "money": 1.0, "map": 1.0, "activities": 1.0, "hardware": 1.0,
          "creatures": 0.6, "secrets": 0.6, "news": 0.2}
MONEY = {"hardware": 1.0, "gear": 1.0, "shopping": 0.3, "vehicles": 0.3}
CATEGORY = {"shopping": "location", "vehicles": "location", "money": "location", "activities": "tutorial",
            "creatures": "secrets", "secrets": "secrets", "hardware": "ranking", "map": "location"}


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


def search_factor(c, lang, yt_terms, autocomplete):
    ps = phrases(c)
    views = sum(r.get("views", 0) for r in yt_terms.get(lang, []) if _match(r.get("insightTrafficSourceDetail", ""), ps))
    ac = max([s for q, s in autocomplete.get(lang, []) if _match(q, ps)] or [0])
    if not views and not ac:
        return None
    v = min(1.0, math.log10(1 + views) / 3.5) if views else 0  # ~3,000 search views = 1.0
    a = min(1.0, ac / 40) if ac else 0  # autocomplete score 40+ = a top search
    return round(max(v, a), 2)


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
    allv = [r["views"] for r in p.values() if r.get("views") is not None and r.get("n", 0) >= 3]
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


def covered_by(c, slugs):
    """An existing episode about the same topic (duplicate prevention): its slug contains the topic's main word."""
    vague = GENERIC | {"howto", "spots", "spot", "guide", "stores", "store", "shops", "shop", "miami", "map", "mapa",
                       "rare", "best", "list"}
    words = [w for w in c.get("key", "").split("-") if len(w) >= 4 and w not in vague]
    if not words:  # fall back to the most specific keyword word
        words = sorted({w for p in phrases(c) for w in re.findall(r"[a-zñ]{4,}", p) if w not in vague}, key=len)[-1:]
    for w in words[:2]:
        hit = next((s for s in slugs if w in s), None)
        if hit:
            return hit
    return None


def gate(c, slugs=()):
    if c.get("status") == "produced":
        return "PRODUCED"
    dup = covered_by(c, slugs)
    if dup:
        return f"COVERED by {dup} (only a genuinely new angle)"
    src = len(c.get("sources") or [])
    if c.get("status") != "verified" or src < 2:
        return f"NEEDS VERIFICATION ({src} source{'s' if src != 1 else ''}, status {c.get('status')})"
    if not c.get("claim_status"):
        return "NEEDS claim_status"
    return "READY"


def score(factors, w):
    have = {k: v for k, v in factors.items() if v is not None}
    total = sum(w.get(k, 0) for k in have)
    if not total:
        return None, 0
    return round(100 * sum(w[k] * v for k, v in have.items()) / total), round(100 * total / sum(w.values()))


def load_inputs():
    yt = {"en": [], "es": []}
    try:
        yt["en"] = json.loads((LEARN / "search-terms.json").read_text()).get("terms", [])
    except (OSError, ValueError):
        pass
    patterns = {}
    try:
        ga = json.loads((LEARN / "growth-audit.json").read_text())
        st = ga.get("es", {}).get("search_terms")
        yt["es"] = st if isinstance(st, list) else []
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
    scf = sorted(LEARN.glob("searchconsole-*.json"))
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
    slugs = sorted(p.stem for p in (ROOT / "episodes").glob("*.json"))
    rows = []
    for c in candidates:
        if c.get("status") == "produced":
            continue
        fresh = freshness_factor(c, fetch)
        for lang in ("en", "es"):
            f = {"search": search_factor(c, lang, yt, ac), "freshness": fresh,
                 "history": history_factor(c, lang, patterns), "usefulness": USEFUL.get(c.get("family"), 0.5),
                 "competition": None, "website": website_factor(c, sc, gaps),
                 "monetization": MONEY.get(c.get("family"), 0.0)}
            s, cov = score(f, w)
            rank_value = round((s or 0) * cov / 100)  # thin data can't outrank well-measured topics
            rows.append({"key": c["key"], "lang": lang, "score": s, "coverage_pct": cov, "rank_value": rank_value,
                         "gate": gate(c, slugs), "factors": f})
    rows.sort(key=lambda r: (r["gate"] != "READY", -r["rank_value"]))
    return rows


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    m = json.loads((LEARN / "map-candidates.json").read_text())
    cands = list(m.get("candidates", [])) + [dict(x, status=x.get("status", "idea")) for x in m.get("es_backlog", [])
                                              if isinstance(x, dict) and x.get("key")]
    rows = rank(cands, load_inputs(), fetch=None if "--no-news" in argv else news_count)
    OUT.write_text(json.dumps({"at": dt.datetime.now().isoformat(timespec="minutes"), "weights": weights(),
                               "rows": rows}, indent=1, ensure_ascii=False))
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
