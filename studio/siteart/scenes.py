"""Pictures built by hand (one function each), too special for a recipe line."""
from .draw import *
def car_front(p, cx, y, w, col="#1a0b38", light=AMBER, rim=PINK, lamps=True, plate=False):
    u = w / 400; T = lambda pts: both(cx, [(cx + (a - 200) * u, y + b * u) for a, b in pts])
    for s in (-1, 1): p.path(rect(cx + s * 146 * u - 28 * u, y - 56 * u, 56 * u, 58 * u, 9 * u), "#040110")
    cabin = smooth(T([(84, -118), (112, -166), (146, -180), (200, -183)]), True, .55); p.solid(cabin, p.lin("#120830", "#0a0420"), [(rim, 0, 4 * u, 1.5, .9)])
    p.path(P(T([(106, -126), (126, -162), (152, -171), (200, -173)])), p.lin((hexmix(rim, "#000000", .35), .85), ("#0b0524", 1)))
    body = smooth(T([(12, -26), (6, -64), (14, -100), (52, -121), (100, -128), (200, -130)]), True, .6)
    p.solid(body, p.lin(hexmix(col, rim, .28), col, "#07021a"), [(rim, 0, 5 * u, 2.5, .95), (hexmix(rim, "#ffffff", .5), 0, 1.6 * u, .4, .8)])
    p.path(P(T([(98, -126), (118, -92), (126, -80), (200, -78)])), p.lin((hexmix(col, "#ffffff", .22), .55), (col, .1)))
    p.path(P(T([(104, -66), (116, -36), (200, -34)])[:3] + T([(104, -66), (116, -36), (200, -34)])[3:][:3]), "#04010f"); 
    for i in range(4): p.path(P([(cx - (94 - i * 2.6) * u, y - (62 - i * 8) * u), (cx + (94 - i * 2.6) * u, y - (62 - i * 8) * u)], False), "none", .5, stroke=hexmix(col, "#ffffff", .3), w=1.4 * u)
    p.path(P(T([(16, -24), (30, -34), (100, -26), (200, -24)][:4])), "#0a0320")
    for s in (-1, 1):
        q = [(cx + s * a * u, y + b * u) for a, b in [(170, -98), (122, -104), (108, -88), (118, -80), (166, -78)]]; p.path(P(q), "#fff" if lamps else "#2a1a50")
        if lamps: p.path(P(q), "none", 1, stroke=light, w=2.2 * u); p.glow(cx + s * 140 * u, y - 91 * u, 120 * u, light, .9); p.glow(cx + s * 140 * u, y - 91 * u, 44 * u, "#fff", 1)
def keypad(p, x, y, w, on=(4,), col=CYAN, hot=PINK, digits=True):
    """Door keypad, seen from the front: screen with four dots, twelve keys."""
    h = w * 1.62; p.path(rect(x + 9, y + 12, w, h, 16), "#000", .55, blur=9)
    p.solid(rect(x, y, w, h, 16), p.lin("#3a2470", "#1c0f42", "#110730", a=(0, 0, 1, 1)), [(hot, -4, 3, 2.2, .95), (col, 4, 2, 2.5, .8), ("#ffffff", 0, 1.4, .3, .5)])
    p.path(rect(x + w * .07, y + w * .07, w * .86, h - w * .14, 10), p.lin("#0c0526", "#150a38"), 1); sx, sy, sw, sh = x + w * .14, y + w * .14, w * .72, w * .24
    p.path(rect(sx, sy, sw, sh, 6), p.lin("#03231f", "#064a44")); p.path(rect(sx, sy, sw, sh, 6), "none", .8, stroke=col, w=1.4)
    for i in range(4): p.path(circ(sx + sw * (.17 + .22 * i), sy + sh / 2, w * .032), col if i < 3 else "#0d6b62"); p.glow(sx + sw * (.17 + .22 * i), sy + sh / 2, w * .13, col, .8 if i < 3 else .1)
    g = w * .245; r = w * .098
    for i in range(12):
        cx, cy = x + w * .255 + (i % 3) * g, y + w * .56 + (i // 3) * g * 1.0; hotk = i in on; c = hot if hotk else col
        p.path(rect(cx - r, cy - r, 2 * r, 2 * r, 8), "#000", .6, tr="translate(1.5 3)")
        p.solid(rect(cx - r, cy - r, 2 * r, 2 * r, 8), p.lin(hexmix(c, "#160a3a", .1 if hotk else .72), hexmix(c, "#0a0422", .4 if hotk else .86)), [("#ffffff", 0, 1.3, .2, .45)], edge=(c, 1.3, 1 if hotk else .55))
        t = "123456789*0#"[i]; p.add(f'<text x="{n(cx)}" y="{n(cy + r*.42)}" text-anchor="middle" font-family="Anton" font-size="{n(r*1.15)}" fill="{"#fff" if hotk else hexmix(c, "#ffffff", .45)}">{t}</text>')
        if hotk: p.glow(cx, cy, r * 4.2, hot, .75)

def garage_codes(p):
    p.path(rect(0, 0, W, H), p.lin("#190b3f", "#22104f", "#0d0526")); y0, fl = 214, 398
    for r in range(12):                                                                              # block wall
        for c in range(-1, 9): p.path(rect(c * 122 + (61 if r % 2 else 0), r * 34 - 6, 119, 31, 2), hexmix("#1b0d43", "#3a1c78", p.r.uniform(0, .55)), .75)
    p.path(rect(0, 0, W, H), p.lin(("#05010f", .88), ("#05010f", .12, .45), ("#05010f", .55), a=(0, 0, 1, .25)))
    x0, x1 = 372, 900; p.path(rect(x0 - 26, 44, x1 - x0 + 52, fl - 44), p.lin("#3b2076", "#1a0c40")); p.path(rect(x0, 62, x1 - x0, fl - 62), p.lin("#ff2d8a", "#ff6a5e", "#ffc46a", a=(0, .35, 0, 1)))
    p.glow(636, 330, 330, "#ffd68a", .95, 170)
    for i in range(3): p.path(rect(x0 + 40 + i * 168, 226, 112, 56, 3), "#7a1450", .35); p.path(rect(x0 + 40 + i * 168, 296, 112, 6), "#7a1450", .35)   # shelves inside
    car = p.cut(lambda p: car_front(p, 636, fl + 4, 372, "#1a0936", "#ffe3a8", PINK))
    p.path(rect(0, fl, W, H - fl), p.lin("#1a0b3a", "#07021a"))
    p.path(P([(x0, fl), (x1, fl), (x1 + 150, H), (x0 - 230, H)]), p.lin(("#ff8f5a", .85), (PINK, .12)), blur=3); p.mirror(car, fl + 4, .5, (3, 6), 100); p.add(car)
    d = rect(x0, 62, x1 - x0, y0 - 62); p.path(d, p.lin("#1c0d48", "#3a1c7c"))                       # roll-up door
    for i in range(9): yy = 62 + i * 17; p.path(rect(x0, yy, x1 - x0, 17), p.lin((hexmix("#4d2a9a", PINK, i / 24), .95), ("#160a3c", .98))); p.path(rect(x0, yy + .6, x1 - x0, 1.6), "#a884ff", .32)
    p.solid(rect(x0 - 2, y0 - 6, x1 - x0 + 4, 13, 3), "#120630", [("#ffd28a", 0, -4, 1, 1)]); p.path(rect(x0 + 1, y0 + 7, x1 - x0 - 2, 26), p.lin(("#2a0420", .6), ("#2a0420", 0)))
    for s, xx in ((1, x0 - 26), (-1, x1)): p.path(rect(xx, 44, 26, fl - 44), p.lin("#120732", "#3a1f78", a=(0, 0, 1, 0) if s > 0 else (1, 0, 0, 0))); p.path(rect(x0 - 3 if s > 0 else x1, 214, 3, fl - 214), "#ffc88a", .95)
    p.glow(636, 40, 190, VIOLET, .55, 70)
    p.path(rect(0, 0, 330, H), p.lin(("#05010f", .5), ("#05010f", 0), a=(0, 0, 1, 0))); p.glow(196, 250, 330, CYAN, .3); keypad(p, 84, 54, 232, on=(4,))

def barn_car(p):
    p.path(rect(0, 0, W, H), p.lin("#2a0d3f", "#451350", "#1c0830")); fl = 372
    x = 0                                                                                           # back wall: planks with sunset between them
    p.path(rect(0, 0, W, fl), p.lin("#ff3d86", "#ff7a5a", "#ffd27a")); p.glow(560, 210, 420, "#fff0b8", .8)
    while x < W:
        w = p.r.uniform(34, 52); c = p.r.uniform(0, 1); p.path(rect(x, -5, w - p.r.choice([1.6, 2.4, 3.4, 5]), fl + 5), p.lin(hexmix("#1a0732", "#2c0d44", c), hexmix("#250a3c", "#3d1150", c), "#180629"))
        for _ in range(3): yy = p.r.uniform(0, fl); p.path(f"M{n(x+w*p.r.uniform(.2,.8))},{n(yy)}v{n(p.r.uniform(20,90))}", "none", .35, stroke="#0c0319", w=1.2)
        x += w
    p.path(rect(0, 84, W, 20), "#14052a"); p.path(rect(0, 104, W, 3), "#ff7a7a", .4)
    p.path(P([(0, 0), (0, 150), (480, -60), (960, 150), (960, 0)]), "#0d0320"); p.path(P([(0, 150), (480, -60), (960, 150), (960, 172), (480, -34), (0, 172)]), "#1d0934")
    for a in (150, 806): p.solid(rect(a, 0, 26, fl + 20), p.lin("#0c031c", "#26093c", a=(0, 0, 1, 0)), [("#ff8a7a", -3, 0, 1, .7)] if a < 480 else [("#ff8a7a", 3, 0, 1, .7)])
    p.path(rect(0, fl, W, H - fl), p.lin("#5a1a4a", "#2a0b38", "#0d031c"))
    for i in range(13):                                                                              # light on the floor from the gaps
        a = 60 + i * 72 + p.r.uniform(-14, 14); p.path(P([(a, fl), (a + 5, fl), (480 + (a + 14 - 480) * 1.75, H), (480 + (a - 480) * 1.75, H)]), p.lin(("#ffc27a", .75), ("#ff5a8a", .06)))
    for i in range(7): a = 170 + i * 104; p.path(P([(a, 20), (a + 16, 20), (a - 96, 430), (a - 190, 430)]), p.lin(("#ffd9a0", .0), ("#ffc48a", .22, .3), ("#ff7a9a", 0)), mode="screen", blur=5)
    g = 424; X = lambda a: 190 + a * 1.24; Y = lambda b: g + b * 1.24                               # the covered car, nose to the right
    p.path(circ(X(232), g + 4, 330, 17), "#080115", .85, blur=7)
    nose = f"M{n(X(330))},{n(Y(-20))}L{n(X(326))},{n(Y(-98))}C{n(X(372))},{n(Y(-96))} {n(X(424))},{n(Y(-86))} {n(X(452))},{n(Y(-66))}C{n(X(463))},{n(Y(-54))} {n(X(463))},{n(Y(-38))} {n(X(457))},{n(Y(-20))}Z"
    p.solid(nose, p.lin("#ff4fa6", "#d3106f", "#5c0638"), [("#ffe0b0", -2, 5, 2, .95), ("#ffffff", 0, 1.6, .3, .9)])
    p.path(f"M{n(X(336))},{n(Y(-66))}C{n(X(380))},{n(Y(-66))} {n(X(420))},{n(Y(-62))} {n(X(450))},{n(Y(-52))}", "none", .7, stroke="#ffb0d6", w=2)
    p.path(P([(X(418), Y(-78)), (X(444), Y(-68)), (X(449), Y(-58)), (X(424), Y(-62))]), "#fff6da"); p.glow(X(438), Y(-66), 120, "#ffe2a0", .95); p.glow(X(438), Y(-66), 34, "#fff", .9)
    p.path(P([(X(470), Y(-68)), (X(470), Y(-58)), (W + 20, g + 30), (W + 20, g - 150)]), p.lin(("#ffe6b0", .55), ("#ffe6b0", .04), a=(0, 0, 1, 0)), blur=5, mode="screen")
    p.path(P([(X(440), Y(-24)), (X(462), Y(-24)), (X(464), Y(-17)), (X(330), Y(-17)), (X(330), Y(-24))]), "#12031f")
    for wx in (96, 372):
        p.path(circ(X(wx), Y(-41), 57), "#0b0216"); p.solid(circ(X(wx), Y(-41), 52), "#1a0a2a", [("#ff9a8a", 0, 4, 2, .7)]); p.path(circ(X(wx), Y(-41), 34), p.lin("#ffe0ee", "#8a5aa0", "#2a1040")); p.path(circ(X(wx), Y(-41), 29), "#1d0a30")
        for k in range(5): a = k * 1.2566 + .3; p.path(P([(X(wx), Y(-41)), (X(wx) + 30 * math.cos(a - .17), Y(-41) + 30 * math.sin(a - .17)), (X(wx) + 30 * math.cos(a + .17), Y(-41) + 30 * math.sin(a + .17))]), p.lin("#ffe8f4", "#a070b8"))
        p.path(circ(X(wx), Y(-41), 7), "#ff4fa6")
    top = [(2, -22), (-2, -62), (12, -94), (60, -104), (112, -112), (148, -138), (190, -149), (256, -149), (292, -136), (326, -112), (350, -101)]
    hem = [(356, -78), (342, -58), (338, -30), (330, -14), (300, -20), (276, -8), (244, -18), (214, -9), (182, -20), (152, -10), (140, -34), (126, -76), (96, -88), (64, -76), (50, -40), (42, -10), (22, -17)]
    T = [(X(a), Y(b)) for a, b in top + hem]; cover = smooth(T, True, .8)
    p.solid(cover, p.lin("#8b63d8", "#5a3aa6", "#2c1767", "#1b0c48"), [("#ffe0b8", 0, 7, 4, .95), ("#fff4e0", 0, 2.4, .6, .95), (PINK, -8, 0, 7, .7)])
    c = p.clip(cover); p.add(f'<g clip-path="{c}">')
    for a, b, l, bend in [(60, -104, 92, -14), (112, -112, 70, -6), (150, -138, 118, 10), (192, -149, 130, -8), (236, -149, 132, 12), (262, -148, 128, -16), (292, -136, 118, 6), (322, -114, 96, -6), (20, -90, 72, 8)]:
        q = f"M{n(X(a))},{n(Y(b))}Q{n(X(a+bend))},{n(Y(b+l*.5))} {n(X(a+bend*.2))},{n(Y(b+l))}"; p.path(q, "none", .55, stroke="#12063a", w=11, blur=4); p.path(q, "none", .5, stroke="#cdb0ff", w=3.4, blur=1.6, tr="translate(-9 0)")
    p.path(f"M{n(X(148))},{n(Y(-137))}C{n(X(180))},{n(Y(-112))} {n(X(270))},{n(Y(-112))} {n(X(294))},{n(Y(-135))}", "none", .4, stroke="#160840", w=9, blur=4); p.path(f"M{n(X(4))},{n(Y(-60))}C{n(X(90))},{n(Y(-78))} {n(X(250))},{n(Y(-70))} {n(X(350))},{n(Y(-88))}", "none", .35, stroke="#160840", w=8, blur=4)
    p.add("</g>")
    for _ in range(46): p.path(circ(p.r.uniform(180, 900), p.r.uniform(110, 400), p.r.choice([.9, 1.3, 1.9])), "#ffe6b8", p.r.uniform(.25, .9))   # dust in the light
    p.path(rect(0, 0, 120, H), p.lin(("#07010f", .8), ("#07010f", 0), a=(0, 0, 1, 0)))

def masks(p):
    p.path(rect(0, 0, W, H), p.rad("#4a1c86", "#22104f", "#0b0424", a=(.5, .42, .62)))
    for i in range(33): p.path(rect(i * 30, 0, 1.4, H), "#000", .28); p.path(rect(i * 30 + 1.4, 0, 1, H), "#a37bff", .07)
    p.neon(circ(480, 226, 196), PINK, 6); p.glow(480, 226, 380, PINK, .35)
    # balaclava, left
    def knit(p, cx, cy, s, col, l1, l2):
        T = lambda pts: [(cx + a * s, cy + b * s) for a, b in pts]; half = [(0, -150), (-52, -140), (-88, -100), (-98, -40), (-92, 30), (-78, 84), (-84, 128), (-96, 168)]
        d = smooth(T(half[::-1]) + T([(-a, b) for a, b in half[1:]]), True, .85); p.path(d, "#000", .6, blur=12, tr="translate(10 14)")
        p.solid(d, p.lin(hexmix(col, "#ffffff", .1), col, hexmix(col, "#000000", .55)), [(l1, 13, 5, 9, .95), (l2, -13, 5, 9, .9), (hexmix(l1, "#ffffff", .5), 2.6, 1, .5, .9), (hexmix(l2, "#ffffff", .5), -2.6, 1, .5, .9)])
        c = p.clip(d); p.add(f'<g clip-path="{c}">')
        for i in range(-13, 14): x = i * 8.2; p.path(f"M{n(cx+x*s*.45)},{n(cy-156*s)}C{n(cx+x*s*1.05)},{n(cy-90*s)} {n(cx+x*s*1.12)},{n(cy+20*s)} {n(cx+x*s)},{n(cy+180*s)}", "none", .34, stroke="#05010f", w=2.4 * s)
        for i in range(4): p.path(f"M{n(cx-100*s)},{n(cy+(104+i*15)*s)}Q{n(cx)},{n(cy+(120+i*15)*s)} {n(cx+100*s)},{n(cy+(104+i*15)*s)}", "none", .3, stroke="#fff", w=1.6 * s)
        p.add("</g>")
        for ex in (-37, 37): e = circ(cx + ex * s, cy - 32 * s, 26 * s, 15 * s); p.path(e, "#030009"); p.path(e, "none", .9, stroke=hexmix(col, "#ffffff", .42), w=5 * s); p.path(e, "none", .5, stroke="#05010f", w=1.6 * s)
        m = circ(cx, cy + 46 * s, 31 * s, 12 * s); p.path(m, "#030009"); p.path(m, "none", .9, stroke=hexmix(col, "#ffffff", .42), w=5 * s)
    knit(p, 206, 258, 1.12, "#1c1240", PINK, VIOLET)
    # neck gaiter with a bandana print, right
    cx, cy, s = 752, 262, 1.12; T = lambda pts: [(cx + a * s, cy + b * s) for a, b in pts]
    d = smooth(T([(-88, -66), (-46, -84), (0, -98), (46, -84), (88, -66), (92, -10), (80, 40), (56, 96), (22, 150), (0, 172), (-22, 150), (-56, 96), (-80, 40), (-92, -10)]), True, .8); p.path(d, "#000", .6, blur=12, tr="translate(-6 14)")
    p.solid(d, p.lin("#19d8cc", "#0b8f95", "#0a3a5c"), [(CYAN, -10, 6, 8, .9), (PINK, 12, 4, 9, .8), ("#eaffff", -2.4, 1.6, .5, .9)]); c = p.clip(d); p.add(f'<g clip-path="{c}">')
    for r in range(6):
        for k in range(-3, 4):
            x, y = cx + (k * 38 + (19 if r % 2 else 0)) * s, cy + (-64 + r * 40) * s; p.path(circ(x, y, 7 * s), "#eafffb", .8); p.path(circ(x, y, 3 * s), "#0b7f88")
            for q in range(6): a = q * 1.047; p.path(circ(x + 12 * s * math.cos(a), y + 12 * s * math.sin(a), 1.9 * s), "#eafffb", .75)
    for a, b in [(-60, 26), (-24, 60), (30, 56), (64, 20)]: p.path(f"M{n(cx+a*s*.6)},{n(cy-90*s)}Q{n(cx+a*s*1.2)},{n(cy)} {n(cx+a*.4*s)},{n(cy+130*s)}", "none", .42, stroke="#04253f", w=12, blur=5)
    p.add("</g>"); p.path(smooth(T([(-88, -66), (-46, -84), (0, -98), (46, -84), (88, -66)]), False, .8), "none", .9, stroke="#c9fff6", w=3)
    # carnival mask, in front: feathers, gold edge, a sunset painted on it
    cx, cy = 480, 262
    for i in range(13):
        t = (i - 6) / 6; ln = 176 - 58 * t * t; c = (PINK, AMBER, CYAN, "#ff7a5a")[abs(i - 6) % 4]
        with p.group(f"translate({cx + t * 96} {cy - 62 + abs(t) * 10}) rotate({t * 46})", reg=(-200, -300, 400, 400)):
            d = f"M0,10C-24,-34 -26,{-ln * .7} 0,{-ln}C26,{-ln * .7} 24,-34 0,10Z"; p.path(d, "#05010f", .5, blur=6, tr="translate(5 8)"); p.solid(d, p.lin(hexmix(c, "#ffffff", .35), c, hexmix(c, "#12052e", .55)), [("#ffffff", 3, 2, 1, .7)])
            p.path(f"M0,8V{-ln + 14}", "none", .8, stroke="#fff4fb", w=2); [p.path(f"M0,{-ln * f}L-15,{-ln * f - 16}M0,{-ln * f}L15,{-ln * f - 16}", "none", .35, stroke="#12052e", w=1.6) for f in (.25, .4, .55, .7)]
    half = [(0, -34), (-46, -60), (-112, -72), (-178, -98), (-196, -40), (-172, 26), (-124, 62), (-70, 58), (-30, 34), (0, 52)]; T = lambda pts: [(cx + a, cy + b) for a, b in pts]
    d = smooth(T(half) + T([(-a, b) for a, b in half[1:-1][::-1]]), True, .9); p.path(d, "#000", .75, blur=14, tr="translate(0 18)")
    p.solid(d, p.lin("#7a2bd0", "#e0218f", "#ff7a5a", "#ffc56a"), [("#ffffff", 0, 4, 2, .8), (PINK, 9, 0, 9, .5), (CYAN, -9, 0, 9, .7)])
    k = p.clip(d); p.add(f'<g clip-path="{k}">')
    for i in range(5): p.path(rect(cx - 220, cy + 10 + i * 11, 440, 2 + i), "#7a1f86", .55)
    p.add("</g>"); p.path(d, "none", 1, stroke="#ffd98a", w=6); p.path(d, "none", .8, stroke="#fff6d8", w=1.6)
    for k in (-1, 1):
        e = smooth(T([(k * 40, 0), (k * 62, -30), (k * 108, -38), (k * 146, -20), (k * 116, 8), (k * 72, 18)]), True, .9); p.path(e, "#0a0220"); p.path(e, "none", 1, stroke="#ffd98a", w=4.4)
    p.path(P(T([(0, -40), (13, -22), (0, 2), (-13, -22)])), p.lin("#eafffb", CYAN, "#0b7f88")); p.glow(cx, cy - 20, 60, CYAN, .8)
    p.path(rect(0, 452, W, 60), p.lin("#3a1d74", "#0c0426")); p.path(rect(0, 452, W, 2.4), "#ff9ad0", .85); p.path(circ(480, 458, 330, 14), PINK, .4, blur=8)

def ghost_road(p):
    hz = 226; sky(p, hz + 20, 90); p.glow(480, hz - 6, 520, "#8fe6ff", .5, 170)
    for x, y, h, s in [(60, 268, 250, 3), (200, 250, 190, 9), (322, 246, 128, 5), (648, 246, 134, 12), (770, 250, 200, 21), (906, 268, 260, 8)]: tree(p, x, y, h, "#1a2660", s, moss="#1a2660")
    haze(p, 262, 90, "#8fe6ff", .5); p.path(rect(0, 244, W, H), p.lin("#1c2a5e", "#0a0b28", "#05041a"))
    road(p, 244, 480, 620, 16, "#141a42", "#ffd98a", None)
    p.path(P([(300, H), (660, H), (520, 262), (440, 262)]), p.lin(("#dff8ff", .0), ("#dff8ff", .5), a=(0, 1, 0, 0)), blur=16, mode="screen")
    for s in (-1, 1): p.path(P([(480 + s * 200, H - 40), (480 + s * 330, H - 40), (480 + s * 46, 250), (480 + s * 8, 250)]), p.lin(("#fff2c8", .1), ("#fff2c8", .42), a=(0, 1, 0, 0)), blur=14, mode="screen")
    for f in (lambda x: x, lambda x: W - x):                                                        # dark verges falling toward the road
        d = smooth([(f(-20), 300), (f(90), 296), (f(190), 304), (f(262), 330), (f(180), 388), (f(60), 452), (f(-20), 500)], True, .8); p.path(d, p.lin("#0b1036", "#04041a"))
        for x, h in [(8, 30), (30, 44), (52, 26), (84, 38), (110, 24), (146, 32), (172, 20), (206, 24), (232, 15)]:
            for q in range(5): a = p.r.uniform(-13, 13); p.path(f"M{n(f(x+q*4)-1.5)},312Q{n(f(x+q*4)+a*.3)},{n(300-h*.5)} {n(f(x+q*4)+a)},{n(304-h*p.r.uniform(.6,1))}L{n(f(x+q*4)+1.8)},312Z", "#070a28")
    for x, y, h, s in [(6, 340, 440, 31), (142, 318, 310, 14), (818, 318, 320, 77), (956, 340, 440, 5)]: tree(p, x, y, h, "#060822", s, moss="#060822", rim=("#9fe6ff", 1.3 if x < 480 else -1.3, .4, .5))
    cx, by, s = 480, 356, 1.04; T = lambda pts: [(cx + a * s, by + b * s) for a, b in pts]          # the lady: hair over the face, arms down
    p.glow(cx, by - 96, 200, "#a9efff", .8, 180); p.path(circ(cx, by + 6, 74, 9), "#bff6ff", .5, blur=6)
    dress = smooth(T([(-13, -136), (-19, -118), (-15, -88), (-24, -48), (-42, -4), (-31, -10), (-24, 8), (-11, -5), (-1, 12), (12, -6), (25, 7), (32, -10), (43, -3), (25, -48), (15, -88), (19, -118), (13, -136)]), True, .9)
    for k in (-1, 1): p.path(f"M{n(cx+k*15*s)},{n(by-128*s)}C{n(cx+k*24*s)},{n(by-112*s)} {n(cx+k*25*s)},{n(by-92*s)} {n(cx+k*22*s)},{n(by-62*s)}", "none", .95, stroke="#cfeefb", w=5.4); p.path(f"M{n(cx+k*22*s)},{n(by-64*s)}l{k*1.5},9", "none", .95, stroke="#cfeefb", w=3.6)
    p.solid(dress, p.lin(("#ffffff", 1), ("#dff9ff", .96, .55), ("#8fdcf6", .22)), [("#5c7cc8", 5, 0, 4, .6), ("#5c7cc8", -4, 0, 4, .35)])
    for a in (-10, -3, 5, 11): p.path(f"M{n(cx+a*.6)},{n(by-92)}Q{n(cx+a)},{n(by-50)} {n(cx+a*2.5)},{n(by-4)}", "none", .4, stroke="#4a74b4", w=2, blur=1)
    p.path(circ(cx, by - 160, 13, 18), p.lin("#eafcff", "#a9d9ee"))
    hair = smooth(T([(0, -184), (-15, -180), (-22, -160), (-23, -132), (-21, -104), (-24, -78), (-15, -84), (-12, -70), (-7, -88), (-5, -120), (-3.4, -146), (0, -172), (6, -150), (7, -122), (6, -92), (11, -74), (15, -86), (23, -80), (21, -106), (23, -132), (22, -160), (15, -180)]), True, .8); p.solid(hair, "#070a28", [("#8fdcff", 2, 2, 1, .5), ("#8fdcff", -2, 2, 1, .5)])
    p.path(circ(cx + 2.6, by - 163, 1.9, 2.4), "#0a0d30")
    for i in range(7): p.path(circ(p.r.uniform(160, 800), 360 + p.r.uniform(-14, 22), p.r.uniform(110, 230), p.r.uniform(6, 13)), "#a9e8ff", .15, blur=(18, 5))
    p.solid("M-20,504V456C140,414 300,402 480,402C660,402 820,414 980,456V504Z", p.lin("#0e0c33", "#03020f"), [("#9fe9ff", 0, 3, 1.4, .8)])
    p.solid("M-20,520V494C180,466 780,466 980,494V520Z", "#04020f", [(PINK, 0, 2.4, 1, .8)])
    p.path(circ(262, 572, 150, 146), "none", 1, stroke="#02010a", w=25); p.path(circ(262, 572, 162, 158), "none", .9, stroke=PINK, w=2.2)
    for f in (lambda x: x, lambda x: W - x): p.path(f"M{f(-10)},-10H{f(92)}L{f(-10)},250Z", "#03020f"); p.path(f"M{f(92)},-10L{f(-10)},250", "none", .6, stroke=PINK, w=2.2)
    p.path(rect(0, -8, W, 20), "#03020f"); p.path(rect(474, 0, 12, 34), "#03020f"); p.solid(rect(372, 26, 216, 60, 22), "#05030f", [(PINK, 0, -2.4, .8, .9)]); p.path(rect(381, 33, 198, 46, 16), p.lin("#141742", "#33468c"))
    p.path(rect(381, 62, 198, 17, 8), "#080a26", .8)
    for x in (456, 504): p.path(circ(x, 53, 5.2, 3), "#ff5aa8"); p.glow(x, 53, 26, PINK, 1)
def giant_crab(p):
    hz = 372; sky(p, hz, 70); disc(p, 500, 196, 158, "#eafff4", "#5df0cf", halo=.6, craters=True); clouds(p, 60, "#0a4a55", .7, 4, 60, 300)
    for x, y, h, s in [(70, 372, 230, 3), (190, 372, 170, 8), (800, 372, 190, 19), (905, 372, 240, 4), (300, 372, 110, 33), (715, 372, 120, 41)]: tree(p, x, y, h, "#0b4452", s, moss="#0b4452")
    haze(p, hz, 120, "#59f0d0", .55); water(p, hz, spark="#d8fff4", x=500, wide=210, lines=110)
    cx, cy = 500, 246
    def crab(p):
        up, dn, dark = "#ff5c78", "#b0174f", "#3a0630"; L = [("#ffe9d8", 0, 5, 3, .8), (CYAN, 0, 2, .8, .9)]
        def limb(pts, w0, w1, fill=None, lights=None):
            N = len(pts); lft, rgt = [], []
            for i, (x, y) in enumerate(pts):
                a, b = pts[max(0, i - 1)], pts[min(N - 1, i + 1)]; q = math.hypot(b[0] - a[0], b[1] - a[1]) or 1; nx, ny = -(b[1] - a[1]) / q, (b[0] - a[0]) / q; w = mix(w0, w1, i / (N - 1)); lft.append((x + nx * w, y + ny * w)); rgt.append((x - nx * w, y - ny * w))
            d = smooth(lft + rgt[::-1], True, .9); p.solid(d, fill or p.lin(up, dn, dark), lights or L)
        for k in (-1, 1):
            for i, (kx, ky, fx) in enumerate([(236, -58, 300), (252, -14, 336), (226, 24, 300), (180, 52, 236)]):   # legs: thigh up, shin down into the water
                bx = cx + k * (128 - i * 14); by = cy + 6 + i * 15; sh = .82 - i * .1
                limb([(bx, by), (cx + k * (kx * .55 + 55), cy + ky * .5 + 2), (cx + k * kx, cy + ky)], 17, 11, p.lin(hexmix(dark, up, sh), hexmix(dark, dn, .8))); limb([(cx + k * kx, cy + ky - 6), (cx + k * (kx + fx) / 2 + k * 12, cy + ky + 58), (cx + k * fx, hz + 26 + i * 7)], 11, 2.2, p.lin(hexmix(dark, up, sh), dark))
        def claw(ox, oy, s, rot, k):
            c, z = math.cos(math.radians(rot)), math.sin(math.radians(rot)); T = lambda pts: [(ox + k * s * (a * c - b * z), oy + s * (a * z + b * c)) for a, b in pts]
            thumb = smooth(T([(14, -34), (26, -52), (30, -86), (22, -124), (44, -104), (60, -70), (60, -30), (44, 0)]), True, .9); p.solid(thumb, p.lin("#ff7f86", dn), L)
            palm_ = smooth(T([(-16, 64), (-44, 36), (-58, -4), (-56, -52), (-38, -98), (-2, -138), (-8, -104), (-2, -74), (-8, -56), (6, -40), (18, -28), (40, -14), (50, 12), (34, 44), (14, 66)]), True, .9); p.solid(palm_, p.lin("#ff8a8a", up, dn, dark), L + [(dark, -10, -6, 9, .5)])
            for a, b in [(-6, -96), (0, -78), (-2, -60)]: x, y = T([(a, b)])[0]; p.path(circ(x, y, 5 * s), "#ffd9d0")
            for a, b, r in [(-34, -30, 5), (-20, 0, 6), (-38, 6, 4), (-10, 28, 5), (8, 8, 4), (-28, -58, 4)]: x, y = T([(a, b)])[0]; p.path(circ(x, y, r * s), "#ffc0b4", .5)
        limb([(cx - 118, cy + 2), (cx - 206, cy + 6), (cx - 262, cy - 34)], 20, 25); limb([(cx + 118, cy + 2), (cx + 190, cy + 8), (cx + 238, cy - 20)], 17, 20)
        claw(cx - 286, cy - 92, 1.24, -8, 1); claw(cx + 262, cy - 66, .94, -10, -1)
        half = [(0, -66), (-62, -70), (-112, -62), (-138, -48), (-150, -50), (-154, -34), (-172, -32), (-170, -14), (-184, -4), (-166, 10), (-140, 34), (-88, 58), (0, 68)]
        d = smooth([(cx + a, cy + b) for a, b in half] + [(cx - a, cy + b) for a, b in half[1:-1][::-1]], True, .8)
        for k in (-1, 1): p.path(f"M{cx+k*30},{cy-54}Q{cx+k*34},{cy-84} {cx+k*46},{cy-96}", "none", 1, stroke="#b0174f", w=11); p.path(f"M{cx+k*30},{cy-54}Q{cx+k*34},{cy-84} {cx+k*46},{cy-96}", "none", .8, stroke="#ff9a94", w=3)
        p.solid(d, p.lin("#ff9a86", up, dn, dark), [("#fff0d8", 0, 7, 4, .8), (CYAN, 0, 2.4, .8, .95), (dark, 0, -20, 16, .7)])
        for a, b, r in [(-84, -28, 9), (-58, -44, 6), (-30, -30, 8), (0, -44, 7), (34, -28, 9), (62, -42, 6), (90, -24, 8), (-112, -14, 6), (114, -8, 6), (12, -14, 5), (-54, -8, 5), (60, -4, 5)]: p.path(circ(cx + a, cy + b, r, r * .7), "#ffd2b8", .55)
        p.path(f"M{cx-120},{cy+2}Q{cx-60},{cy+22} {cx-44},{cy+30}M{cx+120},{cy+2}Q{cx+60},{cy+22} {cx+44},{cy+30}", "none", .5, stroke=dark, w=3.4)
        for k in (-1, 1): p.path(smooth([(cx + k * 6, cy + 30), (cx + k * 34, cy + 24), (cx + k * 44, cy + 36), (cx + k * 26, cy + 56), (cx + k * 5, cy + 58)], True, .9), "#5c0a3c", .9); p.path(circ(cx + k * 47, cy - 102, 13), p.lin("#fff", "#ffe9a8")); p.glow(cx + k * 47, cy - 102, 62, "#ffe08a", .95); p.path(circ(cx + k * 45, cy - 102, 4.6, 9.5), "#2a0420")
    m = p.cut(crab); p.mirror(m, hz + 34, .55, (4, 6), 130, .7); p.add(m)
    for x, w in [(200, 46), (164, 40), (240, 40), (300, 36), (700, 36), (762, 40), (802, 46), (838, 40)]: p.path(circ(x, hz + 32, w, 5), "#d8fff4", .5, blur=(4, 1.4))
    p.path(circ(510, 432, 120, 16), "#d8fff4", .5, blur=(16, 5)); p.add('<g transform="translate(296 12)">')                                                        # tiny airboat with a lamp, for scale
    p.path(P([(250, 414), (254, 409), (258, 262), (150, 262)]), p.lin(("#fff6cf", .62), ("#fff6cf", .0), a=(0, 1, 0, 0)), blur=4, mode="screen")
    p.path(P([(168, 418), (252, 418), (264, 408), (164, 408)]), "#031017"); p.path(circ(184, 390, 17), "none", 1, stroke="#031017", w=2.6); p.path("M184,373V407M170,382L198,398M170,398L198,382", "none", 1, stroke="#031017", w=1.6); p.path(P([(200, 408), (204, 386), (212, 386), (214, 408)]), "#031017"); p.path(circ(209, 380, 5), "#031017"); p.path("M212,390L230,398L250,400", "none", 1, stroke="#031017", w=3); p.path("M164,408H264", "none", .8, stroke=CYAN, w=1.4); p.glow(252, 411, 22, "#fff3c0", 1); p.path(circ(210, 422, 70, 3), "#d8fff4", .5, blur=2); p.add("</g>")
    grass(p, 500, "#020c14", -10, 260, 20, 96, 5, 6); grass(p, 500, "#020c14", 740, 970, 20, 104, 5, -6)

def tattoo(p):
    p.path(rect(0, 0, W, H), p.rad("#4a1470", "#210a48", "#080318", a=(.36, .5, .75)))
    for i in range(26): x, y = p.r.uniform(0, W), p.r.uniform(0, 230); p.path(circ(x, y, p.r.uniform(14, 44)), p.r.choice([PINK, VIOLET, CYAN, AMBER]), p.r.uniform(.05, .16))      # shop lights out of focus
    skin = "M-20,236C160,196 420,214 620,282C780,336 900,384 990,392V540H-20Z"; p.solid(skin, p.lin("#5a2a86", "#34145e", "#12062c"), [("#ff9ad0", 0, 5, 4, .7), ("#ffffff", 0, 1.6, .5, .5)])
    p.glow(300, 360, 330, PINK, .5, 160)
    with p.group("translate(268 356) rotate(-7) scale(1.36 1.14)", reg=(-330, -260, 700, 460)):                                    # the design: a tail diving into waves
        tail = "M-6,86C-46,54 -50,10 -22,-32C-10,-52 -4,-66 -2,-84C-30,-78 -62,-84 -92,-116C-62,-124 -22,-122 2,-98C22,-128 60,-138 98,-128C76,-98 44,-80 12,-80C12,-62 20,-46 30,-28C46,4 44,40 22,74"
        p.path(tail, "#1a0838", .55); p.neon(tail, PINK, 4.6)
        for r in range(6):
            for k in range(-2, 3):
                x, y = k * 15 + (7 if r % 2 else 0), -28 + r * 17
                if abs(x) < 34 - abs(r - 2.6) * 3.2: p.path(f"M{x-7},{y}q7,11 14,0", "none", .95, stroke="#7ff6ea", w=2.2)
        for a in (-70, -46, -24): p.path(f"M-6,-90Q{a*.6},{-96} {a},{-108}", "none", .85, stroke="#ff9ad0", w=1.8)
        for a in (74, 50, 28): p.path(f"M10,-88Q{a*.6},{-98} {a},{-118}", "none", .85, stroke="#ff9ad0", w=1.8)
        p.neon("M-168,84C-150,64 -124,64 -112,82C-100,100 -76,100 -64,82C-52,64 -28,64 -14,84C-2,102 24,102 36,82C48,64 70,62 84,78", CYAN, 4.2); p.neon("M-138,108C-122,94 -104,94 -92,108C-80,120 -60,120 -46,108C-32,96 -12,96 2,108", CYAN, 3)
        p.path("M88,82C100,98 124,100 136,84C148,68 168,66 184,82", "none", .7, stroke="#c9a8ff", w=2.4, dash="1 8")
    tx, ty = 396, 429                                                                              # needle tip on the end of the wave
    p.path(P([(tx, ty), (tx + 40, ty - 4), (760, 470), (900, 420), (700, 380)]), "#05010f", .6, blur=16)
    with p.group(f"translate({tx} {ty}) rotate(47) scale(1.2)", reg=(-120, -430, 380, 460)):
        met = lambda a, b: p.lin(hexmix(a, "#000000", .55), a, "#ffffff", b, hexmix(b, "#000000", .6), a=(0, 0, 1, 0))
        p.path(rect(-1.3, -46, 2.6, 46), "#f4f0ff"); p.path(P([(-3.5, -30), (3.5, -30), (9, -62), (-9, -62)]), met("#b8a6e0", "#6a4fae"))
        g = "M-10,-62C-20,-70 -21,-96 -18,-118C-16,-136 -20,-150 -17,-164H17C20,-150 16,-136 18,-118C21,-96 20,-70 10,-62Z"; p.solid(g, met("#ff4fa6", "#a3125f"), [(CYAN, -3, 0, 2, .7)])
        for i in range(9): p.path(f"M-18.5,{-76-i*10}Q0,{-72-i*10} 18.5,{-76-i*10}", "none", .5, stroke="#4a0630", w=2.6); p.path(f"M-18.5,{-78.6-i*10}Q0,{-74.6-i*10} 18.5,{-78.6-i*10}", "none", .5, stroke="#ffd0e6", w=1)
        p.path(rect(-8, -206, 16, 44), met("#cbbcf0", "#5f479c")); p.path(rect(-13, -178, 26, 14, 3), met("#d8caff", "#5f479c")); p.path(rect(13, -175, 20, 8, 3), met("#ffd890", "#a8662a")); p.path(circ(35, -171, 8), p.lin("#ffe6ae", "#a8662a"))
        fr = "M-26,-206H86C96,-206 100,-212 100,-222V-338C100,-356 92,-366 78,-366H66V-350H72C80,-350 82,-344 82,-334V-232C82,-226 78,-222 72,-222H-26Z"; p.solid(fr, p.lin("#4b2a92", "#2a1460", "#4b2a92"), [(PINK, -3, 3, 1.6, .95), (CYAN, 3, -2, 1.6, .8), ("#ffffff", 0, 1.4, .4, .5)])
        for x, c in ((-14, CYAN), (36, PINK)):                                                      # two coils
            p.path(rect(x, -308, 40, 86, 4), met(hexmix(c, "#000000", .15), hexmix(c, "#0a0424", .4)))
            for i in range(17): p.path(f"M{x+1},{-304+i*4.9}h38", "none", .55, stroke="#0a0424", w=1.5)
            p.path(rect(x + 5, -308, 5, 86), "#fff", .4); 
            for yy in (-316, -226): p.path(rect(x - 4, yy, 48, 9, 3), met("#cbbcf0", "#5f479c"))
        p.path(rect(-8, -334, 78, 12, 3), met("#e6dcff", "#6a4fae")); p.path("M62,-332C74,-338 78,-346 78,-354", "none", 1, stroke="#e6dcff", w=4); p.path("M4,-334L-24,-346", "none", 1, stroke="#ffd890", w=3.4)
        p.path(rect(-4, -382, 9, 42, 2), met("#ffd890", "#a8662a")); p.path(rect(-12, -392, 25, 13, 4), met("#ffe6ae", "#a8662a")); p.path("M0,-206V-322", "none", 1, stroke="#efe8ff", w=2.6); p.path("M-20,-262C-6,-256 20,-256 98,-268", "none", .85, stroke="#12062c", w=4)
        p.path("M92,-216C132,-196 150,-250 190,-240", "none", 1, stroke="#0a0320", w=9); p.path("M92,-218C132,-198 150,-252 190,-242", "none", .8, stroke=PINK, w=1.8)
        p.glow(8, -338, 34, "#d6fbff", .9)
    p.glow(tx, ty, 90, CYAN, .9); p.glow(tx, ty, 28, "#fff", 1)
    for i in range(9): a = p.r.uniform(0, 6.28); r = p.r.uniform(14, 48); p.path(circ(tx + r * math.cos(a), ty + r * .6 * math.sin(a), p.r.uniform(1, 2.6)), "#c9fff8", .9)

def controls(p):
    p.path(rect(0, 0, W, H), p.lin("#0b0426", "#2a0f5a", "#0a0322")); 
    for i in range(46):                                                                              # street seen from the car, out of focus
        y = 70 + abs(p.r.gauss(0, 1)) * 74; x = p.r.uniform(-20, W + 20); r = p.r.uniform(9, 36); c = p.r.choice([PINK, PINK, CYAN, AMBER, VIOLET, "#ff6a4a"]); o = p.r.uniform(.1, .36); p.path(circ(x, y, r), c, o); p.path(circ(x, y, r), "none", o * 1.1, stroke=hexmix(c, "#ffffff", .35), w=1.4)
    for i in range(26): y = p.r.uniform(330, 500); s = p.r.choice([-1, 1]); a = p.r.uniform(40, 420); p.path(P([(480 + s * a, 300 + (y - 300) * a / 700), (480 + s * (a + 190), 300 + (y - 300) * (a + 190) / 700)], False), "none", p.r.uniform(.12, .5), stroke=p.r.choice([PINK, CYAN, AMBER]), w=p.r.uniform(1, 3.4), blur=1.2)
    p.glow(300, 250, 330, PINK, .55); p.glow(690, 260, 330, CYAN, .45)
    with p.group("rotate(-10 480 260) translate(480 246) scale(1.32)", reg=(-340, -240, 680, 480)):
        T = lambda pts: pts; half = [(0, -98), (-70, -98), (-112, -106), (-160, -116), (-204, -104), (-234, -62), (-258, 10), (-276, 88), (-272, 142), (-242, 164), (-206, 148), (-176, 104), (-146, 70), (-104, 58), (0, 58)]
        for k in (-1, 1): t = smooth([(k * 108, -100), (k * 116, -134), (k * 150, -146), (k * 200, -132), (k * 218, -94)], True, .9); p.solid(t, p.lin("#5a3aa8", "#1a0b40"), [(PINK if k < 0 else CYAN, 0, 4, 2, .95)])
        d = smooth(half + [(-a, b) for a, b in half[1:-1][::-1]], True, .95); p.path(d, "#000", .6, blur=16, tr="translate(0 30)")
        p.solid(d, p.lin("#5b3bb0", "#33197a", "#180a42", "#0c0428"), [(PINK, 11, 7, 9, .95), (CYAN, -11, 7, 9, .9), ("#ffffff", 0, 3, 1.4, .75), ("#ffd0ea", 2, 1.6, .4, .8)])
        p.path(circ(0, -52, 30), "#0a0322", .55); p.path(circ(0, -52, 26), p.lin("#fff0a0", "#ff8a5a", PINK)); p.glow(0, -52, 90, PINK, .5)      # our badge: a setting sun, no touch panel
        for i in range(4): p.path(bar(0, -52, 26, -50 + i * 6.6, 1.6 + i * .7), "#2a1464")
        for k in (-1, 1): p.path(rect(k * 92 - 5, -84, 10, 20, 5), "#0a0322"); p.path(rect(k * 92 - 5, -84, 10, 20, 5), "none", .6, stroke="#b79cff", w=1.2)
        p.path(circ(-164, -36, 47), "#0d0430", .7); p.path(circ(-164, -36, 47), "none", .35, stroke="#b79cff", w=1.4)
        for a in range(4):                                                                         # direction pad
            with p.group(f"translate(-164 -36) rotate({a*90})"): q = "M-12,-38Q-12,-42 -8,-42H8Q12,-42 12,-38V-20L0,-7L-12,-20Z"; p.path(q, "#05010f", .8, tr="translate(0 2.4)"); p.solid(q, p.lin("#8a68e6", "#3a2082") if a != 3 else p.lin("#ff7ab8", PINK), [("#ffffff", 1, 1.6, .5, .6)]); p.path("M0,-34L5,-26H-5Z", "#fff", .9)
        p.glow(-196, -36, 44, PINK, .9)
        p.path(circ(164, -36, 47), "#0d0430", .7); p.path(circ(164, -36, 47), "none", .35, stroke="#b79cff", w=1.4)
        for x, y, c in [(0, -28, CYAN), (28, 0, PINK), (0, 28, AMBER), (-28, 0, "#a67bff")]: p.path(circ(164 + x, -36 + y + 2.4, 14.5), "#05010f", .8); p.solid(circ(164 + x, -36 + y, 14), p.lin(hexmix(c, "#ffffff", .3), hexmix(c, "#16063a", .45)), [("#ffffff", 0, 2.2, .8, .85)]); p.glow(164 + x, -36 + y, 28, c, .5)
        for k in (-1, 1):                                                                          # sticks
            x, y = k * 84, 24; p.path(circ(x, y, 44), "#070220"); p.path(circ(x, y, 44), "none", .9, stroke=PINK if k < 0 else CYAN, w=2.2); p.path(circ(x + 3, y + 12, 34), "#000", .7, blur=5)
            p.solid(circ(x, y - 3, 34), p.lin("#6a4bc4", "#1c0c4a"), [("#ffffff", 0, 3, 1.4, .8), (PINK if k < 0 else CYAN, k * -4, 0, 3, .8)])
            for i in range(28): a = i * .2244; p.path(P([(x + 29 * math.cos(a), y - 3 + 29 * math.sin(a)), (x + 33 * math.cos(a), y - 3 + 33 * math.sin(a))], False), "none", .5, stroke="#0a0322", w=2)
            p.path(circ(x, y - 3, 25), p.lin("#1a0b46", "#5636ac")); p.path(circ(x, y + 2, 17), "#fff", .07, blur=4)
        p.path(circ(0, 20, 11), "#0a0322"); p.path(circ(0, 20, 11), "none", 1, stroke="#ffffff", w=2); p.glow(0, 20, 36, "#e8dcff", .8)

def storage(p):
    p.path(rect(0, 0, W, H), p.rad("#5a1f94", "#2a0f5c", "#0b0426", a=(.5, .5, .7))); I = Iso(p, 462, 292, 1.5)
    for i in range(-14, 15):                                                                        # floor: faint grid and live traces
        p.path(P([I.at(i * 24, -330), I.at(i * 24, 330)], False), "none", .14, stroke="#c9a8ff", w=1); p.path(P([I.at(-330, i * 24), I.at(330, i * 24)], False), "none", .14, stroke="#c9a8ff", w=1)
    for pts, c in [([(-330, 60), (-150, 60), (-126, 36), (-60, 36)], CYAN), ([(-330, 84), (-140, 84), (-116, 60), (-60, 60)], CYAN), ([(330, 12), (170, 12)], PINK), ([(330, 36), (170, 36)], PINK), ([(60, 330), (60, 140), (84, 116), (84, 60)], PINK), ([(84, 330), (84, 152), (108, 128), (108, 60)], AMBER), ([(-60, -330), (-60, -120), (-36, -96), (-36, -50)], VIOLET), ([(12, -330), (12, -50)], CYAN), ([(36, -330), (36, -50)], CYAN)]:
        q = P([I.at(*a) for a in pts], False); p.neon(q, c, 2.6, .9); 
        x, y = I.at(*[mix(a, b, p.r.uniform(.2, .8)) for a, b in zip(pts[0], pts[1])]); p.glow(x, y, 26, c, 1)
    p.path(I.flat([(-150, -40), (156, -40), (156, 66), (-150, 66)], -6), "#05010f", .8, blur=14)
    p.path(I.flat([(-150, -40), (156, -40), (156, 66), (-150, 66)], -2), PINK, .55, blur=16)
    I.box(-146, -36, 10, 296, 72, 7, p.lin("#1a7f8a", "#0d4a66", "#0a2f52", a=(0, 0, 1, .4)), "#0a3a4c", "#062336", CYAN)     # the stick
    for i in range(16):
        if i != 11: I.box(150, -32 + i * 4.3, 12, 13, 3, 5.4, "#ffe09a", "#c98a3a", "#8a5420")
    for x, y in [(-130, 28), (-60, 28), (30, 28), (116, 28), (122, -28), (-20, -30)]: I.box(x, y, 17, 8, 5, 3, "#e6d8ff", "#8a74b8", "#5a4688")
    def cubes(x, y, z, nx, ny, hs, pal, s=17, gap=2):
        for i in range(nx):
            for j in range(ny):
                h = hs[j][i]
                for k in range(h): c = pal[(i + j * 2 + k) % len(pal)]; I.box(x + i * (s + gap), y + j * (s + gap), z + k * (s * .86 + 1), s, s, s * .86, hexmix(c, "#ffffff", .42), hexmix(c, "#12052e", .12), hexmix(c, "#12052e", .5), hexmix(c, "#ffffff", .75))
    I.box(-136, -28, 17, 62, 56, 9, "#33206c", "#1d1046", "#110730", "#8f74d8"); I.box(-64, -28, 17, 62, 56, 9, "#33206c", "#1d1046", "#110730", "#8f74d8"); I.box(10, -28, 17, 62, 56, 9, "#33206c", "#1d1046", "#110730", "#8f74d8"); I.box(84, -22, 17, 42, 42, 7, "#4b2f96", "#2a1760", "#180b40", "#b79cff"); I.box(94, -12, 24, 22, 22, 2, CYAN, "#0a8f86", "#066059", "#c9fff8"); x, y = I.at(105, -1, 26); p.glow(x, y, 60, CYAN, .8)
    p.glow(*I.at(-105, 0, 60), 170, PINK, .5); cubes(-133, -27, 26, 3, 3, [[6, 5, 4], [5, 4, 3], [4, 3, 2]], [PINK, "#ff5fae", "#d81a86"]); cubes(-61, -27, 26, 3, 3, [[4, 5, 3], [3, 3, 2], [2, 2, 1]], [AMBER, "#ff8a5a", "#ffcf7a"]); cubes(13, -27, 26, 3, 3, [[2, 1, 0], [1, 0, 0], [1, 0, 0]], [CYAN, "#4af3e4", "#0fbcb4"])
    for x, y, z, c in [(34, 0, 92, CYAN), (52, -22, 128, CYAN), (14, -20, 122, PINK)]:                 # blocks still landing
        a, b = I.at(x + 8, y + 8, z); p.path(rect(a - 13, b - 2, 26, 1.62 * 60), p.lin((c, .5), (c, 0)), .8) if 0 else None; I.box(x, y, z, 17, 17, 14.6, hexmix(c, "#ffffff", .42), hexmix(c, "#12052e", .12), hexmix(c, "#12052e", .5), hexmix(c, "#ffffff", .75)); p.path(P([(a - 23, b - 26), (a - 23, b - 78), (a + 23, b - 78), (a + 23, b - 26)]), p.lin((c, 0), (c, .42)))
def cheats(p):
    hz = 300; sky(p, hz, 80); disc(p, 480, 214, 128, "#ffe27a", "#ff2d8e", 7, .7); haze(p, hz, 90, "#ff5a9a", .5)
    for f in (lambda x: x, lambda x: W - x):                                                        # wire mountains
        r = p.r; pts = [(f(-10), 300), (f(-10), 196), (f(60), 172), (f(120), 214), (f(170), 188), (f(232), 246), (f(280), 236), (f(352), 300)]; p.path(P(pts), p.lin("#3a1170", "#12052e")); p.path(P(pts[1:-1], False), "none", .9, stroke=CYAN, w=1.6)
        for a, b in [((60, 172), (30, 300)), ((60, 172), (110, 300)), ((120, 214), (130, 300)), ((170, 188), (150, 300)), ((170, 188), (212, 300)), ((232, 246), (236, 300)), ((280, 236), (268, 300)), ((280, 236), (316, 300)), ((-10, 196), (60, 240)), ((60, 240), (120, 214)), ((120, 250), (170, 188)), ((170, 240), (232, 246))]: p.path(P([(f(a[0]), a[1]), (f(b[0]), b[1])], False), "none", .4, stroke=CYAN, w=1)
    p.path(rect(0, hz, W, H - hz), p.lin("#5a1680", "#1a0640", "#07021a"))
    for i in range(-22, 23): p.path(P([(480 + i * 14, hz), (480 + i * 96, H)], False), "none", .75, stroke=PINK, w=1.4)
    for i in range(12): y = hz + (H - hz) * (i / 12) ** 2.1; p.path(f"M0,{n(y)}H{W}", "none", .35 + .05 * i, stroke=PINK, w=1 + i * .1)
    p.path(f"M0,{hz}H{W}", "none", 1, stroke="#ffd0e8", w=2)
    def tile(cx, cy, s, c, icon, rot):
        """A thick button token turned a little to the side."""
        with p.group(f"translate({cx} {cy}) rotate({rot}) scale({s})", reg=(-120, -120, 240, 240)):
            for i in range(16, 0, -1): p.path(rect(-50 + i * (1.1 if cx < 480 else -1.1), -50 + i * .9, 100, 100, 22), p.lin(hexmix(c, "#0a0322", .28), hexmix(c, "#0a0322", .72)))
            p.solid(rect(-50, -50, 100, 100, 22), p.lin(hexmix(c, "#ffffff", .32), c, hexmix(c, "#12052e", .35), a=(0, 0, .7, 1)), [("#ffffff", 2.4, 3, 1.4, .8), (hexmix(c, "#12052e", .6), -4, -5, 5, .6)])
            p.path(rect(-37, -37, 74, 74, 14), p.lin(hexmix(c, "#0a0322", .72), hexmix(c, "#0a0322", .5))); p.path(rect(-37, -37, 74, 74, 14), "none", .6, stroke="#fff", w=1.2)
            if icon == "o": p.neon(circ(0, 0, 18), "#ffffff", 6)
            elif icon == "x": p.neon("M-15,-15L15,15M15,-15L-15,15", "#ffffff", 7)
            else:
                with p.group(f"rotate({icon})"): p.path("M0,-23L23,2H10V22H-10V2H-23Z", hexmix(c, "#ffffff", .3), .5, blur=5); p.path("M0,-23L23,2H10V22H-10V2H-23Z", "#fff", stroke="#fff", w=4)
    seq = [(84, 330, .74, CYAN, 0, -12), (222, 262, 1.0, PINK, 90, -7), (394, 222, 1.32, "#8a4dff", 180, -4), (606, 214, 1.62, AMBER, "o", 5), (832, 262, 1.94, PINK, -90, 9)]
    for i in range(len(seq) - 1): a, b = seq[i], seq[i + 1]; q = f"M{a[0]},{a[1]}Q{(a[0]+b[0])/2},{min(a[1],b[1])-70} {b[0]},{b[1]}"; p.path(q, "none", .8, stroke="#fff", w=2.6, dash="1 11"); 
    for x, y, s, c, ic, r in seq: p.path(circ(x + 6 * s, y + (150 + (x > 700) * -10), 62 * s, 11 * s), "#07021a", .6, blur=(10, 4)); p.glow(x, y, 130 * s, c, .75); tile(x, y, s, c, ic, r)
    for _ in range(34): x, y = p.r.uniform(0, W), p.r.uniform(60, 420); s = p.r.uniform(2, 6); p.path(rect(x, y, s, s), p.r.choice([PINK, CYAN, AMBER, "#fff"]), p.r.uniform(.4, 1))

def stilt_house(p):
    hz = 336; sky(p, hz, 90); disc(p, 776, 118, 44, "#fff6fb", "#ffc0de", halo=.45, craters=True); clouds(p, 190, "#8a2f90", .5, 5, 80, 240); skyline(p, hz + 2, 560, 980, .7, 60, 10, "#3a1668", .3, (12, 24)); haze(p, hz, 110, "#ff5aa8", .6)
    fl = 402; R, WH = "#e01f4f", "#fff0f4"
    def house(p):
        for x in (246, 334, 426, 518, 610, 692): p.path(rect(x, 300, 11, fl - 296), p.lin("#0f0428", "#6a2a5a", "#1a0836", a=(0, 0, 1, 0)))
        for a, b in [(257, 334), (437, 518), (621, 692)]: p.path(f"M{a},318L{b},{fl-4}M{b},318L{a},{fl-4}", "none", 1, stroke="#1a0836", w=4)
        x0, x1, y0, y1 = 290, 666, 182, 288; p.path(rect(x0, y0, x1 - x0, y1 - y0), p.lin("#ffe9ee", "#e8b8cf"))
        for i in range(12): xx = x0 + i * 31.4; p.path(rect(xx, y0, 15.7, y1 - y0), p.lin(R, "#a3123f"))                                     # candy wall
        p.path(rect(x0, y0, x1 - x0, 30), p.lin(("#2a0630", .7), ("#2a0630", 0))); p.path(rect(560, y0, 106, y1 - y0), p.lin(("#2a0630", 0), ("#2a0630", .55), a=(0, 0, 1, 0)))
        for x, w in [(318, 62), (566, 62)]:
            p.path(rect(x - 6, 208, w + 12, 56, 3), WH); p.path(rect(x, 214, w, 44), p.rad("#fff6c8", "#ffc45a", "#ff8a3a", a=(.5, .7, .8))); p.path(f"M{x+w/2},214V258M{x},236H{x+w}", "none", 1, stroke=WH, w=3.4, cap="butt"); p.glow(x + w / 2, 238, 84, "#ffb84a", .7)
        p.path(rect(440, 204, 78, 84, 3), WH); p.path(rect(447, 211, 64, 77), p.lin("#1f8a5a", "#0c4a3c")); wx, wy = 479, 238                       # door and wreath
        for i in range(18): a = i * .349; p.path(circ(wx + 18 * math.cos(a), wy + 18 * math.sin(a), 6.4), p.r.choice(["#3ad07e", "#23a862", "#5be89a"]))
        for i in range(6): a = i * 1.047 + .3; p.path(circ(wx + 18 * math.cos(a), wy + 18 * math.sin(a), 2.7), p.r.choice([PINK, AMBER, "#fff"]))
        p.path(P([(wx, wy + 18), (wx - 11, wy + 12), (wx - 11, wy + 25)]) + P([(wx, wy + 18), (wx + 11, wy + 12), (wx + 11, wy + 25)]), "#ff3a5e")
        roof = P([(262, 188), (330, 108), (626, 108), (694, 188)]); p.solid(roof, p.lin("#5a2a86", "#2a1052"), [("#ffd0e6", 0, 5, 3, .5)])
        for i in range(1, 6): y = 108 + i * 13.4; p.path(f"M{n(330-i*11.4)},{n(y)}H{n(626+i*11.4)}", "none", .4, stroke="#12052e", w=1.6)
        sn = "M322,104H634L648,122Q640,134 630,124Q622,142 608,126Q594,138 584,124Q566,146 548,126Q532,136 520,124Q500,148 480,126Q466,136 452,124Q436,142 418,126Q402,138 390,124Q374,144 358,126Q346,136 336,126Q322,138 308,122Z"; p.path(sn, p.lin("#ffffff", "#d9c8f6")); p.path("M314,113Q480,107 640,113", "none", .6, stroke="#fff", w=3)
        p.path(rect(262, 184, 432, 9, 3), WH)
        p.path(rect(230, 288, 486, 13, 2), p.lin("#ffcfe0", "#8a3a78")); p.path(rect(230, 301, 486, 6), "#2a0c4a")
        for i in range(25): x = 236 + i * 19.8; (p.path(rect(x, 262, 3.4, 27), WH, .92) if not 436 < x < 520 else None)
        p.path(rect(230, 259, 208, 4.6, 2), WH); p.path(rect(520, 259, 196, 4.6, 2), WH)
        for i in range(8): y = 301 + i * 12.6; p.path(rect(446 + i * 1.6, y, 66 + i * 1.5, 4.4), hexmix("#ffcfe0", "#5a2064", i / 8))
        cols = [PINK, CYAN, AMBER, "#5be89a", "#ff5a3a"]
        def bulbs(x0, y0, x1, y1, sag, k):
            p.path(f"M{x0},{y0}Q{(x0+x1)/2},{(y0+y1)/2+sag*2} {x1},{y1}", "none", .8, stroke="#1a0836", w=1.4)
            for i in range(k + 1): t = i / k; x = mix(x0, x1, t); y = (1 - t) ** 2 * y0 + 2 * t * (1 - t) * ((y0 + y1) / 2 + sag * 2) + t * t * y1; c = cols[i % 5]; p.path(circ(x, y + 3, 3.3, 4), hexmix(c, "#ffffff", .35)); p.glow(x, y + 3, 17, c, .95)
        for a, b in [(262, 370), (370, 478), (478, 586), (586, 694)]: bulbs(a, 192, b, 192, 12, 9)
        bulbs(230, 262, 334, 262, 14, 8); bulbs(334, 262, 438, 262, 14, 8); bulbs(520, 262, 618, 262, 14, 8); bulbs(618, 262, 716, 262, 14, 8)
        # sleigh, Santa (hat, beard and sack only, seen small from the side) and two deer
        sx, sy = 372, 98; p.path(f"M{sx-36},{sy+7}C{sx-30},{sy+13} {sx+26},{sy+13} {sx+42},{sy-2}", "none", 1, stroke=AMBER, w=3.2); p.path(f"M{sx-20},{sy+9}V{sy-2}M{sx+16},{sy+9}V{sy-2}", "none", 1, stroke=AMBER, w=2.4)
        p.path(circ(sx - 20, sy - 30, 19, 22), p.lin("#9a5cff", "#4a1c8a")); p.path(circ(sx - 24, sy - 53, 6), "#4a1c8a"); p.path(rect(sx - 8, sy - 46, 25, 32, 11), p.lin("#ff4a62", "#b0143c")); p.path(circ(sx + 5, sy - 52, 9.4), "#ffd8c0"); p.path(smooth([(sx - 3, sy - 52), (sx + 6, sy - 48), (sx + 16, sy - 50), (sx + 12, sy - 36), (sx + 5, sy - 31), (sx - 2, sy - 38)], True, .9), "#fff"); p.path(f"M{sx-6},{sy-57}C{sx-4},{sy-76} {sx-10},{sy-80} {sx-23},{sy-70}C{sx-12},{sy-73} {sx+4},{sy-70} {sx+15},{sy-57}Z", "#ff3a5e"); p.path(rect(sx - 8, sy - 60, 25, 5.4, 2.6), "#fff"); p.path(circ(sx - 23, sy - 68, 4), "#fff")
        p.solid(f"M{sx-42},{sy-34}C{sx-38},{sy-14} {sx-6},{sy-20} {sx+20},{sy-22}C{sx+30},{sy-24} {sx+34},{sy-34} {sx+42},{sy-34}C{sx+42},{sy-12} {sx+36},{sy+1} {sx+16},{sy+1}H{sx-26}C{sx-42},{sy+1} {sx-48},{sy-16} {sx-42},{sy-34}Z", p.lin("#ff4a62", "#8a0c34"), [("#fff", 0, 2, 1, .7)])
        def deer(x, y, nose):
            c = p.lin("#ffce9a", "#a2583e"); p.path(f"M{x-22},{y-24}C{x-26},{y-36} {x-10},{y-37} {x+8},{y-35}C{x+16},{y-38} {x+18},{y-48} {x+21},{y-54}L{x+31},{y-55}C{x+38},{y-50} {x+42},{y-46} {x+38},{y-43}C{x+32},{y-41} {x+30},{y-42} {x+27},{y-36}C{x+26},{y-26} {x+22},{y-20} {x+12},{y-19}C{x},{y-17} {x-14},{y-16} {x-22},{y-24}Z", c)
            p.path(f"M{x-18},{y-24}L{x-24},{y-10}L{x-19},{y+6}M{x-10},{y-22}L{x-10},{y-8}L{x-15},{y+6}M{x+13},{y-22}L{x+24},{y-14}L{x+20},{y-1}M{x+19},{y-24}L{x+33},{y-20}L{x+33},{y-8}", "none", 1, stroke="#d08a5a", w=3.6)
            p.path(f"M{x+24},{y-55}C{x+20},{y-66} {x+12},{y-68} {x+12},{y-76}M{x+18},{y-65}L{x+22},{y-74}M{x+27},{y-55}C{x+28},{y-66} {x+36},{y-66} {x+38},{y-74}M{x+31},{y-64}L{x+28},{y-73}", "none", 1, stroke="#ffe0b0", w=2.2); p.path(circ(x + 39, y - 46, 3.2), nose)
            if nose != "#3a1030": p.glow(x + 39, y - 46, 26, "#ff3040", 1)
            p.path(f"M{x+2},{y-35}L{x+4},{y-18}", "none", 1, stroke=R, w=3); p.path(f"M{x-22},{y-28}l-5,3", "none", 1, stroke="#ffe0b0", w=3)
        p.path(f"M{sx+40},{sy-24}Q{sx+90},{sy-14} 484,72M484,72Q530,84 566,70", "none", .9, stroke=AMBER, w=1.6); deer(482, 99, "#3a1030"); deer(576, 99, "#ff3040")
    h = p.cut(house); water(p, hz, spark="#ffb0d6", x=776, wide=60, lines=50); p.mirror(h, fl, .62, (3, 6), 102, .62); p.add(h)
    for x in (246, 334, 426, 518, 610, 692): p.path(circ(x + 5, fl, 20, 2.6), "#ffc0de", .7, blur=(2, .8))
    for x, y, ht, ln in [(120, 470, 330, 26), (60, 480, 240, -22)]: palm(p, x, y, ht, ln, "#0a0322", ("#ff8ac4", -2, 1.4, .7))
    p.path(smooth([(-20, 440), (70, 442), (160, 458), (250, 492), (260, 520), (-20, 520)], True, .9), "#0a0322"); p.path("M-20,440Q90,438 170,462T262,506", "none", .7, stroke="#ff8ac4", w=1.8); grass(p, 474, "#0a0322", 10, 210, 10, 34)
    for i in range(9): y = 440 - i * 28; x = 127 + (i / 9) ** 1.6 * 14; c = [PINK, CYAN, AMBER, "#5be89a"][i % 4]; p.path(circ(x + (i % 2) * 6 - 3, y, 3.2), hexmix(c, "#ffffff", .4)); p.glow(x + (i % 2) * 6 - 3, y, 16, c, .9)

def plane(p):
    hz = 330; sky(p, hz, 40); disc(p, 480, 236, 150, "#fff0a8", "#ff3d7e", 0, .8); clouds(p, 250, "#ffd0a8", .55, 9, 170, 260); clouds(p, 120, "#8a2f8e", .5, 5, 90, 320); skyline(p, hz + 4, -20, 330, .5, 60, 12, "#5a1760", .35, (12, 26)); skyline(p, hz + 4, 640, 980, .4, 44, 10, "#5a1760", .35, (12, 26)); haze(p, hz, 80, "#ffb070", .6)
    p.path(rect(0, hz, W, H - hz), p.lin("#8a2a66", "#3a0f48", "#0f0424"))
    p.path(P([(462, hz), (498, hz), (900, H), (60, H)]), p.lin("#6a2a6a", "#2a0f40", "#150728"))
    for i in range(6): a, b = (i / 6) ** 1.8, ((i + .5) / 6) ** 1.8; f = lambda t: hz + (H - hz) * t; p.path(P([(479 - 6 * a, f(a)), (481 + 6 * a, f(a)), (481 + 7 * b + 4 * b, f(b)), (479 - 11 * b, f(b))]), "#ffe9d0", .9)
    p.path(P([(300, H), (660, H), (520, hz + 40), (440, hz + 40)]), "#0a0220", .55, blur=12)
    for s in (-1, 1):
        for i in range(11): t = (i / 10) ** 2; x, y = 480 + s * mix(22, 470, t), mix(hz + 3, H - 4, t); r = mix(1.3, 7, t); p.path(circ(x, y, r, r * .8), "#fff6da"); p.glow(x, y, r * 7, AMBER if s < 0 else "#ffd890", .95)
        for i in range(9): t = (i / 8) ** 2; x, y = 480 + s * mix(60, 900, t), mix(hz + 3, H - 30, t); p.path(circ(x, y, mix(1, 4, t)), "#c8fff8"); p.glow(x, y, mix(5, 26, t), CYAN, .9)
    cx, cy = 480, 196                                                                               # airliner head-on
    p.glow(cx, cy, 330, "#ffd68a", .4)
    p.solid(P([(cx - 8, cy - 40), (cx - 3, cy - 158), (cx + 3, cy - 158), (cx + 8, cy - 40)]), p.lin("#ff4fa6", "#7a1c6a"), [("#ffe0b0", 1.5, 0, .6, .8)])
    for s in (-1, 1):
        p.solid(P([(cx + s * 18, cy - 62), (cx + s * 132, cy - 80), (cx + s * 134, cy - 76), (cx + s * 20, cy - 48)]), p.lin("#8a4ab0", "#2a0f48"), [("#ffd68a", 0, 1.6, .5, .9)])
        p.solid(P([(cx + s * 34, cy + 6), (cx + s * 180, cy - 14), (cx + s * 396, cy - 58), (cx + s * 402, cy - 76), (cx + s * 407, cy - 75), (cx + s * 402, cy - 52), (cx + s * 190, cy + 8), (cx + s * 34, cy + 40)]), p.lin("#7a3aa0", "#1c0a3a"), [("#ffd68a", 0, 2.4, 1, .95), (PINK, 0, -4, 3, .5)])
        p.path(P([(cx + s * 190, cy + 7), (cx + s * 380, cy - 46), (cx + s * 380, cy - 42), (cx + s * 190, cy + 16)]), "#14062c", .9); p.path(circ(cx + s * 404, cy - 66, 3.6), "#ff4050" if s < 0 else "#5bff9a"); p.glow(cx + s * 404, cy - 66, 34, "#ff4050" if s < 0 else "#5bff9a", 1)
        ex, ey = cx + s * 146, cy + 32; p.path(P([(ex - 7, cy), (ex + 7, cy - 4), (ex + 6, ey - 20), (ex - 6, ey - 20)]), "#3a1658"); p.solid(circ(ex, ey, 33), p.lin("#e6c8ff", "#5a2a86"), [("#ffe6b0", 0, 3, 1.4, .9)]); p.path(circ(ex, ey, 26.5), "#0c0320")
        for i in range(18): a = i * .349; p.path(P([(ex + 6 * math.cos(a), ey + 6 * math.sin(a)), (ex + 25 * math.cos(a), ey + 25 * math.sin(a)), (ex + 25 * math.cos(a + .2), ey + 25 * math.sin(a + .2))]), "#8a62c8", .7)
        p.path(circ(ex, ey, 7.4), p.lin("#fff", "#a07ad0")); p.path(circ(ex, ey, 26.5), "none", .7, stroke=PINK, w=1.6)
        gx = cx + s * 72; p.path(f"M{gx},{cy+20}V{cy+92}", "none", 1, stroke="#1a0836", w=6.5); 
        for k in (-9, 9): p.path(rect(gx + k - 6, cy + 78, 12, 27, 5), "#0a0220"); p.path(rect(gx + k - 6, cy + 78, 12, 27, 5), "none", .6, stroke="#ffb070", w=1)
    p.path(f"M{cx},{cy+40}V{cy+96}", "none", 1, stroke="#1a0836", w=6); 
    for k in (-7, 7): p.path(rect(cx + k - 5, cy + 82, 10, 23, 4), "#0a0220")
    p.solid(circ(cx, cy, 58, 60), p.lin("#fff4fb", "#e0bcf0", "#7a48a8", "#2c1150"), [("#fff0c0", 0, 6, 4, .9), (PINK, 9, 0, 9, .6), (CYAN, -9, 0, 9, .5), ("#fff", 0, 1.8, .4, .9)])
    p.path(f"M{cx-31},{cy-24}Q{cx},{cy-40} {cx+31},{cy-24}L{cx+36},{cy-6}Q{cx},{cy-14} {cx-36},{cy-6}Z", "#150634"); p.path(f"M{cx-10},{cy-31}L{cx-11},{cy-9}M{cx+10},{cy-31}L{cx+11},{cy-9}", "none", 1, stroke="#cfa8ea", w=3); p.path(f"M{cx-28},{cy-22}L{cx-14},{cy-28}L{cx-20},{cy-10}L{cx-32},{cy-9}Z", CYAN, .55)
    p.path(circ(cx, cy + 16, 20, 17), "#fff", .16, blur=5)
    for s in (-1, 1): p.path(circ(cx + s * 40, cy + 26, 5.4), "#fff"); p.glow(cx + s * 40, cy + 26, 100, "#fff2c0", .95); p.glow(cx + s * 40, cy + 26, 26, "#fff", 1)
    p.path(circ(cx, cy + 70, 4), "#fff"); p.glow(cx, cy + 70, 60, "#fff2c0", .9)
    for y, w, o in [(352, 420, .2), (380, 300, .16)]: p.path(circ(480, y, w, 6), "#ffd8b0", o, blur=(20, 4))

def money(p):
    hz = 330; sky(p, hz, 60); disc(p, 640, 206, 142, "#fff0a0", "#ff4a72", 6, .75); clouds(p, 180, "#ffb08a", .5, 6, 120, 260); haze(p, hz, 110, "#ffa35a", .6)
    p.path(rect(0, hz, W, H - hz), p.lin("#7a1f62", "#2a0a40", "#0d0322")); I = Iso(p, 466, 372, .86)
    p.path(circ(480, 430, 480, 70), "#07021a", .55, blur=18)
    G1, G2, G3 = "#8ff0b0", "#2f9a72", "#0f4a52"
    def bundle(x, y, z, w=74, d=36, h=15, band=PINK, top=True):
        I.box(x, y, z, w, d, h, G1, p.lin("#58d090", "#1f7a62"), p.lin("#1a6660", "#0c3a4a")); a = I.at
        for i in range(1, 5): zz = z + h * i / 5; p.path(P([a(x, y + d, zz), a(x + w, y + d, zz)], False), "none", .4, stroke="#0c4a44", w=.8); p.path(P([a(x + w, y + d, zz), a(x + w, y, zz)], False), "none", .4, stroke="#052a34", w=.8)
        b0, b1 = x + w * .4, x + w * .6; p.path(P([a(b0, y + d, z), a(b1, y + d, z), a(b1, y + d, z + h), a(b0, y + d, z + h)]), hexmix(band, "#2a0630", .2)); p.path(P([a(b0, y, z + h), a(b1, y, z + h), a(b1, y + d, z + h), a(b0, y + d, z + h)]), hexmix(band, "#ffffff", .3))
        if top:
            p.path(P([a(x + 4, y + 4, z + h), a(x + w - 4, y + 4, z + h), a(x + w - 4, y + d - 4, z + h), a(x + 4, y + d - 4, z + h)]), "none", .7, stroke="#e8fff0", w=1.1)
            for q in (.2, .8): u, v = a(x + w * q, y + d / 2, z + h); p.path(circ(u, v, 8.4, 4.8), "none", .8, stroke="#e8fff0", w=1.1); p.path(circ(u, v, 3.4, 2), "#e8fff0", .8)
        p.path(P([a(x, y + d, z + h), a(x + w, y + d, z + h), a(x + w, y, z + h)], False), "none", .8, stroke="#e8ffd8", w=1)
    # towers of cash: tallest at the back, like a downtown
    rows = [(-150, 0, [3, 7, 11, 16, 13, 18, 10, 12, 5]), (-62, .5, [4, 8, 6, 10, 7, 9, 5, 3]), (26, 0, [1, 3, 5, 2, 4, 6, 3, 2, 1]), (104, .5, [0, 1, 2, 1, 0, 2, 1, 0])]
    T = [(r / 2 + (i - (len(k) - 1) / 2) * 57 - 18, r / 2 - (i - (len(k) - 1) / 2) * 57 + 18, v, (PINK, AMBER, CYAN)[(i * 2 + j) % 3]) for j, (r, o, k) in enumerate(rows) for i, v in enumerate(k) if v]
    for x, y, k, b in sorted(T, key=lambda t: t[0] + t[1]):
        c = p.at if 0 else None
        for i in range(k): j = (hash((x, i)) if 0 else math.sin(x * 3.1 + i * 7.7) * 3); bundle(x + j, y + math.cos(x + i * 5.1) * 2, i * 15, band=b, top=i == k - 1)
        if k > 11: u, v = I.at(x + 37, y + 18, k * 15 + 2); p.path(f"M{n(u)},{n(v)}v-26", "none", 1, stroke="#ffe9c0", w=1.8); p.path(circ(u, v - 27, 2.8), "#ff5a6a"); p.glow(u, v - 27, 24, "#ff4060", 1)
    for x, y, h, l in [(66, 480, 300, 20), (906, 474, 270, -24)]: palm(p, x, y, h, l, "#0d0322", (AMBER, 1.8 if x < 480 else -1.8, 1.4, .8))
    p.path(smooth([(-20, 448), (120, 456), (300, 486), (480, 494), (700, 486), (860, 456), (980, 446), (980, 530), (-20, 530)], True, .8), "#0d0322")
    for x, y, r, s in [(214, 96, -18, 1), (352, 52, 8, .7), (782, 84, -30, .95), (716, 168, 16, .6)]:           # loose notes in the air
        with p.group(f"translate({x} {y}) rotate({r}) scale({s})", reg=(-60, -60, 120, 120)): d = "M-34,-10C-18,-22 6,2 34,-12V12C8,26 -16,2 -34,14Z"; p.path(d, p.lin("#b6ffd0", "#2f9a72", a=(0, 0, 1, .3))); p.path(circ(0, 1, 7), "none", .8, stroke="#eafff2", w=1.6); p.path("M-28,-7C-16,-15 6,6 28,-6", "none", .7, stroke="#eafff2", w=1)
