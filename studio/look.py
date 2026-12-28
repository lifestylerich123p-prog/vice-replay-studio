"""Dec 28: one answer to a press and to the keyboard on every page, and a cross-fade between pages that is built but off.

One <style id="vr-look"> in the head of every page, CSS only. tools/site_guides.py calls install() near the end, after the
guides' fingerprints and sitemap dates exist. config/look.json {"enabled": false} + a rebuild takes it all out again;
"page_fade" switches only the cross-fade.

Why the cross-fade is off (tools/speed_check.js nav, both versions taking turns): the browser takes a picture of the old
page first, so the next one starts to show 15-30 ms later on a phone screen (18 pairs: 61 -> 85 and 73 -> 88 ms; slow
connection and CPU 434 -> 463 ms; two versions without it differ by 0-11 ms), and a tap in its first 0.2 s is lost. That
machine has no graphics chip, so a real phone may do better: not measured. Everything else about it passed
(tools/look_check.js: back and forward, places on a page, map, night bar, reduced motion; service worker by hand)."""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CONFIG = ROOT / "config" / "look.json"
SKIP = re.compile(r"^(?:e|v|offline)/")   # counted pages, redirects, and the offline page (browsers keep an old copy of it)
STYLE = re.compile(r'<style id="vr-look">.*?</style>', re.S)
_line = lambda text: "".join(x.strip() for x in text.splitlines())
PRESS = _line("""
html{-webkit-tap-highlight-color:rgba(0,229,210,.2)}
:where(a,button,summary,select,[role=button],.vrme-file){touch-action:manipulation}
html :is(a,button,summary,[role=button],.vrme-file):not(:disabled,[aria-disabled=true]):active{filter:brightness(.8)}
:where(a,button,summary,input,select,textarea,[role=button]):where(:not(.leaflet-container *)):focus-visible,
.item:focus-visible,.card:focus-visible,.search input:focus-visible{outline:3px solid #00e5d2;outline-offset:2px}
""")
# - a press dims the thing like a key going down: brightness is the one property no module uses for its own pressed state,
#   and it works on every colour. No transition, nothing moves. iPhones ignore :active, there the cyan tap flash answers
# - focus: :where() keeps the first half weak, so a module's own ring wins; the map keeps its own (cyan is lost on white)
FADE = _line("""
@media (prefers-reduced-motion:no-preference){@view-transition{navigation:auto}}
a.brand{view-transition-name:vr-brand}
::view-transition-old(*),::view-transition-new(*){animation-duration:.2s}
::view-transition-group(*){animation:none}
""")
# - the name is on the small logo link only (never on the home page's big one), so it stays put and never flies or grows
# - browsers ignore taps while it runs (pointer-events doesn't change that): another reason to keep it short, and off


def _config(config=None):
    try:
        return json.loads(Path(config or CONFIG).read_text())
    except (OSError, ValueError):
        return {}


def enabled(config=None):
    return bool(_config(config).get("enabled"))


def css(config=None):
    return PRESS + (FADE if _config(config).get("page_fade") else "")


def add(doc, style):
    """The page with exactly one up-to-date block, or none for an empty style. Running it again changes nothing."""
    doc = STYLE.sub("", doc)
    if not style or 'http-equiv="refresh"' in doc or "</head>" not in doc:
        return doc
    return doc.replace("</head>", f'<style id="vr-look">{style}</style></head>', 1)


def install(site, config=None):
    """The number of pages that carry the look now."""
    site, style, n = Path(site), css(config) if enabled(config) else "", 0
    for f in sorted(site.rglob("*.html")):
        rel = f.relative_to(site).as_posix()
        if rel.startswith(".git/") or SKIP.match(rel):
            continue
        doc = f.read_bytes().decode("utf-8")
        new = add(doc, style)
        if new != doc:
            f.write_bytes(new.encode("utf-8"))
        n += 'id="vr-look"' in new
    return n
