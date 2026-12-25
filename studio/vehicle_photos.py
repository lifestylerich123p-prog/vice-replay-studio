"""A card or line that names a specific vehicle never plays over a photo of a DIFFERENT vehicle.

Why (lesson L-named-vehicle-wrong-photo): two independent reviews of the vehicles long guide (Dec 8) failed renders
for the same mistake. Review 2: the "'64 MAMBA GT FOR RANDY" card sat on a photo of an off-road truck. Review 4: the
opening card and narration named the Mamba GT for 14 seconds over a close-up of a different, specific car. A viewer
takes the car on screen for the car the video tells them to steal. There is no official Mamba GT picture, so a card
naming it needs a background with no specific vehicle (a skyline), or the exact car's official screenshot.

    python -m studio.vehicle_photos episodes/<slug>.json      # one line per problem, exit 1 when any

Used by studio/longform.py (a blocker in the long-form gate). Backgrounds come from the card's explicit "bg"
("photo:media/official/<file>"), the segment's own "media", or, for photos the renderer picked itself, the photos
recorded in output/<slug>/work/seg_NN.resume.json. A card whose background isn't known yet (not rendered) is skipped:
the gate also requires a current render.
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

# Official photos that show one known model (file-name prefix -> model key).
KNOWN = [("car-grotti-cheetah", "cheetah"), ("car-vapid-stanier", "stanier"),
         ("vintage-vice-city-pack-vapid-stanier", "stanier"), ("car-squalo", "squalo"), ("car-vapid-ganado", "ganado"),
         ("car-vapid-buggy", "buggy"), ("car-canis-one-eyed-willie", "willie"), ("car-electric-fang", "fang")]
# Photos of one or more vehicles whose model isn't recorded: never behind a line that names a model.
UNKNOWN = ("car-", "wyman-car-collection", "rideout-customs", "safehouse-vehicles")
# "ganado" alone is Spanish for "won" ("has ganado el trofeo") or "cattle", so that car needs its make.
EXTRA = {"ganado": r"\bvapid ganado\b", "willie": r"one[- ]eyed willie", "fang": r"electric fang"}


def models():
    """Model key -> regex: every vehicle on the site's vehicle records (site/vehicles.json: "'64 Declasse Mamba GT" ->
    key "mamba") plus the models we hold photos of."""
    out = dict(EXTRA)
    try:
        vehicles = json.loads((ROOT / "site" / "vehicles.json").read_text(encoding="utf-8")).get("vehicles", [])
    except (OSError, ValueError):
        vehicles = []
    for v in vehicles:
        words = re.sub(r"^'\d\d\s+", "", v.get("name", "")).split()
        model = words[1:] if len(words) > 1 else words  # drop the make: "Declasse Mamba GT" -> "Mamba GT"
        if model:
            key = model[0].lower()
            out.setdefault(key, r"\b" + re.escape(key) + r"\b")
    for _, key in KNOWN:
        out.setdefault(key, r"\b" + re.escape(key) + r"\b")
    return out


def named(text, table=None):
    """The vehicle model keys a piece of text names."""
    t = (text or "").lower()
    return {k for k, rx in (table or models()).items() if re.search(rx, t)}


def photo_model(path):
    """What vehicle a background shows: a model key, "another vehicle" (a car photo of an unrecorded model) or None
    (no specific vehicle: skylines, places, the map)."""
    stem = Path(str(path).replace("photo:", "")).stem
    for prefix, key in KNOWN:
        if stem.startswith(prefix):
            return key
    if stem.startswith(UNKNOWN):
        return "another vehicle"
    return None


def _strings(x, skip=("bg", "seed", "type", "sub_in_card", "good", "pink")):
    if isinstance(x, str):
        yield x
    elif isinstance(x, dict):
        for k, v in x.items():
            if k not in skip:
                yield from _strings(v, skip)
    elif isinstance(x, (list, tuple)):
        for v in x:
            yield from _strings(v, skip)


def backgrounds(seg, i, work=None):
    """The pictures behind segment i, as far as they're known."""
    out = []
    bg = (seg.get("chart") or {}).get("bg") or seg.get("bg")
    if isinstance(bg, str) and bg.startswith("photo:"):
        out.append(bg[len("photo:"):])
    media = seg.get("media")
    if isinstance(media, str):
        out.append(media)
    elif isinstance(media, list):
        out += [m for m in media if isinstance(m, str)]
    if work is not None:
        try:
            rec = json.loads((Path(work) / f"seg_{i:02d}.resume.json").read_text())
            out += [p for p in rec.get("photos", []) if p not in out]
        except (OSError, ValueError):
            pass
    return out


def problems(ep, slug=None):
    """One line per card that names a vehicle over a picture of a different one."""
    slug = slug or ep.get("slug")
    work = ROOT / "output" / slug / "work" if slug else None
    table = models()
    out = []
    for i, seg in enumerate(ep.get("segments", [])):
        text = " ".join(_strings([seg.get("text"), seg.get("headline"), seg.get("chart")]))
        names = named(text, table)
        if not names:
            continue
        for pic in backgrounds(seg, i, work):
            shows = photo_model(pic)
            if shows and shows not in names:
                out.append(f"seg {i}: names {', '.join(sorted(names))} but plays over {Path(pic).name} "
                           f"({shows}): use that exact car's official photo or a background with no specific vehicle")
    return out


def main(argv=None):
    argv = argv if argv is not None else sys.argv[1:]
    if not argv:
        print(__doc__.strip().splitlines()[0])
        return 2
    bad = 0
    for p in argv:
        ep = json.loads(Path(p).read_text(encoding="utf-8"))
        found = problems(ep, ep.get("slug") or Path(p).stem)
        for line in found:
            print(f"{Path(p).stem}: {line}")
        if not found:
            print(f"{Path(p).stem}: OK (no named vehicle over a different vehicle's photo)")
        bad += bool(found)
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
