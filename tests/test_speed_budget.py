"""Dec 28: what every built page may weigh and wait for (limits: config/perf-budgets.json "per_page"). No browser needed.

Code = the page plus every style and script it loads by itself, gzipped like the host does; pictures are counted apart.
"by itself" includes files its scripts name (the night picture, the list of spots), not what only a visitor's action loads
(the search index: "on_demand_kb_max"). A failure names the page, by how much, and its heaviest files."""
import gzip
import json
import os
import re
import tempfile
import unittest
from functools import lru_cache
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE = Path(os.environ.get("VICEREPLAY_SITE") or ROOT.parent / "vicereplay-site")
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


class SpeedBudget(unittest.TestCase):
    @unittest.skipUnless((SITE / "index.html").exists(), "no built site")
    def test_every_page_stays_within_its_budget(self):
        found = {weigh(SITE, r)["kind"] for r in pages(SITE)}
        self.assertLessEqual({"home", "guide", "map", "progress"}, found, "a kind of page is missing from the site")
        self.assertEqual(problems(SITE), [], "over budget: make it lighter, or raise the limit in config/perf-budgets.json with the reason")

    def site(self, tmp, body, head="", files=()):
        site = Path(tmp)
        for name, data in {"guides/fat/index.html": f"<html><head>{head}</head><body>{body}</body></html>", **dict(files)}.items():
            (site / name).parent.mkdir(parents=True, exist_ok=True)
            (site / name).write_bytes(data if isinstance(data, bytes) else data.encode())
        return problems(site)

    def test_a_fat_page_fails_and_the_message_says_where_and_how_much(self):
        noise = os.urandom(60 * 1024).hex()   # gzips to about half: 60 KB
        with tempfile.TemporaryDirectory() as tmp:
            out = self.site(tmp, f"<p>{noise}</p>")
        self.assertEqual(len(out), 1, out)
        over = float(re.search(r"([\d.]+) KB over", out[0]).group(1))
        self.assertIn("/guides/fat/ (guide)", out[0])
        self.assertIn("the page", out[0])
        self.assertAlmostEqual(over, kb_of(noise) - B["kinds"]["guide"]["code_kb"], delta=1)

    def test_a_heavy_script_counts_even_when_only_another_script_names_it(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = self.site(tmp, '<script src="/js/a.js" defer></script>', files={"js/a.js": 'load("/js/b.js")', "js/b.js": os.urandom(60 * 1024).hex()}.items())
        self.assertEqual(len(out), 1, out)
        self.assertIn("b.js 6", out[0])

    def test_a_picture_named_by_its_full_address_counts_too(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = "\n".join(self.site(tmp, '<img src="https://vicereplay.com/og/a.jpg" width="9" height="9">', files={"og/a.jpg": os.urandom(400 * 1024)}.items()))
        self.assertIn("/og/a.jpg is 400 KB", out)
        self.assertIn(f"400 KB of pictures at once, {400 - B['kinds']['guide']['eager_images_kb']} KB over", out)

    def test_blocking_files_big_pictures_and_pictures_without_size(self):
        files = {f"js/{i}.js": "1" for i in range(9)} | {"img/big.webp": os.urandom(900 * 1024), "img/ok.webp": b"1"}
        head = "".join(f'<script src="/js/{i}.js"></script>' for i in range(9)) + '<script src="/js/1.js" defer></script>'
        with tempfile.TemporaryDirectory() as tmp:
            out = "\n".join(self.site(tmp, '<img src="/img/big.webp" width="9" height="9" loading="lazy"><img src="/img/ok.webp" alt=""><img src="/img/big.webp" width="9" height="9">', head, files.items()))
        self.assertIn(f"waits for 9 files, {9 - B['kinds']['guide']['blocking']} over", out)
        self.assertIn("/img/big.webp is 900 KB", out)
        self.assertIn("KB of pictures at once", out)
        self.assertEqual(out.count("without width and height"), 1, out)


def kb_of(text):
    return len(gzip.compress(text.encode(), 6)) / 1024


if __name__ == "__main__":
    unittest.main()
