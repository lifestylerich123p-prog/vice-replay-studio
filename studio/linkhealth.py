"""Affiliate link health (owner Nov 30: "Monitor existing affiliate programs for ... broken links, product availability").

Weekly, low-volume and polite: one plain request per distinct product page that the PUBLISHED site recommends, at
least 3 s apart, capped. Amazon product pages are opened WITHOUT our tag (so a check is never an affiliate click) and
Razer is checked on its own razer.com product pages, never through the Impact tracking link (that would be a fake
click). Bot-check pages are "unreadable", never "broken". Nothing is changed automatically: the result lists what to
replace or remove, and the daily/weekly run does that through the normal site release.

    python -m studio.linkhealth            # check, print problems, write content/learn/link-health.json
    python -m studio.linkhealth --dry-run  # list what would be checked
"""
import argparse
import datetime as dt
import json
import re
import subprocess
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE = ROOT.parent / "vicereplay-site"
OUT = ROOT / "content" / "learn" / "link-health.json"
CAP = 30
GAP_S = 3.0
ASIN = re.compile(r'href="https://www\.amazon\.com/dp/([A-Z0-9]{10})[^"]*"')


def classify_amazon(code, page):
    """Only a real product page counts: without the product title it's a bot/JS page ("unreadable"), never broken."""
    if code == 404:
        return "broken"
    if 'id="productTitle"' not in page:
        return "unreadable"
    m = re.search(r'(?s)<div id="availability"[^>]*>(.*?)</div>', page)
    avail = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", m.group(1))).strip().lower() if m else ""
    if "currently unavailable" in avail:
        return "unavailable"
    if "no featured offers available" in page.lower():
        return "no_featured_offer"
    if re.search(r"in stock|only \d+ left", avail):
        return "in_stock"
    return "unknown"


def classify_razer(code, page):
    """razer.com product pages carry schema.org availability in their structured data."""
    if code == 404:
        return "broken"
    vals = [v.lower().rsplit("/", 1)[-1] for v in re.findall(r'"availability"\s*:\s*"([^"]+)"', page)]
    if not vals:
        return "unreadable"
    if "instock" in vals:
        return "in_stock"
    return "unavailable" if all(v in ("outofstock", "soldout", "discontinued") for v in vals) else "unknown"


def targets(site=SITE):
    """Distinct Amazon ASINs on published pages (with the pages they're on) + Razer products recommended on /gear/."""
    amz = {}
    for f in sorted(Path(site).rglob("*.html")):
        rel = "/" + str(f.relative_to(site)).replace("index.html", "")
        if rel.startswith("/.git"):
            continue
        for a in ASIN.findall(f.read_text(errors="ignore")):
            amz.setdefault(a, set()).add(rel)
    try:
        cfg = json.loads((ROOT / "site" / "affiliates.json").read_text())["merchants"]["razer"]
        razer = cfg.get("watch_products", []) if cfg.get("enabled") else []
    except (OSError, ValueError, KeyError):
        razer = []
    return ([("amazon", f"https://www.amazon.com/dp/{a}", sorted(p)) for a, p in sorted(amz.items())]
            + [("razer", u, ["/gear/", "/es/equipo/"]) for u in razer])


def fetch(url):
    r = subprocess.run(["curl", "-sL", "--max-time", "25", "-A", "Mozilla/5.0", "-o", "-", "-w", "\n%{http_code}", url],
                       capture_output=True, text=True, errors="ignore")
    body, _, code = r.stdout.rpartition("\n")
    return int(code) if code.isdigit() else 0, body


def run(dry=False, site=SITE):
    items = targets(site)[:CAP]
    if dry:
        return [{"merchant": m, "url": u, "pages": p} for m, u, p in items]
    out = []
    for i, (m, u, pages) in enumerate(items):
        if i:
            time.sleep(GAP_S)
        code, body = fetch(u)
        status = (classify_amazon if m == "amazon" else classify_razer)(code, body)
        out.append({"merchant": m, "url": u, "pages": pages, "http": code, "status": status})
    rec = {"checked_at": dt.datetime.now(dt.timezone.utc).isoformat()[:19] + "Z", "items": out,
           "note": "weekly polite check; Amazon without tag, Razer on razer.com (never tracking links); "
                   "unreadable = bot page, not broken"}
    OUT.write_text(json.dumps(rec, indent=1) + "\n")
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(prog="python -m studio.linkhealth")
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args(argv)
    res = run(dry=a.dry_run)
    if a.dry_run:
        for r in res:
            print(f"{r['merchant']:7} {r['url']}  on {', '.join(r['pages'])}")
        return
    bad = [r for r in res if r["status"] in ("broken", "unavailable", "no_featured_offer")]
    print(f"{len(res)} checked: " + ", ".join(f"{s} {sum(r['status'] == s for r in res)}" for s in
                                             sorted({r['status'] for r in res})))
    for r in bad:
        print(f"  ACTION {r['status']}: {r['url']} (on {', '.join(r['pages'])}): replace or remove, then release the site")


if __name__ == "__main__":
    main()
