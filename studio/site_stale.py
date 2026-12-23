"""Stale-wording check for vicereplay.com (Nov 24, 2026).

The site was written before GTA 6 came out (Nov 19, 2026); pages that still say "comes out on November 19" make the
whole site look abandoned. `scan(site_dir)` lists built pages that still use pre-launch wording. Pages that carry a
dated update note (class "note update", added by tools/site_guides.py NOTICES) are skipped: their old text is kept on
purpose as a record and the note on top says what changed.

    python -m studio.site_stale            # scan ../vicereplay-site
"""
import datetime as dt
import html
import json
import os
import re
import sys
from pathlib import Path

STALE = re.compile(
    r"comes out on|launches on November 19|will (?:be )?(?:released|launch|come out) on November|"
    r"updated every day of launch week|everything you need for launch week|what you need for launch week|"
    r"before launch makes|sale el (?:jueves )?19 de noviembre|saldr[áa] el|"
    r"actualizado cada d[ií]a de la semana de lanzamiento|todo lo de la semana de lanzamiento", re.I)


def _text(path):
    t = re.sub(r"<script.*?</script>|<style.*?</style>", "", path.read_text(errors="ignore"), flags=re.S)
    return t, re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", t)))


def scan(site_dir):
    """[(page, phrase in context), ...] for pages with pre-launch wording and no dated update note."""
    site = Path(site_dir)
    out = []
    for f in sorted(site.rglob("index.html")):
        raw, txt = _text(f)
        if 'class="note update"' in raw:
            continue
        for m in STALE.finditer(txt):
            out.append((str(f.relative_to(site).parent) + "/", txt[max(0, m.start() - 40):m.end() + 40].strip()))
    return out


def _month_day(text, today):
    """'Nov 24' / 'Nov 24, 6 AM ET' -> date in today's year (last year if that would be in the future)."""
    m = re.match(r"([A-Z][a-z]{2})[a-z]*\.? (\d{1,2})", text.strip())
    if not m:
        return None
    d = dt.datetime.strptime(f"{m.group(1)} {m.group(2)} {today.year}", "%b %d %Y").date()
    return d.replace(year=d.year - 1) if d > today else d


# Dec 8: update 1.003.001 came out and the site still said "latest is 1.003" in six places. The patch-notes guides'
# titles are the site's record of the latest update; every "latest" line must agree with them, and a newer GTA 6
# version in the headlines studio.patchwatch saw (content/learn/patches.json) means the pages are behind.
PATCH_GUIDES = ("gta-6-patch-notes.json", "gta-6-notas-del-parche.json")
_VER = r"1\.\d{3}(?:\.\d{3})?"
HEADLINE_VER = re.compile(rf"(?:update|patch|parche|actualizaci[oó]n)\s*v?({_VER})\b", re.I)
GTA6 = re.compile(r"gta ?(6|vi)\b|grand theft auto (6|vi)\b", re.I)
LATEST_LINE = re.compile(rf"(?:latest is|latest update is|latest update,|último es el|La actualización) ({_VER})\b")


def _vkey(v):
    """'1.003' == '1.003.000' < '1.003.001'"""
    parts = [int(x) for x in v.split(".")]
    return tuple(parts + [0] * (3 - len(parts)))


def patch_version_warnings(root):
    root = Path(root)
    guide_v = {}
    for name in PATCH_GUIDES:
        f = root / "site" / "guides" / name
        if f.exists():
            vs = re.findall(_VER, json.loads(f.read_text()).get("title", ""))
            if vs:
                guide_v[name] = max(vs, key=_vkey)
    if not guide_v:
        return []
    out = []
    if len({_vkey(v) for v in guide_v.values()}) > 1:
        out.append("patch-notes guides disagree on the latest update: " + ", ".join(f"{k} says {v}" for k, v in guide_v.items()))
    site_v = max(guide_v.values(), key=_vkey)
    src = root / "tools" / "site_guides.py"
    if src.exists():
        for v in sorted({v for v in LATEST_LINE.findall(src.read_text()) if _vkey(v) != _vkey(site_v)}):
            out.append(f"tools/site_guides.py still calls {v} the latest update; the patch-notes guide says {site_v}")
    store = root / "content" / "learn" / "patches.json"
    if store.exists():
        seen = [v for h in json.loads(store.read_text()).get("headlines", []) if GTA6.search(h) for v in HEADLINE_VER.findall(h)]
        newest = max(seen, key=_vkey) if seen else None
        if newest and _vkey(newest) > _vkey(site_v):
            out.append(f"patch headlines mention GTA 6 update {newest} but the patch-notes guides say {site_v}: verify the "
                       "notes (2+ sources) and update both guides, the 'latest' lines in tools/site_guides.py and site/live.json")
    return out


LIVE_REVIEW_DAYS = 14  # Dec 23 (WEB-LIVE-5): the live hubs' "Last reviewed" date may be at most this old
ENDED = re.compile(r"\b(?:offers?|deals?|sales?|ofertas?|descuentos?)\b[^.<]{0,100}?\b(?:ended on|ended nov|have all ended|are over|terminaron|se acabaron)", re.I)
# Dec 22 (audit WEB-1): the Black Friday guide kept "reported on sale" lines and a removed Amazon link for a month
# because it had no 'expires', and only guides with one were ever looked at. Sale wording now needs a re-check date.
# The cited articles' own titles ("sources") don't count: they name the event, they don't offer anything.
SALE_WORDS = re.compile(r"\b(?:on\s+sale|black\s+friday|cyber\s+monday|doorbusters?|price\s+drops?|lightning\s+deals?|"
                        r"en\s+oferta|rebajad[oa]s?|rebajas)\b", re.I)


def freshness(studio_root, today=None, max_days=3):
    """Warnings for time-sensitive site content (Nov 24 owner: "monitor so this doesn't happen"):
    expired guides (`expires` in site/guides/*.json), guides with sale wording and no `expires`, deal prices checked
    more than `max_days` ago (DEALS_CHECKED in tools/site_guides.py), live hubs whose "Last reviewed" date
    (LIVE_REVIEWED) is more than LIVE_REVIEW_DAYS old, a live-updates page with no new line for more than `max_days`,
    and a Spanish live hub older than the English one."""
    root = Path(studio_root)
    from zoneinfo import ZoneInfo
    today = today or dt.datetime.now(ZoneInfo("America/New_York")).date()  # Dec 23 (review): ET days, not UTC
    out = []
    for f in sorted((root / "site" / "guides").glob("*.json")):
        try:
            g = json.loads(f.read_text())
        except ValueError:
            continue
        if g.get("expires") and dt.date.fromisoformat(g["expires"]) < today:
            out.append(f"guide {g.get('slug', f.stem)} expired on {g['expires']}: update its deals or retire it")
        # Nov 30 (owner: "Do not state that all Cyber Monday offers have ended without verifying their individual
        # expiration dates"): a deal page may only say offers ended when it lists where each end date was checked.
        if g.get("expires") and not g.get("expiry_verified") and ENDED.search(json.dumps(g, ensure_ascii=False)):
            out.append(f"guide {g.get('slug', f.stem)} says offers ended without verified end dates (add expiry_verified or use neutral wording)")
        sale = SALE_WORDS.search(json.dumps({k: v for k, v in g.items() if k != "sources"}, ensure_ascii=False))
        if sale and not g.get("expires"):
            out.append(f"guide {g.get('slug', f.stem)} talks about sales ({sale.group(0)!r}) but has no 'expires' "
                       "date: add the date to re-check it, or reword it")
    src = root / "tools" / "site_guides.py"
    m = re.search(r'^DEALS_CHECKED = "([^"]+)"', src.read_text(), re.M) if src.exists() else None
    checked = _month_day(m.group(1), today) if m else None
    if checked and (today - checked).days > max_days:
        out.append(f"deal prices last checked {m.group(1)} ({(today - checked).days} days ago): re-check DEALS in tools/site_guides.py")
    # Dec 23 (upgrade scan WEB-LIVE-5): both live hubs print "Last reviewed <LIVE_REVIEWED>" (Dec 6 audit: an explicit
    # date, never "every day"); nothing watched it, so by Dec 22 the News hub said Dec 7 above Dec 20 news. The date may
    # only move after a real re-read of the older lines' time-bound wording, so the warning says what to re-read.
    lr = re.search(r'^LIVE_REVIEWED = "(\d{4}-\d{2}-\d{2})"', src.read_text(), re.M) if src.exists() else None
    if lr:
        try:
            age = (today - dt.date.fromisoformat(lr.group(1))).days
        except ValueError:  # Dec 23 (review): '2026-12-32' must not silently drop every other freshness warning
            age = None
            out.append(f"LIVE_REVIEWED {lr.group(1)!r} in tools/site_guides.py is not a valid date")
        if age is not None and age > LIVE_REVIEW_DAYS:
            out.append(f"live hubs say 'Last reviewed {lr.group(1)}' ({age} days ago): re-read the older site/live.json "
                       "lines (\"still\", \"today\", prices, EN + ES) and fix or date what changed, THEN set "
                       "LIVE_REVIEWED in tools/site_guides.py to the day you re-read them (never a bump without the re-read)")
    out += patch_version_warnings(root)
    live = root / "site" / "live.json"
    if live.exists():
        items = json.loads(live.read_text())
        en = [i for i in items if i.get("html")]  # Dec 22: a Spanish-only line ("html_es") isn't English news
        newest = _month_day(en[0]["time"], today) if en else None
        if newest and (today - newest).days > max_days:
            out.append(f"live updates page: newest line is from {en[0]['time']} ({(today - newest).days} days ago): add today's news to site/live.json")
        # Dec 22 (audit WEB-3): the Spanish hub (html_es lines) stopped at Dec 8 while the English one went on, unseen
        es = [i for i in items if i.get("html_es")]
        newest_es = _month_day(es[0]["time"], today) if es else None
        if newest and newest_es and newest_es < newest:  # (a file without any Spanish lines predates the hub's data)
            out.append(f"Spanish live hub is behind: its newest line is from {es[0]['time']}, the English one from "
                       f"{en[0]['time']}: add html_es + time_es (a faithful translation) to the newer "
                       "site/live.json lines")
    return out


if __name__ == "__main__":
    root = Path(__file__).resolve().parent.parent
    site = sys.argv[1] if len(sys.argv) > 1 else os.environ.get("VICEREPLAY_SITE") or root.parent / "vicereplay-site"
    hits = scan(site)
    for page, ctx in hits:
        print(f"STALE {page}: ...{ctx}...")
    old = freshness(root)
    for w in old:
        print("OLD", w)
    print(f"{len(hits)} stale phrase(s), {len(old)} freshness warning(s)")
