"""Which of our videos people find by typing, per channel: the topics to make more of.

    python -m studio.searchwins             # both channels, saves content/learn/search-wins.json
    python -m studio.searchwins --lang es   # one channel
    python -m studio.searchwins --show      # the last saved reading, no network

Why (Dec 31): since Nov 24 the English Shorts feed stopped near 1,000 views on almost every Short, however good, and the
ones that went past it did so on YouTube search; the Spanish feed gives almost nothing, so Spanish views are search views.
Counts are YouTube Analytics views by traffic source (the last day or two are still incomplete). A video YouTube returns
nothing for is "unavailable", never 0. Report-only: it changes no title, slot or video.
"""
import argparse
import datetime as dt
import json
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "content" / "learn" / "search-wins.json"
SINCE = "2026-11-24"  # the week after launch: before it, news of the release carried everything
API = "https://www.googleapis.com/youtube/v3/"


def median(values):
    v = sorted(values)
    return None if not v else v[len(v) // 2] if len(v) % 2 else (v[len(v) // 2 - 1] + v[len(v) // 2]) / 2


def summary(rows, top=12):
    """rows: [{"id","title","published","sources": {type: views} or None}] -> the numbers for one channel."""
    known = [r for r in rows if r.get("sources")]
    feed = sorted((r["sources"].get("SHORTS", 0) for r in known), reverse=True)
    search = sorted(known, key=lambda r: -r["sources"].get("YT_SEARCH", 0))
    total = sum(sum(r["sources"].values()) for r in known)
    in_search = sum(r["sources"].get("YT_SEARCH", 0) for r in known)
    return {"videos": len(rows), "unavailable": len(rows) - len(known), "views": total, "search": in_search,
            "feed": sum(feed), "search_pct": round(100 * in_search / total) if total else None,
            "feed_best": feed[:3], "feed_median": median(feed),
            "top": [{"id": r["id"], "title": r["title"], "published": r["published"],
                     "search": r["sources"].get("YT_SEARCH", 0), "all": sum(r["sources"].values())}
                    for r in search[:top] if r["sources"].get("YT_SEARCH", 0)]}


def _uploads(tok, req):
    ch = req("GET", API + "channels?part=contentDetails&mine=true", tok)[0]
    playlist, page, out = ch["items"][0]["contentDetails"]["relatedPlaylists"]["uploads"], "", []
    while True:
        r = req("GET", f"{API}playlistItems?part=contentDetails,snippet,status&maxResults=50&playlistId={playlist}{page}", tok)[0]
        out += [{"id": i["contentDetails"]["videoId"], "title": i["snippet"]["title"],
                 "published": i["contentDetails"].get("videoPublishedAt", "")[:10]}
                for i in r["items"] if i["status"]["privacyStatus"] == "public"]
        if not r.get("nextPageToken"):
            return out
        page = "&pageToken=" + r["nextPageToken"]


def measure(lang, today=None):
    from . import retention, youtube_es
    from .youtube_upload import req, token
    tok = token() if lang == "en" else token(youtube_es.ENV)
    end = (today or dt.date.today()).isoformat()
    rows = [r for r in _uploads(tok, req) if r["published"] >= SINCE]

    def one(row):
        try:
            got = retention.report(tok, metrics="views", dimensions="insightTrafficSourceType", filters="video==" + row["id"],
                                   startDate=SINCE, endDate=end)
            row["sources"] = {g["insightTrafficSourceType"]: g["views"] for g in got} or None
        except Exception:  # one unreadable video must not hide the others; it is counted as unavailable
            row["sources"] = None
        return row
    with ThreadPoolExecutor(6) as pool:
        rows = list(pool.map(one, rows))
    terms = retention.report(tok, metrics="views", dimensions="insightTrafficSourceDetail", sort="-views", maxResults=25,
                             filters="insightTrafficSourceType==YT_SEARCH", endDate=end,
                             startDate=(dt.date.fromisoformat(end) - dt.timedelta(days=14)).isoformat())
    return {**summary(rows), "terms_14d": [[t["insightTrafficSourceDetail"], t["views"]] for t in terms]}


def lines(data):
    out = [f"Found by typing, read {data['read']} (videos since {SINCE}; YouTube Analytics)"]
    for lang, r in data["channels"].items():
        if not r.get("views"):
            out.append(f"  {lang.upper()}: unavailable")
            continue
        out.append(f"  {lang.upper()}: search {r['search']} of {r['views']} views ({r['search_pct']}%), Shorts feed {r['feed']}; best "
                   f"in the feed {', '.join(map(str, r['feed_best']))}, median {r['feed_median']:g}"
                   + (f"; {r['unavailable']} unavailable" if r["unavailable"] else ""))
        out += [f"     {t['search']:>5} of {t['all']:>5}  {t['title'][:70]}" for t in r["top"]]
        out.append("     typed in the last 14 days: " + "; ".join(f"{t} {n}" for t, n in r["terms_14d"][:12]))
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(prog="python -m studio.searchwins")
    ap.add_argument("--lang", choices=["en", "es"])
    ap.add_argument("--show", action="store_true")
    a = ap.parse_args(argv)
    old = json.loads(OUT.read_text()) if OUT.exists() else {"channels": {}}
    if a.show:
        print("\n".join(lines(old)) if old["channels"] else "no reading saved yet")
        return 0
    langs = [a.lang] if a.lang else ["en", "es"]
    with ThreadPoolExecutor(2) as pool:
        new = dict(zip(langs, pool.map(measure, langs)))
    data = {"read": dt.date.today().isoformat(), "since": SINCE, "channels": {**old["channels"], **new}}
    OUT.write_text(json.dumps(data, indent=1, ensure_ascii=False) + "\n")
    print("\n".join(lines(data)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
