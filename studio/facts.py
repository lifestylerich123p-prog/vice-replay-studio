"""Central fact registry + dependency impact (owner Dec 1, Autopilot #2: "Investigate whether our existing fact registry
can be expanded rather than creating a parallel database ... When a fact changes, automatically identify every
affected asset").

Like studio/knowledge.py, nothing is stored twice: the registry is REBUILT from the records that already exist, so it
can't drift from them, and one new append-only file keeps the correction history:
  - episode claims ledgers (episodes/*.json "claims": wording, evidence URLs + type + direct/search-summary, dates,
    confidence; verdict/class from studio.sources),
  - map pins (site/map-pins.json: EN/ES text, 2+ guide names, coordinates on Rockstar's map via studio.mappins),
  - cut claims (content/learn/cut-claims.json: rejected / unsupported wording, why, evidence, date),
  - corrections already made on public videos (content/learn/our-comments.json),
  - content/learn/corrections-log.jsonl (NEW, append-only: every correction with the assets it touched).

Every record has an id: "claim:<slug>#<n>", "pin:<pin id>", "cut:<phrase slug>".

    python -m studio.facts build                 # writes content/learn/facts-index.json, prints counts
    python -m studio.facts show <id>             # one record with its dependent assets
    python -m studio.facts impact "<phrase>"     # every asset that says it, classified, with the action for each
    python -m studio.facts audit                 # impact of every cut claim; exit 1 if an unpublished/scheduled
                                                 # asset still carries one
    python -m studio.facts log --fact <id> --from "..." --to "..." --why "..." --evidence "..." [--asset ...]

Asset classes (owner Dec 1):
  UNPUBLISHED  editable: fix the episode text, re-render (studio.ship re-renders only the changed items/languages)
  SCHEDULED    uploaded, private, publish time ahead: fix + re-render, hold its gate item, replace before the slot
  PUBLIC_CLARIFY     public; the claim is a detail: dated description line + our comment (studio.comments correct).
                     A description/comment correction does NOT change the video itself; say so in the record.
  PUBLIC_MISLEADING  public; the claim is in the title or the opening line (the video's point): CONTINUITY
                     "corrections-not-deletions" + the flop rule: correction first, then the main chat sets it private
                     if the false part is the instructions themselves; never delete, never re-upload the same video.
  PUBLIC_CORRECTED   public, a correction is already recorded for it
  PRIVATE      uploaded but kept private/retired (uploads registry "hidden"/"retired"): not viewer-facing
  WEBSITE      a page or map pin: fix the source JSON, rebuild, studio.release site
  HISTORICAL   notes, research files, archived or paused items (not shown to viewers)
"""
import argparse
import datetime as dt
import functools
import hashlib
import json
import re
import sys
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parent.parent
SITE = ROOT.parent / "vicereplay-site"
LEARN = ROOT / "content" / "learn"
INDEX = LEARN / "facts-index.json"
LOG = LEARN / "corrections-log.jsonl"
ET = ZoneInfo("America/New_York")  # Dec 22 (audit OPS-8): was a fixed UTC-5, an hour wrong from Mar 8, 2027 (EDT)


def _load(p, default):
    try:
        return json.loads(Path(p).read_text())
    except (OSError, ValueError):
        return default


def slugify(t):
    return re.sub(r"[^a-z0-9]+", "-", t.lower()).strip("-")[:60]


# --- records --------------------------------------------------------------------------------------------------------
def claim_records(root=ROOT):
    from . import sources
    out = []
    for f in sorted((root / "episodes").glob("*.json")):
        ep = _load(f, {})
        for n, c in enumerate(ep.get("claims") or []):
            try:
                status = sources.verdict(c)[0] if isinstance(sources.verdict(c), tuple) else sources.verdict(c)
            except Exception:  # noqa: BLE001 - a malformed ledger row is reported by studio.sources itself
                status = "unknown"
            ev = c.get("evidence") or []
            out.append({
                "id": f"claim:{f.stem}#{n}", "kind": "claim", "en": c.get("claim"), "es": c.get("claim_es"),
                "keywords": c.get("keywords") or [], "material": bool(c.get("material")),
                "status": status, "confidence": c.get("confidence"), "wording": c.get("wording"),
                "sources": [{"url": e.get("url"), "type": e.get("type"), "checked": e.get("checked"),
                             "scope": e.get("supports"), "date": e.get("published")} for e in ev],
                "verified": max([e.get("read") or e.get("published") or "" for e in ev] or [""]) or None,
                "game_version": c.get("version") or ep.get("game_version"),
                "owner": f"episodes/{f.name}",
            })
    return out


def pin_records(root=ROOT):
    from . import mappins
    data = _load(root / "site" / "map-pins.json", {})
    pins = data.get("pins", data) if isinstance(data, dict) else data
    out = []
    for p in pins:
        try:
            x, y = mappins.where(p.get("at"))
            coords = {"at": p.get("at"), "x": round(x + p.get("dx", 0), 4), "y": round(y + p.get("dy", 0), 4),
                      "basis": "printed label on Rockstar's official map (studio.mappins)"}
        except KeyError:
            coords = {"at": p.get("at"), "basis": "not a printed label"}
        out.append({"id": f"pin:{p['id']}", "kind": "pin", "en": (p.get("en") or {}).get("d"),
                    "es": (p.get("es") or {}).get("d"), "title": (p.get("en") or {}).get("t"),
                    "status": "reported" if len(p.get("src") or []) >= 2 else "official-label",
                    "sources": [{"name": s} for s in p.get("src") or []], "coords": coords,
                    "videos": p.get("videos") or [], "owner": "site/map-pins.json"})
    return out


def cut_records(root=ROOT):
    out = []
    for c in _load(root / "content" / "learn" / "cut-claims.json", {}).get("claims", []):
        if not c.get("phrase"):
            continue
        out.append({"id": f"cut:{slugify(c['phrase'])}", "kind": "cut", "phrase": c["phrase"],
                     "status": c.get("status") or "rejected", "claim": c.get("claim"), "why": c.get("why"),
                     "evidence": c.get("evidence"), "verified": c.get("checked"), "first_seen_in": c.get("from"),
                     "owner": "content/learn/cut-claims.json"})
    return out


def corrections(root=ROOT):
    led = _load(root / "content" / "learn" / "our-comments.json", {})
    rows = [dict(r, where="comment") for r in led.get("corrections", [])]
    rows += [dict(r, where="description") for r in led.get("description_corrections", [])]
    if LOG.exists() and root == ROOT:
        rows += [json.loads(ln) for ln in LOG.read_text().splitlines() if ln.strip()]
    return rows


# --- assets ---------------------------------------------------------------------------------------------------------
def _uploads(root=ROOT):
    """(slug, item, lang) -> video id."""
    out = {}
    for lang, name in (("en", "uploads.json"), ("es", "uploads-es.json")):
        for vid, r in _load(root / "content" / "learn" / name, {}).items():
            key = (r.get("slug"), r.get("item"), lang)
            if key not in out or not (r.get("hidden") or r.get("retired")):  # a visible copy wins over a hidden one
                out[key] = vid
    return out


def _hidden(root=ROOT):
    """Video ids kept private/retired (flop rule, owner decisions): not viewer-facing."""
    return {vid for name in ("uploads.json", "uploads-es.json")
            for vid, r in _load(root / "content" / "learn" / name, {}).items() if r.get("hidden") or r.get("retired")}


def _bookings(root=ROOT):
    q = _load(root / "content" / "learn" / "approved_queue.json", {})
    out = {}
    for it in q.get("items", []):
        for lang in ("en", "es"):
            if it.get(lang):
                out[(it.get("slug"), it.get("item", "short"), lang)] = it[lang]
    paused = {it.get("slug") for it in q.get("paused", []) if isinstance(it, dict)}
    return out, paused


def _approval(root, slug, item, lang):
    plat = "youtube-es" if lang == "es" else "youtube-en"
    return _load(root / "content" / "learn" / "approvals.json", {}).get(f"{plat}:{slug}:{item}", {})


def episode_status(slug, item, lang, root=ROOT, now=None, up=None, book=None, paused=None):
    now = now or dt.datetime.now(ET)
    up = _uploads(root) if up is None else up
    if book is None:
        book, paused = _bookings(root)
    vid = up.get((slug, item, lang))
    if vid:
        rec = _approval(root, slug, item, lang)
        pub = rec.get("publish")
        when = None
        if pub:
            try:
                when = dt.datetime.strptime(" ".join(pub), "%Y-%m-%d %I:%M %p").replace(tzinfo=ET)
            except ValueError:
                when = None
        if rec.get("state") == "SCHEDULED" and when and when > now:
            return "SCHEDULED", vid
        if vid in _hidden(root):
            return "PRIVATE", vid
        return "PUBLIC", vid
    if slug in (paused or set()):
        return "HISTORICAL", None
    return "UNPUBLISHED", None


def episode_texts(ep):
    """(lang, field, text) for everything a viewer reads or hears, per language."""
    from . import sources
    for where, t in sources.public_text(ep):
        lang = "es" if ("_es" in where or where.startswith("short_es") or where.endswith("es")) else "en"
        yield lang, where, t
    for k, lang in (("pinned_comment", "en"), ("short_pinned_comment", "en"), ("short_pinned_comment_es", "es")):
        if isinstance(ep.get(k), str):
            yield lang, k, ep[k]


_NUM = {"zero": 0, "one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "seven": 7, "eight": 8, "nine": 9,
        "ten": 10, "eleven": 11, "twelve": 12, "thirteen": 13, "fourteen": 14, "fifteen": 15, "sixteen": 16,
        "seventeen": 17, "eighteen": 18, "nineteen": 19, "twenty": 20, "thirty": 30, "forty": 40, "fifty": 50,
        "cero": 0, "uno": 1, "una": 1, "dos": 2, "tres": 3, "cuatro": 4, "cinco": 5, "seis": 6, "siete": 7, "ocho": 8,
        "nueve": 9, "diez": 10, "once": 11, "doce": 12, "trece": 13, "catorce": 14, "quince": 15, "dieciseis": 16,
        "diecisiete": 17, "dieciocho": 18, "diecinueve": 19, "veinte": 20, "treinta": 30, "cuarenta": 40,
        "cincuenta": 50}


def normalize(text):
    """Dec 1 (owner: "a phrase search alone isn't proof that all variations were found"): case, accents, punctuation,
    hyphens and spelled-out numbers (EN + ES) don't hide a claim: 'South-east of Key Lento' = 'southeast of key lento',
    'fourteen to seventeen' = '14 to 17', 'entre catorce y diecisiete' = 'entre 14 y 17'."""
    return _normalized(str(text or ""))


@functools.lru_cache(maxsize=1 << 17)
def _normalized(text):
    """Dec 26: remembered per text. An audit asks for the same few thousand lines once per cut claim (5.3 million calls,
    three of the test suite's nine minutes); the answer depends on the text alone."""
    import unicodedata
    t = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode().lower()
    t = re.sub(r"(?<=[a-z])-(?=[a-z])", "", t)          # south-east -> southeast
    t = re.sub(r"[^a-z0-9]+", " ", t)
    return " ".join(str(_NUM[w]) if w in _NUM else w for w in t.split())


REEL_TEXT_FIELDS = ("caption", "comment")  # viewer-facing text in reels_queue.json items (not timestamps, URLs, notes)


def _match(text, phrase):
    p = normalize(phrase)
    return bool(p) and f" {p} " in f" {normalize(text)} "


def phrases_for(phrase, root=ROOT):
    """The phrase plus the paraphrases/translations recorded on its cut-claims entry ("variants")."""
    out = [phrase]
    for c in _load(root / "content" / "learn" / "cut-claims.json", {}).get("claims", []):
        if normalize(c.get("phrase")) == normalize(phrase):
            out += [v for v in c.get("variants") or [] if v]
    return out


def impact(phrase, root=ROOT, site=SITE, now=None):
    """Every asset carrying `phrase` (or a recorded variant), classified. Returns a list of dicts."""
    variants = phrases_for(phrase, root)
    hits = []
    for v in variants[1:]:
        hits += [dict(h, variant=v) for h in _impact_one(v, root, site, now, phrase)]
    return _impact_one(phrase, root, site, now, phrase) + hits


def _impact_one(phrase, root, site, now, original):
    hits = []
    up = _uploads(root)
    book, paused = _bookings(root)
    cut_from = " ".join(c.get("first_seen_in") or "" for c in cut_records(root)
                        if normalize(c["phrase"]) in (normalize(phrase), normalize(original)))
    fixed = {(r.get("video") or "") for r in corrections(root)
             if _match(json.dumps(r, ensure_ascii=False), phrase) or (r.get("video") and r["video"] in cut_from)}
    for f in sorted((root / "episodes").glob("*.json")):
        ep = _load(f, {})
        found = {}
        for lang, where, t in episode_texts(ep):
            if _match(t, phrase):
                found.setdefault(lang, []).append(where)
        for lang, wheres in found.items():
            item = "main" if any(w.startswith("segments") for w in wheres) and ep.get("segments") else "short"
            cls, vid = episode_status(f.stem, item, lang, root, now, up, book, paused)
            central = any(w in ("title", "short_title", "short_es.title") or re.match(r"(short|segments)\[0\]", w)
                          for w in wheres)
            if cls == "PUBLIC":
                cls = "PUBLIC_CORRECTED" if vid in fixed else ("PUBLIC_MISLEADING" if central else "PUBLIC_CLARIFY")
            hits.append({"asset": f"episodes/{f.name}", "lang": lang, "item": item, "video": vid, "class": cls,
                         "where": wheres, "action": ACTION[cls]})
    data = _load(root / "site" / "map-pins.json", {})
    for p in (data.get("pins", data) if isinstance(data, dict) else data):
        for lang in ("en", "es"):
            if _match(json.dumps(p.get(lang) or {}, ensure_ascii=False), phrase):
                hits.append({"asset": f"site/map-pins.json#{p['id']}", "lang": lang, "class": "WEBSITE",
                             "action": ACTION["WEBSITE"]})
    for g in sorted((root / "site" / "guides").glob("*.json")):
        if _match(g.read_text(errors="ignore"), phrase):
            hits.append({"asset": f"site/guides/{g.name}", "class": "WEBSITE", "action": ACTION["WEBSITE"]})
    if Path(site).exists():
        for h in sorted(Path(site).rglob("*.html")):
            rel = str(h.relative_to(site))
            if not rel.startswith(".git") and _match(h.read_text(errors="ignore"), phrase):
                hits.append({"asset": f"vicereplay.com/{rel.replace('index.html', '')}", "class": "WEBSITE",
                             "action": "built page: rebuild after fixing the source (tools/site_guides.py)"})
    led = _load(root / "content" / "learn" / "our-comments.json", {})
    posted = led.get("posted") or {}
    for vid, r in (posted.items() if isinstance(posted, dict) else []):
        if isinstance(r, dict) and _match(r.get("text", ""), phrase):
            hits.append({"asset": f"comment:{vid}", "video": vid, "class": "PUBLIC_CLARIFY" if vid not in fixed else
                         "PUBLIC_CORRECTED", "action": "edit our comment: python -m studio.comments correct <video>"})
    prov = _load(root / "rights" / "provenance.json", {})
    pins_hit = {h["asset"].split("#", 1)[1] for h in hits if h["asset"].startswith("site/map-pins.json#")}
    for item in (prov.get("files", prov) if isinstance(prov, dict) else prov) or []:
        if isinstance(item, dict) and set(item.get("shows_pins") or []) & pins_hit:
            hits.append({"asset": item["file"], "class": "RECORDING",
                         "action": "re-record from the current site (tools/record_map_demo.js), then re-render the Shorts using it"})
    for f in (root / "content" / "learn" / "reels_queue.json",):
        # Only the text viewers see (caption, first comment). Dec 13: scanning the whole file matched the cut phrase
        # "13-16" inside a posted_at timestamp ("2026-12-13 16:50" normalizes to "... 13 16 ...").
        queue = _load(f, [])
        text = " ".join(str(it.get(k) or "") for it in (queue if isinstance(queue, list) else [])
                        if isinstance(it, dict) for k in REEL_TEXT_FIELDS)
        if _match(text, phrase):
            hits.append({"asset": str(f.relative_to(root)), "class": "UNPUBLISHED", "action": "fix the caption"})
    return hits


ACTION = {
    "UNPUBLISHED": "fix the episode text; python -m studio.ship episodes/<slug>.json re-renders only changed items",
    "SCHEDULED": "fix + re-render now; the gate re-evaluates the new file (approval is bound to the file hash); "
                 "replace the private upload before its slot or hold it",
    "PUBLIC_CLARIFY": "dated description line + python -m studio.comments correct <video> (the video itself is "
                      "unchanged: say so)",
    "PUBLIC_MISLEADING": "correction first; if the false part is the instructions, the main chat sets it private "
                         "(never delete, never re-upload the same video) and books a corrected video through the gate",
    "PUBLIC_CORRECTED": "already corrected (content/learn/our-comments.json); nothing to do",
    "WEBSITE": "fix the source JSON, python tools/site_guides.py, python -m studio.release site",
    "HISTORICAL": "not shown to viewers; leave",
    "RECORDING": "screen recording shows the old text: re-record it",
    "PRIVATE": "private/retired upload: fix before it is ever made public (then it's UNPUBLISHED-like); no action now",
}


def direction_rows(root=ROOT, now=None):
    """Compass errors in viewer-facing episode text (studio.mappins: printed labels on Rockstar's map)."""
    from . import mappins
    up = _uploads(root)
    book, paused = _bookings(root)
    rows = []
    for f in sorted((root / "episodes").glob("*.json")):
        ep = _load(f, {})
        for lang, where, t in episode_texts(ep):
            for prob in mappins.text_direction_problems(t):
                item = "main" if where.startswith("segments") and ep.get("segments") else "short"
                cls, vid = episode_status(f.stem, item, lang, root, now, up, book, paused)
                rows.append({"asset": f"episodes/{f.name}", "lang": lang, "where": where, "class": cls, "video": vid,
                             "phrase": prob, "fact": "direction"})
    return rows


def audit(root=ROOT, site=SITE, now=None):
    rows = [r for r in direction_rows(root, now) if r["class"] in ("UNPUBLISHED", "SCHEDULED")]
    for c in cut_records(root):
        # Dec 1: "unverified" cuts (single-source details) are kept out of future assets only; public videos are
        # corrected for "rejected" (shown false) claims, not for details that may well be true
        bad = ("UNPUBLISHED", "SCHEDULED") if c.get("status") == "unverified" else \
            ("UNPUBLISHED", "SCHEDULED", "PUBLIC_CLARIFY", "PUBLIC_MISLEADING")
        for h in impact(c["phrase"], root, site, now):
            if h["class"] in bad:
                rows.append(dict(h, fact=c["id"], phrase=c["phrase"]))
    return rows


def build(root=ROOT):
    recs = claim_records(root) + pin_records(root) + cut_records(root)
    for r in recs:
        r["corrections"] = [c for c in corrections(root)
                            if r.get("phrase") and r["phrase"].lower() in json.dumps(c).lower()]
        if r["kind"] == "pin":
            r["dependents"] = [f"episodes/{v}.json" for v in r["videos"]] + [
                "vicereplay.com/guides/gta-6-map-leonida-places/", "vicereplay.com/es/guias/mapa-gta-6/"]
        elif r["kind"] == "claim":
            r["dependents"] = [r["owner"]]
    idx = {"built": dt.datetime.now(dt.timezone.utc).isoformat()[:19] + "Z",
           "note": "rebuilt from episode ledgers, map pins and cut claims (studio.facts); do not edit by hand",
           "counts": {k: sum(r["kind"] == k for r in recs) for k in ("claim", "pin", "cut")}, "records": recs}
    return idx


def log(entry):
    entry = dict(entry, at=entry.get("at") or dt.datetime.now(dt.timezone.utc).isoformat()[:19] + "Z")
    with LOG.open("a") as fh:
        fh.write(json.dumps(entry, ensure_ascii=False) + "\n")
    return entry


def main(argv=None):
    ap = argparse.ArgumentParser(prog="python -m studio.facts")
    ap.add_argument("cmd", choices=["build", "show", "impact", "audit", "log"])
    ap.add_argument("arg", nargs="?")
    ap.add_argument("--fact")
    ap.add_argument("--from", dest="frm")
    ap.add_argument("--to")
    ap.add_argument("--why")
    ap.add_argument("--evidence")
    ap.add_argument("--asset", action="append", default=[])
    a = ap.parse_args(argv)
    if a.cmd == "build":
        idx = build()
        INDEX.write_text(json.dumps(idx, indent=1, ensure_ascii=False) + "\n")
        print(f"facts-index: {idx['counts']} -> {INDEX.relative_to(ROOT)}")
    elif a.cmd == "show":
        idx = build()
        rec = next((r for r in idx["records"] if r["id"] == a.arg), None)
        print(json.dumps(rec, indent=1, ensure_ascii=False) if rec else f"no record {a.arg!r}")
    elif a.cmd == "impact":
        for h in impact(a.arg):
            print(f"{h['class']:18} {h['asset']} {h.get('lang', '')} {h.get('video') or ''}\n    -> {h['action']}")
    elif a.cmd == "audit":
        rows = audit()
        print(f"cut claims still carried by viewer-facing assets that aren't corrected: {len(rows)}")
        for r in rows:
            print(f"  {r['class']:18} {r['asset']} {r.get('lang', '')} {r.get('video') or ''} :: {r['phrase']!r}")
        return 1 if any(r["class"] in ("UNPUBLISHED", "SCHEDULED") for r in rows) else 0
    elif a.cmd == "log":
        if not (a.fact and a.to and a.why):
            sys.exit("log needs --fact, --to and --why")
        print(json.dumps(log({"fact": a.fact, "from": a.frm, "to": a.to, "why": a.why, "evidence": a.evidence,
                              "assets": a.asset}), ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
