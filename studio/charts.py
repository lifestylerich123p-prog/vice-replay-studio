"""Our own animated graphics as a segment background (Nov 22, 2026).

Why: YouTube's Oct 1, 2026 Shorts update ranks original videos higher, and voice-over on reused footage doesn't count
as original. Trailer clips under our voice was most of every Short; a leaderboard or a big counter drawn here is 100%
ours. Use trailer footage as short cutaways around it, not as the whole video.

Segment key (episodes/<slug>.json, Shorts or main video):
    "chart": {"type": "bars", "items": [["IShowSpeed, launch", 68.7], ["CarryMinati", 18.1]], "prefix": "",
              "unit": "M", "highlight": 0, "note": "YouTube view counts, Nov 22"}   (+ "floor": 90 to start bars at 90)
    "chart": {"type": "counter", "value": 3.79, "prefix": "$", "unit": "B", "label": "preorders + day one",
              "vs": {"value": 0.8, "prefix": "$", "unit": "B", "label": "GTA 5, day one"}}
    "chart": {"type": "line", "items": [["2008", 59.99], ["2013", 59.99], ["2026", 79.99]], "prefix": "$",
              "highlight": 2, "note": "Launch price, standard edition"}   (a trend over time, max 8 points)
Bars grow one after another (ease-out) while the numbers count up; the highlighted bar is pink, the rest cyan. Everything
is drawn between the headline (top 30%) and the captions (bottom 38%) on Shorts.
"""
import subprocess
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

from . import brand

FPS = 30


def _ease(t):
    t = max(0.0, min(1.0, t))
    return 1 - (1 - t) ** 3


def _decimals(values):
    return max((len(str(v).split(".")[1]) if "." in str(v) else 0) for v in values) if values else 0


def _fmt(v, dec, prefix="", unit="", locale="en"):
    s = f"{v:,.{dec}f}" if dec else f"{round(v):,}"
    if locale == "es":  # 3.790,5 (Spanish: dot for thousands, comma for decimals)
        s = s.replace(",", "\0").replace(".", ",").replace("\0", ".")
    return f"{prefix}{s}{unit}"


def _region(w, h):
    vertical = h > w
    if vertical:
        return int(w * 0.07), int(h * 0.315), int(w * 0.93), int(h * 0.595)
    return int(w * 0.08), int(h * 0.24), int(w * 0.92), int(h * 0.80)


PALETTES = [((255, 31, 142), (40, 10, 90)), ((0, 229, 210), (30, 12, 80)), ((120, 40, 200), (255, 31, 142)),
            ((255, 140, 60), (60, 10, 90)), ((0, 150, 255), (90, 20, 120)), ((255, 31, 142), (0, 120, 160))]


def _backdrop(w, h, seed):
    """A gradient at its own angle and colors per chart video (seed), with faint synthwave lines. Nov 22: one shared
    dark neon backdrop made every chart video fingerprint like our old title cards (and like each other)."""
    import math

    import numpy as np
    c1, c2 = PALETTES[seed % len(PALETTES)]
    ang = math.radians((seed * 67) % 360)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    t = ((xx / w - 0.5) * math.cos(ang) + (yy / h - 0.5) * math.sin(ang)) + 0.5
    t = np.clip(t, 0, 1)[..., None]
    img = (np.array(c1, np.float32) * (1 - t) + np.array(c2, np.float32) * t) * 0.55
    lines = (((xx * math.cos(ang + 1.2) + yy * math.sin(ang + 1.2)) // (h * 0.045)) % 2 == 0)[..., None]
    img = img * np.where(lines, 1.0, 0.86)
    return Image.fromarray(img.clip(0, 255).astype(np.uint8), "RGB")


def _panel(img, box):
    x0, y0, x1, y1 = box
    over = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(over)
    pad = int((x1 - x0) * 0.04)
    d.rounded_rectangle([x0 - pad, y0 - pad, x1 + pad, y1 + pad], radius=pad * 2, fill=(13, 7, 23, 200),
                        outline=brand.PINK + (160,), width=4)
    img.alpha_composite(over)


def _note(d, spec, x0, x1, y, h):
    """The source line under a chart, shrunk to fit the panel (Nov 22: a long note ran off the right edge)."""
    if not spec.get("note"):
        return
    size = int(h * 0.018)
    fn = brand.font(brand.BODY_FONT, size)
    while fn.getlength(spec["note"]) > (x1 - x0) and size > int(h * 0.011):
        size -= 1
        fn = brand.font(brand.BODY_FONT, size)
    d.text((x0, y), spec["note"], font=fn, fill=(183, 169, 207))


def bars_frame(base, spec, t, w, h):
    img = base.copy().convert("RGBA")
    x0, y0, x1, y1 = _region(w, h)
    _panel(img, (x0, y0, x1, y1))
    d = ImageDraw.Draw(img)
    items = spec["items"][:6]
    n = len(items)
    vmax = max(v for _, v in items) or 1
    floor = spec.get("floor", 0)  # e.g. 90 for review scores (99 vs 97 would look identical from 0); stated in "note"
    dec = _decimals([v for _, v in items])
    hl = spec.get("highlight", 0)
    note_h = int(h * 0.028) if spec.get("note") else 0
    row = (y1 - y0 - note_h) / n
    fl = brand.font(brand.BODY_FONT, max(int(w * 0.031), min(int(row * 0.34), int(w * 0.045))))  # >= 34 px on a Short
    fv = brand.font(brand.HEADLINE_FONT, max(int(w * 0.044), min(int(row * 0.52), int(w * 0.075))))
    bar_h = int(row * 0.40)
    for k, (label, v) in enumerate(items):
        p = _ease((t - 0.15 - 0.18 * k) / 0.8)
        top = int(y0 + k * row)
        d.text((x0, top), str(label), font=fl, fill=brand.WHITE)
        by = top + int(row * 0.42)
        # leave room for the longest value label at the end of the longest bar (Nov 22: "$3.790 M" ran off the panel)
        widest = max(fv.getlength(_fmt(x, dec, spec.get("prefix", ""), spec.get("unit", ""), spec.get("locale", "en")))
                     for _, x in items)
        span = min((x1 - x0) * 0.74, (x1 - x0) - widest - w * 0.03)
        full = span * (max(0.0, v - floor) / max(1e-9, vmax - floor))
        col = brand.PINK if k == hl else brand.CYAN
        if p > 0:
            d.rounded_rectangle([x0, by, x0 + max(bar_h, full * p), by + bar_h], radius=bar_h // 2, fill=col)
            txt = _fmt(v * p, dec, spec.get("prefix", ""), spec.get("unit", ""), spec.get("locale", "en"))
            d.text((x0 + max(bar_h, full * p) + int(w * 0.015), by - int(bar_h * 0.35)), txt, font=fv, fill=brand.WHITE)
    _note(d, spec, x0, x1, y1 - note_h + 4, h)
    return img.convert("RGB")


def counter_frame(base, spec, t, w, h):
    """One big number, or two stacked with VS between them (a tall screen reads top to bottom)."""
    img = base.copy().convert("RGBA")
    x0, y0, x1, y1 = _region(w, h)
    _panel(img, (x0, y0, x1, y1))
    d = ImageDraw.Draw(img)
    sides = [spec] + ([spec["vs"]] if spec.get("vs") else [])
    rows = len(sides)
    rh = (y1 - y0) / (rows + (0.35 if rows == 2 else 0))
    for k, s in enumerate(sides):
        p = _ease((t - 0.1 - 0.45 * k) / 1.0)
        dec = _decimals([s["value"]])
        loc = spec.get("locale", "en")
        txt = _fmt(s["value"] * p, dec, s.get("prefix", ""), s.get("unit", ""), loc)
        final = _fmt(s["value"], dec, s.get("prefix", ""), s.get("unit", ""), loc)
        size = int(rh * (0.55 if rows == 2 else 0.5))
        fv = brand.font(brand.HEADLINE_FONT, size)
        while fv.getlength(final) > (x1 - x0) * 0.9 and size > 30:
            size -= 4
            fv = brand.font(brand.HEADLINE_FONT, size)
        top = y0 + k * rh * (1.35 if rows == 2 else 1) + rh * 0.04
        cx = (x0 + x1) / 2
        d.text((cx - fv.getlength(txt) / 2, top), txt, font=fv, fill=brand.PINK if k == 0 else brand.CYAN)
        if s.get("label"):
            ls = max(int(w * 0.034), int(rh * 0.15))  # >= 36 px on a Short
            fl = brand.font(brand.BODY_FONT, ls)
            while fl.getlength(s["label"]) > (x1 - x0) * 0.9 and ls > 22:
                ls -= 2
                fl = brand.font(brand.BODY_FONT, ls)
            bottom = top + fv.getbbox(final)[3]  # the digits' real bottom edge, so the label never overlaps them
            d.text((cx - fl.getlength(s["label"]) / 2, bottom + int(rh * 0.06)), s["label"], font=fl, fill=brand.WHITE)
    if rows == 2:
        fvs = brand.font(brand.HEADLINE_FONT, int(rh * 0.28))
        vy = y0 + rh * 1.04
        d.text(((x0 + x1) / 2 - fvs.getlength("VS") / 2, vy), "VS", font=fvs, fill=brand.WHITE)
    return img.convert("RGB")


def line_frame(base, spec, t, w, h):
    """A trend that draws itself left to right (prices over the years, views per day...). Each point's value appears
    when the line reaches it; the highlighted point (default: the last) is pink. Added Nov 22 so graph Shorts don't
    all look like the same leaderboard (YouTube's repetitive-content checks look at the whole channel)."""
    img = base.copy().convert("RGBA")
    x0, y0, x1, y1 = _region(w, h)
    _panel(img, (x0, y0, x1, y1))
    d = ImageDraw.Draw(img)
    items = spec["items"][:8]
    n = len(items)
    loc, pre, unit = spec.get("locale", "en"), spec.get("prefix", ""), spec.get("unit", "")
    dec = _decimals([v for _, v in items])
    hl = spec.get("highlight", n - 1)
    note_h = int(h * 0.028) if spec.get("note") else 0
    fv = brand.font(brand.HEADLINE_FONT, max(int(w * 0.036), int(w * 0.05 * min(1.0, 5 / max(n, 1)))))
    vh = fv.getbbox("0")[3]
    px0, px1 = x0 + int((x1 - x0) * 0.08), x1 - int((x1 - x0) * 0.08)
    # labels may have two lines ("GTA 3\n2001"); shrink them until the widest fits the space between points
    labels = [str(lab).split("\n") for lab, _ in items]
    gap = (px1 - px0) / max(1, n - 1) if n > 1 else (px1 - px0)
    ls = max(int(w * 0.030), int(w * 0.036 * min(1.0, 6 / max(n, 1))))
    fl = brand.font(brand.BODY_FONT, ls)
    while ls > int(w * 0.024) and max(fl.getlength(x) for lab in labels for x in lab) > gap * 0.94:
        ls -= 2
        fl = brand.font(brand.BODY_FONT, ls)
    lh = fl.getbbox("Ay")[3]
    nl = max(len(lab) for lab in labels)
    py0, py1 = y0 + int(vh * 1.6), y1 - note_h - int(lh * (0.9 + 1.15 * nl))
    floor = spec.get("floor", 0)  # start the axis above 0 only when the note says so (honest charts)
    vmax = max(v for _, v in items)
    span = max(1e-9, vmax - floor)
    pts = [(px0 + (px1 - px0) * (k / max(1, n - 1)), py1 - (py1 - py0) * max(0.0, v - floor) / span)
           for k, (_, v) in enumerate(items)]
    d.line([(px0, py1), (px1, py1)], fill=(183, 169, 207), width=max(2, w // 360))  # baseline
    reach = _ease((t - 0.15) / 1.8) * (n - 1)  # how far along the line has drawn, in points
    lw = max(4, int(w * 0.009))
    for k in range(n - 1):
        part = max(0.0, min(1.0, reach - k))
        if part <= 0:
            break
        (ax, ay), (bx, by) = pts[k], pts[k + 1]
        d.line([(ax, ay), (ax + (bx - ax) * part, ay + (by - ay) * part)], fill=brand.CYAN, width=lw)
    for k, ((_, v), (px, py)) in enumerate(zip(items, pts)):
        for j, part_txt in enumerate(labels[k]):
            d.text((px - fl.getlength(part_txt) / 2, py1 + int(lh * (0.45 + 1.15 * j))), part_txt, font=fl,
                   fill=brand.WHITE if j == 0 else (183, 169, 207))
        p = max(0.0, min(1.0, (reach - k + 0.6) / 0.6)) if n > 1 else _ease(t / 0.6)
        if p <= 0:
            continue
        col = brand.PINK if k == hl else brand.CYAN
        r = int(lw * (1.9 if k == hl else 1.3))
        d.ellipse([px - r, py - r, px + r, py + r], fill=col, outline=brand.WHITE, width=max(2, lw // 3))
        txt = _fmt(v * _ease(p), dec, pre, unit, loc)
        tx = min(max(px - fv.getlength(txt) / 2, x0), x1 - fv.getlength(txt))
        d.text((tx, py - r - vh * 1.35), txt, font=fv, fill=brand.PINK if k == hl else brand.WHITE)
    _note(d, spec, x0, x1, y1 - note_h + 4, h)
    return img.convert("RGB")


def _wrap(text_words, font, width):
    lines, cur = [], []
    for wd in text_words:
        if cur and font.getlength(" ".join(cur + [wd])) > width:
            lines.append(cur)
            cur = []
        cur.append(wd)
    return lines + ([cur] if cur else [])


def quote_frame(base, spec, t, w, h):
    """A quote card: the exact words someone said appear word by word (~8 words/s), words listed in `pink` light up,
    then who said it and where. Nov 22: Rockstar interviews and streamer stories have no numbers to chart, and a
    trailer clip under our voice isn't original; their own words in our typography is (keep quotes short and exact)."""
    img = base.copy().convert("RGBA")
    x0, y0, x1, y1 = _region(w, h)
    _panel(img, (x0, y0, x1, y1))
    d = ImageDraw.Draw(img)
    words = str(spec["text"]).split()
    pink = {p.lower().strip(".,!?\"'") for p in spec.get("pink", []) for p in str(p).split()}
    who_font = brand.font(brand.BODY_FONT, max(int(w * 0.032), int((y1 - y0) * 0.065)))
    mark_font = brand.font(brand.HEADLINE_FONT, int((y1 - y0) * 0.30))
    top = y0 + int((y1 - y0) * 0.17)
    room = (y1 - y0) * 0.80 - (top - y0) - who_font.getbbox("Ay")[3] * 1.6
    size = int(w * 0.075)
    while True:
        f = brand.font(brand.BODY_FONT, size)
        lines = _wrap(words, f, (x1 - x0) * 0.92)
        lh = f.getbbox("Ay")[3] * 1.22
        if len(lines) * lh <= room or size <= int(w * 0.034):
            break
        size -= 2
    block = len(lines) * lh + (who_font.getbbox("Ay")[3] * 1.6 if spec.get("who") else 0)
    top = max(top, y0 + ((y1 - y0) - block) / 2)  # centre the quote in the panel when it's short
    if spec.get("mark", True):
        d.text((x0, y0 - int((y1 - y0) * 0.06)), "“", font=mark_font, fill=brand.PINK)
    shown = len(words) * _ease((t - 0.15) / max(0.6, len(words) / 8))
    k = 0
    for row, line in enumerate(lines):
        x = x0 + ((x1 - x0) - f.getlength(" ".join(line))) / 2
        y = top + row * lh
        for wd in line:
            on = k < shown
            key = wd.lower().strip(".,!?\"'")
            col = (brand.PINK if key in pink else brand.WHITE) if on else (70, 52, 92)
            d.text((x, y), wd, font=f, fill=col)
            x += f.getlength(wd + " ")
            k += 1
    if spec.get("who") and shown >= len(words):
        who = str(spec["who"])
        d.text(((x0 + x1) / 2 - who_font.getlength(who) / 2, top + len(lines) * lh + lh * 0.35), who, font=who_font,
               fill=brand.CYAN)
    _note(d, spec, x0, x1, y1 - int(h * 0.028) + 4, h)
    return img.convert("RGB")


GOOD = {"in", "yes", "sí", "si", "real", "true", "✓"}


def _list_labels(spec, w, x0, x1, row, fg):
    """Dec 22 (audit RV-5): each list row's (font, label as drawn, cut?). A label longer than the room left of its tag
    pill ran under it ("Llama a Paradise Taxi" lost its "i" under "SÍ"): it shrinks down to 3.2% of the width, then
    ends in "…" (`w` is the short side, as in list_frame)."""
    out = []
    for label, tag in spec["items"][:6]:
        lab = str(label)
        pad = int(w * 0.018)
        bw = max(fg.getlength(str(tag)) + pad * 3, (fg.getbbox("A")[3] + pad * 2) * 1.6)
        room = (x1 - bw - int(w * 0.02)) - x0
        size = max(int(w * 0.04), min(int(row * 0.42), int(w * 0.065)))
        fl = brand.font(brand.BODY_FONT, size)
        while fl.getlength(lab) > room and size > int(w * 0.032):
            size -= 1
            fl = brand.font(brand.BODY_FONT, size)
        cut = fl.getlength(lab) > room
        while cut and len(lab) > 1 and fl.getlength(lab.rstrip() + "…") > room:
            lab = lab[:-1]
        out.append((fl, lab.rstrip() + "…" if cut else lab, cut))
    return out


def list_cuts(spec, w=1080, h=1920):
    """The list card's labels that can't fit beside their tag pill even at the smallest size (drawn cut with "…")."""
    if (spec or {}).get("type") != "list" or not spec.get("items"):
        return []
    x0, y0, x1, y1 = _region(w, h)
    w = min(w, h)
    title_h = int(brand.font(brand.HEADLINE_FONT, int(w * 0.05)).getbbox("A")[3] * 1.5) if spec.get("title") else 0
    row = (y1 - y0 - (int(h * 0.028) if spec.get("note") else 0) - title_h) / max(1, len(spec["items"][:6]))
    fg = brand.font(brand.HEADLINE_FONT, max(int(w * 0.04), min(int(row * 0.46), int(w * 0.07))))
    return [str(it[0]) for it, (_, _, cut) in zip(spec["items"][:6], _list_labels(spec, w, x0, x1, row, fg)) if cut]


def list_frame(base, spec, t, w, h):
    """A checklist: rows pop in one after another, each with a tag on the right (IN / CUT, YES / NO, REAL / FAKE).
    Tags in GOOD (or spec["good"]) are cyan, the rest pink. Nov 22 evening (owner: facts only, no footage)."""
    img = base.copy().convert("RGBA")
    x0, y0, x1, y1 = _region(w, h)
    _panel(img, (x0, y0, x1, y1))
    d = ImageDraw.Draw(img)
    w = min(w, h)  # Nov 25: size by the short side (16:9 rows/tags overlapped like the quiz card did); Shorts unchanged
    items = spec["items"][:6]
    good = {str(g).lower() for g in spec.get("good", [])} or GOOD
    note_h = int(h * 0.028) if spec.get("note") else 0
    title_h = 0
    if spec.get("title"):
        ft = brand.font(brand.HEADLINE_FONT, int(w * 0.05))
        d.text(((x0 + x1) / 2 - ft.getlength(spec["title"]) / 2, y0), spec["title"], font=ft, fill=brand.WHITE)
        title_h = int(ft.getbbox("A")[3] * 1.5)
    row = (y1 - y0 - note_h - title_h) / max(1, len(items))
    fg = brand.font(brand.HEADLINE_FONT, max(int(w * 0.04), min(int(row * 0.46), int(w * 0.07))))
    for k, ((label, tag), (fl, lab, _)) in enumerate(zip(items, _list_labels(spec, w, x0, x1, row, fg))):
        p = _ease((t - 0.15 - 0.4 * k) / 0.35)
        if p <= 0:
            continue
        cy = y0 + title_h + k * row + row / 2
        shift = (1 - p) * w * 0.08
        d.text((x0 + shift, cy - fl.getbbox("Ay")[3] / 2), lab, font=fl, fill=brand.WHITE)
        tg = str(tag)
        col = brand.CYAN if tg.lower() in good else brand.PINK
        tw = fg.getlength(tg)
        pad = int(w * 0.018)
        bh = fg.getbbox("A")[3] + pad * 2
        bx1 = x1 - shift * 0.5
        bw = max(tw + pad * 3, bh * 1.6)
        d.rounded_rectangle([bx1 - bw, cy - bh / 2, bx1, cy + bh / 2], radius=int(bh / 2), fill=col)
        d.text((bx1 - bw / 2 - tw / 2, cy - bh / 2 + pad * 0.7), tg, font=fg, fill=(13, 7, 23))
    _note(d, spec, x0, x1, y1 - note_h + 4, h)
    return img.convert("RGB")


def text_frame(base, spec, t, w, h):
    """A big statement card (a hook or the closing question): the words appear one by one, `pink` words light up,
    optional `sub` line under it. Same engine as the quote card, without quote marks."""
    return quote_frame(base, {**spec, "mark": False, "who": spec.get("sub")}, t, w, h)


def quiz_frame(base, spec, t, w, h):
    """A quiz question (Nov 22 evening, owner: "how much do you know" Shorts): `q` on top, `options` as A/B/C rows
    popping in, a countdown bar while the viewer guesses. With `"reveal": true` (the answer segment) the right option
    (`answer`, 0-based) turns cyan with a check and the others fade. Optional `tag` ("1/3") top-left."""
    img = base.copy().convert("RGBA")
    x0, y0, x1, y1 = _region(w, h)
    _panel(img, (x0, y0, x1, y1))
    d = ImageDraw.Draw(img)
    opts = [str(o) for o in spec["options"][:4]]
    ans, reveal = spec.get("answer", 0), bool(spec.get("reveal"))
    # Nov 25 (15-min trivia video): sizes follow the SHORT side, so a 16:9 card gets the same lettering as a Short
    # (sizing by width made 1920-wide quiz text ~1.8x too big and the A/B/C rows overlapped). Shorts are unchanged.
    w = min(w, h)
    if spec.get("tag"):
        ftag = brand.font(brand.HEADLINE_FONT, int(w * 0.04))
        d.text((x0, y0 - int(h * 0.004)), str(spec["tag"]), font=ftag, fill=brand.CYAN)
    qsize = int(w * 0.058)
    while True:
        fq = brand.font(brand.BODY_FONT, qsize)
        lines = _wrap(str(spec["q"]).split(), fq, (x1 - x0) * 0.94)
        if len(lines) <= 2 or qsize <= int(w * 0.04):
            break
        qsize -= 2
    lh = fq.getbbox("Ay")[3] * 1.18
    qy = y0 + int(h * 0.03)
    for k, line in enumerate(lines):
        txt = " ".join(line)
        d.text(((x0 + x1) / 2 - fq.getlength(txt) / 2, qy + k * lh), txt, font=fq, fill=brand.WHITE)
    top = qy + len(lines) * lh + int(h * 0.018)
    bottom = y1 - int(h * 0.03)
    row = (bottom - top) / max(1, len(opts))
    fo = brand.font(brand.BODY_FONT, max(int(w * 0.04), min(int(row * 0.40), int(w * 0.055))))
    fl = brand.font(brand.HEADLINE_FONT, max(int(w * 0.04), min(int(row * 0.42), int(w * 0.06))))
    for k, o in enumerate(opts):
        p = 1.0 if reveal else _ease((t - 0.1 - 0.18 * k) / 0.3)
        if p <= 0:
            continue
        cy = top + k * row + row / 2
        right = reveal and k == ans
        faded = reveal and k != ans
        fill = brand.CYAN if right else ((60, 44, 82) if faded else (40, 24, 66))
        d.rounded_rectangle([x0, cy - row * 0.38, x1, cy + row * 0.38], radius=int(row * 0.2), fill=fill,
                            outline=None if right else brand.PINK + (90,), width=2)
        letter = "ABCD"[k]
        d.text((x0 + int(w * 0.025), cy - fl.getbbox("A")[3] / 2 - 2), letter, font=fl,
               fill=(13, 7, 23) if right else (brand.PINK if not faded else (110, 80, 120)))
        tx = x0 + int(w * 0.10)
        d.text((tx, cy - fo.getbbox("Ay")[3] / 2), o, font=fo,
               fill=(13, 7, 23) if right else ((130, 110, 150) if faded else brand.WHITE))
        if right:  # a drawn check mark (the brand fonts have no check glyph)
            cx, sz = tx + fo.getlength(o) + int(w * 0.035), int(row * 0.16)
            d.line([(cx, cy), (cx + sz * 0.8, cy + sz * 0.8), (cx + sz * 2.2, cy - sz * 0.9)], fill=(13, 7, 23),
                   width=max(4, int(w * 0.008)), joint="curve")
    if not reveal:  # countdown bar while the viewer guesses
        frac = max(0.0, 1 - max(0.0, t - 0.6) / max(0.5, spec.get("think", 2.5)))
        bw = (x1 - x0) * frac
        d.rounded_rectangle([x0, y1 - int(h * 0.016), x0 + max(int(h * 0.01), bw), y1 - int(h * 0.006)],
                            radius=int(h * 0.005), fill=brand.PINK)
    return img.convert("RGB")


_MAP = {}


def load_map(strict=False):
    """The official map image (loaded once). Dec 22 (audit RV-6): `strict` (video renders) stops when only the 2900 px
    fallback poster is there (the HD download failed): a softer map in a publishable Short is never silent.
    VR_MAP_POSTER_OK=1 allows it for one deliberate render."""
    import os
    from . import mappins
    if "img" not in _MAP:
        _MAP["img"] = mappins.map_image()
    if strict and _MAP["img"].size[0] < POSTER_W and os.environ.get("VR_MAP_POSTER_OK") != "1":
        raise RuntimeError(f"the HD map ({mappins.HD_MAP.relative_to(mappins.ROOT)}) is missing and its download "
                           f"failed: map cards would use the 2900 px poster. Fetch it again, or set "
                           f"VR_MAP_POSTER_OK=1 for a deliberate low-resolution render")
    return _MAP["img"]


MAP_AREA = (200, 200, 5575, 7700)  # the printed map inside the poster's white grid border (5775 x 7900 poster)
MAP_ARTWORK = [(3950, 6200, 5250, 7350), (420, 380, 1420, 1520)]  # seal + "LEONIDA" title; the "Visit Leonida" legend
POSTER_W = 5775  # the HD printable poster the two boxes above are measured on
# Dec 22 (audit RV-1): on a Short the final pin stays between 30% and 55% of the frame height (headline slab + series
# badge above, captions at ~65-70%); a pin (ring radius ~6% of the height) centred in CAPTION_BAND_V sits under them.
PIN_BAND_V = (0.30, 0.55)
PIN_MAX_V = 0.58
CAPTION_BAND_V = (PIN_MAX_V, 0.76)


def _geom(W):
    """Dec 22 (audit RV-6): MAP_AREA / MAP_ARTWORK scaled to the map image in use (the 2900 px fallback poster has the
    same layout at half the size; absolute HD pixels let its white border and the seal back into frame)."""
    k = W / POSTER_W
    return tuple(v * k for v in MAP_AREA), [tuple(v * k for v in b) for b in MAP_ARTWORK]


def _map_view(W, H, tx, ty, cx, cy, vw, vh, e=1.0):
    """Top-left of a map view centred on (cx, cy): kept inside the printed map and off the poster's artwork, with the
    target (tx, ty) between 15% and 85% of the frame (moves blend in with `e`, so a zoom never jumps)."""
    # Nov 24 review: zooms near the coast showed the poster's white border (grid ruler digits, a cut-off "L").
    # Keep the view inside the printed map (MAP_AREA); while the view is still wider than it, keep it all in view.
    (ax0, ay0, ax1, ay1), artwork = _geom(W)

    def _fit(c, v, a0, a1, full):
        lo, hi = min(a0, a1 - v), max(a0, a1 - v)
        return max(0, min(full - v, max(lo, min(hi, c - v / 2)))) if v <= full else (full - v) / 2
    x0, y0 = _fit(cx, vw, ax0, ax1, W), _fit(cy, vh, ay0, ay1, H)
    # ...and slide a zoomed view off the poster's own artwork (the "GREAT STATE OF LEONIDA" seal + title, the legend):
    # the smallest move that keeps the pin between 15% and 85% of the frame, blended in with the zoom (no jump).
    # Dec 22 (audit RV-1): on a Short, first try only moves that keep the pin in PIN_BAND_V (Toros in Southside went up
    # to 63% of the frame, under the captions, when a sideways move kept it in the middle).
    bands = (PIN_BAND_V, (0.15, 0.85)) if vh > vw else ((0.15, 0.85),)
    for bx0, by0, bx1, by1 in artwork:
        if x0 < bx1 and x0 + vw > bx0 and y0 < by1 and y0 + vh > by0 and not (bx0 <= tx <= bx1 and by0 <= ty <= by1):
            moves = []
            for lo, hi in bands:
                for nx, ny in ((bx0 - vw, y0), (bx1, y0), (x0, by0 - vh), (x0, by1)):
                    ok = (0.15 <= (tx - nx) / vw <= 0.85 and lo <= (ty - ny) / vh <= hi and ax0 <= nx and
                          nx + vw <= ax1 and ay0 <= ny and ny + vh <= ay1)
                    if ok:
                        moves.append((abs(nx - x0) + abs(ny - y0), nx, ny))
                if moves:
                    break
            if moves:
                _, nx, ny = min(moves)
                x0, y0 = x0 + (nx - x0) * e, y0 + (ny - y0) * e
    if vw > W:                                # wider than the map: centre it on a dark band
        x0 = (W - vw) / 2
    return x0, y0


def _fit_zoom(W, H, tx, ty, vw, vh, floor=0.6):
    """Dec 22 (audit RV-1): the final (vw, vh) of a zoom on a Short. Near the printed map's south edge (Mile Zero, Key
    Lento) or above the seal the view can't move down any further, so the pin ended at 61-66% of the frame, under the
    captions. Zooming in a little brings it back up (zooming out only pushes it lower there), down to `floor` x the
    planned size (the same holds for a pin pressed against the north edge); 16:9 views and pins already in PIN_BAND_V
    keep the planned size."""
    if vh <= vw:
        return vw, vh
    k = 1.0
    while True:
        x0, y0 = _map_view(W, H, tx, ty, tx, ty, vw * k, vh * k, 1.0)
        if PIN_BAND_V[0] <= (ty - y0) / (vh * k) <= PIN_BAND_V[1] or k <= floor:
            return vw * k, vh * k
        k = max(floor, k * 0.97)


def _map_crop(im, x0, y0, vw, vh, w, h):
    frame = im.crop((int(x0), int(y0), int(x0 + vw), int(y0 + vh))).resize((w, h), Image.BILINEAR)
    return frame.copy() if vw > im.size[0] else frame


def map_frame(base, spec, t, w, h):
    """A "where is it" card (owner approved Nov 24: the official map with pins/zoom in videos): Rockstar's official
    Leonida map, starting on the whole state and zooming to `at` (a place printed on the map, a grid cell like "G7", or
    [x, y] fractions; `dx`/`dy` nudge it), then a pulsing numbered pin and our `label`. Spec: {"type": "map",
    "at": "Kelly County", "label": "UFO · after 2 AM", "n": 1, "to": 0.28 (final visible width share)}."""
    from . import mappins
    load_map()
    if spec.get("style", "zoom") != "zoom":  # Phase 3 #5: route / steps / area variants (map_styles below)
        return MAP_STYLES[spec["style"]](spec, t, w, h)
    im = _MAP["img"]
    W, H = im.size
    fx, fy = mappins.where(spec.get("at", "Vice City"))
    tx, ty = (fx + spec.get("dx", 0)) * W, (fy + spec.get("dy", 0)) * H
    dur = max(spec.get("_dur", 4.0), 0.5)
    p = min(1.0, t / (dur * 0.55))
    e = 1 - (1 - p) ** 3
    vh0 = min(H, W * h / w)                   # start: the whole map (height on a Short, width on a 16:9 video)
    sx, sy = W / 2, H / 2
    if spec.get("z0"):  # after a payoff hook already showed the pin: start closer, on the spot, and push in
        vh0, sx, sy = min(vh0, W * float(spec["z0"]) * h / w), tx, ty
    vh1 = _fit_zoom(W, H, tx, ty, W * float(spec.get("to", 0.28)), W * float(spec.get("to", 0.28)) * h / w)[1]
    vh = vh0 * (1 - e) + vh1 * e
    vw = vh * w / h
    cx = sx * (1 - e) + tx * e
    cy = sy * (1 - e) + ty * e
    x0, y0 = _map_view(W, H, tx, ty, cx, cy, vw, vh, e)
    frame = _map_crop(im, x0, y0, vw, vh, w, h)
    d = ImageDraw.Draw(frame)
    px, py = (tx - x0) / vw * w, (ty - y0) / vh * h
    if p >= 1.0:
        k = (t - dur * 0.55) * FPS
        pulse = 1 + 0.18 * abs((k / FPS * 2) % 2 - 1)
        mappins._pin(d, px, py, spec.get("n", ""), 1.9 * pulse)
        if spec.get("label"):
            mappins._label(d, px, py, spec["label"], 1.6, w, spec.get("side"))
    return _map_finish(frame, d, spec, w, h)


def _map_finish(frame, d, spec, w, h):
    """Credit line + the numbered-series badge, shared by every map style."""
    f = brand.font(brand.BODY_FONT, 26)
    credit = "Mapa: Rockstar Games (oficial)" if spec.get("locale") == "es" else "Map: Rockstar Games (official)"
    # Dec 22 (audit RV-2/RV-3): on the same dark plate as the source line (white on the cyan map read at ~1.3:1, and a
    # state-wide view now ends on the seal's "LEONIDA" lettering)
    _plated_text(frame, (w - f.getlength(credit) - 24, h - 130), credit, f, (255, 255, 255))
    badge = _badge(spec, w, h)
    if badge:
        txt, fb, box, pad = badge
        d.rounded_rectangle(box, radius=int(fb.size * 0.35), fill=brand.PINK, outline=(255, 255, 255), width=3)
        d.text((box[0] + pad, box[1] + pad - fb.size * 0.06), txt, font=fb, fill=(255, 255, 255))
    return frame


def _badge(spec, w, h):
    """The numbered-series badge of a map card on a Short: (text, font, box, pad), or None."""
    if not (spec.get("type", "map") == "map" and spec.get("spot") and h > w):
        return None
    # Nov 26 (owner APPROVE: numbered map series, studio/mapseries.py): "MAP SPOT #7" just under the headline slab
    # (which ends at ~24% of a Short), inside the safe zone, clear of the pin in the middle
    es = spec.get("locale") == "es" or spec.get("spot_lang") == "es"
    txt = ("LUGAR" if es else "MAP SPOT") + f" #{spec['spot']}"
    fb = brand.font(brand.HEADLINE_FONT, int(h * 0.024))
    # Dec 22 (audit RV-8): a 2-line headline slab ends at ~31% and hid the badge completely; make_video passes the
    # slab's real bottom (`_slab_y1`, share of the height) and the badge goes under it
    bx, pad = int(w * 0.045), int(h * 0.009)
    by = max(int(h * 0.262), int(float(spec.get("_slab_y1") or 0) * h) + int(h * 0.012))
    return txt, fb, (bx, by, bx + fb.getlength(txt) + 2 * pad, by + fb.size + 2 * pad), pad


# ---------- map styles (owner Nov 26, Phase 3 #5: "Do not make every map video look identical") ----------
# "zoom" (default): whole state -> pin. "route": a traced line from a place viewers know to the spot, then a push-in
# (a direction, not a road route: the label says "from"). "steps": numbered stops one after another (a how-to path).
# "area": a pulsing search circle for spots that guides only give as an area ("around Cottonmouth Lake"): honest when
# guides differ, instead of a precise-looking pin.

def _ease(p):
    p = max(0.0, min(1.0, p))
    return 1 - (1 - p) ** 3


def _pt(mappins, at, im):
    fx, fy = mappins.where(at)
    return fx * im.size[0], fy * im.size[1]


def _span_view(im, pts, w, h, pad=1.7, min_share=0.22):
    """A view (cx, cy, vw, vh) that shows every point, at least `min_share` of the map's width wide."""
    W, H = im.size
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]
    cx, cy = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2
    need_w = max((max(xs) - min(xs)) * pad, (max(ys) - min(ys)) * pad * w / h, W * min_share)
    # never wider than the map can fill: no black bands (Phase 6 check). Dec 22 (audit RV-3): capped at the PRINTED map
    # (MAP_AREA), not the whole poster: at the poster's full height the view showed its white border + ruler digits
    (ax0, ay0, ax1, ay1), _ = _geom(W)
    vw = min(need_w, ax1 - ax0, (ay1 - ay0) * w / h)
    return cx, cy, vw, vw * h / w


def _to_frame(pt, x0, y0, vw, vh, w, h):
    return (pt[0] - x0) / vw * w, (pt[1] - y0) / vh * h


def map_route(spec, t, w, h):
    from . import mappins
    im = _MAP["img"]
    a, b = _pt(mappins, spec.get("from", "Vice City"), im), _pt(mappins, spec.get("at", "Vice City"), im)
    via = [_pt(mappins, v, im) for v in spec.get("via", [])]
    path = [a] + via + [b]
    dur = max(spec.get("_dur", 4.0), 0.5)
    draw_p = _ease(t / (dur * 0.5))                 # the line traces in the first half
    zoom_p = _ease((t - dur * 0.55) / (dur * 0.35))  # then the camera pushes in on the spot
    cx0, cy0, vw0, vh0 = _span_view(im, path, w, h)
    vw1 = im.size[0] * float(spec.get("to", 0.28))
    vw1, vh1 = _fit_zoom(im.size[0], im.size[1], b[0], b[1], vw1, vw1 * h / w)  # Dec 22 (audit RV-1)
    vw, vh = vw0 + (vw1 - vw0) * zoom_p, vh0 + (vh1 - vh0) * zoom_p
    cx, cy = cx0 + (b[0] - cx0) * zoom_p, cy0 + (b[1] - cy0) * zoom_p
    x0, y0 = _map_view(im.size[0], im.size[1], b[0], b[1], cx, cy, vw, vh, 1.0)
    frame = _map_crop(im, x0, y0, vw, vh, w, h)
    d = ImageDraw.Draw(frame)
    seg = [(_to_frame(p, x0, y0, vw, vh, w, h)) for p in path]
    lens = [((seg[i + 1][0] - seg[i][0]) ** 2 + (seg[i + 1][1] - seg[i][1]) ** 2) ** 0.5 for i in range(len(seg) - 1)]
    total, left, pts = sum(lens) or 1, draw_p * (sum(lens) or 1), [seg[0]]
    for (p0, p1), L in zip(zip(seg, seg[1:]), lens):
        if left <= 0:
            break
        k = min(1.0, left / L) if L else 1.0
        pts.append((p0[0] + (p1[0] - p0[0]) * k, p0[1] + (p1[1] - p0[1]) * k))
        left -= L
    lw = max(6, int(w * 0.012))
    if len(pts) > 1:
        d.line(pts, fill=(20, 10, 30), width=lw + 6, joint="curve")
        d.line(pts, fill=brand.PINK, width=lw, joint="curve")
        hx, hy = pts[-1]
        r = lw * 1.3
        d.ellipse((hx - r, hy - r, hx + r, hy + r), fill=(255, 255, 255))
    sx, sy = seg[0]
    r = lw * 1.6
    d.ellipse((sx - r, sy - r, sx + r, sy + r), fill=brand.CYAN, outline=(255, 255, 255), width=3)
    if spec.get("from_label", spec.get("from")):
        mappins._label(d, sx, sy, spec.get("from_label") or spec["from"], 1.3, w, spec.get("from_side", "left"))
    if draw_p >= 1.0:
        bx, by = seg[-1]
        k = max(0.0, t - dur * 0.5) * FPS
        mappins._pin(d, bx, by, spec.get("n", ""), 1.9 * (1 + 0.18 * abs((k / FPS * 2) % 2 - 1)))
        if spec.get("label"):
            mappins._label(d, bx, by, spec["label"], 1.6, w, spec.get("side"))
    return _map_finish(frame, d, spec, w, h)


def _steps_view(im, pts, spec, w, h):
    """The steps card's view (x0, y0, vw, vh): every stop well inside the frame."""
    cx, cy, vw, vh = _span_view(im, pts, w, h, pad=1.9, min_share=float(spec.get("to", 0.3)))
    for _ in range(12):  # the view is pushed inside the printed map: widen it until every stop is well inside
        x0, y0 = _map_view(im.size[0], im.size[1], pts[-1][0], pts[-1][1], cx, cy, vw, vh, 1.0)
        fp = [_to_frame(p, x0, y0, vw, vh, w, h) for p in pts]
        # wider than this leaves black bands above/below the map. Dec 22 (audit RV-3): the printed map (MAP_AREA), not
        # the whole poster, so a state-wide path never shows the poster's white border with its ruler digits
        (ax0, ay0, ax1, ay1), _ = _geom(im.size[0])
        maxw = min(ax1 - ax0, (ay1 - ay0) * w / h)
        if all(0.12 * w <= x <= 0.88 * w and 0.15 * h <= y <= 0.85 * h for x, y in fp) or vw >= maxw:
            break
        vw = min(maxw, vw * 1.18)
        vh = vw * h / w
    return x0, y0, vw, vh


class _Size:
    """Geometry-only stand-in for the map image (the view maths only need its size)."""
    def __init__(self, size):
        self.size = size


def final_pins(spec, w, h):
    """Dec 22 (audit RV-1): where a finished map card's pin(s) sit on a w x h frame, [(x, y)] in pixels, by the same view
    maths as the renderer (the geometry scales with the map, so the 46 MB poster isn't needed)."""
    from . import mappins
    im = _MAP["img"] if "img" in _MAP else _Size((POSTER_W, 7900))
    W, H = im.size
    style = spec.get("style", "zoom")
    if style == "steps":
        stops = spec.get("steps") or [{"at": spec.get("at", "Vice City")}]
        pts = [_pt(mappins, s["at"], im) for s in stops]
        x0, y0, vw, vh = _steps_view(im, pts, spec, w, h)
        return [_to_frame(p, x0, y0, vw, vh, w, h) for p in pts]
    if style == "route":
        (tx, ty), to = _pt(mappins, spec.get("at", "Vice City"), im), float(spec.get("to", 0.28))
    else:
        fx, fy = mappins.where(spec.get("at", "Vice City"))
        tx, ty = (fx + spec.get("dx", 0)) * W, (fy + spec.get("dy", 0)) * H
        to = float(spec.get("to", 0.3 if style == "area" else 0.28))
    vw, vh = _fit_zoom(W, H, tx, ty, W * to, W * to * h / w)
    x0, y0 = _map_view(W, H, tx, ty, tx, ty, vw, vh, 1.0)
    return [_to_frame((tx, ty), x0, y0, vw, vh, w, h)]


def pin_under_captions(spec, w=1080, h=1920):
    """Dec 22 (audit RV-1): the height share of a final pin that sits under the captions on a Short (centre in
    CAPTION_BAND_V), else None. Unknown places / non-map cards: None (other checks report those)."""
    if (spec or {}).get("type") != "map" or h <= w:
        return None
    try:
        ys = [y / h for _, y in final_pins(spec, w, h)]
    except (KeyError, ValueError, TypeError):
        return None
    under = [y for y in ys if CAPTION_BAND_V[0] < y < CAPTION_BAND_V[1]]
    return round(max(under), 3) if under else None


def map_steps(spec, t, w, h):
    from . import mappins
    im = _MAP["img"]
    stops = spec.get("steps") or [{"at": spec.get("at", "Vice City"), "label": spec.get("label", "")}]
    pts = [_pt(mappins, s["at"], im) for s in stops]
    dur = max(spec.get("_dur", 4.0), 0.5)
    x0, y0, vw, vh = _steps_view(im, pts, spec, w, h)
    frame = _map_crop(im, x0, y0, vw, vh, w, h)
    d = ImageDraw.Draw(frame)
    each = dur * 0.8 / len(stops)
    fp = [_to_frame(p, x0, y0, vw, vh, w, h) for p in pts]
    shown = [i for i in range(len(stops)) if t >= i * each]
    if len(shown) > 1:
        d.line([fp[i] for i in shown], fill=brand.PINK, width=max(5, int(w * 0.009)))
    # Dec 22 (audit RV-3): a label never covers another stop's pin ring (all stops, so a label doesn't sit where a later
    # pin appears) or an earlier label ("Dexter" ran over pin 2)
    ring = 26 * 1.6 * 1.9
    labels = []
    for i in shown:
        k = (t - i * each) * FPS
        grow = min(1.0, k / (0.25 * FPS))
        px, py = fp[i]
        mappins._pin(d, px, py, stops[i].get("n", i + 1), 1.6 * max(0.3, grow))
        if stops[i].get("label") and grow >= 1.0:
            taken = [(x - ring, y - ring, x + ring, y + ring) for j, (x, y) in enumerate(fp) if j != i] + labels
            labels.append(mappins._place_label(d, px, py, stops[i]["label"], 1.3, w, h, taken, stops[i].get("side")))
    return _map_finish(frame, d, spec, w, h)


def map_area(spec, t, w, h):
    from . import mappins
    im = _MAP["img"]
    c = _pt(mappins, spec.get("at", "Vice City"), im)
    c = (c[0] + spec.get("dx", 0) * im.size[0], c[1] + spec.get("dy", 0) * im.size[1])
    dur = max(spec.get("_dur", 4.0), 0.5)
    e = _ease(t / (dur * 0.55))
    W, H = im.size
    vh0, vh1 = min(H, W * h / w), W * float(spec.get("to", 0.3)) * h / w
    vh1 = _fit_zoom(W, H, c[0], c[1], vh1 * w / h, vh1)[1]  # Dec 22 (audit RV-1)
    vh = vh0 * (1 - e) + vh1 * e
    vw = vh * w / h
    cx, cy = W / 2 * (1 - e) + c[0] * e, H / 2 * (1 - e) + c[1] * e
    x0, y0 = _map_view(W, H, c[0], c[1], cx, cy, vw, vh, e)
    frame = _map_crop(im, x0, y0, vw, vh, w, h).convert("RGBA")
    if e >= 0.99:
        px, py = _to_frame(c, x0, y0, vw, vh, w, h)
        r = float(spec.get("r", 0.025)) * W / vw * w
        k = (t - dur * 0.55) * 2
        rr = r * (1 + 0.06 * abs(k % 2 - 1))
        layer = Image.new("RGBA", frame.size, (0, 0, 0, 0))
        dl = ImageDraw.Draw(layer)
        dl.ellipse((px - rr, py - rr, px + rr, py + rr), fill=brand.PINK + (70,), outline=brand.PINK + (255,),
                   width=max(4, int(w * 0.007)))
        frame = Image.alpha_composite(frame, layer)
        d = ImageDraw.Draw(frame)
        lab = spec.get("label") or ("Busca por aquí" if spec.get("locale") == "es" else "Search this area")
        tw = brand.font(brand.BODY_FONT, int(26 * 1.6)).getlength(lab)
        # centred under the circle, never on top of it
        mappins._label(d, px - tw / 2 - 12 * 1.6 - 40 * 1.6, py + rr + 40, lab, 1.6, w, "right")
    frame = frame.convert("RGB")
    return _map_finish(frame, ImageDraw.Draw(frame), spec, w, h)


MAP_STYLES = {"route": map_route, "steps": map_steps, "area": map_area}


DRAW = {"bars": bars_frame, "counter": counter_frame, "line": line_frame, "quote": quote_frame, "list": list_frame,
        "text": text_frame, "quiz": quiz_frame, "map": map_frame}


def _source_line(img, spec, w, h):
    """A small on-screen source under the card ("src": "Metacritic · VGC"): YouTube's July 2026 originality guidance
    rewards visible research; viewers see where a number comes from (owner rule: facts checked in 2+ sources)."""
    d = ImageDraw.Draw(img)
    x0, y0, x1, y1 = _region(w, h)
    if spec.get("type") == "tier" and h > w:  # the taller Shorts board starts higher; keep the source above it
        from .vicecards import TIER_BOX_V
        y0 = int(TIER_BOX_V[1] * h)
    label = ("Fuente: " if spec.get("locale") == "es" else "Source: ") + str(spec["src"])
    size = int(min(w, h) * 0.026)
    fn = brand.font(brand.BODY_FONT, size)
    badge = _badge(spec, w, h)
    if badge:
        # Dec 22 (audit RV-2): on a numbered map card the centred line ran across the MAP SPOT / LUGAR badge; it goes
        # beside the badge (same row) when it fits there at a readable size, else under the badge
        bx0, by0, bx1, by1 = badge[2]
        gap = int(w * 0.025)
        fs = size
        while brand.font(brand.BODY_FONT, fs).getlength(label) > x1 - bx1 - gap and fs > int(size * 0.8):
            fs -= 1
        if brand.font(brand.BODY_FONT, fs).getlength(label) <= x1 - bx1 - gap:
            fn = brand.font(brand.BODY_FONT, fs)
            lx, y = bx1 + gap, (by0 + by1) / 2 - fs * 0.62
        else:
            x0 = bx0
            while fn.getlength(label) > (x1 - x0) and size > 12:
                size -= 1
                fn = brand.font(brand.BODY_FONT, size)
            lx, y = bx0, by1 + int(h * 0.012)
    else:
        while fn.getlength(label) > (x1 - x0) and size > 12:
            size -= 1
            fn = brand.font(brand.BODY_FONT, size)
        # vertical: above the card (two-line captions reach up to ~60% of the height); 16:9: under it
        y = y0 - int(size * 1.55) if h > w else y1 + int(h * 0.02)
        lx = (x0 + x1) / 2 - fn.getlength(label) / 2
    # Dec 22 (audit RV-2): lavender text straight on the bright map read at ~1.4:1; a dark plate under it (as the
    # kinetic sub lines have) keeps it readable on any card
    _plated_text(img, (lx, y), label, fn, (200, 190, 220))
    return img


def _plated_text(img, xy, text, fn, fill):
    """Text on a dark rounded plate (13, 7, 23 at 200/255), drawn in place: readable on the bright map or a photo."""
    l, t, r, b = ImageDraw.Draw(img).textbbox(xy, text, font=fn)
    px, py = int(fn.size * 0.45), int(fn.size * 0.22)
    box = (int(l - px), int(t - py), int(r + px), int(b + py))
    region = img.crop(box).convert("RGBA")
    plate = Image.new("RGBA", region.size, (0, 0, 0, 0))
    ImageDraw.Draw(plate).rounded_rectangle((0, 0, region.size[0] - 1, region.size[1] - 1), radius=int(fn.size * 0.4),
                                             fill=(13, 7, 23, 200))
    img.paste(Image.alpha_composite(region, plate).convert(img.mode), box[:2])
    ImageDraw.Draw(img).text(xy, text, font=fn, fill=fill)


ZOOM = 1.12  # photo cards: the picture starts at 112% of the frame and slowly zooms in to 102%


# Dec 23 (fun-to-watch P9, "look": 2 only): neighbouring photo cards alternate a warm pink / cool cyan cast (a multiply
# over the picture, before the same darkening), so a cut between two similar night shots reads as a cut. Dec 24
# (review of the pilot): the plain multiply darkened every card by 4-20% and LOWERED the scene change at 12 of 12 cuts,
# so the tinted picture is brought back to the untinted picture's mean luma (_keep_luma): the cast changes the colour,
# not the brightness (offline on the pilot photos: +6% to +15% cut difference at 9 of 9 cuts).
TINTS = {"pink": (255, 196, 228), "cyan": (188, 244, 255)}
TINT_GAIN_MAX = 1.6  # never brighten a tinted picture more than this to win back its luma


def _luma(a):
    """Mean luma of an RGB array, with PIL's 'L' weights (ITU-R 601: 299/587/114)."""
    return float((a[..., 0] * 0.299 + a[..., 1] * 0.587 + a[..., 2] * 0.114).mean())


def _keep_luma(tinted, plain):
    """The tinted picture scaled so its mean luma equals the untinted picture's. A plain scale-and-clip loses the
    highlights that clip, so the scale is found by bisection on the clipped result (capped at TINT_GAIN_MAX)."""
    import numpy as np
    a = np.asarray(tinted, dtype=np.float32)
    s = a[::3, ::3]  # every 3rd pixel each way: the same mean to well under 1%, ~9x less work per bisection step
    target = _luma(np.asarray(plain, dtype=np.float32)[::3, ::3])
    if target <= 0 or _luma(s) <= 0:
        return tinted
    lo, hi = 1.0, TINT_GAIN_MAX
    if _luma(np.clip(s * hi, 0, 255)) <= target:
        lo = hi
    else:
        for _ in range(20):
            mid = (lo + hi) / 2
            if _luma(np.clip(s * mid, 0, 255)) < target:
                lo = mid
            else:
                hi = mid
    return Image.fromarray(np.clip(np.rint(a * lo), 0, 255).astype(np.uint8), "RGB")


def _photo_base(path, w, h, tint=None):
    """Photo cards (owner approved Nov 24): the screenshot cover-cropped to ZOOM x the frame, darkened with a top/bottom
    gradient and a purple shade so neon lettering reads on any picture. None if the file is missing. `tint` (look 2):
    a TINTS name; None = exactly the old picture."""
    from PIL import ImageEnhance
    root = Path(__file__).resolve().parent.parent
    f = Path(path) if Path(path).is_absolute() else root / path
    if not f.exists():
        return None
    from . import officialhd
    f = officialhd.best(f)  # Nov 24: the 4K original (a 9:16 slice of a 1920 px shot was blown up ~2.2x)
    W, H = int(w * ZOOM), int(h * ZOOM)
    im = Image.open(f).convert("RGB")
    r = max(W / im.width, H / im.height)
    im = im.resize((int(im.width * r) + 1, int(im.height * r) + 1), Image.LANCZOS)
    left, top = (im.width - W) // 2, (im.height - H) // 2
    im = im.crop((left, top, left + W, top + H))
    if "media/art/" in f.as_posix():  # Dec 24: our own drawings are made dark for lettering already (tools/art/)
        return im
    # Nov 24 "hook v2" (owner: full creative access): the picture was darkened so much it read as a plain dark set.
    # Brighter and punchier now; the dark band sits only where text goes (logo/slab on top, captions at the bottom).
    im = ImageEnhance.Brightness(im).enhance(0.72)
    im = ImageEnhance.Contrast(im).enhance(1.08)
    im = ImageEnhance.Color(im).enhance(1.25)
    if tint in TINTS:
        from PIL import ImageChops
        im = _keep_luma(ImageChops.multiply(im, Image.new("RGB", im.size, TINTS[tint])), im)
    grad = Image.new("L", (1, H))
    for y in range(H):  # 0 = full picture, 255 = night purple
        v = y / H
        top = max(0.0, (0.16 - v) / 0.16)            # logo + headline slab
        bottom = max(0.0, (v - 0.58) / 0.42)         # captions and YouTube's own buttons
        grad.putpixel((0, y), int(255 * min(0.92, 0.22 + 0.55 * top + 0.70 * bottom ** 1.2)))
    shade = Image.new("RGB", (W, H), (14, 4, 30))
    return Image.composite(shade, im, grad.resize((W, H)))


def _card_photo(bgname, w, h, tint=None):
    """The picture a card names ("photo:<file>"), or None for a card without one. A named picture that isn't there stops
    the render (Dec 27: a git sync during a render removed two for a moment; the cards came out on the plain sunset)."""
    if not bgname.startswith("photo:"):
        return None
    photo = _photo_base(bgname[6:], w, h, tint)
    if photo is None:
        raise FileNotFoundError(f"card picture missing: {bgname[6:]} (is a git sync running? render again)")
    return photo


def moving_file(spec):
    """Dec 30: a card with "moving": true plays the short loop next to its own drawing (media/art/<name>.mp4, made by
    tools/art3d/mini.py) instead of the still picture. None for every other card. Only our own drawings can move:
    no footage of any kind gets in this way."""
    from . import cardphotos
    bg = str((spec or {}).get("bg", ""))
    moving = (spec or {}).get("moving", False)
    if moving is not True:
        if moving in (False, None):
            return None
        raise ValueError(f'"moving" must be true or left out, not {moving!r}')  # renderdeps looks for exactly this word
    if not cardphotos.own_art(bg):
        raise ValueError(f"moving: only our own drawings can move, not {bg or 'a card without a picture'}")
    f = Path(__file__).resolve().parent.parent / bg[6:].replace(".jpg", ".mp4")
    if not f.exists():
        raise FileNotFoundError(f"moving picture missing: {f.name} (tools/art3d/mini.py <scene> media/art/{f.name})")
    return f


def _moving(f, w, h):
    """(pictures of the loop at the card's zoom size, pictures per second)."""
    W, H = int(w * ZOOM), int(h * ZOOM)
    rate = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=r_frame_rate", "-of",
                           "csv=p=0", str(f)], capture_output=True, text=True, check=True).stdout.strip()
    num, den = (rate.split("/") + ["1"])[:2]
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(f), "-vf", f"scale={W}:{H}:force_original_aspect_ratio=increase:"
                          f"flags=lanczos,crop={W}:{H}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True, check=True).stdout
    size = W * H * 3
    pics = [Image.frombuffer("RGB", (W, H), raw[i:i + size], "raw", "RGB", 0, 1) for i in range(0, len(raw) - size + 1, size)]
    if not pics:
        raise ValueError(f"moving picture has no frames: {f}")
    return pics, float(num) / float(den or 1)


def _photo_frame(base, p, w, h, t=None, hook=False, beat=None):
    """Slow push-in over the card. On a Short's hook card (hook=True) the camera first punches in fast during the first
    0.45 s, so the opening frame moves (Nov 22 data: Shorts that open on motion got ~5x the views)."""
    s = ZOOM - 0.10 * max(0.0, min(1.0, p))
    if hook and t is not None:
        k = min(1.0, t / 0.45)
        s = ZOOM - 0.13 * (1 - (1 - k) ** 3) - 0.06 * max(0.0, min(1.0, p))
    if beat is not None and t is not None and t >= beat:  # Nov 24 review: a static card held 3+ s; a quick push-in
        k = min(1.0, (t - beat) / 0.16)                    # halfway through changes the picture without a cut
        s -= 0.06 * (1 - (1 - k) ** 3)
    cw, ch = int(w * s), int(h * s)
    x0, y0 = (base.width - cw) // 2, (base.height - ch) // 2
    return base.crop((x0, y0, x0 + cw, y0 + ch)).resize((w, h), Image.BILINEAR)


PAYOFF_TYPES = ("map", "tier", "versus", "list", "bars", "counter", "meter")  # cards whose finished state is an answer


def still(spec, w, h, out, seed=0):
    """The finished state of a card as a PNG (Nov 24 review: "show the payoff in the first frame"). A Short whose hook
    is a lettering card and whose next segment is one of PAYOFF_TYPES opens on this picture with the hook lettering
    over it, instead of a plain photo card, so the answer (the pin, the board) is on screen from frame one."""
    from . import vicecards
    kind = spec.get("type")
    draw = vicecards.DRAW.get(kind) or DRAW.get(kind, bars_frame)
    bgname = str(spec.get("bg", "vice" if kind in vicecards.DRAW else "gradient"))
    photo = _card_photo(bgname, w, h, spec.get("_tint"))
    sd = spec.get("seed", seed)
    if photo is not None:
        bg = _photo_frame(photo, 1.0, w, h)
    elif bgname == "vice":
        sk, horizon = vicecards.sky(w, h, sd)
        bg = vicecards.frame_bg(sk, horizon, 5.0, w, h)
    else:
        bg = _backdrop(w, h, seed=sd)
    spec = dict(spec, _dur=4.0, cover=True)
    spec.pop("src", None)  # one text layer: the source line comes back on the card's own segment
    spec.pop("spot", None)  # the series badge sits where the hook lettering goes: it shows on the map card itself
    draw(bg, spec, 60.0, w, h).convert("RGB").save(out, quality=95)
    return Path(out)


def _top_shade(w, h, upto=0.40):
    """A dark gradient only where the hook lettering sits (top), so the payoff picture keeps its colour below it."""
    m = Image.new("L", (1, h))
    for y in range(h):
        v = y / h
        m.putpixel((0, y), int(255 * max(0.0, min(0.86, (upto - v) / upto * 1.25))) if v < upto else 0)
    return m.resize((w, h)), Image.new("RGB", (w, h), (14, 4, 30))


def render(spec, dur, w, h, out, seed=0):
    """Write an mp4 (no audio) of the animated chart, dur seconds long; returns its path. The GTA 6-style cards
    (studio/vicecards.py: kinetic, countdown, versus, tier, headline) and any chart with "bg": "vice" play on the
    animated Vice City set (sunset, palms, scrolling neon grid); the rest keep the gradient backdrop."""
    from . import vicecards
    out = Path(out)
    kind = spec.get("type")
    draw = vicecards.DRAW.get(kind) or DRAW.get(kind, bars_frame)
    bgname = str(spec.get("bg", "vice" if kind in vicecards.DRAW else "gradient"))
    photo = _card_photo(bgname, w, h, spec.get("_tint"))
    loop = moving_file(spec)
    loop, loop_fps = _moving(loop, w, h) if loop else (None, 0)
    shade = None
    still_img = None
    if bgname.startswith("still:") and Path(bgname[6:]).exists():  # payoff hook: the next card's finished picture
        still_img = Image.open(bgname[6:]).convert("RGB").resize((w, h), Image.LANCZOS)
        shade = _top_shade(w, h, upto=float(spec.get("band_y1", 0.285)) + 0.12)
    vice = bgname == "vice" or bgname.startswith("still:")
    sd = spec.get("seed", seed)
    if vice:
        still, horizon = vicecards.sky(w, h, sd)
    elif photo is None:
        base = _backdrop(w, h, seed=sd)
    spec = dict(spec, _dur=dur)
    # a camera beat halfway through a long static lettering card on a Short (lists/boards/maps animate on their own)
    beat = dur * 0.5 if (h > w and dur > 2.8 and kind in ("text", "quote", "headline", "kinetic", "countdown") and
                         not spec.get("cover")) else None
    shift = 5.0 if spec.get("cover") and kind != "kinetic" else 0.0  # cover: show the finished card from frame one
    proc = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{w}x{h}",
                             "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "18",
                             "-pix_fmt", "yuv420p", str(out)], stdin=subprocess.PIPE)
    for f in range(max(1, int(round(dur * FPS)))):
        t = f / FPS
        if still_img is not None:  # payoff hook: a quick punch (106% -> 100% in 0.3 s), then a slight push; the answer
            k = 1 - (1 - min(1.0, t / 0.3)) ** 3  # stays where the next segment shows it (no drift under the lettering)
            sc = 1.06 - 0.06 * k + 0.02 * (t / max(dur, 0.1))
            big = still_img.resize((int(w * sc), int(h * sc)), Image.BILINEAR)
            bx, by = (big.width - w) // 2, (big.height - h) // 2
            bg = Image.composite(shade[1], big.crop((bx, by, bx + w, by + h)), shade[0])
        elif photo is not None:  # Nov 24 photo cards: a real GTA 6 screenshot behind the lettering, slow zoom in
            pic = loop[int(t * loop_fps) % len(loop)] if loop else photo
            bg = _photo_frame(pic, t / max(dur, 0.1), w, h, t=t, hook=bool(spec.get("cover")), beat=beat)
        else:
            bg = vicecards.frame_bg(still, horizon, t, w, h) if vice else base
        frame = draw(bg, spec, t + shift, w, h)
        if spec.get("src"):
            frame = _source_line(frame, spec, w, h)
        proc.stdin.write(frame.tobytes())
    proc.stdin.close()
    proc.wait()
    if spec.get("_sound") == 2:  # Dec 23 (P8): the pops as before + [time, kind] reveal hits (studio/sound.py TYPED)
        import json
        pops = [round(x, 3) for x in vicecards.hits(spec, dur)] if kind in vicecards.DRAW and not shift else []
        marks = pops + [[round(x, 3), k] for x, k in reveal_hits(spec, dur)]
        if marks:
            out.with_suffix(".hits.json").write_text(json.dumps(marks))
    elif kind in vicecards.DRAW and not shift:  # where the lettering lands, for the renderer's sound effects
        import json
        out.with_suffix(".hits.json").write_text(json.dumps([round(x, 3) for x in vicecards.hits(spec, dur)]))
    return out


AREA_SHOWN = 1 - 0.01 ** (1 / 3)  # map_area draws its circle once the eased zoom passes 0.99: at this share of 0.55 x dur


def reveal_hits(spec, dur):
    """Dec 23 (fun-to-watch P8): the answer moments of cards that had no sound, as (seconds into the card, kind):
    the map pin landing ("ping"; route arrival, each steps stop, the area circle), the quiz answer reveal ("sting") and
    a list's first ("ping") and last ("sting") row; only those two rows, so a long list doesn't become a drum roll.
    A cover (a Short's first frame shows the finished card) has none: the hook impact covers it. Times follow the
    drawing code above (map_frame / map_route / map_steps / map_area / list_frame / quiz_frame)."""
    kind = (spec or {}).get("type")
    if spec.get("cover"):
        return []
    if kind == "map":
        style = spec.get("style", "zoom")
        if style == "route":
            return [(dur * 0.5, "ping")]
        if style == "steps":
            stops = spec.get("steps") or [{}]
            each = dur * 0.8 / len(stops)
            return [(k * each, "ping") for k in range(len(stops))]
        if style == "area":
            return [(AREA_SHOWN * dur * 0.55, "ping")]
        return [(dur * 0.55, "ping")]
    if kind == "list":
        n = len((spec.get("items") or [])[:6])
        if not n:
            return []
        rows = [(0.15 + 0.2, "ping")]
        if n > 1:
            rows.append((0.15 + 0.4 * (n - 1) + 0.2, "sting"))
        return rows
    if kind == "quiz" and spec.get("reveal"):
        return [(0.1, "sting")]
    return []
