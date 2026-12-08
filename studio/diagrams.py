"""Original how-to diagrams drawn by us (owner Dec 7 handoff review, HR4: "Develop an alternative original
diagram-based version if it can deliver equivalent educational value without misrepresenting the installation or
violating licensing requirements").

Plain shapes in the channel's neon colours: no photos, no manufacturer logos, no product trade dress, no game images.
Every picture carries an ILLUSTRATION tag. The steps come only from the manufacturer's own instructions (the episode's
claims ledger). Details that differ between console model groups (where the slot sits, how the cover comes off, the
real shape of the console) are left out, so one picture never contradicts either model group.

    python -m studio.diagrams ps5-ssd        # writes media/diagrams/ps5-ssd/<name>-<lang>.png (en + es)

The cards show them with the `diagram` chart type (studio/vicecards.py).
"""
import argparse
import math
from pathlib import Path

from PIL import Image, ImageDraw

from . import brand

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "media" / "diagrams"
W, H = 2000, 1100
BG = (13, 7, 23)
GRID = (28, 18, 48)
PANEL = (24, 14, 44)
LINE = (150, 135, 190)
DIM = (95, 82, 130)
CYAN, PINK, WHITE = brand.CYAN, brand.PINK, brand.WHITE
YELLOW = (255, 214, 92)
GOLD = (214, 170, 60)


def _f(size, head=True):
    return brand.font(brand.HEADLINE_FONT if head else brand.BODY_FONT, size)


FS = 1.3  # Dec 8 check sheet: at 1015 px wide in the Short the labels read small; every label 30% bigger


def _t(d, text, xy, size, fill=WHITE, anchor="mm", head=True, plate=False, scale=True):
    f = _f(int(size * FS) if scale else size, head)
    if plate:
        x0, y0, x1, y1 = d.textbbox(xy, text, font=f, anchor=anchor)
        d.rounded_rectangle([x0 - 18, y0 - 12, x1 + 18, y1 + 12], radius=14, fill=BG, outline=DIM, width=2)
    d.text(xy, text, font=f, fill=fill, anchor=anchor)


def _arrow(d, p0, p1, color=YELLOW, width=12, head=38):
    d.line([p0, p1], fill=color, width=width)
    a = math.atan2(p1[1] - p0[1], p1[0] - p0[0])
    pts = [p1, (p1[0] - head * math.cos(a - 0.45), p1[1] - head * math.sin(a - 0.45)),
           (p1[0] - head * math.cos(a + 0.45), p1[1] - head * math.sin(a + 0.45))]
    d.polygon(pts, fill=color)


def _arc_arrow(d, c, r, a0, a1, color=YELLOW, width=12, head=38):
    """A curved arrow on the circle (centre c, radius r) from angle a0 to a1 (degrees, clockwise on screen)."""
    n = 24
    pts = [(c[0] + r * math.cos(math.radians(a0 + (a1 - a0) * k / n)),
            c[1] + r * math.sin(math.radians(a0 + (a1 - a0) * k / n))) for k in range(n + 1)]
    d.line(pts[:-1], fill=color, width=width, joint="curve")
    _arrow(d, pts[-3], pts[-1], color, width, head)


def _check(d, cx, cy, s, color=CYAN, width=16):
    d.line([(cx - s, cy), (cx - s * 0.3, cy + s * 0.7), (cx + s, cy - s * 0.8)], fill=color, width=width, joint="curve")


def _cross(d, cx, cy, s, color=PINK, width=16):
    d.line([(cx - s, cy - s), (cx + s, cy + s)], fill=color, width=width)
    d.line([(cx - s, cy + s), (cx + s, cy - s)], fill=color, width=width)


def _screw(d, cx, cy, r=26, color=WHITE):
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(60, 52, 80), outline=color, width=4)
    d.line([(cx - r * 0.6, cy), (cx + r * 0.6, cy)], fill=color, width=5)
    d.line([(cx, cy - r * 0.6), (cx, cy + r * 0.6)], fill=color, width=5)


def _warn(d, cx, cy, s, color=PINK):
    pts = [(cx, cy - s), (cx + s * 1.1, cy + s * 0.85), (cx - s * 1.1, cy + s * 0.85)]
    d.polygon(pts, outline=color, width=14)
    d.line([(cx, cy - s * 0.35), (cx, cy + s * 0.3)], fill=color, width=16)
    d.ellipse([cx - 10, cy + s * 0.48, cx + 10, cy + s * 0.68], fill=color)


def _power(d, cx, cy, r, color=CYAN, width=14):
    d.arc([cx - r, cy - r, cx + r, cy + r], start=-60, end=240, fill=color, width=width)
    d.line([(cx, cy - r - 8), (cx, cy - r * 0.15)], fill=color, width=width)


def _base(lang):
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    for x in range(0, W, 80):
        d.line([(x, 0), (x, H)], fill=GRID, width=1)
    for y in range(0, H, 80):
        d.line([(0, y), (W, y)], fill=GRID, width=1)
    d.rounded_rectangle([6, 6, W - 7, H - 7], radius=36, outline=CYAN, width=6)
    tag = "ILLUSTRATION · steps from PlayStation Support" if lang == "en" else \
        "ILUSTRACIÓN · pasos de PlayStation Support"
    _t(d, tag, (50, H - 40), 36, DIM, anchor="ls", head=False, scale=False)  # bottom-left: clear of YouTube's buttons
    return img, d


# ---------- the M.2 slot, seen from above ----------
MM = 12.0      # pixels per millimetre in a full-size slot
HOLES = (30, 42, 60, 80, 110)  # standard M.2 lengths (2230 ... 22110): the marks along the rail, unlabelled


def _slot(d, x0, cy, scale, ssd_mm, spacer_mm, screw=True, ghost=False, spacer_color=PINK):
    """Connector at x0, holes along the rail, an SSD of ssd_mm (None = no SSD), the spacer at spacer_mm."""
    mm = MM * scale
    hh = 92 * scale  # half the SSD's width on screen
    d.rounded_rectangle([x0 - 70 * scale, cy - hh - 70 * scale, x0 + 116 * mm, cy + hh + 70 * scale],
                        radius=int(26 * scale), fill=PANEL, outline=DIM, width=3)
    d.rectangle([x0 - 34 * scale, cy - hh - 16 * scale, x0, cy + hh + 16 * scale], fill=(70, 60, 96), outline=LINE,
                width=3)
    for h in HOLES:
        x = x0 + h * mm
        d.ellipse([x - 13 * scale, cy - 13 * scale, x + 13 * scale, cy + 13 * scale], outline=DIM, width=4)
    if ssd_mm:
        x1 = x0 + ssd_mm * mm
        if ghost:
            for x in range(int(x0), int(x1), int(40 * scale)):
                d.line([(x, cy - hh), (min(x + 20 * scale, x1), cy - hh)], fill=CYAN, width=4)
                d.line([(x, cy + hh), (min(x + 20 * scale, x1), cy + hh)], fill=CYAN, width=4)
            d.line([(x1, cy - hh), (x1, cy + hh)], fill=CYAN, width=4)
        else:
            d.rounded_rectangle([x0, cy - hh, x1, cy + hh], radius=int(10 * scale), fill=(36, 26, 66),
                                outline=CYAN, width=5)
            for k in range(9):  # gold contacts at the connector end
                y = cy - hh + 14 * scale + k * (2 * hh - 28 * scale) / 8.6
                d.rectangle([x0 + 4, y, x0 + 26 * scale, y + 9 * scale], fill=GOLD)
            for k, (a, b) in enumerate(((0.14, 0.34), (0.40, 0.62), (0.68, 0.86))):  # chips
                d.rectangle([x0 + (x1 - x0) * a, cy - hh * 0.62, x0 + (x1 - x0) * b, cy + hh * 0.62],
                            fill=(56, 44, 92), outline=LINE, width=2)
            d.pieslice([x1 - 15 * scale, cy - 15 * scale, x1 + 15 * scale, cy + 15 * scale], 90, 270, fill=BG)
    if spacer_mm:
        x = x0 + spacer_mm * mm
        r = 30 * scale
        d.regular_polygon((x, cy, r), 6, fill=spacer_color, outline=WHITE)
        if screw:
            _screw(d, x, cy, 20 * scale)
    return mm


def spacer(lang):
    """The hook: the spacer has to sit at the SSD's length (WRONG / RIGHT)."""
    img, d = _base(lang)
    es = lang == "es"
    rows = ((300, 110, False), (770, 80, True))
    for cy, sp, ok in rows:
        x0 = 300
        mm = _slot(d, x0, cy, 1.08, 80, sp, screw=ok, spacer_color=PINK if not ok else CYAN)
        (_check if ok else _cross)(d, 150, cy, 52)
        if not ok:
            xa, xb = x0 + 80 * mm + 12, x0 + 110 * mm - 30
            for x in range(int(xa), int(xb), 36):
                d.line([(x, cy), (min(x + 18, xb), cy)], fill=PINK, width=8)
            _t(d, "NO COINCIDE" if es else "DOESN'T LINE UP", ((xa + xb) / 2, cy - 150), 60, PINK, plate=True)
            _t(d, "SEPARADOR" if es else "SPACER", (x0 + 110 * mm, cy + 128), 50, PINK)
        else:
            _t(d, "AL LARGO DEL SSD" if es else "AT YOUR SSD'S LENGTH", (x0 + 80 * mm, cy - 160), 60, CYAN, plate=True)
    return img


def step1(lang):
    """Off, every cable out, let it cool, touch something metal (static)."""
    img, d = _base(lang)
    es = lang == "es"
    xs = (260, 750, 1250, 1740)
    cy = 450
    for x in xs:
        d.rounded_rectangle([x - 220, 110, x + 220, 960], radius=30, fill=PANEL, outline=DIM, width=3)
    _power(d, xs[0], cy, 110)
    _cross(d, xs[0] + 120, cy + 120, 34)
    # plug pulled out of a socket
    x = xs[1]
    d.rounded_rectangle([x - 150, cy - 70, x - 40, cy + 70], radius=14, outline=LINE, width=6)
    d.line([(x - 120, cy - 25), (x - 70, cy - 25)], fill=LINE, width=10)
    d.line([(x - 120, cy + 25), (x - 70, cy + 25)], fill=LINE, width=10)
    d.rounded_rectangle([x + 10, cy - 60, x + 110, cy + 60], radius=12, fill=(60, 52, 80), outline=CYAN, width=6)
    d.line([(x - 30, cy - 25), (x + 10, cy - 25)], fill=CYAN, width=10)
    d.line([(x - 30, cy + 25), (x + 10, cy + 25)], fill=CYAN, width=10)
    d.line([(x + 110, cy), (x + 190, cy), (x + 190, cy - 200)], fill=CYAN, width=12, joint="curve")
    _arrow(d, (x + 40, cy + 120), (x + 150, cy + 120), YELLOW, 10, 30)
    # thermometer going down
    x = xs[2]
    d.rounded_rectangle([x - 26, cy - 190, x + 26, cy + 60], radius=26, outline=LINE, width=6)
    d.ellipse([x - 52, cy + 40, x + 52, cy + 144], outline=LINE, width=6, fill=BG)
    d.ellipse([x - 36, cy + 56, x + 36, cy + 128], fill=CYAN)
    d.rectangle([x - 12, cy - 20, x + 12, cy + 70], fill=CYAN)
    _arrow(d, (x + 110, cy - 150), (x + 110, cy + 40), YELLOW, 10, 30)
    # static: a spark crossed out over a metal bar
    x = xs[3]
    d.rounded_rectangle([x - 170, cy + 60, x + 170, cy + 120], radius=10, fill=(90, 96, 120), outline=WHITE, width=4)
    bolt = [(x + 10, cy - 200), (x - 60, cy - 40), (x - 5, cy - 40), (x - 40, cy + 40), (x + 70, cy - 90),
            (x + 15, cy - 90), (x + 50, cy - 200)]
    d.polygon(bolt, outline=YELLOW, width=8)
    _cross(d, x + 120, cy - 150, 34)
    labels = (("APAGADA", "SIN CABLES", "QUE SE ENFRÍE", "TOCA METAL") if es else
              ("OFF", "UNPLUG ALL", "LET IT COOL", "TOUCH METAL"))
    for x, lab in zip(xs, labels):
        _t(d, lab, (x, 820), 58, WHITE)
    return img


def step2(lang):
    """The cover comes off, then the slot cover (screw first). Never power on with the cover off."""
    img, d = _base(lang)
    es = lang == "es"
    # a generic body (not the console's real shape: it differs between model groups)
    bx0, by0, bx1, by1 = 160, 300, 1180, 880
    d.rounded_rectangle([bx0, by0, bx1, by1], radius=40, fill=PANEL, outline=LINE, width=5)
    # the cover, lifted away
    d.rounded_rectangle([bx0 - 40, by0 - 210, bx1 - 300, by0 - 70], radius=40, outline=CYAN, width=6)
    _t(d, "1  " + ("TAPA" if es else "COVER"), ((bx0 + bx1 - 340) / 2, by0 - 140), 64, CYAN)
    _arrow(d, (bx1 - 220, by0 + 30), (bx1 - 220, by0 - 130), YELLOW)
    # the slot cover inside, with its screw
    sx0, sy0, sx1, sy1 = 380, 480, 900, 700
    d.rounded_rectangle([sx0, sy0, sx1, sy1], radius=18, fill=(40, 30, 66), outline=PINK, width=6)
    _screw(d, sx1 - 60, (sy0 + sy1) / 2, 30)
    _t(d, "2  " + ("TAPA DE RANURA" if es else "SLOT COVER"), ((sx0 + sx1) / 2 - 40, sy1 + 80), 58, PINK)
    _arc_arrow(d, (sx1 - 60, (sy0 + sy1) / 2), 72, 200, 480, YELLOW, 9, 28)
    # the warning
    d.line([(1290, 140), (1290, 960)], fill=DIM, width=3)
    _warn(d, 1610, 400, 170)
    _power(d, 1610, 760, 70, PINK, 12)
    _cross(d, 1610, 760, 92, PINK, 12)
    _t(d, "NUNCA ENCENDER" if es else "NEVER POWER ON", (1610, 920), 60, PINK)
    _t(d, "SIN LA TAPA" if es else "WITH IT OPEN", (1610, 985), 46, WHITE, head=False)
    return img


def step3(lang):
    """Screw out, spacer moved to the SSD's length (the dashed outline is the SSD that goes in next)."""
    img, d = _base(lang)
    es = lang == "es"
    x0, cy = 230, 600
    mm = _slot(d, x0, cy, 1.0, 80, None)
    d.rectangle([x0 + 2, cy - 90, x0 + 80 * mm - 2, cy + 90], fill=PANEL)  # the SSD isn't in yet: a dashed outline
    _slot(d, x0, cy, 1.0, 80, None, ghost=True)
    old, new = x0 + 110 * mm, x0 + 80 * mm
    d.regular_polygon((old, cy, 30), 6, outline=PINK, width=4)
    d.regular_polygon((new, cy, 30), 6, fill=PINK, outline=WHITE)
    _screw(d, old + 40, cy - 250, 28)
    _arrow(d, (old + 10, cy - 50), (old + 34, cy - 200), YELLOW)
    _t(d, "1  " + ("QUITA EL TORNILLO" if es else "SCREW OUT"), (old - 40, cy - 330), 60, WHITE, plate=True)
    _arc_arrow(d, ((old + new) / 2, cy + 40), (old - new) / 2, 0, 180, YELLOW, 12, 40)
    _t(d, "2  " + ("SEPARADOR AL LARGO DEL SSD" if es else "SPACER TO YOUR SSD'S LENGTH"), ((x0 + old) / 2 + 60,
       cy + 300), 60, PINK, plate=True)
    _t(d, "SSD", (x0 + 40 * mm, cy), 64, CYAN)
    _t(d, "CONECTOR" if es else "CONNECTOR", (x0 - 20, cy - 220), 44, LINE, anchor="lm")
    return img


def _rot(pts, pivot, deg):
    a = math.radians(deg)
    c, s = math.cos(a), math.sin(a)
    return [(pivot[0] + (x - pivot[0]) * c - (y - pivot[1]) * s, pivot[1] + (x - pivot[0]) * s + (y - pivot[1]) * c)
            for x, y in pts]


def step4(lang):
    """Side view: heatsink on, tilted in all the way, pressed down, screwed to the spacer."""
    img, d = _base(lang)
    es = lang == "es"
    board = 820
    d.rectangle([120, board, 1880, board + 34], fill=PANEL, outline=LINE, width=3)
    cx0, cx1 = 200, 320
    d.rectangle([cx0, board - 110, cx1, board], fill=(70, 60, 96), outline=LINE, width=4)
    _t(d, "CONECTOR" if es else "CONNECTOR", ((cx0 + cx1) / 2, board + 100), 44, LINE)
    post = 1380
    d.rectangle([post - 34, board - 62, post + 34, board], fill=PINK, outline=WHITE, width=3)
    _t(d, "SEPARADOR" if es else "SPACER", (post, board + 100), 44, PINK)
    pivot = (cx1 - 30, board - 70)
    ssd = [(cx1 - 70, board - 92), (post + 20, board - 92), (post + 20, board - 62), (cx1 - 70, board - 62)]
    sink = [(cx1 + 40, board - 200), (post - 60, board - 200), (post - 60, board - 92), (cx1 + 40, board - 92)]
    fins = [[(x, board - 200), (x + 26, board - 200), (x + 26, board - 92), (x, board - 92)]
            for x in range(cx1 + 70, post - 90, 70)]
    # the final position, dashed: flat on the spacer
    for x in range(cx1 - 70, post + 20, 50):
        d.line([(x, board - 92), (min(x + 26, post + 20), board - 92)], fill=DIM, width=4)
    ang = -16
    d.polygon(_rot(sink, pivot, ang), fill=(48, 38, 80), outline=YELLOW, width=5)
    for fn in fins:
        d.polygon(_rot(fn, pivot, ang), fill=(80, 66, 120))
    d.polygon(_rot(ssd, pivot, ang), fill=(36, 26, 66), outline=CYAN, width=6)
    tip = _rot([(post + 20, board - 140)], pivot, ang)[0]
    _arrow(d, (tip[0] + 90, tip[1] - 40), (tip[0] + 90, board - 150), YELLOW, 12, 40)
    _screw(d, post, board - 250, 30)
    _arrow(d, (post, board - 210), (post, board - 120), WHITE, 8, 26)
    in_a = _rot([(cx1 + 420, board - 300)], pivot, ang)[0]
    in_b = _rot([(cx1 + 60, board - 300)], pivot, ang)[0]
    _arrow(d, in_a, in_b, YELLOW, 12, 40)
    sink_mid = _rot([((cx1 + post) / 2 - 40, board - 200)], pivot, ang)[0]
    _t(d, "DISIPADOR" if es else "HEATSINK", (sink_mid[0] + 60, sink_mid[1] - 95), 56, YELLOW, plate=True)
    _t(d, "1  " + ("INCLINADO, HASTA EL FONDO" if es else "TILT IN, ALL THE WAY"), (650, 130), 58, WHITE, plate=True)
    _t(d, "2  " + ("BÁJALO" if es else "PRESS DOWN"), (tip[0] + 90, tip[1] - 120), 58, WHITE, plate=True)
    _t(d, "3  " + ("ATORNÍLLALO" if es else "SCREW IT"), (post + 70, board - 250), 54, WHITE, anchor="lm", plate=True)
    return img


def result(lang):
    """Cover back on, power on: the format guide shows; formatting erases the SSD."""
    img, d = _base(lang)
    es = lang == "es"
    sx0, sy0, sx1, sy1 = 380, 150, 1620, 830
    d.rounded_rectangle([sx0, sy0, sx1, sy1], radius=26, fill=(8, 4, 16), outline=LINE, width=8)
    d.rectangle([980, sy1, 1020, sy1 + 80], fill=LINE)
    d.rounded_rectangle([820, sy1 + 76, 1180, sy1 + 100], radius=10, fill=LINE)
    bx0, by0, bx1, by1 = 430, 270, 1570, 710
    d.rounded_rectangle([bx0, by0, bx1, by1], radius=22, fill=PANEL, outline=CYAN, width=6)
    _t(d, "GUÍA DE FORMATEO" if es else "FORMAT GUIDE", ((bx0 + bx1) / 2, by0 + 95), 84, WHITE)
    _warn(d, bx0 + 120, by0 + 290, 62)
    _t(d, "BORRA LOS DATOS DEL SSD" if es else "ERASES THE SSD'S DATA", (bx0 + 220, by0 + 300), 56, PINK,
       anchor="lm")
    _t(d, "TAPA PUESTA → ENCIENDE" if es else "COVER ON → POWER ON", (W / 2, 80), 52, CYAN, plate=True)
    return img


SETS = {"ps5-ssd": {"spacer": spacer, "step1": step1, "step2": step2, "step3": step3, "step4": step4,
                    "result": result}}


def build(name, langs=("en", "es")):
    out = OUT / name
    out.mkdir(parents=True, exist_ok=True)
    made = []
    for key, fn in SETS[name].items():
        for lang in langs:
            p = out / f"{key}-{lang}.png"
            fn(lang).save(p, optimize=True)
            made.append(p)
    return made


def main(argv=None):
    ap = argparse.ArgumentParser(prog="python -m studio.diagrams")
    ap.add_argument("set", choices=sorted(SETS))
    a = ap.parse_args(argv)
    for p in build(a.set):
        print(p.relative_to(ROOT))


if __name__ == "__main__":
    main()
