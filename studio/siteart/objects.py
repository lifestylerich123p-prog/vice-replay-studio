"""More objects and two big scenes (the home coast and the motel). Same rules as kit.py: (p, x, y, s, ...), y = where it stands."""
from .draw import *
from .kit import *
from .kit import hexmix
GREEN = "#3ddc84"
def board(p, x, y, r):
    p.path(circ(x + 8, y + 14, r * 1.12), "#05010f", .6, blur=12); p.solid(circ(x, y, r * 1.1), "#0a0322", [("#ffffff", 0, 3, 2, .4)])
    for i in range(20):
        a, b = (i - .5) * .31416, (i + .5) * .31416; g = lambda t, q: (x + r * t * math.sin(q), y - r * t * math.cos(q)); W1 = lambda t0, t1: P([g(t0, a), g(t0, (a + b) / 2), g(t0, b), g(t1, b), g(t1, (a + b) / 2), g(t1, a)])
        e = i % 2; p.path(W1(0, .94), "#efe0ff" if e else "#2a1262"); p.path(W1(.56, .64), PINK if e else CYAN); p.path(W1(.87, .95), PINK if e else CYAN)
    p.path(circ(x, y, r * .12), CYAN); p.path(circ(x, y, r * .06), PINK); p.solid(circ(x, y, r * .95), "none", [("#0a0322", -10, -14, 16, .55)])
def dart(p, x, y, s, rot, c=PINK):
    def f(p):
        p.path("M0,0L6,-60H-6Z", "#e8dcff"); p.solid("M-9,-60H9L7,-150H-7Z", p.lin("#fff", "#b49be8", "#4a3088", a=(0, 0, 1, 0)), [(AMBER, 3, 0, 2, .8)]); p.path("M-3,-150H3V-200H-3Z", "#1a0a3c")
        p.solid("M0,-178L-34,-206V-262L0,-236L34,-262V-206Z", p.lin(hexmix(c, "#ffffff", .3), c), [("#ffffff", 0, 3, 2, .7)])
    put(p, x, y, s, f, rot, (-300, -400, 600, 600))
def signpost(p, x, y, s):
    """Beach signpost: four boards pointing different ways. No words, so it serves both languages."""
    def f(p):
        p.path(circ(0, 4, 70, 9), "#05010f", .7, blur=6); p.solid(rect(-9, -372, 18, 376, 5), p.lin("#7a4a8a", "#3a1650", "#1a0630", a=(0, 0, 1, 0)), [(AMBER, 4, 0, 2, .7)])
        for yy, w, k, c, r in [(-350, 214, 1, PINK, -3), (-276, 190, -1, CYAN, 3), (-202, 226, 1, AMBER, 2), (-128, 172, -1, VIOLET, -3)]:
            a = 34 if k > 0 else -34; q = [(-a, 0), (k * w - k * 34, 0), (k * w, 28), (k * w - k * 34, 56), (-a, 56)]; g = f"rotate({r} 0 {yy+28}) translate(0 {yy})"
            with p.group(g, reg=(-400, -400, 900, 900)):
                p.path(P(q), "#05010f", .5, blur=5, tr="translate(5 9)"); p.solid(P(q), p.lin(hexmix(c, "#ffffff", .25), c, hexmix(c, "#12052e", .35)), [("#ffffff", 0, 3, 1.5, .8)])
                for j in range(3): p.path(rect(min(-a, k * (w - 60)) + 26, 13 + j * 13, abs(w - 60) * (.86, .6, .72)[j], 4, 2), "#12052e", .28)
                p.path(circ(0, 28, 5), "#12052e", .6)
    put(p, x, y, s, f, 0, (-420, -420, 840, 520))
def book(p, x, y, s):
    """Open field guide: a sunset plate on the left page, a small map with pins on the right."""
    def f(p):
        p.path(circ(0, 156, 330, 20), "#05010f", .8, blur=9)
        p.solid(P([(-314, 122), (-296, -112), (-8, -92), (8, -92), (296, -112), (314, 122), (16, 148), (-16, 148)]), "#8f0f5a", [("#ff7ac0", 0, 3, 2, .8)])
        for k in (-1, 1):
            d = f"M0,-96C{k*70},-142 {k*190},-140 {k*284},-122L{k*300},104C{k*196},86 {k*76},88 0,132Z"; p.solid(d, p.lin("#fff8ff", "#e4d3fb", "#b79fe0", a=(1, 0, 0, 0) if k > 0 else (0, 0, 1, 0)), [("#ffffff", 0, 3, 1, .9)])
        l = "M-258,-98L-52,-108V34L-262,24Z"; p.path(l, p.lin("#2a0f5e", "#c12a86", "#ffb45e")); c = p.clip(l); p.add(f'<g clip-path="{c}">'); p.path(circ(-150, -12, 44), "#ffe59a"); p.path(rect(-270, 0, 230, 60), "#3a1270"); palm(p, -88, 32, 104, 12, "#12052e"); palm(p, -222, 30, 80, -8, "#12052e"); p.add("</g>")
        r = "M258,-98L52,-108V34L262,24Z"; p.path(r, "#4a2a9a"); c = p.clip(r); p.add(f'<g clip-path="{c}">'); p.path("M40,-120H120C96,-70 134,-40 104,10L120,60H40Z", "#12a8a0"); p.path("M130,40C150,-10 210,-20 270,-80", "none", 1, stroke="#ff9ac0", w=7); p.path("M150,-120L190,60M210,-120L240,60M110,-60L280,-40", "none", .5, stroke="#b79cff", w=2.5); p.add("</g>")
        for px, py, cc in [(154, -26, PINK), (222, -44, AMBER)]: pin(p, px, py, .42, cc)
        for k in (-1, 1):
            for j in range(3): p.path(P([(k * 60, 56 + j * 14 - j), (k * (250 - j * 34), 46 + j * 14)], False), "none", .4, stroke="#3a1c7c", w=5)
        p.path("M0,-96V132", "none", .35, stroke="#3a1c7c", w=6, blur=3)
    put(p, x, y, s, f, 0, (-420, -320, 840, 640))
def paper(p, x, y, s, rot):
    """Rolled-out newspaper: bars for the lines, a skyline photo, no words."""
    def f(p):
        p.path(rect(-200, -150, 430, 330, 6), "#05010f", .6, blur=12); p.solid(P([(-214, -166), (214, -166), (214, 166), (-214, 166)]), p.lin("#fff8ff", "#d9c6f6"), [("#ffffff", 0, 3, 1, .9)])
        p.path(rect(-190, -146, 380, 42, 3), "#1a0b36"); p.path(rect(-176, -132, 190, 14, 3), CYAN); p.path(rect(30, -132, 90, 14, 3), PINK)
        ph = rect(-190, -88, 226, 142); p.path(ph, p.lin("#2a0f5e", "#c12a86", "#ffb45e")); c = p.clip(ph); p.add(f'<g clip-path="{c}">'); p.path(circ(-70, 6, 42), "#ffe59a"); skyline(p, 56, -200, 50, .6, 70, 14, "#1f0a42", .6, (16, 34)); p.add("</g>")
        for i in range(9): p.path(rect(54, -86 + i * 17, 136 - (i % 4) * 14, 7, 2), "#1a0b36", .5)
        for i in range(4): p.path(rect(-190, 72 + i * 20, 180 - (i == 3) * 60, 8, 2), "#1a0b36", .5); p.path(rect(10, 72 + i * 20, 180 - (i == 2) * 80, 8, 2), "#1a0b36", .5)
        p.path("M-214,0H214", "none", .25, stroke="#3a1c7c", w=5, blur=2)
    put(p, x, y, s, f, rot, (-420, -320, 840, 640))
def bubble(p, x, y, s, c, k=1, dots=True):
    def f(p):
        d = f"M-96,-70H96C124,-70 136,-56 136,-30V34C136,60 124,72 96,72H{-20*k}L{-70*k},118L{-62*k},72H-96C-124,72 -136,60 -136,34V-30C-136,-56 -124,-70 -96,-70Z"; p.path(d, "#05010f", .6, blur=9, tr="translate(6 12)"); p.solid(d, p.lin(hexmix(c, "#ffffff", .3), c, hexmix(c, "#12052e", .4)), [("#ffffff", 0, 4, 2, .8)])
        for i in range(3): p.path(circ(-52 + i * 52, 0, 15), "#fff" if dots else "#1a0b36", .95)
    put(p, x, y, s, f, 0, (-300, -240, 600, 480))
# ------------------------------------------------------------------ the motel (home, 404, offline)
def starburst(p, x, y, r, c=AMBER):
    for i in range(12):
        a = math.pi * i / 6; q = r * (1 if i % 2 == 0 else .55); p.neon(P([(x + math.cos(a) * r * .16, y + math.sin(a) * r * .16), (x + math.cos(a) * q, y + math.sin(a) * q)], False), c if i % 2 == 0 else PINK, 3.2)
    p.path(circ(x, y, r * .12), "#fff"); p.glow(x, y, r * 1.9, c, .5)
def motel(p):
    g = 452; sky(p, 380, 150); disc(p, 1130, 250, 96, "#fff0a0", PINK, 6, .8); clouds(p, 170, "#ff7ab8", .45, 9, 150, 300)
    skyline(p, 402, -20, 330, .7, 120, 24, None, .4); skyline(p, 402, 1290, 1640, .35, 130, 24, None, .4); haze(p, 400, 110, None, .55)
    p.path(rect(0, 398, p.w, 200), p.lin("#3a1568", "#12062c"))
    for x, y, h, l in ((180, 440, 330, 40), (1392, 446, 360, -44), (1500, 460, 270, 24), (64, 452, 250, -20)): palm(p, x, y, h, l, "#0c0424", (PINK, 1.8 if x < 700 else -1.8, 1.4, .8))
    x0, x1, top = 236, 1010, 178
    def building(p):
        p.path(rect(x0, top + 14, x1 - x0, g - top - 14), p.lin("#4b1f86", "#2c1260"))                         # wall
        p.path(rect(x0, top + 14, x1 - x0, 24), "#0a0320", .4)
        cols = [PINK, CYAN, AMBER]; n_ = 6; st = (x1 - x0 - 40) / n_
        for fl, y in enumerate((top + 36, top + 160)):
            for i in range(n_):
                x = x0 + 34 + i * st; c = cols[(i + fl) % 3]; h = 92 if fl == 0 else 108
                p.path(rect(x - 4, y - 4, 48, h + 4, 3), "#160633"); p.path(rect(x, y, 40, h, 2), p.lin(hexmix(c, "#ffffff", .12), hexmix(c, "#2a0f50", .35)))   # door
                p.path(rect(x + 9, y + 10, 22, 26, 2), hexmix(c, "#1a0a3a", .45)); p.path(circ(x + 33, y + h * .56, 2.4), "#fff6d8")
                p.path(circ(x + 20, y - 16, 5), "#fff2c4"); p.glow(x + 20, y - 14, 58, "#ffd48a", .75)                   # lamp
                lit = (i * 5 + fl * 3) % 7 not in (2, 5); wx = x + 54
                p.path(rect(wx - 3, y + 6, 58, 54, 2), "#160633"); p.path(rect(wx, y + 9, 52, 48), p.lin("#ffe7a6", "#ff9f5e") if lit else p.lin("#2b1a66", "#160a3a"))
                if lit:
                    p.path(rect(wx, y + 9, 13, 48), "#ff5f8e", .55); p.path(rect(wx + 39, y + 9, 13, 48), "#ff5f8e", .55); p.glow(wx + 26, y + 34, 70, "#ffb45e", .5)
                p.path(f"M{n(wx+26)},{y+9}V{y+57}", "none", 1, stroke="#160633", w=2.4)
        by = top + 132                                                                                         # balcony
        p.path(rect(x0 - 14, by, x1 - x0 + 28, 12), p.lin("#7d3fb4", "#2a1058")); p.neon(f"M{x0-14},{by+13}H{x1+14}", CYAN, 3)
        p.path("".join(f"M{x},{by-34}V{by}" for x in range(x0 - 8, x1 + 12, 13)), "none", .9, stroke="#c79be8", w=1.7); p.path(f"M{x0-14},{by-35}H{x1+14}", "none", 1, stroke="#ffd9f0", w=3)
        for x in range(x0 - 6, x1 + 10, 128): p.path(rect(x, by + 12, 5, g - by - 12), "#1b0a3e")
        p.path(P([(x0 - 34, top + 14), (x0 - 18, top - 8), (x1 + 30, top - 8), (x1 + 44, top + 14)]), p.lin("#8a3fb0", "#3a1568")); p.neon(f"M{x0-34},{top+15}H{x1+44}", PINK, 4)
        # stairs
        for i in range(9): p.path(rect(x1 + 8 + i * 11, by + 6 + i * 15.6, 15, 5), "#8f5ac0")
        p.path(f"M{x1+10},{by-32}L{x1+112},{by+108}", "none", 1, stroke="#ffd9f0", w=2.6)
    building(p)
    # office tower with the starburst: no letters
    p.path(P([(1086, g), (1086, 96), (1120, 70), (1150, 70), (1150, g)]), p.lin("#ff4f9e", "#8d1f7c", "#3a1160")); p.neon(P([(1086, g), (1086, 96), (1120, 70), (1150, 70)], False), PINK, 3)
    for i in range(5): p.path(rect(1098, 132 + i * 44, 40, 26, 4), "#fff0c4" if i % 2 == 0 else "#ffd3e9"); 
    p.glow(1118, 220, 200, PINK, .45); starburst(p, 1118, 62, 54)
    # parking lot, car, pool
    p.path(rect(0, g, p.w, p.h - g), p.lin("#2a1156", "#0b0322")); haze(p, g + 8, 14, PINK, .35)
    with p.group("translate(842 508) scale(.52)"): car_side(p, 0, 0, 1, CYAN, refl=False)
    e = [(300, 484), (640, 484), (706, 546), (212, 546)]; p.path(P(e), p.lin("#9ffff0", "#12b7c4", "#0a5b86")); p.neon(P(e), CYAN, 2.4); p.glow(456, 500, 330, CYAN, .5, 110)
    for i in range(26): a, b = p.r.uniform(270, 640), p.r.uniform(490, 540); p.path(rect(a, b, p.r.uniform(14, 60), 2, 1), "#eafffb", p.r.uniform(.3, .8))
    palm(p, 1264, 506, 300, 36, "#0c0424", (PINK, -1.8, 1.4, .8)); grass(p, 560, "#090219", 0, 1600, 4, 16)
# ------------------------------------------------------------------ small objects (x, y = centre bottom)
def disc_(p, x, y, r):
    p.path(circ(x, y, r), p.lin("#fdf0ff", "#8fe9ff", "#ffa9d8", "#cdb4ff", "#fff2c8", a=(0, 0, 1, 1))); p.path(circ(x, y, r), "none", .8, stroke="#fff", w=2)
    for a, c in ((0, "#ffffff"), (2.1, PINK), (4.0, CYAN)): p.path(P([(x, y), (x + r * math.cos(a), y + r * math.sin(a)), (x + r * math.cos(a + .32), y + r * math.sin(a + .32))]), c, .45)
    p.path(circ(x, y, r * .3), "#e9dcff"); p.path(circ(x, y, r * .3), "none", .7, stroke="#7a5fb8", w=2); p.path(circ(x, y, r * .12), "#120632")
def box(p, x, y, s=1, c=PINK, c2=CYAN):
    def f(p):
        p.path(circ(0, 2, 150, 10), "#05010f", .8, blur=6); p.solid(rect(-120, -150, 240, 150, 6), p.lin(hexmix(c, "#ffffff", .1), hexmix(c, "#12052e", .5)), [("#fff", 0, 2, .6, .5), (c2, -5, 0, 4, .7)])
        p.solid(rect(-134, -196, 268, 52, 8), p.lin(hexmix(c, "#ffffff", .3), c), [("#fff", 0, 2, .6, .7)]); p.path(rect(-20, -196, 40, 196), p.lin(hexmix(c2, "#ffffff", .4), c2, hexmix(c2, "#12052e", .45)))
        for k in (-1, 1): p.solid(f"M0,-196C{k*24},-270 {k*112},-282 {k*106},-232C{k*102},-204 {k*48},-196 0,-196Z", p.lin(hexmix(c2, "#ffffff", .5), c2), [("#12052e", 0, -5, 3, .35)]); p.path(f"M{k*12},-204C{k*36},-236 {k*70},-246 {k*76},-232C{k*72},-214 {k*40},-206 {k*12},-204Z", hexmix(c2, "#12052e", .55))
        p.path(circ(0, -202, 18, 14), hexmix(c2, "#ffffff", .3))
    put(p, x, y, s, f)
def bag(p, x, y, s=1, c=CYAN, rot=0):
    def f(p):
        p.path("M-44,-214C-44,-290 44,-290 44,-214", "none", 1, stroke="#ffe9f6", w=8); p.solid(P([(-96, -220), (96, -220), (84, 0), (-84, 0)]), p.lin(hexmix(c, "#ffffff", .25), c, hexmix(c, "#12052e", .5)), [("#fff", 0, 2, .6, .7), (PINK, -5, 0, 4, .7)])
        p.path(P([(58, -220), (96, -220), (84, 0), (62, 0)]), "#12052e", .25); p.path(circ(0, -110, 36), p.lin("#fff0a0", PINK)); [p.path(bar(0, -110, 36, -108 + i * 10, 3 + i), hexmix(c, "#12052e", .1)) for i in range(4)]
    put(p, x, y, s, f, rot)
def screen(p, x, y, s=1, fn=None):
    def f(p):
        p.path(rect(-14, -34, 28, 34), "#2a1a5a"); p.path(rect(-90, -8, 180, 10, 5), p.lin("#7a5fb8", "#2a1a5a")); p.solid(rect(-250, -330, 500, 298, 12), "#0d0528", [(PINK, 4, 3, 2, .9), (CYAN, -4, 3, 2, .9)])
        c = p.clip(rect(-238, -318, 476, 274, 5)); p.add(f'<g clip-path="{c}">'); p.path(rect(-238, -318, 476, 274), p.lin("#2a0f5e", "#b01d86", "#ff7a6a", "#ffcf7a")); p.path(circ(0, -140, 78), p.lin("#fff0a0", PINK))
        for i in range(5): p.path(rect(-90, -130 + i * 15, 180, 3 + i), "#ff6a8a")
        skyline(p, -90, -240, 240, .3, 84, 18, "#3b0f45", .4, (16, 30)); p.path(rect(-238, -90, 476, 60), p.lin("#3b0f45", "#12051f")); p.path(P([(-238, -318), (-60, -318), (-160, -44), (-238, -44)]), "#fff", .07); p.add("</g>")
        if fn: fn(p)
        p.glow(0, -180, 420, PINK, .3)
    put(p, x, y, s, f)
def bars3(p):
    for i, (c, w) in enumerate(((CYAN, 150), (PINK, 96), (AMBER, 190))): q = -284 + i * 34; p.path(rect(-210, q, 220, 9, 5), "#12052e", .75); p.path(rect(-210, q, w, 9, 5), c); p.path(circ(-210 + w, q + 4.5, 11), "#fff")
def pc(p, x, y, s=1):
    def f(p):
        p.path(circ(0, 2, 130, 10), "#05010f", .8, blur=6); p.solid(rect(-100, -270, 200, 268, 12), p.lin("#38217a", "#110730"), [(PINK, 5, 0, 3, .9), (CYAN, -5, 0, 3, .9)]); p.path(rect(-84, -254, 168, 236, 8), "#090220")
        for i, c in enumerate((PINK, CYAN, AMBER)): 
            q = -214 + i * 76; p.neon(circ(0, q, 32), c, 4); p.glow(0, q, 74, c, .5)
            for k in range(7): a = k * math.tau / 7; p.path(f"M0,{q}Q{n(18*math.cos(a+.5))},{n(q+18*math.sin(a+.5))} {n(27*math.cos(a))},{n(q+27*math.sin(a))}", "none", .9, stroke=hexmix(c, "#ffffff", .3), w=4)
    put(p, x, y, s, f)
def clipboard(p, x, y, s=1, rot=-6, done=3):
    def f(p):
        p.path(rect(-120, -300, 252, 310, 10), "#000", .5, blur=9); p.solid(rect(-126, -310, 252, 310, 10), p.lin("#fdf4ff", "#d9c4f2"), [(PINK, 4, 0, 3, .5)]); p.path(rect(-52, -326, 104, 30, 8), p.lin("#7a5fb8", "#3a2470"))
        for i in range(5):
            q = -260 + i * 48; p.path(rect(-98, q, 28, 28, 6), "none", 1, stroke="#4a2a80", w=4); p.path(rect(-52, q + 9, (130, 100, 140, 84, 116)[i], 9, 4), "#8f77b8")
            if i < done: p.path(f"M-93,{q+13}L-85,{q+22}L-68,{q-2}", "none", 1, stroke=PINK, w=7)
    put(p, x, y, s, f, rot)
def atm(p, x, y, s=1):
    def f(p):
        p.path(circ(0, 2, 140, 10), "#05010f", .8, blur=6); p.solid(rect(-110, -330, 220, 328, 14), p.lin("#46288c", "#160a3c"), [(CYAN, 5, 0, 3, .9), (PINK, -5, 0, 3, .9)]); p.path(rect(-110, -330, 220, 48, 14), p.lin(PINK, "#a01070")); p.path(rect(-84, -262, 168, 96, 6), p.lin("#053a3a", "#0b8a80")); p.path(rect(-84, -262, 168, 96, 6), "none", 1, stroke=CYAN, w=2.4); p.glow(0, -214, 170, CYAN, .5)
        p.path(rect(-60, -232, 90, 9, 4), "#bffff4"); p.path(rect(-60, -208, 60, 9, 4), "#bffff4", .7)
        for i in range(12): p.path(rect(-74 + (i % 3) * 26, -148 + (i // 3) * 22, 20, 15, 3), "#cdb8f0")
        p.path(rect(26, -146, 60, 8, 3), "#05010f"); p.path(rect(-70, -46, 140, 12, 4), "#05010f"); p.solid(P([(-54, -42), (54, -42), (62, 14), (-62, 14)]), p.lin("#7df0b0", "#2a9a68"), [("#fff", 0, 2, .5, .6)]); p.path(circ(0, -14, 14), "#1a6a48")
    put(p, x, y, s, f)
def winch(p, x0, y0, x1, y1): p.path(f"M{x0},{y0}Q{(x0+x1)/2},{max(y0,y1)+46} {x1},{y1}", "none", 1, stroke="#ffd9f0", w=5); p.path(f"M{x0},{y0}Q{(x0+x1)/2},{max(y0,y1)+46} {x1},{y1}", "none", .7, stroke="#5a3a90", w=5, dash="3 7", cap="butt")
def star5(p, x, y, r, c, op=1): p.path(P([(x + (r if i % 2 == 0 else r * .44) * math.sin(math.pi * i / 5), y - (r if i % 2 == 0 else r * .44) * math.cos(math.pi * i / 5)) for i in range(10)]), c, op)
def stars5(p, x, y, r=46):
    for i in range(5): star5(p, x + (i - 2) * r * 2.3, y, r, p.lin("#fff6c8", AMBER) if i < 3 else "#3a2470"); star5(p, x + (i - 2) * r * 2.3, y, r, "none"); 
    for i in range(3): p.glow(x + (i - 2) * r * 2.3, y, r * 2.4, AMBER, .5)
def cloud_(p, x, y, s, c=CYAN): d = f"M{x-150*s},{y}C{x-230*s},{y} {x-222*s},{y-104*s} {x-140*s},{y-98*s}C{x-124*s},{y-190*s} {x+14*s},{y-196*s} {x+40*s},{y-118*s}C{x+108*s},{y-158*s} {x+176*s},{y-90*s} {x+140*s},{y-56*s}C{x+210*s},{y-52*s} {x+206*s},{y} {x+148*s},{y}Z"; p.path(d, p.lin("#3a2080", "#1a0c48"), .9); p.neon(d, c, 5)
def globe(p, x, y, r, c=CYAN):
    p.path(circ(x, y, r), p.lin("#2a1766", "#0c0428")); p.neon(circ(x, y, r), c, 5)
    for k in (.36, .74): p.path(circ(x, y, r * k, r), "none", .8, stroke=c, w=3)
    for k in (-.5, 0, .5): p.path(f"M{n(x-r*math.sqrt(1-k*k))},{n(y+r*k)}H{n(x+r*math.sqrt(1-k*k))}", "none", .8, stroke=c, w=3)
def card_(p, x, y, s, rot=-10, c=PINK): put(p, x, y, s, lambda p: (p.path(rect(-150, -88, 312, 200, 18), "#000", .5, blur=9), p.solid(rect(-156, -98, 312, 196, 18), p.lin(hexmix(c, "#ffffff", .25), c, "#5a1f9a", a=(0, 0, 1, 1)), [("#fff", 0, 2, .6, .7)]), p.path(rect(-128, 36, 256, 34, 5), "#f7ecff"), *[p.path(rect(-116 + i * 41, 46, 26, 14, 2), "#2a0f50") for i in range(6)], p.path(circ(92, -40, 28), "#ffd06a"), p.path(rect(-126, -66, 120, 12, 5), "#fff", .85), p.path(rect(-126, -44, 80, 10, 5), "#fff", .6)), rot)
def house(p, x, y, s=1):
    def f(p):
        p.solid(rect(-150, -150, 300, 150), p.lin("#ff8cc0", "#a8408e"), [(AMBER, 4, 0, 4, .6)]); p.solid(P([(-186, -150), (-120, -232), (120, -232), (186, -150)]), p.lin("#6a2f9a", "#2a1058"), [("#ffd98a", 0, 3, 1, .7)])
        p.path(rect(-116, -112, 70, 58, 3), p.lin("#fff0b8", "#ffa85e")); p.path("M-81,-112V-54M-116,-84H-46", "none", 1, stroke="#6a2f9a", w=4); p.path(rect(-14, -120, 140, 120, 4), p.lin("#3a2080", "#1a0c48"))
        for i in range(5): p.path(f"M-14,{-104+i*22}H126", "none", .7, stroke=CYAN, w=2)
        p.glow(-80, -84, 110, "#ffd98a", .7)
    put(p, x, y, s, f)
def key_(p, x, y, s, rot=-30): put(p, x, y, s, lambda p: (p.solid("M60,-13H250V13H226V44H204V13H182V34H160V13H60Z", p.lin("#fff2b0", AMBER, "#a0561c"), [("#fff", 0, 2, .5, .8)]), p.path(circ(0, 0, 68) + circ(-14, 0, 28), p.lin("#fff2b0", AMBER, "#a0561c"), rule="evenodd")), rot)
def handheld(p, x, y, s, c): put(p, x, y, s, lambda p: (p.solid(rect(-52, -190, 104, 190, 16), "#0d0528", [(c, 4, 0, 3, .9)]), p.path(rect(-42, -176, 84, 158, 8), p.lin(hexmix(c, "#ffffff", .3), hexmix(c, "#2a0f50", .5))), p.path(P([(-14, -118), (22, -96), (-14, -74)]), "#fff")))
def stick(p, x, y, s=1): put(p, x, y, s, lambda p: (p.path(rect(-330, -70, 676, 156, 10), "#000", .5, blur=10), p.solid(rect(-340, -80, 660, 150, 8), p.lin("#0f7a70", "#07323a"), [("#fff", 0, 2, .5, .6)]), *[p.solid(rect(-250 + i * 168, -56, 138, 102, 6), p.lin("#3a2080", "#120632"), [(PINK, 0, 3, 1, .8)]) for i in range(3)], *[p.path(rect(262 + 0, -62 + i * 11, 58, 6), AMBER) for i in range(11)], p.path(rect(-236, -14, 110, 14, 3), CYAN), p.path(rect(-68, -14, 80, 14, 3), PINK), p.path(rect(100, -14, 100, 14, 3), AMBER), p.path(circ(-322, -4, 12), "#07010f")), -14)
def ring3(p, x, y):
    for a, c in ((0.3, CYAN), (2.4, AMBER), (4.4, PINK)): p.path(f"M{x-300},{y}A300,86 0 1 0 {x+300},{y}A300,86 0 1 0 {x-300},{y}Z", "none", .3, stroke=CYAN, w=2); q, z = x + 300 * math.cos(a), y + 86 * math.sin(a); p.path(circ(q, z, 17), c); p.glow(q, z, 70, c, 1)
# ------------------------------------------------------------------ the coast behind the home page
def home(w, h, hz, sun, city, palmset, bridge):
    p = Pic("dusk", 5, w, h); m = p.m = dict(p.m); m["sky"] = ["#0d0717", "#180a35", "#4a1470", "#c12a86", "#ffa35e"]
    p.path(rect(0, 0, w, h), p.lin(*[(c, 1, o) for c, o in zip(m["sky"], (0, .28, .62, .86, 1))], a=(0, 0, 0, hz), user=True))
    for _ in range(int(w * hz / 6500)): x, y = p.r.uniform(0, w), p.r.uniform(0, hz * .55); p.path(circ(x, y, p.r.choice([.8, 1.1, 1.6])), "#fff", p.r.uniform(.2, .8) * (1 - y / hz))
    disc(p, *sun, "#fff0a0", PINK, 5, .7); clouds(p, hz * .8, "#ff7aa8", .5, 7, 120, 300)
    k = city[4]; skyline(p, hz + 2, city[0], city[1], city[2], city[3], 34, "#3a1160", .2, (34, 74), None, k); skyline(p, hz + 2, city[0] - 30, city[1] + 30, city[2] + .06, city[3] * .72, 22, "#1f0a42", .55, (26, 60), (PINK, CYAN), k)
    haze(p, hz, 110, "#ff6a98", .5); water(p, hz, spark="#ffc09a", x=sun[0], wide=130, lines=120, bottom=h)
    a, b, y0, y1 = bridge; f = lambda t: (mix(a, b, t), y0 - math.sin(t * math.pi) * y1)          # causeway with street lamps
    deck = [f(i / 40) for i in range(41)]
    for i in range(2, 40, 2): x, y = f(i / 40); p.path(rect(x - 3, y, 6, hz + 30 - y), "#14062e")
    p.path(P(deck + [(x, y + 9) for x, y in deck[::-1]]), "#1a0838"); p.path(P(deck, False), "none", .9, stroke="#ff9ac0", w=1.6)
    for i in range(1, 40, 3): x, y = f(i / 40); p.path(P([(x, y), (x, y - 17)], False), "none", 1, stroke="#14062e", w=2); p.glow(x, y - 18, 15, "#ffe0a0", 1); p.path(circ(x, y - 18, 1.8), "#fff6d8")
    for i in range(1, 40, 2): x, y = f((i + .3) / 40); c = "#fff0c0" if i % 4 == 1 else "#ff3a5a"; p.path(rect(x - 5, y - 5, 10, 4, 2), "#0a0320"); p.glow(x + 5, y - 3, 13, c, 1)
    p.path(rect(0, h - (h - hz) * .75, w, (h - hz) * .75 + 1), p.lin(("#0d0717", 0), ("#0d0717", .75, .6), ("#0d0717", 1)))
    for q in palmset: palm(p, *q, "#0a0418", (PINK, 2.2 if q[0] < w / 2 else -2.2, 1.6, .8))
    return p
# ------------------------------------------------------------------ Dec 28: own objects in place of look-alikes
def deck(p, x, y, s=1, c="#6a3fd0", led=CYAN):
    """A games console of our own: a flat 1980s tape-deck shape with sunset stripes and two dials, like no real one."""
    def f(p):
        p.path(circ(0, 6, 262, 13), "#05010f", .8, blur=7)
        for k in (-1, 1): p.path(rect(k * 176 - 26, -10, 52, 14, 5), "#0a0322")
        p.solid(rect(-240, -72, 480, 66, 10), p.lin("#2c1a5e", "#150a3a", "#090220"), [(PINK, 5, 0, 3, .8), (CYAN, -5, 0, 3, .8), ("#ffffff", 0, 1.6, .5, .4)])
        p.solid(rect(-226, -132, 452, 66, 14), p.lin(hexmix(c, "#ffffff", .35), c, hexmix(c, "#12052e", .5)), [("#ffffff", 0, 3, 1.4, .8), (PINK, 5, 0, 3, .6), (CYAN, -5, 0, 3, .6)])
        for i, q in enumerate((PINK, "#ff7a5a", AMBER)): p.path(rect(-240, -60 + i * 12, 212, 7), q)
        p.path(rect(-196, -108, 232, 13, 5), "#07010f"); p.path("M-190,-94H30", "none", .8, stroke="#fff", w=1.4)
        for i in range(9): p.path(rect(66 + i * 9, -114, 4, 28, 2), "#12052e", .55)
        for a in (88, 156):
            p.path(circ(a, -39, 24), "#05010f"); p.solid(circ(a, -39, 20), p.lin("#f4e9ff", "#a88be0", "#3a2478"), [("#ffffff", 0, 2, .8, .8)]); p.path(f"M{a},-39L{a + (9 if a < 100 else -8)},-54", "none", 1, stroke="#1a0b36", w=4)
        p.path(circ(-4, -39, 6), led); p.glow(-4, -39, 60, led, 1)
        for i in range(3): p.path(circ(196, -108 + i * 13, 3.6), (PINK, AMBER, CYAN)[i])
    put(p, x, y, s, f)
def plinth(p, x, y, w, h, c=PINK): p.path(circ(x, y + 3, w * .56, 8), "#05010f", .7, blur=6); p.solid(rect(x - w / 2, y - h, w, h, 5), p.lin("#4a2a90", "#1f0f4e", "#0d0528"), [("#ffffff", 0, 2, .8, .7), (c, 4, 0, 3, .8), (c, -4, 0, 3, .8)]); p.neon(f"M{x - w / 2 + 6},{y - h + 2}H{x + w / 2 - 6}", c, 3)
def spare_card(p, x, y, s=1, c="#23c9a0"):
    """A storage card about to go into its slot: our own shape, no maker's name."""
    def f(p):
        p.path(P([(-60, 8), (60, 8), (92, 118), (-92, 118)]), p.lin(("#aafff0", .6), ("#aafff0", .04)), mode="screen", blur=4)
        d = "M-84,-196Q-84,-212 -68,-212H50L84,-180V-14Q84,0 70,0H-70Q-84,0 -84,-14Z"; p.path(d, "#05010f", .6, blur=10, tr="translate(6 12)"); p.solid(d, p.lin(hexmix(c, "#ffffff", .35), c, hexmix(c, "#0a0a3c", .5)), [("#ffffff", 0, 3, 1.4, .8), (PINK, 6, 0, 4, .6)])
        p.path(rect(-62, -184, 108, 92, 8), "#12052e", .75); p.path(circ(-8, -134, 30), p.lin("#fff0a0", "#ff8a5a", PINK)); [p.path(bar(-8, -134, 30, -132 + i * 7, 2 + i * .7), "#1a0b36") for i in range(4)]
        for i in range(4): p.path(rect(-52, -76 + i * 12, 104, 4, 2), "#0a0a3c", .4)
        for i in range(8): p.path(rect(-58 + i * 15, -2, 9, 16, 1), p.lin("#fff2b0", AMBER, "#a0561c"))
    put(p, x, y, s, f)
def big_slot(p, y=378):
    """The top of a machine close up, with the slot the card belongs to."""
    p.solid(P([(150, y), (810, y), (960, y + 130), (0, y + 130)]), p.lin("#6a48c8", "#2c1766", "#120632"), [("#ffffff", 0, 3, 1.4, .8)]); p.path(P([(356, y + 30), (604, y + 30), (622, y + 62), (338, y + 62)]), "#05010f"); p.neon(P([(356, y + 30), (604, y + 30), (622, y + 62), (338, y + 62)]), CYAN, 3); p.glow(480, y + 44, 240, CYAN, .55)
    for i in range(5):
        for k in (-1, 1): p.path(P([(480 + k * (190 + i * 26), y + 24), (480 + k * (202 + i * 26), y + 24), (480 + k * (238 + i * 34), y + 92), (480 + k * (224 + i * 34), y + 92)]), "#0a0322", .5)
def shirt(p, x, y, s=1, c=PINK, c2=AMBER):
    """Beach shirt with round five-petal flowers."""
    def f(p):
        p.path("M0,-300C0,-326 26,-324 20,-304C16,-292 0,-292 0,-276", "none", 1, stroke="#e8d8ff", w=5); p.path("M-120,-214L0,-276L120,-214", "none", 1, stroke="#e8d8ff", w=7)
        d = "M-52,-244L-108,-226L-176,-138L-126,-104L-100,-130L-104,0H104L100,-130L126,-104L176,-138L108,-226L52,-244L0,-190Z"; p.path(d, "#05010f", .5, blur=10, tr="translate(6 12)"); p.solid(d, p.lin(hexmix(c, "#ffffff", .15), c, hexmix(c, "#12052e", .4)), [("#fff", 0, 2, .6, .6), (CYAN, -6, 0, 5, .7)])
        cl = p.clip(d); p.add(f'<g clip-path="{cl}">')
        for i, (a, b, r) in enumerate(((-74, -176, 19), (68, -172, 22), (-46, -104, 21), (52, -82, 19), (-78, -34, 19), (8, -34, 16), (82, -14, 20), (138, -142, 17), (-140, -140, 16))):
            q = ("#fff4fb", c2, "#fff4fb")[i % 3]
            for k in range(5): t = k * 1.2566 + i; p.path(circ(a + r * .62 * math.cos(t), b + r * .62 * math.sin(t), r * .46), q, .95)
            p.path(circ(a, b, r * .28), "#8f1f7c"); p.path(circ(a, b, r * .13), "#fff0a0")
        p.add("</g>"); p.path("M-52,-244L0,-190L-26,-164ZM52,-244L0,-190L26,-164Z", hexmix(c, "#ffffff", .5)); p.path("M0,-188V0", "none", .6, stroke="#12052e", w=2.4)
        for i in range(4): p.path(circ(7, -150 + i * 40, 3.4), "#fff4fb")
    put(p, x, y, s, f)
def rail(p, y=112): p.path(rect(60, y + 5, 840, 9, 4), "#05010f", .5, blur=5); p.path(rect(60, y - 5, 840, 10, 5), p.lin("#ffffff", "#b49be8", "#4a3088")); [p.path(rect(a - 5, y, 10, 420), p.lin("#c9b8f0", "#4a3480", a=(0, 0, 1, 0))) for a in (86, 874)]
def barber(p, x, y, s=1):
    """Barber's pole: a turning striped glass tube between two gold caps."""
    def f(p):
        t = rect(-38, -300, 76, 236, 6); p.path(t, "#fff4fb"); c = p.clip(t); p.add(f'<g clip-path="{c}">')
        for i in range(-1, 9): v = -330 + i * 46; p.path(P([(-60, v + 60), (60, v), (60, v + 17), (-60, v + 77)]), (PINK, CYAN)[i % 2])
        p.path(rect(-38, -300, 76, 236), p.lin(("#1a0b36", .75), ("#1a0b36", 0), ("#ffffff", .35), ("#1a0b36", 0), ("#1a0b36", .8), a=(0, 0, 1, 0))); p.add("</g>"); p.glow(0, -180, 230, PINK, .5)
        g = p.lin("#8a4a1a", "#ffd98a", "#fffbe6", "#ffb54a", "#6a2f14", a=(0, 0, 1, 0)); p.path(rect(-50, -66, 100, 22, 6), g); p.path(rect(-34, -44, 68, 44, 8), g); p.path(rect(-50, -320, 100, 22, 6), g); p.path(circ(0, -334, 27, 23), g)
    put(p, x, y, s, f)
def scissors(p, x, y, s=1, rot=0):
    def f(p):
        m = p.lin("#ffffff", "#c9b8f0", "#5a4490", a=(0, 0, 1, 0))
        for k in (-1, 1):
            with p.group(f"rotate({k * 17})", reg=(-300, -300, 600, 600)): p.solid(f"M{-k * 13},30L{-k * 9},-206Q0,-190 {k * 9},-150L{k * 13},30Z", m, [("#ffffff", 0, 2, .6, .8)])
            p.path(circ(k * 48, 108, 34, 44), "none", 1, stroke=(PINK, CYAN)[k > 0], w=17, tr=f"rotate({-k * 16} {k * 48} 108)"); p.path(f"M{-k * 8},26L{k * 26},72", "none", 1, stroke=(PINK, CYAN)[k > 0], w=17)
        p.path(circ(0, 6, 10), AMBER)
    put(p, x, y, s, f, rot, (-300, -300, 600, 600))
def comb(p, x, y, s=1, rot=0, c=AMBER):
    def f(p): p.path(rect(-150, -30, 300, 66, 8), "#05010f", .5, blur=8, tr="translate(5 12)"); p.solid(rect(-150, -36, 300, 26, 8), p.lin(hexmix(c, "#ffffff", .4), c), [("#ffffff", 0, 2, .8, .8)]); [p.path(rect(-146 + i * 12.6, -14, 7, 48, 3), hexmix(c, "#12052e", .12)) for i in range(24)]
    put(p, x, y, s, f, rot)
def dossier(p, x, y, s=1, rot=-4):
    """A police file: a fingerprint and five steps, three of them lit. No badge, no star."""
    def f(p):
        p.path(rect(-250, -300, 520, 306, 10), "#05010f", .6, blur=12, tr="translate(4 12)"); p.solid("M-262,-296H-120L-96,-326H40L64,-296H262V4H-262Z", p.lin("#ffd98a", "#e08a3a"), [("#ffffff", 0, 2, .8, .7)]); p.solid(rect(-238, -280, 476, 262, 4), p.lin("#fdf4ff", "#dcc9f4"), [("#ffffff", 0, 2, .8, .9)])
        p.path(rect(-214, -258, 168, 214, 8), "#cdb8f0", .55); cx, cy = -130, -150; q = p.clip(circ(cx, cy, 70, 92)); p.add(f'<g clip-path="{q}">')
        for i in range(9): r = 9 + i * 10.5; p.path(f"M{n(cx - r)},{cy + 60 + i * 4}C{n(cx - r)},{n(cy - r * 1.5)} {n(cx + r)},{n(cy - r * 1.5)} {n(cx + r)},{cy + 70 - i * 3}", "none", 1, stroke="#7a1f86" if i % 2 else "#c0187a", w=5, dash=(None, "46 9", "80 12", "30 8")[i % 4])
        p.add("</g>")
        for i in range(5): h = 34 + i * 34; c = (CYAN, "#7a56d6", AMBER, "#ff7a5a", PINK)[i]; p.path(rect(-14 + i * 50, -44 - h, 38, h, 4), c if i < 3 else "#cbb6e8"); p.path(rect(-14 + i * 50, -44 - h, 38, 5, 2), "#ffffff", .5)
        p.path(rect(-14, -258, 150, 13, 4), "#7a5fb8"); p.path(rect(-14, -234, 96, 10, 4), "#a58cd0")
        p.path("M-170,-316V-268", "none", 1, stroke="#8a70c4", w=7)
    put(p, x, y, s, f, rot)
def play_mark(p): p.path(P([(-34, -226), (48, -180), (-34, -134)]), "#fff")
def kettlebell(p, x, y, s=1, c=PINK):
    def f(p):
        p.path(circ(0, 4, 150, 12), "#05010f", .8, blur=7); d = "M-78,-196C-104,-290 -62,-330 0,-330C62,-330 104,-290 78,-196"
        p.path(d, "none", 1, stroke="#0a0322", w=46); p.path(d, "none", 1, stroke="#6a55b4", w=36); p.path(d, "none", .8, stroke="#d8ccff", w=7, tr="translate(-8 -7)")
        b = "M-62,-214C-150,-176 -164,-74 -98,-6Q-92,0 -80,0H80Q92,0 98,-6C164,-74 150,-176 62,-214Q0,-236 -62,-214Z"; p.solid(b, p.lin(hexmix(c, "#ffffff", .35), c, hexmix(c, "#12052e", .65)), [("#ffffff", 3, 5, 3, .7), (CYAN, -10, 0, 9, .8)])
        p.path(circ(0, -108, 56), "#12052e", .4); p.path(circ(0, -108, 46), p.lin("#fff0a0", "#ff8a5a", PINK)); [p.path(bar(0, -108, 46, -106 + i * 10, 2.4 + i), "#3a1040") for i in range(4)]
    put(p, x, y, s, f)
def foxhead(p, x, y, s=1, c=CYAN):
    """A legendary animal: a white fox looking at you (own shapes, not the game's art)."""
    def f(p):
        p.glow(0, -140, 330, c, .6)
        for d in (-1, 1):
            p.path(P([(d * 40, -236), (d * 168, -372), (d * 176, -170)]), p.lin("#ffffff", "#b9c8f0")); p.path(P([(d * 82, -236), (d * 150, -326), (d * 154, -196)]), "#ff8fc4")
        h = "M0,-262C84,-262 176,-196 180,-138C184,-92 116,-78 84,-34C60,2 36,34 0,34C-36,34 -60,2 -84,-34C-116,-78 -184,-92 -180,-138C-176,-196 -84,-262 0,-262Z"
        p.solid(h, p.lin("#ffffff", "#e6edff", "#a9b8e8"), [(c, 7, 4, 7, .9), (PINK, -7, -3, 8, .5)]); p.path("M0,-150C34,-132 92,-116 108,-92C92,-66 66,-34 44,-4C30,16 16,24 0,24C-16,24 -30,16 -44,-4C-66,-34 -92,-66 -108,-92C-92,-116 -34,-132 0,-150Z", "#ffffff", .85)
        for d in (-1, 1): p.glow(d * 82, -142, 60, c, .9); p.path(P([(d * 48, -134), (d * 78, -158), (d * 118, -152), (d * 88, -130)]), c); p.path(circ(d * 84, -145, 4.5, 11), "#07040f")
        p.path("M-30,-22Q0,-34 30,-22Q18,12 0,14Q-18,12 -30,-22Z", "#0d0620")
    put(p, x, y, s, f)
def bulb(p, x, y, s=1):
    """A tip: a glowing light bulb."""
    def f(p):
        p.glow(0, -220, 330, AMBER, .75); g = "M-46,-92C-50,-138 -112,-164 -112,-236A112,112 0 0 1 112,-236C112,-164 50,-138 46,-92Z"
        p.solid(g, p.rad("#fffbe0", "#ffe08a", "#ff9a4d") if hasattr(p, "rad") else p.lin("#fff6c8", "#ffd98a", "#ff8a5a"), [("#ffffff", 7, 7, 5, .9), (PINK, -8, -3, 8, .6)])
        p.path("M-26,-96L-40,-206L-14,-184L0,-212L14,-184L40,-206L26,-96", "none", 1, stroke="#c0187a", w=6); p.path("M-70,-262C-62,-300 -38,-316 -12,-322", "none", .9, stroke="#ffffff", w=11)
        for i in range(4): p.path(rect(-46 + i * 3, -88 + i * 20, 92 - i * 6, 14, 7), p.lin("#6a4bc4", "#f0e6ff", "#6a4bc4", "#1c0c4a", a=(0, 0, 1, 0)))
        for i in range(9):
            a = math.radians(-180 + i * 22.5); p.path(P([(152 * math.cos(a), -236 + 152 * math.sin(a)), (188 * math.cos(a), -236 + 188 * math.sin(a))], False), "none", .95, stroke=AMBER, w=7)
    put(p, x, y, s, f)
def award(p, x, y, s=1):
    """An award of our own: a faceted star on a slim column."""
    def f(p):
        p.path(circ(0, 4, 120, 11), "#05010f", .8, blur=7); p.solid(rect(-96, -46, 192, 46, 6), p.lin("#4a2a90", "#160a3a"), [("#ffffff", 0, 2, .8, .7), (PINK, 5, 0, 4, .8)]); p.neon("M-86,-44H86", PINK, 3)
        p.solid("M-34,-46L-13,-196H13L34,-46Z", p.lin("#8a4a1a", "#ffd98a", "#fffbe6", "#c8762a", a=(0, 0, 1, 0)), [("#ffffff", 0, 2, .8, .6)])
        p.glow(0, -282, 230, AMBER, .7); pt = lambda i, r: (r * math.sin(i * math.pi / 5), -282 - r * math.cos(i * math.pi / 5))
        for i in range(10): r = (128, 56); p.path(P([(0, -282), pt(i, r[i % 2]), pt(i + 1, r[(i + 1) % 2])]), ("#fff6c8", "#ffb84a", "#ffd98a", "#c86a2a", "#ffc56a", "#a0481c", "#ffd07a", "#d8782a", "#fff0b0", "#ffa83a")[i])
        p.path(P([pt(i, (128, 56)[i % 2]) for i in range(10)]), "none", .9, stroke="#fffbe6", w=3)
    put(p, x, y, s, f)
def price_tag(p, x, y, s=1, rot=0, c=PINK):
    """x, y = the hole the tag hangs from."""
    def f(p):
        p.path("M0,0C-10,-70 30,-110 10,-190", "none", 1, stroke="#e8d8ff", w=4); d = "M-26,-34H26L92,40V300Q92,316 76,316H-76Q-92,316 -92,300V40Z"; p.path(d, "#05010f", .55, blur=11, tr="translate(6 14)")
        p.solid(d, p.lin(hexmix(c, "#ffffff", .3), c, hexmix(c, "#12052e", .4)), [("#ffffff", 0, 3, 1.4, .8), (CYAN, -5, 0, 5, .6)]); p.path(circ(0, 6, 15), "#0d0524"); p.path(circ(0, 6, 19), "none", 1, stroke="#ffd98a", w=6)
        p.path(circ(0, 150, 52), p.lin("#fff0a0", "#ff8a5a", "#ff5fae")); [p.path(bar(0, 150, 52, 154 + i * 12, 2.6 + i), hexmix(c, "#12052e", .3)) for i in range(4)]
        for i, w in enumerate((104, 64)): p.path(rect(-w / 2, 236 + i * 24, w, 10, 5), "#fff4fb", .75)
    put(p, x, y, s, f, rot, (-300, -300, 600, 700))
def shopfront(p, x, y, s=1):
    """A small store at night: striped awning, lit window, no sign."""
    def f(p):
        p.path(rect(-330, -6, 660, 18, 6), "#05010f", .8, blur=7); p.solid(rect(-310, -330, 620, 330, 6), p.lin("#7a3fb0", "#4a1f86", "#2a1058"), [("#ffffff", 0, 2, .8, .6), (PINK, 5, 0, 4, .7)])
        p.path(rect(-276, -190, 330, 150, 4), p.lin("#fff0c0", "#ffc07a", "#ff8a8a")); p.glow(-110, -110, 260, "#ffc07a", .6); p.path(rect(-276, -190, 330, 150, 4), "none", 1, stroke="#1a0b36", w=9)
        for i, (a, c) in enumerate(((-224, "#8a4dff"), (-112, PINK), (4, "#12a89a"))):
            p.path(P([(a - 34, -122), (a + 34, -122), (a + 40, -44), (a - 40, -44)]), p.lin(hexmix(c, "#ffffff", .2), c)); p.path(f"M{a - 17},-122C{a - 17},-158 {a + 17},-158 {a + 17},-122", "none", 1, stroke="#fff4fb", w=5)
        p.path(rect(98, -200, 160, 200, 4), "#1a0b36"); p.path(rect(110, -188, 136, 188), p.lin("#ffd98a", "#ff8a7a")); p.path(rect(110, -188, 136, 188), "#4a1f86", .35); p.path("M178,-188V0", "none", 1, stroke="#1a0b36", w=7); p.path("M166,-104V-76M190,-104V-76", "none", 1, stroke="#ffe9b0", w=6)
        for i in range(9):
            a = -342 + i * 76; c = (PINK, "#fff0fa")[i % 2]; p.path(f"M{a + 14},-330H{a + 62 + 14}L{a + 76},-226A38,30 0 0 1 {a},-226Z", p.lin(hexmix(c, "#ffffff", .1), hexmix(c, "#3a1060", .25)))
        p.path(rect(-330, -344, 660, 18, 6), "#e8d8ff"); p.neon("M-310,-352H310", CYAN, 4); p.path("M-342,-200H342", "none", .25, stroke="#05010f", w=14, blur=8)
    put(p, x, y, s, f)
def hourglass(p, x, y, s=1, c=PINK):
    """An hourglass with the sand half run down."""
    def f(p):
        p.path(circ(0, 4, 150, 12), "#05010f", .8, blur=7); p.glow(0, -190, 260, c, .55)
        d = "M-92,-356H92C92,-262 14,-226 14,-190C14,-154 92,-118 92,-24H-92C-92,-118 -14,-154 -14,-190C-14,-226 -92,-262 -92,-356Z"
        p.path(d, p.lin(("#bfe9ff", .34), ("#ffffff", .12), ("#bfe9ff", .3)))
        p.path("M-68,-290Q0,-304 68,-290C54,-250 11,-226 9,-190H-9C-11,-226 -54,-250 -68,-290Z", p.lin(hexmix(c, "#ffffff", .45), c)); p.path(rect(-3, -194, 6, 130, 3), hexmix(c, "#ffffff", .4))
        p.path("M-88,-28C-80,-62 -36,-84 0,-104C36,-84 80,-62 88,-28Z", p.lin(hexmix(c, "#ffffff", .5), c, hexmix(c, "#12052e", .3)))
        p.path(d, "none", .9, stroke="#e8f6ff", w=4); p.path("M-70,-336C-68,-276 -30,-244 -20,-214M-70,-52C-68,-92 -42,-120 -26,-140", "none", .75, stroke="#ffffff", w=7)
        for q in (-124, 112): p.path(rect(q, -362, 12, 344, 5), p.lin("#7a3f12", "#ffe0a0", "#a85a1c", a=(0, 0, 1, 0)))
        for v in (-386, -26): p.solid(rect(-146, v, 292, 30, 9), p.lin("#fff0c0", "#ffc05a", "#a85a1c"), [("#ffffff", 0, 2, .8, .8), (PINK, 5, 0, 4, .7)])
    put(p, x, y, s, f)
def parcel(p, x, y, s=1, c="#c98a5a"):
    """An open box with only a card in it: no disc."""
    def f(p):
        p.path(rect(-250, -4, 500, 16, 6), "#05010f", .8, blur=7); p.path(P([(-210, -196), (210, -196), (174, -238), (-174, -238)]), "#2a1230"); p.glow(0, -240, 300, AMBER, .5); card_(p, 10, -262, .92, -7, "#12b0a2")
        p.path(P([(-210, -196), (-300, -262), (-250, -290), (-174, -238)]), hexmix(c, "#ffffff", .12)); p.path(P([(210, -196), (300, -262), (250, -290), (174, -238)]), hexmix(c, "#12052e", .15))
        p.solid(rect(-210, -196, 420, 196, 4), p.lin(hexmix(c, "#ffffff", .28), c, hexmix(c, "#12052e", .45)), [("#ffffff", 0, 3, 1.4, .7), (PINK, 6, 0, 5, .7), (CYAN, -6, 0, 5, .6)]); p.path(rect(-34, -196, 68, 74), "#fff0d0", .4)
        p.path(circ(150, -44, 20), "none", .6, stroke="#3a1530", w=5); p.path(P([(-176, -60), (-150, -92), (-124, -60)]), "#3a1530", .6); p.path(rect(-160, -60, 20, 30), "#3a1530", .6)
    put(p, x, y, s, f)
def land_slab(p, x, y, s=1, c=CYAN, seed=0):
    """A square piece of an invented map, lying in perspective: for comparing sizes."""
    def f(p):
        q = [(0, -150), (260, 0), (0, 150), (-260, 0)]; up = lambda a, b: (260 * (a - b), -150 + 150 * (a + b))
        p.path(P([(a, b + 50) for a, b in q]), "#05010f", .7, blur=14); p.path(P([(-260, 0), (0, 150), (0, 186), (-260, 36)]), hexmix(c, "#12052e", .55)); p.path(P([(260, 0), (0, 150), (0, 186), (260, 36)]), hexmix(c, "#12052e", .72))
        p.path(P(q), p.lin("#3a1f86", "#1f1156")); k = p.clip(P(q)); p.add(f'<g clip-path="{k}">')
        w = [up(-.1, .5), up(.16, .56), up(.3, .74), up(.26, 1.1), up(-.1, 1.1)] if seed else [up(.62, -.1), up(.7, .16), up(.86, .3), up(1.1, .36), up(1.1, -.1)]
        p.path(smooth(w, True, .8), "#0f8f98"); p.path(smooth(w, True, .8), "none", 1, stroke="#7dfff0", w=4)
        for i in range(1, 8):
            for a, b in ((up(i / 8, 0), up(i / 8, 1)), (up(0, i / 8), up(1, i / 8))): p.path(P([a, b], False), "none", .38, stroke="#b79cff", w=1.8)
        for a, b in ((.35, .2), (.6, .55), (.45, .8), (.2, .3)): p.path(P([up(a, b), up(a + .1, b), up(a + .1, b + .1), up(a, b + .1)]), "#23c98a", .85)
        r = smooth([up(.05, .2), up(.3, .42), up(.52, .4), up(.7, .7), up(1, .8)], False, .9); p.path(r, "none", 1, stroke="#ff9ac0", w=7); p.add("</g>"); p.neon(P(q), c, 4)
    put(p, x, y, s, f)
def stat_jars(p, x, y, s=1):
    """Three glowing jars filled to the brim: a heart (health), a bolt (stamina) and an eye (focus)."""
    def f(p):
        for i, (cx, c, k) in enumerate(((-250, CYAN, .86), (250, AMBER, .86), (0, PINK, 1.08))):
            j = lambda v: v * k; p.path(circ(cx, 4, j(118), 11), "#05010f", .8, blur=7); p.glow(cx, j(-150), j(250), c, .6)
            b = f"M{n(cx-j(62))},{n(j(-272))}V{n(j(-236))}Q{n(cx-j(108))},{n(j(-214))} {n(cx-j(108))},{n(j(-160))}V{n(j(-34))}Q{n(cx-j(108))},0 {n(cx-j(74))},0H{n(cx+j(74))}Q{n(cx+j(108))},0 {n(cx+j(108))},{n(j(-34))}V{n(j(-160))}Q{n(cx+j(108))},{n(j(-214))} {n(cx+j(62))},{n(j(-236))}V{n(j(-272))}Z"
            p.solid(b, p.lin(hexmix(c, "#ffffff", .3), c, hexmix(c, "#12052e", .62)), [("#ffffff", 5, 5, 4, .8), (VIOLET, -9, 0, 8, .7)])
            p.path(rect(cx - j(78), j(-304), j(156), j(40), 10), p.lin("#d8ccff", "#7a5fb8", "#2a1766")); p.path(rect(cx - j(84), j(-176), j(22), j(120), 11), "#ffffff", .5)
            q = j(-116); w = "#fff"
            if i == 2: p.path(f"M{cx},{n(q+j(56))}C{n(cx-j(104))},{n(q-j(6))} {n(cx-j(58))},{n(q-j(84))} {cx},{n(q-j(28))}C{n(cx+j(58))},{n(q-j(84))} {n(cx+j(104))},{n(q-j(6))} {cx},{n(q+j(56))}Z", w)
            elif i == 0: p.path(P([(cx + j(a), q + j(v)) for a, v in ((16, -70), (-46, 12), (-6, 12), (-18, 66), (48, -18), (6, -18))]), w)
            else:
                p.path(f"M{n(cx-j(70))},{n(q)}Q{cx},{n(q-j(74))} {n(cx+j(70))},{n(q)}Q{cx},{n(q+j(74))} {n(cx-j(70))},{n(q)}Z", w); p.path(circ(cx, q, j(27)), hexmix(c, "#12052e", .75)); p.path(circ(cx - j(9), q - j(9), j(8)), w)
    put(p, x, y, s, f)
