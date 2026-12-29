"""Stale-wording check for vicereplay.com (Nov 24, 2026).

The site was written before GTA 6 came out (Nov 19, 2026); pages that still say "comes out on November 19" make the
whole site look abandoned. `scan(site_dir)` lists built pages that still use pre-launch wording. Pages that carry a
dated update note (class "note update", added by tools/site_guides.py NOTICES) are skipped: their old text is kept on
purpose as a record and the note on top says what changed.

    python -m studio.site_stale            # scan ../vicereplay-site (exit 1 if that checkout is missing)
"""
import datetime as dt
import html
import json
import os
import re
import sys
from pathlib import Path

STALE = re.compile(  # Dec 23 (PC plan): "launches November 19" without "on" too (the EN PC guide's FAQ said it)
    r"comes out on|launches (?:on )?November 19|will (?:be )?(?:released|launch|come out) on November|"
    r"updated every day of launch week|everything you need for launch week|what you need for launch week|"
    r"before launch makes|sale el (?:jueves )?19 de noviembre|saldr[áa] el|"
    r"actualizado cada d[ií]a de la semana de lanzamiento|todo lo de la semana de lanzamiento", re.I)


def _text(path):
    t = re.sub(r"<script.*?</script>|<style.*?</style>", "", path.read_text(errors="ignore"), flags=re.S)
    return t, re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", t)))


def _site_dir(site_dir):
    """Dec 23 (round 2 review): a missing site checkout read as "0 stale / 0 dated" (rglob of a missing folder finds
    nothing). Raise instead: the site build, studio.doctor and the CLI below report it as not checked."""
    site = Path(site_dir)
    if not site.is_dir():
        raise FileNotFoundError(f"site checkout not found: {site}")
    return site


def scan(site_dir):
    """[(page, phrase in context), ...] for pages with pre-launch wording and no dated update note."""
    site = _site_dir(site_dir)  # Dec 23 (round 2 review): FileNotFoundError, never [], for a missing checkout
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


# Dec 29: "GTA 6 Update 1.004 Not Confirmed: December 8 Patch Remains Latest" set off SITE BEHIND. A headline that says the
# version is NOT out is no sign of a new patch; questions and every other headline still count.
NOT_OUT = re.compile(r"\b(?:not confirmed|not real|not out|not released|unconfirmed|fake|isn['’]?t (?:out|real|confirmed)|hasn['’]?t (?:been )?released|"
                     r"no confirmad[oa]|no ha salido|no existe|fals[oa])\b", re.I)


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
        seen = [v for h in json.loads(store.read_text()).get("headlines", []) if GTA6.search(h) and not NOT_OUT.search(h)
                for v in HEADLINE_VER.findall(h)]
        newest = max(seen, key=_vkey) if seen else None
        if newest and _vkey(newest) > _vkey(site_v):
            out.append(f"patch headlines mention GTA 6 update {newest} but the patch-notes guides say {site_v}: verify the "
                       "notes (2+ sources) and update both guides, the 'latest' lines in tools/site_guides.py and site/live.json")
    return out


LIVE_REVIEW_DAYS = 14  # Dec 23 (WEB-LIVE-5): the live hubs' "Last reviewed" date may be at most this old
# Dec 23 (upgrade scan round 2 DH-7): CLAUDE.md wants "a line in site/live.json every day"; the 3-day deal threshold
# kept a 3-day-old newest line silent. Older than yesterday (ET) = a warning.
LIVE_MAX_DAYS = 1
EXPIRY_SOON_DAYS = 7  # DH-7: a deal guide's `expires` this close gets a SOON line (re-check its deals before then)
ENDED = re.compile(r"\b(?:offers?|deals?|sales?|ofertas?|descuentos?)\b[^.<]{0,100}?\b(?:ended on|ended nov|have all ended|are over|terminaron|se acabaron)", re.I)
# Dec 22 (audit WEB-1): the Black Friday guide kept "reported on sale" lines and a removed Amazon link for a month
# because it had no 'expires', and only guides with one were ever looked at. Sale wording now needs a re-check date.
# The cited articles' own titles ("sources") don't count: they name the event, they don't offer anything.
SALE_WORDS = re.compile(r"\b(?:on\s+sale|black\s+friday|cyber\s+monday|doorbusters?|price\s+drops?|lightning\s+deals?|"
                        r"en\s+oferta|rebajad[oa]s?|rebajas)\b", re.I)


# Dec 23 (decision pc-coverage-dec23): pages that say where GTA 6 can be played go out of date without a patch (Xbox
# added Samsung TVs on Dec 8; a PC announcement can land any day). Their declared "modified" date may be at most this
# many days old: slug -> (page, days). A page moves only after a re-read of the official platform pages.
STATUS_PAGES = {"gta-6-pc-release-date": ("/guides/gta-6-pc-release-date/", 7),
                "gta-6-pc": ("/es/guias/gta-6-pc/", 7),
                "donde-se-puede-jugar-gta-6": ("/es/guias/donde-se-puede-jugar-gta-6/", 14),
                "where-can-you-play-gta-6": ("/guides/where-can-you-play-gta-6/", 14)}  # the EN pair (Dec 23)
_ES_MONTHS = ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto", "septiembre", "octubre",
              "noviembre", "diciembre"]
_ISO = r"\d{4}-\d{2}-\d{2}"


def _shown_date(text):
    """The visible "Updated November 26, 2026" / "Actualizado el 26 de noviembre de 2026" line as an ISO date (the
    same rule as visible_date() in tools/site_guides.py, which guide() uses when it is newer than `modified`)."""
    m = re.search(r'<p class="meta">(?:Updated|Actualizado el) ([^·<]+?)\s*·', text or "")
    if not m:
        return None
    t = m.group(1).strip()
    es = re.match(r"(\d{1,2}) de (\w+) de (\d{4})$", t)
    try:
        if es:
            return f"{es.group(3)}-{_ES_MONTHS.index(es.group(2).lower()) + 1:02d}-{int(es.group(1)):02d}"
        return dt.datetime.strptime(t, "%B %d, %Y").date().isoformat()
    except ValueError:
        return None


def page_modified(studio_root, slug):
    """(source, ISO date or None) for a guide's declared modified date, read-only. site/guides/<slug>.json: its
    "modified" (else "date"). A guide("<slug>", ...) call in tools/site_guides.py: the later of its modified= value
    (a literal or a NAME = "YYYY-MM-DD" constant; else the publish date) and the visible "Updated ..." line, as guide()
    decides. (None, None) when neither source has the page (a test root, another checkout)."""
    root = Path(studio_root)
    j = root / "site" / "guides" / f"{slug}.json"
    if j.exists():
        try:
            g = json.loads(j.read_text())
        except ValueError:
            return str(j.relative_to(root)), None
        return str(j.relative_to(root)), (g.get("modified") or g.get("date")) if isinstance(g, dict) else None
    src = root / "tools" / "site_guides.py"
    text = src.read_text() if src.exists() else ""
    m = re.search(rf'^guide\("{re.escape(slug)}",', text, re.M)
    if not m:
        return None, None
    nxt = re.search(r"^(?:guide\(|def |[A-Z_][A-Z0-9_]* = )", text[m.end():], re.M)
    seg = text[m.end(): m.end() + (nxt.start() if nxt else len(text))]
    mod = re.search(rf'\bmodified=(?:"({_ISO})"|([A-Z_][A-Z0-9_]*))', seg)
    declared = None
    if mod and mod.group(1):
        declared = mod.group(1)
    elif mod:
        c = re.search(rf'^{mod.group(2)} = "({_ISO})"', text, re.M)
        declared = c.group(1) if c else None
    if not declared:
        d = re.search(rf'"({_ISO})",\s*f?"""', seg)
        declared = d.group(1) if d else None
    shown = _shown_date(seg)
    best = max(x for x in (declared, shown) if x) if (declared or shown) else None
    return "tools/site_guides.py", best


def status_page_warnings(studio_root, today=None):
    """Platform-status pages (STATUS_PAGES) whose declared modified date is older than their limit. Pages that neither
    source holds are skipped (test roots); a page whose date can't be read is a warning, never a pass."""
    today = _today_et(today)
    out = []
    for slug, (page, days) in STATUS_PAGES.items():
        src, day = page_modified(studio_root, slug)
        if src is None:
            continue
        try:
            age = (today - dt.date.fromisoformat(str(day))).days
        except ValueError:
            out.append(f"status page {page} ({src}): no readable modified date ({day!r}); add one after re-reading the "
                       "official platform pages")
            continue
        if age > days:
            out.append(f"status page {page} last modified {day} ({age} days ago; at most {days} for a page that says "
                       "where GTA 6 can be played): re-read Rockstar's GTA VI page, PlayStation, the Xbox Store and "
                       f"Xbox Wire, fix what changed, THEN set its modified date ({src}; never a bump without the "
                       "re-read)")
    return out


def freshness(studio_root, today=None, max_days=3):
    """Warnings for time-sensitive site content (Nov 24 owner: "monitor so this doesn't happen"):
    expired guides (`expires` in site/guides/*.json), guides with sale wording and no `expires`, deal prices checked
    more than `max_days` ago (DEALS_CHECKED in tools/site_guides.py), live hubs whose "Last reviewed" date
    (LIVE_REVIEWED) is more than LIVE_REVIEW_DAYS old, a live-updates page with no new line for more than
    LIVE_MAX_DAYS (a line every day), a Spanish live hub older than the English one, and platform-status pages
    (STATUS_PAGES, Dec 23) older than their limit. Guides about to expire are listed by expiring_soon(), dated window
    claims by dated_claims()."""
    root = Path(studio_root)
    from zoneinfo import ZoneInfo
    today = today or dt.datetime.now(ZoneInfo("America/New_York")).date()  # Dec 23 (review): ET days, not UTC
    out = []
    for f in sorted((root / "site" / "guides").glob("*.json")):
        try:
            g = json.loads(f.read_text())
        except ValueError:
            continue
        try:
            exp = dt.date.fromisoformat(g["expires"]) if g.get("expires") else None
        except (TypeError, ValueError):  # Dec 23 (upgrade scan round 2 DH-7): an impossible date raised here and dropped
            exp = None                   # every other freshness warning (studio.doctor catches the error): say so instead
            out.append(f"guide {g.get('slug', f.stem)} has an invalid 'expires' date {g['expires']!r}: use YYYY-MM-DD")
        if exp and exp < today:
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
    out += status_page_warnings(root, today)  # Dec 23 (decision pc-coverage-dec23): PC / where-to-play pages
    live = root / "site" / "live.json"
    if live.exists():
        items = json.loads(live.read_text())
        en = [i for i in items if i.get("html")]  # Dec 22: a Spanish-only line ("html_es") isn't English news
        newest = _month_day(en[0]["time"], today) if en else None
        if newest and (today - newest).days > LIVE_MAX_DAYS:  # Dec 23 (upgrade scan round 2 DH-7): daily, not 3 days
            out.append(f"live updates page: newest line is from {en[0]['time']} ({(today - newest).days} days ago): add today's news to site/live.json")
        # Dec 22 (audit WEB-3): the Spanish hub (html_es lines) stopped at Dec 8 while the English one went on, unseen
        es = [i for i in items if i.get("html_es")]
        newest_es = _month_day(es[0]["time"], today) if es else None
        if newest and newest_es and newest_es < newest:  # (a file without any Spanish lines predates the hub's data)
            out.append(f"Spanish live hub is behind: its newest line is from {es[0]['time']}, the English one from "
                       f"{en[0]['time']}: add html_es + time_es (a faithful translation) to the newer "
                       "site/live.json lines")
    return out


def _today_et(today=None):
    from zoneinfo import ZoneInfo
    return today or dt.datetime.now(ZoneInfo("America/New_York")).date()


def expiring_soon(studio_root, today=None, days=EXPIRY_SOON_DAYS):
    """Dec 23 (upgrade scan round 2 DH-7): guides whose `expires` date is today or within `days` days (the deal pages
    expired Dec 27 / Dec 29, over Christmas, and the first word came only once they were stale). Report-only: kept
    out of freshness() so it never counts as an OLD line; an expired guide stays freshness()'s warning."""
    today = _today_et(today)
    out = []
    for f in sorted((Path(studio_root) / "site" / "guides").glob("*.json")):
        try:
            g = json.loads(f.read_text())
            left = (dt.date.fromisoformat(g["expires"]) - today).days if g.get("expires") else None
        except (TypeError, ValueError):  # an invalid date is freshness()'s warning
            continue
        if left is not None and 0 <= left <= days:
            when = "today" if left == 0 else f"in {left} day{'s' if left != 1 else ''}"
            out.append(f"guide {g.get('slug', f.stem)} expires {g['expires']} ({when}): re-check its deals before then, "
                       "then move 'expires' (or retire the page)")
    return out


# Dec 24: launch-week guides (32 of 77) were never read again; the new-player page still said Focus isn't slow motion and
# bank money is safe. "rechecked" = the day someone re-read the whole page against its sources, with or without a change.
REREAD_DAYS = 21
REREAD_SHOW = 4


def reread_queue(studio_root, today=None, days=REREAD_DAYS):
    """[(age in days, slug)] oldest first: guides whose last whole re-read ("rechecked" in site/guides/<slug>.json, else
    "modified", else "date") is `days` or more ago. Report-only (never an OLD line): the daily run re-reads the first
    ones and sets "rechecked" (and "modified" only when the text changed)."""
    today = _today_et(today)
    out = []
    for f in (Path(studio_root) / "site" / "guides").glob("*.json"):
        try:
            g = json.loads(f.read_text())
            day = max(str(g[k]) for k in ("rechecked", "modified", "date") if g.get(k))
            age = (today - dt.date.fromisoformat(day)).days
        except (TypeError, ValueError):  # no readable date: the oldest of all
            age = 9999
        if age >= days:
            out.append((age, f.stem))
    return sorted(out, key=lambda x: (-x[0], x[1]))


# Dec 23 (upgrade scan round 2 TB-2): reported release windows ("early 2027" for PC, "sometime in 2027" for GTA Online)
# go stale on a date nobody watched. (phrase, last day of the window); a page is flagged DATED_SOON_DAYS before that
# day (SOON) and after it (OLD). Add a rule when the site quotes another dated window.
DATED = [
    (re.compile(r"\bearly 2027\b|principios de 2027|\bQ1 2027\b|"
                r"(?:January|enero)\W{0,3}(?:to|and|through|a|y|-)?\W{0,3}(?:March|marzo)(?: de)? 2027|"
                # Dec 23 (PC plan wording in tools/site_guides.py): "before the end of March 2027", "antes de que
                # termine marzo de 2027", "fin / finales de marzo de 2027"
                r"\bend of March 2027\b|(?:termine|\bfin(?:ales)? de) marzo de 2027", re.I), "2027-03-31"),
    (re.compile(r"(?:November|noviembre)(?: de)? 2027", re.I), "2027-11-30"),
    (re.compile(r"sometime in 2027|expected (?:sometime )?(?:in|until) 2027|\blate 2027\b|finales de 2027|"
                r"se espera[^.]{0,20}2027|en alg[uú]n momento de 2027", re.I), "2027-12-31"),
]
DATED_SOON_DAYS = 30


def dated_claims(site_dir, today=None, soon_days=DATED_SOON_DAYS):
    """[(level, warning)] for built pages that still state a dated window: level "OLD" once the window's last day has
    passed, "SOON" within `soon_days` of it. Each phrase once per page. The cited articles' titles (the sources box)
    don't count: they name what was reported, they don't claim it. Pages with an update note are NOT skipped."""
    today = _today_et(today)
    site = _site_dir(site_dir)  # Dec 23 (round 2 review): FileNotFoundError, never [], for a missing checkout
    out = []
    for f in sorted(site.rglob("index.html")):
        raw = re.sub(r'(?s)<div class="sources">.*?</ul></div>', " ", f.read_text(errors="ignore"))
        raw = re.sub(r"<script.*?</script>|<style.*?</style>", "", raw, flags=re.S)
        txt = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", raw)))
        rel = f.relative_to(site).parent.as_posix()
        page = "/" if rel == "." else rel + "/"
        seen = set()
        for rx, end in DATED:
            left = (dt.date.fromisoformat(end) - today).days
            if left > soon_days:
                continue
            for m in rx.finditer(txt):
                if m.group(0).lower() in seen:
                    continue
                seen.add(m.group(0).lower())
                if left < 0:
                    out.append(("OLD", f"dated claim past its window on {page}: {m.group(0)!r} (the window ended {end}): "
                                       "say what is known now (2+ sources) or date the claim"))
                else:
                    out.append(("SOON", f"dated claim near its window's end on {page}: {m.group(0)!r} (ends {end}, in "
                                        f"{left} days): re-check it before then"))
    return out


def main(argv=None, root=None, today=None):
    """python -m studio.site_stale [site dir]. Dec 23 (round 2 review): a missing site checkout printed
    "0 stale phrase(s)" and exited 0; now it says the checks did NOT run and exits 1 (the studio-side freshness and
    expiring-guide lines still print: they don't need the checkout)."""
    root = Path(root) if root else Path(__file__).resolve().parent.parent
    argv = sys.argv[1:] if argv is None else argv
    site = Path(argv[0] if argv else os.environ.get("VICEREPLAY_SITE") or root.parent / "vicereplay-site")
    found = site.is_dir()
    if not found:
        print(f"site checkout not found: {site}: stale/dated checks NOT run")
    hits = scan(site) if found else []
    for page, ctx in hits:
        print(f"STALE {page}: ...{ctx}...")
    old = freshness(root, today)
    dated = dated_claims(site, today) if found else []  # Dec 23 (upgrade scan round 2 TB-2 + DH-7): dated windows
    old += [w for lvl, w in dated if lvl == "OLD"]
    for w in old:
        print("OLD", w)
    soon = expiring_soon(root, today) + [w for lvl, w in dated if lvl == "SOON"]  # + deal guides due soon
    for w in soon:
        print("SOON", w)
    queue = reread_queue(root, today)
    if queue:
        print(f"REREAD {len(queue)} guide(s) not re-read for {REREAD_DAYS}+ days, oldest first: "
              + ", ".join(f"{s} ({'no date' if a == 9999 else str(a) + ' d'})" for a, s in queue[:REREAD_SHOW])
              + ' (check every fact against today\'s sources, then set "rechecked")')
    stale = (f"{len(hits)} stale phrase(s)" if found
             else "stale phrases + dated claims: unavailable (site checkout not found)")
    print(f"{stale}, {len(old)} freshness warning(s), {len(soon)} due soon")
    return 0 if found else 1


if __name__ == "__main__":
    sys.exit(main())
