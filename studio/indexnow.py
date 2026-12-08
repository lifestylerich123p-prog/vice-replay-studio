"""IndexNow: tell Bing, Yandex, Seznam, Naver and the engines that share their index (DuckDuckGo, Yahoo and Ecosia
read Bing's) which vicereplay.com pages changed, so new and corrected guides are crawled in hours instead of weeks.

Why (Dec 8): Search Console showed 148 Google impressions in 7 days on only 14 of ~140 sitemap pages, none Spanish;
DuckDuckGo already sends visits. IndexNow is free, needs no account and no new infrastructure: a key file on the site
(`<key>.txt`, written by tools/site_guides.py) and one POST to api.indexnow.org, which shares it with every participant.
Google doesn't use IndexNow (it reads the sitemaps listed in robots.txt).

    python -m studio.indexnow status            # key file live?, last submission, pages waiting
    python -m studio.indexnow submit --dry-run  # which URLs would go (sitemap lastmod after the last submission)
    python -m studio.indexnow submit            # send them (run after a site release; the 1:05 PM report can too)
    python -m studio.indexnow submit --all      # every sitemap URL (first submission only; don't repeat it)

Rules: only URLs of our own host, only pages that are new or whose sitemap lastmod changed since IndexNow last accepted
them (it asks for changed URLs, not the whole site again), at most 10,000 per call. Tests never touch the network.
`python tools/site_guides.py --ping` (the publish-site step 5) calls submit(); before Dec 8 it resent every page.
"""
import argparse
import datetime as dt
import json
import re
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
KEY_SOURCE = ROOT / "tools" / "site_guides.py"  # INDEXNOW_KEY there also writes the key file into every build
STATE = ROOT / "content" / "learn" / "indexnow.json"
SITE = ROOT.parent / "vicereplay-site"
HOST = "vicereplay.com"
DOMAIN = f"https://{HOST}"
ENDPOINT = "https://api.indexnow.org/indexnow"
MAX_URLS = 10000


def key():
    m = re.search(r'^INDEXNOW_KEY = "([0-9a-f]{8,128})"', KEY_SOURCE.read_text(), re.M)
    if not m:
        raise SystemExit("indexnow: INDEXNOW_KEY not found in tools/site_guides.py")
    return m.group(1)


def key_location(k=None):
    return f"{DOMAIN}/{k or key()}.txt"


def sitemap_entries(site=SITE):
    """[(url, lastmod)] from sitemap.xml + sitemap-es.xml, our host only, de-duplicated, in file order."""
    seen, out = set(), []
    for name in ("sitemap.xml", "sitemap-es.xml"):
        f = Path(site) / name
        if not f.exists():
            continue
        for loc, mod in re.findall(r"<loc>(.*?)</loc>\s*<lastmod>(.*?)</lastmod>", f.read_text()):
            if loc.startswith(DOMAIN + "/") and loc not in seen:
                seen.add(loc)
                out.append((loc, mod))
    return out


def load_state():
    try:
        return json.loads(STATE.read_text())
    except (OSError, ValueError):
        return {"submissions": []}


def sent_lastmods(state):
    """{url: lastmod} as of the last ACCEPTED submission that included each URL."""
    return state.get("sent", {})


def pending(entries, sent):
    """URLs never accepted, or whose sitemap lastmod differs from the one accepted for them. Per URL, not one date for
    the whole site: a page edited the same day as an earlier submission still has a newer lastmod than its own record.
    (Sitemap dates are day-level: a second edit of the SAME page on the SAME day isn't resent; the crawl it got that
    day fetches the current page.)"""
    return [u for u, m in entries if sent.get(u) != m]


def payload(urls, k=None):
    k = k or key()
    return {"host": HOST, "key": k, "keyLocation": key_location(k), "urlList": urls[:MAX_URLS]}


def post(body, timeout=30):
    req = urllib.request.Request(ENDPOINT, data=json.dumps(body).encode(), method="POST",
                                 headers={"Content-Type": "application/json; charset=utf-8"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return r.status, r.read(300).decode("utf-8", "replace")
    except urllib.error.HTTPError as e:
        return e.code, e.read(300).decode("utf-8", "replace")


def key_file_live(timeout=15):
    try:
        with urllib.request.urlopen(key_location(), timeout=timeout) as r:
            return r.status == 200 and r.read(100).decode().strip() == key()
    except Exception:  # noqa: BLE001 - unknown = not confirmed
        return False


MEANING = {200: "accepted", 202: "accepted (key check pending)", 400: "bad request", 403: "key not valid / key file not found",
           422: "URLs don't belong to the host or key mismatch", 429: "too many requests"}


def submit(all_urls=False, dry_run=False, site=SITE):
    entries = sitemap_entries(site)
    state = load_state()
    urls = pending(entries, {} if all_urls else sent_lastmods(state))[:MAX_URLS]
    if not urls:
        print("nothing to submit: every sitemap page was already accepted with its current lastmod")
        return 0
    print(f"{len(urls)} URL(s) {'would go' if dry_run else 'to submit'} (new, or lastmod changed since accepted)")
    for u in urls[:10]:
        print("  " + u)
    if dry_run:
        return 0
    if not key_file_live():
        print(f"STOP: {key_location()} isn't live yet (release the site first); nothing sent")
        return 1
    status, text = post(payload(urls))
    rec = {"at": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"), "urls": len(urls),
           "status": status, "meaning": MEANING.get(status, "unexpected")}
    state.setdefault("submissions", []).append(rec)
    if status in (200, 202):
        mods = dict(entries)
        state.setdefault("sent", {}).update({u: mods[u] for u in urls})
    STATE.write_text(json.dumps(state, indent=1) + "\n")
    print(f"IndexNow answered {status} ({rec['meaning']}){': ' + text.strip()[:120] if text.strip() else ''}")
    return 0 if status in (200, 202) else 1


def status(site=SITE):
    entries = sitemap_entries(site)
    state = load_state()
    print(f"key file: {key_location()} {'LIVE' if key_file_live() else 'not live (yet)'}")
    subs = state.get("submissions", [])
    print(f"last submission: {json.dumps(subs[-1]) if subs else 'none'}")
    print(f"pages in sitemaps: {len(entries)}; waiting (new or changed since accepted): {len(pending(entries, sent_lastmods(state)))}")


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["status", "submit"], nargs="?", default="status")
    ap.add_argument("--all", action="store_true")
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args(argv)
    if a.cmd == "submit":
        return submit(all_urls=a.all, dry_run=a.dry_run)
    status()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
