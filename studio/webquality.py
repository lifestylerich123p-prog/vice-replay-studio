"""Which website counts are probably machines, not viewers (owner Nov 29, "Promotional performance and continuous
learning" #2: "separate owner testing where practical"; measurement validation after the Nov 29 finding).

Found Nov 29 in Cloudflare's minute data: every counted link was opened within the minute it went live: Shorts'
/v/ links at their publish minute (8:00 AM / 6:00 PM ET), the channel links the minute the description changed, the
promo links the minute each promo posted, the Instagram bio link in a 6-view burst across phones and desktops, US and
Sweden, the minute the bio changed. Platforms check new links automatically (YouTube/Google, Meta) with real browsers,
so Cloudflare doesn't flag them as bots. These views are real page loads, but not people.

Rules (each flag says which one fired; every result keeps the raw number next to the filtered one):
  placement   within 5 minutes after a recorded placement of that link (content/learn/campaign-placements.json) or a
              recorded post (promo posts, Instagram posts)
  publish     a Short's /v/<slug>/ link within 5 minutes after a publishing slot (EN 8:00 / 18:00, ES 12:30 / 19:00 ET)
  burst       3+ views of one path within 2 minutes from 2+ different device/country/browser combinations, or
              2+ views of one path in one minute from the same desktop browser
Heuristics, so results are "likely automated", never certain; a human who happens to tap in those minutes is lost.

    python -m studio.webquality            # flagged rows of the stored days, with reasons
"""
import datetime as dt
import json
from pathlib import Path
from zoneinfo import ZoneInfo

from . import webstats

ROOT = Path(__file__).resolve().parent.parent
LEARN = ROOT / "content" / "learn"
ET = ZoneInfo("America/New_York")
SLOTS = None  # None = every daily time in config/channel.json (routine, How-To, without GTA 6); tests may set their own
WINDOW = dt.timedelta(minutes=5)


def _t(s):
    return dt.datetime.fromisoformat(str(s).replace("Z", "+00:00"))


def known_events():
    """(path or None, time UTC, what, referrer groups) for recorded placements and posts. path None = an arrival from
    the posting platform's own family (an Instagram post explains Meta's checks, never YouTube's)."""
    out = []
    pl = LEARN / "campaign-placements.json"
    for p in (json.loads(pl.read_text()) if pl.exists() else []):
        for path in p["paths"]:
            out.append((path, _t(p["placed_utc"]), f"placement {p['id']}", None))
    pt = LEARN / "promo-tracking.json"
    for k, p in (json.loads(pt.read_text()).get("posts", {}) if pt.exists() else {}).items():
        if p.get("posted_at"):
            fam = {"instagram": ("Facebook", "Instagram"), "youtube": ("YouTube",), "tiktok": ("TikTok",)}.get(k.split("-")[0], ())
            out.append((None, _t(p["posted_at"]), f"post {k}", fam))
    q = LEARN / "reels_queue.json"
    for i in (json.loads(q.read_text()) if q.exists() else []):
        if str(i.get("posted", "")).startswith("http") and i.get("posted_at"):
            try:
                out.append((None, dt.datetime.fromisoformat(i["posted_at"][:16]).replace(tzinfo=ET).astimezone(dt.timezone.utc),
                            "instagram post", ("Facebook", "Instagram")))
            except ValueError:
                pass
    return out


def _link(row):
    """The counted link a minute row belongs to: the /v/ or typed path requested, else the one it came from."""
    path, ref_path = row[1], row[3]
    if path.startswith("/v/") or path in webstats.typed_paths():
        return path
    if ref_path.startswith("/v/") or ref_path in webstats.typed_paths():
        return ref_path
    return None


def _slots():
    """{lang: ((hour, minute), ...)}: a wave of views minutes after a Short went public is likely YouTube's own check.
    Dec 25: read from the config; the fixed list knew neither the How-To times nor the 9:00 PM one."""
    if SLOTS is not None:
        return SLOTS
    from . import approvals
    out = {}
    for lang in ("en", "es"):
        cfg = approvals.auto_cfg(f"youtube-{lang}")
        times = [dt.datetime.strptime(str(t).strip().upper(), "%I:%M %p")
                 for t in dict.fromkeys(list(cfg["slots"]) + list(cfg.get("howto_slots") or []) + list(cfg.get("lane_slots") or []))]
        out[lang] = tuple((t.hour, t.minute) for t in times)
    return out


def _slot_hit(t):
    et = t.astimezone(ET)
    for lang, slots in _slots().items():
        for h, m in slots:
            s = et.replace(hour=h, minute=m, second=0, microsecond=0)
            if s <= et <= s + WINDOW:
                return lang
    return None


def classify(rows, events=None):
    """rows: stored minute rows. Returns {row index: reason} for likely automated views."""
    events = known_events() if events is None else events
    flags = {}
    for i, r in enumerate(rows):
        t, link = _t(r[0]), _link(r)
        group = webstats.ref_group(r[2])
        for path, when, what, fam in events:
            if when.replace(second=0) <= t <= when + WINDOW and ((path and link == path) or (path is None and group in (fam or ()))):
                flags[i] = what
                break
        if i not in flags and link and link.startswith("/v/") and not link.startswith(("/v/channel-", "/v/canal-es-", "/v/test-", "/v/ig/", "/v/tt/")):
            if _slot_hit(t):
                flags[i] = f"publish slot ({_slot_hit(t)})"
    # bursts per (link or path)
    by = {}
    for i, r in enumerate(rows):
        by.setdefault(_link(r) or r[1], []).append(i)
    for key, idx in by.items():
        idx.sort(key=lambda i: rows[i][0])
        for a in idx:
            t0 = _t(rows[a][0])
            near = [b for b in idx if t0 <= _t(rows[b][0]) <= t0 + dt.timedelta(minutes=2)]
            views = sum(rows[b][8] for b in near)
            agents = {(rows[b][4], rows[b][5], rows[b][6], rows[b][7]) for b in near}
            same_min_desktop = rows[a][8] >= 2 and rows[a][6] == "desktop"
            if (views >= 3 and len(agents) >= 2) or same_min_desktop:
                for b in (near if not same_min_desktop else [a]):
                    flags.setdefault(b, "burst")
    return flags


def split(rows, events=None):
    """(raw views, likely automated views, reasons) for a list of minute rows."""
    f = classify(rows, events)
    auto = sum(rows[i][8] for i in f)
    return sum(r[8] for r in rows), auto, f


def link_clicks(store, path, start, end, events=None):
    """Clicks on one counted link in [start, end): per minute the larger of the redirect page's own views and the
    arrivals it sent (the redirect often leaves before the counter loads, so its own views undercount)."""
    rows = [r for d in store["days"].values() for r in d.get("minutes", []) if start <= _t(r[0]) < end and _link(r) == path]
    flags = classify(rows, events)
    per_min, auto_min = {}, {}
    for i, r in enumerate(rows):
        kind = "redirect" if r[1] == path else "arrival"
        bucket = auto_min if i in flags else per_min
        m = bucket.setdefault(r[0], {"redirect": 0, "arrival": 0})
        m[kind] += r[8]
    human = sum(max(v.values()) for v in per_min.values())
    auto = sum(max(v.values()) for v in auto_min.values())
    return {"clicks": human + auto, "likely_automated": auto, "likely_human": human,
            "reasons": sorted({flags[i] for i in flags})}


def main():
    store = webstats.load()
    rows = [r for d in store["days"].values() for r in d.get("minutes", [])]
    raw, auto, f = split(rows)
    for i in sorted(f):
        r = rows[i]
        print(f"{r[0][5:16]} {r[8]} {r[1][:34]:34} from {r[2] or 'direct'}{(' ' + r[3]) if r[3] else ''} | {r[4]} {r[5]} {r[6]} {r[7]} -> {f[i]}")
    print(f"minute rows: {raw} page views, {auto} likely automated ({auto / raw:.0%})" if raw else "no minute rows")


if __name__ == "__main__":
    main()
