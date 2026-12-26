"""The website's still map pictures, made from the same pins as the interactive map (site/map-pins.json), so the
pictures, the interactive map and the easter eggs guide never disagree (Nov 24, 2026: the old pictures had the UFO
on a spot read from a label that isn't on Rockstar's map).

    python tools/map_pictures.py      # -> <site>/img/maps/*.jpg + their sizes in the easter eggs guide

Uses Rockstar's official HD Leonida poster (studio.mappins); every picture credits Rockstar.
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from studio import mappins  # noqa: E402

SITE = ROOT.parent / "vicereplay-site"
OUT = SITE / "img" / "maps"
# The easter eggs guide's set, in its numbering: (pin title in map-pins.json, short label, label side)
EGGS = [("Egg tower", "Egg tower", None), ("UFO abduction", "UFO · after 2 AM", None), ("Skunk Ape", "Skunk Ape", None),
        ("Dexter's apartment", "Dexter's apartment", None), ("Giant crab", "Giant crab", "left"),
        ("Cool Dog on a jet ski", "Cool Dog", "left"), ("Paul Walker's car", "Paul Walker's car", "left"),
        ("The NPC who knows it's a game", "Self-aware NPC", None), ("Arthur Morgan's hat", "Arthur Morgan's hat", None),
        ("A Red Dead book", "Red Dead book", None), ("Tommy Vercetti's portal", "Tommy Vercetti portal", None),
        # Nov 26: the week's new finds (owner "GO": every map Short's spot is on the site)
        ("The Backrooms", "Backrooms", None), ("Silent Hill hotel (Marbelle Hotel)", "Silent Hill hotel", None),
        ("Ninja Turtles easter egg", "Ninja Turtles", "left"), ("Ghost ship (St. Lucia Lighthouse)", "Ghost ship", None)]
PICTURES = [  # file, pins (EGGS numbers), crop, width
    ("gta-6-easter-eggs-map.jpg", list(range(1, 16)), "pins", 1800),
    ("gta-6-secrets-north-hd.jpg", [2, 8, 9, 10, 12, 14, 15], "pins", 2000),
    ("gta-6-secrets-vice-city-hd.jpg", [4, 7, 13], "Vice City", 2000),
    ("gta-6-secrets-south-hd.jpg", [1, 3, 5, 6, 11], "pins", 2000),
]


def pins_by_title():
    src = json.loads((ROOT / "site" / "map-pins.json").read_text())
    return {p["en"]["t"]: p for p in src["pins"]}


def pin_at(p):
    x, y = mappins.where(p["at"])
    if "dx" in p or "dy" in p:
        return (x + p.get("dx", 0), y + p.get("dy", 0))
    return (x, y - 0.009)  # same rule as the interactive map: just above the printed name


def build(out_dir=None, guide=None):
    """Draws the pictures and puts their new sizes in the guide. The guide's own words stay as they are: they were
    corrected by hand after the pins were written (Dec 26: a rebuild would have put the older sentences back)."""
    from PIL import Image
    by = pins_by_title()
    eggs = [(n, by[t], label, side) for n, (t, label, side) in enumerate(EGGS, 1)]
    out_dir = Path(out_dir or OUT)
    out_dir.mkdir(parents=True, exist_ok=True)
    gpath = Path(guide or ROOT / "site" / "guides" / "gta-6-easter-eggs.json")
    g = json.loads(gpath.read_text())
    for name, nums, crop, width in PICTURES:
        pins = [{"n": n, "at": pin_at(p), "label": label, "side": side} for n, p, label, side in eggs if n in nums]
        overview = name == "gta-6-easter-eggs-map.jpg"  # numbers only (the list below names them), big enough for a phone
        out = mappins.pinned_map(pins, out_dir / name, crop=crop, width=width, scale=2.6 if overview else 1.9,
                                 labels=False, legend=not overview)
        w, h = Image.open(out).size
        for s in g["sections"]:
            s[1] = set_size(s[1], name, w, h)
    gpath.write_text(json.dumps(g, indent=1, ensure_ascii=False))
    return [p[0] for p in PICTURES]


def set_size(section, name, w, h):
    return re.sub(rf'(<img src="/img/maps/{re.escape(name)}") width="\d+" height="\d+"',
                  rf'\1 width="{w}" height="{h}"', section)


if __name__ == "__main__":
    print(build())
