"""Verified affiliate revenue from official Associates Central exports (owner Phase 8 #11: "Accept official reporting
exports. Validate report dates. Prevent duplicate imports. Separate orders from shipped items. Account for returns.
Record verified commissions. Separate tracking IDs where available. Preserve financial privacy. Avoid storing
unnecessary account information... Do not invent revenue numbers.").

The owner downloads a report in Associates Central (Reports -> Download Reports: Earnings, Orders or Tracking ID
summary, CSV) and drops the file anywhere in the checkout; then:

    python -m studio.revenue import <report.csv>     # validate + add (refuses the same file or rows twice)
    python -m studio.revenue summary                  # verified totals; "unavailable" when nothing was imported
    python -m studio.revenue import-impact <file.csv> # Razer (Impact) export: daily clicks/actions/approved/pending
    python -m studio.revenue report                   # per merchant; "Not available" until a report is imported

Only daily aggregates per tracking ID (+ product ASIN/category for "best products") are kept, in
content/revenue/ledger.json. The raw report is never copied or committed. Earnings = Amazon's "Ad Fees" on SHIPPED
items minus returns (that is the verified commission); orders are only orders (they can still be cancelled/returned).
"""
import argparse
import csv
import datetime as dt
import hashlib
import io
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LEDGER = ROOT / "content" / "revenue" / "ledger.json"
OUR_TAGS = {"vicereplay-20"}
COSTS = ROOT / "content" / "monetization" / "operating-costs.json"


def _num(x):
    x = re.sub(r"[^0-9.\-]", "", str(x or ""))
    return float(x) if x not in ("", "-", ".") else 0.0


def _date(x):
    x = str(x or "").strip()
    for cand in (x, x[:10], x[:19]):
        for fmt in ("%Y-%m-%d", "%m/%d/%Y", "%m-%d-%Y", "%Y-%m-%d %H:%M:%S", "%B %d, %Y"):
            try:
                return dt.datetime.strptime(cand, fmt).date()
            except ValueError:
                continue
    return None


def _col(row, *names):
    low = {k.strip().lower(): v for k, v in row.items() if k}
    for n in names:
        for k, v in low.items():
            if k.startswith(n):
                return v
    return None


def parse(text):
    """(kind, rows, (from, to)) from an Associates Central CSV export (title line(s) optional)."""
    lines = text.splitlines()
    rng = None
    m = re.search(r"from (\d{1,2}[-/]\d{1,2}[-/]\d{4}|\d{4}-\d{2}-\d{2}) to (\d{1,2}[-/]\d{1,2}[-/]\d{4}|\d{4}-\d{2}-\d{2})",
                  " ".join(lines[:3]), re.I)
    if m:
        rng = (_date(m.group(1)), _date(m.group(2)))
    start = next((i for i, l in enumerate(lines) if re.search(r"tracking id|tag|asin", l, re.I) and "," in l), None)
    if start is None:
        raise ValueError("not an Associates Central report (no header with Tracking ID / ASIN)")
    rows = list(csv.DictReader(io.StringIO("\n".join(lines[start:]))))
    head = " ".join(h.lower() for h in rows[0].keys()) if rows else lines[start].lower()
    kind = ("earnings" if "ad fees" in head or "items shipped" in head else
            "tracking" if "clicks" in head else "orders" if "qty" in head or "ordered" in head else None)
    if not kind:
        raise ValueError(f"unknown report type (columns: {head[:120]})")
    return kind, rows, rng


def normalize(kind, rows, rng=None, today=None):
    """Aggregated records + problems. Each record: kind, date, tag, asin, category, clicks, ordered, shipped,
    returned, sales, earnings (USD)."""
    today = today or dt.date.today()
    out, probs = [], []
    for i, r in enumerate(rows, 1):
        tag = (_col(r, "tracking id", "tag") or "").strip()
        d = _date(_col(r, "date shipped", "date") or "") if kind != "tracking" else (rng[1] if rng else None)
        if kind != "tracking" and not d:
            probs.append(f"row {i}: no valid date")
            continue
        if d and d > today:
            probs.append(f"row {i}: date {d} is in the future")
            continue
        if rng and d and not (rng[0] <= d <= rng[1]):
            probs.append(f"row {i}: date {d} outside the report's range {rng[0]}..{rng[1]}")
            continue
        rec = {"kind": kind, "date": d.isoformat() if d else None, "tag": tag,
               "asin": (_col(r, "asin") or "").strip() or None, "category": (_col(r, "category") or "").strip() or None,
               "clicks": int(_num(_col(r, "clicks"))) if kind == "tracking" else 0,
               "ordered": int(_num(_col(r, "items ordered", "qty"))) if kind in ("orders", "tracking") else 0,
               "shipped": int(_num(_col(r, "items shipped"))) if kind in ("earnings", "tracking") else 0,
               "returned": int(_num(_col(r, "returns"))) if kind in ("earnings", "tracking") else 0,
               "sales": round(_num(_col(r, "revenue", "price")), 2) if kind != "orders" else 0.0,
               "earnings": round(_num(_col(r, "ad fees", "earnings")), 2) if kind in ("earnings", "tracking") else 0.0}
        if tag and tag not in OUR_TAGS:
            probs.append(f"row {i}: tracking ID {tag!r} isn't ours ({', '.join(sorted(OUR_TAGS))}): kept separate")
        out.append(rec)
    return out, probs


def _key(rec):
    return hashlib.sha256(json.dumps(rec, sort_keys=True).encode()).hexdigest()[:20]


def load():
    try:
        return json.loads(LEDGER.read_text())
    except (OSError, ValueError):
        return {"imports": {}, "records": {}}


def import_file(path, ledger=None, today=None, write=True):
    raw = Path(path).read_bytes()
    fh = hashlib.sha256(raw).hexdigest()
    led = ledger if ledger is not None else load()
    if fh in led["imports"]:
        raise ValueError(f"this exact report was already imported on {led['imports'][fh]['at']}")
    kind, rows, rng = parse(raw.decode("utf-8-sig", errors="replace"))
    recs, probs = normalize(kind, rows, rng, today)
    added = dup = 0
    for r in recs:
        k = _key(r)
        if k in led["records"]:
            dup += 1
            continue
        led["records"][k] = r
        added += 1
    led["imports"][fh] = {"at": dt.datetime.now(dt.timezone.utc).isoformat()[:19], "kind": kind,
                          "range": [str(rng[0]), str(rng[1])] if rng else None, "rows": len(rows), "added": added,
                          "duplicates": dup, "problems": probs[:20]}
    if write:
        LEDGER.parent.mkdir(parents=True, exist_ok=True)
        LEDGER.write_text(json.dumps(led, indent=1) + "\n")
    return {"kind": kind, "added": added, "duplicates": dup, "problems": probs}


def summary(ledger=None):
    led = ledger if ledger is not None else load()
    recs = [r for r in led.get("records", {}).values() if not r.get("tag") or r["tag"] in OUR_TAGS]
    if not recs:
        return None
    s = {"clicks": sum(r["clicks"] for r in recs), "ordered": sum(r["ordered"] for r in recs),
         "shipped": sum(r["shipped"] for r in recs), "returned": sum(r["returned"] for r in recs),
         "verified_earnings_usd": round(sum(r["earnings"] for r in recs if r["kind"] in ("earnings", "tracking")), 2),
         "dates": [min(r["date"] for r in recs if r["date"]), max(r["date"] for r in recs if r["date"])]
         if any(r["date"] for r in recs) else None}
    by = {}
    for r in recs:
        if r["asin"] and r["kind"] == "earnings":
            b = by.setdefault(r["asin"], {"category": r["category"], "shipped": 0, "earnings": 0.0})
            b["shipped"] += r["shipped"] - r["returned"]
            b["earnings"] = round(b["earnings"] + r["earnings"], 2)
    s["top_products"] = sorted(by.items(), key=lambda kv: -kv[1]["earnings"])[:5]
    s["conversion"] = round(s["ordered"] / s["clicks"], 4) if s["clicks"] else None
    return s


# ---- Impact (Razer Affiliate Program), Nov 29 --------------------------------------------------------------------
# The owner exports a CSV from app.impact.com (Reports: a performance-by-day report with Clicks/Actions, or the Actions
# list with each action's Status). Column names differ between Impact reports, so the parser accepts the common ones
# and refuses anything it can't read. Only daily aggregates are stored (no action IDs, customer or order details) in
# content/revenue/impact.json. Earnings count only APPROVED actions; pending ones are shown separately.
IMPACT = ROOT / "content" / "revenue" / "impact.json"


def parse_impact(text, today=None):
    today = today or dt.date.today()
    lines = [l for l in text.splitlines() if l.strip()]
    start = next((i for i, l in enumerate(lines) if "," in l and re.search(r"\bdate\b", l, re.I)
                  and re.search(r"click|action|status|payout|earning", l, re.I)), None)
    if start is None:
        raise ValueError("not an Impact report (no header with Date + Clicks/Actions/Status/Payout)")
    rows = list(csv.DictReader(io.StringIO("\n".join(lines[start:]))))
    head = " ".join(h.strip().lower() for h in (rows[0].keys() if rows else []))
    per_action = "status" in head
    days, probs = {}, []
    for i, r in enumerate(rows, 1):
        d = _date(_col(r, "action date", "event date", "date") or "")
        if not d:
            probs.append(f"row {i}: no valid date")
            continue
        if d > today:
            probs.append(f"row {i}: date {d} is in the future")
            continue
        b = days.setdefault(d.isoformat(), {"clicks": 0, "actions": 0, "approved": 0, "pending": 0, "reversed": 0,
                                            "locked": 0, "paid": 0, "sales": 0.0, "earnings_approved": 0.0,
                                            "earnings_pending": 0.0, "earnings_locked": 0.0, "earnings_paid": 0.0})
        for k in ("locked", "paid"):  # days stored before Nov 30 lack the two newer buckets
            b.setdefault(k, 0)
            b.setdefault(f"earnings_{k}", 0.0)
        pay = _num(_col(r, "payout", "action earnings", "earnings", "commission"))
        if per_action:
            st = (_col(r, "status", "action status") or "").strip().lower()
            b["actions"] += 1
            b["sales"] = round(b["sales"] + _num(_col(r, "sale amount", "amount", "revenue")), 2)
            # Owner Nov 30: clicks, pending, approved, locked, reversed and PAID kept apart; only paid is received money.
            # "approved" stays cumulative (approved + locked + paid); locked includes paid.
            lock = _date(_col(r, "locking date", "lock date", "locked date") or "")
            paid = st.startswith(("paid", "cleared")) or bool((_col(r, "paid date", "payment date") or "").strip())
            locked = paid or st.startswith("locked") or (st.startswith("approved") and lock is not None and lock <= today)
            if st.startswith(("approved", "locked", "paid", "cleared")):
                b["approved"] += 1
                b["earnings_approved"] = round(b["earnings_approved"] + pay, 2)
                if locked:
                    b["locked"] += 1
                    b["earnings_locked"] = round(b["earnings_locked"] + pay, 2)
                if paid:
                    b["paid"] += 1
                    b["earnings_paid"] = round(b["earnings_paid"] + pay, 2)
            elif st.startswith("pending"):
                b["pending"] += 1
                b["earnings_pending"] = round(b["earnings_pending"] + pay, 2)
            elif st.startswith(("reversed", "rejected", "declined")):
                b["reversed"] += 1
            else:
                probs.append(f"row {i}: unknown status {st!r} (counted as an action only)")
        else:
            b["clicks"] += int(_num(_col(r, "clicks")))
            b["actions"] += int(_num(_col(r, "actions", "conversions")))
            b["sales"] = round(b["sales"] + _num(_col(r, "sale amount", "revenue")), 2)
    return ("actions" if per_action else "performance"), days, probs


def import_impact(path, today=None, write=True, store=None):
    raw = Path(path).read_bytes()
    fh = hashlib.sha256(raw).hexdigest()
    led = store if store is not None else _load(IMPACT)
    if fh in led["imports"]:
        raise ValueError(f"this exact report was already imported on {led['imports'][fh]['at']}")
    kind, days, probs = parse_impact(raw.decode("utf-8-sig", errors="replace"), today)
    over = [d for d in days if d in led["days"].get(kind, {})]
    led["days"].setdefault(kind, {}).update(days)  # a newer export of the same day replaces it (statuses change)
    led["imports"][fh] = {"at": dt.datetime.now(dt.timezone.utc).isoformat()[:19], "kind": kind,
                          "days": len(days), "replaced_days": len(over), "problems": probs[:20]}
    if write:
        IMPACT.parent.mkdir(parents=True, exist_ok=True)
        IMPACT.write_text(json.dumps(led, indent=1) + "\n")
    return {"kind": kind, "days": len(days), "replaced": len(over), "problems": probs}


def _load(path):
    try:
        return json.loads(Path(path).read_text())
    except (OSError, ValueError):
        return {"imports": {}, "days": {}}


def impact_summary(store=None):
    led = store if store is not None else _load(IMPACT)
    perf, acts = led.get("days", {}).get("performance", {}), led.get("days", {}).get("actions", {})
    if not perf and not acts:
        return None
    tot = lambda src, k: round(sum(v[k] for v in src.values()), 2)
    tot2 = lambda src, k: round(sum(v.get(k, 0) for v in src.values()), 2)  # buckets added Nov 30
    dates = sorted(list(perf) + list(acts))
    return {"clicks": tot(perf, "clicks") if perf else None,
            "actions": tot(acts, "actions") if acts else (tot(perf, "actions") if perf else None),
            "approved": tot(acts, "approved") if acts else None, "pending": tot(acts, "pending") if acts else None,
            "reversed": tot(acts, "reversed") if acts else None,
            "locked": tot2(acts, "locked") if acts else None, "paid": tot2(acts, "paid") if acts else None,
            "earnings_approved_usd": tot(acts, "earnings_approved") if acts else None,
            "earnings_pending_usd": tot(acts, "earnings_pending") if acts else None,
            "earnings_locked_usd": tot2(acts, "earnings_locked") if acts else None,
            "earnings_paid_usd": tot2(acts, "earnings_paid") if acts else None, "dates": [dates[0], dates[-1]]}


# ---- Dashboard snapshots, Nov 29 ----------------------------------------------------------------------------------
# What the owner reads off a network's dashboard (a screenshot) when no CSV was exported. Kept apart from imported
# reports and always labelled "dashboard snapshot". content/revenue/ is git-ignored (public repo): the durable copy is
# the owner's private Drive record.
SNAPSHOTS = ROOT / "content" / "revenue" / "snapshots.json"
SNAP_FIELDS = ("clicks", "ordered", "shipped", "earnings", "conversions", "approved", "pending")


def add_snapshot(merchant, period, values, source, as_of, path=None):
    path = Path(path or SNAPSHOTS)
    data = _load(path) if path.exists() else {}
    rows = data.setdefault("snapshots", [])
    rec = {"merchant": merchant, "period": period, "as_of": as_of, "source": source,
           **{k: v for k, v in values.items() if k in SNAP_FIELDS and v is not None}}
    if any(all(r.get(k) == rec.get(k) for k in rec) for r in rows):
        raise ValueError("this snapshot is already recorded")
    rows.append(rec)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=1) + "\n")
    return rec


def latest_snapshot(merchant, path=None):
    rows = [r for r in _load(Path(path or SNAPSHOTS)).get("snapshots", []) if r["merchant"] == merchant]
    return sorted(rows, key=lambda r: r["as_of"])[-1] if rows else None


def expenses(path=None):
    """Operating expenses kept apart from revenue (owner Dec 7): direct project costs vs shared subscriptions.
    A total is given only when every item in that group has a verified amount; otherwise None (never 0)."""
    try:
        d = json.loads(Path(path or COSTS).read_text())
    except (OSError, ValueError):
        return None
    out = {}
    for group in ("direct", "shared"):
        items = d.get(group) or []
        amounts = [it.get("amount_usd") for it in items]
        out[group] = {"items": len(items),
                      "verified": sum(1 for a in amounts if a is not None),
                      "total_usd": round(sum(amounts), 2) if items and all(a is not None for a in amounts) else None}
    return out


def site_clicks_line(store=None, now=None):
    """Dec 23 (upgrade scan round 2 DH-8): the on-page affiliate click count (live since sitelinks.AFF_COUNT_SINCE, Dec 9)
    over the last 7 complete ET days, as studio.funnel reads it. It said "the site has no click tracking". Our count of
    page views with an affiliate-link click, not Amazon's clicks, never revenue; a day not measured is never 0."""
    head = "Clicks counted on vicereplay.com itself"
    try:
        from . import funnel, webstats
        from .sitelinks import AFF_COUNT_NOTE, AFF_COUNT_SINCE
        store = store if store is not None else webstats.load()
        days = store.get("days") or {}
        end = webstats.last_complete(store, now)
        first, last = (end - dt.timedelta(days=6)).isoformat(), end.isoformat()
        sa = funnel.site_affiliate_clicks(days, first, last)
        n = sum(1 for k, d in days.items() if max(first, AFF_COUNT_SINCE) <= k <= last and d.get("complete") and "events" in d)
    except Exception as e:  # noqa: BLE001 - the report never fails on this line
        return f"{head}: unavailable ({type(e).__name__})"
    if isinstance(sa, str):
        return f"{head} ({first}..{last}): {sa}"
    return (f"{head} ({sa['days']}; {n} of 7 complete days measured" + (f"; {sa['partial']}" if sa.get("partial") else "")
            + f"): Amazon {sa['amazon']}, Razer {sa['razer']}: our count of page views with an affiliate-link click "
            f"(not Amazon's clicks, never revenue; {AFF_COUNT_NOTE}; per page: python -m studio.funnel)")


def report(now=None):
    """One line per merchant; "Not available" whenever no official export was imported (never 0 by default)."""
    na = "Not available"
    show = lambda v, money=False: na if v is None else (f"${v:,.2f}" if money else f"{v:,}")
    lines = []
    try:
        from .affiliate import merchants
        rz = merchants().get("razer", {})
    except Exception:
        rz = {}
    i = impact_summary()
    lines.append(f"Razer (Impact; site links {'ON' if rz.get('enabled') else 'OFF: ' + rz.get('status', '?')})")
    rs = latest_snapshot("razer")   # Dec 28: a Razer dashboard reading could be recorded but was never shown
    if rs:
        lines.append(f"  dashboard snapshot {rs['as_of']} ({rs['period']}; {rs['source']}): clicks {show(rs.get('clicks'))} · "
                     f"conversions {show(rs.get('conversions'))} · pending {show(rs.get('pending'))} · approved "
                     f"{show(rs.get('approved'))} · earnings {show(rs.get('earnings'), True)}")
    if not i:
        lines.append(f"  clicks {na} · conversions {na} · approved {na} · pending {na} · earnings {na} "
                     "(no Impact report imported: python -m studio.revenue import-impact <file.csv>)")
    else:
        lines.append(f"  {i['dates'][0]}..{i['dates'][1]}: clicks {show(i['clicks'])} · conversions {show(i['actions'])} · "
                     f"pending {show(i['pending'])} · approved {show(i['approved'])} · locked {show(i['locked'])} · "
                     f"reversed {show(i['reversed'])} · paid {show(i['paid'])}")
        lines.append(f"  commissions: pending {show(i['earnings_pending_usd'], True)} (not revenue) · approved "
                     f"{show(i['earnings_approved_usd'], True)} · locked {show(i['earnings_locked_usd'], True)} · "
                     f"PAID (received) {show(i['earnings_paid_usd'], True)}")
    a = summary()
    lines.append("Amazon Associates (vicereplay-20)")
    snap = latest_snapshot("amazon")
    if snap:
        lines.append(f"  dashboard snapshot {snap['as_of']} ({snap['period']}; {snap['source']}): clicks "
                     f"{show(snap.get('clicks'))} · ordered {show(snap.get('ordered'))} · shipped {show(snap.get('shipped'))}"
                     f" · earnings {show(snap.get('earnings'), True)}")
    if not a:
        lines.append(f"  imported reports: clicks {na} · ordered items {na} · shipped items {na} · returns {na} · earnings {na} "
                     "(no Associates Central CSV imported: python -m studio.revenue import <file.csv>)")
    else:
        lines.append(f"  {a['dates'][0] if a['dates'] else '?'}..{a['dates'][1] if a['dates'] else '?'}: clicks "
                     f"{show(a['clicks'])} · ordered {show(a['ordered'])} · shipped {show(a['shipped'])} · returns "
                     f"{show(a['returned'])} · verified earnings {show(a['verified_earnings_usd'], True)}")
    lines.append(site_clicks_line(now=now))   # Dec 23 (upgrade scan round 2 DH-8): was "the site has no click tracking"
    e = expenses()
    lines.append("Operating expenses (kept apart from revenue; content/monetization/operating-costs.json)")
    if not e:
        lines.append(f"  {na} (no expenses register)")
    else:
        for group, label in (("direct", "direct project costs"), ("shared", "shared subscriptions (not allocated)")):
            g = e[group]
            lines.append(f"  {label}: {g['verified']}/{g['items']} amounts verified · total "
                         f"{show(g['total_usd'], True) if g['total_usd'] is not None else na}")
        lines.append("  net profit: not reported (needs verified revenue and every expense for the same period)")
    return "\n".join(lines)


def main(argv=None):
    ap = argparse.ArgumentParser(prog="python -m studio.revenue")
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("import")
    p.add_argument("file")
    sub.add_parser("summary")
    pi = sub.add_parser("import-impact")
    pi.add_argument("file")
    sub.add_parser("report")
    sn = sub.add_parser("snapshot", help="record numbers read off a network dashboard (no CSV)")
    sn.add_argument("merchant", choices=["amazon", "razer"])
    sn.add_argument("--period", required=True)
    sn.add_argument("--as-of", required=True)
    sn.add_argument("--source", required=True)
    for f in SNAP_FIELDS:
        sn.add_argument("--" + f, type=float)
    a = ap.parse_args(argv)
    if a.cmd == "snapshot":
        vals = {f: (int(getattr(a, f)) if f != "earnings" and getattr(a, f) is not None else getattr(a, f))
                for f in SNAP_FIELDS}
        try:
            print("recorded:", add_snapshot(a.merchant, a.period, vals, a.source, a.as_of))
        except ValueError as e:
            print("NOT RECORDED:", e)
        return
    if a.cmd == "import-impact":
        try:
            r = import_impact(a.file)
        except ValueError as e:
            print(f"NOT IMPORTED: {e}")
            sys.exit(1)
        print(f"imported Impact {r['kind']} report: {r['days']} days ({r['replaced']} replaced an earlier export)")
        for pr in r["problems"][:10]:
            print("  ! " + pr)
        return
    if a.cmd == "report":
        print(report())
        return
    if a.cmd == "import":
        try:
            r = import_file(a.file)
        except ValueError as e:
            print(f"NOT IMPORTED: {e}")
            sys.exit(1)
        print(f"imported {r['kind']} report: {r['added']} new rows, {r['duplicates']} already in the ledger")
        for pr in r["problems"][:10]:
            print("  ! " + pr)
        return
    s = summary()
    if not s:
        print("affiliate revenue: unavailable (no Associates Central report imported yet)")
        return
    print(json.dumps(s, indent=1))


if __name__ == "__main__":
    main()
