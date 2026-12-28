"""Backdrops and objects. Every object is (p, x, y, s, ...) with y = where it stands."""
from .draw import *
from .scenes import car_front, keypad
# ---------------------------------------------------------------- backdrops
def coast(p, sun=None, hz=350, city=None, bands=0, sundown=None, spark=None, moon=False, wide=110):
    m = p.m; sky(p, hz, 80)
    if sun: disc(p, *sun, *(("#fff6fb", "#ffc0de") if moon else (sundown or ("#fff0a0", PINK))), bands, .55 if moon else .75, moon)
    clouds(p, hz * .5, hexmix(m["sky"][3], "#ffffff", .1), .5, 6, 120, 260)
    if city: skyline(p, hz + 2, *city)
    haze(p, hz, 100, None, .5); water(p, hz, spark=spark or hexmix(m["sky"][4], "#ffffff", .4), x=sun[0] if sun else 480, wide=wide, lines=80)
def land(p, sun=None, hz=350, city=None, bands=0, hills=None, sundown=None, moon=False, ground=None):
    m = p.m; sky(p, hz, 70)
    if sun: disc(p, *sun, *(("#fff6fb", "#ffc0de") if moon else (sundown or ("#fff0a0", PINK))), bands, .55 if moon else .75, moon)
    clouds(p, hz * .5, hexmix(m["sky"][3], "#ffffff", .1), .45, 6, 120, 260)
    if city: skyline(p, hz + 2, *city)
    haze(p, hz, 100, None, .5); g = ground or m["mid"]; p.path(rect(0, hz, W, H - hz), p.lin(hexmix(g, m["haze"], .35), g, m["near"]))
def room(p, x=480, y=240, a="#4a1c86", b="#22104f", c="#0b0424", lamps=0):
    p.path(rect(0, 0, W, H), p.rad(a, b, c, a=(x / W, y / H, .68)))
    for i in range(lamps): u, v = p.r.uniform(0, W), p.r.uniform(0, 260); r = p.r.uniform(10, 40); k = p.r.choice([PINK, VIOLET, CYAN, AMBER]); p.path(circ(u, v, r), k, p.r.uniform(.06, .2)); p.path(circ(u, v, r), "none", .18, stroke=k, w=1.2)
def desk(p, y=420, c=PINK, x=480): p.path(rect(0, y, W, H - y), p.lin("#3a1d74", "#12062e")); p.path(rect(0, y, W, 2.2), hexmix(c, "#ffffff", .5), .85); p.path(circ(x, y + 8, 330, 15), c, .4, blur=10)
def tiles(p, y=330, c1=PINK, c2=CYAN):
    """Shiny floor with a perspective grid."""
    p.path(rect(0, y, W, H - y), p.lin("#3a1670", "#0d0426"))
    for i in range(-16, 17): p.path(P([(480 + i * 34, y), (480 + i * 130, H)], False), "none", .28, stroke=c1, w=1.2)
    for i in range(9): v = y + (H - y) * (i / 9) ** 1.8; p.path(f"M0,{n(v)}H{W}", "none", .22, stroke=c1, w=1)
# ---------------------------------------------------------------- objects: (p, x, y, s, ...) with y = where it stands
def put(p, x, y, s, fn, rot=0, reg=(-520, -520, 1040, 1040)):
    with p.group(f"translate({x} {y}) rotate({rot}) scale({s})", reg=reg): fn(p)
def wheel(p, x, y, r, rimc="#ffe0ee", hub=PINK, glowc=None):
    p.path(circ(x, y, r), "#07010f"); p.path(circ(x, y, r * .93), "none", .5, stroke="#5a3a90", w=r * .05); p.path(circ(x, y, r * .7), p.lin("#fff", "#9a78c8", "#2a1040")); p.path(circ(x, y, r * .62), "#14082c")
    for k in range(5):
        a = k * 1.2566 - 1.57; g = lambda t, d: (x + r * t * math.cos(a + d), y + r * t * math.sin(a + d)); p.path(P([g(.12, -.7), g(.64, -.2), g(.64, .2), g(.12, .7)]), p.lin(rimc, "#a585d0")); p.path(P([g(.2, 0), g(.6, 0)], False), "none", .4, stroke="#5a3a90", w=r * .035)
    p.path(circ(x, y, r * .15), hub)
def car_side(p, x, y, s=1, col=PINK, beam=True, k=1, refl=True):
    """Low coupe, nose to the right (k=-1 turns it round)."""
    def body(p):
        with p.group(f"translate({x} {y}) scale({s*k} {s})", reg=(-420, -260, 1100, 420)):
            p.path(circ(0, 2, 268, 11), "#05010f", .8, blur=6)
            d = "M-254,-34C-262,-58 -258,-82 -246,-92C-214,-98 -176,-100 -148,-103C-108,-128 -74,-147 -18,-149C34,-151 66,-138 104,-107C162,-103 214,-94 244,-76C258,-66 260,-46 254,-30L216,-24A47,47 0 0 0 122,-24L-118,-24A47,47 0 0 0 -212,-24L-248,-26Z"
            p.solid(d, p.lin(hexmix(col, "#ffffff", .3), col, hexmix(col, "#12052e", .45), hexmix(col, "#07010f", .82)), [("#fff0d8", 0, 5, 2.4, .85), ("#ffffff", 0, 1.8, .4, .9), (CYAN, 7, 0, 5, .5)])
            p.path("M-250,-62C-150,-76 90,-78 256,-56", "none", .5, stroke="#ffffff", w=2); p.path("M-250,-59C-150,-73 90,-75 256,-53L252,-40C120,-54 -140,-54 -250,-44Z", "#12052e", .22)
            w = "M-134,-105C-98,-126 -64,-139 -20,-140L-20,-104Z"; v = "M-12,-140C30,-141 58,-130 90,-106L-12,-104Z"
            for q in (w, v): p.path(q, p.lin("#2a1766", "#120632")); 
            p.path("M20,-139L-2,-104H16L42,-134Z", CYAN, .4); p.path("M-60,-134L-88,-105H-74L-46,-138Z", CYAN, .28)
            p.path("M-16,-104C-22,-80 -22,-54 -16,-34M96,-104C102,-88 104,-70 98,-50", "none", .5, stroke="#12052e", w=2); p.path("M-40,-86H-20", "none", .9, stroke="#ffd0ea", w=3.4)
            p.path("M-210,-26H-120M124,-26", "none", 0); p.path("M-116,-22H120L124,-14H-120Z", "#0a0220"); p.path("M-114,-14H118", "none", .9, stroke=CYAN, w=2); p.path(circ(0, 0, 130, 7), CYAN, .5, blur=6)
            p.path("M226,-84L250,-72L252,-60L222,-68Z", "#fffbe0"); p.path("M-254,-84L-226,-88V-74L-256,-70Z", "#ff3050"); p.glow(-248, -78, 60, "#ff2040", 1); p.path("M-262,-104L-206,-112L-206,-106L-258,-98Z", hexmix(col, "#12052e", .5)); p.path("M-232,-104V-94", "none", 1, stroke="#12052e", w=4)
            for wx in (-165, 169): p.path(circ(wx, -36, 45), "#05010f"); wheel(p, wx, -37, 38)
            if beam: p.glow(246, -72, 90, "#fff2c8", 1); p.path("M250,-74L560,-150V10L250,-62Z", p.lin(("#fff4d0", .62), ("#fff4d0", 0), a=(0, 0, 1, 0)), blur=6, mode="screen")
    m = p.cut(body)
    if refl: p.mirror(m, y + 2, .5, (4, 5), 110, .8)
    p.add(m)
def lighthouse(p, x, y, h, beam=(-1, .2), col="#ff3d7a"):
    w = h * .13; d = P([(x - w, y), (x - w * .55, y - h * .78), (x + w * .55, y - h * .78), (x + w, y)]); L = (x, y - h * .855)
    for s, o in ((beam[0], .7), (-beam[0], .3)): p.path(P([L, (L[0] + s * 900, L[1] + beam[1] * 500 - 100), (L[0] + s * 900, L[1] + beam[1] * 500 + 60)]), p.lin(("#fff8d8", o), ("#fff8d8", 0), a=(0, 0, 1, 0) if s > 0 else (1, 0, 0, 0)), blur=5, mode="screen")
    p.solid(d, p.lin("#6a4aa0", "#f6e6ff", "#9a7ac0", "#2a1550", a=(0, 0, 1, 0))); c = p.clip(d); p.add(f'<g clip-path="{c}">')
    for i in range(3): p.path(rect(x - w, y - h * (.72 - i * .25), 2 * w, h * .12), p.lin(hexmix(col, "#12052e", .5), col, hexmix(col, "#12052e", .3), hexmix(col, "#12052e", .75), a=(0, 0, 1, 0)))
    p.add("</g>"); g = h / 300
    p.path(rect(x - w * .8, y - h * .8, w * 1.6, 7 * g, 2), "#1a0a3c"); p.path(rect(x - w * .42, y - h * .9, w * .84, h * .1), p.lin("#fffbe0", "#ffd88a")); p.path(P([(x - w * .5, y - h * .9), (x, y - h), (x + w * .5, y - h * .9)]), hexmix(col, "#12052e", .3)); p.path(f"M{x-w*.14},{y-h*.9}V{y-h*.8}M{x+w*.14},{y-h*.9}V{y-h*.8}", "none", 1, stroke="#1a0a3c", w=2 * g); p.path(f"M{x-w*.8},{y-h*.83}H{x+w*.8}", "none", 1, stroke="#1a0a3c", w=2 * g)
    for q in (.18, .43, .64): p.path(rect(x - 4 * g, y - h * q, 8 * g, 13 * g, 4 * g), "#1a0a3c")
    p.glow(*L, h * .42, "#fff2c0", 1); p.glow(*L, h * .12, "#ffffff", 1)
def rocks(p, x, y, w, h, col=None, rimc=None):
    col = col or p.m["near"]; pts = [(x - w, y)] + [(x - w + 2 * w * i / 9, y - h * math.sin(math.pi * i / 9) ** .7 * p.r.uniform(.6, 1.05)) for i in range(1, 9)] + [(x + w, y), (x + w * 1.3, y + 190), (x - w * 1.75, y + 190), (x - w * 1.3, y + 26)]; d = P(pts); p.path(d, col); p.rim(d, rimc or p.m["haze"], 1, 2.4, .7)
def ghost_ship(p, x, y, s):
    def f(p):
        g = "#9ff3ff"; p.glow(0, -120, 330, "#58dfff", .6)
        for mx, h in [(-104, 230), (0, 290), (100, 214)]: p.path(P([(mx - 4, -40), (mx - 2.4, -h), (mx + 2.4, -h), (mx + 4, -40)]), "#0a1a3c")
        def sail(cx, top, w, h, tear):
            pts = [(cx - w * .43, top), (cx + w * .43, top), (cx + w * .5 + 8, top + h * .5), (cx + w * .5, top + h)]; r = random.Random(tear); bot = []
            for i in range(9): bot.append((cx + w * .5 - w * i / 8, top + h - (r.uniform(4, 26) if i % 2 else r.uniform(-8, 6))))
            d = "M" + "L".join(f"{n(float(a))},{n(float(b))}" for a, b in pts[:2]) + f"Q{n(cx+w*.5+14)},{n(top+h*.5)} {n(cx+w*.5)},{n(top+h)}" + "".join(f"L{n(a)},{n(b)}" for a, b in bot) + f"Q{n(cx-w*.5+14)},{n(top+h*.5)} {n(cx-w*.43)},{n(top)}Z"
            for hx, hy, hr in [(r.uniform(-.25, .25), r.uniform(.3, .7), r.uniform(3, 8)) for _ in range(3)]: d += P([(cx + hx * w - hr, top + hy * h), (cx + hx * w + 2, top + hy * h - hr * 1.7), (cx + hx * w + hr, top + hy * h + 2), (cx + hx * w - 1, top + hy * h + hr * 1.5)])
            p.path(d, p.lin(("#e2fcff", .95), ("#8fe6ff", .72), ("#3a8ad0", .5)), rule="evenodd"); p.path(f"M{cx-w*.48},{top}H{cx+w*.48}", "none", 1, stroke="#0a1a3c", w=4)
            for q in (-.25, 0, .25): p.path(f"M{n(cx+q*w)},{top+3}Q{n(cx+q*w+12)},{n(top+h*.5)} {n(cx+q*w)},{n(top+h-14)}", "none", .28, stroke="#1a4a8c", w=2)
        sail(-104, -214, 84, 62, 1); sail(-104, -142, 98, 80, 2); sail(0, -272, 92, 68, 3); sail(0, -194, 116, 58, 4); sail(0, -128, 124, 74, 5); sail(100, -200, 80, 60, 6); sail(100, -132, 92, 74, 7)
        p.path(P([(150, -56), (238, -96), (240, -92), (156, -46)]), "#0a1a3c"); p.path("M100,-206L236,-94M0,-284L-104,-226M0,-284L100,-210M-104,-226L-170,-70", "none", .8, stroke="#8fe6ff", w=1); p.path(P([(148, -62), (110, -194), (222, -92)]), ("#bdf3ff"), .34)
        hull = "M-176,-84L-150,-84L-146,-62C-60,-46 60,-46 150,-66L176,-68C162,-34 142,-6 118,8H-124C-152,-12 -172,-44 -176,-84Z"; p.solid(hull, p.lin("#24467e", "#0c1a44", "#060a24"), [(g, 0, 3, 2, .9), (g, 0, -4, 5, .4)])
        for i in range(3): p.path(f"M{-164+i*7},{-52+i*17}C-60,{-34+i*15} 60,{-34+i*15} {154-i*10},{-48+i*17}", "none", .45, stroke="#8fe6ff", w=1.4)
        for i in range(7): a = -118 + i * 36; p.path(rect(a, -31 + abs(i - 3) * -1.4, 11, 10, 2), "#c9fbff"); p.glow(a + 5, -26, 20, "#5fe6ff", .9)
        p.path(rect(-172, -76, 9, 10), "#ffe6a0"); p.glow(-167, -71, 28, "#ffd070", 1)
    put(p, x, y, s, f)
def fog(p, y, col="#a9e8ff", k=9, op=.22):
    for _ in range(k): p.path(circ(p.r.uniform(-40, 1000), y + p.r.uniform(-26, 30), p.r.uniform(120, 300), p.r.uniform(7, 17)), col, op * p.r.uniform(.5, 1), blur=(24, 6))
def ufo(p, x, y, s, beam=300, item=None, col=CYAN):
    p.path(P([(x - 60 * s, y + 14 * s), (x + 60 * s, y + 14 * s), (x + 150 * s, y + beam), (x - 150 * s, y + beam)]), p.lin((col, .7), (col, .1)), blur=3, mode="screen"); p.path(P([(x - 34 * s, y + 14 * s), (x + 34 * s, y + 14 * s), (x + 84 * s, y + beam), (x - 84 * s, y + beam)]), p.lin(("#eafffb", .5), ("#eafffb", .05)), blur=5, mode="screen")
    p.path(circ(x, y + beam, 160 * s, 17 * s), "#d8fff8", .55, blur=(12, 4))
    if item: item(p)
    def f(p):
        p.solid("M-66,-14C-64,-66 64,-66 66,-14Z", p.lin(("#e8fffb", .95), (col, .8), ("#0d5a70", .9)), [("#ffffff", 5, 5, 3, .9)]); p.path(circ(-26, -38, 15, 9), "#fff", .7, blur=3)
        d = "M-172,2C-120,-26 -70,-30 0,-30C70,-30 120,-26 172,2C120,30 60,36 0,36C-60,36 -120,30 -172,2Z"; p.solid(d, p.lin("#d9c8ff", "#6a48b8", "#24104f"), [("#ffffff", 0, 3, 1.4, .9), (col, 0, -7, 5, .95)])
        p.path("M-172,2C-110,16 110,16 172,2", "none", .7, stroke="#ffffff", w=1.6); p.path(circ(0, 25, 58, 9), "#eafffb"); p.glow(0, 27, 110, col, 1)
        for i in range(9): a = -138 + i * 34.5; b = 9 + 5 * math.cos((i - 4) * .38); c = (PINK, AMBER)[i % 2]; p.path(circ(a, b, 6, 4.6), hexmix(c, "#ffffff", .4)); p.glow(a, b, 24, c, 1)
    put(p, x, y, s, f, -6)
def egg(p, x, y, s, a=PINK, b=CYAN, c=AMBER, rot=0, seed=1):
    def f(p):
        d = "M0,-146C52,-146 88,-70 88,-12C88,42 50,78 0,78C-50,78 -88,42 -88,-12C-88,-70 -52,-146 0,-146Z"; p.path(circ(4, 76, 84, 13), "#05010f", .7, blur=8); p.path(d, p.lin(hexmix(a, "#ffffff", .25), a)); cl = p.clip(d); p.add(f'<g clip-path="{cl}">')
        z = lambda y0, amp, k, off=0: "M-100," + n(float(y0)) + "".join(f"L{n(-100+200*i/k)},{n(float(y0 + (amp if i % 2 else 0) + off))}" for i in range(k + 1))
        p.path(rect(-100, -160, 200, 62), b); p.path(rect(-100, -98, 200, 9), "#fff"); p.path(rect(-100, 28, 200, 60), c); p.path(rect(-100, 21, 200, 9), "#fff"); p.path(z(-66, 22, 10), "none", 1, stroke="#fff", w=8); p.path(z(-44, 22, 10), "none", 1, stroke=c, w=8); p.path(z(-10, -18, 10), "none", 1, stroke=b, w=7)
        for i in range(7): p.path(circ(-78 + i * 26, 52, 7), "#fff"); p.path(circ(-65 + i * 26, -118, 6), "#fff")
        p.path("M-900,-900H1900V1500H-900Z" + d, "#12052e", .85, rule="evenodd", blur=26, tr="translate(-20 -22)"); p.path("M-900,-900H1900V1500H-900Z" + d, CYAN, .7, rule="evenodd", blur=6, tr="translate(-6 0)"); p.path("M-900,-900H1900V1500H-900Z" + d, "#ffffff", .8, rule="evenodd", blur=3, tr="translate(4 4)"); p.add("</g>"); p.path(circ(-34, -84, 13, 26), "#fff", .55, blur=7, tr="rotate(18 -34 -84)")
    put(p, x, y, s, f, rot, (-200, -260, 400, 440))
def nest(p, x, y, w, front):
    r = random.Random(3 if front else 5)
    for i in range(80 if front else 40):
        a = r.uniform(-1, 1); u = x + a * w; v = y + (1 - a * a) * w * (.24 if front else -.1) + r.uniform(-12, 16); q = r.uniform(40, 120) * r.choice([-1, 1]); c = hexmix("#2a0f3c", "#c97a6a", r.uniform(0, .75) * (1 if front else .4)); p.path(f"M{n(u-q)},{n(v+r.uniform(-16,10))}Q{n(u)},{n(v+r.uniform(4,24))} {n(u+q)},{n(v+r.uniform(-18,8))}", "none", 1, stroke=c, w=r.uniform(3, 7))
def safe(p, x, y, s):
    def f(p):
        p.path(rect(-190, -178, 380, 380, 20), "#05010f", .8, blur=16, tr="translate(6 14)"); d = rect(-190, -190, 380, 380, 20); p.solid(d, p.lin("#5a4490", "#2a1858", "#150a38", a=(0, 0, 1, 1)), [(PINK, 7, 4, 5, .95), (CYAN, -7, 4, 5, .85), ("#ffffff", 0, 2.4, .6, .8)])
        p.path(rect(-160, -160, 320, 320, 10), "#0a0322"); p.solid(rect(-154, -154, 308, 308, 8), p.lin("#6a52a8", "#33206c", "#1a0c44", a=(0, 0, 1, 1)), [("#ffffff", 1.4, 1.8, .5, .7), (CYAN, -5, 0, 5, .5)])
        for a in (-136, 136):
            for b in (-136, 136): p.path(circ(a, b, 7), p.lin("#fff", "#5a4490")); p.path(circ(a, b, 7), "none", .7, stroke="#12062c", w=1.4)
        for b in (-96, 96): p.path(rect(-200, b - 26, 22, 52, 5), p.lin("#c9b8f0", "#4a3480", a=(0, 0, 1, 0)))
        cx, cy = 14, -10; p.path(circ(cx + 5, cy + 9, 118), "#000", .6, blur=9); p.path(circ(cx, cy, 116), p.lin("#efe6ff", "#8a70c4", "#33206c", a=(0, 0, 1, 1))); p.path(circ(cx, cy, 108), "#0b0428"); p.path(circ(cx, cy, 108), p.rad("#2a1560", "#0b0428"))
        for i in range(100): a = i * .062832 - 1.5708; big = i % 10 == 0; r0 = 84 if big else (92 if i % 5 == 0 else 96); p.path(P([(cx + r0 * math.cos(a), cy + r0 * math.sin(a)), (cx + 103 * math.cos(a), cy + 103 * math.sin(a))], False), "none", 1 if big else .7, stroke="#fff" if big else "#b9a4f0", w=2.8 if big else 1.2)
        for i in range(10): a = i * .62832 - 1.5708; p.add(f'<text x="{n(cx+71*math.cos(a))}" y="{n(cy+71*math.sin(a)+6)}" text-anchor="middle" font-family="Anton" font-size="16" fill="{"#ff8ac4" if i == 3 else "#e9deff"}">{i*10}</text>')
        with p.group(f"rotate(-22 {cx} {cy})"):
            k = "M" + "L".join(f"{n(cx + (50 if i % 2 else 45) * math.cos(i * .19635))},{n(cy + (50 if i % 2 else 45) * math.sin(i * .19635))}" for i in range(32)) + "Z"; p.solid(k, p.lin("#ffffff", "#a88be0", "#3a2478", a=(0, 0, 1, 1)), [(PINK, -4, -4, 4, .8)]); p.path(circ(cx, cy, 33), p.lin("#6a4bb8", "#e6d8ff", a=(0, 0, 1, 1))); p.path(P([(cx - 4, cy - 46), (cx + 4, cy - 46), (cx + 2, cy - 8), (cx - 2, cy - 8)]), PINK)
        p.path(P([(cx - 9, cy - 134), (cx + 9, cy - 134), (cx, cy - 116)]), PINK); p.glow(cx, cy - 126, 46, PINK, 1)
        p.solid(rect(-124, 118, 96, 17, 8), p.lin("#ffffff", "#8a70c4", "#33206c"), [])
    put(p, x, y, s, f, 0, (-260, -260, 520, 520))
def shoe(p, x, y, s, c1=PINK, c2=CYAN, rot=0):
    """High-top, our own design: a sun tab on the ankle, a wave along the side."""
    def f(p):
        p.path(circ(6, 5, 216, 12), "#05010f", .7, blur=9)
        tg = smooth([(-92, -226), (-78, -262), (-50, -268), (-26, -250), (-20, -206), (-6, -170), (-50, -150)], True, .9); p.solid(tg, p.lin(hexmix(c2, "#ffffff", .3), hexmix(c2, "#12052e", .3)), [("#ffffff", -2, 4, 2, .8)])
        up = "M-188,-28C-200,-90 -204,-150 -198,-206C-196,-232 -178,-240 -156,-234C-130,-226 -106,-226 -84,-234C-68,-238 -58,-228 -54,-212C-46,-176 -22,-146 16,-128C52,-112 88,-112 124,-106C170,-98 206,-82 212,-28Z"; p.solid(up, p.lin("#ffffff", "#efe2ff", "#a88ad6"), [("#ffffff", 0, 4, 2, .9), (c2, 9, 0, 8, .5), ("#3a1f78", 0, -8, 10, .45)]); cl = p.clip(up); p.add(f'<g clip-path="{cl}">')
        p.path("M118,-120C108,-84 112,-56 122,-30H230V-120Z", p.lin("#ffffff", "#d9c8f6")); p.path("M118,-120C108,-84 112,-56 122,-30", "none", .5, stroke="#3a1f78", w=2.4)
        p.path("M-214,-104C-176,-112 -150,-92 -140,-30H-214Z", p.lin(c1, hexmix(c1, "#12052e", .45))); p.path("M-214,-250H-60L-72,-206C-110,-196 -160,-196 -214,-210Z", p.lin(c1, hexmix(c1, "#12052e", .25)))
        p.path("M-150,-62C-112,-104 -76,-112 -44,-84C-16,-60 14,-58 44,-84C68,-104 96,-104 116,-88V-62C92,-76 70,-72 50,-54C16,-26 -20,-32 -48,-56C-74,-78 -104,-70 -132,-34Z", c2)
        p.path("M-150,-52C-112,-90 -76,-98 -46,-70", "none", .7, stroke="#fff", w=2.4); p.add("</g>")
        p.path(P([(-172, -128), (-100, -128), (-118, -176), (-154, -176)]), p.lin("#fff0a0", "#ff8a5a", PINK)); p.path("M-172,-128H-100M-166,-142H-106M-160,-156H-112", "none", .8, stroke="#2a1460", w=3)      # a sun tab, not a round ankle badge
        p.path("M-58,-200C-40,-158 -10,-130 30,-114", "none", .9, stroke="#3a1f78", w=3)
        for i in range(6): a, b = -84 + i * 20, -204 + i * 15.6; p.path(circ(a - 7, b + 9, 4), "#3a1f78"); p.path(f"M{a-7},{b+9}L{a+31},{b-7}", "none", 1, stroke="#3a1f78", w=10); p.path(f"M{a-7},{b+7}L{a+31},{b-9}", "none", 1, stroke="#ffffff", w=6.6)
        sole = "M-200,-44C-206,-20 -204,2 -186,3H196C224,3 234,-14 226,-44C190,-34 -160,-34 -200,-44Z"; p.solid(sole, p.lin("#ffffff", "#d9c8f6", "#7a5ab8"), [("#ffffff", 0, 2.4, 1, .9)]); p.path("M-203,-22C-60,-14 90,-14 229,-22", "none", 1, stroke=c1, w=5)
        for i in range(26): p.path(f"M{-190+i*15.6},-8v8", "none", .4, stroke="#3a1f78", w=2.4)
    put(p, x, y, s, f, rot, (-300, -320, 600, 400))
def ring(p, x, y, s, gem=CYAN):
    def f(p):
        p.path(circ(0, 2, 120, 13), "#05010f", .7, blur=9); p.path(circ(0, -92, 88), "none", 1, stroke=p.lin("#fff2c4", "#ffb54a", "#8a4a1a", "#ffd98a"), w=21); p.path(circ(0, -92, 96), "none", .8, stroke="#fff", w=2); p.path(circ(0, -92, 79), "none", .7, stroke="#6a2f14", w=2.4)
        for i in range(-3, 4):
            if i: a = -1.5708 + i * .19 + (.2 if i > 0 else -.2); u, v = 88 * math.cos(a), -92 + 88 * math.sin(a); p.path(circ(u, v, 6.6), "#fff"); p.glow(u, v, 18, "#ffd0f0", .7)
        Y = -186; A, B, C, D = (-80, Y - 44), (-46, Y - 76), (46, Y - 76), (80, Y - 44); base = (0, Y + 46); g = lambda f: hexmix(gem, "#ffffff", f) if f >= 0 else hexmix(gem, "#0a0a3c", -f)
        for pts, q in [((A, B, (-28, Y - 44)), .5), ((B, C, (28, Y - 44), (-28, Y - 44)), .85), ((C, D, (28, Y - 44)), .25), ((B, (-28, Y - 44), (0, Y - 76)), .95), ((A, (-28, Y - 44), base), -.1), (((-28, Y - 44), (28, Y - 44), base), .45), ((D, (28, Y - 44), base), -.45), ((A, (-52, Y - 44), base), .25), ((D, (54, Y - 44), base), -.65)]: p.path(P(pts), g(q))
        p.path(P([A, B, C, D, base]), "none", .8, stroke="#fff", w=1.6); 
        for a in (-1, 1): p.path(f"M{a*18},{Y+58}L{a*44},{Y+8}", "none", 1, stroke="#ffd98a", w=7)
        p.path(rect(-22, Y + 46, 44, 13, 5), p.lin("#fff2c4", "#a8662a")); p.glow(-30, Y - 58, 90, "#ffffff", .9)
        for u, v, r in [(-30, Y - 60, 60), (62, Y - 40, 28)]: p.path(P([(u, v - r), (u + 3, v - 3), (u + r, v), (u + 3, v + 3), (u, v + r), (u - 3, v + 3), (u - r, v), (u - 3, v - 3)]), "#fff")
    put(p, x, y, s, f, 0, (-260, -340, 520, 400))
def dumbbell(p, x, y, s, rot=-14):
    def f(p):
        p.path(rect(-250, -13, 500, 26, 9), p.lin("#ffffff", "#a88be0", "#33206c")); 
        for i in range(30): p.path(f"M{-68+i*4.7},-12l5,24", "none", .4, stroke="#2a1560", w=1.4)
        for k in (-1, 1):
            for i, (a, h, w, c) in enumerate([(84, 128, 40, PINK), (128, 108, 32, "#5a34c0"), (164, 80, 26, CYAN)]):
                d = rect(k * (a + w / 2) - w / 2, -h, w, 2 * h, 13); p.solid(d, p.lin(hexmix(c, "#ffffff", .35), c, hexmix(c, "#0a0322", .5), hexmix(c, "#0a0322", .85)), [("#ffffff", 0, 4, 2, .7), (hexmix(c, "#ffffff", .7), 3 * k, 0, 1.4, .7)]); p.path(rect(k * (a + w / 2) - w * .16, -h + 16, w * .32, 2 * h - 32, 4), "#0a0322", .25)
            p.path(rect(k * 200 - 9, -20, 18, 40, 5), p.lin("#fff2c4", "#ffb54a", "#7a3f1a"))
    put(p, x, y, s, f, rot, (-320, -200, 640, 400))
def golf(p, x, y, s=1):
    p.path(smooth([(x - 420 * s, y + 60), (x - 180 * s, y - 14), (x + 40 * s, y - 34), (x + 260 * s, y - 8), (x + 500 * s, y + 60), (x + 500 * s, y + 260), (x - 420 * s, y + 260)], True, .9), p.lin("#3df0b0", "#0f8a7a", "#0a2f4a")); c = "#caffea"; p.path(smooth([(x - 420 * s, y + 60), (x - 180 * s, y - 14), (x + 40 * s, y - 34), (x + 260 * s, y - 8), (x + 500 * s, y + 60)], False, .9), "none", .8, stroke=c, w=2)
    p.path(circ(x, y + 4, 34 * s, 9 * s), "#04121f"); p.path(circ(x, y + 6.4, 34 * s, 9 * s), "none", .7, stroke=c, w=1.8); p.path(f"M{x},{y+6}V{y-246*s}", "none", 1, stroke="#ffffff", w=5); fl = f"M{x+2},{y-246*s}C{x+50*s},{y-272*s} {x+90*s},{y-214*s} {x+152*s},{y-236*s}C{x+134*s},{y-206*s} {x+138*s},{y-190*s} {x+148*s},{y-164*s}C{x+88*s},{y-144*s} {x+50*s},{y-200*s} {x+2},{y-168*s}Z"; p.solid(fl, p.lin("#ff7ab8", PINK, "#8a0c4c", a=(0, 0, 1, .4)), [("#ffffff", 0, 2.4, .8, .8)])
def ball(p, x, y, r):
    p.path(circ(x + 6, y + r * .96, r * 1.1, r * .2), "#04121f", .7, blur=6); d = circ(x, y, r); p.solid(d, p.lin("#ffffff", "#e6d8ff", "#8a6cc0"), [("#fff", 2, 5, 3, .9), (PINK, 9, -3, 8, .7), (CYAN, -9, -3, 8, .7)]); c = p.clip(d); p.add(f'<g clip-path="{c}">')
    for i in range(-5, 6):
        for j in range(-5, 6): a, b = (i + (j % 2) * .5) / 5.2, j / 5.2; q = math.hypot(a, b); (p.path(circ(x + a * r * (1.06 - .12 * q), y + b * r * (1.06 - .12 * q), r * .07 * (1 - .5 * q * q)), "#5a3a98", .34) if q < 1 else None)
    p.add("</g>")
def cassette(p, x, y, s, rot=-8, c=PINK):
    def f(p):
        p.path(rect(-210, -128, 420, 262, 18), "#05010f", .7, blur=14, tr="translate(6 16)"); p.solid(rect(-210, -132, 420, 264, 18), p.lin("#4a2f94", "#24125a", "#12062e"), [(PINK, 5, 4, 3, .95), (CYAN, -5, 4, 3, .9), ("#ffffff", 0, 2, .5, .7)]); q = rect(-180, -108, 360, 170, 10); p.path(q, "#fff0fa"); cl = p.clip(q); p.add(f'<g clip-path="{cl}">')
        p.path(rect(-180, -70, 360, 140), p.lin("#3a126a", "#a51f8a", "#ff5a7e", "#ffb45e")); p.path(circ(0, 24, 68), p.lin("#fff0a0", "#ff5a8a"))
        for i in range(5): p.path(rect(-80, 4 + i * 11, 160, 2 + i * 1.3), "#d13a86")
        for k in range(-4, 5): p.path(f"M{k*18},42L{k*70},70", "none", .8, stroke=CYAN, w=1.6)
        p.path(rect(-180, 40, 360, 30), p.lin("#3a126a", "#1a0640")); 
        for k in range(-9, 10): p.path(f"M{k*14},40L{k*36},72", "none", .8, stroke=CYAN, w=1.4)
        p.add("</g>")
        for i in (0, 1): p.path(rect(-160, -98 + i * 12, 200 - i * 60, 5, 2), "#8a6cc0", .7)
        p.path(rect(-104, -36, 208, 66, 33), "#0a0322"); p.path(rect(-104, -36, 208, 66, 33), "none", .8, stroke="#fff", w=2)
        for a, r in ((-68, 0), (68, 20)):
            p.path(circ(a, -3, 25), "#fff"); p.path(circ(a, -3, 18), "#1a0a3c")
            for i in range(6): t = i * 1.047 + r; p.path(P([(a + 18 * math.cos(t - .16), -3 + 18 * math.sin(t - .16)), (a + 11 * math.cos(t), -3 + 11 * math.sin(t)), (a + 18 * math.cos(t + .16), -3 + 18 * math.sin(t + .16))]), "#fff")
        p.path(rect(-34, -22, 68, 38, 4), "#2a1460"); p.path(circ(-40, -3, 30), "#4a2a1a", .9) if 0 else None
        p.path(P([(-120, 132), (-104, 80), (104, 80), (120, 132)]), "#1a0a40"); p.path(P([(-120, 132), (-104, 80), (104, 80), (120, 132)], False), "none", .6, stroke="#b79cff", w=1.8)
        for a in (-70, 70, -30, 30): p.path(circ(a, 110, 7), "#05010f"); p.path(circ(a, 111, 7), "none", .5, stroke="#b79cff", w=1.2)
        for a in (-194, 194):
            for b in (-116, 116): p.path(circ(a, b, 5), "#b79cff"); p.path(f"M{a-3},{b}h6", "none", 1, stroke="#1a0a3c", w=1.4)
    put(p, x, y, s, f, rot, (-280, -200, 560, 420))
def waves(p, y, amp, cols, seed=2, x0=0, x1=W, gap=9):
    r = random.Random(seed)
    for i in range(int((x1 - x0) / gap)): x = x0 + i * gap + 4; t = (x - x0) / (x1 - x0); h = amp * (.16 + abs(math.sin(t * 9.4) * math.sin(t * 23 + 1)) * r.uniform(.6, 1)) + 3; c = hexmix(cols[0], cols[1], t); p.path(f"M{n(x)},{n(y-h)}V{n(y+h)}", "none", .85, stroke=c, w=gap * .5)
    p.path(rect(x0, y - amp * .5, x1 - x0, amp), p.lin((cols[0], .3), (cols[1], .3), a=(0, 0, 1, 0)), blur=30, mode="screen")
def trophy(p, x, y, s, c="#ffc55a"):
    def f(p):
        met = p.lin(hexmix(c, "#5a1f14", .75), c, "#fffbe6", c, hexmix(c, "#5a1f3a", .6), hexmix(c, "#ff8a6a", .3), a=(0, 0, 1, 0)); p.path(circ(0, 2, 130, 13), "#05010f", .7, blur=9)
        for k in (-1, 1): h = f"M{k*82},-268C{k*158},-274 {k*156},-176 {k*66},-152"; p.path(h, "none", 1, stroke=hexmix(c, "#5a1f3a", .35), w=19); p.path(h, "none", 1, stroke=c, w=12); p.path(h, "none", .8, stroke="#fffbe6", w=3, tr=f"translate({-k*2} -3)")
        p.solid("M-94,-300C-92,-196 -58,-140 -16,-126L-16,-86H16L16,-126C58,-140 92,-196 94,-300Z", met, [("#ffffff", 0, 3, 1, .7), (PINK, 7, 0, 8, .7), (CYAN, -7, 0, 8, .6)]); p.path(circ(0, -300, 94, 14), hexmix(c, "#3a0f2a", .5)); p.path(circ(0, -300, 94, 14), "none", 1, stroke="#fff3cc", w=4)
        p.path(rect(-34, -90, 68, 13, 6), met); p.path("M-22,-78C-20,-58 -42,-50 -56,-44H56C42,-50 20,-58 22,-78Z", met); p.solid(rect(-74, -46, 148, 46, 6), p.lin("#4a2a90", "#1a0a40"), [("#ffffff", 0, 2, .8, .6), (PINK, 4, 0, 2, .8), (CYAN, -4, 0, 2, .8)]); st = "M" + "L".join(f"{n((36 if i % 2 == 0 else 15) * math.sin(i * .62832))},{n(-232 - (36 if i % 2 == 0 else 15) * math.cos(i * .62832))}" for i in range(10)) + "Z"; p.path(st, hexmix(c, "#5a1f14", .55), .8, tr="translate(0 3)"); p.path(st, "#fff8dc")
    put(p, x, y, s, f, 0, (-240, -380, 480, 420))
def clock(p, x, y, r, hh=10, mm=9, c=PINK):
    p.path(circ(x, y, r * 1.08), "#0a0322"); p.neon(circ(x, y, r * 1.02), c, r * .04); p.solid(circ(x, y, r * .95), p.rad("#3a1c7c", "#1a0c44", "#0d0528"), [("#ffffff", 0, 3, 2, .5)])
    for i in range(60): a = i * .10472; big = i % 5 == 0; r0 = r * (.74 if i % 15 == 0 else .8 if big else .87); p.path(P([(x + r0 * math.sin(a), y - r0 * math.cos(a)), (x + r * .9 * math.sin(a), y - r * .9 * math.cos(a))], False), "none", 1 if big else .5, stroke="#fff" if big else "#b79cff", w=r * (.034 if big else .012))
    for a, l, w, k in [((hh % 12 + mm / 60) * .5236, .5, .055, "#ffffff"), (mm * .10472, .74, .036, "#ffffff"), (.6, .8, .012, CYAN)]: q = P([(x - l * .14 * r * math.sin(a), y + l * .14 * r * math.cos(a)), (x + l * r * math.sin(a), y - l * r * math.cos(a))], False); p.path(q, "none", .5, stroke="#05010f", w=r * w, blur=4, tr="translate(3 6)"); p.path(q, "none", 1, stroke=k, w=r * w)
    p.path(circ(x, y, r * .05), c)
def pin(p, x, y, s, c=PINK, hole="#fff"):
    def f(p):
        p.path(circ(0, 0, 26, 7), "#05010f", .7, blur=4); d = "M0,0C-10,-34 -48,-58 -48,-98C-48,-126 -26,-146 0,-146C26,-146 48,-126 48,-98C48,-58 10,-34 0,0Z"; p.solid(d, p.lin(hexmix(c, "#ffffff", .3), c, hexmix(c, "#12052e", .5)), [("#ffffff", 3, 4, 2, .85), (hexmix(c, "#12052e", .6), -7, -2, 7, .7)]); p.path(circ(0, -98, 20), hexmix(c, "#12052e", .6)); p.path(circ(0, -97, 17), hole)
    p.glow(x, y - 90 * s, 130 * s, c, .5); put(p, x, y, s, f, 0, (-120, -200, 240, 240))
def city_map(p):
    """Our own made-up street map lying in perspective (not the game's map)."""
    m = lambda u, v: (480 + (u - .5) * mix(760, 1500, v), 168 + (v ** 1.25) * 350); q = lambda pts, close=True: P([m(*a) for a in pts], close); p.path(q([(0, 0), (1, 0), (1, 1), (0, 1)]), p.lin("#3a1c86", "#241054"))
    sea = [m(*a) for a in [(0, 0), (.3, 0), (.27, .16), (.34, .3), (.28, .46), (.2, .62), (.24, .8), (.14, 1), (0, 1)]]; p.path(smooth(sea, True, .8), p.lin("#0c5a78", "#0a8f96")); p.path(smooth(sea[1:-1], False, .8), "none", .9, stroke=CYAN, w=3); lake = [m(*a) for a in [(.62, .5), (.7, .44), (.78, .5), (.76, .62), (.66, .64)]]; p.path(smooth(lake, True, 1), "#0b7c8c"); p.path(smooth(lake, True, 1), "none", .8, stroke=CYAN, w=2)
    for i in range(12): u = .36 + i * .055; p.path(q([(u, 0), (u + .012, .42)], False), "none", .55, stroke="#a98aff", w=1.6)
    for i in range(7): v = .05 + i * .06; p.path(q([(.33, v), (1, v + .01)], False), "none", .55, stroke="#a98aff", w=1.4 + i * .2)
    for i in range(6): v = .7 + i * .06; p.path(q([(.26, v), (.98, v - .03)], False), "none", .5, stroke="#a98aff", w=2.4)
    for i in range(9): u = .3 + i * .08; p.path(q([(u, .68), (u - .02, 1)], False), "none", .5, stroke="#a98aff", w=2.4)
    for a, b in [((.4, .08), (.44, .14)), ((.62, .1), (.72, .2)), ((.84, .26), (.93, .36)), ((.45, .78), (.52, .9)), ((.8, .76), (.92, .88))]: p.path(q([a, (b[0], a[1]), b, (a[0], b[1])]), "#1f9a7c", .75)
    hw = [m(*a) for a in [(.33, 0), (.4, .2), (.52, .34), (.56, .5), (.48, .66), (.5, .84), (.62, 1)]]; p.path(smooth(hw, False, .9), "none", 1, stroke="#ff7ab0", w=9); p.path(smooth(hw, False, .9), "none", 1, stroke="#ffe3a0", w=3); h2 = [m(*a) for a in [(1, .3), (.8, .38), (.62, .4), (.55, .42)]]; p.path(smooth(h2, False, .9), "none", 1, stroke="#ff7ab0", w=6)
    for u in (.25, .5, .75): p.path(q([(u, 0), (u, 1), (u + .012, 1), (u + .008, 0)]), "#fff" if u != .5 else "#05010f", .1)
    p.path(q([(0, 0), (1, 0)], False), "none", .9, stroke="#ffd0ea", w=2); return m
def gator(p, x, y, s):
    def f(p):
        d = "M-420,6C-380,-14 -320,-26 -262,-30L-250,-46L-236,-33L-222,-50L-206,-36L-190,-54L-172,-40L-154,-58L-136,-43L-116,-60L-98,-45L-78,-58L-60,-46C-40,-48 -28,-50 -16,-56C-6,-86 34,-92 48,-62C62,-52 78,-46 100,-44C150,-42 200,-44 226,-50C240,-62 262,-60 266,-46C276,-36 274,-18 258,-12C200,-8 120,-4 60,6Z"; p.solid(d, p.lin("#2fa58a", "#0f5a5a", "#05202c"), [("#ffd0a8", 0, 4, 2, .95), ("#ffffff", 0, 1.6, .4, .7)])
        p.path("M70,-14C130,-22 200,-22 262,-24", "none", .9, stroke="#031318", w=4)
        for i in range(9): a = 86 + i * 19; p.path(P([(a, -19 - i * .4), (a + 5, -7 - (i % 2) * -4), (a + 10, -20 - i * .4)]), "#fff6e0")
        p.path(circ(20, -66, 14, 13), p.lin("#fff2a0", "#ffb020")); p.path(circ(23, -66, 3.6, 12), "#1a0a08"); p.glow(20, -66, 78, "#ffc040", 1); p.path(circ(252, -51, 5, 3), "#031318")
    m = p.cut(lambda p: put(p, x, y, s, f, 0, (-500, -220, 1000, 300))); p.mirror(m, y + 3, .6, (5, 4), 110, .8); p.add(m)
    for w, o, dy in [(420, .7, 4), (330, .5, 16), (260, .4, 30)]: p.path(circ(x - 20, y + dy, w * s, 3.4), "#ffe0d0", o, blur=(5, 1.2))
def lift_wheel(p):
    """Workshop: big wheel with a glowing disc and crossed tools."""
    p.neon("M-20,120H980M-20,140H980", CYAN, 3, .8)
    for i in range(12): p.path(rect(i * 84, 160, 80, 200, 3), hexmix("#1b0d43", "#3a1c78", p.r.uniform(0, .6)), .7)
def spanner(p, x, y, s, rot):
    def f(p): d = "M-15,-150C-15,-166 -34,-172 -42,-196C-50,-224 -34,-250 -14,-258V-216L0,-206L14,-216V-258C34,-250 50,-224 42,-196C34,-172 15,-166 15,-150V150C15,166 34,172 42,196C50,224 34,250 14,258V216L0,206L-14,216V258C-34,250 -50,224 -42,196C-34,172 -15,166 -15,150Z"; p.path(d, "#05010f", .6, blur=8, tr="translate(8 10)"); p.solid(d, p.lin("#ffffff", "#b49be8", "#4a3088", a=(0, 0, 1, 0)), [(PINK, 3, 0, 2, .7), (CYAN, -3, 0, 2, .8)]); p.path(rect(-5, -130, 10, 260, 5), "#2a1560", .5)
    put(p, x, y, s, f, rot, (-300, -300, 600, 600))
def palms(p, *spec, rim=PINK):
    for x, y, h, l in spec: palm(p, x, y, h, l, p.m["near"], (rim, 1.8 if x < 480 else -1.8, 1.4, .75))
def trees(p, y, *spec, col=None, rim=PINK):
    c = col or p.m['near']
    for x, h, sd in spec: tree(p, x, y, h, c, sd, moss=c, rim=(rim, 1.2 if x < 480 else -1.2, .4, .5))
def reeds(p, y, x0, x1, h=110): grass(p, y, p.m['near'], x0, x1, h * .3, h, 6)
def shore(p, y=470, col=None, rimc=PINK): c = col or p.m["near"]; d = smooth([(-20, y - 20), (180, y - 8), (420, y + 12), (640, y + 14), (840, y - 6), (980, y - 26), (980, y + 90), (-20, y + 90)], True, .8); p.path(d, c); p.rim(d, rimc, 0, 2, .7); grass(p, y, c, 0, 160, 6, 22); grass(p, y - 4, c, 820, 960, 6, 22)
def reflect(p, y, fn, op=.5, depth=130, sq=.8, soft=(4, 5)): m = p.cut(fn); p.mirror(m, y, op, soft, depth, sq); p.add(m)
def glow(p, x, y, r, c=PINK, op=.6): p.glow(x, y, r, c, op)
def ringlight(p, x, y, r, c=PINK, w=6): p.neon(circ(x, y, r), c, w); p.glow(x, y, r * 1.9, c, .35)
