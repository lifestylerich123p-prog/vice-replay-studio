"""Instagram Story for the tracker, with its own counted link (owner Nov 29, "Research-backed expansion" #5).

    python -m studio.igstory            # output/ig-story/tracker-story-{en,es}.png + how-to.txt

What the platform allows (checked Nov 29): the Instagram API can publish a Story image (media_type STORIES), but it
cannot add stickers of any kind, the link sticker included. A Story only sends people to the site through a link
sticker, so the OWNER posts it in the Instagram app and places the sticker; nothing here posts. No new permission
is needed or requested.

Measurement: the sticker points at /v/tracker-igs/ (English) or /v/tracker-igs-es/ (Spanish), never at the bio link
(/v/ig/), so Story taps and bio taps are counted apart. After posting, record the placement:
    python -m studio.webcampaigns place /v/tracker-igs/ --at <UTC time> --where "Instagram Story link sticker"
so the 24 h / 72 h / 7 d checkpoints run and Meta's automatic link check at the posting minute is flagged
(studio.webquality). The Story counts toward the owner's 4 Instagram posts a day.

Picture: a real phone screenshot of our own progress page (our lettering and layout, no Rockstar images: the
licensing hold allows no new commercial use of official art), on the brand background, with a clear band left
empty for the sticker inside Instagram's safe zone (top 250 px and bottom 340 px stay free of text).
"""
import argparse
import base64
import sys
from pathlib import Path

from . import promo

ROOT = Path(__file__).resolve().parent.parent
SITE = ROOT.parent / "vicereplay-site"
OUT = ROOT / "output" / "ig-story"
W, H = 1080, 1920
SAFE_TOP, SAFE_BOTTOM = 250, 340
STICKER_BAND = (1320, 1500)          # y range kept empty for the link sticker
from .walkthrough import SEED                       # the same few "found" spots as the tutorial (real pin ids)

COPY = {
    "en": {"page": "/progress/", "kicker": "FREE · NO ACCOUNT", "h1": "TRACK YOUR", "h2": "GTA 6 PROGRESS",
           "sub": "Mark what you've found. See what's left.", "tap": "TAP THE LINK", "path": "/v/tracker-igs/",
           "foot": "vicereplay.com/track · unofficial fan site"},
    "es": {"page": "/es/progreso/", "kicker": "GRATIS · SIN CUENTA", "h1": "LLEVA TU", "h2": "PROGRESO EN GTA 6",
           "sub": "Marca lo que encontraste. Mira lo que falta.", "tap": "TOCA EL ENLACE", "path": "/v/tracker-igs-es/",
           "foot": "vicereplay.com/progreso · sitio de fans no oficial"},
}


def _font(name):
    return base64.b64encode((SITE / "fonts" / name).read_bytes()).decode()


def story_html(lang, shot_png):
    c = COPY[lang]
    img = base64.b64encode(shot_png).decode()
    return f"""<!doctype html><html><head><meta charset="utf-8"><style>
@font-face{{font-family:Anton;src:url(data:font/woff2;base64,{_font('anton-latin.woff2')}) format('woff2')}}
@font-face{{font-family:Montserrat;font-weight:100 900;src:url(data:font/woff2;base64,{_font('montserrat-latin.woff2')}) format('woff2')}}
html,body{{margin:0;width:{W}px;height:{H}px;overflow:hidden}}
body{{background:radial-gradient(ellipse at 50% 30%,#3a0f4e 0%,#14081f 55%,#07040c 100%);color:#fff;font-family:Montserrat,sans-serif}}
.k{{position:absolute;top:{SAFE_TOP + 6}px;left:0;right:0;text-align:center;color:#00E5D2;font-weight:800;font-size:32px;letter-spacing:6px}}
.h{{position:absolute;top:{SAFE_TOP + 52}px;left:0;right:0;text-align:center;font-family:Anton;line-height:1.0;font-size:96px;
   text-shadow:0 0 28px rgba(255,31,142,.55)}}
.h b{{display:block;color:#FF1F8E;font-weight:400}}
.s{{position:absolute;top:{SAFE_TOP + 262}px;left:60px;right:60px;text-align:center;font-size:34px;font-weight:600;color:#e9dcf5}}
.ph{{position:absolute;top:{SAFE_TOP + 330}px;left:50%;transform:translateX(-50%);width:420px;height:{STICKER_BAND[0] - 110 - SAFE_TOP - 330 - 24}px;padding:12px;border-radius:44px;
   background:#06030b;box-shadow:0 0 0 3px #2a1838,0 30px 80px rgba(0,0,0,.6),0 0 70px rgba(0,229,210,.25);overflow:hidden}}
.ph img{{display:block;width:420px;border-radius:32px}}
.tap{{position:absolute;top:{STICKER_BAND[0] - 82}px;left:0;right:0;text-align:center;font-family:Anton;font-size:52px;color:#00E5D2;letter-spacing:2px}}
.band{{position:absolute;top:{STICKER_BAND[0]}px;height:{STICKER_BAND[1] - STICKER_BAND[0]}px;left:140px;right:140px;border:2px solid rgba(0,229,210,.28);background:rgba(0,229,210,.05);box-shadow:0 0 40px rgba(0,229,210,.12);
   border-radius:28px}}
.f{{position:absolute;bottom:{SAFE_BOTTOM + 20}px;left:0;right:0;text-align:center;font-size:28px;color:#bfa9d6;font-weight:600}}
</style></head><body>
<div class="k">{c['kicker']}</div>
<div class="h">{c['h1']}<b>{c['h2']}</b></div>
<div class="s">{c['sub']}</div>
<div class="ph"><img src="data:image/png;base64,{img}"></div>
<div class="tap">{c['tap']} ↓</div>
<div class="band" id="band"></div>
<div class="f">{c['foot']}</div>
</body></html>"""


def shots(jobs):
    """Run tools/shots.js (Node Playwright, the browser this environment ships) on a list of jobs."""
    import json
    import subprocess
    OUT.mkdir(parents=True, exist_ok=True)
    jf = OUT / "jobs.json"
    jf.write_text(json.dumps(jobs))
    r = subprocess.run(["node", str(ROOT / "tools" / "shots.js"), str(jf)], capture_output=True, text=True, timeout=300,
                       cwd=ROOT / "tools")
    if r.returncode:
        raise SystemExit("shots.js failed: " + r.stderr[-400:])
    return json.loads(r.stdout.strip().splitlines()[-1])


def render(langs=("en", "es")):
    OUT.mkdir(parents=True, exist_ok=True)
    made = []
    with promo.serve_site(SITE) as base:
        phone = {lang: OUT / f"phone-{lang}.png" for lang in langs}
        shots([{"url": base + COPY[lang]["page"], "viewport": [390, 740], "dpr": 2, "mobile": True, "found": SEED,
                "no_count": True, "wait_ms": 700, "scroll_to": "#vr-me", "out": str(phone[lang])} for lang in langs])
    jobs = []
    for lang in langs:
        html = OUT / f"story-{lang}.html"
        html.write_text(story_html(lang, phone[lang].read_bytes()))
        jobs.append({"html_file": str(html), "viewport": [W, H], "dpr": 1, "wait_ms": 400, "out": str(OUT / f"tracker-story-{lang}.png"),
                     "measure": "#band"})
    for lang, res in zip(langs, shots(jobs)):
        made.append((lang, Path(res["out"]), res["box"]))
    lines = ["Instagram Story: tracker (owner posts in the Instagram app; the API can't add link stickers)", ""]
    for lang, out, band in made:
        c = COPY[lang]
        lines += [f"{lang.upper()}: {out.name}",
                  f"  1. New Story -> pick {out.name}.",
                  f"  2. Sticker -> Link -> https://vicereplay.com{c['path']}  (sticker text: "
                  f"{'Open the tracker' if lang == 'en' else 'Abrir el tracker'}).",
                  f"  3. Drop the sticker inside the framed box (y {int(band[0])}-{int(band[1])} px). Add no other stickers or text.",
                  f"  4. Share. Then tell the main chat the time, or run: python -m studio.webcampaigns place {c['path']} --at <UTC> "
                  f"--where \"Instagram Story link sticker\"", ""]
    lines += ["Counts toward the 4 Instagram posts a day. Story taps are measured on the -igs paths, bio taps on /v/ig/ (apart).",
              "Optional: add it to a 'Tracker' highlight so the link keeps working after 24 h (clicks after the first 24 h can only come from the highlight)."]
    (OUT / "how-to.txt").write_text("\n".join(lines) + "\n")
    return made


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--lang", choices=["en", "es"], action="append")
    a = ap.parse_args(argv)
    for lang, out, band in render(tuple(a.lang or ("en", "es"))):
        print(f"{lang}: {out.relative_to(ROOT)} (sticker box y {int(band[0])}-{int(band[1])})")
    print(f"how-to: {(OUT / 'how-to.txt').relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
