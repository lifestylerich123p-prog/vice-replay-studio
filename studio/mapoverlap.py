"""Map pins that still overlap at the closest zoom (Dec 23, owner approval 'APPROVE ANY CHANGE THAT WILL HELP THE CHANNEL',
docs/proposals/map-overlap-INVESTIGATION.md options B + C).

The interactive map (site/assets/vr-map-v2.js) never moves a pin: a tap on crowded pins zooms in (up to zoom 6), and
from zoom 4 pins still closer than CROWD_PX open a "pins here" chooser. Pins that share (almost) the same printed
label never separate, even at zoom 6: the chooser is the only way to tap them. This module computes each pin's shown
position exactly as the site build does (tools/site_guides.py calls display_xy) and lists the pairs that still overlap
at MAX_ZOOM, so a new overlap shows up at build time and in tests/test_map_overlap.py instead of on a phone.

    python -m studio.mapoverlap          # pairs closer than 24 px at zoom 6 (KNOWN = the chooser handles them)
"""
import json
import math
import re
from pathlib import Path

from . import mappins

ROOT = Path(__file__).resolve().parent.parent
PINS = ROOT / "site" / "map-pins.json"
W, H = 5775, 7900        # the HD map the site tiles (vr-map-v2.js D.w / D.h); pin positions are 0-1 fractions of it
NATIVE_ZOOM = 5          # map pixels = 1:1 at zoom 5 (vr-map-v2.js Z); each zoom level doubles distances
MAX_ZOOM = 6             # vr-map-v2.js maxZoom
CROWD_PX = 24            # vr-map-v2.js CROWD: pins closer than this on screen count as one crowded spot
# Pins with the same sourced position (both pinned at the printed district label, no finer source yet): no zoom
# separates them, so the "pins here" chooser opens them. A pin given a finer SOURCED position leaves this list; a new
# pair fails tests/test_map_overlap.py until it gets one or is added here knowingly (never a made-up display offset:
# the positions also feed thumbnails, Instagram cards and the fact registry).
KNOWN = {
    frozenset({"rideout-customs", "silent-hill-hotel-marbelle-hotel"}),      # both at "Crosstown" (Dec 7 investigation)
    frozenset({"the-npc-who-knows-its-a-game", "ocelot-jugular"}),           # both at "Belville"
}


def display_xy(p):
    """(x, y) as 0-1 map fractions where the site shows pin p (site/map-pins.json entry): its place or grid cell,
    lifted just above a printed place name unless it carries its own display offset (dx/dy), rounded like the build."""
    x, y = mappins.where(p["at"])
    if "dx" not in p and "dy" not in p and str(p["at"]).lower() in {k.lower() for k in mappins.PLACES}:
        y -= 0.009  # just above the printed place name, so the pin doesn't cover it
    return round(x + p.get("dx", 0), 4), round(y + p.get("dy", 0), 4)


def _pin_id(p):  # the permanent pin id, as tools/site_guides.py pin_meta() makes it
    return p.get("id") or re.sub(r"[^a-z0-9]+", "-", p["en"]["t"].lower().replace("'", "")).strip("-")


def points(src=None):
    """[{n, id, x, y}] for every pin in map order (n = the number shown on the map)."""
    src = src if src is not None else json.loads(PINS.read_text())
    out = []
    for n, p in enumerate(src["pins"], 1):
        x, y = display_xy(p)
        out.append({"n": n, "id": _pin_id(p), "x": x, "y": y})
    return out


def distance_px(a, b, zoom=MAX_ZOOM):
    """Screen distance in CSS px between two pins' centres at a map zoom."""
    return math.hypot((a["x"] - b["x"]) * W, (a["y"] - b["y"]) * H) * 2 ** (zoom - NATIVE_ZOOM)


def overlaps(pts=None, zoom=MAX_ZOOM, px=CROWD_PX):
    """Pairs of pins whose centres are closer than px at the zoom: [(a, b, distance)], by pin number."""
    pts = pts if pts is not None else points()
    out = []
    for i, a in enumerate(pts):
        for b in pts[i + 1:]:
            d = distance_px(a, b, zoom)
            if d < px:
                out.append((a, b, round(d, 1)))
    return out


def report(pts=None):
    """{"known": [...], "new": [...], "stale": [...]}: overlapping pairs at MAX_ZOOM split by the KNOWN list, plus KNOWN
    pairs that no longer overlap (a pin got a finer position: remove it from KNOWN)."""
    pts = pts if pts is not None else points()
    pairs = overlaps(pts)
    seen = {frozenset({a["id"], b["id"]}) for a, b, _ in pairs}
    ids = {p["id"] for p in pts}
    return {"known": [(a, b, d) for a, b, d in pairs if frozenset({a["id"], b["id"]}) in KNOWN],
            "new": [(a, b, d) for a, b, d in pairs if frozenset({a["id"], b["id"]}) not in KNOWN],
            "stale": sorted(sorted(k) for k in KNOWN if k not in seen and k <= ids)}


def summary(pts=None):
    """One line for the site build."""
    r = report(pts)
    fmt = lambda xs: ", ".join(f"#{a['n']}/#{b['n']}" for a, b, _ in xs)
    line = f"map pins overlapping at zoom {MAX_ZOOM}: {len(r['known'])} known (the 'pins here' chooser opens them: {fmt(r['known']) or '-'})"
    if r["new"]:
        line += f"; NEW: {fmt(r['new'])} (give one a sourced position or add it to studio/mapoverlap.py KNOWN)"
    if r["stale"]:
        line += f"; no longer overlapping, remove from KNOWN: {r['stale']}"
    return line


def main():
    r = report()
    for k in ("known", "new"):
        for a, b, d in r[k]:
            print(f"{k.upper():5} #{a['n']} {a['id']} / #{b['n']} {b['id']}: {d} px at zoom {MAX_ZOOM}")
    for s in r["stale"]:
        print("STALE", " / ".join(s), "(no longer overlap: remove from KNOWN)")
    print(summary())
    return 1 if r["new"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
