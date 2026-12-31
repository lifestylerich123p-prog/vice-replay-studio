"""Claim-level source ledger (owner Nov 26, Phase 6 #5: "For each material claim, record: source URL, source type,
publication date, directly inspected or search-summary-only, supporting evidence, independence from other sources,
confidence, required wording restrictions. Two websites repeating the same unverified rumor do not constitute
independent confirmation... Hold significant unsupported claims.").

An episode's "claims" list (part of the facts fingerprint, so editing it means the gate evaluates again):

  {"claim": "BALSERO is a district label on Rockstar's official map", "material": true,
   "keywords": ["Balsero"],                 # words that show the claim in the script (EN or ES)
   "evidence": [{"url": "...", "type": "official|first-hand|gameplay|guide|news|real-world|wiki|community",
                 "published": "2026-11-19" | null, "checked": "direct|visual|search-summary",
                 "supports": "what the source says", "copies": "<url it repeats>" | null}],
   "confidence": "high|medium|low", "wording": "fact|hedged",
   "kind": "game|real-world"}             # real-world facts (history, sports) may rest on 2+ independent outlets

Rules (evaluate()):
  - a claim is CONFIRMED by an official source (Rockstar / platform) that we inspected directly or visually, or by 2+
    INDEPENDENT sources (different sites, not one copying the other, not both wikis/community posts) of which at
    least one was inspected directly or visually;
  - search-summary-only evidence caps confidence at "medium": such a claim must be worded "hedged" ("reportedly",
    "según", "fans say", "Rockstar hasn't confirmed") in every script line that states it;
  - a material claim with fewer than 2 independent sources and no official one is UNSUPPORTED: the gate holds the
    video (BLOCKED) until it is cut or sourced;
  - wiki/community-only claims are "theory" at best: hedged wording, never stated as fact.

Evidence classes (owner Nov 30, "first-party evidence ... approved as a concept, subject to implementation review and
passing tests"): every claim is shown as ONE of official / first-party / gameplay-verified / corroborated / reported /
disputed / unverified (evidence_class()):
  - official: an authoritative page (Rockstar, platform holders) that we inspected ourselves (search summaries of an
    official page don't count);
  - first-party: evidence type "first-party" (our own site, repo, channel), valid ONLY for claims about our own products
    ("kind": "first-party" or "scope": "own_product", e.g. "the map has 52 pins", "progress stays in your browser");
    it never verifies a game fact;
  - gameplay-verified: our own complete first-hand test record (first_hand_problems() empty);
  - corroborated: 2+ independent sources, at least one read directly (same-origin repeats count once: independent());
  - reported: 2+ independent non-fan outlets known only from search summaries (natural attribution required);
  - disputed: sources contradict each other: a material disputed claim is held or cut; a non-material one must state
    the uncertainty in every line;
  - unverified: anything else (fan-only, one source, missing evidence): never publishable as a material claim, hedge or
    not. Each evidence item should record "accessed" (date we read it) and the claim its "limitations" (advice).

    python -m studio.sources episodes/<slug>.json      # the ledger, verdict per claim, wording problems
"""
import functools
import html
import json
import re
import sys
import unicodedata
from pathlib import Path
from urllib.parse import urlparse

OFFICIAL_HOSTS = re.compile(r"(^|\.)(rockstargames\.com|take2games\.com|playstation\.com|xbox\.com|youtube\.com/@rockstar"
                            r"|support\.google\.com|affiliate-program\.amazon\.com|ftc\.gov)$")
WEAK_TYPES = {"wiki", "community"}
# Nov 29 (owner: "Syndicated articles must not count as independent corroboration"): aggregators that republish other
# outlets' articles count once together, like wikis. Owner Nov 29 (later): "shared ownership alone does not prove that
# two articles rely on the same reporting": sister outlets are NOT merged automatically; they count once only when the
# ledger shows shared reporting ("same_reporting": "<key>" on both, or "copies"), and the gate notes the shared owner
# as advice so someone checks.
SYNDICATORS = re.compile(r"(^|\.)(msn\.com|yahoo\.com|aol\.com|flipboard\.com|newsbreak\.com|ground\.news|inkl\.com|"
                         r"headtopics\.com|newsnow\.co\.uk)$")
SAME_OWNER = {"pcgamer.com": "future-plc", "gamesradar.com": "future-plc", "techradar.com": "future-plc",
              "gamespot.com": "fandom-gaming", "gamerant.com": "valnet", "thegamer.com": "valnet", "screenrant.com": "valnet",
              "cbr.com": "valnet", "dualshockers.com": "valnet", "polygon.com": "valnet",  # Valnet bought Polygon (2025)
              "ign.com": "ziff-davis", "eurogamer.net": "ziff-davis"}  # Dec 1: IGN + Eurogamer count as one group
INSPECTED = {"direct", "visual"}
PROOF_SINCE = "2026-12-01"  # owner Dec 1: "directly inspected sources" = a quote found on the page by studio.sourcecheck


def _seen(e):
    """Counts as inspected? "direct" reads recorded from Dec 1 on need a machine-checked quote (studio.sourcecheck
    episode --apply writes quote_verified); "visual" (we looked at the official map/image) and older records keep
    their status. A typed "checked": "direct" without the quote doesn't count."""
    if e.get("checked") not in INSPECTED:
        return False
    if e.get("quote_verified") is False:
        # Dec 20 (lesson L-missing-quote-counted-dec20): studio.sourcecheck looked and did NOT find the quote (page
        # changed, or bot-protected). Records without an "accessed" date (evidence copied from an audit) used to keep
        # counting as inspected; a failed machine check now always disqualifies the source until it's found again.
        return False
    if e.get("support") in ("partial", "context", "contradicts"):
        return False  # owner Dec 1 phase 2: a quote found on the page must also STATE the claim (semantic audit)
    if e.get("checked") == "direct" and (e.get("accessed") or "") >= PROOF_SINCE and e.get("type") not in ("first-party",):
        return bool(e.get("quote_verified"))
    return True
HEDGE = re.compile(r"\b(guides? (say|agree|show|list|put|report)|players (say|report|found)|testers? (found|report)|"
                   r"las (guías|fuentes) (dicen|coinciden|indican|ponen|cuentan)|reportedly|according to|fans?:|fans? (say|think|believe|call|compare)|rumou?r|unconfirmed|not confirmed|"
                   r"hasn'?t confirmed|may|might|seems?|appears?|theory|según|dicen|los fans|se rumorea|no (lo )?ha "
                   r"confirmado|no (lo )?confirma|parece|podría|teoría|supuestamente)(?!\w)", re.I)  # "FANS:" ends in a colon


POLICY_FILE = Path(__file__).resolve().parent.parent / "content" / "learn" / "source-policy.json"
COMPETITORS_FILE = Path(__file__).resolve().parent.parent / "content" / "learn" / "competitor-sites.json"
LEAD_RULE = True  # tests / impact analysis may switch the lead-only rule off; production never does


def source_policy():
    """The ONE source-eligibility policy (content/learn/source-policy.json; owner Dec 2: research, claims verification,
    nightly prep and the publishing gates share it). Missing file = the built-in default (competitor registry only)."""
    try:
        return json.loads(POLICY_FILE.read_text())
    except Exception:
        return {}


def lead_hosts():
    """Hosts the owner explicitly listed as lead-only (content/learn/source-policy.json "lead_only_hosts"; empty by
    default). Owner Dec 2 clarification: no website category is automatically excluded (or trusted): GTABase and other
    databases are judged claim by claim like every other site (see lead_reason)."""
    return set(source_policy().get("lead_only_hosts") or [])


def is_lead(url):
    """True only for a host the owner explicitly listed as lead-only."""
    if not LEAD_RULE:
        return False
    u = (url or "").lower()
    h = host(u)
    path = urlparse(u if "://" in u else "https://" + u).path
    for k in lead_hosts():
        if h == k or h.endswith("." + k) or (("/" in k) and (h + path).startswith(k)):
            return True
    return False


LEAD_PROVENANCE = {"copied", "unclear", "speculation", "unsupported-entry"}


def lead_reason(e):
    """Why this piece of evidence is only a LEAD for its claim (owner Dec 2 clarification: 'A source remains lead-only
    when it provides copied information, unsupported database entries, search summaries, speculation or information
    with unclear provenance'), or None when it can count. Judged per claim, never by website category."""
    if is_lead(e.get("url", "")):
        return "listed lead-only host"
    if e.get("checked") not in INSPECTED:
        return "search summary (not read directly)"
    if e.get("provenance") in LEAD_PROVENANCE:
        return f"provenance: {e['provenance']}"
    if e.get("support") in ("partial", "context", "contradicts"):
        return f"doesn't state the exact claim ({e['support']})"
    if not _seen(e):
        return "direct read without a machine-checked quote"
    return None


def counted(evidence, pairs=None):
    """The independent confirmations for one claim: directly read, explicitly stating it, original (not copied, not an
    unsupported entry, clear provenance), one per origin (lineage, syndication, shared reporting)."""
    return independent([e for e in evidence if not lead_reason(e)], pairs)


def host(u):
    h = urlparse(u if "://" in u else "https://" + u).netloc.lower()
    return h[4:] if h.startswith("www.") else h


LINEAGE_FILE = Path(__file__).resolve().parent.parent / "content" / "learn" / "source-lineage.json"


def lineage(path=None):
    """{derived host or host/path prefix: origin host} from content/learn/source-lineage.json (owner Dec 1, Map
    Intelligence 2.0: a site importing GTABase's markers is not independent of GTABase). Missing file = no pairs."""
    p = Path(path or LINEAGE_FILE)
    try:
        key = (str(p), p.stat().st_mtime_ns)
        if key in _LINEAGE_CACHE:
            return _LINEAGE_CACHE[key]
        pairs = json.loads(p.read_text()).get("pairs") or []
    except (OSError, ValueError):
        return {}
    out = {x["derived"].lower().removeprefix("www."): x["origin"].lower().removeprefix("www.")
           for x in pairs if x.get("derived") and x.get("origin")}
    _LINEAGE_CACHE[key] = out
    return out


_LINEAGE_CACHE = {}


def origin_host(url, pairs=None):
    """The host whose work this URL republishes (itself when no lineage is known). Matches a bare host
    ("gamemapa.com") or a host + path prefix ("github.com/fbritoferreira/gta6")."""
    pairs = lineage() if pairs is None else pairs
    h = host(url)
    path = urlparse(url if "://" in url else "https://" + url).path.strip("/").lower()
    for key in (f"{h}/{path}", h):
        for derived, origin in pairs.items():
            if key == derived or key.startswith(derived + "/"):
                return origin
    return h


def independent(evidence, pairs=None, leads=True):
    """Evidence items that count as separate confirmations: one per site, copies of another listed URL removed,
    wiki/community sources count once together, and a site that imports another's data counts as that origin
    (content/learn/source-lineage.json)."""
    pairs = lineage() if pairs is None else pairs
    urls = {e["url"] for e in evidence}
    out, sites, weak, synd, shared = [], set(), False, False, set()
    for e in evidence:
        if e.get("copies") in urls:
            continue
        if leads and is_lead(e.get("url", "")):
            continue  # a host the owner listed as lead-only (none by default; owner Dec 2 clarification)
        if e.get("same_reporting"):  # e.g. two outlets writing up one interview: one piece of evidence
            if e["same_reporting"] in shared:
                continue
            shared.add(e["same_reporting"])
        h = origin_host(e["url"], pairs)
        if h in sites:
            continue
        if SYNDICATORS.search(host(e["url"])):
            if synd:
                continue
            synd = True
        if e.get("type") in WEAK_TYPES:
            if weak:
                continue
            weak = True
        sites.add(h)
        out.append(e)
    return out


def ownership_notes(evidence):
    """Advice only: sister outlets in one claim, so someone checks whether they share reporting."""
    groups = {}
    for e in evidence or []:
        g = SAME_OWNER.get(host(e.get("url", "")))
        if g:
            groups.setdefault(g, set()).add(host(e["url"]))
    return [f"same owner ({g}): {', '.join(sorted(hs))}: check they aren't one piece of reporting (mark same_reporting)"
            for g, hs in groups.items() if len(hs) > 1]


def own_product(c):
    """A claim about our own product (map, site, counts). Two spellings exist: "kind": "first-party" (main chat, Nov 30)
    and "scope": "own_product" (5 AM helper, Nov 30 claim_gate); both mean the same and are both accepted."""
    return c.get("kind") == "first-party" or c.get("scope") == "own_product"


def verdict(c):
    """(status, confidence, problems) for one claim."""
    ev = c.get("evidence") or []
    probs = []
    bad = [e for e in ev if e.get("type") == "first-hand" and first_hand_problems(e.get("test") or {})]
    for e in bad:  # owner Nov 29: an incomplete test record is no test at all
        probs.append("first-hand test record incomplete (not counted): " + "; ".join(first_hand_problems(e.get("test") or {})))
    ev = [e for e in ev if e not in bad]
    contra = [e for e in ev if e.get("support") == "contradicts"]
    if contra:  # owner Dec 1 phase 2: a source we cite says something different from our claim
        backing = independent([e for e in ev if e.get("support") == "explicit" and _seen(e)])
        if len(backing) < 2:
            return "conflicting", "low", probs + [f"quote contradicts the claim (semantic audit): {contra[0].get('url')}"]
        probs.append(f"one source disagrees (outlier vs {len(backing)} explicit independent sources): {contra[0].get('url')}")
    fp = [e for e in ev if e.get("type") == "first-party"]
    if fp and not own_product(c):
        # owner Nov 30: "first-party verifies only our own products": never a game or real-world fact
        probs.append("first-party evidence only verifies claims about our own products (\"kind\": \"first-party\"): not counted")
        ev = [e for e in ev if e not in fp]
    elif fp:
        if not c.get("conflicting") and not any(e.get("contradicts") for e in ev) and \
                any(_seen(e) and e.get("url") for e in fp):
            return "confirmed", "high", probs
        probs.append("first-party claim needs our own page/file read directly (checked: direct) with its url")
    if any(e.get("type") == "first-hand" for e in ev) and not any(e.get("contradicts") for e in ev):
        return "confirmed", "high", probs  # we recorded it ourselves: platform, version, date, action, result, footage
    for e in ev:
        for k in ("url", "type", "checked", "supports"):
            if not e.get(k):
                probs.append(f"evidence without '{k}': {e.get('url', '?')}")
    official = [e for e in ev if OFFICIAL_HOSTS.search(host(e.get("url", ""))) or e.get("type") == "official"]
    ind = independent(ev)
    cnt = counted(ev)  # owner Dec 2 clarification: claim-level evidence that qualifies (no category rule)
    inspected = [e for e in ev if not lead_reason(e)]
    strong = [e for e in cnt if e.get("type") not in WEAK_TYPES]
    strong_any = [e for e in ind if e.get("type") not in WEAK_TYPES]
    if any(e.get("contradicts") for e in ev) or c.get("conflicting"):
        # owner Nov 29: conflicting information is held (or the claim cut), never worded around
        status, conf = "conflicting", "low"
        return status, conf, probs + ["conflicting sources: hold or cut this claim (a hedge doesn't resolve a conflict)"]
    if official and any(_seen(e) for e in official):
        status, conf = "confirmed", "high"
    elif any(e.get("type") == "gameplay" and e.get("checked") == "visual" and not lead_reason(e) for e in ev):
        # gameplay footage we actually watched (policy class "gameplay"; owner Dec 2: direct gameplay evidence preferred)
        status, conf = "confirmed", "medium"
    elif len(cnt) >= 2 and len(strong) >= 1:
        # 2+ independent sources, each read directly and explicitly stating the claim (any site type)
        status, conf = "confirmed", "high" if len(strong) >= 2 else "medium"
    elif cnt or len(strong_any) >= 2:
        # reported = one qualifying source, or 2+ outlets known only from search summaries. Owner Dec 2: hedged wording
        # ("guides say", "según las fuentes") does NOT make it publishable: a material claim still needs 2 qualifying
        # sources, an official one or our own gameplay (evaluate() blocks it)
        status, conf = "reported", "medium"
    elif ev and all(e.get("type") in WEAK_TYPES for e in ev):
        status, conf = "theory", "low"
    else:
        status, conf = "unsupported", "low"
    # "game" (the default kind) counts as a gameplay instruction; reporting about players/outlets/Rockstar statements is
    # kind "reporting", real-world facts "real-world" (owner Dec 1: the standard isn't lowered by relabelling)
    if c.get("kind", "game") in ("instruction", "game") and status == "reported" and not inspected and not official:
        # owner Nov 30 + Dec 1: "Search summaries alone are insufficient for gameplay instructions; hedges are never a
        # gate bypass" / "Four search summaries do not establish four independently verified sources ... Do not lower
        # the evidence standard simply because a website is blocked." Where / how / unlock / payout claims need at
        # least one source read directly (checked: direct|visual), an official source, or our own gameplay record.
        return "unverified", "low", probs + [
            "gameplay instruction backed only by search summaries: read an original source (checked: direct), use "
            "an official one, or record gameplay; until then HOLD the claim (no wording makes it publishable)"]
    # Dec 1 (owner: "Verify source independence"): a direct-read audit (studio.sourcecheck adopt) can only make a claim
    # STRICTER: its evidence list mixes supporting and contradicting quotes, so host counting alone can't tell.
    av = (c.get("audit") or {}).get("verdict")
    if av in ("contradicted", "conflicting"):
        return "conflicting", "low", probs + [f"direct-read audit: {av} ({(c['audit'].get('conflicts') or '')[:140]}): "
                                              "correct the line to what the sources say, or cut/hold it"]
    if av in ("single-source", "not-found") and status == "confirmed":
        if c.get("kind", "game") in ("instruction", "game"):
            return "unverified", "low", probs + [f"direct-read audit: {av}: a gameplay claim needs 2 independent sources "
                                                 "read directly (or official / our gameplay): hold it or cut the line"]
        status, conf = ("reported", "medium") if av == "single-source" else ("unsupported", "low")
    order = ["low", "medium", "high"]
    if c.get("confidence") and order.index(c["confidence"]) > order.index(conf):
        probs.append(f"confidence '{c['confidence']}' is higher than the evidence allows ('{conf}')")
    if status != "confirmed" and c.get("wording", "fact") == "fact":
        probs.append(f"{status}: must be worded as hedged (reportedly / fans say / según / no confirmado), not as fact")
    return status, conf, probs


BASIS = {"confirmed": "officially confirmed / directly verified", "reported": "reported but below the evidence standard",
         "unverified": "gameplay instruction without a directly read source (held)",
         "theory": "fan interpretation", "conflicting": "conflicting information", "unsupported": "unverified claim"}


def basis(c, status):
    """Owner Nov 29 categories: official, directly verified gameplay, corroborated reporting, fan interpretation,
    conflicting information, unverified."""
    if status == "confirmed":
        ev = c.get("evidence") or []
        if own_product(c) and any(e.get("type") == "first-party" for e in ev):
            return "first-party (our own product, read directly)"
        if any(OFFICIAL_HOSTS.search(host(e.get("url", ""))) or e.get("type") == "official" for e in ev):
            return "official"
        if any(e.get("type") == "first-hand" and not first_hand_problems(e.get("test") or {}) for e in ev):
            return "directly verified gameplay (first-hand test by Vice Replay)"
        if any(e.get("type") == "gameplay" and _seen(e) for e in ev):
            return "gameplay footage reviewed (not our own test)"
        return "corroborated (one source read directly)" if c.get("kind") != "real-world" else "real-world fact, 2+ outlets"
    return BASIS.get(status, status)


CLASSES = ("official", "first-party", "gameplay-verified", "corroborated", "reported", "disputed", "unverified")


def evidence_class(c, status):
    """The owner's Nov 30 evidence class for a claim (see the module doc)."""
    if status == "conflicting":
        return "disputed"
    if status in ("theory", "unsupported", "unverified"):
        return "unverified"
    if status == "reported":
        return "reported"
    ev = c.get("evidence") or []
    if own_product(c) and any(e.get("type") == "first-party" for e in ev):
        return "first-party"
    if any((OFFICIAL_HOSTS.search(host(e.get("url", ""))) or e.get("type") == "official") and _seen(e)
           for e in ev):
        return "official"
    if any(e.get("type") == "first-hand" and not first_hand_problems(e.get("test") or {}) for e in ev):
        return "gameplay-verified"
    return "corroborated"


def record_advice(c):
    """Owner Nov 30: "Record URLs, access dates, evidence and limitations" (advice; the gate's rules are unchanged)."""
    out = [f"evidence without an access date ('accessed'): {e.get('url', '?')}" for e in c.get("evidence") or []
           if e.get("type") not in ("first-hand",) and not e.get("accessed")]
    if c.get("material", True) and not c.get("limitations") and not own_product(c):
        out.append("no 'limitations' recorded (what the sources don't show: version, platform, untested parts)")
    return out


# Dec 22 (audit F5): a card shows more than text/title/sub/lines (map and step labels, list items, quiz options, versus
# sides, kicker/ticker, notes, tier rows); these keys are layout, colour or file names, not words on screen
CARD_STYLE = {"type", "bg", "img", "src", "locale", "pink", "seed", "side", "style", "at", "winner", "band"}
CARD_MAIN = ("text", "title", "sub", "lines")
CARD = ".card"  # suffix of the script line that carries a card's other words


def card_main(c):
    """A card's headline words (text, title, sub, lines) as one line: the hedge check reads them together."""
    return " ".join(str(x) for x in [c.get("text"), c.get("title"), c.get("sub"), *(c.get("lines") or [])] if x)


def card_extra(c):
    """Dec 22 (audit F5): every other word on the card (labels, items, options, rows...), walked recursively."""
    out = []

    def walk(o):
        if isinstance(o, dict):
            for k, v in o.items():
                if k not in CARD_STYLE:
                    walk(v)
        elif isinstance(o, (list, tuple)):
            for v in o:
                walk(v)
        elif isinstance(o, (str, int, float)) and not isinstance(o, bool) and str(o).strip():
            out.append(str(o).strip())
    walk({k: v for k, v in c.items() if k not in CARD_MAIN})
    return " ".join(out)


def _segment_lines(prefix, s):
    for f in ("text", "text_es", "say", "say_es", "headline", "headline_es"):
        if s.get(f):
            yield f"{prefix}.{f}", s[f]
    for f in ("chart", "chart_es"):
        c = s.get(f) or {}
        if not isinstance(c, dict):
            continue
        t = card_main(c)
        if t:
            yield f"{prefix}.{f}", t
        x = card_extra(c)
        if x:
            yield f"{prefix}.{f}{CARD}", x


def script_lines(ep):
    """Every line a viewer hears or reads: narration and the lettering on cards (EN and ES). Dec 22 (audit F5): every
    word on a card (its labels, items and options too) and the segments of multi-Short episodes ("shorts")."""
    for key in ("segments", "short"):
        for i, s in enumerate(ep.get(key) or []):
            yield from _segment_lines(f"{key}[{i}]", s)
    for sh in ep.get("shorts") or []:
        for i, s in enumerate(sh.get("segments") or []):
            yield from _segment_lines(f"shorts[{sh.get('id')}][{i}]", s)


def _shorts_text(ep, keys):
    """Titles/descriptions of a multi-Short episode's Shorts (EN, and ES as '<field>_es')."""
    for sh in ep.get("shorts") or []:
        for src, sfx in ((sh, ""), (sh.get("es") or {}, "_es")):
            for k in keys:
                if isinstance(src.get(k), str) and src[k]:
                    yield f"shorts[{sh.get('id')}].{k}{sfx}", src[k]


def published_lines(ep):
    """script_lines plus the descriptions (EN + ES): everything a viewer reads or hears about the video."""
    yield from script_lines(ep)
    for where, t in (("short_description", ep.get("short_description")), ("description", ep.get("description")),
                     ("short_es.description", (ep.get("short_es") or {}).get("description"))):
        if t:
            yield where, t
    yield from _shorts_text(ep, ("description",))  # Dec 22 (audit F5)


def claim_keywords(c):
    """A claim's keywords in both languages (Dec 22, audit F7: "keywords_es" holds the Spanish words when the
    English ones don't appear in the Spanish lines)."""
    return [k for k in list(c.get("keywords") or []) + list(c.get("keywords_es") or []) if k]


def removed_claim_problems(ep):
    """Impl 002.2 (Dec 6, lesson L-removed-claim-on-es-card): a claim moved to claims_removed must not survive anywhere a
    viewer reads or hears it, in either language (the Spanish card kept the cut 'GTA 4 + GTA 5 + Red Dead 2' line)."""
    out = []
    for c in ep.get("claims_removed") or []:
        kws = [k.lower() for k in claim_keywords(c)]
        for where, t in published_lines(ep):
            hit = next((k for k in kws if k in t.lower()), None)
            if hit:
                out.append(f"removed claim still in {where}: {t[:70]!r} (keyword {hit!r}; removed: {c.get('claim')!r})")
    return out


# Impl 002.3 #4 (owner Dec 6: "apply the same principle to all relevant content formats ... A corrected script must not
# authorize an outdated rendered video"). The episode check above reads the SCRIPT; these read what was actually made:
# the rendered .txt (title + description as uploaded), the .timings.json (narration/captions as rendered), the render
# manifest's on-screen text (renderdeps "shown", renders from Dec 6 on) and the website page the video sends people to.
SITE_WINDOW = 200


def _claim_hit(c, text, strict=False):
    """The removed claim's keyword(s) found in text, or None. strict (long website pages): one keyword of 3+ words is
    enough, otherwise 2 different keywords within SITE_WINDOW characters (a lone common word such as 'ocean' in
    'Ocean View Hotel' is not the claim)."""
    low = (text or "").lower()
    kws = [k.lower() for k in claim_keywords(c)]  # Dec 22 (audit F7): Spanish keywords too
    if not strict:
        return next((k for k in kws if k in low), None)
    long_kw = next((k for k in kws if len(k.split()) >= 3 and k in low), None)
    if long_kw:
        return long_kw
    spots = sorted((m.start(), k) for k in kws for m in re.finditer(re.escape(k), low))
    for i, (pos, k) in enumerate(spots):
        for pos2, k2 in spots[i + 1:]:
            if pos2 - pos > SITE_WINDOW:
                break
            if k2 != k and k2 not in k and k not in k2:
                return f"{k} + {k2}"
    return None


def rendered_text(video):
    """(where, text) for everything a rendered video carries as text: its .txt, its timings and its manifest snapshot."""
    video = Path(video)
    txt = video.with_suffix(".txt")
    if txt.exists():
        yield txt.name, txt.read_text(errors="ignore")
    tim = video.with_suffix(".timings.json")
    if tim.exists():
        try:
            rows = json.loads(tim.read_text())
        except ValueError:
            rows = []
        for i, r in enumerate(rows if isinstance(rows, list) else []):
            for f in ("text", "text_es"):
                if isinstance(r, dict) and r.get(f):
                    yield f"{tim.name}[{i}].{f}", r[f]
    man = video.with_suffix(".inputs.json")
    if man.exists():
        try:
            shown = json.loads(man.read_text()).get("shown") or []
        except ValueError:
            shown = []
        for i, t in enumerate(shown):
            yield f"{man.name} shown[{i}]", t


def rendered_claim_problems(ep, video):
    """Removed claims (claims_removed) and fact-check cuts (cut-claims.json) still inside a RENDERED video's files: an
    outdated render is never approved because its script was corrected."""
    out = []
    phrases, entries = cut_phrases(), cut_entries()
    for where, t in rendered_text(video):
        for c in ep.get("claims_removed") or []:
            hit = _claim_hit(c, t)
            if hit:
                out.append(f"removed claim still in the render ({where}): {t[:70]!r} (keyword {hit!r}; removed: "
                           f"{c.get('claim')!r}): re-render")
        for ph in cut_hits(t, phrases, entries):  # Dec 22 (audit F2): variants too, accents/quotes/tags ignored
            out.append(f"cut claim {ph!r} still in the render ({where}) (content/learn/cut-claims.json): re-render")
    return out


def linked_pages(ep, site=None):
    """{lang: (path, file)} of the website page each language's video links to (its counted /v/ target)."""
    from . import sitelinks
    site = Path(site) if site else sitelinks.SITE
    if not sitelinks.wants_link(ep):
        return {}
    out = {}
    for lang in ("en", "es"):
        path = sitelinks.target(ep, lang).split("#")[0].split("?")[0]
        out[lang] = (path, site / path.strip("/") / "index.html")
    return out


def site_claim_problems(ep, langs=("en", "es"), site=None):
    """Removed claims still on the website page the video sends viewers to (strict matching: long pages)."""
    if not ep.get("claims_removed"):
        return []
    out = []
    for lang, (path, f) in linked_pages(ep, site).items():
        if lang not in langs or not f.exists():
            continue
        doc = f.read_text(errors="ignore")
        text = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", doc)))
        texts = cut_texts(doc)
        for c in ep["claims_removed"]:
            # Dec 22 (audit F6): also the normalized page (bold numbers, nbsp, curly quotes, accents), never instead
            norm = {"keywords": [cut_norm(k) for k in claim_keywords(c)]}
            hit = _claim_hit(c, text, strict=True) or next(
                (h for t in texts for h in [_claim_hit(norm, t, strict=True)] if h), None)
            if hit:
                out.append(f"removed claim {c.get('claim')!r} still on the linked page {path} (keywords {hit!r}): fix "
                           "the page or the claim's keywords")
    return out


def wording_problems(ep, c):
    """Lines that state a non-confirmed claim without a hedge (checked per line, EN and ES)."""
    if c.get("wording") != "hedged":
        return []
    kws = [k.lower() for k in claim_keywords(c)]  # Dec 22 (audit F7): + keywords_es
    out = []
    lines = list(script_lines(ep))
    main = dict(lines)
    for where, t in lines:
        # a card's other words (labels, items: Dec 22, audit F5) count as hedged when the card's headline is
        ctx = t + " " + main.get(where[:-len(CARD)], "") if where.endswith(CARD) else t
        if any(k in t.lower() for k in kws) and not HEDGE.search(ctx):
            out.append(f"{where} states it without a hedge: {t[:70]!r}")
    return out


def evaluate(ep):
    """{"claims": [...], "blockers": [...], "advice": [...]} for the publishing gate."""
    rows, block, advice = [], [], []
    for c in ep.get("claims") or []:
        status, conf, probs = verdict(c)
        wp = wording_problems(ep, c)
        rows.append({"claim": c.get("claim"), "status": status, "class": evidence_class(c, status),
                     "basis": basis(c, status), "confidence": conf,
                     "inspected": sum(1 for e in c.get("evidence", []) if _seen(e)),
                     "independent": len(independent(c.get("evidence") or [])),
                     "qualifying": len(counted(c.get("evidence") or [])), "problems": probs + wp})
        if c.get("material", True) and status == "unsupported":
            block.append(f"unsupported material claim: {c.get('claim')!r} (cut it or add 2 independent sources)")
        elif c.get("material", True) and status in ("reported", "unverified") and c.get("wording") == "hedged":
            # owner Dec 2: "Changing a claim to 'reports suggest' or 'according to guides' does not automatically make
            # it publishable": hold it, cut it, or find 2 qualifying sources / official / our gameplay
            block.append(f"{BASIS[status]} can't carry a material claim, even hedged: {c.get('claim')!r} "
                         "(needs 2 independent sources read directly that state it, an official source or our gameplay)")
        elif c.get("material", True) and status in ("theory", "conflicting"):
            # owner Nov 29: "Do not use disclaimers to bypass the factual publishing gate": a fan interpretation or a
            # conflict can't carry a material claim, however it's worded
            block.append(f"{BASIS[status]} can't carry a material claim: {c.get('claim')!r} (hold it or cut it)")
        elif probs or wp:
            (block if c.get("material", True) else advice).extend(f"{c.get('claim')!r}: {p}" for p in probs + wp)
        advice.extend(f"{c.get('claim')!r}: {n}" for n in ownership_notes(c.get("evidence")))
        advice.extend(f"{c.get('claim')!r}: {n}" for n in record_advice(c))
        if not c.get("material", True) and status == "conflicting" and not wp and c.get("wording") != "hedged":
            advice.append(f"{c.get('claim')!r}: disputed: every line that states it must disclose the uncertainty")
    # Nov 29 (advanced-tracker correction): a claim a fact-check cut (content/learn/cut-claims.json) can't come back in
    # the narration, cards, titles OR descriptions (the old absolute was still in both descriptions)
    phrases, entries = cut_phrases(), cut_entries()
    for where, t in public_text(ep):
        for ph in cut_hits(t, phrases, entries):  # Dec 22 (audit F2): variants (translations) too, accent-insensitive
            block.append(f"{where} repeats a cut claim {ph!r} (content/learn/cut-claims.json): rewrite it")
    said = [(w, t) for w, t in list(script_lines(ep)) + [("title", ep.get("title", "")), ("title_es", ep.get("title_es", "")),
                                                        ("description", ep.get("description", ""))] if t and SAYS_TESTED.search(t)]
    if said and not tested_claims(ep):
        block.append(f"{said[0][0]} says we tested it ({said[0][1][:60]!r}) but no claim has a complete first-hand test "
                     "record (studio.sources.first_hand_problems): cut the wording or record the test")
    block += removed_claim_problems(ep)
    return {"claims": rows, "blockers": block, "advice": advice}


CUT_FILE = Path(__file__).resolve().parent.parent / "content" / "learn" / "cut-claims.json"
_INLINE_TAG = re.compile(r"</?(?:a|abbr|b|code|em|i|mark|small|span|strong|sub|sup|u)\b[^>]*>", re.I)
_DECODED_TAG = re.compile(r"</?[a-zA-Z][a-zA-Z0-9]*(?:\s[^<>]{0,200})?/?>")  # '&lt;b&gt;' once entities are decoded
_QUOTES = str.maketrans({"\u2018": "'", "\u2019": "'", "\u201a": "'", "\u201b": "'", "\u02bc": "'",
                         "\u201c": '"', "\u201d": '"', "\u201e": '"'})


def cut_norm(s, glue=""):
    """Dec 22 (audits F2, F6, WEB-5): the ONE normalization for matching cut claims, used on both sides (the phrase and
    the text) by the gate, the render check, the answers page and the website check. Inline tags go without a space
    ('pays <b>$500</b>' reads 'pays $500'; glue=" " keeps a space instead), other tags become spaces, entities are
    decoded, NFKC (nbsp -> space), curly quotes and dashes unified, accents stripped ('Moré' = 'More'), whitespace
    collapsed, casefolded."""
    s = _INLINE_TAG.sub(glue, str(s or ""))
    s = html.unescape(re.sub(r"<[^>]+>", " ", s))
    s = _DECODED_TAG.sub(" ", _INLINE_TAG.sub(glue, s))
    s = re.sub(r"[\u2010-\u2015\u2212]", "-", unicodedata.normalize("NFKC", s).translate(_QUOTES))
    s = "".join(ch for ch in unicodedata.normalize("NFKD", s) if not unicodedata.combining(ch))
    return re.sub(r"\s+", " ", s).casefold().strip()


_norm_phrase = functools.lru_cache(maxsize=8192)(cut_norm)


def cut_texts(text):
    """The text normalized for cut-claim matching: inline tags dropped, and (when that differs) kept as a space, so
    joining a tag's neighbours never hides a phrase the old matcher found."""
    a, b = cut_norm(text), cut_norm(text, glue=" ")
    return (a,) if a == b else (a, b)


def cut_entries(path=None):
    """The registry entries of content/learn/cut-claims.json (claims a fact-check cut) that are still cut: see reopened()."""
    try:
        return [c for c in json.loads(Path(path or CUT_FILE).read_text()).get("claims", []) or [] if not reopened(c)]
    except (OSError, ValueError, AttributeError):
        return []


def reopened(c):
    """Owner Nov 28 (the registry's _note): a cut claim comes back ONLY with new evidence and an independent fact-check,
    keeping its history. Dec 31: until then "confirmed" was written nowhere in code. True needs ALL of it on the entry:
    status "confirmed"; "confirmed": {"on": date, after the cut's "checked"; "by": who checked it independently;
    "sources": 2+ {"url", "quote"} from different sites}; the first reason ("why") still there. Anything missing = still cut."""
    k = c.get("confirmed") if isinstance(c, dict) else None
    if not isinstance(k, dict) or c.get("status") != "confirmed" or not str(c.get("why") or "").strip() or not str(k.get("by") or "").strip():
        return False
    day = r"20\d\d-\d\d-\d\d"
    on, cut = str(k.get("on") or ""), str(c.get("checked") or "")
    if not re.fullmatch(day, on) or not re.fullmatch(day, cut) or on <= cut:
        return False
    good = [q for q in k.get("sources") or [] if isinstance(q, dict) and str(q.get("quote") or "").strip()]
    sites = {".".join((urlparse(str(q.get("url") or "")).hostname or "").split(".")[-2:]) for q in good} - {""}
    return len(sites) >= 2


def cut_phrases(path=None):
    """Every cut phrase AND its recorded paraphrases/translations ("variants"), as written (cut_hits normalizes both
    sides). Dec 22 (audit F2): the gate read only "phrase", so 76 of the 91 variants (mostly the Spanish wording) passed
    scripts and renders while the website check blocked them."""
    out, seen = [], set()
    for c in cut_entries(path):
        for p in [c.get("phrase"), *(c.get("variants") or [])]:
            n = _norm_phrase(p) if isinstance(p, str) else ""
            if n and n not in seen:
                seen.add(n)
                out.append(p)
    return out


def cut_hits(text, phrases=None, entries=None):
    """Dec 22 (audits F1, F2, F6): the cut claims found in text: each matching phrase/variant (as given), then, for an
    entry with optional "keywords" that no phrase matched, 'phrase (keywords a + b)' when its keywords show the claim in
    other words by the strict website rule (_claim_hit: one 3+ word keyword, or 2 different keywords within
    SITE_WINDOW characters). Both sides go through cut_norm. phrases default cut_phrases(); entries default the
    registry (pass [] for phrases only)."""
    texts = cut_texts(text)
    phrases = cut_phrases() if phrases is None else phrases
    out = []
    for ph in phrases:
        n = _norm_phrase(ph) if isinstance(ph, str) else ""
        if n and any(n in t for t in texts) and ph not in out:
            out.append(ph)
    found = {_norm_phrase(h) for h in out}
    for c in cut_entries() if entries is None else entries:
        kws = [_norm_phrase(k) for k in c.get("keywords") or [] if isinstance(k, str) and k.strip()]
        names = {_norm_phrase(p) for p in [c.get("phrase"), *(c.get("variants") or [])] if isinstance(p, str)}
        if not kws or names & found:
            continue
        hit = next((h for t in texts for h in [_claim_hit({"keywords": kws}, t, strict=True)] if h), None)
        if hit:
            out.append(f"{c.get('phrase')} (keywords {hit})")
    return out


def public_text(ep):
    """Everything a viewer can read or hear: script lines plus titles and descriptions (EN and ES)."""
    yield from script_lines(ep)
    for k in ("title", "short_title", "title_es", "description", "short_description"):
        if isinstance(ep.get(k), str) and ep[k]:
            yield k, ep[k]
    es = ep.get("short_es") or {}
    for k in ("title", "description"):
        if isinstance(es.get(k), str) and es[k]:
            yield f"short_es.{k}", es[k]
    yield from _shorts_text(ep, ("title", "description"))  # Dec 22 (audit F5): multi-Short episodes


def spanish_keyword_gaps(ep):
    """Dec 22 (audit F7): [(claim, where)] for each segment whose English `text` shows a claim's keyword while its
    `text_es` shows none of the claim's keywords (keywords + keywords_es): that Spanish line is invisible to the hedge
    and removed-claim checks until the Spanish words are added as "keywords_es"."""
    segs = [(f"{key}[{i}]", s) for key in ("segments", "short") for i, s in enumerate(ep.get(key) or [])]
    segs += [(f"shorts[{sh.get('id')}][{i}]", s) for sh in ep.get("shorts") or []
             for i, s in enumerate(sh.get("segments") or [])]
    out = []
    for c in ep.get("claims") or []:
        en = [k.lower() for k in c.get("keywords") or [] if k]
        both = [k.lower() for k in claim_keywords(c)]
        for where, s in segs:
            t, es = str(s.get("text") or "").lower(), str(s.get("text_es") or "").lower()
            if es and any(k in t for k in en) and not any(k in es for k in both):
                out.append((c, where))
    return out


# --- First-hand verification (owner Nov 29: "Create a first-hand verification system... Display first-hand
# verification only when an actual test occurred. Do not falsely label guide-derived facts as personally verified.") --
# An evidence item {"type": "first-hand", "checked": "direct", "url": "rights/gameplay-clips.json#<file>", "supports":
# "...", "test": {...}} with every field below. "footage" must be a clip logged in rights/gameplay-clips.json as an
# owner capture (or a creator's written permission); the clip itself is the proof. Anything missing = not a test.
TEST_FIELDS = ("platform", "version", "date", "chapter", "prerequisites", "action", "result", "footage", "timestamp",
               "limitations")  # chapter = story chapter at the time; timestamp = where in the footage it shows (m:ss)
PLATFORMS = {"PS5", "PS5 Pro", "Xbox Series X", "Xbox Series S"}
SAYS_TESTED = re.compile(r"\b(we tested|we('ve| have)? tried it|tested by vice replay|we checked (it )?in[- ]game|"
                         r"(lo|la|los|las) (probamos|comprobamos)|probado por vice replay|comprobado en el juego)\b", re.I)


def _clips():
    try:
        return {c.get("file"): c for c in json.loads((Path(__file__).resolve().parent.parent / "rights" /
                                                       "gameplay-clips.json").read_text()).get("clips", [])}
    except (OSError, ValueError):
        return {}


def first_hand_problems(test, clips=None):
    """[] when the record proves an actual test, else what's missing."""
    from datetime import date
    clips = _clips() if clips is None else clips
    out = [f"no {f}" for f in TEST_FIELDS if not str(test.get(f) or "").strip()]
    if test.get("platform") and test["platform"] not in PLATFORMS:
        out.append(f"platform {test['platform']!r} is not one of {sorted(PLATFORMS)}")
    if test.get("date"):
        try:
            if date.fromisoformat(str(test["date"])[:10]) > date.today():
                out.append("test date is in the future")
        except ValueError:
            out.append(f"test date {test['date']!r} is not YYYY-MM-DD")
    if test.get("timestamp") and not re.fullmatch(r"\d{1,3}:\d{2}(-\d{1,3}:\d{2})?", str(test["timestamp"]).strip()):
        out.append(f"timestamp {test['timestamp']!r} is not m:ss (or m:ss-m:ss)")
    if test.get("footage"):
        clip = clips.get(test["footage"])
        if not clip:
            out.append(f"footage {test['footage']!r} isn't logged in rights/gameplay-clips.json")
        elif clip.get("source") not in ("owner-capture", "creator-permission"):
            out.append(f"footage {test['footage']!r} isn't our own capture or a permitted one")
    return out


def tested_claims(ep):
    """Claims backed by a complete first-hand test record."""
    return [c for c in ep.get("claims") or [] for e in c.get("evidence") or []
            if e.get("type") == "first-hand" and not first_hand_problems(e.get("test") or {})]


def tested_line(test, lang="en"):
    """The only public wording for a test ("Tested by Vice Replay ..."), or "" when the record isn't complete."""
    if first_hand_problems(test):
        return ""
    if lang == "es":
        return (f"Probado por Vice Replay en {test['platform']} (versión {test['version']}, {test['date']}, {test['chapter']}): {test['action']}. "
                f"Límites: {test['limitations']}")
    return (f"Tested by Vice Replay on {test['platform']} (version {test['version']}, {test['date']}, {test['chapter']}): {test['action']}. "
            f"Limits: {test['limitations']}")


# --- Topic readiness (owner Nov 29: "Opportunity score and production eligibility must remain separate. A high-scoring
# topic without sufficient factual evidence must be classified as RESEARCH_REQUIRED, not READY.") -----------------
# A candidate's "sources" are free text with URLs. Fan wikis / databases / social posts never make a topic ready on their
# own (the La Perle case: two wiki URLs + a map label counted as "verified"); an official page, or 2+ independent
# non-fan sites, does.
FAN_HOSTS = re.compile(r"(^|\.)(fandom\.com|thegameswiki\.com|meowdb\.com|gta\.wiki|wikily\.gg|wikipedia\.org|reddit\.com|"
                       r"gtaforums\.com|x\.com|twitter\.com|tiktok\.com|discord\.(gg|com)|facebook\.com|instagram\.com)$")
_URL = re.compile(r"https?://[^\s)\]]+")


def candidate_evidence(srcs):
    """{"official": [...hosts], "independent": [...hosts], "fan": [...hosts]} from a topic's source strings."""
    off, ind, fan = set(), set(), set()
    for s in srcs or []:
        for u in _URL.findall(str(s)):
            h = host(u)
            if OFFICIAL_HOSTS.search(h):
                off.add(h)
            elif FAN_HOSTS.search(h):
                fan.add(h)
            else:
                ind.add(h)
    return {"official": sorted(off), "independent": sorted(ind), "fan": sorted(fan)}


def topic_readiness(c):
    """("READY", "") or ("RESEARCH_REQUIRED", why) for a topic candidate, whatever its score."""
    ev = candidate_evidence(c.get("sources"))
    if c.get("status") != "verified":
        return "RESEARCH_REQUIRED", f"status {c.get('status') or 'none'}"
    if ev["official"] or len(ev["independent"]) >= 2:
        return "READY", ""
    if ev["fan"] and not ev["independent"]:
        return "RESEARCH_REQUIRED", "fan wikis/posts only (" + ", ".join(ev["fan"]) + ")"
    n = len(ev["independent"])
    return "RESEARCH_REQUIRED", f"{n} independent non-fan source{'s' if n != 1 else ''} with a URL (need 2, or an official page)"


def lookup(words, root=None):
    """Shared evidence library (owner Dec 2): every episode's claims ledger is the library. Return the claims whose text
    or keywords contain ALL words, with their machine-verified evidence (quote_verified), so another worker (EN or ES)
    can reuse a verified claim instead of researching it again. Reuse still needs the claim's scope to match."""
    default_root = root is None
    root = Path(root) if root else Path(__file__).resolve().parent.parent / "episodes"
    words = [w.lower() for w in words]
    seen, out = set(), []
    for f in sorted(root.glob("*.json")):
        try:
            ep = json.loads(f.read_text())
        except Exception:
            continue
        for c in ep.get("claims") or []:
            hay = (c.get("claim", "") + " " + " ".join(c.get("keywords") or [])).lower()
            if not all(w in hay for w in words):
                continue
            ev = [e for e in c.get("evidence") or [] if e.get("quote_verified")]
            key = (c.get("claim"), tuple(sorted(e["url"] for e in ev)))
            if key in seen:
                continue
            seen.add(key)
            out.append({"episode": f.stem, "claim": c.get("claim"), "wording": c.get("wording"),
                        "independent": len(independent(c.get("evidence") or [])),
                        "verified": [{"url": e["url"], "quote": e.get("quote"), "verified": e["quote_verified"].get("at"),
                                      "supports": e.get("supports"), "support": e.get("support")} for e in ev]})
    if not default_root:
        return out
    try:  # reuse metric (owner Dec 2): how often a worker finds verified evidence instead of researching again
        import datetime as _dt
        with open(Path(__file__).resolve().parent.parent / "content" / "learn" / "evidence-reuse.jsonl", "a") as f:
            f.write(json.dumps({"at": _dt.datetime.now(_dt.timezone.utc).isoformat(timespec="seconds"), "query": " ".join(words),
                                "claims": len(out), "verified_urls": sum(len(r["verified"]) for r in out)}) + "\n")
    except OSError:
        pass
    return out


def main(argv=None):
    argv = argv if argv is not None else sys.argv[1:]
    if argv and argv[0] == "lookup":
        res = lookup(argv[1:])
        for r in res:
            print(f"- [{r['episode']}] {r['claim']} (independent: {r['independent']}, wording {r['wording']})")
            for v in r["verified"]:
                print(f"    {v['verified']} {v['url']}\n      \u00ab{v['quote']}\u00bb ({v['support'] or 'scope: see supports'}: {v['supports']})")
        print(f"{len(res)} claim(s) with machine-verified evidence" if res else "none: research it (sourcecheck grep/quote), then it joins the library")
        sys.exit(0)
    ep = json.loads(Path(argv[0]).read_text())
    r = evaluate(ep)
    if not r["claims"]:
        print("no claim ledger in this episode (\"claims\": [...]); see python -m studio.sources --help")
    for c in r["claims"]:
        print(f"- {c['class'].upper():17} {c['status']:11} [{c['basis']}] conf {c['confidence']:6} {c['independent']} independent, "
              f"{c['inspected']} inspected: {c['claim']}")
        for p in c["problems"]:
            print(f"    ! {p}")
    print("BLOCKERS:\n  " + "\n  ".join(r["blockers"]) if r["blockers"] else "no blockers")
    sys.exit(1 if r["blockers"] else 0)


if __name__ == "__main__":
    main()
