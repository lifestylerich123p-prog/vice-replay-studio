"""The site's picture kit: small SVG drawing helpers. Our own drawings, made only from code (no pictures, no outside files).
A scene is a function that adds shapes to a Pic; kit pieces (sky, skyline, palm, car, ...) take a place, a size and a light."""
import math, os, random
W, H = 960, 504
PINK, CYAN, AMBER, VIOLET, INK, WHITE = "#ff1f8e", "#00e5d2", "#ffb54a", "#8a4dff", "#07031a", "#fff4fb"
# light moods: sky stops top->horizon, key light, fill light, haze, ground
MOODS = {
    "dusk":  dict(sky=["#120a3c", "#43136e", "#b01d86", "#ff4f7e", "#ffb45e"], key=AMBER, fill=PINK, haze="#ff4f8a", far="#5b1a78", mid="#2c0f52", near="#0d0524"),
    "night": dict(sky=["#050216", "#12083a", "#2b0f5e", "#5d1a86", "#a5248e"], key=PINK, fill=CYAN, haze="#8a2aa0", far="#2f1262", mid="#1a0a40", near="#080318"),
    "swamp": dict(sky=["#03101f", "#06263a", "#0a4d5c", "#12968f", "#63f0cf"], key="#7dffe0", fill=PINK, haze="#1fc7b4", far="#0c4a58", mid="#07293a", near="#03101a"),
    "ghost": dict(sky=["#040418", "#0b0d34", "#1a2260", "#2f4d92", "#58a9c4"], key="#bff6ff", fill=VIOLET, haze="#5fb9d6", far="#22306e", mid="#121745", near="#06061c"),
    "gold":  dict(sky=["#1b0733", "#4a0f56", "#a81f63", "#ff6a4a", "#ffd06a"], key="#ffd98a", fill=PINK, haze="#ff9a52", far="#7a1f62", mid="#3b0f45", near="#12051f"),
    "room":  dict(sky=["#0a0424", "#150a3c", "#1e0f50", "#251260", "#2b1569"], key=PINK, fill=CYAN, haze="#5a2aa0", far="#24104f", mid="#170a38", near="#080318"),
}
def n(v): return ("%.1f" % v).rstrip("0").rstrip(".") if isinstance(v, float) else str(v)
def mix(a, b, f): return a + (b - a) * f
def hexmix(a, b, f):
    p, q = ([int(c[i:i + 2], 16) for i in (1, 3, 5)] for c in (a, b)); return "#%02x%02x%02x" % tuple(round(mix(x, y, f)) for x, y in zip(p, q))
def P(pts, close=True): return "M" + "L".join(f"{n(float(x))},{n(float(y))}" for x, y in pts) + ("Z" if close else "")
def rect(x, y, w, h, r=0):
    if not r: return P([(x, y), (x + w, y), (x + w, y + h), (x, y + h)])
    r = min(r, w / 2, h / 2); a = f"A{n(float(r))},{n(float(r))} 0 0 1 "
    f = lambda *v: ",".join(n(float(i)) for i in v)
    return f"M{f(x+r,y)}H{n(float(x+w-r))}{a}{f(x+w,y+r)}V{n(float(y+h-r))}{a}{f(x+w-r,y+h)}H{n(float(x+r))}{a}{f(x,y+h-r)}V{n(float(y+r))}{a}{f(x+r,y)}Z"
def bar(cx, cy, r, y, h):
    """A stripe across a small sun, exactly as wide as the sun is there."""
    w = math.sqrt(max(0, r * r - (y + h / 2 - cy) ** 2)); return rect(cx - w, y, 2 * w, h)
def circ(x, y, r, ry=None):
    ry = ry or r; return f"M{n(float(x-r))},{n(float(y))}a{n(float(r))},{n(float(ry))} 0 1 0 {n(float(2*r))},0a{n(float(r))},{n(float(ry))} 0 1 0 {n(float(-2*r))},0Z"
def smooth(pts, close=False, t=.5):
    """Catmull-Rom curve through points, as a path."""
    q = ([pts[-1]] + pts + pts[:2]) if close else ([pts[0]] + pts + [pts[-1]])
    d = f"M{n(float(pts[0][0]))},{n(float(pts[0][1]))}"
    for i in range(1, len(q) - 2):
        a, b, c, e = q[i - 1], q[i], q[i + 1], q[i + 2]
        d += "C" + " ".join(f"{n(float(x))},{n(float(y))}" for x, y in [(b[0] + (c[0] - a[0]) * t / 6, b[1] + (c[1] - a[1]) * t / 6), (c[0] - (e[0] - b[0]) * t / 6, c[1] - (e[1] - b[1]) * t / 6), c])
    return d + ("Z" if close else "")
def sm(pts, close=True): return smooth(pts, close, 1.0)
def both(cx, half): return half + [(2 * cx - x, y) for x, y in reversed(half)]   # mirror a left half outline around cx

class Pic:
    def __init__(s, mood="night", seed=1, w=W, h=H):
        s.w, s.h, s.defs, s.out, s.k, s.m, s.r = w, h, [], [], 0, MOODS[mood], random.Random(seed); s.cache = {}; s.reg = (-60, -60, w + 120, h + 120)
    def id(s): s.k += 1; return f"i{s.k}"
    def d(s, key, make):
        if key not in s.cache: i = s.id(); s.cache[key] = i; s.defs.append(make(i))
        return s.cache[key]
    def lin(s, *stops, a=(0, 0, 0, 1), user=False):
        """gradient: stops are colours, (colour, opacity) or (colour, opacity, offset)"""
        st = [(c, 1) if isinstance(c, str) else c for c in stops]
        body = "".join(f'<stop offset="{n(float(c[2]) if len(c) > 2 else round(i / max(1, len(st) - 1), 3))}" stop-color="{c[0]}" stop-opacity="{c[1]}"/>' for i, c in enumerate(st))
        u = ' gradientUnits="userSpaceOnUse"' if user else ""
        return "url(#%s)" % s.d(("l", tuple(st), a, user), lambda i: f'<linearGradient id="{i}" x1="{a[0]}" y1="{a[1]}" x2="{a[2]}" y2="{a[3]}"{u}>{body}</linearGradient>')
    def rad(s, *stops, a=(.5, .5, .5)):
        st = [(c, 1) if isinstance(c, str) else c for c in stops]
        body = "".join(f'<stop offset="{n(float(c[2]) if len(c) > 2 else round(i / max(1, len(st) - 1), 3))}" stop-color="{c[0]}" stop-opacity="{c[1]}"/>' for i, c in enumerate(st))
        return "url(#%s)" % s.d(("r", tuple(st), a), lambda i: f'<radialGradient id="{i}" cx="{a[0]}" cy="{a[1]}" r="{a[2]}">{body}</radialGradient>')
    def blur(s, x, y=None):
        y = x if y is None else y
        return "url(#%s)" % s.d(("b", x, y, s.reg), lambda i: f'<filter id="{i}" filterUnits="userSpaceOnUse" x="{s.reg[0]}" y="{s.reg[1]}" width="{s.reg[2]}" height="{s.reg[3]}"><feGaussianBlur stdDeviation="{x} {y}"/></filter>')
    def add(s, x): s.out.append(x); return s
    def path(s, d, fill="none", op=1, stroke=None, w=1, blur=None, tr=None, mode=None, dash=None, rule=None, cap="round"):
        a = f'<path d="{d}" fill="{fill}"'
        if op != 1: a += f' opacity="{n(round(op, 3))}"'
        if stroke: a += f' stroke="{stroke}" stroke-width="{n(float(w))}" stroke-linecap="{cap}" stroke-linejoin="round"'
        if dash: a += f' stroke-dasharray="{dash}"'
        if rule: a += f' fill-rule="{rule}"'
        if blur: a += f' filter="{s.blur(*blur) if isinstance(blur, tuple) else s.blur(blur)}"'
        if tr: a += f' transform="{tr}"'
        if mode: a += f' style="mix-blend-mode:{mode}"'
        return s.add(a + "/>")
    def clip(s, d): i = s.id(); s.defs.append(f'<clipPath id="{i}"><path d="{d}"/></clipPath>'); return f"url(#{i})"
    def group(s, tr=None, op=None, clip=None, mask=None, blur=None, mode=None, reg=None):
        return _G(s, tr, op, clip, mask, blur, mode, reg)   # reg = the area blurs may fill, in the group's own units
    def solid(s, d, fill, lights=(), op=1, edge=None):
        """A body with light falling on its edges. lights: (colour, dx, dy, blur, opacity): light arrives from (-dx,-dy), so it paints
        the edge facing that way, inside the outline only."""
        s.path(d, fill, op)
        if lights:
            c = s.clip(d); s.add(f'<g clip-path="{c}">')
            for col, dx, dy, b, o in lights:
                s.path("M-900,-900H1900V1500H-900Z" + d, col, o, rule="evenodd", blur=b or None, tr=f"translate({n(float(dx))} {n(float(dy))})")
            s.add("</g>")
        if edge: s.path(d, "none", edge[2] if len(edge) > 2 else 1, stroke=edge[0], w=edge[1])
        return s
    def rim(s, d, col, dx, dy, op=.8, blur=None):
        m, c = s.id(), s.clip(d); s.defs.append(f'<mask id="{m}" maskUnits="userSpaceOnUse" x="-200" y="-200" width="1400" height="1000"><rect x="-200" y="-200" width="1400" height="1000" fill="#fff"/><path d="{d}" transform="translate({n(float(dx))} {n(float(dy))})" fill="#000"{f' filter="{s.blur(blur)}"' if blur else ''}/></mask>')
        return s.add(f'<g clip-path="{c}"><rect x="-200" y="-200" width="1400" height="1000" fill="{col}" opacity="{op}" mask="url(#{m})"/></g>')
    def glow(s, x, y, r, c, op=1, ry=None, mode="screen"):
        return s.path(circ(x, y, r, ry), s.rad((c, 1), (c, .42, .28), (c, .11, .62), (c, 0)), op, mode=mode)
    def neon(s, d, c, w=4, op=1, core=True):
        s.path(d, "none", .32 * op, stroke=c, w=w * 3.4, blur=w * 1.6); s.path(d, "none", op, stroke=c, w=w)
        if core: s.path(d, "none", .85 * op, stroke="#fff", w=w * .36)
        return s
    def cut(s, fn):
        """Runs fn(self) and returns the markup it added instead of adding it (for reflections and repeats)."""
        keep, s.out = s.out, []; fn(s); got, s.out = "".join(s.out), keep; return got
    def mirror(s, mark, y, op=.5, soft=(2, 7), depth=150, squash=1.0):
        """Wet floor or water: the drawing upside down below y, softened and fading out."""
        m = s.id(); s.defs.append(f'<mask id="{m}" maskUnits="userSpaceOnUse" x="-50" y="0" width="{s.w+100}" height="{s.h}"><rect x="-50" y="{y}" width="{s.w+100}" height="{depth}" fill="{s.lin(("#fff", 1), ("#fff", 0))}"/></mask>')
        return s.add(f'<g mask="url(#{m})" opacity="{op}"><g transform="translate(0 {n(y*(1+squash))}) scale(1 {-squash})" filter="{s.blur(*soft)}">{mark}</g></g>')
    def svg(s):
        return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {s.w} {s.h}" width="{s.w}" height="{s.h}"><defs>{"".join(s.defs)}</defs>{"".join(s.out)}</svg>'

class _G:
    def __init__(g, s, tr, op, clip, mask, blur, mode, reg):
        g.s = s; g.reg = reg; a = ""
        if tr: a += f' transform="{tr}"'
        if op is not None: a += f' opacity="{op}"'
        if clip: a += f' clip-path="{s.clip(clip)}"'
        if mask: a += f' mask="{mask}"'
        if blur: a += f' filter="{s.blur(*blur) if isinstance(blur, tuple) else s.blur(blur)}"'
        if mode: a += f' style="mix-blend-mode:{mode}"'
        g.a = a
    def __enter__(g): g.s.add(f"<g{g.a}>"); g.old = g.s.reg; g.s.reg = g.reg or g.old; return g.s
    def __exit__(g, *e): g.s.add("</g>"); g.s.reg = g.old

# ------------------------------------------------------------------ backgrounds
def sky(p, horizon=360, stars=60, low=True):
    m = p.m["sky"]; p.path(rect(0, 0, p.w, p.h), p.lin(*[(c, 1, o) for c, o in zip(m, (0, .3, .62, .85, 1))], a=(0, 0, 0, horizon), user=True))
    for _ in range(stars):
        x, y = p.r.uniform(0, p.w), p.r.uniform(0, horizon * .6); p.path(circ(x, y, p.r.choice([.7, .9, 1.3])), "#fff", p.r.uniform(.25, .9) * (1 - y / horizon))
def disc(p, x, y, r, top=None, low=None, bands=0, halo=.8, craters=False):
    """The big light behind the subject: sun or moon, optionally with the classic cut bands."""
    top, low = top or "#ffe08a", low or PINK
    p.glow(x, y, r * 2.6, low, halo)
    if bands:
        m = p.id(); cut = "".join(f'<rect x="{x-r-5}" width="{2*r+10}" y="{n(y + r*(.05 + .95*(i/bands)**.9))}" height="{n(2.2 + 9*(i/bands)*r/110)}" fill="#000"/>' for i in range(1, bands + 1))
        p.defs.append(f'<mask id="{m}" maskUnits="userSpaceOnUse" x="0" y="0" width="{p.w}" height="{p.h}"><rect width="{p.w}" height="{p.h}" fill="#fff"/>{cut}</mask>'); p.add(f'<g mask="url(#{m})">')
    p.path(circ(x, y, r), p.lin(top, hexmix(top, low, .55), low))
    if bands: p.add("</g>")
    if craters:
        for a, b, c in [(-.35, -.3, .2), (.28, -.42, .1), (.38, .16, .16), (-.12, .3, .12), (-.52, .2, .08), (.05, -.08, .07)]: p.path(circ(x + a * r, y + b * r, c * r), low, .28)
def clouds(p, y, col, op=.4, count=5, spread=70, wide=260):
    for _ in range(count):
        x, w, yy = p.r.uniform(-60, p.w), p.r.uniform(.5, 1) * wide, y + p.r.uniform(-spread, spread) / 2; p.path(circ(x, yy, w, p.r.uniform(3, 9)), col, op * p.r.uniform(.4, 1), blur=(9, 2.2))
def haze(p, y, h, col=None, op=.6):
    col = col or p.m["haze"]; p.path(rect(0, y - h, p.w, h * 1.45), p.lin((col, 0), (col, op, .7), (col, 0)))
def skyline(p, base, x0=-20, x1=980, peak=.6, tall=200, low=30, col=None, win=.35, wide=(26, 58), glowtop=None, scale=1, soft=None):
    """Towers from x0 to x1; peak = where the downtown is (0..1). Every tower gets a darker side so it has a form."""
    x, r, col = x0, p.r, col or p.m["mid"]; hi = hexmix(col, p.m["haze"], .28)
    while x < x1:
        w = r.uniform(*wide) * scale; f = (x - x0) / (x1 - x0); h = low + tall * math.exp(-((f - peak) / .2) ** 2) * r.uniform(.5, 1) + r.uniform(0, low); y = base - h; kind = r.choice("flat step spire slope flat crown".split())
        if h < low * 2: kind = "flat"
        d = {"flat": [(x, base), (x, y), (x + w, y), (x + w, base)], "step": [(x, base), (x, y + 20), (x + w * .18, y + 20), (x + w * .18, y), (x + w * .82, y), (x + w * .82, y + 20), (x + w, y + 20), (x + w, base)],
             "slope": [(x, base), (x, y + w * .5), (x + w, y), (x + w, base)], "spire": [(x, base), (x, y), (x + w * .44, y), (x + w * .5, y - h * .22), (x + w * .56, y), (x + w, y), (x + w, base)],
             "crown": [(x, base), (x, y + 34), (x + w * .12, y + 34), (x + w * .12, y + 16), (x + w * .28, y + 16), (x + w * .28, y), (x + w * .72, y), (x + w * .72, y + 16), (x + w * .88, y + 16), (x + w * .88, y + 34), (x + w, y + 34), (x + w, base)]}[kind]
        p.path(P(d), p.lin(hexmix(col, "#000000", .12), col, hi)); p.path(rect(x + w * .66, y + (20 if kind in "step slope crown" else 6), w * .34, base - y), "#000", .22)
        if win:
            for yy in range(int(y + (42 if kind == "crown" else 24)), int(base - 6), 9):
                for i in range(int((w - 8) // 7)):
                    if r.random() < win * (.6 if i > w / 11 else 1): p.path(rect(x + 5 + i * 7, yy, 3.4, 4.6), r.choice(["#ffd08a", "#ffc06a", "#ff8cc8", "#9af3ff"]), r.uniform(.35, 1))
        if glowtop and h > tall * .55: p.neon(f"M{n(x+2)},{n(y+(20 if kind=='step' else 0))}H{n(x+w-2)}", r.choice(glowtop), 1.6)
        if kind == "spire": p.glow(x + w / 2, y - h * .22, 9, "#ff4060", 1)
        x += w * r.uniform(.8, 1.12)
def palm(p, x, y, h, lean=20, col=None, rim=None, seed=0, fronds=15):
    r = random.Random(seed or int(x * 7 + y)); col = col or p.m["near"]; tx, ty, w = x + lean, y - h, h * .036
    c = [(x, y), (x + lean * .15, y - h * .38), (x + lean * .55, y - h * .75), (tx, ty)]
    L, R = [(a - w * (1.25 - .7 * i / 3), b) for i, (a, b) in enumerate(c)], [(a + w * (1.25 - .7 * i / 3), b) for i, (a, b) in enumerate(c)]
    d = smooth(L, False, 1) + smooth(R[::-1], False, 1).replace("M", "L", 1) + "Z"
    for i in range(fronds):
        f = i / (fronds - 1); a = mix(-38, 218, f) + r.uniform(-6, 6); a = math.radians(a + (0 if abs(a - 90) > 17 else 17 if a >= 90 else -17)); q = h * r.uniform(.36, .46); ca, sa = math.cos(a), math.sin(a)
        ex, ey = tx + ca * q * 1.06, ty - sa * q * .5 + q * (.2 + .3 * abs(ca)); mx, my = tx + ca * q * .52, ty - sa * q * .95 - q * .13
        B = lambda t: ((1 - t) ** 2 * tx + 2 * t * (1 - t) * mx + t * t * ex, (1 - t) ** 2 * ty + 2 * t * (1 - t) * my + t * t * ey)
        top, bot, N = [], [], 15; s = 1 if ca >= 0 else -1
        for j in range(N + 1):
            t = j / N; bx, by = B(t); top.append((bx, by - h * .006 * (1 - t))); ln = q * .3 * math.sin(math.pi * min(1, t ** .75 * .96 + .03)) * r.uniform(.82, 1.1)
            if j < N: x2, y2 = B((j + .55) / N); bot += [(bx, by + h * .004), (bx + s * ln * .42, by + ln)]
        d += P(top + bot[::-1])
    p.path(d, col)
    if rim: p.rim(d, *rim)
def grass(p, y, col, x0=-10, x1=970, hmin=14, hmax=44, step=5, lean=0):
    d = ""; x = x0
    while x < x1:
        h, l = p.r.uniform(hmin, hmax), p.r.uniform(-14, 14) + lean; b = p.r.uniform(1.6, 3.2)
        d += f"M{n(x-b)},{y}Q{n(x+l*.2)},{n(y-h*.6)} {n(x+l)},{n(y-h)}Q{n(x+l*.35+b)},{n(y-h*.5)} {n(x+b)},{y}Z"; x += p.r.uniform(.4, 1.6) * step
    p.path(d + rect(x0, y - 1, x1 - x0, 140), col)
def water(p, y, col=None, spark=None, x=480, wide=150, lines=60, bottom=H):
    """Water: dark sheet, then broken light lines that get wider and further apart toward the viewer."""
    m = p.m; p.path(rect(0, y, p.w, bottom - y), p.lin((hexmix(m["sky"][3], m["mid"], .5), 1), (hexmix(m["sky"][2], m["mid"], .5), 1, .3), (m["near"], 1)))
    if spark:
        for i in range(lines):
            f = (i / lines) ** 1.7; yy = y + 2 + f * (bottom - y); w = p.r.uniform(.15, 1) * (18 + 90 * f); s = p.r.gauss(0, .5) * wide * (.45 + f * .8)
            p.path(rect(x + s - w / 2, yy, w, 1 + 2.4 * f, 1.2), spark, p.r.uniform(.25, .9) * (1 - .5 * f))
def road(p, y, vx=480, half=560, top=10, col="#140a30", dash=AMBER, side=PINK, bottom=H):
    p.path(P([(vx - top, y), (vx + top, y), (vx + half, bottom), (vx - half, bottom)]), p.lin(hexmix(col, p.m["haze"], .35), col))
    f = lambda t: (y + (bottom - y) * t)
    for i in range(7):
        a, b = (i / 7) ** 1.9, ((i + .5) / 7) ** 1.9; p.path(P([(vx - 1 - 5 * a, f(a)), (vx + 1 + 5 * a, f(a)), (vx + 1 + 7 * b, f(b)), (vx - 1 - 7 * b, f(b))]), dash, .85)
    if side:
        for s in (-1, 1): p.path(P([(vx + s * top * .9, y), (vx + s * top, y), (vx + s * half * .93, bottom), (vx + s * half * .905, bottom)]), side, .8)
def tree(p, x, y, h, col, seed=1, spread=.55, rim=None, moss=None, w=None):
    """A bare old tree: tapered limbs that split; moss hangs from the outer ones."""
    r = random.Random(seed); d = [""]; tips = []
    def limb(x, y, a, ln, w, k):
        ex, ey = x + math.cos(a) * ln, y - math.sin(a) * ln; nx, ny = math.sin(a), math.cos(a); b = r.uniform(-.13, .13) * ln; mx, my = (x + ex) / 2 + nx * b, (y + ey) / 2 + ny * b; e = w * .66
        f = lambda v: n(float(v)); d[0] += f"M{f(x-nx*w)},{f(y-ny*w)}Q{f(mx-nx*w*.85)},{f(my-ny*w*.85)} {f(ex-nx*e)},{f(ey-ny*e)}L{f(ex+nx*e)},{f(ey+ny*e)}Q{f(mx+nx*w*.85)},{f(my+ny*w*.85)} {f(x+nx*w)},{f(y+ny*w)}Z"
        if k == 0 or w < .7: tips.append((ex, ey)); return
        m = r.choice([2, 2, 3])
        for i in range(m): limb(ex, ey, a + spread * (i - (m - 1) / 2) * r.uniform(.8, 1.5) + r.uniform(-.16, .16) + .06 * (1.57 - a), ln * r.uniform(.6, .84), e * (.95 if i == 0 else .72), k - 1)
        if k < 5: tips.append((ex, ey))
    limb(x, y, 1.57 + r.uniform(-.1, .1), h * .3, w or h * .032, 6)
    d[0] += P([(x - h * .07, y + 4), (x - h * .028, y - h * .07), (x + h * .028, y - h * .07), (x + h * .07, y + 4)])
    p.path(d[0], col)
    if rim: p.rim(d[0], *rim)
    if moss:
        q = ""
        for a, b in tips:
            l = r.uniform(.05, .2) * h; q += f"M{n(a-1.6)},{n(b)}Q{n(a-1.4)},{n(b+l*.6)} {n(a+r.uniform(-3,3))},{n(b+l)}Q{n(a+1.6)},{n(b+l*.5)} {n(a+1.6)},{n(b)}Z"
        p.path(q, moss)
    return tips
class Iso:
    """Isometric corner of the kit: boxes from three lit faces."""
    def __init__(s, p, cx, cy, k): s.p, s.cx, s.cy, s.k = p, cx, cy, k
    def at(s, x, y, z=0): return (s.cx + (x - y) * .866 * s.k, s.cy + (x + y) * .5 * s.k - z * s.k)
    def flat(s, pts, z=0): return P([s.at(a, b, z) for a, b in pts])
    def box(s, x, y, z, w, d, h, top, left, right, edge=None, op=1):
        a = s.at; p = s.p
        p.path(P([a(x, y + d, z), a(x + w, y + d, z), a(x + w, y + d, z + h), a(x, y + d, z + h)]), left, op); p.path(P([a(x + w, y + d, z), a(x + w, y, z), a(x + w, y, z + h), a(x + w, y + d, z + h)]), right, op)
        p.path(P([a(x, y, z + h), a(x + w, y, z + h), a(x + w, y + d, z + h), a(x, y + d, z + h)]), top, op)
        if edge: p.path(P([a(x, y + d, z + h), a(x + w, y + d, z + h), a(x + w, y, z + h)], False), "none", .95, stroke=edge, w=1.5); p.path(P([a(x + w, y + d, z + h), a(x + w, y + d, z)], False), "none", .5, stroke=edge, w=1.2)
# ------------------------------------------------------------------ finish
def finish(png, bloom=.5, grain=.016, vig=.34, seed=3):
    """Picture lab: bloom from the bright parts, soft corners, fine film grain. Works on the double-size render."""
    import numpy as np, io
    from PIL import Image, ImageFilter
    im = Image.open(io.BytesIO(png)).convert("RGB"); w, h = im.size; a = np.asarray(im, np.float32) / 255
    lum = a.max(2, keepdims=True); br = a * np.clip((lum - .62) / .38, 0, 1); tot = 0
    s = Image.fromarray((br * 255).astype("uint8")).resize((w // 4, h // 4), Image.BILINEAR)
    for rad, k in ((4, .5), (13, .34), (38, .3)): tot = tot + k * np.asarray(s.filter(ImageFilter.GaussianBlur(rad)).resize((w, h), Image.BICUBIC), np.float32) / 255
    a = 1 - (1 - a) * (1 - np.clip(tot * bloom, 0, 1))
    y, x = np.mgrid[0:h, 0:w]; d = np.sqrt(((x / w - .5) * 1.05) ** 2 + ((y / h - .5) * 1.1) ** 2); a *= (1 - vig * np.clip((d - .32) / .42, 0, 1) ** 1.6)[..., None]
    g = np.random.default_rng(seed).normal(0, 1, (h // 2, w // 2)).astype("float32"); g = np.repeat(np.repeat(g, 2, 0), 2, 1)[:h, :w, None]; a = a + g * grain * (1 - np.abs(2 * a.mean(2, keepdims=True) - .75)).clip(.25, 1)
    return Image.fromarray((a.clip(0, 1) * 255).astype("uint8"))
FONT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "assets", "fonts", "Anton.ttf")
def raster(svg, width):
    """SVG -> PNG bytes, always the same for the same drawing. resvg-py is needed only to redraw (see __init__)."""
    import resvg_py
    return bytes(resvg_py.svg_to_bytes(svg_string=svg, width=width, skip_system_fonts=True, font_files=[os.path.normpath(FONT)]))
