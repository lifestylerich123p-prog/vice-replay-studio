"""Ask Vice Replay: quick GTA 6 answers built only from our own verified, published Shorts.

Owner Dec 21 ("build new apps, systems or anything that could help") inside decision companion-app-dec6 priority 6:
"a bilingual assistant grounded only in verified Vice Replay content, free search-based first, no paid AI calls".
No language model runs here or on the page: an answer is a Short we already published, written out as text.

One answer = one Short that YouTube reports PUBLIC on its channel:
- question = the Short's YouTube title (hashtags and emoji removed);
- answer = the narration we published (English `text`, Spanish `text_es`), minus calls to action and questions to the
  viewer;
- sources = the publishers behind its claims ledger; every material claim must still be "confirmed" by
  studio.sources.verdict (2+ independent sources read directly, an official source, or our own gameplay);
- checked = the newest machine-verified quote date in that ledger (else the newest date a source was read).

Left out (never guessed): Shorts without a claims ledger (made before Nov 30), not public on YouTube (the cache
site/answer-videos.json is written by `python -m studio.answers refresh`, a live API read; a video missing from it is
not public), hidden or retired in the upload registry, any line that contains a phrase or one of its variants from
content/learn/cut-claims.json (accents, quotes and tags ignored: studio.sources.cut_hits), any Short with a material
claim that is no longer confirmed, any Short the gate's claim check (studio.sources.evaluate) would block today (it
reads every claim, including ones marked superseded_by), any Short that got a public correction
(content/learn/corrections-log.jsonl names its video id in "assets"; a correction that doesn't touch the narration carries
"answer_ok": "why").

    python -m studio.answers            # counts per language and what was left out, and why
    python -m studio.answers refresh    # live YouTube read of which registered Shorts are public (~1 unit / 50 videos)
    python -m studio.answers --json     # the entries the site builder uses
"""
import argparse
import datetime as dt
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CACHE = ROOT / "site" / "answer-videos.json"
REGISTRY = {"en": ROOT / "content" / "learn" / "uploads.json", "es": ROOT / "content" / "learn" / "uploads-es.json"}
PIN_VIDEOS = ROOT / "site" / "pin-videos.json"
MAP_URL = {"en": "/guides/gta-6-map-leonida-places/", "es": "/es/guias/mapa-gta-6/"}

# Lines that talk to the viewer instead of answering: dropped from the written answer.
CTA = {"en": re.compile(r"\b(comment|follow|subscribe|reply|tell me|let me know|drop a|like (this|the video)|"
                        r"save this|share this|watch (till|to) the end|part \d|comments?)\b", re.I),
       "es": re.compile(r"\b(comenta|coment[aá]lo|s[ií]gue(me|nos)?|suscr[ií]bete|resp[oó]nde(me)?|dime|d[eé]jame|"
                        r"cu[eé]ntame|cu[eé]ntanos|d[ií]nos|escribe|comentarios?|gu[aá]rdalo|comp[aá]rtelo|parte \d)\b", re.I)}
NOT_AN_ANSWER = re.compile(r"\b(quiz|adivina|name these|nombra)\b", re.I)  # games for the viewer, not answers
SPOKEN = ((re.compile(r"\bGTA (six|seis|VI)\b", re.I), "GTA 6"),)
TOPICS = (  # (id, EN label, ES label, pattern on the question) in display order; the first match wins
    ("where", "Where to find it", "Dónde encontrarlo", re.compile(r"\b(where|location|find|dónde|donde|ubicación|encontrar)\b", re.I)),
    ("console", "Console and setup", "Consola y ajustes", re.compile(r"\b(ps5|ps4|xbox|playstation|ssd|usb|storage|almacenamiento|portal|"
                                                                      r"clip|screenshot|captura|gift|regal\w*)\b", re.I)),
    ("how", "How to do it", "Cómo hacerlo", re.compile(r"\b(how|can you|can't|cómo|como|se puede|puedes|no puedes)\b", re.I)),
    ("know", "Good to know", "Bueno saberlo", re.compile(r".")),
)
EMOJI = re.compile("[\U0001F000-\U0001FAFF\u2600-\u27BF\uFE0F\u200D]")


def _load(p, default):
    try:
        return json.loads(Path(p).read_text())
    except (OSError, ValueError):
        return default


def clean_title(t):
    t = re.sub(r"#\w+", "", t or "")
    t = EMOJI.sub("", t)
    return re.sub(r"\s{2,}", " ", t).strip(" -–—:|")


def spoken_to_text(line):
    for rx, rep in SPOKEN:
        line = rx.sub(rep, line)
    return line.strip()


def answer_lines(ep, lang):
    """The narration we published in that language, without calls to action or questions to the viewer."""
    field = "text_es" if lang == "es" else "text"
    out = []
    for seg in ep.get("short") or []:
        if seg.get("written") is False:   # a line that only works spoken (a loop or filler): not in the written answer
            continue
        line = (seg.get(field) or "").strip()
        if not line or line.endswith("?") or CTA[lang].search(line):
            continue
        line = spoken_to_text(line)
        if line not in out:
            out.append(line)
    while out and out[-1].endswith(":"):  # "So here's the short version:" introduced a chart card the text can't show
        out.pop()
    return out


def topic(question):
    for tid, _, _, rx in TOPICS:
        if rx.search(question):
            return tid
    return "know"


def ledger(ep):
    """(ok, why, sources, checked) for an episode's claims ledger."""
    from . import sources as S
    claims = [c for c in ep.get("claims") or [] if not c.get("superseded_by")]
    if not claims:
        return False, "no claims ledger", [], None
    srcs, checked = [], None
    for c in claims:
        status = S.verdict(c)[0]
        if c.get("material", True) and status != "confirmed":
            return False, f"claim not confirmed ({status}): {c.get('claim', '')[:70]}", [], None
        if status != "confirmed":
            continue
        for e in c.get("evidence") or []:
            at = (e.get("quote_verified") or {}).get("at") or e.get("accessed")
            if at and (checked is None or at > checked):
                checked = at
            if e.get("url") and e.get("support", "explicit") == "explicit" and e.get("type") != "first-party":
                srcs.append(e)
    seen, out = set(), []
    for e in srcs:  # one link per site, the order the ledger lists them
        h = S.host(e["url"])
        if h in seen:
            continue
        seen.add(h)
        name = re.split(r"\s+[(\-–—]", (e.get("publisher") or "").strip())[0] or h  # "Game8 (Game8 Inc.)" -> "Game8"
        out.append({"name": name, "url": e["url"]})
    if not out:
        return False, "no explicit source to show", [], None
    gate = S.evaluate(ep)["blockers"]  # never looser than the publishing gate (it also reads superseded claims)
    if gate:
        return False, f"claim not confirmed (gate): {gate[0][:90]}", [], None
    if not checked:
        return False, "no check date in the ledger", [], None
    return True, "", out[:5], checked


def _pin_by_video():
    out = {}
    for pin, langs in (_load(PIN_VIDEOS, {}).get("pins") or {}).items():
        for lang, v in langs.items():
            if v.get("id") and not v.get("long"):
                out.setdefault((lang, v["id"]), pin)
    return out


def corrected(root=None):
    """{video id: fact} for Shorts whose narration was corrected after publishing (Dec 24: the Thrax answer kept saying
    'in Chapter 3' after the video's own correction). The video can't change, so its words are no longer an answer."""
    p = Path(root or ROOT) / "content" / "learn" / "corrections-log.jsonl"
    out = {}
    for line in p.read_text().splitlines() if p.exists() else []:
        c = json.loads(line) if line.strip() else {}
        if c.get("answer_ok"):
            continue
        for asset in c.get("assets") or []:
            for vid in re.findall(r"(?<![\w-])[\w-]{11}(?![\w-])", str(asset), re.A):
                out.setdefault(vid, c.get("fact", ""))
    return out


def build(root=None, public=None, registry=None, cut=None):
    """(entries, skipped). entries: newest first per language. public: {lang: set(video ids)}; default the cache."""
    from . import sources as S
    root = Path(root) if root else ROOT
    if public is None:
        cache = _load(CACHE, {})
        public = {lang: set(cache.get(lang) or []) for lang in ("en", "es")}
    registry = registry if registry is not None else {lang: _load(p, {}) for lang, p in REGISTRY.items()}
    # Dec 22 (audit WEB-5): every phrase AND variant, matched the gate's way (studio.sources.cut_hits: both sides
    # normalized, so 'Benny Moré' is found in accent-stripped text); an explicit `cut` list replaces the registry
    entries_cut = [] if cut is not None else S.cut_entries()
    cut = list(cut) if cut is not None else S.cut_phrases()
    pins, fixed = _pin_by_video(), corrected(root)
    entries, skipped, taken = [], [], set()
    for lang in ("en", "es"):
        rows = sorted(registry.get(lang, {}).items(), key=lambda kv: kv[1].get("uploaded") or "", reverse=True)
        for vid, rec in rows:
            if rec.get("item") != "short":
                continue
            slug = rec.get("slug")
            why = ("hidden" if rec.get("hidden") else "retired" if rec.get("retired") else
                   "not public on YouTube" if vid not in public.get(lang, set()) else
                   f"corrected after publishing: {fixed[vid]}" if vid in fixed else
                   "already answered by a newer upload" if (lang, slug) in taken else "")
            if why:
                skipped.append((lang, slug, vid, why))
                continue
            ep = _load(root / "episodes" / f"{slug}.json", None)
            if not ep:
                skipped.append((lang, slug, vid, "episode file missing"))
                continue
            if ep.get("lane"):  # the page answers GTA 6 questions
                skipped.append((lang, slug, vid, "not about GTA 6"))
                continue
            ok, why, srcs, checked = ledger(ep)
            if not ok:
                skipped.append((lang, slug, vid, why))
                continue
            lines = answer_lines(ep, lang)
            q = clean_title(rec.get("title"))
            if NOT_AN_ANSWER.search(q):
                skipped.append((lang, slug, vid, "a quiz, not an answer"))
                continue
            hits = S.cut_hits(" ".join([q] + lines), cut, entries_cut)
            hit = hits[0] if hits else None
            if hit:
                skipped.append((lang, slug, vid, f"contains cut claim '{hit}'"))
                continue
            if len(lines) < 2 or not q:
                skipped.append((lang, slug, vid, "too little narration to answer"))
                continue
            taken.add((lang, slug))
            pin = pins.get((lang, vid))
            entries.append({"lang": lang, "slug": slug, "video": vid, "q": q, "lines": lines, "topic": topic(q),
                            "sources": srcs, "checked": checked, "uploaded": (rec.get("uploaded") or "")[:10],
                            "map": (MAP_URL[lang] + "#" + pin) if pin else None})
    return entries, skipped


def problems(entries):
    """Rules the page must never break (tests + the site build call this)."""
    out = []
    for e in entries:
        tag = f"{e['lang']}:{e['slug']}"
        if len(e["sources"]) < 1 or not e["checked"]:
            out.append(f"{tag}: no sources or no check date")
        if any(re.search(r"amazon\.|amzn\.|razer\.", s["url"]) for s in e["sources"]):
            out.append(f"{tag}: a shop link among the sources")
        if re.search(r"\bGTA (six|seis)\b", " ".join(e["lines"]), re.I):
            out.append(f"{tag}: spoken 'GTA six/seis' left in the text")
        if not re.fullmatch(r"[A-Za-z0-9_-]{11}", e["video"] or ""):
            out.append(f"{tag}: bad video id")
    return out


def refresh():
    """Live YouTube read: which registered Shorts are public right now (studio.related.public_ids, 1 unit / 50 ids)."""
    from .related import public_ids
    out = {"about": "written by `python -m studio.answers refresh` (live YouTube read): registered Shorts that are PUBLIC; "
                    "the answers page shows nothing else", "checked": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")}
    for lang, p in REGISTRY.items():
        ids = [vid for vid, r in _load(p, {}).items() if r.get("item") == "short" and not r.get("hidden") and not r.get("retired")]
        out[lang] = sorted(public_ids(lang, ids))
    CACHE.write_text(json.dumps(out, indent=1) + "\n")
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("cmd", nargs="?", default="show", choices=["show", "refresh"])
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args(argv)
    if a.cmd == "refresh":
        out = refresh()
        print(f"public Shorts: EN {len(out['en'])}, ES {len(out['es'])} (written to {CACHE.relative_to(ROOT)})")
        return 0
    entries, skipped = build()
    if a.json:
        print(json.dumps(entries, ensure_ascii=False, indent=1))
        return 0
    for lang in ("en", "es"):
        n = [e for e in entries if e["lang"] == lang]
        print(f"{lang.upper()}: {len(n)} answers")
    why = {}
    for lang, slug, vid, w in skipped:
        why.setdefault(re.sub(r"\(.*|:.*|'.*", "", w).strip(), []).append(f"{lang}:{slug}")
    for w, items in sorted(why.items(), key=lambda kv: -len(kv[1])):
        print(f"  left out, {w}: {len(items)}")
    probs = problems(entries)
    for p in probs:
        print("PROBLEM", p)
    return 1 if probs else 0


if __name__ == "__main__":
    sys.exit(main())
