"""Patch watch (owner Nov 28: "automatically monitor GTA 6 patches that could invalidate existing guides or scheduled
videos"). Free and deterministic: Google News RSS headlines about GTA 6 patches / title updates / hotfixes from the
last 7 days (Rockstar's support site isn't reachable from here; headlines are a lead, never the fact itself).

    python -m studio.patchwatch          # prints NEW PATCH lines + the booked Shorts and guides that may be affected

New version numbers (e.g. 1.003.000) are stored in content/learn/patches.json. For each new patch headline, booked
Shorts (next 21 days) and site guides that share topic words with it are listed: the 2:04 AM run re-checks those
facts against the patch notes before the gate (a changed mechanic = cut or hedge the claim; cut claims also go into
content/learn/cut-claims.json). Exit 0 always; "QUIET" when nothing new.

Impl 002.4 (Dec 6): the same feed also watches for a GTA VI Online announcement. A headline that names GTA 6/VI +
online/multiplayer + an announcement word prints an "ONLINE LEAD" line: a lead, never a fact. The launch response
(docs/GTA6-ONLINE-READINESS.md) starts only after Rockstar Newswire or Take-Two is read directly; until then every area in
content/learn/gta6-online-readiness.json stays "unconfirmed".
"""
import datetime as dt
import json
import re
import sys
import urllib.parse
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
STORE = ROOT / "content" / "learn" / "patches.json"
QUERIES = ['"GTA 6" patch notes', '"GTA 6" title update', '"GTA 6" hotfix', '"GTA VI" update patch',
           '"GTA 6 Online" OR "GTA VI Online"']
VERSION = re.compile(r"\b0?1\.\d{2,3}(?:\.\d{2,3})?\b|\btitle update \d+\b", re.I)
GAME = re.compile(r"gta ?(6|vi)\b|grand theft auto (6|vi)\b", re.I)
PATCHY = re.compile(r"patch|title update|hotfix|update \d|\bfix(es|ed)?\b|nerf|buff", re.I)
ONLINE = re.compile(r"\bonline\b|multiplayer|multijugador", re.I)
ANNOUNCE = re.compile(r"announc|reveal|confirm|release date|trailer|launch|newswire|out now|available", re.I)
READINESS = "docs/GTA6-ONLINE-READINESS.md"


def online_lead(title):
    """A possible GTA VI Online announcement: a lead for the main chat to verify at the official source, never a fact."""
    return bool(GAME.search(title) and ONLINE.search(title) and ANNOUNCE.search(title))
STOP = {"gta", "the", "and", "for", "with", "new", "patch", "update", "updates", "notes", "title", "hotfix", "fixes",
        "fixed", "rockstar", "games", "game", "after", "from", "this", "that", "your", "what", "how", "now", "out", "vi",
        "first", "live", "address", "fans", "complaints", "players", "issues", "issue", "bugs", "changes", "latest",
        "here", "every", "more", "list", "full", "today", "week", "release", "version", "console", "consoles", "where",
        "there", "about", "finally", "major", "official", "releases", "patchnotes", "xbox", "series", "ps5", "small", "biggest", "brings", "adds", "removes", "officially"}


def fetch(q):
    """Google News RSS, last 7 days (same feed as studio.radar, longer window)."""
    import email.utils
    import urllib.request
    import xml.etree.ElementTree as ET
    url = "https://news.google.com/rss/search?" + urllib.parse.urlencode(
        {"q": f"{q} when:7d", "hl": "en-US", "gl": "US", "ceid": "US:en"})
    with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"}), timeout=30) as r:
        root = ET.fromstring(r.read())
    out = []
    for it in root.iter("item"):
        title = it.findtext("title") or ""
        out.append({"title": title.rsplit(" - ", 1)[0], "link": it.findtext("link"),
                    "source": it.findtext("source") or (title.rsplit(" - ", 1)[-1] if " - " in title else ""),
                    "when": email.utils.parsedate_to_datetime(it.findtext("pubDate")) if it.findtext("pubDate") else None})
    return out


def topic_words(t):
    return {w for w in re.findall(r"[a-z0-9']+", t.lower()) if len(w) > 4 and w not in STOP}


def booked(days=21, now=None):
    now = now or dt.date.today()
    q = json.loads((ROOT / "content" / "learn" / "approved_queue.json").read_text()).get("items", [])
    out = []
    for it in q:
        for lang in ("en", "es"):
            s = it.get(lang)
            if isinstance(s, list) and now.isoformat() <= s[0] <= (now + dt.timedelta(days=days)).isoformat():
                out.append((s[0], s[1], lang, it["slug"]))
    return sorted(set(out))


def affected(headline, items, guides):
    w = topic_words(headline)
    hits = []
    for date, time, lang, slug in items:
        try:
            ep = json.loads((ROOT / "episodes" / f"{slug}.json").read_text())
        except (OSError, ValueError):
            continue
        text = " ".join([slug.replace("-", " "), ep.get("short_title") or "", json.dumps(ep.get("short") or [])])
        if w & topic_words(text):
            hits.append(f"Short {slug} ({lang} {date} {time})")
    for g in guides:
        if w & topic_words(g.stem.replace("-", " ")):
            hits.append(f"guide {g.stem}")
    return hits


def main(argv=None):
    store = json.loads(STORE.read_text()) if STORE.exists() else {"versions": [], "headlines": []}
    seen_v, seen_h = set(store["versions"]), set(store["headlines"])
    items, guides = booked(), sorted((ROOT / "site" / "guides").glob("*.json"))
    new, leads = [], []
    for q in QUERIES:
        try:
            rows = fetch(q)
        except Exception as e:  # noqa: BLE001 - a failed feed must not stop the nightly run
            print(f"patchwatch: feed '{q}' failed ({type(e).__name__})")
            continue
        for r in rows:
            t = r["title"]
            if t in seen_h or not GAME.search(t):
                continue
            if online_lead(t):
                seen_h.add(t)
                leads.append((t, r.get("source"), r.get("when")))
                continue
            if not PATCHY.search(t):
                continue
            seen_h.add(t)
            vs = {v.lower().lstrip("0") for v in VERSION.findall(t)}
            fresh = vs - seen_v
            seen_v |= vs
            new.append((t, r.get("source"), r.get("link"), sorted(fresh), r.get("when")))
    for t, src, link, fresh, when in new:
        hits = affected(t, items, guides)
        print(f"NEW PATCH HEADLINE{' ' + ', '.join(fresh) if fresh else ''}: {t} ({src}, "
              f"{when.date() if when else 'date ?'})")
        for h in hits[:12]:
            print(f"  re-check: {h}")
    for t, src, when in leads[:5]:
        print(f"ONLINE LEAD (headline only, not a fact): {t} ({src}, {when.date() if when else 'date ?'}) -> report only; "
              f"the main chat reads Rockstar Newswire / Take-Two directly before anything changes ({READINESS})")
    if len(leads) > 5:
        print(f"  ... {len(leads) - 5} more online headlines")
    if not new:
        print("QUIET: no new GTA 6 patch headlines in the last 7 days")
    store["versions"], store["headlines"] = sorted(seen_v), sorted(seen_h)[-300:]
    store["checked"] = dt.datetime.now().isoformat(timespec="minutes")
    STORE.write_text(json.dumps(store, indent=1, ensure_ascii=False))
    # Dec 8: a newer GTA 6 version in the headlines than on our patch-notes pages = the website is behind (lead only:
    # the notes still need 2+ sources before the pages change)
    from .site_stale import patch_version_warnings
    for w in patch_version_warnings(ROOT):
        print(f"SITE BEHIND: {w}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
