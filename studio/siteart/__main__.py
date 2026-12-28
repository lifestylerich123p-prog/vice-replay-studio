"""Commands: see studio/siteart/__init__.py."""
import copy
import json
import sys
import time

from PIL import Image, ImageDraw, ImageFont

from . import FILES, LIMIT_KB, LOCK, ROOT, SIZES, files, objects, scenes, signature, stale
from . import draw as d
from .recipes import FOCUS, RECIPES, SCENES


def compose(p, layers):
    for name, *a in copy.deepcopy(layers):
        kw = a.pop() if a and isinstance(a[-1], dict) else {}
        floor, fn = kw.pop("floor", None), getattr(objects, name)
        if name == "screen" and len(a) > 3:
            a[3] = getattr(objects, a[3])
        if floor:
            objects.reflect(p, floor, lambda q: fn(q, *a, **kw))
        else:
            fn(p, *a, **kw)


def picture(name):
    """The finished drawing at double size."""
    if name in SCENES:
        fn, (w, h), args, *_ = SCENES[name]
        if fn == "motel":
            p = d.Pic("dusk", 11, w, h)
            objects.motel(p)
            return d.finish(d.raster(p.svg(), w * 2), .5, .012, .22)
        return d.finish(d.raster(objects.home(w, h, *args).svg(), int(w * 1.5)), grain=.01, vig=0)
    r = RECIPES[name]
    if r[0] == "scene":
        p = d.Pic(r[2], r[3])
        getattr(scenes, r[1])(p)
    else:
        p = d.Pic(r[0], r[1])
        compose(p, r[2])
    return d.finish(d.raster(p.svg(), d.W * 2))


def save(im, name, size, q=52, qw=72):
    im.save(FILES / f"{name}-{size}.avif", quality=q, speed=4)
    im.save(FILES / f"{name}-{size}.webp", quality=qw, method=6)
    kb = (FILES / f"{name}-{size}.avif").stat().st_size / 1024
    if kb > LIMIT_KB.get(size, 60):
        print(f"  heavy: {name}-{size}.avif {kb:.1f} KB")


def make(name):
    big = picture(name)
    if name in SCENES:
        *_, widths, q = SCENES[name]
        for w in widths:
            save(big.resize((w, round(w * big.height / big.width)), Image.LANCZOS), name, w, q)
        return
    for w in (480, 960):
        save(big.resize((w, w * 504 // 960), Image.LANCZOS), name, w)
    square(name, big)


def square(name, big=None):
    big = big or Image.open(FILES / f"{name}-960.webp").convert("RGB")
    w, h = big.size
    fx, fy, z = FOCUS.get(name, (.5, .7, 1))
    s = h * z
    x, y = min(max(fx * w - s / 2, 0), w - s), (h - s) * fy
    save(big.crop((round(x), round(y), round(x + s), round(y + s))).resize((240, 240), Image.LANCZOS), name, "sq", 48, 66)


def sheet(out, which=None, w=480, cols=4, square=True):
    """Every picture at card size with its phone square beside it."""
    which = which or [*RECIPES]
    h, gap = w * 504 // 960, 10
    cw, ch = w + (h if square else 0) + 2 * gap, h + 34
    im = Image.new("RGB", (cols * cw, -(-len(which) // cols) * ch), "#0d0717")
    dr, f = ImageDraw.Draw(im), ImageFont.truetype(str(ROOT / "assets/fonts/Anton.ttf"), 18)
    for i, n in enumerate(which):
        x, y = i % cols * cw, i // cols * ch
        im.paste(Image.open(FILES / f"{n}-480.avif").convert("RGB").resize((w, h)), (x, y + 26))
        if square:
            im.paste(Image.open(FILES / f"{n}-sq.avif").convert("RGB").resize((h, h)), (x + w + 4, y + 26))
        dr.text((x + 4, y + 1), n, font=f, fill="#bcaed8")
    im.save(out, quality=84)
    print(out, im.size)


if __name__ == "__main__":
    cmd, *rest = sys.argv[1:] or ["check"]
    if cmd == "draw":
        FILES.mkdir(parents=True, exist_ok=True)
        lock = json.loads(LOCK.read_text()) if LOCK.exists() else {}
        for n in (stale() if "--missing" in rest else [x for x in rest if not x.startswith("-")] or [*RECIPES, *SCENES]):
            t = time.time()
            (square if "--square" in rest else make)(n)
            lock[n] = signature(n)
            LOCK.write_text(json.dumps(dict(sorted(lock.items())), indent=0) + "\n")
            print(n, f"{time.time() - t:.1f} s", flush=True)
    elif cmd == "sheet":
        sheet(rest[0], rest[1:])
    else:
        old = stale()
        extra = sorted(f.name for f in FILES.glob("*-*.*") if f not in {x for n in [*RECIPES, *SCENES] for x in files(n)})
        print("to draw:", old or "none", "| files without a recipe:", extra or "none")
        sys.exit(bool(old or extra))
