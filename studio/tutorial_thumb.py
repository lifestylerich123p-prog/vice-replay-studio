"""Custom 1280x720 thumbnail for a long tutorial (owner Nov 29, "Research-backed expansion" #4: "custom thumbnail").

    python -m studio.tutorial_thumb episodes/gta6-progress-tutorial.json      # output/<slug>/thumb-{en,es}.jpg

Built from our own site UI (a real phone screenshot of the progress page with a few spots marked) and our lettering:
no Rockstar screenshots or map art (licensing hold: no new commercial use of official art), no logos, no spoilers.
Text is short (<= 5 words of headline) and readable at 320 px wide; checked by tests/test_walkthrough.py.
"""
import argparse
import base64
import json
import subprocess
import sys
from pathlib import Path

from . import igstory, promo
from .walkthrough import SEED

ROOT = Path(__file__).resolve().parent.parent
SITE = ROOT.parent / "vicereplay-site"
W, H = 1280, 720
COPY = {
    "en": {"page": "/progress/", "kicker": "FREE · NO ACCOUNT", "h1": "TRACK YOUR", "h2": "GTA 6 PROGRESS",
           "chips": ["✓ Mark found", "➜ Nearest spot", "Works on your phone"]},
    "es": {"page": "/es/progreso/", "kicker": "GRATIS · SIN CUENTA", "h1": "TU PROGRESO", "h2": "EN GTA 6",
           "chips": ["✓ Marca lo encontrado", "➜ El más cercano", "En tu teléfono"]},
}


# Owner Nov 30: "up to three original thumbnail concepts for important long-form tutorials" (for YouTube's own
# Test & Compare in Studio: no public API, so the owner uploads them; see studio.owner_actions). A = COPY above.
VARIANTS = {
    "B": {"en": {"kicker": "FREE GTA 6 MAP TOOL", "h1": "WHAT DID", "h2": "YOU MISS?",
                 "chips": ["✓ Every spot you found", "➜ What's left", "No account"]},
          "es": {"kicker": "HERRAMIENTA GRATIS", "h1": "¿QUÉ TE", "h2": "FALTA EN GTA 6?",
                 "chips": ["✓ Lo que ya encontraste", "➜ Lo que falta", "Sin cuenta"]}},
    "C": {"en": {"kicker": "GTA 6 · FREE CHECKLIST", "h1": "EVERY SPOT.", "h2": "ONE CHECKLIST.",
                 "chips": ["✓ Tap to mark", "➜ Nearest next", "Phone + PC"]},
          "es": {"kicker": "GTA 6 · LISTA GRATIS", "h1": "CADA LUGAR.", "h2": "UNA SOLA LISTA.",
                 "chips": ["✓ Toca para marcar", "➜ El siguiente", "Teléfono + PC"]}},
}


def html(lang, shot, variant="A"):
    c = COPY[lang] if variant == "A" else {**COPY[lang], **VARIANTS[variant][lang]}
    f = lambda n: base64.b64encode((SITE / "fonts" / n).read_bytes()).decode()   # noqa: E731
    chips = "".join(f'<span>{x}</span>' for x in c["chips"])
    return f"""<!doctype html><html><head><meta charset="utf-8"><style>
@font-face{{font-family:Anton;src:url(data:font/woff2;base64,{f('anton-latin.woff2')}) format('woff2')}}
@font-face{{font-family:Montserrat;font-weight:100 900;src:url(data:font/woff2;base64,{f('montserrat-latin.woff2')}) format('woff2')}}
html,body{{margin:0;width:{W}px;height:{H}px;overflow:hidden}}
body{{background:radial-gradient(ellipse at 75% 45%,#4a1160 0%,#1a0a28 50%,#07040c 100%);color:#fff;font-family:Montserrat,sans-serif}}
.l{{position:absolute;left:56px;top:70px;width:700px}}
.k{{color:#00E5D2;font-weight:800;font-size:30px;letter-spacing:5px}}
.h{{font-family:Anton;font-size:116px;line-height:1.0;margin-top:14px;text-shadow:0 0 26px rgba(255,31,142,.5)}}
.h b{{display:block;color:#FF1F8E;font-weight:400;font-size:104px}}
.c{{margin-top:34px;display:flex;flex-wrap:wrap;gap:14px}}
.c span{{background:rgba(0,229,210,.12);border:2px solid rgba(0,229,210,.6);border-radius:40px;padding:10px 22px;font-size:27px;font-weight:700}}
.ph{{position:absolute;right:70px;top:52px;width:360px;height:616px;padding:11px;border-radius:44px;background:#06030b;
    transform:rotate(4deg);box-shadow:0 0 0 3px #2a1838,0 30px 80px rgba(0,0,0,.7),0 0 80px rgba(0,229,210,.3);overflow:hidden}}
.ph img{{display:block;width:360px;border-radius:33px}}
</style></head><body><div class="l"><div class="k">{c['kicker']}</div><div class="h">{c['h1']}<b>{c['h2']}</b></div>
<div class="c">{chips}</div></div><div class="ph"><img src="data:image/png;base64,{base64.b64encode(shot).decode()}"></div></body></html>"""


def render(ep_path, langs=("en", "es"), variants=("A",)):
    ep = json.loads(Path(ep_path).read_text())
    out = ROOT / "output" / ep["slug"]
    out.mkdir(parents=True, exist_ok=True)
    phone = {lang: out / f"thumb-phone-{lang}.png" for lang in langs}
    with promo.serve_site(SITE) as base:
        igstory.shots([{"url": base + COPY[lang]["page"], "viewport": [390, 700], "dpr": 2, "mobile": True, "found": SEED,
                        "no_count": True, "wait_ms": 700, "scroll_to": "#vr-me", "out": str(phone[lang])} for lang in langs])
    jobs, made, names = [], [], []
    for lang in langs:
        for v in variants:
            name = f"thumb-{lang}" + ("" if v == "A" else f"-{v}")   # A keeps its old name (already in use)
            h = out / f"{name}.html"
            h.write_text(html(lang, phone[lang].read_bytes(), v))
            jobs.append({"html_file": str(h), "viewport": [W, H], "dpr": 1, "wait_ms": 400, "out": str(out / f"{name}.png")})
            names.append(name)
    igstory.shots(jobs)
    for name in names:
        png, jpg = out / f"{name}.png", out / f"{name}.jpg"
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(png), "-q:v", "2", str(jpg)], check=True)
        png.unlink()
        made.append(jpg)
    return made


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("episode")
    ap.add_argument("--variants", default="A", help="A (default, in use), or e.g. ABC for the Test & Compare set")
    a = ap.parse_args(argv)
    for p in render(a.episode, variants=tuple(a.variants.upper())):
        print(p.relative_to(ROOT), f"{p.stat().st_size // 1024} KB")
    return 0


if __name__ == "__main__":
    sys.exit(main())
