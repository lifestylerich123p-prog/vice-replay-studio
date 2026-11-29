"""Business outcomes on one screen (owner Nov 29, "Research-backed expansion" #11: "measure business outcomes, not
activity": organic search, qualified visits, tracker interactions, subscriber conversion, referrals, affiliate clicks,
commissions, first-pass quality, operating costs, repeated errors).

    python -m studio.outcomes          # the scorecard; every row names its source and window
    python -m studio.outcomes --json

Nothing here is new measurement: it reads what the other tools already store (Search Console snapshots, Cloudflare
daily store, feature counts, growth audit, Associates import/snapshot, approvals, credits, lessons). A row that can't
be computed says "unavailable" and why; it is never shown as zero. Visits are arrivals, not people; Search Console
lags ~2 days; zero Spanish impressions is "none yet", not proof of non-indexing.
"""
import argparse
import json
import sys
from pathlib import Path

from . import lessons

ROOT = Path(__file__).resolve().parent.parent
LEARN = ROOT / "content" / "learn"
NA = "unavailable"


def _row(name, value, source, note=""):
    return {"outcome": name, "value": value, "source": source, "note": note}


def _safe(name, source, fn):
    try:
        return fn()
    except Exception as e:  # noqa: BLE001 - one missing source never hides the others
        return _row(name, f"{NA} ({str(e)[:80]})", source)


def organic_search():
    snaps = sorted(LEARN.glob("searchconsole-*.json"))
    if not snaps:
        return _row("Organic search", NA, "Search Console (Windsor)", "no snapshot saved yet")
    d = json.loads(snaps[-1].read_text())
    es = {p: v for p, v in d.get("pages_28d", {}).items() if p.startswith("/es/")}
    w7 = d.get("7d", {})
    return _row("Organic search", f"{w7.get('clicks', NA)} clicks / {w7.get('impressions', NA)} impressions ({w7.get('window', '7 d')}); "
                f"Spanish pages with impressions (28 d): {len(es)}",
                f"{snaps[-1].name}", "Search Console lags ~2 days; 0 Spanish impressions = none yet, not proof of non-indexing")


COUNTING_STARTED = "2026-11-29"   # feature counts went live Nov 29 ~5:55 PM ET (docs/PRIVACY-FEATURE-COUNTS.md)


def tracker_value(p):
    """Feature counts for the window, or 'not measured' when the window ends before counting began (never a zero)."""
    if p.get("last", "") < COUNTING_STARTED or p.get("events") is None:
        return f"not measured in this window (counting started {COUNTING_STARTED} evening)"
    ev = p["events"]
    partial = " (window starts before counting began: partial)" if p.get("first", "") < COUNTING_STARTED else ""
    return (", ".join(f"{k} {v}" for k, v in sorted(ev.items())) or "0 counted") + partial


def visits_and_referrals():
    from . import funnel
    f = funnel.funnel()
    p = f["period"]
    refs = ", ".join(f"{k} {v[1]}" for k, v in sorted(p["ref_groups"].items(), key=lambda kv: -kv[1][1]) if v[1])
    social = sum(p["ref_groups"].get(k, [0, 0])[1] for k in ("Instagram", "Facebook", "YouTube", "TikTok"))
    return [
        _row("Visits (arrivals)", f"{p['visits']} visits, {p['page_views']} page views ({f['window']})",
             "Cloudflare Web Analytics, complete ET days", "arrivals, not people; owner/test visits included unless switched off"),
        _row("Referrals", refs or "none", "Cloudflare referrer groups",
             f"social/video referrals {social}; per-link likely-human clicks: python -m studio.webcampaigns"),
        _row("Spanish page views", p.get("spanish_page_views", NA), "Cloudflare, /es/ paths", ""),
        _row("Tracker interactions", tracker_value(p),
             "feature counts /e/<name>/ (live since Nov 29 ~5:55 PM ET)", "once per page view; /e/test/ excluded"),
        _row("Affiliate clicks -> orders -> commissions",
             f"{f['amazon'].get('clicks', NA)} clicks, {f['amazon'].get('ordered', NA)} ordered, "
             f"{f['amazon'].get('shipped', NA)} shipped, ${f['amazon'].get('earnings', NA)}",
             f["amazon"].get("source", NA), "ordered is never earnings; a commission is confirmed only by an Associates report"),
    ]


def scorecard():
    rows = [_safe("Organic search", "Search Console", organic_search)]
    r = _safe("Visits", "Cloudflare", visits_and_referrals)
    rows += r if isinstance(r, list) else [r]
    m = lessons.metrics()
    rows += [
        _row("Subscriber conversion", m["subscriber_conversion"], "studio.growth audit (matched ages)"),
        _row("First-pass quality", m["first_pass_publishing_approval"], "approvals.json history"),
        _row("Corrections after production", m["factual_corrections_after_production"], "cut-claims.json"),
        _row("Repeated errors", f"{m['repeated_mistakes']}; recurrence rate {m['recurrence_rate']}", "lessons.json"),
        _row("Operating costs", m["operating_costs"], "studio.credits (verified balance or UNVERIFIED)",
             "development spend authorised: $0"),
    ]
    return rows


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args(argv)
    rows = scorecard()
    if a.json:
        print(json.dumps(rows, indent=1, ensure_ascii=False))
        return 0
    for r in rows:
        print(f"{r['outcome']}: {r['value']}")
        print(f"    source: {r['source']}" + (f" | {r['note']}" if r["note"] else ""))
    return 0


if __name__ == "__main__":
    sys.exit(main())
