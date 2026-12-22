import pytest
from studio import mappins


def test_places_and_grid_cells():
    x, y = mappins.where("Vice City")
    assert 0.6 < x < 0.75 and 0.45 < y < 0.6
    gx, gy = mappins.where("g7")
    assert abs(gx - x) < 0.08 and abs(gy - y) < 0.05  # Vice City sits in grid cell G7 on Rockstar's map
    with pytest.raises(KeyError):
        mappins.where("Los Santos")


def test_map_card_zooms_to_the_pin():
    from studio import charts
    spec = {"type": "map", "at": "Kelly County", "label": "UFO", "n": 1, "_dur": 2.0}
    first = charts.map_frame(None, spec, 0.0, 108, 192)
    last = charts.map_frame(None, spec, 1.9, 108, 192)
    assert first.size == last.size == (108, 192) and first.tobytes() != last.tobytes()


def test_a_label_that_fits_on_neither_side_never_covers_the_pin():
    """Dec 22 (daily run, ES early-helicopter): 'Muelle del helicóptero' next to a pin mid-frame was squeezed into the
    frame on top of the pin and hid the second digit of '51'. It now sits above the pin."""
    from PIL import Image, ImageDraw
    w, h, x, y = 1080, 1920, 520, 1000
    im = Image.new("RGB", (w, h), (0, 200, 0))
    d = ImageDraw.Draw(im)
    mappins._pin(d, x, y, "51", 1.9)
    pin = im.crop((x - 45, y - 45, x + 45, y + 45)).tobytes()
    mappins._label(d, x, y, "Muelle del helicóptero", 1.6, w)
    assert im.crop((x - 45, y - 45, x + 45, y + 45)).tobytes() == pin  # pin and number untouched
    # the label is drawn (above the pin), inside the frame
    above = im.crop((0, y - 62 * 1.6 - 30, w, y - 62 * 1.6 + 30))
    assert (13, 7, 23) in {c for _, c in above.getcolors(1 << 20)}
    # a pin in the top third of a Short gets its label below it (clear of the headline and the series badge)
    im3 = Image.new("RGB", (w, h), (0, 200, 0)); d3 = ImageDraw.Draw(im3)
    mappins._pin(d3, x, 520, "7", 1.9)
    pin3 = im3.crop((x - 45, 520 - 45, x + 45, 520 + 45)).tobytes()
    mappins._label(d3, x, 520, "Muelle del helicóptero", 1.6, w)
    assert im3.crop((x - 45, 520 - 45, x + 45, 520 + 45)).tobytes() == pin3
    assert (13, 7, 23) in {c for _, c in im3.crop((0, 520 + 70, w, 520 + 130)).getcolors(1 << 20)}
    assert (13, 7, 23) not in {c for _, c in im3.crop((0, 0, w, 520 - 60)).getcolors(1 << 20)}
    # a short label still goes to the right of the pin, as before
    im2 = Image.new("RGB", (w, h), (0, 200, 0)); d2 = ImageDraw.Draw(im2)
    mappins._label(d2, x, y, "Helicopter dock", 1.6, w)
    assert im2.getpixel((int(x + 40 * 1.6 + 20), y)) == (13, 7, 23)
