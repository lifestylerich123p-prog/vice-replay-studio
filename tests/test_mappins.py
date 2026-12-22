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


def _pin_centre(im):
    """Mean position of the exact-pink pin pixels (disc + ring; the map itself has no exact brand pink)."""
    import numpy as np
    from studio import brand
    a = np.asarray(im)
    ys, xs = np.nonzero(np.all(a == np.array(brand.PINK, np.uint8), axis=2))
    return xs.mean(), ys.mean()


def test_final_pin_stays_above_the_captions_on_a_short():
    """Dec 22 (audit RV-1): Mile Zero (ES Short, LUGAR #52) ended at 66% of the frame and 'AL OESTE DE' covered the pin
    and its number; Toros in Southside (63%) and Jason's house in Key Lento (61%) sat in the caption band too. Captions
    span ~65-70% of a Short: the finished pin now sits at or above 55-58%."""
    from studio import charts
    w, h = 540, 960
    for at, dy in (("Mile Zero Air Station", -0.02), ("Southside", 0), ("Key Lento", 0)):
        spec = {"type": "map", "at": at, "dy": dy, "label": "x", "n": 1, "_dur": 2.0}
        _, py = _pin_centre(charts.map_frame(None, spec, 1.9, w, h))
        assert py / h <= 0.58, (at, py / h)
        assert charts.pin_under_captions(spec, w, h) is None
    # a 16:9 video keeps its framing (no captions band rule there)
    _, py = _pin_centre(charts.map_frame(None, {"type": "map", "at": "Vice City", "n": 1, "_dur": 2.0}, 1.9, 960, 540))
    assert abs(py / 540 - 0.5) < 0.05
    # a spot the view can't lift (Abismo Key, on the map's south edge) is reported, so its card drops the captions
    assert charts.pin_under_captions({"type": "map", "at": "Abismo Key"}) > charts.PIN_MAX_V
    assert charts.pin_under_captions({"type": "map", "at": "Vice City"}) is None
    assert charts.pin_under_captions({"type": "kinetic"}) is None
    # a steps stop far below the captions (Abismo Key at ~91%) isn't under them; a stop in the band is reported
    low = {"type": "map", "style": "steps", "steps": [{"at": "Balsero"}, {"at": "Riquezas Keys"}, {"at": "Abismo Key"}]}
    assert charts.pin_under_captions(low) is None
    golf = {"type": "map", "style": "steps", "to": 0.5, "steps": [{"at": "Leaf Links"}, {"at": "Mount Hailes Country Club"}]}
    assert charts.PIN_MAX_V < charts.pin_under_captions(golf) < charts.CAPTION_BAND_V[1]


def test_steps_card_stays_inside_the_printed_map_and_labels_avoid_other_pins(monkeypatch):
    """Dec 22 (audit RV-3): a state-wide steps card (3-lugares-secretos-es cover) widened to the whole poster and showed
    its white border with the grid ruler digits; 'Dexter' was drawn over pin 2's ring."""
    import numpy as np
    from studio import charts
    boxes = []
    real = mappins._place_label
    monkeypatch.setattr(mappins, "_place_label", lambda *a, **k: boxes.append(real(*a, **k)) or boxes[-1])
    w, h = 1080, 1920  # pins and labels have a fixed pixel size: check them at the real Short size
    spec = {"type": "map", "style": "steps", "_dur": 4.0, "steps": [{"at": "Washington Island", "label": "Dexter"},
            {"at": "Belville", "label": "Casa de 2021"}, {"at": "Port Gellhorn", "label": "Sombrero de Arthur"}]}
    a = np.asarray(charts.map_frame(None, spec, 60.0, w, h)).astype(float)
    band = int(h * 0.02)
    assert a[:band].mean() < 225 and a[-band:].mean() < 225  # no white poster border (it measured ~240)
    pins = charts.final_pins(spec, w, h)
    ring = 26 * 1.6 * 1.9
    assert len(boxes) == 3
    for i, b in enumerate(boxes):
        for j, (x, y) in enumerate(pins):
            if j != i:
                assert b[2] < x - ring or b[0] > x + ring or b[3] < y - ring or b[1] > y + ring, (i, j)


def test_fallback_poster_keeps_the_same_framing_and_no_border(monkeypatch):
    """Dec 22 (audit RV-6): with only the 2900 px poster (HD download failed) the HD pixel boxes let the white border
    and ruler digits into the bottom of the Mile Zero card. The geometry now scales with the image."""
    import numpy as np
    from PIL import Image
    from studio import charts
    poster = Image.open(mappins.MAP).convert("RGB")
    monkeypatch.setitem(charts._MAP, "img", poster)
    w, h = 540, 960
    spec = {"type": "map", "at": "Mile Zero Air Station", "dy": -0.02, "n": 1, "_dur": 2.0}
    a = np.asarray(charts.map_frame(None, spec, 1.9, w, h)).astype(float)
    assert a[-int(h * 0.05):].mean() < 225  # the border measured ~250 there
    _, py = _pin_centre(Image.fromarray(a.astype("uint8")))
    assert py / h <= 0.58
    # a video render never uses the poster silently; one deliberate low-resolution render can allow it
    with pytest.raises(RuntimeError):
        charts.load_map(strict=True)
    monkeypatch.setenv("VR_MAP_POSTER_OK", "1")
    assert charts.load_map(strict=True) is poster
    assert charts.load_map() is poster  # non-video callers (tests, site tools) keep the fallback


def test_map_identity_names_hd_or_fallback(monkeypatch, tmp_path):
    """Dec 22 (audit RV-6): the resume key includes which map was used, so a fallback card is never reused."""
    from studio import make_video as mv
    monkeypatch.setattr(mappins, "HD_MAP", tmp_path / "missing.jpg")
    fallback = mappins.map_identity()
    assert fallback.startswith("poster:")
    seg = {"text": "x", "chart": {"type": "map", "at": "Key Lento"}}
    k1 = mv.segment_key(0, seg, 1080, 1920, True, [], "af_heart", "+8%")
    hd = tmp_path / "hd.jpg"
    hd.write_bytes(b"x" * 10)
    monkeypatch.setattr(mappins, "HD_MAP", hd)
    assert mappins.map_identity() == "hd:10"
    assert mv.segment_key(0, seg, 1080, 1920, True, [], "af_heart", "+8%") != k1
