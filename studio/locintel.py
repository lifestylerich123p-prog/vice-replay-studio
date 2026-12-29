"""Location intelligence registry (owner Dec 1, "GTA 6 Map Intelligence System 2.0": "Build the central location
intelligence registry ... Extend existing map and fact infrastructure rather than creating unnecessary competing
databases").

Like studio/facts.py, nothing is stored twice: the registry is REBUILT from records that already exist, so it can't
drift from them:
  - site/map-pins.json                     published pins (stable ids, protected by tests/test_pin_ids.py)
  - content/research/<date>/locations/*.json   per-location research with direct-read quotes (studio.sourcecheck)
  - episodes/*.json claims ledgers         evidence behind the pins that have videos (studio.sources)
  - content/learn/source-lineage.json      who copies whose data (a GameMapa marker is GTABase's marker)
  - content/learn/corrections-log.jsonl    correction history; site/pin-videos.json public videos per language
Output: content/learn/location-registry.json (generated: edit the sources, then rebuild).

Status of a location (owner's classes, strictest evidence wins, re-computed here, never copied from a helper):
  OFFICIAL_CONFIRMED        Rockstar's own page or a place name printed on Rockstar's official map
  GAMEPLAY_CONFIRMED        our own complete first-hand test record (studio.sources.first_hand_problems() empty)
  INDEPENDENTLY_CORROBORATED  2+ independent sources (lineage-aware) with quotes FOUND on the fetched pages, and the
                            position known to district level or better
  APPROXIMATE               it exists (verified) but only the wider area is known
  CONFLICTING               reliable sources disagree on where it is
  COMMUNITY_REPORTED        a lead: one source, or guide names recorded before the Dec 1 direct-read standard
  OUTDATED                  flagged after a patch or a correction; re-check before use
  UNVERIFIED                nothing sufficient
Coordinates and mechanics are judged separately: `coord` = how precisely we can place it (we never invent game
coordinates; pins sit on printed labels of Rockstar's map, studio.mappins), `mechanic` = what you can do there.
"Reliable" (owner targets 100 / 250 / 500 / 1,000) = OFFICIAL / GAMEPLAY / INDEPENDENTLY_CORROBORATED only.

    python -m studio.locintel build        # write the registry, print the inventory
    python -m studio.locintel inventory    # counts by status and category, progress to the targets
    python -m studio.locintel queue        # what to verify next (pins without direct-read evidence first)
    python -m studio.locintel show <id>
    python -m studio.locintel verify [files] --apply   # re-check every research quote on the page, stamp it
    python -m studio.locintel daily        # incremental: re-fetch unsettled sources (sha compare) + 1 video search
    python -m studio.locintel weekly       # coverage / staleness audit -> content/learn/locintel-weekly.md
"""
import argparse
import ast
import datetime as dt
import json
import re
from collections import Counter
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "content" / "learn" / "location-registry.json"
ET = ZoneInfo("America/New_York")


def today_et(now=None):
    """The channel's day (Dec 27: a build at 7:30 PM ET printed tomorrow's date on ten map pages)."""
    return (now or dt.datetime.now(dt.timezone.utc)).astimezone(ET).date()


STATUSES = ("OFFICIAL_CONFIRMED", "GAMEPLAY_CONFIRMED", "INDEPENDENTLY_CORROBORATED", "APPROXIMATE", "CONFLICTING",
            "COMMUNITY_REPORTED", "OUTDATED", "UNVERIFIED")
RELIABLE = {"OFFICIAL_CONFIRMED", "GAMEPLAY_CONFIRMED", "INDEPENDENTLY_CORROBORATED"}
TARGETS = (100, 250, 500, 1000)
FINE = {"landmark/street", "district", "official map label"}
# owner's Priority A / B / C (Dec 1); pins' own categories map onto them
PRIORITY = {"A": ("tattoo", "barber", "salon", "shoe", "footwear", "clothing", "garage", "safehouse", "mod", "custom",
                  "pay 'n' spray", "pay-n-spray", "dealer", "jewel", "fence", "pawn", "sell", "stolen", "shops", "mods"),
            "B": ("collectible", "stunt", "fishing", "hunting", "animal", "wild", "rare", "vehicle", "cars", "money",
                  "hidden", "eggs", "treasure", "base jump", "shipwreck", "deer", "alligator"),
            "C": ("transport", "bus", "restaurant", "landmark", "places", "service")}
ASSET_NOTE = ("pin graphic is ours, drawn on Rockstar's official map art (fan policy; licensing request pending since "
              "Nov 29: no commercial use next to the map)")


def _load(p, default):
    try:
        return json.loads(Path(p).read_text())
    except (OSError, ValueError):
        return default


def slug(s):
    return re.sub(r"[^a-z0-9]+", "-", str(s or "").lower().replace("'", "").replace("’", "")).strip("-")


def priority_of(text):
    t = str(text or "").lower()
    for p in ("A", "B", "C"):
        if any(k in t for k in PRIORITY[p]):
            return p
    return "C"


def axis_of(fact):
    """exists / location / mechanic / unlock / price / count for a research fact (an explicit "axis" wins).
    Only exists + location decide the location status; count facts ("there are 19") never do."""
    if fact.get("axis"):  # owner's phase-2 axes map onto the registry's
        return {"area": "location", "name": "exists", "category": "exists", "functionality": "mechanic",
                "coordinates": "coordinates"}.get(fact["axis"], fact["axis"])
    t = re.sub(r"pay ?'?n'? ?spray", "paynspray", (fact.get("fact") or "").lower().replace("’", "'"))
    if re.search(r"\bthere (are|is) \d+|\b\d+ (locations|shops|stores|branches|garages|parlou?rs|salons|spots)\b|"
                 r"\btotal\b|\bcount\b", t):
        return "count"
    if re.search(r"\$\s?\d|price|cost|\bpays?\b|reward|payout", t):
        return "price"
    if re.search(r"unlock|chapter|mission|after |available from|requires?|edition|exclusive|only open", t):
        return "unlock"
    if re.search(r"\bcan\b|lets you|\bbuy|\bsell|customi[sz]|repair|respray|tracker|tattoo design|haircut|"
                 r"store (a|your)|\bsave\b|\bhunt|\bfish|collect|\bjump", t) and not re.search(
                 r"\b(located|is in|is at|sits|found in|found on|exists|listed at|listed under)\b", t):
        return "mechanic"
    named_place = re.search(r"\b(in|at|near) (the )?[A-Z][a-z]", fact.get("fact") or "")  # "exists in Hamlet"
    if re.search(r"\bexists?\b|\bnamed\b", t) and not named_place and not re.search(
            r"\b(located|is at|district|county|near|street|beach|listed at|listed under)\b", t):
        return "exists"
    return "location"


RANK = {"OFFICIAL_CONFIRMED": 5, "GAMEPLAY_CONFIRMED": 5, "INDEPENDENTLY_CORROBORATED": 4, "APPROXIMATE": 3,
        "COMMUNITY_REPORTED": 2, "UNVERIFIED": 1}


def stricter(computed, claimed):
    """A helper's status is a ceiling, our computation another: the stricter one stands (CONFLICTING / OUTDATED from
    either side win)."""
    for s in ("OUTDATED", "CONFLICTING"):
        if s in (computed, claimed):
            return s
    if claimed not in RANK:
        return computed
    return computed if RANK.get(computed, 0) <= RANK[claimed] else claimed


def quote_ok(e, text_cache):
    """A quote counts when `python -m studio.locintel verify --apply` found it on the fetched page (it writes
    quote_verified {at, sha}), or when the cached page text holds it now. Never fetches: building the registry is
    offline and repeatable."""
    from . import sourcecheck
    url, q = e.get("url") or "", e.get("quote") or ""
    if not url or not q:
        return False
    if (e.get("quote_verified") or {}).get("sha"):
        return True
    if url not in text_cache:
        p = sourcecheck._cache_path(url)
        text_cache[url] = p.read_text() if p.exists() else ""
    return bool(text_cache[url]) and sourcecheck.has_quote(text_cache[url], q)


def verify(paths, apply=False):
    """Check every recorded quote against the page itself (fetched once, cached) and, with apply, stamp the evidence
    with quote_verified {at, sha} or remove a stale stamp. A page we can't read right now (bot-protected, refused, empty)
    proves nothing about the quote: its old stamp stays, with its old date (Dec 29: six VGC stamps were wrongly removed).
    Returns [(file, url, found)]."""
    from . import sourcecheck
    rows = []
    for f in paths:
        r = _load(f, None)
        if not isinstance(r, dict):
            continue
        for fa in r.get("facts") or []:
            for e in fa.get("evidence") or []:
                if not e.get("url") or not e.get("quote"):
                    continue
                rec, txt = sourcecheck.page_text(e["url"])
                ok = bool(txt) and sourcecheck.has_quote(txt, e["quote"])
                rows.append((str(f), e["url"], ok))
                if ok:
                    e["quote_verified"] = {"at": today_et().isoformat(), "sha": rec.get("sha")}
                elif txt.strip():  # the page was read and the quote is gone
                    e.pop("quote_verified", None)
        if apply:
            Path(f).write_text(json.dumps(r, indent=1, ensure_ascii=False) + "\n")
    return rows


def judge_fact(f, text_cache, pairs):
    from . import sources
    good = [e for e in f.get("evidence") or [] if not e.get("relays") and quote_ok(e, text_cache)]
    # owner Dec 1 (phase 2): "Do not treat quotation matching as proof of semantic accuracy": only evidence whose quote
    # EXPLICITLY states the claim counts toward "verified" (support labels from the helper or the semantic audit);
    # unrated or partial support caps the fact at "partial".
    explicit = [e for e in good if e.get("support") == "explicit"]
    official = any(sources.OFFICIAL_HOSTS.search(sources.host(e["url"])) for e in explicit)
    ind = sources.independent(explicit, pairs, leads=False)
    loose = sources.independent([e for e in good if e.get("support") in (None, "explicit", "partial")], pairs, leads=False)
    if f.get("verdict") == "conflicting" or any(e.get("support") == "contradicts" for e in good):
        v = "conflicting"
    elif official or len(ind) >= 2:
        v = "verified"
    elif len(loose) >= 2:
        v = "partial"
    elif ind or loose:
        v = "single-source"
    else:
        v = "not-found"
    return {"fact": f.get("fact"), "axis": axis_of(f), "verdict": v, "claimed": f.get("verdict"), "official": official,
            "independent": sorted({sources.origin_host(e["url"], pairs) for e in ind}),
            "quotes_found": len(good), "quotes_recorded": len(f.get("evidence") or []),
            "explicit": len(explicit), "support": sorted({e.get("support") or "unrated" for e in good}),
            "urls": [e.get("url") for e in f.get("evidence") or []]}


def status_from(facts, precision, first_hand=False, outdated=False):
    """(location status, mechanic status) from judged facts. Strictest evidence wins; nothing is upgraded."""
    if outdated:
        return "OUTDATED", "OUTDATED"

    def one(fs, fine=True, exists=()):
        if first_hand:
            return "GAMEPLAY_CONFIRMED"
        if any(x["verdict"] == "verified" and x["official"] for x in fs):
            return "OFFICIAL_CONFIRMED"
        if any(x["verdict"] == "conflicting" for x in fs):
            return "CONFLICTING"
        if any(x["verdict"] == "verified" for x in fs):
            return "INDEPENDENTLY_CORROBORATED" if fine else "APPROXIMATE"
        if any(x["verdict"] == "verified" for x in exists):
            return "APPROXIMATE"  # it exists; where exactly isn't proven
        if any(x["verdict"] in ("single-source", "partial") for x in list(fs) + list(exists)):
            return "COMMUNITY_REPORTED"
        return "UNVERIFIED"
    loc = [x for x in facts if x["axis"] == "location"]
    ex = [x for x in facts if x["axis"] == "exists"]
    mech = [x for x in facts if x["axis"] == "mechanic"]
    return one(loc, precision in FINE, ex), (one(mech) if mech else "NOT_RECORDED")


def research_records(root=ROOT, pairs=None, text_cache=None):
    from . import sources
    pairs = sources.lineage() if pairs is None else pairs
    text_cache = {} if text_cache is None else text_cache
    out = {}
    for f in sorted((root / "content" / "research").glob("*/locations/*.json")):
        r = _load(f, None)
        if not isinstance(r, dict) or not r.get("name_en"):
            continue
        facts = [judge_fact(x, text_cache, pairs) for x in r.get("facts") or []]
        prec = r.get("coordinate_precision") or "unknown"
        loc, mech = status_from(facts, prec, outdated=bool(r.get("outdated")))
        loc = stricter(loc, r.get("location_status"))
        mech = stricter(mech, r.get("mechanic_status")) if mech != "NOT_RECORDED" else mech
        rid = slug(f"{r['name_en']} {r.get('district') or ''}") if r.get("district") else slug(r["name_en"])
        last = max([r.get("checked") or ""] + [x.get("checked") or "" for x in out.get(rid, {}).get("history", [])])
        out[rid] = {
            "id": rid, "kind": "candidate", "research_id": r.get("id"), "file": str(f.relative_to(root)),
            "name_en": r.get("name_en"), "name_es": r.get("name_es"), "in_game_name": r.get("name_en"),
            "category": r.get("category"), "priority": r.get("priority") or priority_of(r.get("category")),
            "district": r.get("district"), "region": r.get("region"),
            "coord": {"system": "Rockstar official Leonida map (fractions of the printed poster; studio.mappins)",
                      "precision": prec if loc in RELIABLE | {"APPROXIMATE"} else "unknown",
                      "detail": r.get("location_detail")},
            "status": loc, "claimed_status": r.get("location_status"), "mechanic": {"status": mech, "what": r.get("mechanic")},
            "unlock": r.get("unlock"), "character": r.get("character"), "time_dependent": r.get("time_dependent"),
            "price_or_reward": r.get("price_or_reward") if any(x["axis"] == "price" and x["verdict"] == "verified"
                                                               for x in facts) else None,
            "facts": facts, "independent": sorted({h for x in facts if x["axis"] in ("location", "exists") for h in x["independent"]}),
            "conflicts": r.get("conflicts") or [], "spoiler_risk": r.get("spoiler_risk"),
            "game_mode": "story", "platform": None, "game_version": None,
            "content_potential": r.get("content_potential"), "gameplay_test": r.get("gameplay_test"),
            "lead_origin": r.get("lead_origin"), "asset_licensing": "no assets yet (facts only; nothing copied)",
            "guide": None, "video_en": None, "video_es": None, "last_verified": last or None,
        }
    return out


def _pin_guides(root=ROOT):
    """PIN_GUIDES from tools/site_guides.py, read as a literal (importing that file rebuilds the site)."""
    try:
        tree = ast.parse((root / "tools" / "site_guides.py").read_text())
    except (OSError, SyntaxError):
        return {}
    for node in tree.body:
        if isinstance(node, ast.Assign) and any(getattr(t, "id", "") == "PIN_GUIDES" for t in node.targets):
            try:
                return ast.literal_eval(node.value)
            except ValueError:
                return {}
    return {}


def _tokens(p):
    stop = {"location", "locations", "store", "shop", "where", "animal", "legendary", "unique", "edition", "ultimate",
            "early", "first", "best"}
    words = {w for w in re.findall(r"[a-z][a-z'’]{4,}", ((p.get("en") or {}).get("t") or "").lower()) if w not in stop}
    return {str(p.get("at") or "").lower()} | {a.lower() for a in p.get("aliases") or []} | words


def pin_records(root=ROOT, pairs=None):
    from . import mappins, sources
    pairs = sources.lineage() if pairs is None else pairs
    data = _load(root / "site" / "map-pins.json", {})
    vids = (_load(root / "site" / "pin-videos.json", {}) or {}).get("pins", {})
    guides = _pin_guides(root)
    fixes = [json.loads(x) for x in (root / "content" / "learn" / "corrections-log.jsonl").read_text().splitlines()
             if x.strip()] if (root / "content" / "learn" / "corrections-log.jsonl").exists() else []
    out = {}
    for p in data.get("pins", []):
        pid = p["id"]
        toks = {t for t in _tokens(p) if t}
        classes, n_ind = [], 0
        for s in p.get("videos") or []:
            if s.startswith("yt:"):
                continue
            for c in (_load(root / "episodes" / f"{s}.json", {}) or {}).get("claims") or []:
                text = " ".join(str(c.get(k) or "") for k in ("claim", "claim_es")).lower()
                if not any(t in text for t in toks) or axis_of({"fact": c.get("claim")}) != "location":
                    continue  # only claims about WHERE it is decide the location status
                v = sources.verdict(c)
                st = v[0] if isinstance(v, tuple) else v
                cls = sources.evidence_class(c, st)
                seen = [e for e in c.get("evidence") or [] if sources._seen(e)]
                classes.append(cls)
                if cls == "corroborated":
                    n_ind = max(n_ind, len(sources.independent(seen, pairs, leads=False)))
        # Dec 1 phase 2: a pin re-verified from direct reads (content/research/<date>/pins/<id>.json) is judged on that
        # evidence (quotes re-checked, explicit support only, helper status as a ceiling); the newest file wins
        rv = sorted((root / "content" / "research").glob(f"*/pins/{pid}.json"))
        reverified = None
        if rv:
            r = _load(rv[-1], {}) or {}
            rfacts = [judge_fact(x, {}, pairs) for x in r.get("facts") or []]
            rloc, rmech = status_from(rfacts, r.get("coordinate_precision") or "unknown")
            reverified = {"file": str(rv[-1].relative_to(root)), "status": stricter(rloc, r.get("location_status")),
                          "mechanic": stricter(rmech, r.get("mechanic_status")) if rmech != "NOT_RECORDED" else rmech,
                          "precision": r.get("coordinate_precision"), "public_text_check": r.get("public_text_check"),
                          "facts": rfacts}
        if p.get("first_hand"):
            st = "GAMEPLAY_CONFIRMED"
        elif reverified and p["cat"] != "places":
            st = reverified["status"]
        elif p["cat"] == "places" or "official" in classes:
            st = "OFFICIAL_CONFIRMED"
        elif "gameplay-verified" in classes:
            st = "GAMEPLAY_CONFIRMED"
        elif "disputed" in classes:
            st = "CONFLICTING"
        elif "corroborated" in classes and n_ind >= 2:
            st = "INDEPENDENTLY_CORROBORATED"
        elif len(p.get("src") or []) >= 2:
            st = "COMMUNITY_REPORTED"  # guide names recorded before the Dec 1 direct-read standard
        else:
            st = "UNVERIFIED"
        try:
            x, y = mappins.where(p["at"])
            coord = {"system": "Rockstar official Leonida map (fractions of the printed poster; studio.mappins)",
                     "x": round(x + p.get("dx", 0), 4), "y": round(y + p.get("dy", 0), 4),
                     "precision": "official map label" if p["cat"] == "places" else "district",
                     "detail": f"placed at the printed label '{p['at']}'" + (" and nudged" if "dx" in p or "dy" in p else "")}
        except KeyError:
            coord = {"system": None, "precision": "unknown", "detail": p.get("at")}
        v = vids.get(pid) or {}
        g = guides.get(pid) or guides.get("cat:" + p["cat"]) or {}
        out[pid] = {
            "id": pid, "kind": "pin", "name_en": p["en"]["t"], "name_es": p["es"]["t"], "in_game_name": None,
            "category": p["cat"], "priority": priority_of(p["cat"] + " " + p["en"]["t"]), "district": p.get("at"),
            "region": None, "coord": coord, "status": st,
            "mechanic": {"status": (reverified or {}).get("mechanic") or "NOT_RECORDED", "what": None},
            "evidence_classes": sorted(set(classes)), "independent_n": n_ind, "sources_named": p.get("src") or [],
            "reverified": {k: v for k, v in (reverified or {}).items() if k != "facts"} or None,
            "game_mode": "story", "platform": None, "game_version": None,
            "guide": g or None, "video_en": (v.get("en") or {}).get("id"), "video_es": (v.get("es") or {}).get("id"),
            "episodes": [s for s in p.get("videos") or [] if not s.startswith("yt:")],
            "asset_licensing": ASSET_NOTE, "old_ids": p.get("old_ids") or [],
            "corrections": [{"from": c.get("from"), "to": c.get("to"), "why": c.get("why"), "at": c.get("at")}
                            for c in fixes if f"map-pins.json#{pid}" in json.dumps(c.get("assets") or [])],
            "last_verified": data.get("checked"),
        }
    return out


def _readable_here(e):
    """True when this environment can judge the evidence: a committed quote_verified stamp, or the page text in this
    container's cache (output/source-cache is not committed, so it differs between environments)."""
    from . import sourcecheck
    if not e.get("url") or not e.get("quote") or (e.get("quote_verified") or {}).get("sha"):
        return True
    p = sourcecheck._cache_path(e["url"])
    return p.exists() and bool(p.read_text().strip())


def keep_when_unreadable(locs, prev, root=ROOT, readable=None):
    """Maintenance Dec 7 review (26 status flips between containers): a status is never DOWNGRADED only because a
    source page can't be read in this environment. When the new status ranks below the previous registry's and any
    evidence behind it is unreadable here, the previous judgment (status, facts, coordinate precision, mechanic) is
    kept. CONFLICTING / OUTDATED always apply; upgrades and evidence-based downgrades (every page readable) apply."""
    readable = readable or _readable_here
    kept = []
    for x in locs:
        p = prev.get(x["id"])
        if not p or x["status"] in ("CONFLICTING", "OUTDATED") or RANK.get(x["status"], 0) >= RANK.get(p.get("status"), 0):
            continue
        src = x.get("file") or (x.get("reverified") or {}).get("file")
        r = _load(root / src, {}) if src else {}
        ev = [e for fa in (r or {}).get("facts") or [] for e in fa.get("evidence") or [] if not e.get("relays")]
        if not any(not readable(e) for e in ev):
            continue
        kept.append({"id": x["id"], "computed": x["status"], "kept": p["status"]})
        for k in ("status", "facts", "independent", "coord", "mechanic", "reverified", "price_or_reward"):
            if k in p:
                x[k] = p[k]
    return kept


LAST_KEPT = []


def build(root=ROOT, save=True):
    from . import sources
    pairs = sources.lineage()
    pins = pin_records(root, pairs)
    research = research_records(root, pairs)
    names = {slug(r["name_en"]): k for k, r in pins.items()}
    for rid, r in research.items():  # a researched place that's already a pin is the SAME location (stable pin id)
        dup = pins.get(rid) and rid or names.get(slug(r["name_en"]))
        r["duplicate_of"] = dup
    locs = list(pins.values()) + [r for r in research.values() if not r.get("duplicate_of")]
    prev = {x["id"]: x for x in (_load(root / OUT.relative_to(ROOT), {}) or {}).get("locations", [])}
    LAST_KEPT[:] = keep_when_unreadable(locs, prev, root)
    reg = {"_note": "Generated by python -m studio.locintel build from map pins, research location files, claims "
                    "ledgers and the lineage file. Don't edit; edit the sources and rebuild.",
           "built": today_et().isoformat(), "summary": summary(locs), "locations": locs,
           "duplicates": [{"research": r["id"], "pin": r["duplicate_of"]} for r in research.values() if r.get("duplicate_of")]}
    if save:
        OUT.write_text(json.dumps(reg, indent=1, ensure_ascii=False) + "\n")
    return reg


def summary(locs):
    by = Counter(x["status"] for x in locs)
    reliable = sum(by[s] for s in RELIABLE)
    nxt = next((t for t in TARGETS if t > reliable), TARGETS[-1])
    return {"total": len(locs), "by_status": {s: by.get(s, 0) for s in STATUSES},
            "by_kind": dict(Counter(x["kind"] for x in locs)),
            "reliable": reliable, "approximate": by.get("APPROXIMATE", 0), "next_target": nxt,
            "by_priority": {p: dict(Counter(x["status"] for x in locs if x["priority"] == p)) for p in "ABC"},
            "rule": "reliable = OFFICIAL_CONFIRMED + GAMEPLAY_CONFIRMED + INDEPENDENTLY_CORROBORATED; APPROXIMATE is "
                    "counted apart; leads never count"}


def inventory(reg):
    s = reg["summary"]
    lines = [f"Location registry ({reg['built']}): {s['total']} locations ({s['by_kind']}); reliable {s['reliable']} "
             f"-> next target {s['next_target']}; approximate {s['approximate']} (not counted as reliable)"]
    for st in STATUSES:
        if s["by_status"][st]:
            cats = Counter(x["category"] for x in reg["locations"] if x["status"] == st)
            lines.append(f"  {st:27} {s['by_status'][st]:4}  " + ", ".join(f"{k} {v}" for k, v in cats.most_common()))
    if reg.get("duplicates"):
        lines.append("  researched places already on the map: " + ", ".join(f"{d['research']}={d['pin']}"
                                                                         for d in reg["duplicates"]))
    return "\n".join(lines)


def queue(reg, n=20):
    """Pins that rest on guide names only, priority A first, then those with videos (their Shorts depend on them)."""
    rank = {"A": 0, "B": 1, "C": 2}
    todo = [x for x in reg["locations"] if x["status"] in ("COMMUNITY_REPORTED", "UNVERIFIED", "CONFLICTING", "OUTDATED")]
    todo.sort(key=lambda x: (rank.get(x["priority"], 3), -len(x.get("episodes") or []), x["id"]))
    return todo[:n]


# ---- incremental research (owner Dec 1 #11: "Use incremental updates rather than rerunning the entire competitor audit";
# "Use hashes, timestamps and durable task records"; blocked domains are recorded once, never retried) ----
STATE = ROOT / "content" / "learn" / "locintel-state.json"
CHANGES = ROOT / "content" / "learn" / "locintel-changes.jsonl"
VIDEOS = ROOT / "content" / "research" / "videos-registry.json"
VIDEO_QUERIES = ("GTA 6 where to find", "GTA 6 all locations guide", "GTA 6 secret location", "GTA 6 ubicación",
                 "GTA 6 dónde encontrar", "GTA 6 collectibles locations", "GTA 6 garage tattoo barber location")


def _blocked_hosts():
    acc = (_load(ROOT / "content" / "learn" / "research-access.json", {}) or {}).get("hosts", {})
    return {h.removeprefix("www.") for h, v in acc.items() if v.get("status") != "readable"}


def recheck_sources(reg, limit=15, age_days=3, today=None):
    """Re-fetch (politely, max `limit` pages) the pages behind locations that aren't settled (approximate,
    conflicting, community-reported), oldest stamp first; a changed page (new sha) gets its quotes re-checked and a
    line in locintel-changes.jsonl. Blocked hosts are skipped (recorded once in research-access.json)."""
    from . import sourcecheck, sources
    today = today or today_et()
    blocked = _blocked_hosts()
    todo = {}
    for x in reg["locations"]:
        if x["kind"] != "candidate" or x["status"] in RELIABLE:
            continue
        r = _load(ROOT / x["file"], {}) or {}
        for f in r.get("facts") or []:
            for e in f.get("evidence") or []:
                stamp = (e.get("quote_verified") or {}).get("at") or "0000-00-00"
                if sources.host(e.get("url", "")) in blocked:
                    continue
                if stamp <= (today - dt.timedelta(days=age_days)).isoformat():
                    todo.setdefault(e["url"], (stamp, (e.get("quote_verified") or {}).get("sha"), x["id"]))
    out = []
    for url, (stamp, sha, lid) in sorted(todo.items(), key=lambda kv: kv[1][0])[:limit]:
        rec = sourcecheck.fetch(url, refresh=True)
        changed = bool(sha) and rec.get("sha") not in (None, sha)
        out.append({"url": url, "location": lid, "status": rec.get("status"), "changed": changed,
                    "old": sha, "new": rec.get("sha"), "at": today.isoformat()})
        if changed or rec.get("status") != "readable":
            with CHANGES.open("a") as fh:
                fh.write(json.dumps(out[-1], ensure_ascii=False) + "\n")
    return out


def discover_videos(n_queries=1, today=None, call=None):
    """One YouTube search a day (100 units) for gameplay guide videos published since the last run, rotating
    queries; metadata only (a title or description is never visual proof; footage is never downloaded)."""
    if call is None:
        from .learn import call
    today = today or today_et()
    st = _load(STATE, {}) or {}
    since = st.get("videos_since") or "2026-11-19T00:00:00Z"
    reg = _load(VIDEOS, None) or {"_note": "Research leads only: API metadata (title, channel, chapters). Not visual "
                                           "proof; never download or reuse creators' footage. Built by python -m "
                                           "studio.locintel daily; seeded from content/research/2026-12-01/videos/.",
                                  "videos": {}}
    i = st.get("query_i", 0)
    added = []
    for k in range(n_queries):
        q = VIDEO_QUERIES[(i + k) % len(VIDEO_QUERIES)]
        res = call("search", part="snippet", q=q, type="video", publishedAfter=since, maxResults=25, order="date")
        for it in res.get("items") or []:
            vid = (it.get("id") or {}).get("videoId")
            if not vid or vid in reg["videos"]:
                continue
            sn = it.get("snippet") or {}
            reg["videos"][vid] = {"url": f"https://www.youtube.com/watch?v={vid}", "channel": sn.get("channelTitle"),
                                  "published": sn.get("publishedAt"), "title": sn.get("title"), "query": q,
                                  "found": today.isoformat(), "visual_evidence": "not inspected (API metadata only)",
                                  "reuse": "research only: no download, no reuse of footage"}
            added.append(vid)
    st.update(videos_since=dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
              query_i=(i + n_queries) % len(VIDEO_QUERIES), last_daily=today.isoformat())
    VIDEOS.parent.mkdir(parents=True, exist_ok=True)
    VIDEOS.write_text(json.dumps(reg, indent=1, ensure_ascii=False) + "\n")
    STATE.write_text(json.dumps(st, indent=1) + "\n")
    return added


def seed_videos(path):
    """Import a helper's videos.json (one-off) into the rolling registry without duplicates."""
    reg = _load(VIDEOS, None) or {"_note": "", "videos": {}}
    src = _load(path, {}) or {}
    n = 0
    for v in src.get("videos") or []:
        if v.get("video_id") and v["video_id"] not in reg["videos"]:
            reg["videos"][v["video_id"]] = {k: v.get(k) for k in ("url", "channel", "published", "title", "language",
                                                                  "licence", "timestamps", "targets_matched", "firsthand",
                                                                  "visual_evidence", "post_release", "value", "reuse")}
            reg["videos"][v["video_id"]]["found"] = (src.get("checked") or "")
            n += 1
    VIDEOS.parent.mkdir(parents=True, exist_ok=True)
    VIDEOS.write_text(json.dumps(reg, indent=1, ensure_ascii=False) + "\n")
    return n


def weekly(reg, today=None):
    """Coverage + staleness audit (owner #11 weekly): by priority, stale records (> 30 days), the verify queue."""
    today = today or today_et()
    s = reg["summary"]
    stale = [x for x in reg["locations"] if x["status"] in RELIABLE and x.get("last_verified")
             and x["last_verified"] < (today - dt.timedelta(days=30)).isoformat()]
    lines = [f"# Location intelligence weekly ({today.isoformat()})", "", inventory(reg), "",
             "## Coverage by priority (owner: A shops/services, B collectibles/activities, C transport/landmarks)"]
    for p in "ABC":
        lines.append(f"- {p}: " + ", ".join(f"{k} {v}" for k, v in sorted(s["by_priority"].get(p, {}).items())))
    lines += ["", f"## Stale (reliable, last verified > 30 days): {len(stale)}"] + [f"- {x['id']} ({x['last_verified']})"
                                                                                    for x in stale[:30]]
    lines += ["", "## Verify next"] + [f"- {x['priority']} {x['status']} {x['id']}" for x in queue(reg)]
    lines += ["", "Also weekly (existing jobs): python -m studio.search_demand (Sunday), python -m studio.webstats / "
              "studio.funnel (traffic, conversions), competitor features: only pages we can read (GTABase, IGN); "
              "blocked hosts are not re-tested."]
    out = ROOT / "content" / "learn" / "locintel-weekly.md"
    out.write_text("\n".join(lines) + "\n")
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(prog="python -m studio.locintel")
    ap.add_argument("cmd", choices=["build", "inventory", "queue", "show", "verify", "daily", "weekly", "seed-videos"])
    ap.add_argument("id", nargs="*")
    ap.add_argument("--apply", action="store_true")
    a = ap.parse_args(argv)
    if a.cmd == "verify":
        paths = [Path(x) for x in a.id] or sorted((ROOT / "content" / "research").glob("*/locations/*.json"))
        rows = verify(paths, apply=a.apply)
        for f, u, ok in rows:
            if not ok:
                print(f"NOT FOUND {Path(f).name} {u}")
        print(f"{sum(ok for *_, ok in rows)}/{len(rows)} quotes found" + (" (stamped)" if a.apply else ""))
        return
    if a.cmd == "seed-videos":
        print(f"{seed_videos(Path(a.id[0]))} videos added to {VIDEOS.relative_to(ROOT)}")
        return
    if a.cmd == "daily":
        reg = build()
        rows = recheck_sources(reg)
        new = discover_videos()
        if LAST_KEPT:
            print(f"kept {len(LAST_KEPT)} previous statuses (a source is unreadable in this environment): "
                  + ", ".join(k["id"] for k in LAST_KEPT[:10]))
        print(f"daily: re-checked {len(rows)} pages ({sum(r['changed'] for r in rows)} changed, "
              f"{sum(r['status'] != 'readable' for r in rows)} unreadable); {len(new)} new video leads; "
              f"reliable {reg['summary']['reliable']} -> next target {reg['summary']['next_target']}")
        return
    if a.cmd == "weekly":
        print(f"wrote {weekly(build()).relative_to(ROOT)}")
        return
    a.id = a.id[0] if a.id else None
    if a.cmd == "build":
        print(inventory(build()))
        print(f"wrote {OUT.relative_to(ROOT)}")
        return
    reg = _load(OUT, None) or build(save=False)
    if a.cmd == "inventory":
        print(inventory(reg))
    elif a.cmd == "queue":
        for x in queue(reg):
            print(f"{x['priority']} {x['status']:20} {x['id']:40} {x['name_en']} ({x['district']})")
    else:
        hit = next((x for x in reg["locations"] if x["id"] == a.id), None)
        print(json.dumps(hit, indent=1, ensure_ascii=False) if hit else f"no location {a.id!r}")


if __name__ == "__main__":
    main()
