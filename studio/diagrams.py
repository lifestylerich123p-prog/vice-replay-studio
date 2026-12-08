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


# ---------- generic layouts (Dec 8, owner 'Continue original diagram-based hardware content') ----------
# Data-driven: a menu path, a list of rules, a timeline. Labels come only from the platform's own support pages
# (English from en-us, Spanish from es-mx: the words on the console's own menus), quoted in the episode's ledger.
DARK_PINK = (60, 14, 48)


def _fit(d, text, size, maxw, head=True):
    """The largest size (in _t units, before FS) up to `size` at which `text` fits in `maxw` pixels."""
    s = size
    while s > 18 and d.textlength(text, font=_f(int(s * FS), head)) > maxw:
        s -= 2
    return s


def _caps(text):
    """Upper case for the cards, keeping unit and file-system names as the support pages write them."""
    out = text.upper()
    for a, b in (("GBPS", "Gbps"), ("EXFAT", "exFAT")):
        out = out.replace(a, b)
    return out


def _title(d, text, color=CYAN):
    _t(d, text, (W / 2, 100), _fit(d, text, 64, W - 260), color)


def _note(d, text, kind, y=H - 150):
    color = PINK if kind == "warn" else CYAN
    s = _fit(d, text, 50, W - 520)
    f = _f(int(s * FS))
    tw = d.textlength(text, font=f)
    x = (W - tw) / 2 + 60
    (_warn if kind == "warn" else _check)(d, x - 90, y - (6 if kind == "warn" else 0), 40 if kind == "warn" else 34,
                                           color)
    _t(d, text, (x, y), s, color, anchor="lm")


def _usb(d, cx, cy, s=1.0, color=LINE, fill=PANEL):
    """A generic USB drive: body plus connector (no brand, no product shape)."""
    bw, bh = 150 * s, 230 * s
    d.rounded_rectangle([cx - bw / 2, cy - bh / 2 + 50 * s, cx + bw / 2, cy + bh / 2], radius=int(22 * s), fill=fill,
                        outline=color, width=6)
    d.rectangle([cx - 52 * s, cy - bh / 2 - 10 * s, cx + 52 * s, cy - bh / 2 + 50 * s], outline=color, width=6)
    for dx in (-22, 22):
        d.rectangle([cx + (dx - 9) * s, cy - bh / 2 + 6 * s, cx + (dx + 9) * s, cy - bh / 2 + 24 * s], fill=color)


def _box(d, cx, cy, w=300, h=210, color=LINE, label=None, size=40):
    """A generic console: a plain box (the real shape differs between model groups)."""
    d.rounded_rectangle([cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2], radius=30, fill=PANEL, outline=color, width=6)
    if label:
        _t(d, label, (cx, cy), _fit(d, label, size, w - 40), color)


def _games(d, x0, y0, n, color=CYAN, w=54, h=76, gap=14):
    for i in range(n):
        x = x0 + i * (w + gap)
        d.rounded_rectangle([x, y0, x + w, y0 + h], radius=8, fill=(40, 30, 66), outline=color, width=4)
        d.polygon([(x + w * 0.38, y0 + h * 0.32), (x + w * 0.38, y0 + h * 0.68), (x + w * 0.7, y0 + h * 0.5)],
                  fill=color)


def menu_path(lang, spec):
    """A menu path top to bottom (each box one menu), the last one highlighted; `kind: button` = a controller button."""
    img, d = _base(lang)
    _title(d, spec["title"][lang], spec.get("title_color", CYAN))
    path = spec["path"]
    note = spec.get("note")
    n = len(path)
    top, bottom, gap = 200, H - (250 if note else 120), 50
    bh = min(124, (bottom - top - gap * (n - 1)) / n)
    y = top + max(0, (bottom - top - n * bh - gap * (n - 1)) / 2)
    x0, x1 = 230, W - 230
    for i, p in enumerate(path):
        lab = _caps(p[lang])
        last = i == n - 1
        if p.get("kind") == "button":
            bx0, bx1 = W / 2 - 430, W / 2 + 430
            d.rounded_rectangle([bx0, y, bx1, y + bh], radius=int(bh / 2), fill=PANEL, outline=YELLOW, width=6)
            d.ellipse([bx0 + 30, y + bh / 2 - 26, bx0 + 82, y + bh / 2 + 26], outline=YELLOW, width=6)
            _t(d, lab, ((bx0 + bx1) / 2 + 30, y + bh / 2), _fit(d, lab, 50, bx1 - bx0 - 180), YELLOW)
        else:
            d.rounded_rectangle([x0, y, x1, y + bh], radius=22, fill=DARK_PINK if last else PANEL,
                                outline=PINK if last else LINE, width=7 if last else 4)
            _t(d, lab, (W / 2, y + bh / 2), _fit(d, lab, 50, x1 - x0 - 120), WHITE)
        if not last:
            _arrow(d, (W / 2, y + bh + 6), (W / 2, y + bh + gap - 6), YELLOW, 9, 24)
        y += bh + gap
    if note:
        _note(d, note[lang].upper(), note.get("kind", "warn"))
    return img


def rules(lang, spec):
    """A short list: each row a check (ok), a cross (no) or a warning (warn)."""
    img, d = _base(lang)
    _title(d, spec["title"][lang], spec.get("title_color", CYAN))
    rows = spec["rows"]
    top, bottom = 200, H - 110
    rh = (bottom - top) / len(rows)
    for i, r in enumerate(rows):
        cy = top + rh * i + rh / 2
        kind = r.get("kind", "ok")
        color = CYAN if kind == "ok" else PINK
        d.rounded_rectangle([170, cy - rh / 2 + 16, W - 170, cy + rh / 2 - 16], radius=26, fill=PANEL, outline=color,
                            width=5)
        {"ok": _check, "no": _cross, "warn": _warn}[kind](d, 290, cy - (6 if kind == "warn" else 0),
                                                          46 if kind == "warn" else 40, color)
        lab = _caps(r[lang])
        _t(d, lab, (390, cy), _fit(d, lab, 56, W - 170 - 390 - 50), WHITE, anchor="lm")
    return img


def _timeline(d, y, x0=180, x1=1820, now=1560, color=LINE):
    d.line([(x0, y), (x1, y)], fill=color, width=8)
    d.line([(now, y - 70), (now, y + 70)], fill=YELLOW, width=8)


def _star(d, cx, cy, r, color=YELLOW):
    pts = []
    for k in range(10):
        a = math.radians(-90 + k * 36)
        rr = r if k % 2 == 0 else r * 0.45
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    d.polygon(pts, fill=color)


# ---------- set: PS5 USB extended storage (make room without deleting games) ----------
def usb_mistake(lang):
    """WRONG: play PS5 games from the USB drive. RIGHT: park them there, copy back to play."""
    img, d = _base(lang)
    es = lang == "es"
    _title(d, "JUEGOS DE PS5 EN UN USB" if es else "PS5 GAMES ON A USB DRIVE", WHITE)
    d.line([(W / 2, 200), (W / 2, 960)], fill=DIM, width=3)
    # left: playing from it (no)
    cx = W / 4
    _usb(d, cx, 520, 1.25, PINK)
    d.polygon([(cx - 40, 540), (cx - 40, 660), (cx + 60, 600)], fill=PINK)
    _cross(d, cx + 190, 330, 50)
    _t(d, "JUGAR DESDE EL USB" if es else "PLAY FROM IT", (cx, 820), 58, PINK)
    _t(d, "NO SE PUEDE" if es else "CAN'T", (cx, 900), 48, WHITE, head=False)
    # right: storing on it (yes), copy back to play
    cx = 3 * W / 4
    _usb(d, cx - 180, 540, 1.1, CYAN)
    _games(d, cx - 237, 560, 2, CYAN, 46, 64, 22)
    _box(d, cx + 220, 560, 260, 190, LINE, "CONSOLA" if es else "CONSOLE", 36)
    _arrow(d, (cx - 60, 520), (cx + 80, 520), YELLOW, 10, 30)
    _check(d, cx + 230, 330, 48)
    _t(d, "GUARDARLOS AHÍ" if es else "STORE THEM THERE", (cx, 820), 58, CYAN)
    _t(d, "CÓPIALOS PARA JUGAR" if es else "COPY BACK TO PLAY", (cx, 900), 48, WHITE, head=False)
    return img


USB_DRIVE = {"title": {"en": "THE DRIVE", "es": "LA UNIDAD"}, "rows": [
    {"kind": "ok", "en": "SuperSpeed USB 5 Gbps or later", "es": "SuperSpeed USB 5 Gbps o posterior"},
    {"kind": "ok", "en": "250 GB minimum, 8 TB maximum", "es": "250 GB mínimo, 8 TB máximo"},
    {"kind": "no", "en": "No USB hub: plug it in directly", "es": "Sin concentrador USB: directo a la consola"}]}
USB_FORMAT = {"title": {"en": "FORMAT IT", "es": "FORMATÉALA"}, "path": [
    {"en": "Settings", "es": "Configuración"}, {"en": "Storage", "es": "Almacenamiento"},
    {"en": "USB Extended Storage", "es": "Almacenamiento ampliado USB"},
    {"en": "Format as USB Extended Storage", "es": "Formatear como almacenamiento ampliado USB"}],
    "note": {"kind": "warn", "en": "Formatting erases the drive", "es": "Formatear borra la unidad"}}
USB_MOVE = {"title": {"en": "MOVE THE GAMES", "es": "MUEVE LOS JUEGOS"}, "path": [
    {"en": "Game Library", "es": "Biblioteca de juegos"},
    {"en": "Highlight the game", "es": "Selecciona el juego"},
    {"kind": "button", "en": "Options button", "es": "Botón de opciones"},
    {"en": "Move Games and Apps", "es": "Mover juegos y aplicaciones"}]}


def usb_result(lang):
    """Space freed on the console; the parked PS5 game is copied back to play."""
    img, d = _base(lang)
    es = lang == "es"
    _title(d, "LISTO: ESPACIO LIBRE" if es else "DONE: SPACE FREED", CYAN)
    x0, x1 = 200, W - 200
    # console storage: used part + freed part
    y = 300
    _t(d, "ALMACENAMIENTO DE LA CONSOLA" if es else "CONSOLE STORAGE", (x0, y - 70), 44, WHITE, anchor="lm")
    d.rounded_rectangle([x0, y, x1, y + 120], radius=24, fill=PANEL, outline=LINE, width=5)
    d.rounded_rectangle([x0 + 8, y + 8, x0 + 640, y + 112], radius=18, fill=(70, 56, 104))
    for x in range(x0 + 680, x1 - 20, 46):
        d.line([(x, y + 60), (min(x + 24, x1 - 20), y + 60)], fill=CYAN, width=8)
    _t(d, "ESPACIO LIBRE" if es else "FREE SPACE", ((x0 + 680 + x1) / 2, y + 60), 52, CYAN, plate=True)
    # USB extended storage with the parked games
    y = 660
    _t(d, "ALMACENAMIENTO AMPLIADO USB" if es else "USB EXTENDED STORAGE", (x0, y - 70), 44, WHITE, anchor="lm")
    d.rounded_rectangle([x0, y, x1, y + 120], radius=24, fill=PANEL, outline=CYAN, width=5)
    _games(d, x0 + 40, y + 22, 6, CYAN, 54, 76, 22)
    _t(d, "PARA JUGAR UNO: COPIAR" if es else "TO PLAY ONE: COPY", (x0 + 1000, y + 60), 46, YELLOW, plate=True)
    _arrow(d, (x1 - 110, y - 20), (x1 - 110, 300 + 140), YELLOW, 10, 32)
    return img


# ---------- set: PS5 save recent gameplay (the moment you missed is already recorded) ----------
def clip_mistake(lang):
    """WRONG: start a new recording after the moment. RIGHT: save the recent gameplay that already has it."""
    img, d = _base(lang)
    es = lang == "es"
    _title(d, "¿TE PERDISTE EL MOMENTO?" if es else "MISSED THE MOMENT?", WHITE)
    now, moment = 1500, 1050
    for y, ok in ((420, False), (800, True)):
        color = CYAN if ok else PINK
        _timeline(d, y, 340, 1820, now)
        _star(d, moment, y, 44)
        if ok:
            d.rounded_rectangle([700, y - 40, now - 8, y + 40], radius=14, outline=CYAN, width=6)
            lab = "GUARDAR PARTIDA RECIENTE" if es else "SAVE RECENT GAMEPLAY"
        else:
            d.rounded_rectangle([now + 8, y - 40, 1820, y + 40], radius=14, outline=PINK, width=6)
            lab = "INICIAR NUEVA GRABACIÓN" if es else "START NEW RECORDING"
        _t(d, lab, (340, y - 110), 50, color, anchor="lm")
        (_check if ok else _cross)(d, 200, y, 46)
    for y in (420, 800):
        _t(d, "AHORA" if es else "NOW", (now, y + 110), 40, YELLOW)
    _t(d, "YA LO TIENE" if es else "IT'S ALREADY IN", (1050, 940), 44, CYAN, head=False)
    _t(d, "DEMASIADO TARDE" if es else "TOO LATE", (1660, 330), 36, PINK, head=False)
    return img


CLIP_MENU = {"title": {"en": "OPEN THE CREATE MENU", "es": "ABRE EL MENÚ CREAR"}, "path": [
    {"kind": "button", "en": "Create button", "es": "Botón crear"},
    {"en": "Create menu", "es": "Menú crear"},
    {"en": "Save Recent Gameplay", "es": "Guardar partida reciente"}]}


def clip_length(lang):
    """How much: from the last 15 seconds up to 1 hour before now."""
    img, d = _base(lang)
    es = lang == "es"
    _title(d, "ELIGE CUÁNTO GUARDAR" if es else "PICK HOW MUCH", CYAN)
    now, y = 1700, 560
    _timeline(d, y, 200, 1840, now)
    _t(d, "AHORA" if es else "NOW", (now, y + 120), 44, YELLOW)
    # short end: the last 15 seconds; long end: up to 1 hour
    d.rounded_rectangle([1540, y - 44, now - 8, y + 44], radius=14, fill=DARK_PINK, outline=PINK, width=6)
    _t(d, "15 SEG" if es else "15 SEC", (1600, y - 130), 50, PINK)
    d.rounded_rectangle([300, y - 44, now - 8, y + 44], radius=14, outline=CYAN, width=6)
    _t(d, "HASTA 1 HORA" if es else "UP TO 1 HOUR", (800, y - 130), 56, CYAN)
    _arrow(d, (1500, y + 170), (360, y + 170), CYAN, 9, 30)
    _t(d, "DESDE LOS ÚLTIMOS 15 SEGUNDOS HASTA UNA HORA" if es else "ANYWHERE FROM THE LAST 15 SECONDS UP TO 1 HOUR",
       (W / 2, y + 290), 40, WHITE, head=False)
    return img


def clip_result(lang):
    """Saved; some scenes are blocked and won't be in the clip."""
    img, d = _base(lang)
    es = lang == "es"
    _title(d, "LISTO" if es else "SAVED", CYAN)
    x0, y0, x1, y1 = 560, 220, 1440, 700
    d.rounded_rectangle([x0, y0, x1, y1], radius=24, fill=PANEL, outline=CYAN, width=7)
    for x in range(x0 + 40, x1 - 40, 90):  # film strip holes
        d.rectangle([x, y0 + 22, x + 44, y0 + 56], fill=(70, 56, 104))
        d.rectangle([x, y1 - 56, x + 44, y1 - 22], fill=(70, 56, 104))
    _star(d, (x0 + x1) / 2 - 120, (y0 + y1) / 2, 70)
    _check(d, (x0 + x1) / 2 + 140, (y0 + y1) / 2, 70)
    _note(d, ("Algunas escenas están bloqueadas" if es else "Some scenes are blocked").upper(), "warn", 820)
    _t(d, "NO SE INCLUIRÁN EN TU CLIP" if es else "THEY WON'T BE IN YOUR CLIP", (W / 2, 920), 44, WHITE, head=False)
    return img


# ---------- set: PS5 back up to USB (English only: the es-mx page's erase sentence differs from en-us) ----------
def backup_mistake(lang):
    """WRONG: restore without a backup (restoring erases the console). RIGHT: back up to USB first."""
    img, d = _base(lang)
    _title(d, "RESTORING ERASES THE CONSOLE", WHITE)
    d.line([(W / 2, 200), (W / 2, 960)], fill=DIM, width=3)
    cx = W / 4
    _box(d, cx, 520, 420, 300, PINK)
    for i in range(3):
        d.rounded_rectangle([cx - 150 + i * 105, 450, cx - 70 + i * 105, 590], radius=10, outline=DIM, width=4)
    _cross(d, cx, 520, 120, PINK, 18)
    _t(d, "RESTORE RIGHT AWAY", (cx, 820), 58, PINK)
    _t(d, "ERASES EVERYTHING ON IT", (cx, 900), 44, WHITE, head=False)
    cx = 3 * W / 4
    _box(d, cx - 170, 540, 280, 220, LINE, "CONSOLE", 36)
    _usb(d, cx + 240, 560, 1.0, CYAN)
    _arrow(d, (cx - 10, 540), (cx + 150, 540), YELLOW, 10, 30)
    _check(d, cx + 240, 320, 48)
    _t(d, "BACK UP FIRST", (cx, 820), 58, CYAN)
    _t(d, "TO A USB DRIVE", (cx, 900), 44, WHITE, head=False)
    return img


BACKUP_BEFORE = {"title": {"en": "BEFORE YOU START"}, "rows": [
    {"kind": "ok", "en": "USB drive formatted FAT32 or exFAT"},
    {"kind": "warn", "en": "Don't turn the PS5 off while it runs"}]}
BACKUP_PATH = {"title": {"en": "BACK IT UP"}, "path": [
    {"en": "Settings"}, {"en": "System"}, {"en": "System Software"}, {"en": "Back Up and Restore"},
    {"en": "Back Up Your PS5"}]}
BACKUP_WHAT = {"title": {"en": "WHAT'S IN THE BACKUP"}, "rows": [
    {"kind": "ok", "en": "Games and apps · saved data"},
    {"kind": "ok", "en": "Screenshots and video clips · settings"},
    {"kind": "no", "en": "Not games on an M.2 SSD or USB extended storage"}]}


# ---------- set: PS5 clips to your phone (PlayStation App auto-upload) ----------
def _phone(d, cx, cy, s=1.0, color=LINE):
    w, h = 220 * s, 400 * s
    d.rounded_rectangle([cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2], radius=int(34 * s), fill=PANEL, outline=color,
                        width=6)
    d.rounded_rectangle([cx - 30 * s, cy - h / 2 + 18 * s, cx + 30 * s, cy - h / 2 + 30 * s], radius=6, fill=color)


def _clip(d, cx, cy, w, h, color):
    d.rounded_rectangle([cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2], radius=14, fill=(40, 30, 66), outline=color,
                        width=5)
    d.polygon([(cx - h * 0.18, cy - h * 0.25), (cx - h * 0.18, cy + h * 0.25), (cx + h * 0.24, cy)], fill=color)


def phone_mistake(lang):
    """Only clips under 3 minutes and not 4K upload to the app (WRONG: long or 4K clip; RIGHT: short, non-4K)."""
    img, d = _base(lang)
    es = lang == "es"
    _title(d, "CLIPS A TU CELULAR" if es else "CLIPS TO YOUR PHONE", WHITE)
    d.line([(W / 2, 200), (W / 2, 960)], fill=DIM, width=3)
    for cx, ok in ((W / 4, False), (3 * W / 4, True)):
        color = CYAN if ok else PINK
        _clip(d, cx - 190, 500, 260 if not ok else 170, 150, color)
        _phone(d, cx + 170, 520, 0.8, color if ok else DIM)
        if ok:
            _arrow(d, (cx - 80, 500), (cx + 60, 500), YELLOW, 10, 30)
            _clip(d, cx + 170, 530, 120, 80, CYAN)
            _check(d, cx + 280, 300, 46)
        else:
            _cross(d, cx + 170, 520, 60, PINK, 14)
            _cross(d, cx + 280, 300, 46)
        if es:
            top, sub = (("MENOS DE 3 MIN, SIN 4K", "LLEGA A LA APP") if ok else ("MÁS DE 3 MIN O EN 4K", "NO SE CARGA SOLO"))
        else:
            top, sub = (("UNDER 3 MIN, NOT 4K", "UPLOADS TO THE APP") if ok else ("OVER 3 MIN OR 4K", "WON'T AUTO-UPLOAD"))
        _t(d, top, (cx, 820), _fit(d, top, 56, W / 2 - 80), color)
        _t(d, sub, (cx, 900), 44, WHITE, head=False)
    return img


PHONE_APP = {"title": {"en": "ON YOUR PHONE", "es": "EN TU CELULAR"}, "path": [
    {"en": "PlayStation App", "es": "PlayStation App"}, {"en": "Library", "es": "Biblioteca"},
    {"en": "Captures", "es": "Capturas"}, {"en": "Enable", "es": "Activar"}]}
PHONE_PS5 = {"title": {"en": "ON YOUR PS5", "es": "EN TU PS5"}, "path": [
    {"en": "Settings", "es": "Configuración"}, {"en": "Captures and Broadcasts", "es": "Capturas y transmisiones"},
    {"en": "Captures", "es": "Capturas"}, {"en": "Auto-Upload: on", "es": "Descarga automática: activada"}]}
PHONE_LEAVE = {"title": {"en": "LEAVE THE PS5 LIKE THIS", "es": "DEJA LA PS5 ASÍ"}, "rows": [
    {"kind": "ok", "en": "Linked to PlayStation App", "es": "Vinculada a la PlayStation App"},
    {"kind": "ok", "en": "In rest mode", "es": "En modo de reposo"},
    {"kind": "ok", "en": "Stay Connected to the Internet: on", "es": "Mantenerse conectado a Internet: activado"}]}


def phone_result(lang):
    """The clips are in the app for 14 days after they're made."""
    img, d = _base(lang)
    es = lang == "es"
    _title(d, "LISTO: EN TU CELULAR" if es else "DONE: ON YOUR PHONE", CYAN)
    _phone(d, W / 2 - 330, 560, 1.4, CYAN)
    for k, y in enumerate((420, 560, 700)):
        _clip(d, W / 2 - 330, y, 200, 100, CYAN if k == 0 else LINE)
    _t(d, "14", (W / 2 + 260, 500), 220, YELLOW)
    _t(d, "DÍAS EN LA APP" if es else "DAYS IN THE APP", (W / 2 + 260, 700), 60, WHITE)
    _t(d, "DESPUÉS DE CREAR EL CLIP" if es else "AFTER THE CLIP IS MADE", (W / 2 + 260, 790), 40, DIM, head=False)
    return img


# ---------- set: GTA 6 screenshots on PS5 (create menu + screenshot format) ----------
def _tv(d, cx, cy, w, h, color):
    d.rounded_rectangle([cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2], radius=16, fill=(40, 30, 66), outline=color,
                        width=6)
    d.rectangle([cx - 40, cy + h / 2, cx + 40, cy + h / 2 + 30], fill=color)
    d.rectangle([cx - 110, cy + h / 2 + 30, cx + 110, cy + h / 2 + 42], fill=color)


def shot_mistake(lang):
    """WRONG: a phone photo of the TV. RIGHT: Take Screenshot from the create menu (the game's own image)."""
    img, d = _base(lang)
    es = lang == "es"
    _title(d, "CAPTURAS DE GTA 6" if es else "GTA 6 SCREENSHOTS", WHITE)
    d.line([(W / 2, 200), (W / 2, 960)], fill=DIM, width=3)
    # left: phone held up to a TV, glare lines
    cx = W / 4
    _tv(d, cx - 60, 470, 420, 260, DIM)
    for k in range(3):
        d.line([(cx - 200 + k * 60, 380), (cx - 120 + k * 60, 540)], fill=(120, 110, 160), width=6)
    _phone(d, cx + 180, 560, 0.7, PINK)
    _cross(d, cx + 280, 300, 46)
    # right: create menu -> image file
    cx = 3 * W / 4
    d.rounded_rectangle([cx - 250, 420, cx - 50, 480], radius=30, outline=YELLOW, width=6)
    d.ellipse([cx - 232, 436, cx - 204, 464], outline=YELLOW, width=5)
    _arrow(d, (cx - 30, 450), (cx + 60, 450), YELLOW, 10, 30)
    d.rounded_rectangle([cx + 80, 360, cx + 300, 540], radius=12, fill=(40, 30, 66), outline=CYAN, width=6)
    d.polygon([(cx + 100, 520), (cx + 170, 430), (cx + 220, 490), (cx + 250, 460), (cx + 285, 520)], fill=CYAN)
    _check(d, cx + 280, 300, 46)
    for x, ok in ((W / 4, False), (3 * W / 4, True)):
        color = CYAN if ok else PINK
        if es:
            top, sub = (("CAPTURAR PANTALLA", "LA IMAGEN DEL JUEGO") if ok else ("FOTO A LA TELE", "REFLEJOS Y BORROSA"))
        else:
            top, sub = (("TAKE SCREENSHOT", "THE GAME'S OWN IMAGE") if ok else ("PHOTO OF YOUR TV", "GLARE AND BLUR"))
        _t(d, top, (x, 820), _fit(d, top, 56, W / 2 - 80), color)
        _t(d, sub, (x, 900), 44, WHITE, head=False)
    return img


SHOT_MENU = {"title": {"en": "OPEN THE CREATE MENU", "es": "ABRE EL MENÚ CREAR"}, "path": [
    {"kind": "button", "en": "Create button", "es": "Botón crear"},
    {"en": "Create menu", "es": "Menú crear"},
    {"en": "Take Screenshot", "es": "Capturar pantalla"}]}
SHOT_FORMAT = {"title": {"en": "BETTER PICTURES", "es": "MEJORES CAPTURAS"}, "path": [
    {"en": "Settings", "es": "Configuración"}, {"en": "Captures and Broadcasts", "es": "Capturas y transmisiones"},
    {"en": "Captures", "es": "Capturas"}, {"en": "Screenshot Format: HDR + file type",
                                           "es": "Formato de captura de pantalla: HDR"}],
    "note": {"kind": "warn", "en": "HDR only on a compatible display", "es": "HDR solo con una pantalla compatible"}}


def shot_result(lang):
    """Find them in the create menu: Recently created shows up to 15 of the newest screenshots and clips."""
    img, d = _base(lang)
    es = lang == "es"
    _title(d, "ENCUÉNTRALAS EN EL MENÚ CREAR" if es else "FIND THEM IN THE CREATE MENU", CYAN)
    x0, y0, x1, y1 = 200, 260, 1100, 760
    d.rounded_rectangle([x0, y0, x1, y1], radius=24, fill=PANEL, outline=CYAN, width=7)
    _t(d, "CREADO RECIENTEMENTE" if es else "RECENTLY CREATED", ((x0 + x1) / 2, y0 + 70), 46, CYAN)
    for r in range(2):
        for c in range(4):
            bx, by = x0 + 70 + c * 200, y0 + 150 + r * 160
            d.rounded_rectangle([bx, by, bx + 170, by + 120], radius=10, fill=(40, 30, 66),
                                outline=CYAN if (r, c) == (0, 0) else LINE, width=5)
            d.polygon([(bx + 15, by + 105), (bx + 60, by + 50), (bx + 95, by + 85), (bx + 120, by + 65),
                       (bx + 155, by + 105)], fill=CYAN if (r, c) == (0, 0) else DIM)
    _t(d, "HASTA" if es else "UP TO", (1470, 280), 60, WHITE)
    _t(d, "15", (1470, 490), 230, YELLOW)
    size = _fit(d, "CAPTURAS Y VIDEOCLIPS", 52, 800)
    _t(d, "CAPTURAS Y VIDEOCLIPS" if es else "NEWEST SCREENSHOTS", (1470, 690), size, WHITE)
    _t(d, "MÁS RECIENTES" if es else "AND CLIPS", (1470, 775), size, WHITE)
    return img


def _spec(fn, spec):
    return lambda lang: fn(lang, spec)


SETS = {"ps5-ssd": {"spacer": spacer, "step1": step1, "step2": step2, "step3": step3, "step4": step4,
                    "result": result},
        "ps5-usb": {"mistake": usb_mistake, "step1": _spec(rules, USB_DRIVE), "step2": _spec(menu_path, USB_FORMAT),
                    "step3": _spec(menu_path, USB_MOVE), "result": usb_result},
        "ps5-clip": {"mistake": clip_mistake, "step1": _spec(menu_path, CLIP_MENU), "step2": clip_length,
                     "result": clip_result},
        "ps5-phone": {"mistake": phone_mistake, "step1": _spec(menu_path, PHONE_APP),
                      "step2": _spec(menu_path, PHONE_PS5), "step3": _spec(rules, PHONE_LEAVE), "result": phone_result},
        "ps5-shot": {"mistake": shot_mistake, "step1": _spec(menu_path, SHOT_MENU),
                     "step2": _spec(menu_path, SHOT_FORMAT), "result": shot_result},
        "ps5-backup": {"mistake": backup_mistake, "step1": _spec(rules, BACKUP_BEFORE),
                       "step2": _spec(menu_path, BACKUP_PATH), "result": _spec(rules, BACKUP_WHAT)}}
LANGS = {"ps5-backup": ("en",)}  # the es-mx backup page's erase sentence differs from en-us: no Spanish version


def build(name, langs=None):
    out = OUT / name
    out.mkdir(parents=True, exist_ok=True)
    made = []
    langs = langs or LANGS.get(name, ("en", "es"))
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
