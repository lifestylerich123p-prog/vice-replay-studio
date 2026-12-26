"""Dec 26: nine pins of the website map stood in the water (four Key Lento shops in the open sea), because their offsets
were read by eye. Every pin of a place on land must stand on land on Rockstar's official map."""
import json
from pathlib import Path

import pytest

from studio import mapoverlap, mappins

ROOT = Path(__file__).resolve().parent.parent
IN_THE_WATER = {"cool-dog-on-a-jet-ski",               # these really are out on the water: a dog on a jet ski,
                "borrachero-sound", "riquezas-keys"}   # a bay, and the water between small keys (names on the map)


def _sea(im, x, y):
    """True when the pin's whole spot (about 40 m around it) has the map's water colour."""
    w, h = im.size
    step = max(1, w // 1450)
    px = [im.getpixel((min(w - 1, max(0, int(x * w) + i * step)), min(h - 1, max(0, int(y * h) + j * step))))
          for i in (-1, 0, 1) for j in (-1, 0, 1)]
    return sum(r < 115 and g > 200 and b > 180 for r, g, b in px) >= 8


@pytest.fixture(scope="module")
def poster():
    if not mappins.MAP.exists():
        pytest.skip("official map picture not in this checkout")
    from PIL import Image
    return Image.open(mappins.MAP).convert("RGB")


def test_every_place_on_land_is_pinned_on_land(poster):
    pins = json.loads((ROOT / "site/map-pins.json").read_text())
    pins = pins["pins"] if isinstance(pins, dict) else pins
    wet = [p["id"] for p in pins if p["id"] not in IN_THE_WATER and _sea(poster, *mapoverlap.display_xy(p))]
    assert not wet, f"pins in the water: {wet} (check the source, then correct dx/dy in site/map-pins.json)"


def test_the_check_sees_the_old_mistake(poster):
    assert _sea(poster, *mapoverlap.display_xy({"at": "Key Lento", "dx": 0.012, "dy": 0.006}))  # where the mod shop was
    assert not _sea(poster, *mapoverlap.display_xy({"at": "Key Lento", "dx": 0.0005, "dy": -0.0021}))
