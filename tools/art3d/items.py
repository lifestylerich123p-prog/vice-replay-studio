"""Small things to put in a scene: each builds itself around 0,0,0, about 2 units wide. All our own shapes, no real makes."""
import math

from mini import MOVES, moves, wave, glows, CYAN, GOLD, PINK, VIOLET, ball, base, box, cyl, lamp, mat, mesh, palm, ring, text, balloon  # noqa: F401
import bpy

SKIN = "#c98b62"


def group(fn, x=0, y=0, z=0, s=1.0, turn=0, **k):
    """Build fn() and move, size and turn all of it together."""
    old = set(bpy.data.objects)
    fn(**k)
    e = bpy.data.objects.new("g", None)
    bpy.context.collection.objects.link(e)
    for o in set(bpy.data.objects) - old - {e}:
        if o.parent is None:
            o.parent = e
    e.location, e.scale, e.rotation_euler = (x, y, z), (s, s, s), (0, 0, math.radians(turn))
    return e


def car(color=PINK, bow=False, tag=None):
    """A low toy sports car, nose to the left (-x). No real model."""
    paint, dark = mat(color, .22, coat=1), mat("#120c22", .15, coat=.6)
    side = [(-1.95, .3), (-1.9, .5), (-1.0, .68), (.95, .74), (1.85, .74), (1.95, .42), (1.85, .24), (-1.8, .24)]
    top = [(-.75, .68), (-.12, 1.1), (.62, 1.12), (1.35, .74)]
    for pts, w, m, b in ((side, .92, paint, .09), (top, .72, dark, .05)):
        n = len(pts)
        v = [(x, -w, z) for x, z in pts] + [(x, w, z) for x, z in pts]
        mesh(v, [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))] + [(i, i + n, (i + 1) % n + n, (i + 1) % n) for i in range(n)], m, b)
    box(.25, 0, 1.09, .72, 1.3, .06, paint, .03)
    for x in (-1.2, 1.2):
        for y in (-.86, .86):
            cyl(x, y, .14, .33, .22, mat("#17131f", .7), bevel=.04, rot=(90, 0, 0)).location = (x, y, .33)
            cyl(x, y * 1.12, .2, .19, .06, mat("#e6e2f5", .25, metal=.9), bevel=.01, rot=(90, 0, 0), seg=24).location = (x, y * 1.12, .33)
    for y in (-.58, .58):
        box(-1.93, y, .44, .08, .36, .08, mat("#fff3c8", .3, glow=4), .02)
        box(1.93, y, .52, .06, .5, .1, mat("#ff2030", .3, glow=3), .02)
    for y in (-.6, .6):
        box(1.62, y, .74, .1, .08, .22, paint, .02)
    box(1.66, 0, .95, .34, 1.5, .05, paint, .02)
    if bow:
        red = mat("#ffd23f", .35, coat=.6)
        box(.2, 0, 1.13, .2, 1.36, .04, red, .01)
        box(-1.2, -.94, .3, .0001, .0001, .0001, red, 0)
        for s in (-1, 1):
            ring(.2, s * .34, 1.38, .26, .075, red, rot=(0, 90, 0), scale=(.8, 1.35, 1))
        ball(.2, 0, 1.3, .14, red)
    if tag:
        cyl(-.2, -1.35, 0, .035, 1.55, mat("#d8d0ee", .4, metal=.6), seg=12)
        box(-.2, -1.35, 1.45, 1.35, .08, .75, mat("#140a28", .5), .05)
        text(tag, -.2, -1.41, 1.83, .58, mat("#3dffb0", .4, glow=1.3), .008)


def bigfoot():
    fur, face = mat("#7a4a2c", 1), mat("#c79a74", .8)
    ball(0, 0, 1.25, .62, fur, scale=(1, .75, 1.15))
    ball(0, -.02, 2.12, .42, fur, scale=(1, .9, 1.08))
    ball(0, -.3, 2.07, .27, face, scale=(1, .5, 1.05))
    for s in (-1, 1):
        ball(s * .1, -.43, 2.14, .042, mat("#120a18", .2, coat=1))
        ball(s * .3, -.05, .42, .25, fur, scale=(1, 1, 1.75))
        ball(s * .32, -.24, .1, .24, fur, scale=(1, 1.7, .5))
    ball(-.68, -.02, 1.05, .2, fur, scale=(1, 1, 2.9), rot=(0, 14, 0))
    def arm():
        ball(.78, -.02, 1.82, .2, fur, scale=(1, 1, 2.7), rot=(0, 32, 0))
        ball(1.08, -.05, 2.32, .2, face)
    moves(arm, (.52, -.02, 1.45), lambda t: {"rot": (0, 17 * wave(t, 3), 0)})             # waving
    box(0, -.445, 1.93, .16, .03, .03, mat("#5a2a22", .6), .01)
    for x, y, h in ((-1.05, .55, 1.9), (1.15, .75, 1.6)):
        cyl(x, y, 0, .09, .5, mat("#6a4632", .9), seg=12)
        for k in range(3):
            cyl(x, y, .4 + k * h * .24, .5 - k * .12, h * .42, mat("#1f7a55", .9), r2=0, seg=20)


def crab():
    red, eye = mat("#ff4a2e", .35, coat=.6), mat("#120a18", .2, coat=1)
    ball(0, 0, .85, .8, red, scale=(1.25, .9, .72))
    ball(0, -.42, .72, .5, mat("#ffb48a", .5), scale=(1.4, .7, .55))
    for s in (-1, 1):
        cyl(s * .28, -.35, 1.25, .05, .42, red, seg=16)
        ball(s * .28, -.38, 1.74, .17, mat("#ffffff", .3, coat=1))
        ball(s * .27, -.52, 1.75, .085, eye)
        for k in range(3):
            ball(s * (.95 + .1 * k), .25 - k * .28, .42, .1, red, scale=(3.1, 1, 1), rot=(0, s * 38, s * (k - 1) * 22))
        def claw():
            ball(s * 1.15, -.5, 1.05, .15, red, scale=(2, 1, 1), rot=(0, -s * 40, 0))
            ball(s * 1.45, -.62, 1.55, .36, red, scale=(.85, .6, 1.15), rot=(0, s * 12, 0))
            cyl(s * 1.36, -.62, 1.78, .16, .5, red, r2=.02, rot=(0, -s * 10, 0), seg=20)
            moves(lambda: cyl(s * 1.66, -.62, 1.74, .12, .44, red, r2=.02, rot=(0, s * 14, 0), seg=20), (s * 1.6, -.62, 1.74),
                  lambda t, s=s: {"rot": (0, -s * (12 + 12 * wave(t, 3)), 0)})
        moves(claw, (s * .95, -.45, .9), lambda t, s=s: {"rot": (0, s * 9 * wave(t, 1, .25 * s), 0)})


def jetski_dog():
    hull, white = mat(CYAN, .25, coat=1), mat("#f6f0ff", .3, coat=.6)
    box(0, 0, -.02, 3.4, 2.3, .16, mat("#1f6fd8", .08, coat=1), .08)
    def ride():
        v = [(-1.55, 0, .62), (-1.0, -.42, .2), (1.25, -.45, .2), (1.35, -.45, .62), (-.9, -.45, .68), (-1.0, .42, .2), (1.25, .45, .2), (1.35, .45, .62), (-.9, .45, .68)]
        mesh(v, [(0, 1, 4), (1, 2, 3, 4), (0, 8, 5), (5, 8, 7, 6), (0, 4, 8), (4, 3, 7, 8), (2, 6, 7, 3), (1, 5, 6, 2), (0, 5, 1)], hull, .06)
        box(.55, 0, .62, 1.35, .5, .3, mat("#2a1650", .5), .1)
        box(-.5, 0, .62, .5, .56, .38, white, .12)
        cyl(-.42, 0, .9, .045, .4, mat("#17131f", .5), seg=12, rot=(0, 18, 0))
        cyl(-.36, 0, 1.0, .04, 1.0, mat("#17131f", .5), seg=12, rot=(90, 0, 0)).location = (-.34, 0, 1.3)
        tan, brown, eye = mat("#e8a552", .8), mat("#8a5426", .8), mat("#120a18", .2, coat=1)
        ball(.42, 0, 1.28, .34, tan, scale=(1, .9, 1.3), rot=(0, -10, 0))                     # the dog, sitting
        ball(.24, 0, 1.92, .33, tan)
        ball(-.06, 0, 1.82, .17, mat("#fff0dc", .8), scale=(1.25, .9, .8))
        ball(-.27, 0, 1.88, .065, eye)
        for s in (-1, 1):
            ball(-.02, s * .15, 2.02, .048, eye)
            ball(.32, s * .3, 1.95, .13, brown, scale=(.75, .45, 1.6), rot=(-s * 16, 0, 0))
            ball(.02, s * .2, 1.2, .09, tan, scale=(3.2, .9, .9), rot=(0, 24, 0))
            ball(.62, s * .24, .98, .2, tan, scale=(1.5, .7, .8))
        ball(.85, 0, 1.12, .075, brown, scale=(3, 1, 1), rot=(0, -45, 0))
        ring(.3, 0, 1.62, .23, .04, mat(PINK, .4), rot=(0, -10, 0))
    moves(ride, (0, 0, .2), lambda t: {"loc": (0, 0, .05 + .06 * wave(t, 2)), "rot": (0, 3.5 * wave(t, 2, .2), 0)})
    for i in range(7):
        ball(1.45 + .1 * (i % 3), -.42 + i * .14, .18 + .06 * (i % 2), .12, mat("#eef8ff", .5))


def slots():
    body, gold = mat("#d81e5b", .3, coat=.8), mat(GOLD, .28, metal=1)
    box(0, 0, 0, 1.4, 1.0, .85, body, .06)
    box(0, .1, .85, 1.4, .8, 1.2, body, .06)
    box(0, -.32, .8, 1.3, .5, .1, gold, .03)
    box(0, -.31, 1.08, 1.12, .04, .72, mat("#fff6e6", .4), .02)
    for i, (s, c) in enumerate((("7", "#d81e3a"), ("$", "#1f9f5a"), ("7", "#d81e3a"))):
        text(s, -.36 + i * .36, -.35, 1.44, .5, mat(c, .4), .01)
        if i:
            box(-.54 + i * .36, -.34, 1.08, .025, .03, .72, gold, 0)
    cyl(0, .1, 2.05, .62, .18, gold, rot=(90, 0, 0), seg=48).location = (0, .1, 2.15)
    ball(0, -.02, 2.18, .3, glows(mat("#ffd23f", .4, glow=2), lambda t: 1 + .8 * wave(t, 3)), scale=(1, .5, 1))

    def lever():
        cyl(.8, -.05, 1.1, .05, .75, mat("#e6e2f5", .25, metal=.9), seg=14)
        ball(.8, -.05, 1.95, .13, mat("#ff2030", .25, coat=1))
    moves(lever, (.8, -.05, 1.1), lambda t: {"rot": (38 * max(0, wave(t)), 0, 0)})
    box(0, -.54, .16, .9, .1, .3, mat("#2a1030", .5), .03)
    for i in range(6):
        cyl(-.35 + i * .13, -.72 - .05 * (i % 2), .0 + .05 * (i % 3), .1, .035, gold, seg=20)


def house():
    box(0, 0, 0, 1.9, 1.4, 1.15, mat("#ffd9a8", .7), .03)
    mesh([(-1.15, -.95, 1.1), (1.15, -.95, 1.1), (1.15, .95, 1.1), (-1.15, .95, 1.1), (-1.15, 0, 1.95), (1.15, 0, 1.95)],
         [(0, 1, 5, 4), (2, 3, 4, 5), (0, 4, 3), (1, 2, 5), (3, 2, 1, 0)], mat("#d8465e", .6), .03)
    box(0, -.72, 0, .42, .05, .8, mat("#3b1f63", .5), .02)
    for s in (-1, 1):
        box(s * .62, -.72, .42, .4, .05, .42, mat("#ffb14d", .5, glow=3), .02)
    cyl(1.25, -1.0, 0, .035, .85, mat("#f6f0ff", .5), seg=12)
    box(1.0, -1.0, .72, .72, .06, .42, mat("#f6f0ff", .5), .03)
    text("SALE", 1.0, -1.05, .93, .27, mat("#d31f35", .5), .004)


def dealer():
    group(car, s=.62, z=.12, color=CYAN)
    cyl(0, 0, 0, 1.35, .12, mat("#e6e2f5", .3, metal=.5), bevel=.03, seg=64)
    box(0, .95, 0, 2.6, .1, 1.9, mat("#2a1650", .5), .04)
    text("CARS", 0, .87, 1.45, .62, mat("#ff2f97", .4, glow=1.4), .01)


def watch():
    gold, face = mat(GOLD, .22, metal=1), mat("#160d30", .25, coat=.8)
    box(0, .1, 0, 1.5, 1.1, .3, mat("#2a1650", .6), .08)
    ball(0, .25, .8, .5, mat("#4a2a7c", .8), scale=(1.5, 1, .9))
    for k in range(9):
        for s in (-1, 1):
            a = .55 + k * .2
            box(0, .25 - math.cos(a) * .72 + (0 if s == 1 else 0), 1.1 + s * (.42 + math.sin(a) * .32) - .08, .5 - .02 * k, .1, .13, gold, .03)
    cyl(0, -.42, 1.1, .56, .16, gold, bevel=.03, rot=(90, 0, 0), seg=64).location = (0, -.5, 1.1)
    cyl(0, -.6, 1.1, .46, .03, face, rot=(90, 0, 0), seg=64).location = (0, -.6, 1.1)
    for h in range(12):
        a = math.radians(30 * h)
        box(.38 * math.sin(a), -.62, 1.1 + .38 * math.cos(a) - .03, .035, .02, .06, mat("#fff6e6", .4, glow=.6), 0)
    box(-.07, -.635, 1.1, .035, .015, .27, mat("#fff6e6", .4, glow=.6), 0, rot=(0, -28, 0))
    box(.13, -.635, 1.1, .03, .015, .3, mat("#fff6e6", .4, glow=.6), 0, rot=(0, 50, 0))
    cyl(.6, -.5, 1.07, .07, .09, gold, rot=(0, 90, 0), seg=16)


def atm():
    body, dark = mat("#3f7bff", .35, coat=.5), mat("#140a28", .4)
    box(0, 0, 0, 1.25, .95, 2.2, body, .07, rot=(0, 0, 0))
    box(0, -.45, 1.74, 1.25, .12, .4, dark, .03)
    text("ATM", 0, -.53, 1.94, .36, mat("#3dffb0", .4, glow=1.4), .006)
    box(0, -.47, 1.08, .85, .06, .5, mat("#7fd4ff", .3, glow=1.6), .03)
    box(0, -.62, .78, .95, .38, .1, mat("#d8d0ee", .4), .03)
    for i in range(9):
        box(-.2 + (i % 3) * .14, -.7 + (i // 3) * .11, .88, .09, .07, .03, dark, .005)
    box(0, -.48, .42, .7, .05, .12, dark, .01)
    box(.05, -.62, .45, .5, .3, .03, mat("#3fbf7f", .6), 0, rot=(12, 0, 6))
    hook = mat("#e6e2f5", .25, metal=.9)                                                 # winch cable round it
    for z in (1.45, 1.52):
        box(0, -.02, z, 1.32, 1.03, .045, hook, .01)
    for i in range(7):
        ring(.72 + i * .15, -.1, 1.5 + i * .045, .085, .026, hook, rot=(90 if i % 2 else 0, 0, 0), scale=(1.25, 1, 1))


def gym():
    steel, pad = mat("#d8d6ee", .25, metal=.9), mat(PINK, .5)
    box(0, 0, .55, .62, 2.0, .16, pad, .06)
    for y in (-.8, .8):
        box(0, y, 0, .5, .1, .56, steel, .02)
    for s in (-1, 1):
        cyl(s * .55, .75, 0, .05, 1.35, steel, seg=16)
        for k, r in enumerate((.44, .36, .26)):
            cyl(0, 0, 0, r, .11, mat(("#1c1430", CYAN, "#ffb01f")[k], .45), bevel=.02, rot=(0, 90, 0)).location = (s * (.95 + k * .13), .7, 1.4)
    cyl(0, 0, 0, .035, 2.8, steel, rot=(0, 90, 0), seg=16).location = (0, .7, 1.4)
    for i, x in enumerate((-1.2, 1.25)):
        for s in (-1, 1):
            ball(x + s * .26, -.9, .2, .19, mat("#1c1430", .5))
        cyl(0, 0, 0, .05, .5, steel, rot=(0, 90, 0), seg=14).location = (x, -.9, .2)


def garage(code=False):
    """A one-car garage: open with the pink car inside, or shut with a keypad that keeps its code to itself."""
    wall, trim = mat("#5a3d9c", .8), mat("#f2e7ff", .5)
    for s in (-1, 1):
        box(s * 2.45, .05, 0, .3, 3.1, 2.6, wall, .02)
    box(0, 1.55, 0, 5.2, .15, 2.6, wall, .02)
    box(0, -1.45, 2.0, 5.2, .3, .85, wall, .03)
    if not code:
        for i in range(3):
            box(-1.5 + i * 1.5, 1.4, 1.5 - .2 * (i == 1), .9, .1, .06, trim, .01)
            for k in range(3):
                box(-1.8 + i * 1.5 + k * .28, 1.38, 1.56 - .2 * (i == 1), .18, .12, .22 + .06 * (k % 2), mat((CYAN, "#ffb01f", PINK)[(i + k) % 3], .5), .01)
        group(car, x=0, y=-.1, s=.98, turn=26, color=PINK)
        box(0, 0, 2.62, 1.8, .16, .05, mat("#fff0cf", .5, glow=6), 0)
        lamp(0, -.4, 2.5, 120, "#ffe2c4", 1.4, (0, 0, 0))
    else:
        for i in range(9):
            box(0, -1.4, .02 + i * .225, 4.55, .08, .2, mat("#c9c3e6", .35, metal=.5), .02)
        group(keypad, x=2.45, y=-1.72, z=.85, s=.62)
    text("GARAGE", 0, -1.62, 2.43, .58, mat("#ff2f97", .4, glow=1.4), .008)


def keypad(code="? ? ?"):
    box(0, 0, 0, 1.0, .16, 1.5, mat("#140a28", .4), .06)
    box(0, -.09, 1.08, .8, .04, .3, mat("#0d3b30", .3), .02)
    text(code, 0, -.12, 1.23, .24, mat("#3dffb0", .4, glow=1.8), .004)
    for i in range(9):
        box(-.26 + (i % 3) * .26, -.09, .74 - (i // 3) * .27, .2, .06, .2, mat("#ffd23f", .4, glow=.5), .03)


def shed_door(code):
    """The side door of a wooden shed, with its keypad: the answer is on the little screen."""
    wood, dark = mat("#7a4a2c", .8), mat("#4a2a1c", .8)
    for i in range(7):
        box(-1.8 + i * .6, .3, 0, .57, .2, 3.1, wood if i % 2 else mat("#8a5634", .8), .02)
    box(0, .3, 3.05, 4.5, .9, .18, dark, .03)
    box(-.75, .14, 0, 1.75, .12, 2.55, dark, .02)
    box(-.75, .06, .06, 1.5, .1, 2.4, mat("#3f8f8a", .6), .03)
    ball(-.2, -.06, 1.15, .1, mat("#ffd23f", .3, metal=.7))
    group(keypad, x=1.15, y=.1, z=.75, s=1.15, code=code)
    lamp(1.2, -2.6, 2.6, 60, "#ffe2c4", 1.0, (1.1, 0, 1.4))


def dock_safe(code):
    """A tall safe on a wooden dock, water around it, the code on its screen."""
    for i in range(9):
        box(-1.9 + i * .475, 0, 0, .45, 3.4, .16, mat("#8a5634" if i % 2 else "#7a4a2c", .8), .02)
    for x in (-1.9, 1.9):
        cyl(x, -1.5, -.3, .13, 1.0, mat("#5a3520", .8), bevel=.03)
        cyl(x, -1.5, .5, .15, .1, mat("#f2e7ff", .6), bevel=.02)
    steel, edge = mat("#3a4f6e", .35, metal=.6), mat("#22304a", .4, metal=.5)
    box(0, .1, .16, 2.1, 1.5, 2.75, edge, .08)
    box(0, -.68, .3, 1.8, .14, 2.47, steel, .06)
    for z in (.65, 2.2):
        cyl(-.98, -.7, z, .08, .34, mat("#ffd23f", .3, metal=.7), bevel=.01)
    group(keypad, x=.32, y=-.8, z=1.3, s=.78, code=code)
    ring(-.42, -.86, 1.0, .25, .045, mat("#ffd23f", .3, metal=.7), rot=(90, 0, 0))
    for a in (0, 60, 120):
        box(-.42, -.86, .975, .5, .05, .05, mat("#ffd23f", .3, metal=.7), .01, rot=(0, a, 0))
    box(1.95, 1.2, .16, .12, .12, 2.3, mat("#5a3520", .8), .01)
    box(1.95, 1.08, 1.9, 1.2, .1, .6, mat("#ffd23f", .5), .03)
    text("DOCK", 1.98, 1.01, 2.2, .4, mat("#1b0b3a", .5), .008)
    lamp(.3, -3, 3, 90, "#ffe2c4", 1.2, (.2, 0, 1.6))


def wall_map(codes):
    """A made-up town map on a cork board (our own shapes, not the game's map): three pins, a code card under each."""
    box(0, .1, .1, 4.3, .16, 3.1, mat("#7a4a2c", .7), .05)
    box(0, 0, .22, 4.06, .08, 2.86, mat("#d9b98a", .9), .02)
    box(0, -.06, .36, 3.8, .04, 2.58, mat("#f6ecd6", .8), .02)
    box(-1.35, -.09, .36, 1.1, .03, 2.58, mat("#58b9dd", .6), .01)
    for x, z, w, h in ((-.2, .5, .5, .42), (.55, .5, .7, .42), (1.4, .5, .6, .42), (-.2, 2.3, .5, .5), (.55, 2.3, .7, .5), (1.4, 2.3, .6, .5)):
        box(x, -.09, z, w, .03, h, mat("#cfe3b4", .8), .01)
    pin_, ink = mat(PINK, .35, glow=.5), mat("#1b0b3a", .5)
    for (x, z), code in zip(((-.95, 2.3), (1.05, 1.98), (.1, 1.05)), codes):
        ball(x, -.28, z + .2, .13, pin_)
        cyl(x, -.18, z + .2, .025, .2, mat("#e8e0f5", .3, metal=.8), rot=(90, 0, 0), bevel=.005)
        box(x, -.14, z - .5, 1.55, .05, .64, mat("#fffdf5", .6), .02)
        text(code, x, -.175, z - .18, .56, ink, .006)


def loot():
    """A safe already opened (OK) and a car still standing there (?): the piece of loot people leave behind."""
    steel, edge, gold = mat("#3a4f6e", .35, metal=.6), mat("#22304a", .4, metal=.5), mat("#ffd23f", .3, metal=.7)
    box(-.75, 1.15, .02, 1.7, 1.2, 1.9, edge, .07)
    box(-.75, .52, .14, 1.45, .12, 1.66, steel, .05)
    ring(-1.05, .4, .95, .24, .045, gold, rot=(90, 0, 0))
    for a in (0, 60, 120):
        box(-1.05, .4, .925, .48, .05, .05, gold, .01, rot=(0, a, 0))
    for (x, y, z, word, col) in ((-.45, .38, 1.15, "OK", "#3dffb0"), (.95, .45, 1.75, "?", "#ffd23f")):
        box(x, y, z - .05, .78 if word == "OK" else 1.0, .08, .62 if word == "OK" else 1.0, mat("#140a28", .5), .05)
        text(word, x, y - .06, z + (.26 if word == "OK" else .45), .44 if word == "OK" else .86, mat(col, .4, glow=1.3), .008)
    cyl(.95, .5, 0, .035, 1.75, mat("#d8d0ee", .4, metal=.6), seg=12)
    group(car, x=.25, y=-.85, s=.82, turn=14, color="#ff8a1f")


def pool():
    """A pool table under a neon strip, with the cue rack on the wall behind it."""
    wood, cloth, dark = mat("#7a3d1e", .45, coat=.4), mat("#12a07a", .85), mat("#120a20", .6)
    cue, tip = mat("#f0c987", .4, coat=.4), mat("#2a1840", .5)
    box(0, 1.75, 0, 4.3, .12, 2.75, mat("#3b2468", .8), .04)
    box(-1.05, 1.64, 1.0, 1.35, .1, .14, wood, .03)
    box(-1.05, 1.64, 1.95, 1.35, .1, .14, wood, .03)
    for k in range(4):
        x = -1.5 + .3 * k
        cyl(x, 1.55, .82, .045, .75, tip, seg=16)
        cyl(x, 1.55, 1.57, .035, .85, cue, r2=.022, seg=16)
    box(.95, 1.62, 1.55, 1.5, .1, .62, dark, .04)
    text("8", .95, 1.55, 1.86, .5, mat(PINK, .4, glow=1.6), .01)
    for x in (-1.35, 1.35):
        for y in (-.95, .35):
            box(x, y, 0, .24, .24, .62, wood, .04)
    box(0, -.3, .58, 3.3, 1.9, .26, wood, .06)
    box(0, -.3, .8, 2.86, 1.46, .06, cloth, .01)
    for x in (-1.4, 0, 1.4):
        for y in (-1.0, .4):
            cyl(x, y, .825, .125, .05, dark, seg=32)
    balls = ("#ffd23f", "#ff3b3b", "#3f7bff", "#ff8a1f", "#a04bff", "#1a1a1a")
    for i, (r, c) in enumerate(((0, 0), (1, -.5), (1, .5), (2, -1), (2, 1), (2, 0))):
        ball(.45 + r * .19, -.3 + c * .21, .965, .105, mat(balls[i], .15, coat=.8))
    ball(-.55, -.42, .965, .105, mat("#ffffff", .15, coat=.8))
    stick = cyl(-1.45, -.62, 1.02, .035, 1.55, cue, r2=.018, rot=(0, 84, 12), seg=16)
    stick.location = (-1.5, -.63, 1.06)


def bet():
    """A street bet: a pile of bills with $1,000 on the front, and a folded martial-arts belt beside it."""
    bill, band, belt = mat("#2f9e5f", .7), mat("#fff3c8", .6), mat("#15101f", .7)
    for i, (x, y, n) in enumerate(((-.95, .35, 5), (.05, .45, 8), (1.0, .3, 4))):
        for k in range(n):
            box(x + .03 * ((k * 5) % 3 - 1), y, k * .17, .92, .5, .15, bill, .02, rot=(0, 0, 3 * ((k * 7) % 3 - 1)))
            box(x + .03 * ((k * 5) % 3 - 1), y, k * .17 - .004, .2, .52, .16, band, .01)
    box(0, -.5, .05, 2.5, .14, .95, mat("#140a28", .5), .06)
    text("$1,000", 0, -.6, .52, .8, mat(GOLD, .4, glow=1.5), .02)
    for k in range(3):
        ring(1.45, -.75, .09 + .15 * k, .3 - .03 * k, .075, belt, rot=(0, 0, 0), scale=(1.25, .8, 1))
    box(1.45, -1.02, .05, .55, .05, .16, mat("#d8203a", .6), .01)


def two_places():
    """A strip of beach with two map pins that both say "?": two sources, two places. Not a real map."""
    box(0, -1.55, .0, 5.1, 2.0, .05, mat("#2fa7c9", .2, coat=.8), .02)
    box(0, -.52, .02, 5.1, .1, .05, mat("#f4fbff", .5), .03)
    palm(-2.05, 1.5, 2.5, .3, 3)
    palm(2.1, 1.6, 2.2, .35, 5)
    for x, y, col in ((-1.0, .35, PINK), (1.0, .35, "#16c9b6")):
        m = mat(col, .35, coat=.5, glow=.25)
        cyl(x, y, .08, .02, 1.15, m, r2=.52, seg=48)
        ball(x, y, 1.45, .62, m)
        cyl(x, y - .63, 1.45 - .03, .42, .06, mat("#fffdf5", .6), rot=(90, 0, 0), seg=48)
        text("?", x, y - .7, 1.45, .72, mat("#1b0b3a", .5), .012)


def console(x=0, y=0, s=1.0, color="#f4f1fb", feet=True):
    """A made-up white games console lying flat: no real model, no logo."""
    def one():
        box(0, 0, .16, 2.3, 1.3, .2, mat(color, .35, coat=.5), .09)
        box(0, 0, .35, 2.2, 1.24, .1, mat("#17122a", .3, coat=.6), .03)
        box(0, 0, .44, 2.3, 1.3, .2, mat(color, .35, coat=.5), .09)
        box(0, -.63, .375, 1.9, .02, .035, mat("#54c8ff", .4, glow=4), .005)
        if feet:
            for k in (-.75, .75):
                box(k, 0, 0, .3, 1.0, .18, mat(CYAN, .4, glow=.5), .03)
    group(one, x=x, y=y, s=s)


def controller(x=0, y=0, z=0, s=1.0, color="#f4f1fb"):
    """A made-up gamepad, lying flat and tipped to the viewer."""
    def one():
        body, dark = mat(color, .4, coat=.5), mat("#17122a", .4)
        box(0, 0, .1, 1.3, .62, .22, body, .1)
        for k in (-1, 1):
            ball(k * .62, -.18, .2, .32, body, scale=(.8, 1.25, .5))
            cyl(k * .28, -.16, .3, .13, .1, dark, bevel=.02, seg=32)
        box(0, .12, .31, .5, .28, .03, mat("#54c8ff", .4, glow=1.6), .02)
        for a, (dx, dy) in enumerate(((0, .12), (.12, 0), (0, -.12), (-.12, 0))):
            cyl(.62 + dx, .08 + dy, .33, .05, .05, mat((PINK, CYAN, GOLD, VIOLET)[a], .4, glow=1), seg=20)
        box(-.62, .08, .33, .3, .09, .04, dark, .01)
        box(-.62, .08, .33, .09, .3, .04, dark, .01)
    group(one, x=x, y=y, z=z, s=s)


def screen(draw, w=3.3, h=1.95):
    """A TV on a stand; draw(face) puts the picture on it (face = the y just in front of the glass)."""
    dark = mat("#120a20", .35, coat=.6)
    box(0, .2, 0, 1.3, .7, .07, dark, .03)
    box(0, .25, .05, .2, .12, .4, dark, .02)
    box(0, .2, .38, w, .14, h, dark, .05)
    box(0, .12, .46, w - .16, .02, h - .16, mat("#2a1a6b", .5, glow=.35), .02)
    draw(.1)


def newps():
    """First day: the console on its feet, its open box behind, a gamepad in front, step 1 on a sign."""
    card = mat("#c98a4b", .8)
    box(-.1, 1.15, 0, 2.7, .9, 1.25, card, .03)
    for k, r in ((-1, 38), (1, -38)):
        box(-.1 + k * 1.58, 1.15, 1.32, .75, .9, .05, card, .01, rot=(0, r, 0))
    console(0, .05)
    controller(.15, -1.05, 0, .72)
    box(1.55, .75, 1.3, .8, .08, .8, mat("#140a28", .5), .06)
    cyl(1.55, .8, 0, .035, 1.4, mat("#d8d0ee", .4, metal=.6), seg=12)
    text("1", 1.55, .69, 1.7, .66, mat(GOLD, .4, glow=1.5), .01)


def updating():
    """A TV with a download arrow and a bar that fills."""
    def draw(f):
        arrow = mat(CYAN, .4, glow=2.2)
        moves(lambda: (box(0, f, 1.55, .26, .03, .46, arrow, .01),
                       mesh([(-.4, f - .015, 1.56), (.4, f - .015, 1.56), (0, f - .015, 1.12), (-.4, f + .015, 1.56), (.4, f + .015, 1.56), (0, f + .015, 1.12)],
                            [(0, 2, 1), (3, 4, 5), (0, 1, 4, 3), (1, 2, 5, 4), (2, 0, 3, 5)], arrow, 0)),
              (0, f, 1.5), lambda t: {"loc": (0, 0, .07 * wave(t, 2))})
        box(0, f, .78, 2.5, .03, .2, mat("#140a28", .5), .03)
        box(-.35, f - .02, .81, 1.74, .03, .14, mat(PINK, .4, glow=2), .03)
    screen(draw)
    controller(.2, -1.0, 0, .7)


def moving():
    """Two consoles, and blocks of saved data going from the grey one to the white one."""
    console(-1.3, .55, .78, "#6a628c", feet=False)
    console(1.3, .55, .78)
    for i, (x, z, c) in enumerate(((-.95, 1.25, PINK), (-.35, 1.62, GOLD), (.35, 1.62, CYAN), (.95, 1.25, VIOLET))):
        moves(lambda x=x, z=z, c=c: box(x, .3, z, .36, .36, .36, mat(c, .4, glow=.9, coat=.5), .05), (x, .3, z),
              lambda t, i=i: {"loc": (0, 0, .08 * wave(t, 2, .2 * i))})
    controller(0, -.95, 0, .72)


def nodisc():
    """An open game case: a paper code on one side, the disc place empty. Our own case, no cover art."""
    shell, paper = mat("#2b5fd8", .35, coat=.6), mat("#fff6e6", .7)
    for k, r in ((-1, 14), (1, -14)):
        box(k * .78, .1, .1, 1.45, .14, 2.05, shell, .05, rot=(0, 0, r))
    ring(-.78, -.04, 1.15, .5, .035, mat("#8fb4ff", .4, glow=.5), rot=(90, 0, 14))
    text("?", -.76, -.08, 1.15, .7, mat("#8fb4ff", .4, glow=.9), .01)
    box(.76, -.06, .42, 1.1, .03, 1.45, paper, .01, rot=(0, 0, -14))
    text("CODE", .745, -.095, 1.5, .5, mat("#c4106a", .7), .008, rot=(90, 0, -14))
    for i in range(3):
        box(.74, -.1, 1.12 - i * .22, .82, .03, .11, mat("#3b2468", .6), .01, rot=(0, 0, -14))


def sliders():
    """A TV showing three made-up sliders, each at another place."""
    def draw(f):
        for i, (p, c) in enumerate(((-.95, PINK), (-.95, CYAN), (.35, GOLD))):
            z = 1.84 - i * .46
            box(0, f, z, 2.3, .03, .09, mat("#140a28", .5), .02)
            moves(lambda p=p, c=c, z=z: cyl(p, f - .1, z + .045, .17, .1, mat(c, .35, glow=1.8), bevel=.02, rot=(90, 0, 0), seg=40), (p, f, z),
                  lambda t, i=i: {"loc": ((.12 + .12 * i) * (1 + wave(t, 1, .25 * i - .25)), 0, 0)})
    screen(draw)
    controller(.2, -1.0, 0, .7)


def blur_zero():
    """One slider pulled to 0, the car on the screen sharp."""
    def draw(f):
        group(car, x=.25, y=f - .28, z=1.15, s=.5, color=PINK)
        box(.2, f, .78, 1.9, .03, .1, mat("#140a28", .5), .02)
        cyl(-.75, f - .1, .83, .17, .1, mat(CYAN, .35, glow=1.8), bevel=.02, rot=(90, 0, 0), seg=40)
        text("0", -1.2, f - .02, .84, .46, mat(CYAN, .4, glow=1.6), .01)
    screen(draw)
    controller(.2, -1.0, 0, .7)


def hdr_screen():
    """A TV half night, half sun: the picture you match to your own screen."""
    def draw(f):
        box(-.78, f, .48, 1.52, .02, 1.75, mat("#0a0618", .5), .01)
        box(.78, f, .48, 1.52, .02, 1.75, mat("#ffb347", .5, glow=1.1), .01)
        ball(.78, f - .03, 1.5, .36, mat("#fff3c8", .4, glow=3), scale=(1, .12, 1))
        ball(-.78, f - .03, 1.5, .28, mat("#4a3a8c", .5, glow=.5), scale=(1, .12, 1))
        box(0, f - .03, .48, .05, .03, 1.75, mat("#ffffff", .4, glow=2), 0)
    screen(draw)
    controller(.2, -1.0, 0, .7)


def machines():
    """Four screens in a row of two by two: a tick under two of them would give it away, so each only has its sign."""
    for i, (x, z, c) in enumerate(((-1.05, 1.5, "#3f7bff"), (1.05, 1.5, "#ff3b4e"), (-1.05, .1, "#8fb4ff"), (1.05, .1, "#3dbb5a"))):
        box(x, .3, z, 1.75, .14, 1.2, mat("#120a20", .35, coat=.6), .05)
        box(x, .22, z + .07, 1.6, .02, 1.06, mat(c, .5, glow=.55), .02)
        text("?", x, .16, z + .6, .85, mat("#ffffff", .4, glow=1.5), .01)
    controller(0, -.95, 0, .8)


def gift():
    box(0, 0, 0, 1.9, 1.7, 1.35, mat(PINK, .4, coat=.5), .06)
    box(0, 0, 1.3, 2.1, 1.9, .32, mat("#ff5cb0", .4, coat=.5), .06)
    gold = mat("#ffd23f", .35, coat=.6)
    box(0, 0, 0, .34, 1.93, 1.64, gold, .01)
    box(0, 0, 0, 2.13, .34, 1.64, gold, .01)
    for s in (-1, 1):
        ring(s * .42, 0, 1.92, .34, .1, gold, rot=(90, 0, 0), scale=(1.25, .85, 1))
    ball(0, 0, 1.78, .18, gold)


def coins(label="$0"):
    gold = mat(GOLD, .25, metal=1)
    for i, (x, y, n) in enumerate(((-1.0, .25, 3), (1.0, .3, 5), (0, .5, 7))):
        for k in range(n):
            cyl(x + .03 * ((k * 7) % 3 - 1), y, k * .13, .42, .11, gold, bevel=.02, seg=48)
    cyl(0, 0, 0, .95, .2, gold, bevel=.04, rot=(90, 0, 0), seg=96).location = (0, -.5, 1.0)
    text(label, 0, -.62, 1.0, .85, mat("#fff3c8", .4, glow=.9), .02)


GRID = {"pick-fake": (bigfoot, slots, crab, jetski_dog), "pick-true": (house, dealer, watch, atm)}


def hourglass():
    """Sand runs down, then it turns over: a loop."""
    gold, sand = mat(GOLD, .28, metal=1), mat("#ff4fa3", .7, glow=.55)

    def body():
        for z in (0, 2.5):
            cyl(0, 0, z, .95, .16, gold, bevel=.05, seg=96)
        for k in range(3):
            a = math.radians(90 + 120 * k)
            cyl(.8 * math.cos(a), .8 * math.sin(a), .1, .06, 2.45, gold, seg=20)
        glass = mat("#e9f6ff", .03, glass=.95)
        cyl(0, 0, .18, .66, 1.12, glass, r2=.09, seg=64)
        cyl(0, 0, 1.36, .09, 1.12, glass, r2=.66, seg=64)

    def full(t):                       # share of the sand that is still on top
        return max(.05, 1 - t / .78)
    turn = lambda t: 180 * (0 if t < .82 else (1 - math.cos(math.pi * (t - .82) / .18)) / 2)
    e = bpy.data.objects.new("turn", None)                       # frame and sand turn together
    bpy.context.collection.objects.link(e)
    old = set(bpy.data.objects)
    moves(body, (0, 0, 1.33), lambda t: {})
    moves(lambda: cyl(0, 0, 1.4, .07, .85, sand, r2=.5, seg=64), (0, 0, 1.4), lambda t: {"size": full(t) ** .5})
    moves(lambda: cyl(0, 0, .2, .56, .8, sand, r2=.06, seg=64), (0, 0, .2), lambda t: {"size": max(.05, 1 - full(t)) ** .5})
    moves(lambda: cyl(0, 0, .3, .022, 1.1, sand, seg=12), (0, 0, .3), lambda t: {"size": 1 if t < .78 else .01})
    mine = {o for o in set(bpy.data.objects) - old if o.parent is None}
    for i, (o, at, how) in enumerate(MOVES):
        if o in mine:                                             # measured from the middle, where it turns
            MOVES[i] = (o, (at[0], at[1], at[2] - 1.33), how)
            o.parent, o.location = e, MOVES[i][1]
    hop = lambda t: .42 * math.sin(math.pi * (t - .82) / .18) if t > .82 else 0
    MOVES.append((e, (0, 0, 1.33), lambda t: {"rot": (0, turn(t), 0), "loc": (0, 0, hop(t))}))
    e.location = (0, 0, 1.33)


def flag(x, y, z, size=1.0):
    cyl(x, y, 0, .035, z + .7 * size, mat("#d8d0ee", .4, metal=.6), seg=16)

    def cloth():
        for i in range(6):
            for k in range(4):
                box(x + .1 * size + i * .19 * size, y, z + k * .17 * size - .02, .19 * size, .02, .17 * size, mat("#ffffff" if (i + k) % 2 else "#140a28", .7), 0)
    moves(cloth, (x, y, z + .3), lambda t: {"rot": (4 * wave(t, 2), 0, 20 * wave(t, 2, .1))})


def race():
    box(0, 0, 0, 4.9, 2.7, .02, mat("#33304a", .9), 0)
    for i in range(5):
        box(-2.0 + i, 0, .02, .5, .06, .012, mat("#ffe9a8", .6), 0)
    for i in range(10):
        box(-2.2 + .2 * (i % 2), -1.25 + (i // 2) * .5, .02, .2, .5, .012, mat("#ffffff", .6), 0)
    for y, c, k in ((-.68, CYAN, 0), (.72, PINK, .5)):
        moves(lambda: group(car, x=.35, y=y, z=.02, s=.62, color=c), (0, 0, 0), lambda t, k=k: {"loc": (.42 * wave(t, 1, k), 0, .012 * wave(t, 8))})
    flag(-2.2, 1.25, 1.5)


def message():
    """A phone that gets a message."""
    dark = mat("#140a28", .35, coat=.6)

    def phone():
        box(0, 0, .1, 1.25, .16, 2.35, dark, .09)
        box(0, -.085, .22, 1.1, .02, 2.1, mat("#2b5fd8", .4, glow=.7), .03)
        for i, (w, c) in enumerate(((.8, "#ffffff"), (.6, "#ff8ac4"), (.72, "#ffffff"))):
            box(-.12 + .2 * (i % 2), -.11, 1.75 - i * .42, w, .02, .28, mat(c, .5, glow=.4), .03)
    moves(phone, (0, 0, .1), lambda t: {"rot": (0, 3.5 * wave(t, 10) * (1 if t < .3 else 0), 0)})
    moves(lambda: (ball(.72, -.12, 2.45, .27, mat(PINK, .3, glow=.5, coat=.6)), text("1", .72, -.4, 2.44, .36, mat("#ffffff", .4, glow=1.5), .01)),
          (.72, -.12, 2.45), lambda t: {"size": 1 + .16 * wave(t, 2)})


def crash():
    """A bad driver: a car against a lamp post, cones all over the place."""
    box(0, 0, 0, 4.4, 2.5, .02, mat("#33304a", .9), 0)
    moves(lambda: group(car, x=.25, y=0, z=.1, s=.78, color=GOLD), (1.4, 0, 0), lambda t: {"rot": (0, 1.4 * wave(t, 6), 0)})

    def post():
        cyl(-1.75, 0, 0, .07, 2.5, mat("#d8d0ee", .4, metal=.6), seg=20)
        box(-1.45, 0, 2.42, .75, .16, .1, mat("#d8d0ee", .4, metal=.6), .03)
        box(-1.25, 0, 2.36, .3, .13, .06, glows(mat("#fff0c0", .5, glow=7), lambda t: .2 if .3 < t < .36 or .42 < t < .5 or .8 < t < .84 else 1), .02)
    moves(post, (-1.75, 0, 0), lambda t: {"rot": (0, -13 + 1.6 * wave(t, 3), 0)})
    for x, y, r in ((-1.1, -1.0, 80), (.9, -1.05, 0), (1.7, .95, 0), (-.2, 1.05, -75)):
        def cone():
            cyl(x, y, .03, .2, .5, mat("#ff6a1f", .6), r2=.04, seg=32)
            cyl(x, y, .2, .15, .1, mat("#ffffff", .6), r2=.115, seg=32)
            box(x, y, 0, .48, .48, .04, mat("#ff6a1f", .6), .01)
        moves(cone, (x, y, .02), lambda t, r=r: {"rot": (0, r, 0), "loc": (0, 0, .14 if r else 0)})
        MOVES[-1][0].rotation_euler = (0, math.radians(r), 0)


def grid(name):
    """Four numbered miniatures, two by two, for "pick one" videos."""
    spots = ((-1.75, 1.65), (1.75, 1.65), (-1.75, -1.65), (1.75, -1.65))
    for i, ((x, z), fn) in enumerate(zip(spots, GRID[name])):
        cyl(x, 0, z - .3, 1.45, .3, mat(("#ff1f8e", "#00b8a8", "#ff9f1a", "#8a4be0")[i], .4, coat=.5), bevel=.06, seg=96)
        group(fn, x=x, y=0, z=z, s=.83 if fn is not dealer else .8, turn=0)
        cyl(0, 0, 0, .33, .1, mat("#140a28", .4), bevel=.02, rot=(90, 0, 0), seg=48).location = (x - 1.15, -1.25, z + .0)
        text(str(i + 1), x - 1.15, -1.33, z, .46, mat("#ffffff", .4, glow=1.2), .01)
    lamp(-5, -7, 8, 1700, "#fff0e0", 3, (0, 0, 1.5))
    lamp(6, -5, 3, 650, PINK, 3, (0, 0, 1.5))
    lamp(-6, -1, 2, 500, CYAN, 3, (0, 0, 1.5))
    lamp(0, 5, 7, 700, VIOLET, 3, (0, 0, 1.5))
    return dict(at=(0, 0, .95), dist=17.4, az=0, el=8, lens=62, shift=0)


def single(fn, floor="#4a2a7c", dist=10.2, z=1.15, az=-14, el=14, turn=0, size=4.2, s=1.0, **k):
    base(size, top=floor)
    group(fn, s=s, turn=turn, **k)
    lamp(-5, -6, 7, 1300, "#fff0e0", 3, (0, 0, 1))
    lamp(6, -4, 4, 600, PINK, 3, (0, 0, 1))
    lamp(-5, 2, 4, 420, CYAN, 3, (0, 0, 1))
    lamp(2, 5, 6, 600, VIOLET, 3, (0, 0, 1))
    return dict(at=(0, 0, z), dist=dist, az=az, el=el, lens=62, shift=0)


def calendar(day="4"):
    """A desk calendar that says one number, and a gamepad in front of it."""
    paper, red, dark = mat("#fffdf5", .6), mat(PINK, .4, glow=.5, coat=.4), mat("#1b0b3a", .5)

    def block():
        box(0, .25, .1, 2.5, .34, 2.35, paper, .07)
        box(0, .24, 1.95, 2.54, .38, .55, red, .07)
        for k in (-.7, 0, .7):
            ring(k, .24, 2.52, .15, .035, mat("#d8d0ee", .25, metal=1), rot=(0, 90, 0))
        text(day, 0, .055, 1.0, 2.3, dark, .02)
    moves(block, (0, .25, .1), lambda t: {"rot": (0, 3.2 * wave(t, 3) * (1 if t < .67 else 0), 0)})
    controller(.1, -1.05, 0, .8)


def three_games():
    """Three things for three games, not their art: a skateboard, a lightning bolt and a flashlight, each on a block."""
    for x, c in ((-1.45, CYAN), (0, GOLD), (1.45, PINK)):
        box(x, .1, 0, 1.2, 1.2, .5, mat(c, .4, glow=.35, coat=.5), .06)

    def board():
        box(-1.45, 0, .8, .56, .1, 1.45, mat("#ff6a1f", .4, coat=.6), .05)
        for z in (.78, 1.78):
            for k in (-.17, .17):
                cyl(-1.45 + k * 1.2, -.1, z + .15, .09, .09, mat("#fffdf5", .5), rot=(90, 0, 0), seg=24)
    moves(board, (-1.45, 0, 1.0), lambda t: {"loc": (0, 0, .07 * wave(t, 2))})
    pts = [(.12, 2.05), (-.42, 1.18), (-.06, 1.18), (-.22, .58), (.42, 1.48), (.06, 1.48), (.34, 2.05)]
    n = len(pts)
    moves(lambda: mesh([(x, -.08, z) for x, z in pts] + [(x, .12, z) for x, z in pts],
                       [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))] + [(i, i + n, (i + 1) % n + n, (i + 1) % n) for i in range(n)],
                       mat("#ffe45c", .35, glow=2.2), 0), (0, 0, 1.3), lambda t: {"loc": (0, 0, .07 * wave(t, 2, .33))})

    def torch():
        m = mat("#5c6b7a", .35, metal=.7)
        cyl(1.45, 0, .62, .17, .95, m, bevel=.02, seg=40)
        cyl(1.45, 0, 1.55, .18, .34, m, r2=.34, seg=40)
        cyl(1.45, 0, 1.89, .31, .04, mat("#fff3b0", .3, glow=8), seg=40)
    moves(torch, (1.45, 0, .62), lambda t: {"loc": (0, 0, .07 * wave(t, 2, .66))})


def handheld():
    """A made-up handheld console: a wide screen between two grips. No real model, no logo."""
    white, dark = mat("#f4f1fb", .35, coat=.5), mat("#17122a", .4)

    def unit():
        box(0, 0, .55, 2.5, .16, 1.5, dark, .08)
        box(0, -.09, .68, 2.28, .02, 1.24, mat("#2b5fd8", .35, glow=.9), .02)
        ball(-.25, -.12, 1.42, .3, mat("#ffd9a0", .4, glow=2), scale=(1, .08, 1))
        for i, (x, h) in enumerate(((-.95, .5), (-.6, .75), (.35, .62), (.7, .85), (1.0, .45))):
            box(x, -.11, .69, .26, .02, h, mat(("#5a2a8c", "#8a3bd1", "#c4106a", "#5a2a8c", "#8a3bd1")[i], .5, glow=.5), .01)
        for k in (-1, 1):
            box(k * 1.5, 0, .5, .52, .3, 1.6, white, .14)
            cyl(k * 1.5, -.2, 1.6 if k < 0 else 1.0, .13, .12, dark, rot=(90, 0, 0), seg=32)
        for a, (dx, dz) in enumerate(((0, .13), (.13, 0), (0, -.13), (-.13, 0))):
            cyl(1.5 + dx, -.14, 1.6 + dz, .055, .05, mat((PINK, CYAN, GOLD, VIOLET)[a], .4, glow=1), rot=(90, 0, 0), seg=20)
        box(-1.5, -.15, .97, .28, .04, .09, dark, .01)
        box(-1.5, -.15, .875, .09, .04, .28, dark, .01)
    moves(unit, (0, 0, .5), lambda t: {"rot": (0, 2.2 * wave(t), 0), "loc": (0, 0, .06 * wave(t, 2))})


def clearing():
    """An empty spot in the woods: paw prints that lead to a question mark, and no animal."""
    for x, y, h, r in ((-1.9, 1.5, 1.7, .7), (1.9, 1.5, 2.0, .75), (.2, 1.9, 1.5, .62), (-2.0, -.2, 1.1, .5)):
        cyl(x, y, 0, .1, .5, mat("#7a4a2a", .8), seg=20)
        cyl(x, y, .4, r, h * .6, mat("#1f8a5b", .8), r2=.12, seg=10)
        cyl(x, y, .4 + h * .36, r * .76, h * .6, mat("#27a56d", .8), r2=.02, seg=10)
    pad = mat("#1b0b3a", .8)
    for i in range(5):
        x, y = -1.15 + .42 * i, -1.5 + .44 * i + (.17 if i % 2 else 0)
        cyl(x, y, .02, .13, .02, pad, seg=28)
        for dx, dy in ((-.13, .15), (0, .21), (.13, .15)):
            cyl(x + dx, y + dy, .02, .052, .02, pad, seg=16)
    moves(lambda: text("?", .9, .55, 1.05, 1.9, mat("#ffe45c", .35, glow=1.6), .09), (.9, .55, 1.05),
          lambda t: {"loc": (0, 0, .08 * wave(t, 2)), "rot": (0, 0, 7 * wave(t))})


SCENES = {
    "handheld": lambda: single(handheld, "#5a2a8c", size=5.0, dist=8.6, z=.85, az=-12, el=10),
    "clearing": lambda: single(clearing, "#2c6b4f", size=5.2, dist=9.4, z=.8, az=-10, el=22),
    "calendar-4": lambda: single(calendar, "#5a2a8c", size=4.9, dist=8.8, z=.85, az=-12, el=12),
    "three-games": lambda: single(three_games, "#33304a", size=5.0, dist=8.0, z=.9, az=-8, el=12),
    "pick-fake": lambda: grid("pick-fake"), "pick-true": lambda: grid("pick-true"),
    "bigfoot": lambda: single(bigfoot, "#2c6b4f", turn=-8, z=.75), "crab": lambda: single(lambda: group(crab, z=-.27), "#e0b878", z=.2),
    "jetski-dog": lambda: single(jetski_dog, "#1f4fa8", turn=22, z=.4, dist=10.6), "slots": lambda: single(slots, "#7a1f4f", z=.7),
    "house": lambda: single(house, "#2c6b4f", z=.45), "dealer": lambda: single(dealer, z=.4, s=1.1), "watch": lambda: single(watch, z=.45, s=1.1),
    "atm": lambda: single(atm, "#33304a", z=.6),
    "garage-car": lambda: single(garage, "#33304a", size=6.2, dist=14.2, z=.55, az=-10, el=12),
    "garage-code": lambda: single(garage, "#33304a", size=6.2, dist=14.2, z=.55, az=-10, el=12, code=True),
    "shed-2727": lambda: single(shed_door, "#2c6b4f", size=5.2, dist=11.6, z=.75, az=8, el=9, code="2 7 2 7"),
    "map-3-codes": lambda: single(wall_map, "#5a2a8c", size=5.6, dist=10.6, z=1.6, az=-8, el=6, codes=("6823", "6969", "0300")),
    "loot": lambda: single(loot, "#5a2a8c", size=5.4, dist=11.6, z=.95, az=-10, el=13),
    "pool": lambda: single(pool, "#5a2a8c", size=5.4, dist=10.8, z=.85, az=-16, el=20),
    "safe-6769": lambda: single(dock_safe, "#1f6fa8", size=5.2, dist=11.2, z=.75, az=-10, el=12, code="6 7 6 9"),
    "bet-1000": lambda: single(bet, "#33304a", size=4.8, dist=8.4, z=.5, az=-12, el=14),
    "two-places": lambda: single(two_places, "#e0bd86", size=5.4, dist=9.4, z=.95, az=-6, el=14),
    "new-console": lambda: single(newps, "#5a2a8c", size=5.4, dist=9.4, z=.7, az=-14, el=18),
    "console-update": lambda: single(updating, "#33304a", size=5.2, dist=9.0, z=.85, az=-10, el=10),
    "console-move": lambda: single(moving, "#1f6fa8", size=5.6, dist=9.8, z=.6, az=-8, el=18),
    "no-disc": lambda: single(nodisc, "#5a2a8c", size=4.8, dist=8.6, z=.85, az=-6, el=10),
    "tv-sliders": lambda: single(sliders, "#5a2a8c", size=5.2, dist=9.0, z=.85, az=-10, el=10),
    "blur-zero": lambda: single(blur_zero, "#33304a", size=5.2, dist=9.0, z=.85, az=-10, el=10),
    "hdr-screen": lambda: single(hdr_screen, "#1f6fa8", size=5.2, dist=9.0, z=.85, az=-10, el=10),
    "which-console": lambda: single(machines, "#5a2a8c", size=5.4, dist=10.0, z=1.05, az=-8, el=10),
    "gym": lambda: single(gym, "#2c6b4f", z=.3, az=-26, el=20), "free-tag": lambda: single(car, "#33304a", size=5.2, dist=12, z=.25, turn=22, color="#3f7bff", tag="$0"),
    "gift-car": lambda: single(car, size=5.2, dist=12, z=.1, turn=24, color="#c9203f", bow=True), "gift": lambda: single(gift, z=.45), "zero": lambda: single(coins, z=.4),
    "hourglass": lambda: single(hourglass, z=.75, s=1.05), "race": lambda: single(race, "#2c6b4f", size=5.4, dist=12.6, z=.35, az=-20, el=22),
    "message": lambda: single(message, z=.65, s=1.05), "crash": lambda: single(crash, "#2c6b4f", size=5.0, dist=12, z=.5, az=-16, el=18),
}
