"""Booked backlog by kind (owner Nov 29: "Classify future content by time-sensitive, evergreen, search-driven,
experimental, connected tutorial, gameplay verification required").

    python -m studio.backlog         # writes content/learn/backlog-classes.md and prints the counts + freshness risks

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


def run(today=None):
    today = today or dt.date.today()
    q = _load(LEARN / "approved_queue.json", {"items": []})["items"]
    terms = _load(LEARN / "search-terms.json", {}).get("terms") or []
    search_phrases = [t.get("insightTrafficSourceDetail", "") for t in terms if (t.get("views") or 0) >= 20]
    bl = _load(LEARN / "topic-backlog.json", {})
    rec_src = bl.get("topics", bl) if isinstance(bl, dict) else {}
    recurring = [k for k, v in (rec_src.items() if isinstance(rec_src, dict) else []) if isinstance(v, dict) and v.get("recurring")]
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
    counts = {}
    for r in rows:
        for t in r["tags"]:
            counts[t] = counts.get(t, 0) + 1
    lines = [f"# Booked backlog by kind ({today}; `python -m studio.backlog`, read-only)", "",
             f"{len(rows)} booked Shorts not yet past their slots. " + ", ".join(f"{k}: {v}" for k, v in sorted(counts.items())), "",
             "| First slot | Short | EN | ES | Kinds | Evidence | Risk |", "|---|---|---|---|---|---|---|"]
    for r in rows:
        lines.append(f"| {r['first']} | {r['slug']} | {' '.join(r['en'] or ['-'])} | {' '.join(r['es'] or ['-'])} | "
                     f"{', '.join(r['tags'])} | {'; '.join(f'{k}: {v}' for k, v in r['why'].items())} | {r['risk']} |")
    (LEARN / "backlog-classes.md").write_text("\n".join(lines) + "\n")
    return rows, counts


def main():
    rows, counts = run()
    print(f"{len(rows)} booked Shorts: " + ", ".join(f"{k} {v}" for k, v in sorted(counts.items())))
    for r in rows:
        if r["risk"]:
            print(f"  ! {r['slug']} ({r['first']}): {r['risk']}")
    print("-> content/learn/backlog-classes.md")


if __name__ == "__main__":
    main()
