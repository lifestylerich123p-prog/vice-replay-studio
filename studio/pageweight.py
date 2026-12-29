"""What every built page weighs and waits for (limits: config/perf-budgets.json "per_page"). No browser needed.

    python -m studio.pageweight        # pages over a limit, and pages less than 1 KB under it (daily report)

Code = the page plus every style and script it loads by itself, gzipped like the host does; pictures are counted apart.
"by itself" includes files its scripts name (the night picture, the list of spots), not what only a visitor's action loads
(the search index: "on_demand_kb_max"). A problem names the page, by how much, and its heaviest files.
Exit 0 = all fine, 1 = over a limit (tests/test_speed_budget.py stops the release) or close to one."""
import gzip
import json
import os
import re
import sys
from functools import lru_cache
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE = Path(os.environ.get("VICEREPLAY_SITE") or ROOT.parent / "vicereplay-site")
NEAR_KB = 1.0  # Dec 29: the answers page grew with every Short and stopped a release the day it passed its limit
B = json.loads((ROOT / "config/perf-budgets.json").read_text())["per_page"]
SKIP = re.compile(r"^(?:e|v|r|\.git)/")   # counted pages and redirects
TAG = re.compile(r"<(link|script|img|source)\b([^>]*)>")
OWN = re.compile(r"^https://(?:www\.)?vicereplay\.com(?=/)")   # guides name their lead picture by its full address
NAMED = re.compile(r"""["'(](/[\w/.-]+\.(?:js|css|json))["')?]""")


@lru_cache(None)
def kb(path):
    return len(gzip.compress(path.read_bytes(), 6)) / 1024


def attr(tag, name):
    m = re.search(rf"""(?:^|\s){name}\s*=\s*["']([^"']*)["']""", tag)
    return m.group(1) if m else None


def kind(rel, files):
    if "/js/leaflet.js" in files:
        return "map"
    if "/js/vr-cheats.js" in files:
        return "cheats"
    if "/js/vr-night-core.js" in files:
        return "night" if rel in ("night/index.html", "es/noche/index.html") else "night guide"
    if rel in ("index.html", "es/index.html"):
        return "home"
    if rel in ("progress/index.html", "es/progreso/index.html"):
        return "progress"
    return "guide" if re.match(r"(?:guides|help|es/guias|es/ayuda)/[^/]+/", rel) else "other"


def weigh(site, rel):
    """{kind, code: {file: KB}, blocking: [files], images: {file: KB}, eager: KB, unsized: [tags]} of one page."""
    doc = (site / rel).read_text(encoding="utf-8")
    files, blocking, images, eager, unsized = [], [], {}, 0, []
    here = lambda u: site / re.sub(r"[?#].*", "", u).lstrip("/")
    for name, tag in TAG.findall(doc):
        src = OWN.sub("", attr(tag, "href" if name == "link" else "src") or "") or None
        if name == "link" and "stylesheet" in (attr(tag, "rel") or ""):
            files.append(src)
            blocking += [src] * (attr(tag, "media") != "print")
        elif name == "script" and src:
            files.append(src)
            blocking += [src] * (not re.search(r"\s(?:defer|async)\b", tag) and attr(tag, "type") != "module")
        elif name in ("img", "source"):
            for u in {src, *(OWN.sub("", x.split()[0]) for x in (attr(tag, "srcset") or "").split(",") if x.strip())} - {None}:
                if u.startswith("/") and here(u).exists():
                    images[u] = here(u).stat().st_size / 1024
            if name == "img":
                if not (re.search(r"\d", attr(tag, "width") or "") and re.search(r"\d", attr(tag, "height") or "")) and "aspect-ratio" not in tag:
                    unsized.append(tag.strip()[:100])
                eager += 0 if attr(tag, "loading") == "lazy" else images.get(src, 0)
    own = [here(u) for u in dict.fromkeys(files) if u.startswith("/") and here(u).exists()]
    named = {u for t in [doc, *(f.read_text(encoding="utf-8") for f in own if f.suffix == ".js")] for u in NAMED.findall(t)} - {"/sw.js"}
    own = dict.fromkeys(own + sorted(here(u) for u in named if here(u).exists()))
    code = {"the page": kb(site / rel), **{f.name: kb(f) for f in own}}
    return {"kind": kind(rel, files), "code": code, "blocking": blocking, "images": images, "eager": eager, "unsized": unsized}


def pages(site):
    for f in sorted(site.rglob("*.html")):
        rel = f.relative_to(site).as_posix()
        if not SKIP.match(rel) and 'http-equiv="refresh"' not in f.read_text(encoding="utf-8")[:3000]:
            yield rel


def problems(site, budget=B):
    out = []
    for rel in pages(site):
        w = weigh(site, rel)
        limit, total = budget["kinds"][w["kind"]], sum(w["code"].values())
        name = f"/{rel.removesuffix('index.html')} ({w['kind']})"
        if total > limit["code_kb"]:
            top = ", ".join(f"{n} {v:.1f}" for n, v in sorted(w["code"].items(), key=lambda x: -x[1])[:3])
            out.append(f"{name}: {total:.1f} KB of code, {total - limit['code_kb']:.1f} KB over the limit of {limit['code_kb']} (heaviest: {top})")
        if len(w["blocking"]) > limit["blocking"]:
            out.append(f"{name}: waits for {len(w['blocking'])} files, {len(w['blocking']) - limit['blocking']} over the limit of {limit['blocking']}: " + ", ".join(w["blocking"]))
        if w["eager"] > limit["eager_images_kb"]:
            out.append(f"{name}: {w['eager']:.0f} KB of pictures at once, {w['eager'] - limit['eager_images_kb']:.0f} KB over the limit of {limit['eager_images_kb']} (loading=\"lazy\" below the first screen)")
        out += [f"{name}: {u} is {v:.0f} KB, {v - budget['image_kb']:.0f} KB over the limit of {budget['image_kb']} for one picture" for u, v in w["images"].items() if v > budget["image_kb"]]
        out += [f"{name}: a picture without width and height, the page will jump: <img {t}>" for t in w["unsized"]]
    for pattern, most in budget["on_demand_kb_max"].items():
        out += [f"/{f.relative_to(site)}: {kb(f):.1f} KB, {kb(f) - most:.1f} KB over the limit of {most}" for f in site.glob(pattern) if kb(f) > most]
    return out


def near(site, budget=B, margin=NEAR_KB):
    """Pages still under their limit with less than `margin` KB left: make them lighter before a release stops on them."""
    out = []
    for rel in pages(site):
        w = weigh(site, rel)
        left = budget["kinds"][w["kind"]]["code_kb"] - sum(w["code"].values())
        if 0 <= left < margin:
            out.append(f"NEAR LIMIT /{rel.removesuffix('index.html')} ({w['kind']}): {left:.1f} KB left")
    return out


def main():
    over, close = problems(SITE), near(SITE)
    print("\n".join([f"OVER LIMIT {x}" for x in over] + close) or "page weights: every page fits with room to spare")
    return 1 if over or close else 0


if __name__ == "__main__":
    sys.exit(main())
