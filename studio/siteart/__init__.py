"""The site's own pictures: drawn by code, finished files committed, never drawn during a site build.

recipes.py = what is in each picture (data). kit.py, objects.py, scenes.py = the objects. draw.py = drawing helpers + finish.
Finished files: site/assets/art-guides/<name>-sq|480|960.avif|.webp (sq = 240 x 240 for phone rows). They are illustrations
of ours: never proof of what a place, car or shop looks like in the game. Nothing here copies a logo, a real car, a real
console, a map or a screenshot.

    python -m studio.siteart draw --missing     # new or changed recipes only (about 6 s each)
    python -m studio.siteart draw ghost-ship    # by name
    python -m studio.siteart draw ghost-ship --square   # only the small square, after a FOCUS change
    python -m studio.siteart sheet out.jpg      # all of them on one sheet, to look at
    python -m studio.siteart check              # recipes and committed files agree

Drawing needs resvg-py 0.6.0 (`pip install resvg-py==0.6.0`, MIT) besides Pillow and numpy; reading the finished files
needs nothing."""
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
FILES = ROOT / "site" / "assets" / "art-guides"
LOCK = FILES / "made.json"          # name -> what the files were drawn from
SIZES = ("sq", 480, 960)
LIMIT_KB = {"sq": 7, 480: 14, 960: 38}   # AVIF; WebP may be 1.6 times that


def names():
    from .recipes import RECIPES
    return list(RECIPES)


def signature(name):
    """Changes when the recipe or the drawing code of its objects changes, so a stale file is noticed."""
    import inspect
    from . import objects, scenes
    from .recipes import FOCUS, RECIPES, SCENES
    if name in SCENES:
        spec, body = SCENES[name], inspect.getsource(getattr(objects, SCENES[name][0]))
    else:
        spec = RECIPES[name]
        body = inspect.getsource(getattr(scenes, spec[1])) if spec[0] == "scene" else "".join(
            inspect.getsource(getattr(objects, x)) for x in sorted({layer[0] for layer in spec[2]}))
    return hashlib.sha1((json.dumps([spec, FOCUS.get(name)]) + body).encode()).hexdigest()[:12]


def stale():
    """Pictures whose files are missing or were drawn from an older recipe."""
    from .recipes import RECIPES, SCENES
    try:
        lock = json.loads(LOCK.read_text())
    except (OSError, ValueError):
        lock = {}
    return [n for n in [*RECIPES, *SCENES] if lock.get(n) != signature(n) or any(not f.exists() for f in files(n))]


def files(name):
    from .recipes import SCENES
    return [FILES / f"{name}-{s}.{e}" for s in (SCENES[name][3] if name in SCENES else SIZES) for e in ("avif", "webp")]
