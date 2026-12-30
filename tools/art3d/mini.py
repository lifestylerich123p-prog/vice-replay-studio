"""Our own 3D miniatures (Dec 29, owner: "new types of images ... own creations using available resources").

Free and offline: Blender as a Python module (pip install bpy, in its OWN virtual environment, not a studio requirement).
Everything is modelled here from simple shapes: no downloaded models, no game assets, no logos.

    <venv>/bin/python tools/art3d/mini.py rita-house out.jpg [--samples 96] [--scale 50]
    <venv>/bin/python tools/art3d/mini.py rita-house media/art/mini-rita-house.mp4 --samples 14 --scale 67   # moving, a 3 s loop

Layout for our cards (1080x1920): headline above 26 % of the height, captions around 67 %, so the subject sits at 28-62 %.
"""
import argparse
import math
import random
import sys
from pathlib import Path

import bpy

FONT = Path(__file__).resolve().parents[2] / "assets" / "fonts" / "Anton.ttf"
PINK, CYAN, GOLD, VIOLET = "#ff1f8e", "#00e5d2", "#ffb347", "#8a4be0"
_mats = {}
MOVES = []  # (empty, fn(turn 0..1) -> {"loc": (x, y, z), "rot": (deg, deg, deg), "size": s}); every fn is a seamless loop
GLOWS = []  # (material, fn(turn) -> factor)
LOOP_S, LOOP_FPS = 3.0, 15


def rgb(h, a=1.0):
    h = h.lstrip("#")
    return tuple((int(h[i:i + 2], 16) / 255) ** 2.2 for i in (0, 2, 4)) + (a,)


def mat(color, rough=0.55, glow=0.0, metal=0.0, glass=0.0, coat=0.0):
    key = (color, rough, glow, metal, glass, coat)
    if key not in _mats:
        m = bpy.data.materials.new("m%d" % len(_mats))
        m.use_nodes = True
        b = m.node_tree.nodes["Principled BSDF"]
        b.inputs["Base Color"].default_value = rgb(color)
        b.inputs["Roughness"].default_value = rough
        b.inputs["Metallic"].default_value = metal
        b.inputs["Transmission Weight"].default_value = glass
        b.inputs["Coat Weight"].default_value = coat
        if glow:
            b.inputs["Emission Color"].default_value = rgb(color)
            b.inputs["Emission Strength"].default_value = glow
        _mats[key] = m
    return _mats[key]


def wave(turn, times=1, shift=0.0):
    """-1..1, back at the start when the loop ends."""
    return math.sin(2 * math.pi * (times * turn + shift))


def moves(build, pivot, how):
    """Everything build() makes hangs on one point and moves together; `how` is only used for a moving picture."""
    old = set(bpy.data.objects)
    build()
    e = bpy.data.objects.new("mv", None)
    bpy.context.collection.objects.link(e)
    e.location = pivot
    for o in set(bpy.data.objects) - old - {e}:
        if o.parent is None:
            o.parent = e
            o.location = [a - b for a, b in zip(o.location, pivot)]
    for i, (o, at, inner) in enumerate(MOVES):        # a movement inside this one: its anchor is now measured from here
        if o.parent is e:
            MOVES[i] = (o, tuple(o.location), inner)
    MOVES.append((e, tuple(pivot), how))


def glows(m, how):
    GLOWS.append((m, m.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value, how))
    return m


def pose(turn):
    for e, at, how in MOVES:
        k = how(turn)
        e.location = [a + b for a, b in zip(at, k.get("loc", (0, 0, 0)))]
        e.rotation_euler = [math.radians(x) for x in k.get("rot", (0, 0, 0))]
        e.scale = (k.get("size", 1),) * 3
    for m, was, how in GLOWS:
        m.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = was * how(turn)


def put(o, m, bevel=0.0, smooth=False, rot=None):
    if rot:
        o.rotation_euler = [math.radians(r) for r in rot]
    if m:
        o.data.materials.append(m)
    if bevel:
        k = o.modifiers.new("b", "BEVEL")
        k.width, k.segments = bevel, 3
    if smooth:
        for p in o.data.polygons:
            p.use_smooth = True
    return o


def box(x, y, z, w, d, h, m, bevel=0.03, rot=None):
    """Box standing on z, centred on x, y."""
    bpy.ops.mesh.primitive_cube_add(size=1, location=(x, y, z + h / 2))
    o = bpy.context.object
    o.scale = (w, d, h)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    return put(o, m, bevel, rot=rot)


def cyl(x, y, z, r, h, m, r2=None, bevel=0.0, rot=None, seg=48):
    bpy.ops.mesh.primitive_cone_add(vertices=seg, radius1=r, radius2=r if r2 is None else r2, depth=h, location=(x, y, z + h / 2))
    o = put(bpy.context.object, m, bevel, rot=rot)
    for p in o.data.polygons:
        p.use_smooth = len(p.vertices) == 4 or (r2 == 0 and len(p.vertices) == 3)
    return o


def ball(x, y, z, r, m, scale=(1, 1, 1), rot=None):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=24, radius=r, location=(x, y, z))
    o = bpy.context.object
    o.scale = scale
    return put(o, m, smooth=True, rot=rot)


def ring(x, y, z, r, t, m, rot=None, scale=(1, 1, 1)):
    bpy.ops.mesh.primitive_torus_add(major_radius=r, minor_radius=t, major_segments=64, minor_segments=12, location=(x, y, z))
    o = bpy.context.object
    o.scale = scale
    return put(o, m, smooth=True, rot=rot)


def mesh(verts, faces, m, bevel=0.0):
    d = bpy.data.meshes.new("m")
    d.from_pydata(verts, [], faces)
    o = bpy.data.objects.new("m", d)
    bpy.context.collection.objects.link(o)
    return put(o, m, bevel)


def text(s, x, y, z, size, m, depth=0.03, rot=(90, 0, 0)):
    c = bpy.data.curves.new("t", "FONT")
    c.body, c.size, c.extrude, c.space_character = s, size, depth, 1.08
    c.align_x, c.align_y = "CENTER", "CENTER"
    if FONT.exists():
        c.font = bpy.data.fonts.load(str(FONT), check_existing=True)
    o = bpy.data.objects.new("t", c)
    bpy.context.collection.objects.link(o)
    o.location, o.rotation_euler = (x, y, z), [math.radians(r) for r in rot]
    c.materials.append(m)
    return o


def lamp(x, y, z, power, color, size=2.0, at=(0, 0, 1)):
    d = bpy.data.lights.new("l", "AREA")
    d.energy, d.color, d.size = power, rgb(color)[:3], size
    o = bpy.data.objects.new("l", d)
    bpy.context.collection.objects.link(o)
    o.location = (x, y, z)
    aim(o, at)
    return o


def aim(o, at):
    from mathutils import Vector
    o.rotation_euler = (Vector(at) - o.location).to_track_quat("-Z", "Y").to_euler()


def palm(x, y, h=2.6, lean=0.35, seed=1):
    rnd = random.Random(seed)
    a = rnd.uniform(0, 6.28)
    n = 9
    for i in range(n):
        t = i / n
        cyl(x + math.cos(a) * lean * t * t, y + math.sin(a) * lean * t * t, h * t, .1 - .035 * t, h / n + .04, mat("#7a5a48", .8), r2=.085 - .035 * t, seg=14)
    tx, ty = x + math.cos(a) * lean, y + math.sin(a) * lean
    for k in range(11):
        b, L, w = k * 6.283 / 11 + rnd.uniform(-.15, .15), rnd.uniform(.95, 1.25), .13
        v, f = [], []
        for i in range(8):
            t = i / 7
            r, z = L * t, h + .06 + .28 * t - .95 * t * t
            ww = w * math.sin(math.pi * min(1, t * .85 + .12))
            cx, cy = tx + math.cos(b) * r, ty + math.sin(b) * r
            v += [(cx - math.sin(b) * ww, cy + math.cos(b) * ww, z - ww * .5), (cx, cy, z), (cx + math.sin(b) * ww, cy - math.cos(b) * ww, z - ww * .5)]
            if i:
                j = 3 * i
                f += [(j - 3, j - 2, j + 1, j), (j - 2, j - 1, j + 2, j + 1)]
        mesh(v, f, mat("#1f8f6a", .6))


def base(size=6.0, top="#2c6b4f", side="#3a2466"):
    """The plinth every miniature stands on."""
    box(0, 0, -.5, size, size, .36, mat(side, .4, coat=.4), .12)
    box(0, 0, -.16, size - .12, size - .12, .16, mat(top, .9), .06)


def rita_house():
    base()
    wood, trim, roof = mat("#a884d8", .7), mat("#f2e7ff", .6), mat("#4b2c86", .7)
    box(-.1, -2.35, .0, 5.88, 1.1, .02, mat("#33304a", .9), .0)                       # road
    for i in range(5):
        box(-2.3 + i * 1.12, -2.35, .02, .55, .07, .012, mat("#ffe9a8", .6), 0)
    box(0, .45, 0, 3.3, 2.3, .16, mat("#6b5a8c", .8))                                   # floor
    box(0, .75, .16, 3.0, 1.7, 1.45, wood, .02)
    for i in range(7):
        box(0, -.108, .28 + i * .19, 3.0, .02, .02, mat("#8a66bd", .8), 0)            # boards
    x, y0, y1, z0, z1 = 1.75, -.75, 1.85, 1.58, 2.55                                    # gable roof
    mesh([(-x, y0, z0), (x, y0, z0), (x, y1, z0), (-x, y1, z0), (-x, .55, z1), (x, .55, z1)],
         [(0, 1, 5, 4), (2, 3, 4, 5), (0, 4, 3), (1, 2, 5), (3, 2, 1, 0)], roof, .03)
    for px in (-1.55, -.55, .55, 1.55):
        cyl(px, -.6, .16, .055, 1.45, trim, seg=20)
    box(0, -.6, .55, 3.15, .05, .05, trim, .01)
    for i in range(15):
        if abs(-1.5 + i * .215) > .5:
            box(-1.5 + i * .215, -.6, .16, .035, .035, .4, trim, 0)
    box(0, -.115, .16, .62, .05, 1.12, mat("#3b1f63", .5), .02)                        # door
    ball(.21, -.16, .7, .035, mat(GOLD, .3, metal=1))
    for wx in (-1.02, 1.02):
        box(wx, -.11, .62, .66, .04, .62, trim, .01)
        box(wx, -.135, .66, .56, .03, .54, mat("#ffb14d", .5, glow=5), 0)
        box(wx, -.155, .66, .03, .03, .54, trim, 0)
        box(wx, -.155, .92, .56, .03, .03, trim, 0)
    # the neon sign, on two posts in front of the house
    for px in (-.95, .95):
        cyl(px, .1, 1.7, .045, .75, mat("#d8d0ee", .4, metal=.6), seg=16)
    box(0, 0, 2.3, 3.1, .12, 1.25, mat("#140a28", .6), .06)
    text("PSYCHIC", 0, -.09, 3.08, .82, glows(mat("#ff2f97", .4, glow=1.5), lambda t: .25 if .52 < t < .58 or .64 < t < .68 else 1.15), .012)
    ring(0, -.09, 2.53, .17, .02, mat(CYAN, .4, glow=1.2), rot=(90, 0, 0), scale=(1.7, 1, 1))
    ball(0, -.09, 2.53, .06, mat(CYAN, .4, glow=1.2))
    lamp(0, -1.2, 2.9, 26, PINK, .9, (0, -1.6, 0))
    for i in range(4):
        box(0, -.95 - i * .22, 0, .7, .17, .025, mat("#9a93b8", .9), .02)              # path
    moves(lambda: palm(-2.25, -.75, 2.9, .5, 3), (-2.25, -.75, 0), lambda t: {"rot": (0, 2.2 * wave(t), 0)})
    moves(lambda: palm(2.35, 1.6, 2.5, .4, 8), (2.35, 1.6, 0), lambda t: {"rot": (0, 2.4 * wave(t, 1, .2), 0)})
    for i, (bx, by, r) in enumerate([(-1.75, -1.2, .27), (-1.3, -1.3, .2), (-2.45, 1.5, .34), (2.4, .4, .3)]):
        ball(bx, by, r * .6, r, mat("#2f8a5c", .9), scale=(1, 1, .85))
    box(-.75, -1.62, 0, .05, .05, .55, mat("#d8d0ee", .6), 0)                           # mailbox
    box(-.75, -1.62, .55, .2, .32, .17, mat(CYAN, .4), .05)
    lamp(-5, -6, 8, 1500, "#b9c8ff", 3)
    lamp(6, -4, 5, 800, PINK, 3)
    lamp(0, 6, 6, 900, VIOLET, 4)
    return dict(at=(0, -.2, 1.5), dist=14.4, az=-17, el=17, lens=62, shift=0)


def rita_room(awake=False):
    base(5.2, top="#4a2a7c")
    box(0, 2.35, 0, 4.9, .14, 3.3, mat("#5a3798", .9), .02)
    for i in range(12):                                                                  # curtain
        cyl(-2.2 + i * .4, 2.2, .05, .17, 3.1, mat("#c2185b" if i % 2 else "#a01552", .8), seg=20)
    cyl(0, .1, 0, 1.55, .95, mat("#6d2fb5", .85), r2=1.3, seg=96)                        # table cloth
    cyl(0, .1, .95, 1.34, .05, mat("#8d4fe0", .8), bevel=.02, seg=96)
    ring(0, .1, .97, 1.33, .03, mat(GOLD, .35, metal=1))
    cyl(0, -.35, 1.0, .3, .13, mat(GOLD, .3, metal=1), r2=.2)
    ball(0, -.35, 1.45, .42, mat("#d9c8ff", .04, glass=.92, coat=.5))
    ball(0, -.35, 1.43, .2, glows(mat("#b04bff", .5, glow=3.2), lambda t: 1 + .75 * wave(t)), scale=(1, 1, .8))
    # Rita: a peg doll, not a person
    lean = 0 if awake else 14
    cyl(0, 1.35, .3, .74, 1.35, mat("#1f9f98", .6), r2=.34, rot=(0, lean * .3, 0), seg=64)
    hx, hz = (0, 2.02) if awake else (.2, 1.88)
    ball(hx, 1.22, hz, .4, mat("#c98b62", .55))
    ball(hx + (0 if awake else .06), 1.27, hz + .19, .43, mat(PINK, .6), scale=(1, 1, .72), rot=(-12, lean, 0))
    ball(hx + (0 if awake else .1), .93, hz + .3, .07, mat(GOLD, .25, metal=1))
    for s in (-1, 1):
        ex = hx + s * .15
        if awake:
            ball(ex, .845, hz - .02, .05, mat("#1a1030", .2, coat=1))
        else:
            ring(ex, .84, hz - .03 - s * .02, .055, .013, mat("#1a1030", .5), rot=(90, lean, 0), scale=(1, .55, 1))
        ring(hx + s * .4, 1.2, hz - .2, .075, .017, mat(GOLD, .3, metal=1), rot=(90, 0, 0))
        ball(s * .62, .72, 1.12, .13, mat("#c98b62", .55), scale=(1.2, 1, .8))
    if awake:
        ball(0, .83, hz - .18, .06, mat("#8a2f3f", .5), scale=(1.1, .5, .8))
    for i, (cx, cy) in enumerate([(-.95, -.25), (-1.05, .3), (1.05, .25)]):              # candles
        h = .3 + .12 * i
        cyl(cx, cy, 1.0, .085, h, mat("#fff0d8", .6), bevel=.01, seg=24)
        moves(lambda: ball(cx, cy, 1.0 + h + .08, .05, mat("#ffb347", .5, glow=26), scale=(.7, .7, 1.6)), (cx, cy, 1.0 + h),
              lambda t, i=i: {"size": 1 + .16 * wave(t, 3, i / 3), "rot": (0, 9 * wave(t, 2, i / 3), 0)})
    for i in range(3):                                                                   # cards
        box(.55 + i * .22, -.62 + i * .09, 1.005 + i * .006, .24, .36, .008, mat("#f7efff", .5), .0, rot=(0, 0, -14 - i * 12))
        box(.55 + i * .22, -.62 + i * .09, 1.014 + i * .006, .1, .1, .004, mat(PINK, .5), .0, rot=(0, 0, 31 - i * 12))
    if not awake:
        for i in range(3):
            moves(lambda: text("Z", .78 + i * .3, 1.0, 2.3 + i * .3, .26 + i * .1, mat(CYAN, .4, glow=4), rot=(90, 12, 0)),
                  (.78 + i * .3, 1.0, 2.3 + i * .3), lambda t, i=i: {"loc": (.05 * wave(t, 1, .1 * i), 0, .1 * wave(t, 1, -.15 * i)), "size": 1 + .14 * wave(t, 1, -.15 * i)})
    lamp(-4, -5, 6, 900, "#ffd9bd", 3, (0, .5, 1.3))
    lamp(5, -3, 4, 500, PINK, 3, (0, .5, 1.3))
    lamp(-4, 1, 5, 380, CYAN, 3, (0, .5, 1.3))
    return dict(at=(0, .3, 1.5), dist=12.6, az=-9, el=17, lens=62, shift=0)


def balloon(x, y, z, r, color, string=.9):
    ball(x, y, z, r, mat(color, .18, coat=.8), scale=(1, 1, 1.18))
    cyl(x, y, z - r * 1.32, r * .13, r * .16, mat(color, .3), r2=0, seg=16)
    if string:
        cyl(x, y, z - r * 1.3 - string, .008, string, mat("#e8e0ff", .6), seg=8)


def lift(mode):
    """The lobby of the red-balloon elevator: mode "shut" (both doors closed) or "open" (the right one full of balloons)."""
    base(6.2, top="#4b3a78")
    for i in range(6):                                                                   # floor tiles
        for j in range(5):
            if (i + j) % 2:
                box(-2.5 + i, -2.6 + j, 0, .98, .98, .012, mat("#6a55a5", .25, coat=.6), 0)
    wall, steel, frame = mat("#5a3d9c", .8), mat("#b9bfe0", .28, metal=.75), mat("#22143f", .4)
    for x, w in ((-2.72, .56), (0, 1.0), (2.72, .56)):                                   # wall around two openings
        box(x, 1.6, 0, w, .3, 2.55, wall, 0)
    box(0, 1.6, 2.55, 6.0, .3, .75, wall, 0)
    box(0, 1.42, 3.3, 6.05, .7, .1, mat(GOLD, .3, metal=1), .02)
    for s in (-1, 1):
        cx = s * 1.47
        for dx in (-.95, .95):
            box(cx + dx, 1.42, 0, .1, .1, 2.6, frame, .02)
        box(cx, 1.42, 2.55, 2.0, .1, .1, frame, .02)
        box(cx, 1.4, 2.76, .62, .08, .3, mat("#120a22", .4), .03)
        opened = s == 1 and mode == "open"
        text("OUT" if s == -1 else ("UP" if opened else "L"), cx, 1.35, 2.91, .2, mat("#ff4a4a" if s == -1 else GOLD, .4, glow=2), .004)
        if not opened:
            for dx in (-.46, .46):
                box(cx + dx, 1.55, 0, .9, .06, 2.55, steel, .012)
        else:
            for dx in (-.84, .84):
                box(cx + dx, 1.55, 0, .14, .06, 2.55, steel, .012)
            box(cx, 3.0, 0, 1.9, .06, 2.6, mat("#ffcf8a", .7, glow=.7), 0)
            for dx in (-.97, .97):
                box(cx + dx, 2.3, 0, .06, 1.5, 2.6, mat("#d99a5a", .7), 0)
            box(cx, 2.3, 2.56, 1.9, 1.5, .05, mat("#fff0cf", .5, glow=3), 0)
            rnd = random.Random(5)
            for k in range(17):
                balloon(cx + rnd.uniform(-.62, .62), rnd.uniform(1.75, 2.6), .35 + k * .125, .25,
                        ("#ff2b3d", "#ffb01f", "#8a3bff", "#ff2b3d")[k % 4], 0)
    box(0, 1.42, 1.0, .2, .05, .42, mat("#120a22", .4), .03)                             # call button
    ball(0, 1.38, 1.24, .05, mat(GOLD, .4, glow=5))
    box(-1.47, 1.46, 1.2, 1.3, .03, .74, mat("#fff3da", .7), .02, rot=(0, 3, 0))
    text("SORRY", -1.46, 1.43, 1.76, .3, mat("#22143f", .6), .004, rot=(90, 3, 0))
    text("OUT OF ORDER", -1.48, 1.43, 1.42, .2, mat("#d31f35", .6), .004, rot=(90, 3, 0))
    balloon(-2.62, .75, 1.75, .4, "#ff2030", 1.2)
    for x in (2.6,):
        cyl(x, .7, 0, .26, .45, mat(GOLD, .3, metal=1), r2=.32)
        for k in range(9):
            ball(x + .2 * math.cos(k * .7), .7 + .2 * math.sin(k * .7), .62 + .07 * (k % 3), .16, mat("#1f8f6a", .7), scale=(.5, .5, 1.5), rot=(18 * math.sin(k * .7), 18 * math.cos(k * .7), 0))
    lamp(-4, -6, 7, 1050, "#ffe2c4", 3, (0, 1, 1.4))
    lamp(5, -4, 4, 420, PINK, 3, (0, 1, 1.4))
    lamp(-5, 0, 4, 300, CYAN, 2, (0, 1, 1.4))
    return dict(at=(-.1, .6, 1.3), dist=12.9, az=-6, el=12, lens=62, shift=0)


def cabin(dark):
    """Inside the elevator, seen from the door: full of balloons; dark = the lights are out and something looks back."""
    warm = mat("#c98a4e", .5) if not dark else mat("#3a1420", .6)
    box(0, 1.6, 0, 3.6, .1, 4.2, warm, 0)
    for s in (-1, 1):
        box(s * 1.85, 0, 0, .1, 3.3, 4.2, warm, 0)
        cyl(s * 1.68, 0, 1.1, .05, 3.0, mat(GOLD, .25, metal=1), rot=(90, 0, 0), seg=20).location = (s * 1.68, 0, 1.2)
    box(0, 0, -.1, 3.8, 3.3, .1, mat("#4b3a78" if not dark else "#1a0d1c", .3, coat=.6), 0)
    box(0, 1.52, 1.17, 3.2, .06, .08, mat(GOLD, .25, metal=1), .02)
    rnd = random.Random(11)
    for k in range(15 if not dark else 11):
        x, z = rnd.uniform(-1.35, 1.35), .5 + k * (.21 if not dark else .27)
        if dark and abs(x) < .55 and 1.6 < z < 2.7:
            x += .9 if x > 0 else -.9
        balloon(x, rnd.uniform(-.5, 1.1), z, rnd.uniform(.32, .42), ("#ff2b3d", "#ffb01f", "#8a3bff")[k % 3], .7)
    if dark:
        for s in (-1, 1):
            ball(s * .17, 1.3, 2.25, .075, mat("#ffd23f", .4, glow=7), scale=(1.25, .4, .8), rot=(0, s * 14, 0))
        lamp(0, -1.2, 4.6, 240, "#ff1020", .7, (0, .6, 0))
    else:
        box(0, 0, 4.2, 3.0, 2.4, .05, mat("#fff0cf", .5, glow=2.4), 0)
        lamp(0, -5, 4, 520, "#ffe2c4", 3, (0, 0, 2))
        lamp(4, -4, 2, 200, PINK, 2, (0, 0, 2))
    return dict(at=(0, .4, 2.0), dist=11.0, az=0, el=3, lens=62, shift=0)


def towers():
    """Two joined towers, yellow and blue, by the beach at night."""
    base(6.2, top="#3f6f6a")
    box(0, -2.4, 0, 6.05, 1.2, .015, mat("#33304a", .9), 0)
    for i in range(6):
        box(-2.5 + i, -2.4, .015, .5, .07, .012, mat("#ffe9a8", .6), 0)
    rnd = random.Random(4)
    for cx, h, c in ((-1.15, 4.2, "#ffc23d"), (1.15, 4.7, "#3f7bff")):
        box(cx, .8, 0, 1.7, 1.5, h, mat(c, .6), .04)
        for f in range(int(h / .42) - 1):
            z = .75 + f * .42
            if z > h - .3:
                break
            box(cx, .02, z - .12, 1.74, .16, .05, mat("#f5efff", .6), .01)
            for k in range(4):
                on = rnd.random() < .5
                box(cx - .6 + k * .4, .045, z - .05, .26, .03, .24, mat("#ffcf7a", .5, glow=3) if on else mat("#1d1440", .2), 0)
        box(cx, .8, h, 1.2, 1.0, .22, mat("#f5efff", .6), .03)
    for z in (1.4, 2.6):
        box(0, .8, z, .8, .7, .34, mat("#e6dcff", .5), .03)                             # the link between them
    box(0, -.25, 0, 2.2, .9, .72, mat("#efe6ff", .6), .04)
    box(0, -.72, .06, .8, .03, .56, mat("#ffd58a", .5, glow=3), 0)
    box(0, -.72, .8, 2.0, .08, .34, mat("#140a28", .5), .03)
    text("HAYMARKET", 0, -.78, .97, .27, mat(CYAN, .4, glow=1.4), .006)
    balloon(1.35, -1.35, 1.15, .24, "#ff2030", .7)
    palm(-2.45, -.9, 2.1, .4, 3)
    palm(2.55, -.5, 1.9, .35, 8)
    palm(-2.5, 1.9, 2.0, .3, 5)
    lamp(-6, -7, 7, 1500, "#c9d4ff", 3, (0, 0, 2))
    lamp(6, -4, 4, 700, PINK, 3, (0, 0, 2))
    return dict(at=(0, .2, 2.15), dist=15.6, az=-14, el=11, lens=62, shift=0)


SCENES = {"lift-sign": lambda: lift("shut"), "lift-open": lambda: lift("open"), "lift-full": lambda: cabin(False),
          "lift-dark": lambda: cabin(True), "lift-tower": towers, "rita-house": rita_house, "rita-asleep": lambda: rita_room(False), "rita-awake": lambda: rita_room(True)}


def render(name, out, samples=96, scale=100):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    for x in (_mats, MOVES, GLOWS):
        x.clear()
    c = SCENES[name]()
    s = bpy.context.scene
    w = bpy.data.worlds.new("w")
    s.world = w
    w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = rgb("#24124a")
    w.node_tree.nodes["Background"].inputs[1].default_value = 1.0
    cam = bpy.data.objects.new("c", bpy.data.cameras.new("c"))
    s.collection.objects.link(cam)
    az, el, d = math.radians(c["az"]), math.radians(c["el"]), c["dist"]
    ax, ay, az0 = c["at"]
    def look(turn=0.0):  # a moving picture swings a few degrees around the scene and comes back
        a = az + math.radians(c.get("swing", 5)) * wave(turn)
        cam.location = (ax + d * math.sin(a) * math.cos(el), ay - d * math.cos(a) * math.cos(el), az0 + d * math.sin(el))
        aim(cam, c["at"])
    look()
    cam.data.lens, cam.data.sensor_fit, cam.data.sensor_width = c["lens"], "HORIZONTAL", 36
    cam.data.shift_y = -c["shift"]
    cam.data.dof.use_dof, cam.data.dof.focus_distance, cam.data.dof.aperture_fstop = True, d * .97, .35
    s.camera = cam
    s.render.engine = "CYCLES"
    s.cycles.samples, s.cycles.use_denoising, s.cycles.device = samples, True, "CPU"
    s.cycles.sample_clamp_indirect = 4
    s.render.resolution_x, s.render.resolution_y, s.render.resolution_percentage = 1080, 1920, scale
    s.view_settings.view_transform = "AgX"
    s.view_settings.look = "AgX - Medium High Contrast"
    s.render.image_settings.file_format, s.render.image_settings.quality = "JPEG", 92
    if not str(out).endswith(".mp4"):
        pose(.3)
        s.render.filepath = str(Path(out).resolve())
        bpy.ops.render.render(write_still=True)
        return
    import subprocess
    import tempfile
    s.render.use_persistent_data = True
    n = int(LOOP_S * LOOP_FPS)
    with tempfile.TemporaryDirectory() as tmp:
        for f in range(n):
            pose(f / n)
            look(f / n)
            s.render.filepath = f"{tmp}/{f:03d}.jpg"
            bpy.ops.render.render(write_still=True)
        subprocess.run(["ffmpeg", "-nostdin", "-y", "-v", "error", "-framerate", str(LOOP_FPS), "-i", f"{tmp}/%03d.jpg", "-vf",
                        "scale=trunc(iw/2)*2:trunc(ih/2)*2", "-c:v", "libx264", "-crf", "17",
                        "-preset", "slow", "-pix_fmt", "yuv420p", str(Path(out).resolve())], check=True)


if __name__ == "__main__":
    sys.modules["mini"] = sys.modules["__main__"]
    import items
    SCENES.update(items.SCENES)
    a = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    a.add_argument("scene", choices=sorted(SCENES))
    a.add_argument("out")
    a.add_argument("--samples", type=int, default=96)
    a.add_argument("--scale", type=int, default=100)
    q = a.parse_args(sys.argv[1:])
    render(q.scene, q.out, q.samples, q.scale)
