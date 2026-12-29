"""Impact of new or substantially improved guides (owner Nov 30, "CONTENT DISTRIBUTION AND GROWTH PHASE" #8: record
today's publication baseline; evaluate after 24 h, 72 h, 7 d and 28 d; English and Spanish separately; don't judge new
SEO pages prematurely).

    python -m studio.guidelaunch            # every launch batch, per page and per language, at each checkpoint reached
    python -m studio.guidelaunch --json
    python -m studio.guidelaunch --due      # only checkpoints reached and not yet read out (the 1:05 PM report line)
    python -m studio.guidelaunch --due --save   # ... and record them as read out (each checkpoint reported once)
    python -m studio.guidelaunch --baseline <batch> --end YYYY-MM-DD   # store the same-length windows BEFORE a release

A batch may set its own "checkpoints" ([["7 d", 7], ["14 d", 14], ["30 d", 30]]; Impl 002.2, owner Dec 6: comparable 7-,
14- and 30-day periods) and "published_at": null until it is deployed ("not deployed yet", never zero).

Impl 002.3 (owner Dec 6, "add search position ... distinguish search demand, ranking changes, page arrivals, affiliate
clicks and actual earnings"):
    python -m studio.guidelaunch --search-rows <windsor.json> --covered-to YYYY-MM-DD
stores page-level Search Console rows (date, page, clicks, impressions, position) per day in
content/learn/search-daily.json (a day is updated, never deleted). Pull EVERY page (no page filter): a page a pull did
not cover is "unavailable" on that day, never 0 (a filtered pull must say so with --pages-filter '~ps5-pro,=/'). Each checkpoint then reads search per window
(clicks, impressions, impression-weighted position) and the --due line prints the layers separately: demand/ranking
(search), arrivals (Cloudflare), affiliate clicks (per page from Dec 9: our on-page count, not Amazon's),
earnings (imported reports only). A window
with fewer stored days than its length says so ("partial"); it is never read as the full period. A stored baseline is
never overwritten: --baseline on a batch that has one only adds missing search windows.

Reads only what is already stored: content/learn/guide-launches.json (the batch: page, language, new/improved,
published time, baseline), content/learn/web-daily.json (Cloudflare, complete ET days only), the newest
content/learn/searchconsole-*.json (per-page clicks/impressions, 28-day window, ~2-day lag). Nothing unavailable is
shown as zero: a checkpoint not reached says "not yet", Search Console before its lag says "not yet (lag)".
Page views include owner/test visits unless switched off; visits are arrivals, not people.
"""
import argparse
import datetime as dt
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LEARN = ROOT / "content" / "learn"
LAUNCHES = LEARN / "guide-launches.json"
CHECKPOINTS = (("24 h", 1), ("72 h", 3), ("7 d", 7), ("28 d", 28))
SC_LAG_DAYS = 2
SEARCH_DAILY = LEARN / "search-daily.json"
SITE = "https://vicereplay.com"
SMALL_SAMPLE = 30   # impressions: below this in either window a search reading is preliminary


def _days(web, first, last):
    """Complete ET days first..last inclusive that the store has."""
    return [k for k in sorted(web) if first <= k <= last and web[k].get("complete")]


def page_window(web, path, first, last):
    """Page views, arrivals, internal arrivals (from another vicereplay.com page) and clicks from this page to the map
    or tracker, over complete days. None when no complete day is stored yet (never 0)."""
    days = _days(web, first, last)
    if not days:
        return None
    pv = arr = internal = from_videos = to_map = from_home = from_links = 0
    for k in days:
        v = (web[k].get("pages") or {}).get(path) or [0, 0]
        pv, arr = pv + v[0], arr + v[1]
        for row in web[k].get("funnel") or []:
            _, dest, host, refpath = row[0], row[1], row[2], row[3]
            if dest == path and host == "vicereplay.com" and refpath.startswith("/v/"):
                from_videos += row[4]   # our counted video/social links (/v/<topic>/); likely-human split: studio.webquality
            elif dest == path and host == "vicereplay.com" and refpath and refpath != path:
                internal += row[4]
                from_home += row[4] if refpath in ("/", "/es/") else 0     # Impl 002.2: homepage -> this page
                from_links += row[4] if refpath == "/links/" else 0        # bio link page -> this page
            if refpath == path and ("map" in dest or "mapa" in dest or "progress" in dest or "progreso" in dest):
                to_map += row[4]
    # referring-page rows exist only for pages in studio.webstats FUNNEL_PATHS, on days read after the page joined it
    # (stored per day as funnel_paths); a day without them makes the count unavailable, never 0
    missing = [k for k in days if path not in (web[k].get("funnel_paths") or [])]
    why = f"unavailable (referring-page rows not collected on {len(missing)} of {len(days)} days)"
    # Dec 23 (upgrade scan round 2 DH-2): internal arrivals and video-link arrivals come from the same referring-page rows
    # as from_home/from_links, so a page outside FUNNEL_PATHS printed a false 0 for them; now the same "unavailable"
    out = {"page_views": pv, "arrivals": arr, "internal_arrivals": why if missing else internal,
           "from_video_links": why if missing else from_videos, "to_map_or_tracker": to_map,
           "days": f"{days[0]}..{days[-1]}", "complete_days": len(days)}
    # Dec 8 (owner, Amazon monetization recovery): page views on THIS page with an affiliate-link click (our count from
    # /e/aff/ + /e/affrz/, not Amazon's; never revenue). Days before the count went live: not measured, never 0.
    from .sitelinks import AFF_COUNT_SINCE, AFF_EVENTS
    aff_days = [k for k in days if k >= AFF_COUNT_SINCE and "events" in web[k]]   # a day read without event rows: not measured
    if not aff_days:
        out["affiliate_click_views"] = f"not measured (on-page count starts {AFF_COUNT_SINCE})"
    else:
        out["affiliate_click_views"] = sum(r[3] for k in aff_days for r in (web[k].get("events") or [])
                                           if r[1] in AFF_EVENTS and r[2] == path)
        if len(aff_days) < len(days):
            out["affiliate_click_views_note"] = f"measured on {len(aff_days)} of {len(days)} days (count starts {AFF_COUNT_SINCE})"
    span = (dt.date.fromisoformat(last) - dt.date.fromisoformat(first)).days + 1
    if len(days) < span:   # e.g. the 30-day window before Dec 5 has 18 days (website data starts Nov 18)
        out["partial"] = f"{len(days)} of {span} days stored: not a full {span}-day measurement"
    if not missing:
        out.update({"from_home": from_home, "from_links": from_links})
    else:
        out.update({"from_home": why, "from_links": why})
    return out


def shown_baseline(base):
    """Dec 23 (upgrade scan round 2 DH-2): a stored baseline window from before the DH-2 fix may hold 0 internal / video
    arrivals next to an "unavailable" from_home; all four come from the same referring-page rows, so the readout shows
    them as that same "unavailable". A display copy only: stored numbers are never replaced (owner Dec 6, Impl 002.3)."""
    if not isinstance(base, dict) or not str(base.get("from_home", "")).startswith("unavailable"):
        return base
    shown = dict(base)
    for k in ("internal_arrivals", "from_video_links"):
        if isinstance(shown.get(k), (int, float)):
            shown[k] = base["from_home"]
    return shown


def checkpoints(batch):
    return [tuple(c) for c in batch.get("checkpoints") or CHECKPOINTS]


def baseline(batch, web, end):
    """The same-length windows that END on `end` (the last complete day before the release), per page."""
    last = dt.date.fromisoformat(end)
    out = {}
    for p in batch["pages"]:
        out[p["path"]] = {name: (page_window(web, p["path"], (last - dt.timedelta(days=n - 1)).isoformat(), end)
                                 or "unavailable (no complete day stored)") for name, n in checkpoints(batch)}
    return out


def _path(page):
    return page[len(SITE):] if page.startswith(SITE) else page


def _pull_days(rows, first, covered_to):
    dates = sorted(r["date"] for r in rows if isinstance(r, dict) and r.get("date"))
    start = first or (dates[0] if dates else None)
    if not start or not covered_to or start > covered_to:
        return []
    d, end, out = dt.date.fromisoformat(start), dt.date.fromisoformat(covered_to), []
    while d <= end:
        out.append(d.isoformat())
        d += dt.timedelta(days=1)
    return out


def merge_search_rows(store, rows, covered_to, pages_filter=None, first=None):
    """Adds Windsor searchconsole rows (date, page, clicks, impressions, position) to the per-day store. A day in the
    new rows replaces that day (Search Console finalizes recent days); a day missing from them is kept.

    Dec 23 (lesson L-search-store-gaps): the store also records, per day, which pages the pull covered
    ("coverage": day -> "all", or the page filter: "~text" = path contains text, "=path" = exactly that path). A page
    the pull did not cover on a day is unknown that day, never 0 impressions (search_window)."""
    pages = store.setdefault("pages", {})
    n = 0
    for r in rows:
        if not all(k in r for k in ("date", "page", "impressions", "position")):
            continue
        pages.setdefault(_path(r["page"]), {})[r["date"]] = {
            "clicks": int(r.get("clicks") or 0), "impressions": int(r["impressions"]), "position": float(r["position"])}
        n += 1
    cov = store.setdefault("coverage", {})
    for day in _pull_days(rows, first, covered_to):
        if pages_filter is None or cov.get(day) == "all":
            cov[day] = "all"
        else:
            cov[day] = sorted(set(cov.get(day) or []) | set(pages_filter))
    if covered_to and covered_to > (store.get("covered_to") or ""):
        store["covered_to"] = covered_to
    return n


def _covered(entry, path):
    if entry == "all":
        return True
    for f in entry or []:
        if (f.startswith("=") and path == f[1:]) or (f.startswith("~") and f[1:] in path):
            return True
    return False


def search_window(store, path, first, last):
    """Clicks, impressions and impression-weighted average position (lower = better) over first..last. Search Console
    has no row for a page on a day without impressions, so a missing day inside the covered range is 0 impressions;
    a window past the stored range is "not yet" (never 0)."""
    if not store or (store.get("covered_to") or "") < last:
        return f"not yet (search rows stored through {(store or {}).get('covered_to') or 'nothing'}; ~2-day lag)"
    if "coverage" in store:   # Dec 23 (L-search-store-gaps): a day the pull didn't cover for this page is unknown
        days = _pull_days([{"date": first}], first, last)
        unknown = [d for d in days if not _covered(store["coverage"].get(d), path)]
        if unknown:
            return (f"unavailable (search rows for this page not collected on {len(unknown)} of {len(days)} days, "
                    f"{unknown[0]}..{unknown[-1]}: those pulls covered other pages only)")
    rows = [v for d, v in ((store.get("pages") or {}).get(path) or {}).items() if first <= d <= last]
    imp = sum(r["impressions"] for r in rows)
    out = {"clicks": sum(r["clicks"] for r in rows), "impressions": imp,
           "position": round(sum(r["position"] * r["impressions"] for r in rows) / imp, 1) if imp else "no impressions",
           "days_with_impressions": len(rows), "days": f"{first}..{last}"}
    return out


def search_reading(before, after):
    """Demand vs ranking, from two search windows. Words only; never a cause."""
    if not isinstance(before, dict) or not isinstance(after, dict):
        return "search: not comparable yet"
    bp, ap, bi, ai = before.get("position"), after.get("position"), before["impressions"], after["impressions"]
    prelim = " (preliminary: fewer than %d impressions in a window)" % SMALL_SAMPLE if min(bi, ai) < SMALL_SAMPLE else ""
    if not isinstance(bp, (int, float)) or not isinstance(ap, (int, float)):
        return f"search: impressions {bi} -> {ai}; position not comparable (a window has no impressions){prelim}"
    d = round(ap - bp, 1)
    rank = "ranking improved" if d <= -2 else "ranking fell" if d >= 2 else "ranking about the same"
    demand = ("impressions changed at a similar position: a demand change" if rank == "ranking about the same" and bi != ai
              else "impressions moved with the ranking: demand and ranking can't be separated here")
    return f"search: {rank} (avg position {bp} -> {ap}, lower is better); impressions {bi} -> {ai}, clicks " \
           f"{before['clicks']} -> {after['clicks']}; {demand}{prelim}"


def search_due(batch, sd, today):
    """The search half of checkpoints that were read out before Search Console had their last days (it lags about two
    days, so that is every checkpoint on its first day). Returns (lines, names finished). Dec 29: --save closed the whole
    checkpoint, and the search half was never read again."""
    lines, finished = [], []
    if not batch.get("published_at"):
        return lines, finished
    pub, days = dt.date.fromisoformat(batch["published_at"][:10]), dict(checkpoints(batch))
    for name in batch.get("search_pending") or []:
        if name not in days:
            continue
        end = pub + dt.timedelta(days=days[name])
        if today < end + dt.timedelta(days=SC_LAG_DAYS):
            continue
        got = {p["path"]: search_window(sd, p["path"], (pub + dt.timedelta(days=1)).isoformat(), end.isoformat())
               for p in batch["pages"]}
        if any(isinstance(w, str) and w.startswith("not yet") for w in got.values()):
            lines.append(f"{batch['id']} {name}: search half due: do the one Search Console pull (step 6b), then --due again")
            continue
        for p in batch["pages"]:
            base = (((batch.get("baseline_windows") or {}).get("pages") or {}).get(p["path"]) or {}).get(name)
            before = base.get("search") if isinstance(base, dict) else None
            lines.append(f"{batch['id']} {name} [{p['lang']}] {p['path']}: search half: "
                         f"{json.dumps(got[p['path']], ensure_ascii=False)} | {search_reading(before, got[p['path']])}")
        finished.append(name)
    return lines, finished


LAYERS_NOTE = ("affiliate clicks: per page from Dec 9 as page views with an affiliate-link click (our on-page count, not Amazon's); "
               "Amazon's own clicks only site-wide (dashboard snapshot or imported report); "
               "earnings: only from imported reports (python -m studio.revenue report), never from traffic or clicks")


def evaluate(batch, web, sc, today, sd=None):
    if not batch.get("published_at"):
        return [{"path": p["path"], "lang": p["lang"], "kind": p["kind"], "baseline": p.get("baseline"),
                 "checkpoints": {name: "not deployed yet" for name, _ in checkpoints(batch)}} for p in batch["pages"]]
    pub = dt.date.fromisoformat(batch["published_at"][:10])
    rows = []
    for p in batch["pages"]:
        r = {"path": p["path"], "lang": p["lang"], "kind": p["kind"], "baseline": p.get("baseline"), "checkpoints": {}}
        for name, n in checkpoints(batch):
            end = pub + dt.timedelta(days=n)
            if today <= end:   # the window's last full day isn't over yet
                r["checkpoints"][name] = "not yet"
                continue
            w = page_window(web, p["path"], (pub + dt.timedelta(days=1)).isoformat(), end.isoformat())
            c = {"site": w if w is not None else "unavailable (no complete day stored)"}
            if sd is not None:
                c["search"] = search_window(sd, p["path"], (pub + dt.timedelta(days=1)).isoformat(), end.isoformat())
            if sc and sc.get("_day") and dt.date.fromisoformat(sc["_day"]) - dt.timedelta(days=SC_LAG_DAYS) >= end:
                c["search_28d"] = sc.get("pages_28d", {}).get(p["path"], "no impressions yet (not proof of non-indexing)")
            else:
                c["search_28d"] = "not yet (Search Console lags ~2 days; pull a new snapshot)"
            r["checkpoints"][name] = c
        rows.append(r)
    return rows


def load():
    launches = json.loads(LAUNCHES.read_text()) if LAUNCHES.exists() else {"batches": []}
    web = json.loads((LEARN / "web-daily.json").read_text())["days"]
    snaps = sorted(LEARN.glob("searchconsole-[0-9][0-9][0-9][0-9]-[0-9][0-9]-[0-9][0-9].json"))
    sc = None
    if snaps:
        sc = json.loads(snaps[-1].read_text())
        sc["_day"] = snaps[-1].stem.split("searchconsole-")[1]
    return launches, web, sc


def load_search():
    return json.loads(SEARCH_DAILY.read_text()) if SEARCH_DAILY.exists() else None


def baseline_search(batch, store, end):
    """Search windows ending on `end`, per page (same lengths as the checkpoints)."""
    last = dt.date.fromisoformat(end)
    return {p["path"]: {name: search_window(store, p["path"], (last - dt.timedelta(days=n - 1)).isoformat(), end)
                        for name, n in checkpoints(batch)} for p in batch["pages"]}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--due", action="store_true", help="only checkpoints reached and not yet read out")
    ap.add_argument("--save", action="store_true", help="with --due: record them as read out")
    ap.add_argument("--baseline", metavar="BATCH", help="store the pre-release windows of this batch")
    ap.add_argument("--end", metavar="YYYY-MM-DD", help="with --baseline: last complete day before the release")
    ap.add_argument("--search-rows", metavar="FILE", help="store Windsor searchconsole rows (list, or {'data': [...]})")
    ap.add_argument("--covered-to", metavar="YYYY-MM-DD", help="with --search-rows: last day the pull covered")
    ap.add_argument("--from", dest="first", metavar="YYYY-MM-DD", help="with --search-rows: first day the pull covered "
                    "(default: the earliest row)")
    ap.add_argument("--pages-filter", metavar="F[,F...]", help="with --search-rows: the pull was filtered by page "
                    "('~text' = path contains text, '=path' = exact path); without it the pull covered every page")
    a = ap.parse_args(argv)
    if a.search_rows:
        if not a.covered_to:
            print("usage: --search-rows FILE --covered-to YYYY-MM-DD")
            return 2
        raw = json.loads(Path(a.search_rows).read_text())
        store = load_search() or {"note": "page-level Search Console rows per day (studio.guidelaunch --search-rows)"}
        pf = [f.strip() for f in a.pages_filter.split(",") if f.strip()] if a.pages_filter else None
        if pf and any(not f.startswith(("~", "=")) for f in pf):
            print("usage: --pages-filter entries start with ~ (path contains) or = (exact path)")
            return 2
        n = merge_search_rows(store, raw.get("data", raw) if isinstance(raw, dict) else raw, a.covered_to, pf, a.first)
        SEARCH_DAILY.write_text(json.dumps(store, indent=1, ensure_ascii=False, sort_keys=True) + "\n")
        print(f"stored {n} search rows; covered through {store['covered_to']}")
        return 0
    launches, web, sc = load()
    sd = load_search()
    today = dt.date.today()
    if a.baseline:
        b = next((x for x in launches["batches"] if x["id"] == a.baseline), None)
        if not b or not a.end:
            print("usage: --baseline <batch id> --end YYYY-MM-DD (batch must exist)")
            return 2
        bw = b.get("baseline_windows")
        if bw:   # owner Dec 6 (Impl 002.3): "Preserve the December 5 baseline": stored numbers are never replaced
            added = 0
            for path, wins in (baseline_search(b, sd, bw["end"]) if sd else {}).items():
                for name, w in wins.items():
                    page = bw["pages"].setdefault(path, {}).setdefault(name, {})
                    if isinstance(page, dict) and "search" not in page and isinstance(w, dict):
                        page["search"] = w
                        added += 1
            if added:
                bw.setdefault("search_added", today.isoformat())
                LAUNCHES.write_text(json.dumps(launches, indent=1, ensure_ascii=False) + "\n")
            print(f"baseline (end {bw['end']}) preserved; {added} missing search window(s) added")
            return 0
        base = baseline(b, web, a.end)
        if sd:
            for path, wins in baseline_search(b, sd, a.end).items():
                for name, w in wins.items():
                    if isinstance(base[path].get(name), dict) and isinstance(w, dict):
                        base[path][name]["search"] = w
        b["baseline_windows"] = {"end": a.end, "computed": today.isoformat(), "pages": base}
        LAUNCHES.write_text(json.dumps(launches, indent=1, ensure_ascii=False) + "\n")
        print(json.dumps(b["baseline_windows"], indent=1, ensure_ascii=False))
        return 0
    if a.due:
        lines = []
        for b in launches["batches"]:
            done = set(b.get("read_out") or [])
            slines, finished = search_due(b, sd, today)
            lines += slines
            if a.save and finished:
                b["search_pending"] = [x for x in b["search_pending"] if x not in finished]
            for name, n in checkpoints(b):
                if name in done or not b.get("published_at"):
                    continue
                rows = evaluate(b, web, sc, today, sd)
                if all(r["checkpoints"].get(name) == "not yet" for r in rows):
                    continue
                for r in rows:
                    c, base = r["checkpoints"][name], ((b.get("baseline_windows") or {}).get("pages") or {}).get(r["path"], {}).get(name)
                    base = shown_baseline(base)   # Dec 23 (upgrade scan round 2 DH-2): display copy, the store is untouched
                    lines.append(f"{b['id']} {name} [{r['lang']}] {r['path']}: {json.dumps(c, ensure_ascii=False)} | before: "
                                 f"{json.dumps(base, ensure_ascii=False) if base else 'no baseline stored'}")
                    if isinstance(c, dict) and "search" in c:   # Impl 002.3: the layers, each on its own
                        site, bsite = c.get("site"), (base or {}) if isinstance(base, dict) else {}
                        arr = (f"arrivals {bsite.get('arrivals', 'n/a')} -> {site.get('arrivals')}, from homepage "
                               f"{bsite.get('from_home', 'n/a')} -> {site.get('from_home')}" if isinstance(site, dict)
                               else f"arrivals: {site}")
                        lines.append(f"    {search_reading(bsite.get('search'), c['search'])} | {arr} | {LAYERS_NOTE}")
                if b.get("readout_note"):
                    lines.append(f"    note: {b['readout_note']}")
                if a.save:
                    b.setdefault("read_out", []).append(name)
                    if any(str((r["checkpoints"][name] or {}).get("search", "")).startswith("not yet")
                           for r in rows if isinstance(r["checkpoints"][name], dict)):
                        b.setdefault("search_pending", []).append(name)
        if any(b.get("videos") for b in launches["batches"]):   # Dec 7 (OWNER-TODO #22): the route's video side
            from . import videoroute
            vlines = videoroute.due_lines(launches, None, save=a.save)
            lines += vlines
            if a.save and vlines:
                LAUNCHES.write_text(json.dumps(launches, indent=1, ensure_ascii=False) + "\n")
        if a.save and lines:
            LAUNCHES.write_text(json.dumps(launches, indent=1, ensure_ascii=False) + "\n")
        print("\n".join(lines) if lines else "no launch checkpoint due")
        return 0
    out = {b["id"]: evaluate(b, web, sc, today) for b in launches["batches"]}
    if a.json:
        print(json.dumps(out, indent=1, ensure_ascii=False))
        return 0
    for bid, rows in out.items():
        print(f"== {bid}")
        for lang in ("en", "es"):
            for r in (x for x in rows if x["lang"] == lang):
                print(f"  [{lang}] {r['path']} ({r['kind']}; baseline {r['baseline']})")
                for name, c in r["checkpoints"].items():
                    print(f"      {name}: {c}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
