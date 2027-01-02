# Builds the guide pages, /links/, sitemap.xml and robots.txt for vicereplay.com (repo vicereplay-site).
# Add a guide() call per new video, run: python tools/site_guides.py, then commit+push vicereplay-site.
import os
import sys, html, json
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # studio.* (affiliate policy, mappins)
SITE = os.environ.get("VICEREPLAY_SITE") or os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "vicereplay-site")
# Dec 7 (lesson L-test-imported-site-builder): this file BUILDS the site as it runs, so a production build only ever
# happens when it is run on purpose (python tools/site_guides.py). Imported inside a test process it would rewrite a
# git checkout (a test import rebuilt 141 files of the live site's checkout): refused. Tests read its source (ast) or
# build a temporary copy without .git (tests/_mapv2_site.py).
if __name__ != "__main__" and "_pytest" in sys.modules and os.path.exists(os.path.join(SITE, ".git")):
    raise ImportError("tools/site_guides.py builds the site when imported: run it as a script, or point "
                      "VICEREPLAY_SITE at a temporary copy (never a git checkout) inside tests")
DOMAIN = "https://vicereplay.com"
TAG = "vicereplay-20"
YT = "https://www.youtube.com/@vicereplaytv-q8s"
YT_ES = "https://www.youtube.com/@vicereplayes"  # Vice Replay en Español (UCWPnqYqYu9_CLsJ8Bk1MPgQ)
import re as _re
import unicodedata as _ud
from studio import skin as _skin  # Dec 28: the look (docs/SKIN.md). The two hand-made pages go back to their version without it first
_skin.begin(SITE)
# Deals shown as direct Amazon buttons on the links page (bio link) and the homepage. Update prices here when they
# change. Nov 26 (Amazon Associates program policy): NO product prices next to Amazon links unless served by Amazon
# (PA-API, < 24 h); say "on sale" / "see today's price" instead.
DEALS_CHECKED = "Dec 20"  # Dec 20 review: list re-read, no typed prices or sale claims; all 3 products live + in stock on amazon.com and the free 30-day Prime trial confirmed on Amazon's page (fetched with compression); PS Store + Xbox Store list GTA VI at $79.99 / Ultimate $99.99, not discounted. Dec 24: Amazon answered with its bot check (never worked around), so the date did NOT move; the one line that promised an offer (free 30-day Prime trial) is worded without it
# Dec 6 (owner website audit #2, "verify current offers before recommending purchases"): every DEALS listing re-read on
# amazon.com: DualSense, PULSE headset and GTA 6 for PS5 sold by Amazon.com and in stock; the Samsung 990 PRO 1 TB
# listing's buy box moved to a third-party seller at a price far above its Nov 30 level, so it left this list
LIVE_REVIEWED = "2026-12-24"  # Dec 6 audit #1: the live hubs show this explicit "Last reviewed" date (never "every day"). Dec 23 re-read: dated lines kept; Nov 17 cheats line updated (guides now report post-story cheats); Nov 30 Vintage Pack line still true (Rockstar page read Dec 23). Dec 24 re-read (EN + ES): Nov 24 Black Friday line said the offers "are over" (end dates never confirmed): reworded; platforms, prices and the Vintage Pack re-read on the official pages
# Nov 30 (affiliate-link-verification.md, amazon.com read directly): the store-wide "Black Friday sale" link and the Pulse
# Elite search (only refurbished results) are gone; storage and headset point at listings checked in stock and compatible
DEALS = [("🎮 PS5 DualSense controller (Midnight Black)", "see today's price on Amazon", "https://www.amazon.com/dp/B0FY6Y9WZT"),
         ("🎧 PlayStation PULSE wireless headset (PS5)", "see today's price on Amazon", "https://www.amazon.com/dp/B0HNMCHPBB"),
         ("🌴 GTA 6 for PS5", "see today's price on Amazon", "https://www.amazon.com/dp/B0H6K928WL"),
         ("📦 Amazon Prime trial", "see today's terms on Amazon", "https://www.amazon.com/tryprimefree")]


def deals_html(heading="🎮 GTA 6 gear on Amazon"):
    items = "".join(f'<a class="item" href="{amz(q)}" target="_blank" rel="sponsored noopener">{html.escape(t)}<small>{html.escape(sub)}</small><span aria-hidden="true">→</span></a>' for t, sub, q in DEALS)
    return (f'<div class="box"><h3>{heading}</h3><div class="btns">{items}</div><p class="sources" style="margin:10px 0 0">'
            f'List reviewed {DEALS_CHECKED}: we don\'t quote prices or sale claims, Amazon shows today\'s price. Affiliate links: As an Amazon Associate I earn from qualifying '
            f'purchases, at no extra cost to you. <a href="/guides/gta-6-deals/">What\'s real in GTA 6 deals</a></p></div>')


def tag_amazon(doc):
    """Every amazon.com link follows the affiliate policy (studio/affiliate.py): tagged only while the Associates
    account is confirmed active; plain links otherwise (owner Nov 26, Phase 6 #6)."""
    from studio import affiliate
    def fix(m):
        u = html.unescape(m.group(1))
        if "/gp/help/" in u:  # Amazon's own help/privacy pages are information, not product links: never tagged
            return f'href="{html.escape(_re.sub(r"[?&]tag=[^&#]*", "", u), quote=True)}"'
        return f'href="{html.escape(affiliate.url(u), quote=True)}"'
    return _re.sub(r'href="(https://www\.amazon\.com/[^"]*)"', fix, doc)


def amz(q):
    from studio import affiliate
    return affiliate.url(q if q.startswith("http") else f"https://www.amazon.com/s?k={q.replace(' ','+')}")

# Dec 24 (visitor check, phone 390 px): a plain background on "h1 span" fills Anton's whole 1.51em font box, so on a
# two-line headline the pink box covered the bottom of the line above ("GTA 6 rare car locations:" was cut in half). The
# highlight is now a 1.21em band placed from Anton's own metrics (1.02em above the baseline, 0.19em below), which clears
# the descenders (0.13em) of the line above at line-height 1.2. The homepage has its own CSS: refresh_home adds the same.
CSS = """:root{--bg:#0d0717;--panel:#170d26;--panel-2:#21123a;--line:#3a2357;--fg:#f4eefc;--muted:#b7a9cf;--pink:#ff1f8e;--cyan:#00e5d2;
--display:"Anton","Anton Fallback","Impact","Arial Narrow",sans-serif;--body:"Montserrat","Montserrat Fallback",system-ui,-apple-system,"Segoe UI",sans-serif;color-scheme:dark}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--fg);font-family:var(--body);font-size:17px;line-height:1.65}
.wrap{max-width:720px;margin:0 auto;padding:22px max(16px,env(safe-area-inset-right,0px)) 64px max(16px,env(safe-area-inset-left,0px))}
nav{display:flex;justify-content:space-between;align-items:center;gap:12px;margin-bottom:28px;flex-wrap:wrap}
.brand{font-family:var(--display);font-size:24px;letter-spacing:.02em;color:var(--fg);text-decoration:none}.brand b{color:var(--cyan);font-weight:400}
main table{table-layout:fixed;max-width:100%}main td,main th{overflow-wrap:anywhere}h2.cat{margin:26px 0 10px}nav .menu{display:flex;flex-wrap:wrap;gap:2px 16px;font-weight:700;font-size:14px}nav .menu a{color:var(--muted);text-decoration:none;display:inline-flex;align-items:center;justify-content:center;min-height:32px;min-width:24px}nav .menu a:hover{color:var(--pink)}
h1{font-family:var(--display);font-weight:400;font-size:clamp(32px,8vw,50px);line-height:1.2;margin:0 0 12px;text-wrap:balance}
h1 span{background:linear-gradient(var(--pink),var(--pink)) 0 .155em/100% 1.21em no-repeat;padding:0 .15em;-webkit-box-decoration-break:clone;box-decoration-break:clone}
h2{font-family:var(--display);font-weight:400;font-size:28px;line-height:1.15;margin:36px 0 8px;color:var(--fg)}
h2::before{content:"";display:inline-block;width:10px;height:22px;background:var(--cyan);margin-right:10px;vertical-align:-2px}
.meta{color:var(--muted);font-size:14px;margin:0 0 20px}.lede{font-size:19px;color:var(--fg)}
a{color:var(--cyan)}p{margin:0 0 14px}ul.list{padding-left:22px}ul.list li{margin-bottom:8px}
.video{position:relative;aspect-ratio:16/9;border-radius:14px;overflow:hidden;border:1px solid var(--line);margin:20px 0;background:#000}
.video iframe{position:absolute;inset:0;width:100%;height:100%;border:0}
.box{background:var(--panel);border:1px solid var(--line);border-radius:14px;padding:18px;margin:24px 0}
.box h3{margin:0 0 10px;font-size:14px;text-transform:uppercase;letter-spacing:.1em;color:var(--cyan)}
.note{border-left:4px solid var(--pink);background:var(--panel);padding:12px 16px;border-radius:0 10px 10px 0;margin:20px 0}
.btns{display:grid;gap:8px}.item{display:grid;grid-template-columns:1fr auto;align-items:center;column-gap:12px;gap:12px;padding:14px 16px;border-radius:10px;background:var(--panel-2);color:var(--fg);text-decoration:none;font-weight:700;line-height:1.3}
.item span{color:var(--pink);font-size:20px;grid-column:2;grid-row:1/3}.item small{grid-column:1;grid-row:2;color:var(--muted);font-weight:500;font-size:13px}
.item:hover,.item:focus-visible{outline:2px solid var(--pink);outline-offset:2px}
.cards{display:grid;gap:12px}.card{display:block;background:var(--panel);border:1px solid var(--line);border-radius:14px;padding:16px 18px;color:var(--fg);text-decoration:none}
.card:hover{border-color:var(--pink)}.card b{font-size:18px;display:block;line-height:1.3}.card small{color:var(--muted)}
.sources{font-size:14px;color:var(--muted)}.sources a{word-break:break-word}
footer{margin-top:44px;color:var(--muted);font-size:13px;border-top:1px solid var(--line);padding-top:16px}
.banner{position:relative;display:flex;align-items:flex-end;aspect-ratio:16/9;border-radius:16px;overflow:hidden;border:1px solid var(--line);margin:0 0 16px;background:var(--panel)}
.banner img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;object-position:right center}
.banner::after{content:"";position:absolute;inset:0;background:linear-gradient(90deg,rgba(13,7,23,.88) 0%,rgba(13,7,23,.5) 42%,rgba(13,7,23,0) 72%)}
.ill{position:absolute;right:8px;bottom:6px;z-index:2;font:600 11px/1.4 var(--body);color:#e9def7;background:rgba(13,7,23,.62);padding:2px 8px;border-radius:999px;letter-spacing:.02em}
.artfig{margin:18px 0;border-radius:16px;overflow:hidden;border:1px solid var(--line);background:var(--panel)}.artfig picture,.artfig img{display:block;width:100%;height:auto}.artfig figcaption{padding:8px 12px;font-size:13px;color:#b7a9cf}
.banner h1{position:relative;z-index:1;margin:0;padding:18px 20px;max-width:68%}
.related{margin-top:34px}
.watch{display:flex;flex-direction:column;background:#d6006f;color:#fff;text-decoration:none;font-weight:800;font-size:17px;border-radius:12px;padding:12px 16px;margin:0 0 22px}
.watch small{font-weight:600;font-size:13px}
table{width:100%;border-collapse:collapse;margin:10px 0 16px;font-size:16px}
th,td{text-align:left;padding:10px 8px;border-bottom:1px solid var(--line);vertical-align:top}
th{color:var(--cyan);font-size:12px;letter-spacing:.08em;text-transform:uppercase}
tr:nth-child(even) td{background:rgba(255,255,255,.035)}
.toc{background:var(--panel);border:1px solid var(--line);border-radius:14px;padding:14px 16px;margin:0 0 22px;display:grid;gap:2px}
.toc b{font-size:12px;letter-spacing:.08em;text-transform:uppercase;color:var(--cyan);margin-bottom:4px}
.toc a{color:var(--fg);text-decoration:none;padding:7px 0;border-bottom:1px solid var(--line);font-weight:700;font-size:15px}
.toc a:last-child{border-bottom:0}
h2[id]{scroll-margin-top:16px}
.search{display:flex;align-items:center;gap:10px;margin:0 0 16px}
.search input{flex:1;font:inherit;font-size:16px;padding:13px 16px;border-radius:12px;border:1px solid var(--line);background:var(--panel);color:var(--fg)}
.search input:focus{outline:2px solid var(--pink);border-color:transparent}
.search span{color:var(--muted);font-size:13px;white-space:nowrap}
footer a{display:inline-block;padding:6px 0}
.lead{display:block;width:100%;height:auto;aspect-ratio:40/21;border-radius:14px;margin:4px 0 18px;border:1px solid var(--line);background:var(--panel-2)}
.card.pic{display:grid;grid-template-columns:128px 1fr;gap:14px;align-items:start;padding:12px}@media(max-width:639px){.card.pic{grid-template-columns:1fr;gap:10px}.card.pic b{font-size:18px}}
.card.pic img{display:block;width:100%;height:auto;aspect-ratio:40/21;border-radius:8px;background:var(--panel-2)}
.card.pic b{font-size:16px}.card.pic small{display:-webkit-box;-webkit-line-clamp:3;-webkit-box-orient:vertical;overflow:hidden;margin-top:4px}
@media(min-width:600px){.banner{aspect-ratio:21/9}.card.pic{grid-template-columns:200px 1fr;gap:16px}.card.pic b{font-size:18px}}"""

from PIL import Image, ImageDraw, ImageFont, ImageFilter
STUDIO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# pin id (or "cat:<category>") -> the guide that answers it, per language (checked to exist at build time)
PIN_GUIDES = {
    "flip-flop-house-shoe-store": {"en": "/guides/gta-6-shoe-stores/", "es": "/es/guias/tienda-de-zapatos-gta-6/"},
    "cat:eggs": {"en": "/guides/gta-6-easter-eggs/", "es": "/es/guias/secretos-gta-6/"},
    "moses-sell-stolen-cars": {"en": "/guides/gta-6-stolen-cars-guide/", "es": "/es/guias/carros-robados-gta-6/"},
    "christmas-house": {"en": "/guides/gta-6-christmas-house/", "es": "/es/guias/casa-de-navidad-gta-6/"},  # Dec 24
    "ghost-ship-st-lucia-lighthouse": {"en": "/guides/gta-6-ghost-ship/", "es": "/es/guias/barco-fantasma-gta-6/"},  # Dec 24
    "tree-effigies": {"en": "/guides/gta-6-easter-eggs/", "es": "/es/guias/secretos-gta-6/"},
    "giant-crab": {"en": "/guides/gta-6-safe-codes/", "es": "/es/guias/codigos-cajas-fuertes-gta-6/"},  # Jan 1: its password is there
}
from studio.sitelinks import BEACON as CF_LOADER, OLD_BEACON_RE  # Nov 29: counter with a "don't count me" switch
# Dec 7 map release (website freeze until then; docs/DEC7-RELEASE.md): registry labels, category pages, better search,
# copy link, full screen. Built ONLY with VR_MAP_V2=1; unset or 0 builds today's site byte for byte (tests/test_map_v2_build.py)
def _map_v2_switch():  # VR_MAP_V2 in the environment wins (tests, staging); otherwise config/map-v2.json "enabled"
    v = os.environ.get("VR_MAP_V2")
    if v is None:
        try:
            v = "1" if json.loads(open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "config", "map-v2.json")).read()).get("enabled") else ""
        except (OSError, ValueError):
            v = ""
    return v.strip().lower() in ("1", "true", "yes", "on")


MAP_V2 = _map_v2_switch()  # same rule as studio.mapv2.enabled(); switched on Dec 7 by python -m studio.mapv2_release activate
if MAP_V2:
    from studio import mapv2 as _mapv2
    _REG = _mapv2.load_registry()
FONT_H = os.path.join(STUDIO, "assets/fonts/Anton.ttf"); FONT_B = os.path.join(STUDIO, "assets/fonts/Montserrat.ttf")
OFFICIAL = os.path.join(STUDIO, "media/official")
# English page path -> Spanish page path (hreflang pairs)
ALT = {"guides/gta-6-cheats/": "es/guias/trucos-gta-6/", "guides/gta-6-storage/": "es/guias/espacio-gta-6/",
       "guides/gta-6-unlock-time/": "es/guias/hora-de-lanzamiento-gta-6/", "guides/gta-6-pc-release-date/": "es/guias/gta-6-pc/",
       "guides/gta-6-launch-live/": "es/guias/gta-6-lanzamiento-en-vivo/", "guides/": "es/guias/"}  # Nov 30: Spanish hub = /es/guias/
ALT.update({v: k for k, v in list(ALT.items())})
from studio import sitehelp as _help  # Dec 24 (owner, brand-lanes-dec24): /help/ + /es/ayuda/, words in site/help/*.json
ALT.update(_help.alt_pairs())
from studio import nightclock as _night  # Dec 27: /night/ + /es/noche/ and the play-along bar, data in site/night.json
ALT.update(_night.alt_pairs())

def _shop_pages():
    try:
        return set(json.load(open(os.path.join(STUDIO, "rights", "licensing-requests.json")))
                   .get("commercial_baseline", {}).get("affiliate_pages", []))
    except (OSError, ValueError):
        return set()


import datetime as _dt
# Christmas 2026 campaign (owner Dec 2): a seasonal menu entry that removes itself after Jan 3 (no manual cleanup).
# Dec 23 (review): the season ends on the ET date (a build after 7 PM ET on Jan 3 is already Jan 4 in UTC)
from zoneinfo import ZoneInfo as _ZoneInfo  # noqa: E402
SEASON_ON = _dt.datetime.now(_ZoneInfo("America/New_York")).date() <= _dt.date(2027, 1, 3)
SEASON_NAV = ({"en": '<a href="/guides/gta-6-gift-guide/">🎁 Gifts</a>', "es": '<a href="/es/guias/regalos-gta-6/">🎁 Regalos</a>'}
              if SEASON_ON else {"en": "", "es": ""})
HOLIDAY_SLUGS = ("gta-6-gift-guide", "regalos-gta-6")  # Christmas 2026 campaign pages (owner Dec 2)
# Dec 23 (upgrade scan CAL-3): after the season (same date as SEASON_NAV) the gift pages ("Gift Guide 2026", "Navidad
# 2026") stop being PROMOTED: no related-guide card, no Spanish home "Lo más buscado" card. The pages, the guide hubs'
# full lists, /gifts, /regalos and the /v/gifts-* links stay (10 public Shorts point to them).
UNPROMOTED = () if SEASON_ON else HOLIDAY_SLUGS


def shop_bg(slug):
    """Nov 29 (owner: "original visuals for shopping pages"): pages with affiliate links use our own AI illustrations
    (rights: ai-backgrounds) instead of Rockstar screenshots, while licensing is pending."""
    for keys, bg in ((("storage", "ssd", "almacenamiento", "espacio", "ps5-pro", "settings"), "tested-lab"),
                     (("deal", "ofertas", "black-friday", "price", "precio", "gift", "edition"), "deals-gear"),
                     ((), "night-streets")):
        if not keys or any(k in slug for k in keys):
            return bg


def pin_class(p):
    """How a map pin is known (Nov 29 labels; Nov 30: public counts come from this same function):
    first = our own first-hand test record; official = a place name printed on Rockstar's map; reported = listed by
    2+ guides (not tested by us); unconfirmed = fewer than 2."""
    return ("first" if p.get("first_hand") else "official" if p["cat"] == "places"
            else "reported" if len(p.get("src") or []) >= 2 else "unconfirmed")

def card(name, line1, line2, shot=None, bg=None, note=None):
    """1200x630 share image (og:image) in the channel style. Returns its URL. bg = one of our AI backgrounds."""
    W, H = 1200, 630
    im = Image.new("RGB", (W, H), "#0d0717")
    src = next((x for x in (os.path.join(AI_BG, (bg or "") + ".jpg"), os.path.join(OWNER_ART, (bg or "") + ".jpg"))
                if bg and os.path.exists(x)), None)
    if src and os.path.exists(src) or shot and os.path.exists(os.path.join(OFFICIAL, shot)):
        _hd = os.path.join(STUDIO, "media", "official-hd", shot or "")  # Nov 24: 4K original when present (studio.officialhd)
        ph = Image.open(src if src and os.path.exists(src) else _hd if shot and os.path.exists(_hd)
                        else os.path.join(OFFICIAL, shot)).convert("RGB")
        r = max(W / ph.width, H / ph.height); ph = ph.resize((int(ph.width * r) + 1, int(ph.height * r) + 1), Image.LANCZOS)
        ph = ph.crop(((ph.width - W) // 2, (ph.height - H) // 2, (ph.width - W) // 2 + W, (ph.height - H) // 2 + H))
        im.paste(ph)
        shade = Image.new("L", (W, H)); sd = ImageDraw.Draw(shade)
        for x in range(W): sd.line([(x, 0), (x, H)], fill=int(235 - 150 * x / W))
        im = Image.composite(Image.new("RGB", (W, H), "#0d0717"), im, shade)
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W, 10], fill="#ff1f8e"); d.rectangle([0, H - 10, W, H], fill="#00e5d2")
    fb = ImageFont.truetype(FONT_H, 40)
    d.text((60, 48), "VICE", font=fb, fill="#f4eefc"); d.text((60 + d.textlength("VICE ", font=fb), 48), "REPLAY", font=fb, fill="#00e5d2")
    def fit(text, maxw, size):
        while size > 40:
            f = ImageFont.truetype(FONT_H, size)
            if d.textlength(text, font=f) <= maxw: return f
            size -= 4
        return ImageFont.truetype(FONT_H, size)
    f1 = fit(line1, 1080, 120); d.text((60, 200), line1, font=f1, fill="#ffffff")
    y2 = 200 + f1.size + 48
    f2 = fit(line2, 1040, 104); w2 = d.textlength(line2, font=f2)
    d.rectangle([48, y2 - 6, 60 + w2 + 18, y2 + f2.size + 22], fill="#ff1f8e"); d.text((60, y2), line2, font=f2, fill="#ffffff")
    d.text((60, H - 70), "vicereplay.com", font=ImageFont.truetype(FONT_B, 28), fill="#b7a9cf")
    if note:  # Nov 30: illustrations are labelled as such
        fn = ImageFont.truetype(FONT_B, 22); d.text((W - 60 - d.textlength(note, font=fn), H - 64), note, font=fn, fill="#e9def7")
    os.makedirs(os.path.join(SITE, "og"), exist_ok=True)
    im.save(os.path.join(SITE, "og", name + ".jpg"), quality=85)
    os.makedirs(os.path.join(SITE, "og", "t"), exist_ok=True)  # small copy for the picture cards on the guide lists
    im.resize((960, 504), Image.LANCZOS).save(os.path.join(SITE, "og", "t", name + ".webp"), quality=74, method=6)  # 2x for phone screens (Nov 24)
    return f"{DOMAIN}/og/{name}.jpg"

AI_BG = os.path.join(STUDIO, "assets/ai-backgrounds")  # AI illustrations, cleared for vicereplay.com (rights: ai-backgrounds)
def banner_img(name):
    """assets/ai-backgrounds/<name>.jpg -> /img/<name>-720.webp + -1440.webp. Returns the <img> tag."""
    os.makedirs(os.path.join(SITE, "img"), exist_ok=True)
    src = Image.open(os.path.join(AI_BG, name + ".jpg")).convert("RGB")
    for w in (720, 1440):
        out = os.path.join(SITE, "img", f"{name}-{w}.webp")
        if not os.path.exists(out) or os.path.getmtime(out) < os.path.getmtime(os.path.join(AI_BG, name + ".jpg")):
            src.resize((w, round(w * src.height / src.width)), Image.LANCZOS).save(out, quality=80, method=6)
    return (f'<img src="/img/{name}-720.webp" srcset="/img/{name}-720.webp 720w, /img/{name}-1440.webp 1440w" '
            f'sizes="(min-width: 760px) 720px, 100vw" width="1440" height="810" alt="" fetchpriority="high">')

# Nov 30 (owner: "VISUAL ASSETS AND WEBSITE DESIGN IMPROVEMENTS"): the owner's AI-assisted illustrations
# (rights/registry.json owner-ai-art-2026-11-30). Each is cropped to keep its subject, then served as AVIF + WebP in
# several widths through <picture> with its real width/height (no layout shift); always labelled as an illustration.
OWNER_ART = os.path.join(STUDIO, "assets/owner-art")
ART = {  # name: (crop as fractions of the original: left, top, right, bottom)
    "skyline-tools": (0.111, 0, 1, 1),         # 16:9 from 2:1, right-aligned: open sky for text, skyline + car kept
    "boulevard-panorama": (0.4075, 0, 1, 1),   # 16:9 from 3:1, right-aligned: neon street, car, skyline
    "community-map": (0, 0, 1, 1),
    "coastal-map-dusk": (0, 0, 1, 1),
    "coastal-aerial": (0.2311, 0.1353, 1, 1),  # 16:9, drops the baked-in English badge (we add a translated label)
}
ART_WIDTHS = (480, 800, 1120, 1600)
ILL = {"en": "Illustration", "es": "Ilustración"}

def art_files(name):
    """Writes /img/art/<name>-<w>.avif|.webp once per source change. Returns (widths, width, height) of the crop."""
    src = os.path.join(OWNER_ART, name + ".jpg")
    im = Image.open(src).convert("RGB")
    l, t, r, b = ART[name]
    im = im.crop((round(l * im.width), round(t * im.height), round(r * im.width), round(b * im.height)))
    out_dir = os.path.join(SITE, "img", "art"); os.makedirs(out_dir, exist_ok=True)
    widths = [w for w in ART_WIDTHS if w <= im.width] or [im.width]
    for w in widths:
        h = round(w * im.height / im.width)
        for ext, kw in (("avif", {"quality": 52, "speed": 4}), ("webp", {"quality": 78, "method": 6})):
            out = os.path.join(out_dir, f"{name}-{w}.{ext}")
            if not os.path.exists(out) or os.path.getmtime(out) < os.path.getmtime(src):
                im.resize((w, h), Image.LANCZOS).save(out, **kw)
    return widths, im.width, im.height

def art_picture(name, alt, sizes, eager=False):
    """<picture>: AVIF first, WebP fallback, real width/height; eager + high priority only for the page's top image."""
    widths, W, H = art_files(name)
    srcset = lambda ext: ", ".join(f"/img/art/{name}-{w}.{ext} {w}w" for w in widths)
    mid = widths[min(1, len(widths) - 1)]
    load = 'fetchpriority="high"' if eager else 'loading="lazy" decoding="async"'  # the top image decodes in step with paint
    return (f'<picture><source type="image/avif" srcset="{srcset("avif")}" sizes="{sizes}">'
            f'<source type="image/webp" srcset="{srcset("webp")}" sizes="{sizes}">'
            f'<img src="/img/art/{name}-{mid}.webp" width="{W}" height="{H}" alt="{alt}" {load}></picture>')

def art_banner(h1_html, name, alt, lang="en"):
    """Page header on one of the owner's illustrations, labelled as an illustration."""
    # phones get ~2x density (3x screens would pull the 1120px file: slower first paint, no visible gain)
    return (f'<div class="banner">{art_picture(name, alt, "(min-width: 760px) 720px, 67vw", eager=True)}'
            f'<span class="ill">{ILL[lang]}</span><h1>{h1_html}</h1></div>')

def art_figure(name, alt, caption, lang="en"):
    """Below-the-fold illustration with a caption (lazy)."""
    return (f'<figure class="artfig">{art_picture(name, alt, "(min-width: 760px) 720px, 100vw")}'
            f'<figcaption>{caption}</figcaption></figure>')

def banner(h1_html, name):
    """Page header: the h1 over a neon illustration (dark left side, art on the right)."""
    return f'<div class="banner">{banner_img(name)}<h1>{h1_html}</h1></div>'

def hero_media():
    """Homepage hero: assets/intro/sting.mp4 -> /img/hero.mp4 (silent, 960x540) + /img/hero-poster.webp (first frame)."""
    import shutil, subprocess
    sting = os.path.join(STUDIO, "assets/intro/sting.mp4"); os.makedirs(os.path.join(SITE, "img"), exist_ok=True)
    mp4, poster = os.path.join(SITE, "img", "hero.mp4"), os.path.join(SITE, "img", "hero-poster.webp")
    if not os.path.exists(sting) or not shutil.which("ffmpeg"): return
    if os.path.exists(mp4) and os.path.getmtime(mp4) >= os.path.getmtime(sting): return
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", sting, "-an", "-vf", "scale=960:540", "-c:v", "libx264", "-crf", "27",
                    "-preset", "slow", "-pix_fmt", "yuv420p", "-movflags", "+faststart", mp4], check=True)
    tmp = os.path.join(SITE, "img", "_poster.png")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", sting, "-frames:v", "1", "-vf", "scale=1280:720", tmp], check=True)
    Image.open(tmp).convert("RGB").save(poster, quality=80, method=6); os.remove(tmp)
hero_media()
banner_img("deals-gear")  # used by the hand-written gear/ page

ES_MONTHS = ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto", "septiembre", "octubre",
             "noviembre", "diciembre"]


def today_et():
    """Today's date in Eastern time (the site's day), ISO."""
    from zoneinfo import ZoneInfo
    return _dt.datetime.now(ZoneInfo("America/New_York")).date().isoformat()


def nice_date(iso, lang="en"):
    """"November 24, 2026" / "24 de noviembre de 2026" (Nov 24 audit: Spanish pages said "Actualizado el November 24")."""
    d = __import__("datetime").date.fromisoformat(iso)
    return f"{d.day} de {ES_MONTHS[d.month - 1]} de {d.year}" if lang == "es" else d.strftime("%B %-d, %Y")


def tag_title(title):
    """<title>: Google shows ~60 characters; drop the " · Vice Replay" brand when it would push a title past that."""
    suffix = " · Vice Replay"
    if title.endswith(suffix) and len(title) > 62:
        return title[: -len(suffix)]
    return title


def tag_desc(desc, n=158):
    """Meta description: Google cuts ~160 characters. Keep whole sentences when we can, else cut at a word with "…"."""
    desc = " ".join(desc.split())
    if len(desc) <= n:
        return desc
    cut = desc[:n]
    end = max(cut.rfind(". "), cut.rfind("? "), cut.rfind("! "))
    if end >= 90:
        return cut[: end + 1]
    return cut[: cut.rfind(" ")].rstrip(",;:") + "…"


MAPS_IMG = __import__("re").compile(r'<img src="/img/maps/([\w-]+)\.jpg" width="(\d+)" height="(\d+)"')


def light_maps(body):
    """Nov 24 audit: the HD map pictures (0.6-1.6 MB JPGs) loaded inline and made phones wait 4-7 s. Show a 1080-px WebP
    (~10x smaller) on the page; the link around it still opens the full HD JPG for zooming."""
    def swap(m):
        name, w, h = m.group(1), int(m.group(2)), int(m.group(3))
        src = os.path.join(SITE, "img", "maps", name + ".jpg")
        out = os.path.join(SITE, "img", "maps", name + "-1080.webp")
        if not os.path.exists(src):
            return m.group(0)
        if not os.path.exists(out) or os.path.getmtime(out) < os.path.getmtime(src):
            im = Image.open(src).convert("RGB")
            if im.width > 1080:
                im = im.resize((1080, round(1080 * im.height / im.width)), Image.LANCZOS)
            im.save(out, quality=80, method=6)
        nh = round(1080 * h / w) if w > 1080 else h
        return f'<img src="/img/maps/{name}-1080.webp" width="{min(w, 1080)}" height="{nh}"'
    return MAPS_IMG.sub(swap, body)


def disclose_first(body, lang="en"):
    """Nov 29 affiliate audit (Amazon Associates + FTC: disclosure before the link): a page whose first tagged
    amazon.com link comes before the disclosure gets one short disclosure line ahead of it."""
    import re as _r
    link = _r.search(r'<a [^>]*href="https?://(www\.)?amazon\.com/(?!gp/help)[^"]*"', body)  # tagged later if not yet
    if not link:
        return body
    disc = _r.search(r"(?i)as an amazon associate i earn from qualifying purchases|como afiliado de amazon", body)
    if disc and disc.start() < link.start():
        return body
    line = ('<p class="fine" style="margin:6px 0 10px">Como afiliado de Amazon, gano una comisión por las compras que cumplen '
            'los requisitos (As an Amazon Associate I earn from qualifying purchases). Los enlaces a Amazon de esta página son de afiliado.</p>'
            if lang == "es" else '<p class="fine" style="margin:6px 0 10px">As an Amazon Associate I earn from qualifying purchases. '
            'Amazon links on this page are affiliate links, at no extra cost to you.</p>')
    blocks = list(_r.finditer(r'<(p|div|section|ul|h2)[\s>]', body))
    at = next((b.start() for b in reversed(blocks) if b.start() < link.start()), link.start())
    return body[:at] + line + body[at:]


# Dec 23 (upgrade scan round 2 SEO-2): each language's pages advertise their own RSS feed (all 42 Spanish pages pointed
# feed readers at the English /feed.xml); write_feeds_404_manifest writes both with these titles
FEEDS = {"en": ("/feed.xml", "Vice Replay: GTA 6 news and guides"),
         "es": ("/es/feed.xml", "Vice Replay en español: guías de GTA 6")}


def menu_es(path):
    """The Spanish menu links; "EN" goes to the page's English pair (else the English home)."""
    return f'<a href="/es/guias/gta-6-lanzamiento-en-vivo/">Noticias</a><a href="/es/guias/mapa-gta-6/">Mapa</a><a href="/es/progreso/">Progreso</a><a href="/es/guias/">Guías</a>{SEASON_NAV["es"]}<a href="/es/equipo/">Equipo</a><a href="{YT_ES}" target="_blank" rel="noopener">YouTube</a><a href="/{ALT.get(path, "")}" hreflang="en">EN</a>'


FOOT_ES = 'Prensa, correcciones y negocios: <a href="mailto:contact@vicereplay.com">contact@vicereplay.com</a> · <a href="/es/contacto/">Contacto</a> · <a href="/es/acerca/">Quiénes somos</a> · <a href="/es/guias/mapa-gta-6/">Mapa de GTA 6</a> · <a href="/es/privacidad/">Privacidad</a> · <a href="/terms/" hreflang="en">Términos</a><br>Vice Replay es un canal de fans y no está afiliado con Rockstar Games ni con Take-Two Interactive. Grand Theft Auto y GTA son marcas de Take-Two Interactive. Como afiliado de Amazon, gano una comisión por las compras que cumplen los requisitos (As an Amazon Associate I earn from qualifying purchases): algunos enlaces de este sitio son de afiliado, sin costo extra para ti.'


def page(path, title, desc, body, image=None, jsonld=None, lang="en", canonical=None):
    body = disclose_first(light_maps(body), lang)
    if lang == "es":  # Dec 6 audit #5: shared helpers write English labels; Spanish pages get Spanish ones
        body = body.replace(SOURCES_EN, SOURCES_ES)
    # Dec 6 audit #1: a dated item (<li data-ends="YYYY-MM-DD">, e.g. an upcoming event) leaves the page after that day
    # (ET); studio.sitecheck flags one that's still published
    body = _re.sub(r'<li data-ends="(\d{4}-\d{2}-\d{2})"[^>]*>.*?</li>\n?',
                   lambda m: "" if m.group(1) < today_et() else m.group(0), body, flags=_re.S)
    body = __import__("re").sub(r"<h1>(.*?)</h1>", lambda m: "<h1>" + m.group(1).replace("GTA 6", "GTA&nbsp;6") + "</h1>", body, flags=16)  # never split "GTA 6" (16 = re.S)
    url = f"{DOMAIN}/{path}" if path else DOMAIN + "/"
    image = image or f"{DOMAIN}/og/default{'-es' if lang == 'es' else ''}.jpg"
    alt = ""
    if path in ALT:
        en, es = (path, ALT[path]) if lang == "en" else (ALT[path], path)
        alt = f'<link rel="alternate" hreflang="en" href="{DOMAIN}/{en}"><link rel="alternate" hreflang="es" href="{DOMAIN}/{es}"><link rel="alternate" hreflang="x-default" href="{DOMAIN}/{en}">'
    jsonld = list(jsonld or [])
    if path.startswith(("guides/", "es/guias/")) and path not in ("guides/", "es/guias/"):  # breadcrumbs for guide pages
        # Nov 30 (Spanish SEO audit): Spanish pages start at the Spanish home and go through the Spanish hub /es/guias/
        hub = ("Guías", f"{DOMAIN}/es/guias/") if lang == "es" else ("Guides", f"{DOMAIN}/guides/")
        home = ("Vice Replay en español", f"{DOMAIN}/es/") if lang == "es" else ("Vice Replay", DOMAIN + "/")
        jsonld.append({"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": home[0], "item": home[1]},
            {"@type": "ListItem", "position": 2, "name": hub[0], "item": hub[1]},
            {"@type": "ListItem", "position": 3, "name": title, "item": url}]})
    # "</" escaped: text with "</script>" in it can't end the data block early
    ld = "".join('<script type="application/ld+json">' + json.dumps(j, ensure_ascii=False).replace("</", "<\\/") + "</script>"
                 for j in jsonld)
    if lang == "es":
        menu, foot = menu_es(path), FOOT_ES
    else:
        menu = f'<a href="/guides/gta-6-launch-live/">News</a><a href="/guides/gta-6-map-leonida-places/">Map</a><a href="/progress/">Tracker</a><a href="/guides/">Guides</a>{SEASON_NAV["en"]}<a href="/gear/">Gear</a><a href="{YT}" target="_blank" rel="noopener">YouTube</a>' + (f'<a href="/{ALT[path]}" hreflang="es">ES</a>' if path in ALT else "")
        foot = 'Press, corrections &amp; business: <a href="mailto:contact@vicereplay.com">contact@vicereplay.com</a> · <a href="/contact/">Contact</a> · <a href="/about/">About us</a> · <a href="/guides/gta-6-map-leonida-places/">GTA 6 map</a> · <a href="/links/">All our links</a> · <a href="/privacy/">Privacy</a> · <a href="/terms/">Terms</a><br>Vice Replay is a fan channel and is not affiliated with Rockstar Games or Take-Two Interactive. Grand Theft Auto and GTA are trademarks of Take-Two Interactive. As an Amazon Associate I earn from qualifying purchases: some links on this site are affiliate links, at no extra cost to you.'
    doc = f"""<!doctype html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>{html.escape(tag_title(title))}</title>
<meta name="description" content="{html.escape(tag_desc(desc))}">
<link rel="canonical" href="{DOMAIN + "/" + canonical if canonical else url}">{alt}
<meta name="robots" content="index,follow,max-image-preview:large">
<meta property="og:type" content="{'article' if 'guid' in path else 'website'}"><meta property="og:title" content="{html.escape(title)}"><meta property="og:description" content="{html.escape(tag_desc(desc, 200))}">
<meta property="og:url" content="{url}"><meta property="og:site_name" content="Vice Replay"><meta property="og:locale" content="{"es_MX" if lang == "es" else "en_US"}"><meta property="og:image" content="{image}"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image"><meta name="twitter:title" content="{html.escape(title)}"><meta name="twitter:description" content="{html.escape(tag_desc(desc, 200))}"><meta name="twitter:image" content="{image}">
<meta name="theme-color" content="#0d0717">
<link rel="icon" href="/favicon.png"><link rel="apple-touch-icon" href="/favicon.png"><link rel="manifest" href="/site.webmanifest"><link rel="alternate" type="application/rss+xml" title="{html.escape(FEEDS["es" if lang == "es" else "en"][1])}" href="{FEEDS["es" if lang == "es" else "en"][0]}">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Anton&family=Montserrat:wght@500;700;800&display=swap">
<style>{CSS}</style>{ld}
</head>
<body>
<div class="wrap">
<nav><a class="brand" href="{'/es/' if lang == 'es' else '/'}">VICE <b>REPLAY</b></a><div class="menu">{menu}</div></nav>
<main>
{body}
</main>
<footer>{foot}</footer>
</div>
{CF_LOADER}
</body>
</html>
"""
    d = os.path.join(SITE, path)
    os.makedirs(d, exist_ok=True)
    open(os.path.join(d, "index.html"), "w").write(tag_amazon(doc))

try:  # Nov 29: YouTube status of every embedded video (studio.related writes it after a live API check)
    VSTAT = json.load(open(os.path.join(STUDIO, "site", "video-status.json"))).get("videos", {})
except (OSError, ValueError):
    VSTAT = {}


def video_ok(vid):
    """False only when YouTube says the video isn't public (private/deleted embeds show 'Video unavailable')."""
    st = VSTAT.get(vid)
    return not st or st.get("privacy") == "public"


def video_ld(body, page_url, desc):
    """VideoObject for the first public embedded video on a page, from YouTube's own metadata (name, date, length)."""
    m = _re.search(r"youtube-nocookie\.com/embed/([A-Za-z0-9_-]{11})", body)
    st = VSTAT.get(m.group(1)) if m else None
    if not st or st.get("privacy") != "public" or not st.get("published"):
        return None
    vid = m.group(1)
    return {"@context": "https://schema.org", "@type": "VideoObject", "name": st["title"][:100], "description": desc[:300],
            "thumbnailUrl": [f"https://i.ytimg.com/vi/{vid}/hqdefault.jpg"], "uploadDate": st["published"],
            "duration": st.get("duration"), "embedUrl": f"https://www.youtube.com/embed/{vid}",
            "contentUrl": f"https://www.youtube.com/watch?v={vid}", "url": page_url}


def video(vid, title):
    if not video_ok(vid):
        return ""
    return f'<div class="video"><iframe src="https://www.youtube-nocookie.com/embed/{vid}" title="{html.escape(title)}" loading="lazy" allow="accelerometer; encrypted-media; gyroscope; picture-in-picture; fullscreen" allowfullscreen></iframe></div>'

# Dec 24: no length, price or delivery promise typed here (Amazon's page can't always be re-read). The guides inside the
# running hardware-bridge-2026-12 experiment keep the label they started with (content/learn/experiments.json): drop
# PRIME_LABEL_KEPT once that experiment is closed.
PRIME_LABEL = "Amazon Prime trial: see today's terms on Amazon"
PRIME_LABEL_KEPT = "Free 30-day Amazon Prime trial: fast delivery"
PRIME_KEPT_ON = {"gta-6-ps5-pro-worth-it", "gta-6-storage", "espacio-gta-6"}


def gearbox(items, intro="Short on space for GTA 6? PlayStation says to clear at least 212 GB on a PS5; on Xbox, check the size on the game's store page. These links show current options and prices:"):
    items = list(items) + [(PRIME_LABEL, "https://www.amazon.com/tryprimefree")]
    lis = "".join(f'<a class="item" href="{amz(q)}" target="_blank" rel="sponsored noopener">{html.escape(label)}<span aria-hidden="true">→</span></a>' for label, q in items)
    # Nov 29 affiliate audit: the disclosure sits ABOVE the links (it used to follow them)
    return f'<div class="box"><h3>Gear for GTA 6 (affiliate links)</h3><p class="sources" style="margin:0 0 8px">Affiliate links: as an Amazon Associate I earn from qualifying purchases, at no extra cost to you. We haven\'t tested these products; check reviews and compatibility before you buy.</p><p>{intro}</p><div class="btns">{lis}</div><p class="sources" style="margin:10px 0 0"><a href="/gear/">All gear picks</a></p></div>'

STORAGE = [("PS5 SSD with heatsink: Samsung 990 PRO 1 TB (Samsung lists it as PS5-compatible)", "https://www.amazon.com/dp/B0BHJGV9WR"),
           ("Xbox Series X|S expansion card: SanDisk Optimus GX C50 2 TB (officially licensed)", "https://www.amazon.com/dp/B0H8YDQQKW")]
# Nov 30: the two search queries returned unofficial adapters (Xbox) or a bot check (PS5); these listings were read
# directly on amazon.com (in stock, sold by Amazon.com) and match PlayStation's M.2 rules / Xbox's expansion-card rule
GAME = [("GTA 6 for PS5", "https://www.amazon.com/dp/B0H6K928WL"), ("GTA 6 for Xbox Series X|S", "https://www.amazon.com/dp/B0H6K49W6Y")]

GEAR = [("PS5 controller: DualSense wireless (Midnight Black)", "https://www.amazon.com/dp/B0FY6Y9WZT"),
        ("Xbox controller: Xbox Wireless Controller + USB-C cable", "https://www.amazon.com/dp/B0F1J1JTKP"),
        ("PS5 headset: PlayStation PULSE wireless", "https://www.amazon.com/dp/B0HNMCHPBB"),
        ("Xbox headset: Xbox Wireless Headset", "https://www.amazon.com/dp/B0DH689JGY")]
# Nov 30 (affiliate-link-verification.md): one console-matched headset each instead of a mixed PS5/Xbox search;
# both listings read directly on amazon.com (in stock, sold by Amazon.com); an Xbox controller added for Xbox owners
# Dec 1 (buying-guides-improvements.md C3): the two controller SEARCHES became the verified listings (Amazon.com seller,
# read Dec 1 01:30 UTC in merchant-comparison.md); a search shows mixed sellers and no compatibility note

SOURCES_EN, SOURCES_ES = '<div class="sources"><h2>Sources</h2>', '<div class="sources"><h2>Fuentes</h2>'


def prime_box(lang="en"):
    """Dec 28: what stays at the bottom of the deals pages after the accessory picks moved up: the Prime link alone."""
    if lang == "es":
        t, d, i = ("¿Compras en Amazon? (enlace de afiliado)", "Enlace de afiliado: como afiliado de Amazon, gano una comisión por las compras que cumplen los requisitos, sin costo extra para ti.",
                   "Revisa las condiciones de hoy antes de activar una prueba de Prime: puede renovarse como plan de pago si no la cancelas.")
    else:
        t, d, i = ("Ordering from Amazon? (affiliate link)", "Affiliate link: as an Amazon Associate I earn from qualifying purchases, at no extra cost to you.",
                   "Check today's terms before you start a Prime trial: it can renew as a paid plan unless you cancel.")
    label = "Prueba de Amazon Prime: ver las condiciones de hoy en Amazon" if lang == "es" else PRIME_LABEL
    return (f'<div class="box"><h3>{t}</h3><p class="sources" style="margin:0 0 8px">{d}</p><p>{i}</p><div class="btns">'
            f'<a class="item" href="{amz("https://www.amazon.com/tryprimefree")}" target="_blank" rel="sponsored noopener">{html.escape(label)}<span aria-hidden="true">→</span></a></div></div>')


def sources(lst, lang="en"):  # Amazon listings cited as a source are affiliate links: rel="sponsored" (Nov 24 review)
    return (SOURCES_ES if lang == "es" else SOURCES_EN) + '<ul class="list">' + "".join(
        f'<li><a href="{u}" target="_blank" rel="{"sponsored noopener" if "amazon." in u else "noopener"}">{html.escape(n)}</a></li>'
        for n, u in lst) + "</ul></div>"

def watchmore(vid, lang="en"):
    if not video_ok(vid):
        return ""
    if lang == "es":
        return f'<div class="box"><h3>Mira más</h3><div class="btns"><a class="item" href="https://www.youtube.com/watch?v={vid}" target="_blank" rel="noopener">Míralo en YouTube<span aria-hidden="true">→</span></a><a class="item" href="{YT_ES}?sub_confirmation=1" target="_blank" rel="noopener">Suscríbete a Vice Replay en Español<small>Noticias y Shorts de GTA 6 en español</small><span aria-hidden="true">→</span></a></div></div>'
    return f'<div class="box"><h3>Watch more</h3><div class="btns"><a class="item" href="https://www.youtube.com/watch?v={vid}" target="_blank" rel="noopener">Watch this on YouTube<span aria-hidden="true">→</span></a><a class="item" href="{YT}?sub_confirmation=1" target="_blank" rel="noopener">Subscribe to Vice Replay<small>New GTA 6 news and Shorts every day</small><span aria-hidden="true">→</span></a></div></div>'

# Dec 24, 2026: the full list is data (site/cheats.json). It was on hold Nov 30-Dec 24 because the codes had only been
# cross-checked through search summaries; on Dec 24 every code was compared in GamesRadar, PowerPyx and Game8 read
# directly (each is in at least two of the three). Guide-reported, not official, not tested by us: the page says so.
# Dec 27: the list and the finder above it live in studio/cheatfinder.py (installed near the end, like the "Found it?" block).
from studio.mappins import search_words as _pin_words  # Dec 31: hidden English search text of the Spanish map, without filler
from studio import cheatfinder as _cheats
from studio import challenges as _challenges  # Dec 28: the 80 challenges with boxes to tick (site/challenges.json)

GUIDES = []
ANSWERS = {"en": [], "es": []}  # Dec 6 companion #6: (slug, path, title, updated, faq) of every guide with quick answers
CARDS = {}  # slug -> (line1, line2, screenshot in media/official)
def faq_html(faq, lang="en"):
    if not faq: return ""
    return f'<h2 id="faq">{"Quick answers" if lang == "en" else "Respuestas rápidas"}</h2>' + "".join(f'<div class="box"><h3>{html.escape(q)}</h3><p style="margin:0">{html.escape(a)}</p></div>' for q, a in faq)

# Dated update notes on guides written before launch (Nov 24, 2026). The old text stays as a record; the note says what
# changed. studio/site_stale.py skips pages that carry one.
NOTICES = {
 "gta-6-unlock-time": 'GTA 6 is out: it unlocked on November 19, 2026. This page explains how the staggered launch worked. What\'s new now: <a href="/guides/gta-6-launch-live/">live updates</a>.',
 "gta-6-new-zealand-trick": 'GTA 6 has been out everywhere since November 19, so there\'s no reason to change your region now. What\'s new: <a href="/guides/gta-6-launch-live/">live updates</a>.',
 "gta-6-launch-checklist": 'Launch week is over. Still useful: storage, settings and the day-one update. The latest update is 1.003.001 (Dec 8): <a href="/guides/gta-6-patch-notes/">patch notes</a>.',
 "gta-6-launch-streams": 'Launch night is over. Who won it: <a href="/guides/gta-6-streaming-records/">GTA 6 streaming records</a>.',
 "gta-6-game-awards-nominations": 'The show was on December 10. Who won: <a href="/guides/gta-6-game-awards/">GTA 6 at The Game Awards 2026, all the results</a>.',
 "gta-6-reviews": 'Metacritic still shows 99 for the PS5 version, now from 158 critic reviews.',
 "hora-de-lanzamiento-gta-6": 'GTA 6 ya salió: se desbloqueó el 19 de noviembre de 2026. Esta página explica cómo funcionó el lanzamiento. Lo nuevo: <a href="/es/guias/gta-6-lanzamiento-en-vivo/">noticias en vivo</a>.',
}
NOTICE_DATE = {"en": "Update, Nov 24", "es": "Actualización, 24 nov"}
NOTICE_ISO = "2026-11-24"  # the date those notes were written: the page's visible date, dateModified and sitemap follow it
NOTICE_ON = {"gta-6-game-awards-nominations": "2026-12-24", "gta-6-launch-checklist": "2026-12-07"}  # Dec 6 audit #6: slug -> ISO date a note was rewritten later (its label, dateModified and sitemap follow it)


def notice_label(slug, lang):
    iso = NOTICE_ON.get(slug)
    if not iso:
        return NOTICE_DATE[lang]
    d = _dt.date.fromisoformat(iso)
    return f"Update, {d.strftime('%b')} {d.day}" if lang == "en" else f"Actualización, {d.day} {ES_MONTHS[d.month - 1][:3]}"

# Nov 24 review: launch-week pages that are history now. Still online (people link to them), but not recommended
# as "related", listed last on the guides index, and never on the homepage's latest list.
ARCHIVE = {"gta-6-unlock-time", "gta-6-new-zealand-trick", "gta-6-launch-checklist", "gta-6-launch-streams",
           "gta-6-game-awards-nominations", "hora-de-lanzamiento-gta-6",  # Dec 27: the launch-day guide is a current start guide again
           "gta-6-black-friday"}  # Dec 22 (audit WEB-1): a dated Nov 20 record; /guides/gta-6-deals/ is current
CANONICAL = {"gta-6-game-awards-nominations": "guides/gta-6-game-awards/"}  # near-duplicate: Google gets the full page
MODIFIED = {}

TOPIC_RULES = [  # first match wins; slugs in EN and ES
    # Dec 23 (PC review): the platform pair is tech, not map ("where" would file the EN half under Map & locations)
    ("tech", ("where-can-you-play", "donde-se-puede-jugar")),
    # Dec 23 (rare-car search gaps): the rare-car pair is a "where to find" page; no other key matched it (it fell to news)
    ("map", ("map", "mapa", "shoe", "zapatos", "easter", "secret", "where", "places", "rare-car", "carros-raros",
             "christmas-house", "casa-de-navidad", "ghost-ship", "barco-fantasma", "ufo", "ovni", "ghost-lady", "mujer-fantasma",
             "illegal-operations", "operaciones-ilegales",
             "garage-codes", "codigos-de-garajes", "hidden-cars", "carros-escondidos", "donde-esta", "legendary-animals", "animales-legendarios",
             # Dec 30: shops and player guides matched no rule and sat under "News & numbers" (test_no_player_guide_is_news)
             "clothing", "tiendas-de-ropa", "tattoo", "masks", "jewelry", "shopping-guide")),  # Dec 27: codes and hidden cars  # Dec 24: the Christmas house is a "where is it" page (it fell to news)
    ("money", ("money", "dinero", "deals", "ofertas", "black-friday", "gift", "regalo", "price", "precio", "physical", "ultimate-edition",
               "stolen-cars", "carros-robados", "atm-robbery", "robar-cajeros")),
    ("tips", ("tips", "consejos", "beginner", "principiantes", "criminal", "perfil", "cheats", "trucos", "how-to", "trophies",
              "darts", "dardos", "online",
              "gyms", "gimnasios", "golf", "safe-codes", "cajas-fuertes", "workout", "ejercicio",
              "controls", "controles", "questions-answered", "preguntas-gta", "customization", "peinados",
              "challenges", "desafios", "missable", "perdibles", "missions-not-showing", "no-aparecen-misiones", "max-health", "vida-maxima", "como-hacer",
              "buy-houses", "comprar-casas", "launch-day-survival", "guia-lanzamiento", "code-not-working", "codigo-gta-6-no-funciona",
              "ajustes")),  # tech after Jan 6 (hardware-bridge reading: no new related cards on its pages before that)  # Dec 24: guides behind the gym, golf and safe Shorts
    ("tech", ("settings", "ssd", "storage", "espacio", "ps5-pro", "pc", "fps")),
    ("story", ("characters", "radio", "how-long", "cuanto-dura", "vs-gta-5", "map-size")),
]
TOPIC_NAMES = {"en": {"map": "🗺️ Map & locations", "tips": "🎮 Tips & systems", "money": "💰 Money & deals", "tech": "⚙️ Tech & storage",
                      "story": "📖 The game", "news": "📰 News & numbers", "archive": "🗄️ Launch week (archive)"},
               "es": {"map": "🗺️ Mapa y lugares", "tips": "🎮 Consejos y sistemas", "money": "💰 Dinero y ofertas",
                      "tech": "⚙️ Técnica y espacio", "story": "📖 El juego", "news": "📰 Noticias y cifras",
                      "archive": "🗄️ Semana de lanzamiento (archivo)"}}


def _clusters():
    """slug -> names of the content clusters whose 'guides' list it (content/learn/clusters.json)."""
    out = {}
    try:
        data = json.load(open(os.path.join(STUDIO, "content", "learn", "clusters.json")))
    except (OSError, ValueError):
        return out
    for name, c in data.get("clusters", {}).items():
        for g in c.get("guides") or []:
            out.setdefault(g, set()).add(name)
    return out


CLUSTERS = _clusters()


def topic(slug):
    if slug in ARCHIVE:
        return "archive"
    for name, keys in TOPIC_RULES:
        if any(k in slug for k in keys):
            return name
    return "news"

def grouped_cards(items, base, lang):
    """Guide cards in topic sections (Nov 24 review: one flat 39-card list, ~14,000 px on a phone), archive last."""
    order = ["map", "tips", "money", "news", "tech", "story", "archive"]
    out = ""
    for tp in order:
        group = [g for g in items if topic(g[0]) == tp and g[0] not in CANONICAL]  # Dec 8: no card for a canonicalised duplicate
        if not group:
            continue
        out += f'<h2 class="cat">{TOPIC_NAMES[lang][tp]}</h2><div class="cards">' + "".join(
            f'<a class="card pic" href="/{base}/{s}/"><img src="/og/t/{s}.webp" width="480" height="252" alt="{html.escape(t)}" '
            f'loading="lazy"><span><b>{html.escape(t)}</b><small>{html.escape(d)}</small></span></a>' for s, t, d, _ in group) + "</div>"
    return out



def with_lead(body, img, title):
    """Nov 24 upgrade: the guide's 1200x630 card as a big header image (looks like a magazine page; Google Discover
    favours pages with a large image). Goes right before the lede, so after the h1, meta line and any update note."""
    tag = (f'<img class="lead" src="{img}" width="1200" height="630" alt="{html.escape(title)}" '
           'fetchpriority="high" decoding="async">')
    k = body.find('<p class="lede">')
    if k >= 0:  # owner Nov 24 ("think like a visitor"): the answer first, the picture right after it
        k = body.find("</p>", k) + 4
    else:
        k = body.find("</h1>")
        k = body.find("</p>", body.find('<p class="meta">', k)) + 4 if '<p class="meta">' in body[k:] else k + 5
    return body[:k] + "\n" + tag + body[k:]


# Visitor-first (owner Nov 24, "do what you think best"): news pages don't push gear. On these the big Amazon box
# becomes one quiet line; buyer pages (storage, SSD, deals, gifts, PS5 Pro, physical edition...) keep the full box.
NEWS_SLUGS = {"gta-6-launch-live", "gta-6-hacker-sentence", "gta-6-online", "gta-6-streaming-records", "gta-6-game-awards",
              "gta-6-game-awards-nominations", "gta-6-patch-notes", "gta-6-launch-week-numbers", "gta-6-reviews", "gta-6-darts",
              "gta-6-characters", "gta-6-radio-stations", "gta-6-easter-eggs", "gta-6-trophies", "gta-6-launch-streams",
              "gta-6-lanzamiento-en-vivo", "gta-6-online-cuando-sale", "gta-6-records-streaming", "gta-6-premios-game-awards",
              "gta-6-notas-del-parche", "gta-6-cifras-semana-lanzamiento", "dardos-gta-6"}


ES_GEAR = [  # Nov 24 review: Spanish pages showed the English affiliate box, disclosure included
    ("Gear for GTA 6 (affiliate links)", "Equipo para GTA 6 (enlaces de afiliado)"),
    ("Free 30-day Amazon Prime trial: fast delivery", "Prueba gratis de Amazon Prime (30 días): envío rápido"),
    ("Amazon Prime trial: see today&#x27;s terms on Amazon", "Prueba de Amazon Prime: mira las condiciones de hoy en Amazon"),
    ("GTA 6 for Xbox Series X|S", "GTA 6 para Xbox Series X|S"), ("GTA 6 for PS5", "GTA 6 para PS5"),
    ("PS5 storage upgrade (2TB NVMe SSD with heatsink)", "Más espacio para PS5 (SSD NVMe de 2 TB con disipador)"),
    ("Xbox Series X|S storage expansion card", "Tarjeta de expansión de almacenamiento para Xbox Series X|S"),
    # Nov 30: the STORAGE labels changed to exact listings, so Spanish gearboxes showed them in English
    ("PS5 SSD with heatsink: WD_BLACK SN850P 2 TB (licensed for PS5)", "SSD para PS5 con disipador: WD_BLACK SN850P de 2 TB (licenciado para PS5)"),
    # Dec 1: STORAGE now lists the 990 PRO (the SN850P had no Amazon.com offer); tests/test_site_es_labels.py keeps these paired
    ("PS5 SSD with heatsink: Samsung 990 PRO 1 TB (Samsung lists it as PS5-compatible)",
     "SSD para PS5 con disipador: Samsung 990 PRO de 1 TB (compatible con PS5 según Samsung)"),
    ("Xbox Series X|S expansion card: SanDisk Optimus GX C50 2 TB (officially licensed)",
     "Tarjeta de expansión para Xbox Series X|S: SanDisk Optimus GX C50 de 2 TB (licencia oficial)"),
    ("PS5 DualSense controller", "Mando DualSense de PS5"), ("Gaming headset (PS5 / Xbox)", "Auriculares gaming (PS5 / Xbox)"),
    ("PS5 controller: DualSense wireless (Midnight Black)", "Control de PS5: DualSense inalámbrico (Midnight Black)"),
    ("Xbox controller: Xbox Wireless Controller + USB-C cable", "Control de Xbox: Xbox Wireless Controller + cable USB-C"),
    ("PS5 headset: PlayStation PULSE wireless", "Audífonos para PS5: PlayStation PULSE inalámbricos"),
    ("Xbox headset: Xbox Wireless Headset", "Audífonos para Xbox: Xbox Wireless Headset"),
    ("Affiliate links: as an Amazon Associate I earn from qualifying purchases, at no extra cost to you. We haven't tested these "
     "products; check reviews and compatibility before you buy.", "Enlaces de afiliado: como afiliado de Amazon, gano una comisión por "
     "las compras que cumplen los requisitos (As an Amazon Associate I earn from qualifying purchases), sin costo extra para ti. "
     "No hemos probado estos productos; revisa opiniones y compatibilidad antes de comprar."),
    ('<a href="/gear/">All gear picks</a>', '<a href="/es/equipo/">Todo nuestro equipo</a>'),
    ("Short on space for GTA 6? PlayStation says to clear at least 212 GB on a PS5; on Xbox, check the size on the game's store page. These links show current options and prices:",
     "¿Te falta espacio para GTA 6? PlayStation pide liberar al menos 212 GB en una PS5; en Xbox, revisa el tamaño en la página del juego en la tienda. Estos enlaces muestran opciones y precios actuales:"),
    ("Short on space or need a controller?", "¿Te falta espacio o necesitas un mando?"),
]


def es_gear(body):
    for en, es in ES_GEAR:
        body = body.replace(en, es).replace(html.escape(en, quote=False), es)
    return body


# Phase 8 #6/#10 commercial review (content/monetization/site-affiliate-review.json): pages where buying something isn't
# part of the reader's question carry no product box at all
NO_GEAR = {"gta-6-cheats", "trucos-gta-6", "gta-6-new-zealand-trick", "gta-6-unlock-time", "hora-de-lanzamiento-gta-6",
           "gta-6-pc-release-date", "gta-6-pc"}


def soften_gear(slug, body, lang):
    if slug in NO_GEAR:
        return _re.sub(r'<div class="box"><h3>Gear for GTA 6 \(affiliate links\)</h3>.*?All gear picks</a></p></div>', "",
                       body, count=1, flags=_re.S)
    if slug not in NEWS_SLUGS:
        return body
    line = ('<p class="sources">Short on space or need a controller? <a href="/es/equipo/">Nuestro equipo para GTA 6</a> (enlaces de afiliado).</p>'
            if lang == "es" else '<p class="sources">Short on space or need a controller? <a href="/gear/">Our GTA 6 gear picks</a> (affiliate links).</p>')
    return _re.sub(r'<div class="box"><h3>Gear for GTA 6 \(affiliate links\)</h3>.*?All gear picks</a></p></div>', line, body, count=1, flags=_re.S)


def load_watch(lang="en"):
    """{guide slug: (YouTube id, kind)} for guides with a matching upload that is PUBLIC now (its slot has passed, not
    hidden). Episodes name their guide with `guide`, or match it by name (gta6-x -> gta-6-x), like the uploader does.
    Shorts win over long videos; newest first. No API call: registry + approved_queue slots.
    lang="es": Vice Replay en Español uploads (uploads-es.json, queue "es" slots); with_watch maps a Spanish guide to
    them through its English pair (ALT) or its own slug (a Spanish-only episode can name its es guide directly)."""
    import datetime as _dt, glob as _glob
    from zoneinfo import ZoneInfo
    et = ZoneInfo("America/New_York"); now = _dt.datetime.now(et)
    try:
        reg = json.load(open(os.path.join(STUDIO, "content/learn/uploads-es.json" if lang == "es" else "content/learn/uploads.json")))
        queue = json.load(open(os.path.join(STUDIO, "content/learn/approved_queue.json")))["items"]
    except (OSError, ValueError, KeyError):
        return {}
    slot = {(i["slug"], i.get("item", "short")): i.get(lang) for i in queue}
    have = {os.path.basename(d.rstrip("/")) for d in _glob.glob(os.path.join(SITE, "guides", "*/"))}
    have |= {g[0] for g in GUIDES}
    guide_of = {}
    for f in _glob.glob(os.path.join(STUDIO, "episodes", "*.json")):
        try:
            e = json.load(open(f))
        except ValueError:
            continue
        slug = e.get("slug") or os.path.basename(f)[:-5]
        g = e.get("guide") or slug.replace("gta6-", "gta-6-", 1)
        if g in have or e.get("guide"):
            guide_of[slug] = g
    best = {}
    for vid, r in reg.items():
        g = guide_of.get(r.get("slug"))
        if not g or r.get("hidden"):
            continue
        s_ = slot.get((r["slug"], r.get("item", "short")))
        if s_ and _dt.datetime.strptime(f"{s_[0]} {s_[1]}", "%Y-%m-%d %I:%M %p").replace(tzinfo=et) > now:
            continue  # still private until its slot
        kind = "main" if r.get("item") == "main" else "short"
        rank = (kind == "short", r.get("uploaded") or "")
        if g not in best or rank > best[g][2]:
            best[g] = (vid, kind, rank)
    return {g: (v, k) for g, (v, k, _r) in best.items()}  # es: keyed by the episode's (usually English) guide slug


_WATCH = None
_WATCH_ES = None


def with_watch(slug, body, lang):
    """A 'watch it' button right under the answer/picture/jump list when a public video matches the guide."""
    global _WATCH, _WATCH_ES
    if 'class="video"' in body:
        return body
    if lang == "es":
        if _WATCH_ES is None:
            _WATCH_ES = load_watch("es")
        en = ALT.get(f"es/guias/{slug}/", "")  # its English pair, looked up now (ALT fills in as pages are built)
        en = en.split("/")[1] if en.startswith("guides/") else None
        watch = {slug: _WATCH_ES[k] for k in (slug, en) if k in _WATCH_ES}
    else:
        if _WATCH is None:
            _WATCH = load_watch()
        watch = _WATCH
    if slug not in watch:
        return body
    vid, kind = watch[slug]
    url = f"https://www.youtube.com/shorts/{vid}" if kind == "short" else f"https://www.youtube.com/watch?v={vid}"
    if lang == "es":
        label = "▶ Míralo en 30 segundos" if kind == "short" else "▶ Mira el video"
        btn = f'<a class="watch" href="{url}" target="_blank" rel="noopener">{label}<small>en Vice Replay en Español</small></a>'
    else:
        label = "▶ Watch it in 30 seconds" if kind == "short" else "▶ Watch the video"
        btn = f'<a class="watch" href="{url}" target="_blank" rel="noopener">{label}<small>on our YouTube channel</small></a>'
    for anchor in ('</nav>', '<img class="lead"'):
        k = body.find(anchor)
        if k >= 0:
            k = body.find(">", k) + 1
            return body[:k] + "\n" + btn + body[k:]
    k = body.find("</p>", body.find('<p class="lede">')) + 4
    return body[:k] + "\n" + btn + body[k:]


def _anchor(h):
    """The id an h2 gets in the 'On this page' jump list (h = the heading as it appears in the page, escaped).
    Dec 23 (upgrade scan round 2 SEO-3): made from the heading's TEXT (entities decoded), so "Dexter&#x27;s apartment"
    gives "dexter-s-apartment", not "dexter-x27-s-apartment" (25 pages had x27/quot ids)."""
    return _re.sub(r"[^a-z0-9áéíóúñ]+", "-", html.unescape(_re.sub(r"<[^>]+>", "", h)).lower()).strip("-")[:60]


def verdict_box(g):
    """Impl 002 (Dec 6): an answer-first box under the lede on buying-decision guides. Data in the guide JSON:
    "verdict": {"title": ..., "items": [[html, section_index_or_null, link_label], ...]}. Each item may jump to one of
    the page's own sections (an in-page link only: no new outbound or affiliate link). Jump links only when the page
    gets the jump list (4+ sections), so the ids exist."""
    v = g.get("verdict")
    if not v or not v.get("items"):
        return ""
    secs = g.get("sections", [])
    lis = []
    for text, idx, label in v["items"]:
        jump = ""
        if isinstance(idx, int) and len(secs) >= 4 and 0 <= idx < len(secs):
            # Dec 6 (Impl 002.1 mobile check): inline-block + padding gives each jump a >= 24 px tap target
            jump = (f' <a href="#{_anchor(html.escape(secs[idx][0]))}" style="display:inline-block;padding:4px 0;'
                    f'min-height:24px">{html.escape(label)} ↓</a>')
        lis.append(f"<li>{text}{jump}</li>")
    return f'<div class="box verdict"><h3>{html.escape(v["title"])}</h3><ul class="list" style="margin:0">{"".join(lis)}</ul></div>'


def with_toc(body, lang):
    """Guides with 4+ sections get an 'On this page' jump list under the picture, and each h2 gets an id (Nov 24:
    a phone reader with a specific question shouldn't scroll 7-9 screens)."""
    heads = _re.findall(r"<h2>(.*?)</h2>", body)
    if len(heads) < 4:
        return body
    anchor = _anchor
    for h in heads:
        body = body.replace(f"<h2>{h}</h2>", f'<h2 id="{anchor(h)}">{h}</h2>', 1)
    label = "En esta página" if lang == "es" else "On this page"
    links = "".join(f'<a href="#{anchor(h)}">{_re.sub(r"<[^>]+>", "", h)}</a>' for h in heads)
    toc = f'<nav class="toc" aria-label="{label}"><b>{label}</b>{links}</nav>'
    k = body.find('<img class="lead"')
    k = body.find(">", k) + 1 if k >= 0 else body.find("</p>", body.find('<p class="lede">')) + 4
    if 'id="vrmap"' in body:  # map pages: the map first, the jump list right after its section
        m = body.find("<h2", body.find('id="vrmap"'))
        if m > 0:
            k = m
    return body[:k] + "\n" + toc + body[k:]


def with_notice(slug, body, lang):
    """Put the dated update note right under the page's meta line (or its h1)."""
    if slug not in NOTICES:
        return body
    box = f'<div class="note update"><b>{notice_label(slug, lang)}:</b> {NOTICES[slug]}</div>'
    for anchor in ('<p class="meta">', '</h1>'):
        k = body.find(anchor)
        if k >= 0:
            end = body.find("</p>", k) + 4 if anchor.startswith("<p") else k + len(anchor)
            return body[:end] + "\n" + box + body[end:]
    return box + body

ADVISOR_LINKS = {"gta-6-storage": "", "gta-6-best-ssd": "ps5", "gta-6-ps5-pro-worth-it": "ps5pro", "gta-6-xbox-storage-size": "xsx",
                 "espacio-gta-6": "", "mejor-ssd-gta-6": "ps5", "ps5-pro-gta-6-vale-la-pena": "ps5pro",
                 "gta-6-xbox-almacenamiento": "xsx"}


def with_advisor_link(slug, body, lang):
    """Nov 29 (owner: help visitors choose compatible storage): storage guides point to the gear advisor, opened on the
    right console. A plain internal link (no affiliate link added here); placed before the first section heading."""
    if slug not in ADVISOR_LINKS or 'class="vradv-link"' in body:
        return body
    es = lang == "es"
    href = ("/es/equipo/#" if es else "/gear/#") + (ADVISOR_LINKS[slug] or "vr-advisor")
    box = (f'<div class="box vradv-link"><h3>{"¿Qué disco sirve para tu consola?" if es else "Which drive works with your console?"}</h3>'
           f'<p>{"Elige tu consola en nuestro asesor gratis: las reglas de las páginas de soporte de PlayStation y Xbox y una calculadora de espacio." if es else "Pick your console in our free advisor: the rules from PlayStation and Xbox support pages, plus a storage calculator."}</p>'
           f'<div class="btns"><a class="item" href="{href}">{"Abrir el asesor de almacenamiento" if es else "Open the storage advisor"}'
           '<span aria-hidden="true">→</span></a></div></div>')
    i = body.find("<h2")
    return body[:i] + box + body[i:] if i >= 0 else body + box


def visible_date(body):
    """ISO date of the page's visible "Updated November 30, 2026" / "Actualizado el 30 de noviembre de 2026" line."""
    m = _re.search(r'<p class="meta">(?:Updated|Actualizado el) ([^·<]+?)\s*·', body)
    if not m:
        return None
    t = m.group(1).strip()
    es = _re.match(r"(\d{1,2}) de (\w+) de (\d{4})$", t)
    try:
        if es:
            return f"{es.group(3)}-{ES_MONTHS.index(es.group(2)) + 1:02d}-{int(es.group(1)):02d}"
        return __import__("datetime").datetime.strptime(t, "%B %d, %Y").date().isoformat()
    except ValueError:
        return None


# Dec 22 (audit WEB-2): the Game Awards pages said "Updated November 23" above the Dec 10 results because nobody set
# "modified". Each guide carries a fingerprint of what it SAYS (<!--vr-sig ...-->: title, description, FAQ and text,
# without the date line and the shared gear / watch / video / shopping boxes); fix_lastmod compares it with the
# published page (the site checkout's HEAD) and moves the dates when the words changed but the date didn't.
_SIG_SKIP = _re.compile(r'<p class="meta">.*?</p>|<div class="video">.*?</div>'
                        r'|<div class="box"><h3>Gear for GTA 6 \(affiliate links\)</h3>.*?All gear picks</a></p></div>'
                        r'|<div class="box"><h3>(?:Watch more|Mira más)</h3>.*?</div></div>'
                        r'|<div class="box"><h3>(?:Shopping in GTA 6|Estilo en GTA 6)</h3>.*?</ul></div>', _re.S)


def content_sig(title, desc, body, faq=None):
    import hashlib
    text = " ".join([title, desc, _SIG_SKIP.sub(" ", body)] + [f"{q} {a}" for q, a in faq or []])
    words = " ".join(html.unescape(_re.sub(r"<[^>]+>", " ", text)).split())
    words = _re.sub(r" (?=[.,;:!?)])", "", words)  # bolding a word isn't a change in what the page says
    return hashlib.sha256(words.encode("utf-8")).hexdigest()[:16]


def carry_guide_date(doc, head, today):
    """(doc, new ISO date) or (doc, None) to keep it. `head` = the published page. Words changed but dateModified
    didn't move -> today; words unchanged and the published date is newer than the declared one (an earlier build
    moved it) -> the published date. Moves the JSON-LD dateModified and the visible "Updated" line together."""
    sig = lambda d: (_re.search(r"<!--vr-sig ([0-9a-f]+)-->", d or "") or [None, None])[1]
    mod = lambda d: (_re.search(r'"dateModified": "(\d{4}-\d{2}-\d{2})"', d or "") or [None, None])[1]
    new_sig, old_sig, cur, old = sig(doc), sig(head), mod(doc), mod(head)
    if not (new_sig and old_sig and cur and old):
        return doc, None  # nothing to compare with (first build with fingerprints, new page)
    want = today if new_sig != old_sig and cur <= old else old if new_sig == old_sig and old > cur else None
    if not want or want == cur:
        return doc, None
    doc = doc.replace(f'"dateModified": "{cur}"', f'"dateModified": "{want}"', 1)
    lang = "es" if '<html lang="es' in doc else "en"
    doc = _re.sub(r'(<p class="meta">(?:Updated|Actualizado el) )([^·<]+?)(\s*·)',
                  lambda m: m.group(1) + nice_date(want, lang) + m.group(3), doc, count=1)
    return doc, want


def guide(slug, title, desc, date, body, faq=None, lang="en", modified=None, lead=True):
    faq = faq or FAQS.get(slug)
    sig = content_sig(title, desc, body, faq)
    if lang == "es":
        body = body.replace(SOURCES_EN, SOURCES_ES)
    shown = visible_date(body)  # Dec 6 audit #6: the sitemap, dateModified and the visible date tell the same story
    if shown and shown > (modified or date):
        modified = shown
    body = with_notice(slug, body, lang)
    if slug in NOTICES:  # Nov 24 review: pages with an "Update, Nov 24" note still said "Updated November 17"
        modified = max(modified or date, NOTICE_ON.get(slug, NOTICE_ISO))
        body = _re.sub(r'(<p class="meta">)(Updated|Actualizado el) [^·<]+·',
                       lambda m: f"{m.group(1)}{m.group(2)} {nice_date(modified, lang)} ·", body, count=1)
    if modified:
        MODIFIED[slug] = modified
    # Byline (Nov 24): an honest team byline that links to how we check facts (no invented author)
    team = ('<a href="/es/acerca/#como-revisamos">Por el equipo de Vice Replay</a>' if lang == "es"
            else '<a href="/about/#how-we-check">By the Vice Replay team</a>')
    body = _re.sub(r'(<p class="meta">[^<]*?)· Vice Replay', lambda m: m.group(1) + "· " + team, body, count=1)
    path = f"guides/{slug}/" if lang == "en" else f"es/guias/{slug}/"
    l1, l2, shot = CARDS.get(slug, (title.split(":")[0][:28], "", None))
    img = card(slug, l1, l2 or "On replay", shot,  # Dec 2: holiday pages use our own illustration (licensing hold)
               bg=shop_bg(slug) if "/" + path in _shop_pages() or slug in HOLIDAY_SLUGS else None)
    if lead:  # map pages skip it (Nov 24 review: the map started 1,149 px down on a phone, under a picture of a map)
        body = with_lead(body, img, title)
    body = with_toc(body, lang)
    body = with_watch(slug, body, lang)
    body = soften_gear(slug, body, lang)
    body = with_advisor_link(slug, body, lang)
    if slug in PRIME_KEPT_ON:
        body = body.replace(html.escape(PRIME_LABEL), PRIME_LABEL_KEPT)
    if lang == "es":
        body = es_gear(body)
    sub = ""
    if lang == "es" and YT_ES not in body:  # every Spanish guide points Spanish readers to the Spanish channel
        sub = f'<div class="box"><h3>GTA 6 en español, cada día</h3><div class="btns"><a class="item" href="{YT_ES}?sub_confirmation=1" target="_blank" rel="noopener">Suscríbete a Vice Replay en Español<small>Shorts y noticias de GTA 6 en español</small><span aria-hidden="true">→</span></a></div></div>'
    elif lang == "en" and "sub_confirmation" not in body:  # Nov 24 review: 27 of 39 English guides had no way to subscribe
        sub = f'<div class="box"><h3>GTA 6 every day, in under a minute</h3><div class="btns"><a class="item" href="{YT}?sub_confirmation=1" target="_blank" rel="noopener">Subscribe to Vice Replay on YouTube<small>Daily GTA 6 Shorts: secrets, map spots, tier lists</small><span aria-hidden="true">→</span></a></div></div>'
    if sub:  # before the sources, so readers see it before the reference list
        k = body.find('<div class="sources">')
        body = body[:k] + sub + body[k:] if k >= 0 else body + sub
    if lang == "en": GUIDES.append((slug, title, desc, date))
    else: GUIDES_ES.append((slug, title, desc, date))
    ld = [{"@context": "https://schema.org", "@type": "Article", "headline": title[:110], "description": desc, "image": [img],
           "datePublished": date, "dateModified": modified or date, "inLanguage": lang,
           "author": {"@type": "Organization", "name": "Vice Replay", "url": YT},
           "publisher": {"@type": "Organization", "name": "Vice Replay", "url": DOMAIN + "/", "logo": {"@type": "ImageObject", "url": DOMAIN + "/favicon.png"}},
           "mainEntityOfPage": f"{DOMAIN}/{path}"}]
    vld = video_ld(body, f"{DOMAIN}/{path}", desc)
    if vld:
        ld.append(vld)
    if faq:
        ANSWERS[lang].append((slug, path, title, modified or date, faq))
        ld.append({"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faq]})
    marker = '<div class="sources">'
    body = body.replace(marker, faq_html(faq, lang) + marker, 1) if marker in body else body + faq_html(faq, lang)
    body += f"<!--vr-sig {sig}-->"
    page(path, f"{title} · Vice Replay", desc, body, image=img, jsonld=ld, lang=lang, canonical=CANONICAL.get(slug))
GUIDES_ES = []

CARDS.update({
 "gta-6-unlock-time": ("GTA 6 UNLOCK TIME", "WHOSE MIDNIGHT?", "vice-city-05.jpg"),
 "gta-6-new-zealand-trick": ("THE NEW ZEALAND TRICK", "WORTH THE RISK?", "leonida-keys-03.jpg"),
 "gta-6-launch-checklist": ("GTA 6 LAUNCH", "CHECKLIST", "jason-and-lucia-05.jpg"),
 "gta-6-map-leonida-places": ("BIGGER THAN", "VICE CITY", "leonida-map-poster.jpg"),
 "gta-6-storage": ("GTA 6 STORAGE FULL?", "FREE FIXES FIRST", "car-vapid-stanier-01.jpg"),
 "gta-6-cheats": ("GTA 6 CHEAT CODES", "ALL 61 FOR PS5 + XBOX", "car-grotti-cheetah-01.jpg"),
 "gta-6-pc-release-date": ("GTA 6 ON PC", "WHEN?", "port-gellhorn-02.jpg"),
 "gta-6-launch-streams": ("LAUNCH NIGHT", "WHERE TO WATCH", "vice-city-13.jpg"),
 "gta-6-reviews": ("GTA 6 REVIEWS", "99 ON METACRITIC", "jason-and-lucia-03.jpg"),
 "gta-6-game-awards-nominations": ("GAME OF THE YEAR", "8 NOMINATIONS", "lucia-caminos-10.jpg"),
 "gta-6-launch-live": ("GTA 6 NEWS", "LIVE UPDATES", "vice-city-21.jpg"),
 "trucos-gta-6": ("TRUCOS DE GTA 6", "61 CÓDIGOS PS5 Y XBOX", "car-grotti-cheetah-01.jpg"),
 "espacio-gta-6": ("¿SIN ESPACIO?", "PS5: LIBERA 212 GB", "car-vapid-stanier-01.jpg"),
 "hora-de-lanzamiento-gta-6": ("GTA 6: ¿A QUÉ HORA", "SALIÓ?", "vice-city-05.jpg"),
 "gta-6-pc": ("GTA 6 EN PC", "¿CUÁNDO?", "port-gellhorn-02.jpg"),
 "gta-6-lanzamiento-en-vivo": ("LANZAMIENTO GTA 6", "EN VIVO", "vice-city-21.jpg"),
})
FAQS = {
 "gta-6-cheats": [("Are there GTA 6 cheat codes?", "Yes. Guides list 61 of them for PS5 and Xbox Series X|S. They only work after you finish the main story, and most also need their own challenge first."),
                  ("How do you enter cheats in GTA 6?", "In free roam, press Up on the D-pad to open your phone. On its home screen, hold L1 and press R1 (LB and RB on Xbox), keep holding, then enter the arrows on the D-pad."),
                  ("Do GTA 6 cheats disable trophies?", "Yes. Any cheat turns off saving and trophies or achievements until you quit the game, even if you switch the cheat off. Save first, then restart and load that save."),
                  ("Is there a GTA 6 money cheat?", "Yes: up, right, down, left, up, left, down, right adds $250,000 once you finish the story. You can't save after using it, so the cash doesn't stay in your save. 'Money generator' sites are scams."),
                  ("Is there a cheat to lower your wanted level?", "No. Of the 61 cheats, only two change your police heat, and both raise it: Raise heat level and Raise wanted level."),
                  ("Why isn't my GTA 6 cheat working?", "Check Progress > Cheats: the list appears only after the story, and it shows which cheats you've unlocked on that save. Some cheats also can't run together, like Attack force and Unlimited Focus (GTABase).")],
 "gta-6-storage": [("How much space does GTA 6 need?", "PlayStation says to clear at least 212 GB on a PS5; the Xbox Store's listing data puts the Xbox install at about 210 GB. Rockstar hasn't published a size."),
                   ("Can I play GTA 6 from a USB drive?", "No. On PS5 and Xbox Series X|S, current-gen games have to run from internal storage, a PS5 M.2 SSD or an Xbox storage expansion card. USB drives can only store them."),
                   ("Can I play PS4 games from a USB drive on PS5?", "Yes. Sony says PS4 games can be played directly from USB extended storage; PS5 games have to be copied back to the console storage or an M.2 SSD first.")],
 "gta-6-unlock-time": [("What time did GTA 6 unlock?", "At midnight local time on November 19, 2026, region by region. New Zealand was first, around 6 AM Eastern on November 18, according to PlayStation Store listings before launch."),
   ("Did US players all start at the same time?", "Reports disagreed before launch: some expected one shared unlock the evening of November 18, others midnight in each time zone. We haven't confirmed which one happened."),
   ("When did GTA 6 start on Xbox Cloud Gaming?", "Forbes reported 1 AM Eastern on November 19, 2026, three days before launch.")],
 # Dec 23 (owner decision pc-coverage-dec23): official pages re-read Dec 23 and Dec 30 (Rockstar /VI, PlayStation, Xbox, Xbox
 # Store, Xbox Wire Nov 23, PlayStation Remote Play support); reports and estimates labelled, never stated as fact
 "gta-6-pc-release-date": [("Is GTA 6 on PC?", "Not yet. GTA 6 launched November 19, 2026 on PS5 and Xbox Series X|S only, and Rockstar hasn't announced a PC version or date."),
                           ("When is the GTA 6 PC release date?", "There's no official date. GamesBeat reported in October, citing anonymous sources, that Rockstar was aiming to bring GTA 6 to PC before the end of March 2027, but Rockstar hasn't committed to it. PC Gamer's November estimate is November 2027 or later."),
                           ("Are the GTA 6 PC versions online real?", "No. Rockstar sells GTA 6 only for PS5 and Xbox Series X|S. Any PC version or 'port' is unofficial: built on leaked console files according to Take-Two, or a scam."),
                           ("Can I play GTA 6 on a PC or phone right now?", "Only by streaming it from your own console: Rockstar says GTA 6 fully supports Remote Play on PlayStation and Xbox. On PS5, the PS Remote Play app streams it to a phone or PC; from an Xbox Series X|S, use the Xbox app on PC (Xbox Wire) or a browser at xbox.com/remoteplay (Xbox). There is no PC or phone version, and any GTA 6 APK is fake."),
                           ("Is GTA 6 on Steam?", "Rockstar hasn't announced a Steam version. It lists GTA 6 only for PS5 and Xbox Series X|S and hasn't shared a Steam listing (VICE, December 10)."),
                           ("What are the GTA 6 PC requirements?", "There are no official ones: Rockstar hasn't announced a PC version or system requirements (VICE, December 10). Any 'GTA 6 PC requirements' list online is a guess."),
                           ("Can I play GTA 6 on PC with Xbox Cloud Gaming?", "Xbox's store lists GTA 6 cloud play only on supported smart TVs and Xbox consoles, not on PC. On a PC, the official way is Remote Play from your own console."),
                           ("Can I play GTA 6 on a Steam Deck?", "Rockstar hasn't announced a Steam version. Xbox Wire says Remote Play works on a handheld gaming PC like the Xbox ROG Ally through the Xbox app; it doesn't mention Steam Deck.")],
  "gta-6-launch-checklist": [("How much is GTA 6?", "$79.99 for the standard edition and $99.99 for the Ultimate edition in the US."),
                            ("Is GTA Online in GTA 6 at launch?", "No. GTA 6 launched as a single-player game, and Rockstar hasn't announced an online mode or a date for it.")],
 "gta-6-new-zealand-trick": [("Does the New Zealand trick work for GTA 6?", "It's unconfirmed. Guides describe changing your Xbox region; on PS5 the store region is tied to your account. It can break platform rules, so it's a risk.")],
}

# 1. Unlock time
guide("gta-6-unlock-time", "GTA 6 Unlock Time: How the Midnight Launch Worked",
 "GTA 6 came out at midnight local time on November 19, 2026, so you can play it now. What was reported about who played first, the US, and Xbox Cloud Gaming.",
 "2026-11-17", f"""<h1>GTA 6 unlock time: <span>whose midnight?</span></h1>
<p class="meta">Updated November 17, 2026 · Vice Replay</p>
<p class="lede">GTA 6 came out on Thursday, November 19, 2026, on PS5 and Xbox Series X and S. It unlocked at <b>midnight local time</b> in each region, so not everyone started at the same moment.</p>
{video("pcoMWOraJA4","GTA 6 Unlock Time in Every Time Zone")}
<h2>The rule: midnight where you are</h2>
<p>Rockstar's rule was a regional midnight unlock. Players in the furthest-east time zones got in first, and the unlock rolled west around the world over the following hours.</p>
<h2>Who played first</h2>
<p>New Zealand reached midnight first. Store listings before launch put that at around <b>6 AM Eastern on November 18</b>. Australia, Japan and India came next, then Europe and the UK.</p>
<h2>The US: one unlock or four?</h2>
<p>Reports disagreed before launch. Some said US players would get one shared unlock the evening of November 18, others expected each US time zone to unlock at its own midnight. We haven't confirmed which one happened, so we don't state it as fact.</p>
<h2>Xbox Cloud Gaming</h2>
<p>Three days before launch, Forbes reported that GTA 6 would start streaming on Xbox Cloud Gaming at <b>1 AM Eastern</b>, not midnight.</p>
<h2>The New Zealand trick</h2>
<p>Some players planned to switch their Xbox region to New Zealand to play early. It was unconfirmed for GTA 6 and carried account risks. The game is out everywhere it's sold now, so there's no reason to do it. <a href="/guides/gta-6-new-zealand-trick/">Read our full breakdown of the New Zealand trick.</a></p>
<div class="note">The times on this page are what was reported in the days before release. We keep them as a record of the launch.</div>
{gearbox(STORAGE)}
{watchmore("pcoMWOraJA4")}
{sources([("Rockstar regional release times (as cited by GTA Wiki)","https://grandtheftautowiki.com/articles/gta-6-release-time-unlock"),("Yahoo Tech: US unlock the night before","https://tech.yahoo.com/gaming/articles/gta-6-unlocks-midnight-november-124500352.html"),("Push Square: release times","https://www.pushsquare.com/guides/gta-6-release-times-when-can-you-start-playing"),("Forbes: Xbox Cloud Gaming start time","https://www.forbes.com/sites/brianmazique/2026/11/16/xbox-just-revealed-the-exact-hour-gta-6-starts-streaming-and-it-isnt-midnight/"),("Screen Rant: PS5 region purchases","https://screenrant.com/gta-6-global-launch-times-play-early/")])}""")

# 2. NZ trick
guide("gta-6-new-zealand-trick", "GTA 6 New Zealand Trick: Can You Play Early, and Is It Safe?",
 "How the GTA 6 New Zealand trick reportedly works on Xbox, why PS5 is different, and the account risks before you try it.",
 "2026-11-17", f"""<h1>The GTA 6 New Zealand trick: <span>worth the risk?</span></h1>
<p class="meta">Updated November 17, 2026 · Vice Replay</p>
<p class="lede">Some players say they can play GTA 6 up to eighteen hours early by pretending to be in New Zealand. It's unconfirmed, and it could put your account at risk. Here's what's actually reported.</p>
{video("-C9KX5Afwgw","GTA 6 New Zealand Trick")}
<h2>Why New Zealand?</h2>
<p>GTA 6 unlocks at midnight local time. According to PlayStation Store listings, New Zealand reaches that midnight first, around 6 AM Eastern on November 18. Rockstar hasn't confirmed those times.</p>
<h2>On Xbox</h2>
<p>Guides from outlets like Insider Gaming and Windows Central describe changing your Xbox's location setting to New Zealand, then switching it back later. Nobody has confirmed it works for GTA 6 yet.</p>
<h2>On PS5</h2>
<p>PlayStation is different. Reports say your store region is tied to your account, and Sony's terms reportedly rule out the shortcut. Changing the clock or the console settings won't move your unlock time.</p>
<h2>The risks</h2>
<ul class="list"><li>Fake region details can break platform rules.</li><li>Your account could get flagged.</li><li>You may need to buy the game in the New Zealand store.</li><li>Rockstar and Microsoft haven't commented.</li></ul>
<h2>Our take</h2>
<p>Not worth risking a console account for a few hours. Launch-day servers will be busy anyway. <a href="/guides/gta-6-unlock-time/">Here's when GTA 6 unlocks where you live.</a></p>
{gearbox(STORAGE)}
{watchmore("-C9KX5Afwgw")}
{sources([("Insider Gaming: Xbox NZ trick","https://insider-gaming.com/how-to-play-gta-6-early-xbox-new-zealand-trick/"),("Windows Central","https://www.windowscentral.com/gaming/xbox/grand-theft-auto-6-launch-new-zealand-changing-region"),("BGR","https://www.bgr.com/2259294/xbox-series-x-get-early-access-gta-6/"),("Digital Citizen: Sony terms and PS5","https://www.digitalcitizen.life/gta-6-ps5-new-zealand-unlock-time-psn-region-rules/"),("MP1st: unlock times","https://mp1st.com/news/gta-6-unlock-times-revealed")])}""")

# 3. Launch checklist
guide("gta-6-launch-checklist", "GTA 6 Launch Checklist: Download Size, Price and What's Missing on Day One",
 "PlayStation says to clear at least 212 GB for GTA 6 on a PS5. Here's the launch-night checklist: preload, day-one patch, price, what's not there at launch, and how to dodge spoilers.",
 "2026-11-16", f"""<h1>GTA 6 launch checklist: <span>be ready at midnight</span></h1>
<p class="meta">Updated December 23, 2026 · Vice Replay</p>
<p class="lede">GTA 6 launches November 19 on PS5 and Xbox Series X and S. Here's how much space you need, what it costs, what isn't there on day one, and a simple launch-night plan.</p>
{video("vJDnv7_7Hcs","GTA 6 Launches in 3 Days")}
<h2>Download size: at least 212 GB free on PS5</h2>
<p>The preload went live on November 10. PlayStation says to clear <b>at least 212 GB</b> on a PS5; the Xbox Store's listing data puts the Xbox install at about 210 GB. Rockstar hasn't published a size, and your console may need extra temporary space while it installs. <a href="/guides/gta-6-storage/">How to make room for GTA 6.</a></p>
<h2>Price</h2>
<p>The standard edition is <b>$79.99</b> in the US and the Ultimate edition is <b>$99.99</b>. Physical copies are reportedly a code in a box, so you still need the download.</p>
<h2>Not there on day one</h2>
<ul class="list"><li><b>No PC version</b> at launch, and no PC date announced yet.</li><li><b>No GTA Online</b> for the new game on day one, and Rockstar hasn't announced an online mode or a date for it. <a href="/guides/gta-6-online/">What's confirmed about GTA 6 Online.</a></li></ul>
<h2>Your launch-night plan</h2>
<ul class="list"><li>Finish the preload early, before launch-night traffic.</li><li>On launch day, update your console and the game before midnight so the day-one patch doesn't eat your first hour.</li><li>Test your controller, headset and TV picture mode (turn on Game Mode).</li><li>Mute GTA 6 keywords on social apps: clips and spoilers will flood every feed within minutes.</li><li>Want to share your best moments? Turn on your console's capture features before you play.</li></ul>
{video("YqnShunG7WY","GTA 6 Survival Guide: 7 Things to Do Before You Play")}
{gearbox(STORAGE + GAME)}
{watchmore("vJDnv7_7Hcs")}
{sources([("Forbes: release time, download size, day-one update","https://www.forbes.com/sites/erikkain/2026/11/16/gta-6-release-date-time-ps5-xbox-series-x-download-size-day-one-update/"),("Gameluster: 212 GB preload","https://gameluster.com/gta-6-212gb-download-size-preload/"),("Rockstar Games: official GTA VI site","https://www.rockstargames.com/VI")])}""")

# 4. Map: since Nov 24 the map hub is site/guides/gta-6-map-leonida-places.json (interactive official HD map, EN) +
# mapa-gta-6.json (ES); its old 6-places text is the 'Places to know' pins in site/map-pins.json.

# 5. Storage evergreen
guide("gta-6-storage", "How Many GB Is GTA 6? 212 GB on PS5, About 210 on Xbox",
 "PlayStation says to clear at least 212 GB for GTA 6 on PS5. Free ways to clear space on PS5 and Xbox Series X|S first, then what to look for if you need a storage upgrade.",
 "2026-11-18", f"""<h1>GTA 6 storage full? <span>Free fixes first</span></h1>
<p class="meta">Updated December 6, 2026 · Vice Replay</p>
<p class="lede">PlayStation says to clear <b>at least 212 GB</b> on a PS5 for GTA 6 (Xbox: about 210 GB, per the Xbox Store's listing data). On a base console that's a big part of the drive. Try the free fixes first; buy storage only if you still need it.</p>
<h2>Free fix 1: check what's using space</h2>
<p><b>PS5:</b> Settings → Storage → Console Storage → Games and Apps, sorted by size. <b>Xbox:</b> My games &amp; apps → Manage → Storage. Big games you finished are the first to go.</p>
<h2>Free fix 2: delete, don't lose</h2>
<p>Deleting a game doesn't delete your saves on most games with cloud saves, and you can download games you own again later. Check that cloud saves are on (PS Plus cloud storage on PS5; Xbox saves to the cloud automatically) before you delete.</p>
<h2>Free fix 3: clear captures and extras</h2>
<p>Old video clips and screenshots add up fast. So do language packs and optional modes some games let you uninstall separately.</p>
<h2>Free fix 4: park games on a USB drive</h2>
<p>Both consoles can store games on an external USB drive. PS5 and Xbox Series games need to be moved back to fast storage to play, but parking them outside is quicker than downloading again. Older games are the exception: <b>PS4 games play straight from USB on a PS5</b> (Sony), and Xbox One games play from USB on Series X|S, so moving them out frees internal space for GTA 6.</p>
<p>PS5 USB rules (Sony): SuperSpeed USB 5 Gbps or faster, 250 GB to 8 TB, plugged in directly (no hub). Xbox's spec sheet lists support for USB 3.1 external drives.</p>
<p><b>How to move a PS5 game (Sony):</b> go to Settings &gt; Storage &gt; USB Extended Storage &gt; Format as USB Extended Storage (this erases the drive). Then open your Game Library, highlight the game, press the options button and choose Move Games and Apps. To play it again, highlight it in the Installed tab, press the options button and choose Copy to put it back on the console.</p>
<h2>If you still need space: the upgrade</h2>
<p><b>PS5:</b> the console has an expansion slot for an M.2 NVMe SSD (PCIe Gen4, 250 GB to 8 TB), and Sony says it needs a heatsink or heat transfer sheet. Sony's guide covers the original PS5, the PS5 Slim and the PS5 Pro. A 2 TB drive gives you room for GTA 6 and a lot more; <a href="/guides/gta-6-best-ssd/">our PS5 SSD guide</a> has the size limits and 1 TB vs 2 TB picks. Thinking about a new console instead? <a href="/guides/gta-6-ps5-pro-worth-it/">Is the PS5 Pro worth it for GTA 6?</a></p>
<p><b>Xbox Series X|S:</b> current-gen games have to run from internal storage or an official storage expansion card, which plugs into the back. A regular USB drive can store them, but can't play them. Look for "officially licensed" or the Designed for Xbox badge; <a href="/guides/gta-6-xbox-storage-size/">GTA 6 on Xbox</a> has the Series S math.</p>
{gearbox(STORAGE, "Links go to the exact listings we checked on Nov 30. Check compatibility with your exact console before you buy:")}
<div class="note">More GTA 6 prep: <a href="/guides/gta-6-launch-checklist/">launch checklist</a> · <a href="/guides/gta-6-unlock-time/">unlock times</a></div>
{sources([("Forbes: GTA 6 download size","https://www.forbes.com/sites/erikkain/2026/11/16/gta-6-release-date-time-ps5-xbox-series-x-download-size-day-one-update/"),("PlayStation: Grand Theft Auto VI (clear at least 212 GB on PS5) (official, read Nov 30)","https://www.playstation.com/en-us/games/grand-theft-auto-vi/"),("PlayStation: how to add M.2 SSD storage to PS5 (official, read Nov 30)","https://www.playstation.com/en-us/support/hardware/ps5-install-m2-ssd/"),("PlayStation: USB extended storage on PS5 (official, read Nov 30)","https://www.playstation.com/en-us/support/hardware/ps5-extended-storage/"),("Xbox: Xbox Series X specs (Storage Expansion Cards, USB 3.1) (official, read Nov 30)","https://www.xbox.com/en-US/consoles/xbox-series-x"),("Xbox Wire: Xbox Series X and Series S storage primer (Xbox One games play from USB)","https://news.xbox.com/en-us/2020/09/24/xbox-series-x-and-xbox-series-s-custom-storage-solution-primer/"),("Xbox: storage options for Xbox Series X|S","https://support.xbox.com/en-US/help/hardware-network/console/xbox-series-x-s-storage-options")])}""", modified="2026-12-23")

# 6. Cheats tracker
guide("gta-6-cheats", "GTA 6 Cheats: All 61 Codes for PS5 and Xbox",
 "All 61 GTA 6 cheat codes for PS5 and Xbox Series X|S: money, armor, ammo, cars, weather and filters, how to enter them, what unlocks each one, and what they turn off.",
 "2026-11-19", f"""<h1>GTA 6 cheats: <span>all 61 codes</span></h1>
<p class="meta">Updated December 27, 2026 · Vice Replay · Every code compared in at least three guides</p>
<p class="lede">GTA 6 has <b>61 cheats</b>, and the codes are the same on <b>PS5</b> and <b>Xbox Series X|S</b>. Three things to know first: they work <b>only after you finish the story</b>, most also need <b><a href="/guides/gta-6-challenges/">their own challenge</a></b>, and using any of them <b>turns off saving and trophies</b> until you quit. Make a manual save before you try one.</p>
<div class="box"><h3>How to enter a cheat</h3><ol class="list" style="margin:0"><li>Finish the story, then open <b>Progress &gt; Cheats</b> in the menu to see which cheats you've unlocked. What you already did during the story counts toward their challenges (VICE, PC Gamer), and entering a cheat you haven't unlocked does nothing (GTABase, Game8).</li><li>In free roam, press <b>Up</b> on the D-pad to take out your phone and stay on its home screen.</li><li>Hold <b>L1</b> and press <b>R1</b> (on Xbox, hold <b>LB</b> and press <b>RB</b>). Keep holding both.</li><li>Enter the arrows on the <b>D-pad</b>.</li></ol></div>
<h2>What cheats turn off</h2>
<ul class="list"><li><b>No saving and no trophies or achievements</b> until you quit the game, even if you switch the cheat off (xboxplay, GTABase).</li><li><b>To go back to normal:</b> close the game, start it again and load a save from before the cheat. Anything you did after the cheat is lost (VICE, GTABase).</li><li>Some cheats can't run together, like Attack force and Unlimited Focus (GTABase).</li></ul>
{_cheats.table("en")}
<h2>Is there a money cheat?</h2>
<p>Yes, one: <b>$250,000</b>, once the story is done. You can't save after using it, so the cash doesn't stay in your save (VICE). Want money that stays? See <a href="/guides/gta-6-make-money/">how to make money in GTA 6</a>. Any site offering a "money generator", or asking for your PlayStation or Xbox login, is a scam.</p>
<h2>How we checked this list</h2>
<p>On December 27 we compared all 61 codes again in the full lists at GamesRadar, Game8, GTABase and PowerPyx. All 61 are the same in the first three. PowerPyx matches on 58: it prints another cheat's arrows for the Rhino Tank and misspells an arrow in two codes. Dexerto prints different arrows for six of them (Raise wanted level, Unlimited Focus, Body armor, Exploding bottles, Cycle weather and Dark Mirror); ours match GamesRadar, Game8 and PC Gamer. Where guides disagree on how to unlock a cheat, the list says so. Rockstar hasn't published its own list, and we haven't tested the codes ourselves, so <b>Progress &gt; Cheats</b> in your game has the last word. Tell us if one doesn't match.</p>
{gearbox(GAME + STORAGE, "Getting GTA 6 or making room for it? PlayStation says to clear at least 212 GB on a PS5. These links show current options and prices:")}
{sources([("GamesRadar: GTA 6 cheats and how to unlock them","https://www.gamesradar.com/games/grand-theft-auto/gta-6-cheats/"),("PowerPyx: GTA 6 all cheats","https://www.powerpyx.com/gta-6-all-cheats/"),("Game8: list of all cheats","https://game8.co/games/GTA-6/archives/638611"),("VICE: all GTA 6 cheat codes","https://www.vice.com/en/article/gta-6-cheat-codes-list/"),("PC Gamer: all GTA 6 cheats and how to unlock them","https://www.pcgamer.com/games/grand-theft-auto/gta-6-cheats-list/"),("GTABase: GTA 6 cheats for PS5","https://www.gtabase.com/gta-6/gta-6-cheats-ps5-cheat-codes"),("xboxplay: do cheats block achievements?","https://xboxplay.games/gta-6/gta-6-cheats-do-they-disable-trophies-amp-achievements-77431"),("Dexerto: GTA 6 cheat codes (six codes differ)","https://www.dexerto.com/wikis/gta-6/cheat-codes/")])}""")

# 7-10. News articles (Nov 17)
guide("gta-6-pc-release-date", "Is GTA 6 on PC? No Date Yet (Early 2027 Only Reported)",
 "No: GTA 6 is sold only for PS5 and Xbox Series X|S, with no official PC date (early 2027 is only a report). On a PC you can use Remote Play from your console.",
 "2026-11-17", f"""<h1>GTA 6 on PC: <span>not yet</span></h1>
<p class="meta">Updated December 30, 2026 · Vice Replay</p>
<p class="lede"><b>Short answer: no.</b> GTA 6 came out on November 19, 2026, on <b>PS5 and Xbox Series X|S only</b>, and there is still no official PC release date (checked December 30: Rockstar's GTA VI page lists only PlayStation 5 and Xbox Series X|S). Take-Two's legal notices against unofficial PC ports mention a "commercial release" on PC, but that isn't an announcement: there's no date, store page or price. Early 2027 is only a report, and any PC version you see offered is unofficial. You can still play it on a PC today with Remote Play from your own console. Here's what's official, what's only reported and how to play.</p>
<h2>What's official</h2>
<p>Rockstar's GTA VI page lists only PlayStation 5 and Xbox Series X|S, PlayStation says the game "is only playable on PlayStation 5 consoles," and Xbox's page names Xbox Series X and Xbox Series S. The only official mention of a PC version is legal wording. Take-Two's December takedown notices say the unofficial projects aim to make an unauthorized PC build "prior to Take-Two's commercial release" (quoted by GamesRadar and PC Gamer). Its December 22 notice uses different wording: "prior to any official, authorized commercial release for the platform." None of the notices gives a date, store or price, and legal wording isn't an announcement. In May 2026, Take-Two CEO Strauss Zelnick said Rockstar "always starts on console" (Bloomberg, via PC Gamer). In September he said "the PC platform is becoming more and more important to our company over time" (PC Gamer).</p>
<p class="sources">We read Take-Two's notices directly and quote them through GamesRadar and PC Gamer.</p>
<h2>What's reported: early 2027</h2>
<p>In October 2026, GamesBeat reported, citing four anonymous industry sources, that Rockstar was looking to bring GTA 6 to PC <b>before the end of March 2027</b>. Rockstar has never publicly committed to that window (VICE, December 20). Two December rumors aren't evidence: the Rockstar "test apps" spotted on SteamDB link back to GTA 5 (Dexerto), and a podcast rumor about a Sony DualSense campaign for PC players didn't actually mention GTA 6 (VICE).</p>
<h2>History says: wait</h2>
<p>Rockstar's last big games followed the same pattern. GTA 5 reached PC 19 months after its console launch, and Red Dead Redemption 2 reached it 12 months after (VICE). The reported window would be much faster than either. Going by that history, PC Gamer's November estimate is that the PC version likely won't come before November 2027, and GamesRadar's November estimate adds that it could slip into 2028. Those are estimates, not reports. Rockstar confirmed Red Dead Redemption 2's PC version only about a month before it came out (PC Gamer).</p>
<h2>What PC players can do now</h2>
<ul class="list"><li><b>Have a PS5?</b> Turn on Remote Play (Settings &gt; System &gt; Remote Play &gt; Enable Remote Play), install the PS Remote Play app on a Windows 10/11 PC or a Mac, and connect a DualSense or DUALSHOCK 4 controller with a USB cable. PlayStation's GTA VI page says "Remote Play supported," and Sony recommends at least 5 Mbps up and down (15 Mbps for best performance).</li><li><b>Have an Xbox Series X|S?</b> Turn on remote features (Settings &gt; Devices &amp; connections &gt; Remote features), then in the Xbox app on PC go to your profile &gt; Accessories &amp; remote play &gt; Remote play. Xbox Wire says a copy of GTA 6 from the Xbox Store is required.</li><li><b>Cloud gaming:</b> Xbox's store lists GTA 6 cloud play only on supported smart TVs and Xbox consoles, and PlayStation's cloud streaming is for PS5 and PS Portal only (with PlayStation Plus Premium). Neither lists PC.</li><li>Watch Rockstar's official channels for a real announcement.</li><li>Playing on console? <a href="/guides/gta-6-storage/">Make room for it first (PlayStation says to clear at least 212 GB on a PS5).</a></li></ul>
<p>Every platform, one by one: <a href="/guides/where-can-you-play-gta-6/">Where can you play GTA 6?</a></p>
<h2>Watch out for unofficial "PC versions"</h2>
<p>Rockstar sells GTA 6 only for PS5 and Xbox Series X|S, so any "GTA 6 PC" download, key, "beta" or "port" is unofficial: built on leaked console files according to Take-Two's legal notices, or a scam. Don't download them, and never enter your PlayStation or Xbox account on a site that offers one.</p>
{sources([("Rockstar Games: Grand Theft Auto VI (platforms, read Dec 30)","https://www.rockstargames.com/VI"),("PlayStation: Grand Theft Auto VI (only playable on PS5, Remote Play, cloud with Premium)","https://www.playstation.com/en-us/games/grand-theft-auto-vi/"),("Xbox: Grand Theft Auto VI (Xbox Series X and Xbox Series S)","https://www.xbox.com/en-US/games/grand-theft-auto-vi"),("Xbox Store: Grand Theft Auto VI (cloud on smart TVs and Xbox consoles)","https://www.xbox.com/en-US/games/store/grand-theft-auto-vi/9P3H4968GRSM/0017"),("Xbox Wire (Nov 23): GTA VI on Xbox Cloud Gaming and Remote Play","https://news.xbox.com/en-us/2026/11/23/grand-theft-auto-vi-xbox-cloud-and-remote-play/"),("Xbox: Remote Play (xbox.com/remoteplay)","https://www.xbox.com/en-US/consoles/remote-play"),("PlayStation Support: PS Remote Play on Windows PC and Mac","https://www.playstation.com/en-us/support/games/playstation-remote-play-on-pc-and-mac/"),("PlayStation: PS Remote Play","https://www.playstation.com/en-us/remote-play/"),("GamesRadar (Dec 2): Take-Two's takedown notices mention a PC commercial release","https://www.gamesradar.com/games/grand-theft-auto/gta-6-pc-commercial-release-mentioned-by-take-two-as-it-justifies-taking-down-over-7-000-unofficial-projects-trying-to-beat-rockstar-to-the-punch/"),("PC Gamer (Dec 3): Take-Two's takedowns and a PC commercial release","https://www.pcgamer.com/games/grand-theft-auto/while-issuing-takedowns-against-thousands-of-unofficial-gta-6-port-projects-online-take-two-casually-confirmed-its-own-commercial-release-of-gta-6-on-pc/"),("VICE (Dec 20): GTA 6 PC release date rumors explained","https://www.vice.com/en/article/gta-6-pc-release-date-ps5-controller-rumor/"),("VICE (Dec 10): no Steam listing or system requirements shared","https://www.vice.com/en/article/gta-6-online-release-date-rumors/"),("PC Gamer, quoting Bloomberg (May 4): Zelnick on console first","https://www.pcgamer.com/gaming-industry/pc-players-arent-grand-theft-auto-6s-core-audience-take-two-ceo-says-and-thats-why-we-have-to-wait-for-it/"),("PC Gamer (Sep 18): Zelnick on the PC platform","https://www.pcgamer.com/games/grand-theft-auto/the-pc-platform-is-becoming-more-and-more-important-take-two-chief-says-as-we-continue-to-wonder-when-were-going-to-get-gta-6/"),("PC Gamer: GTA 6 PC release date (estimate and history)","https://www.pcgamer.com/games/grand-theft-auto/gta-6-pc-release-date/"),("GamesRadar: GTA 6 PC release date (estimate)","https://www.gamesradar.com/games/grand-theft-auto/gta-6-pc-release-date/"),("Dexerto (Dec 9): the SteamDB listings point to GTA 5","https://www.dexerto.com/gta/gta-6-pc-speculation-picks-up-after-rockstar-test-apps-appear-on-steam-3435338/")])}""", modified="2026-12-30")

guide("gta-6-launch-streams", "GTA 6 Launch Streams: YouTube's 24-Hour Livestream and Kai Cenat's 100% Marathon",
 "Where to watch GTA 6 on launch night: YouTube's 24-hour livestream with 30+ creators starting November 19, plus Kai Cenat's plan to 100% the game on stream.",
 "2026-11-17", f"""<h1>GTA 6 launch night: <span>where to watch</span></h1>
<p class="meta">Updated November 17, 2026 · Vice Replay</p>
<p class="lede">GTA 6 might be the biggest launch night in streaming history. Here's what's been announced, so you know where to watch if you're not playing yet.</p>
<h2>YouTube's 24-hour GTA 6 livestream</h2>
<p>YouTube is hosting <b>"Launch Day: YouTube's 24 Hour GTAVI Livestream"</b> with more than 30 creators. According to reports, a pre-show hosted by RDCWorld starts at <b>11 PM Eastern on November 18</b>, and the 24-hour main stream begins at <b>midnight Eastern on November 19</b>, with streams in several languages.</p>
<h2>Kai Cenat's 100% marathon</h2>
<p>Kai Cenat has said he wants to complete GTA 6 to 100% on stream: not just the story, but every optional extra. How long that takes depends on how big the game really is, and nobody knows that yet.</p>
<h2>Watching without spoilers</h2>
<p>Streams will show the story live. If you want to go in blind, skip the marathons for the first few days and mute "GTA 6" on social apps. <a href="/guides/gta-6-launch-checklist/">Our launch checklist</a> has more.</p>
<div class="note">Plans can change on launch night. Check each creator's own channel for the final times.</div>
{watchmore("DIFRHVF6T0E")}
{sources([("Notebookcheck: YouTube 24-hour GTA 6 livestream","https://www.notebookcheck.net/YouTube-to-host-24-hour-GTA-6-release-date-livestream-with-launch-day-gameplay.1449040.0.html"),("GTA BOOM: 24-hour livestream with 30+ creators","https://www.gtaboom.com/gta-6-is-getting-a-24-hour-youtube-livestream-with-more-than-30-creators-5ad2"),("Streams Charts: YouTube launch marathon","https://streamscharts.com/news/youtube-announces-24-hour-gta-6-launch-marathon-global-creators"),("Sportskeeda: Kai Cenat 100% marathon","https://sportskeeda.com/us/streamers/news-kai-cenat-hold-gta-6-100-playthrough-marathon-upon-game-s-release"),("GTA BOOM: Kai Cenat wants to 100% GTA 6","https://www.gtaboom.com/kai-cenat-wants-to-100-gta-6-in-one-nonstop-marathon-d0ed")])}""")

guide("gta-6-reviews", "GTA 6 Reviews: 99 on Metacritic, Tied for the Best Score Ever",
 "GTA 6 reviews are in: 99 on Metacritic and OpenCritic, tied with Zelda: Ocarina of Time for the highest score ever, with no mixed or negative reviews. What critics loved and the one common complaint.",
 "2026-11-18", f"""<h1>GTA 6 reviews: <span>99 on Metacritic</span></h1>
<p class="meta">Updated November 18, 2026 · Vice Replay · Scores can still move as more reviews come in</p>
<p class="lede">The reviews are in, and they're historic. GTA 6 debuted with a <b>99 on Metacritic</b>, tying <b>The Legend of Zelda: Ocarina of Time</b> (1998) for the highest score in the site's history.</p>
<div class="box"><h3>The scores (as of November 18)</h3><ul class="list" style="margin:0"><li><b>Metacritic:</b> 99, with no mixed or negative reviews</li><li><b>OpenCritic:</b> 99, with 100% of critics recommending it</li><li><b>Reviews counted:</b> well over 100, about five times as many as Ocarina of Time had</li></ul></div>
<h2>What critics loved</h2>
<p>Reviewers praised the open world of Leonida, the story of Jason and Lucia, and how much there is to do. Several called it Rockstar's best game.</p>
<h2>The one common complaint</h2>
<p>It runs at <b>30 frames per second</b> on consoles, with no 60 fps mode, and some reviewers mention a learning curve on the controls. <a href="/guides/gta-6-best-settings/">Best settings for GTA 6</a>.</p>
<h2>Where it ranks</h2>
<p>Before GTA 6, no game had reached a 99 on Metacritic since 1998. For comparison, GTA 4 has a 98 and GTA 5 a 97.</p>
{video("S5L5Mah6LIU","GTA 6 just got a 99 on Metacritic")}
{gearbox(GAME + STORAGE, "Getting GTA 6 after the reviews? Links go to the exact listings:")}
{sources([("Forbes: Metacritic score ties the all-time record","https://www.forbes.com/sites/paultassi/2026/11/18/the-gta-6-metacritic-review-score-is-in-and-ties-an-all-time-record/"),("GameSpot: a score so high it's only happened once","https://www.gamespot.com/articles/gta-6-has-a-metacritic-score-so-high-its-only-happened-once-before/"),("Kotaku: 99 Metacritic","https://kotaku.com/gta-6-review-scores-99-metacritic-rockstar-grand-theft-auto-vi-2000757999"),("GamesRadar: highest-rated game of all time","https://www.gamesradar.com/games/grand-theft-auto/gta-6-metacritic-score-makes-it-the-highest-rated-game-of-all-time-matching-the-og-zelda-ocarina-of-time/"),("Dot Esports: review roundup","https://dotesports.com/gta/news/gta-6-review-roundup")])}""",
 faq=[("What is GTA 6's Metacritic score?", "99, tied with The Legend of Zelda: Ocarina of Time for the highest score in Metacritic's history (as of November 18, 2026)."),
      ("Does GTA 6 have any bad reviews?", "As of November 18, 2026, there were no mixed or negative reviews on Metacritic.")],
 modified="2026-11-18")
guide("gta-6-game-awards-nominations", "GTA 6 at The Game Awards 2026: 8 Nominations Including Game of the Year",
 "GTA 6 earned 8 nominations at The Game Awards 2026, including Game of the Year and Best Performance for Lucia's actress Manni L. Perez, two days before launch.",
 "2026-11-17", f"""<h1>GTA 6 is up for <span>Game of the Year</span></h1>
<p class="meta">Updated November 17, 2026 · Vice Replay</p>
<p class="lede">The Game Awards 2026 nominations came out on November 17, two days before GTA 6 even launched, and GTA 6 got <b>8 nominations</b>, including <b>Game of the Year</b>.</p>
<h2>Lucia's actress, confirmed</h2>
<p>One nomination finally confirmed something fans had guessed since the first trailer: <b>Manni L. Perez</b> plays Lucia. She's nominated for Best Performance. Jason's actor still hasn't been officially revealed.</p>
<div class="note"><b>Update, December 24:</b> she won on December 10, and Rockstar's credits now name Dylan Rourke as Jason. <a href="/guides/gta-6-game-awards/">All the results</a>.</div>
<h2>Why this is unusual</h2>
<p>Games have to be out by the eligibility cutoff, and GTA 6 launches November 19, just inside it. Jurors got very little time with the game before voting on nominations.</p>
<h2>When are the winners revealed?</h2>
<p>The Game Awards 2026 show is on <b>December 10, 2026</b>, at the Peacock Theater in Los Angeles.</p>
<div class="box"><h3>Watch</h3><div class="btns"><a class="item" href="https://www.youtube.com/watch?v=xvudsg_o6ow" target="_blank" rel="noopener">GTA 6 just got nominated for Game of the Year<small>Vice Replay Short</small><span aria-hidden="true">→</span></a><a class="item" href="https://www.youtube.com/watch?v=_5ZWAUY75y4" target="_blank" rel="noopener">Lucia's actress is CONFIRMED<small>Vice Replay Short</small><span aria-hidden="true">→</span></a></div></div>
{sources([("Insider Gaming: Lucia's actress revealed","https://insider-gaming.com/gta-6-lucia-actress-officially-revealed-during-2026-game-awards-nominations/"),("GamesRadar: Lucia actor revealed","https://www.gamesradar.com/games/grand-theft-auto/gta-6-lucia-actor-revealed-thanks-to-the-game-awards-best-performance-nomination-and-yes-its-exactly-who-everyone-expected/"),("Destructoid: TGA 2026 nominations","https://www.destructoid.com/gta-6-the-game-awards-tga-nominations-2026/"),("Forbes: Game of the Year nominees","https://www.forbes.com/sites/paultassi/2026/11/17/the-6-game-of-the-year-nominees-at-the-game-awards--did-gta-6-make-it/")])}""")

# 11. Launch live hub (update the UPDATES list every day of launch week; newest first)
# Dec 22 (audit WEB-3): site/live.json feeds BOTH hubs: "html" = the English line, "html_es" + "time_es" = the Spanish
# one (only events already verified on an English line, translated); the Spanish hub was hand-typed and stopped at Dec 8
_LIVE = json.load(open(os.path.join(STUDIO, "site/live.json")))
UPDATES = [(u["time"], u["html"]) for u in _LIVE if u.get("html")]  # newest first
UPDATES_ES = [(u["time_es"], u["html_es"]) for u in _LIVE if u.get("html_es")]


def live_iso(t):
    """'Dec 20, 9 AM ET' -> '2026-12-20' (the newest such date that isn't after today, ET); None if unreadable."""
    from zoneinfo import ZoneInfo
    today = _dt.datetime.now(ZoneInfo("America/New_York")).date()
    m = _re.match(r"([A-Z][a-z]{2})[a-z]*\.? (\d{1,2})\b", t.strip())
    if not m:
        return None
    d = _dt.datetime.strptime(f"{m.group(1)} {m.group(2)} {today.year}", "%b %d %Y").date()
    return (d.replace(year=d.year - 1) if d > today else d).isoformat()


# Dec 22 (audit WEB-2): a hub's dateModified + sitemap lastmod = its newest item when that is newer than the review date
# (the English hub said Dec 7 to crawlers while it carried Dec 11 and Dec 20 news)
LIVE_MODIFIED = max(LIVE_REVIEWED, live_iso(next(u["time"] for u in _LIVE if u.get("html"))) or LIVE_REVIEWED)
LIVE_MODIFIED_ES = max(LIVE_REVIEWED, live_iso(next(u["time"] for u in _LIVE if u.get("html_es"))) or LIVE_REVIEWED)
guide("gta-6-launch-live", "GTA 6 Live Updates: Patches, Records and News After Launch",
 "GTA 6 news, newest first: patch notes, sales and streaming records, The Game Awards and PC news, all checked in 2+ sources, with the date we last reviewed the page.",
 "2026-11-17", f"""<h1>GTA 6 news: <span>live updates</span></h1>
<p class="meta">Last reviewed {nice_date(LIVE_REVIEWED)} · Newest update: {UPDATES[0][0]} · Vice Replay</p>
<p class="lede">GTA 6 came out on <b>November 19, 2026</b> on PS5 and Xbox Series X|S. Every confirmed update since then is on this page, newest first.</p>
<div class="box"><h3>Coming up (Eastern)</h3><ul class="list" style="margin:0">
<li data-ends="2026-12-10"><b>Thu Dec 10, 7:30 PM:</b> The Game Awards. GTA 6 has 8 nominations, the most this year. <a href="/guides/gta-6-game-awards/">Our preview</a></li>
<li><b>Next patch:</b> no date announced. The latest is 1.003.001 (Dec 8). <a href="/guides/gta-6-patch-notes/">Patch notes</a></li>
<li><b>PC:</b> no official date. A report says early 2027; Rockstar hasn't confirmed it. <a href="/guides/gta-6-pc-release-date/">What's known</a></li></ul></div>
<h2>Latest updates</h2>
{"".join(f'<div class="note"><b>{t}</b><br>{x}</div>' for t, x in UPDATES)}
<h2>Popular guides</h2>
<ul class="list"><li><a href="/guides/gta-6-storage/">Storage full? Free fixes first</a></li>
<li><a href="/guides/gta-6-patch-notes/">Patch notes: every fix so far</a></li>
<li><a href="/guides/gta-6-how-long-to-beat/">How long to beat GTA 6</a></li>
<li><a href="/guides/gta-6-cheats/">All 61 cheat codes</a></li>
<li><a href="/guides/gta-6-streaming-records/">Streaming records: who won launch week</a></li>
<li><a href="/guides/gta-6-launch-week-numbers/">Launch week in numbers</a></li></ul>
{gearbox(GAME + STORAGE, "Getting the game or making room for it? Links go to the exact listings (PlayStation says to clear at least 212 GB on a PS5):")}
{watchmore("pcoMWOraJA4")}""",
 faq=[("When did GTA 6 come out?", "November 19, 2026, on PS5 and Xbox Series X|S."),
      ("Is GTA 6 on PC?", "Not yet. There's no official PC date; a report says early 2027, but Rockstar hasn't confirmed it.")],
 modified=LIVE_MODIFIED)

# Spanish guides (es/guias/)
# trucos-gta-6: since Nov 30 a data guide (site/guides/trucos-gta-6.json: step by step, what you lose, PS4/Xbox One)

guide("espacio-gta-6", "¿Sin espacio para GTA 6? Libera espacio en PS5 y Xbox",
 "PlayStation pide liberar al menos 212 GB para GTA 6 en PS5. Primero las soluciones gratis para liberar espacio en PS5 y Xbox Series X|S, y luego qué buscar si necesitas más almacenamiento.",
 "2026-11-18", f"""<h1>¿Sin espacio? <span>Primero lo gratis</span></h1>
<p class="meta">Actualizado el 30 de noviembre de 2026 · Vice Replay</p>
<p class="lede">PlayStation pide liberar <b>al menos 212 GB</b> en PS5 para GTA 6 (en Xbox, unos 210 GB según los datos de la tienda de Xbox). Prueba primero lo gratis.</p>
<h2>1. Mira qué ocupa espacio</h2>
<p><b>PS5:</b> Ajustes → Almacenamiento → Almacenamiento de la consola → Juegos y aplicaciones. <b>Xbox:</b> Mis juegos y aplicaciones → Administrar → Almacenamiento.</p>
<h2>2. Borra sin perder nada</h2>
<p>Con las partidas en la nube activadas, borrar un juego no borra tu progreso, y puedes volver a descargar los juegos que tienes.</p>
<h2>3. Borra clips y capturas viejas</h2>
<p>Los videos y capturas antiguas ocupan mucho más de lo que parece.</p>
<h2>4. Guarda juegos en un disco USB</h2>
<p>Ambas consolas pueden guardar juegos en un disco USB externo. Los juegos de PS5 y Xbox Series hay que pasarlos de vuelta para jugarlos, pero es más rápido que descargarlos otra vez. Los juegos anteriores son la excepción: <b>los de PS4 se juegan directo desde el USB en una PS5</b> (Sony) y los de Xbox One se juegan desde el USB en Series X|S, así que sacarlos libera espacio interno para GTA 6.</p>
<p>Reglas de Sony para el USB en PS5: SuperSpeed USB de 5 Gbps o más, de 250 GB a 8 TB, conectado directo (sin hub). Las especificaciones de Xbox indican compatibilidad con discos externos USB 3.1.</p>
<p><b>Cómo mover un juego de PS5 (Sony):</b> ve a Configuración &gt; Almacenamiento &gt; Almacenamiento ampliado USB &gt; Formatear como almacenamiento ampliado USB (esto borra la unidad). Después, en tu Biblioteca de juegos, selecciona el juego, presiona el botón de opciones y elige Mover juegos y aplicaciones. Para volver a jugarlo, cópialo de vuelta a la consola.</p>
<h2>Si aún necesitas espacio</h2>
<p><b>PS5:</b> tiene una ranura para un SSD M.2 NVMe (PCIe Gen4, de 250 GB a 8 TB) y Sony pide que tenga disipador o lámina térmica. La guía de Sony incluye la PS5 original, la Slim y la PS5 Pro. <a href="/es/guias/mejor-ssd-gta-6/">Nuestra guía de SSD para PS5</a> tiene las medidas máximas y opciones de 1 TB y 2 TB. <b>Xbox Series X|S:</b> los juegos actuales solo funcionan desde el almacenamiento interno o una tarjeta de expansión oficial; busca "licencia oficial" o el sello Designed for Xbox (<a href="/es/guias/gta-6-xbox-almacenamiento/">GTA 6 en Xbox: cuánto espacio ocupa</a>).</p>
{gearbox(STORAGE, "Enlaces a los productos exactos que revisamos el 30 de noviembre (Amazon EE. UU.). Revisa la compatibilidad con tu consola antes de comprar:")}
{sources([("PlayStation: SSD M.2 en PS5","https://www.playstation.com/es-mx/support/hardware/ps5-install-m2-ssd/"),("PlayStation: Grand Theft Auto VI (al menos 212 GB en PS5) (oficial, revisada el 30 de nov.)","https://www.playstation.com/en-us/games/grand-theft-auto-vi/"),("PlayStation: almacenamiento USB extendido en PS5 (oficial, en inglés, revisada el 30 de nov.)","https://www.playstation.com/en-us/support/hardware/ps5-extended-storage/"),("Xbox: especificaciones de Xbox Series X (tarjetas de expansión, USB 3.1) (oficial, revisada el 30 de nov.)","https://www.xbox.com/en-US/consoles/xbox-series-x"),("Xbox Wire: guía de almacenamiento de Xbox Series X y Series S (los juegos de Xbox One se juegan desde USB)","https://news.xbox.com/en-us/2020/09/24/xbox-series-x-and-xbox-series-s-custom-storage-solution-primer/"),("Xbox: almacenamiento Series X|S","https://support.xbox.com/es-MX/help/hardware-network/console/xbox-series-x-s-storage-options")])}""",
 faq=[("¿Cuánto pesa GTA 6?", "PlayStation pide liberar al menos 212 GB en PS5; en Xbox, unos 210 GB según los datos de la tienda de Xbox. Rockstar no ha publicado un tamaño."),
      ("¿Puedo jugar juegos de PS4 desde un USB en la PS5?", "Sí. Sony dice que los juegos de PS4 se juegan directo desde el almacenamiento USB extendido; los de PS5 hay que copiarlos de vuelta al almacenamiento de la consola o a un SSD M.2 para jugarlos.")],
 lang="es", modified="2026-11-30")

guide("hora-de-lanzamiento-gta-6", "GTA 6: a qué hora salió y quién jugó primero",
 "GTA 6 salió a la medianoche hora local el 19 de noviembre de 2026 y ya se puede jugar. Lo que se reportó: quién jugó primero, EE. UU. y Xbox Cloud Gaming.",
 "2026-11-18", f"""<h1>GTA 6: <span>¿qué medianoche?</span></h1>
<p class="meta">Actualizado el 18 de noviembre de 2026 · Vice Replay</p>
<p class="lede">GTA 6 salió el jueves 19 de noviembre de 2026 en PS5 y Xbox Series X|S, y se desbloqueó a la <b>medianoche hora local</b> en cada región.</p>
<h2>Quién jugó primero</h2>
<p>Nueva Zelanda llegó primero a la medianoche: según las fichas de las tiendas antes del lanzamiento, alrededor de las 6 AM hora del Este de EE. UU. del 18 de noviembre. Luego Australia, Japón, India, Europa y Reino Unido.</p>
<h2>Latinoamérica y EE. UU.</h2>
<p>Antes del lanzamiento los reportes no coincidían: unos decían que en América se desbloquearía la noche del 18 de noviembre; otros esperaban la medianoche de cada zona horaria. No hemos confirmado cuál de las dos pasó, así que no lo damos como un hecho.</p>
<h2>Xbox Cloud Gaming</h2>
<p>Tres días antes del lanzamiento, Forbes reportó que empezaría a la <b>1 AM hora del Este</b>, no a la medianoche.</p>
<h2>El truco de Nueva Zelanda</h2>
<p>Algunos pensaban cambiar la región de su Xbox a Nueva Zelanda para jugar antes. No estaba confirmado para GTA 6 y podía poner en riesgo la cuenta. El juego ya salió, así que no hay razón para hacerlo.</p>
{gearbox(STORAGE)}
{sources([("Push Square","https://www.pushsquare.com/guides/gta-6-release-times-when-can-you-start-playing"),("Forbes: Xbox Cloud Gaming","https://www.forbes.com/sites/brianmazique/2026/11/16/xbox-just-revealed-the-exact-hour-gta-6-starts-streaming-and-it-isnt-midnight/")])}""",
 faq=[("¿A qué hora salió GTA 6?", "A la medianoche hora local del 19 de noviembre de 2026, región por región. Ya se puede jugar en PS5 y Xbox Series X|S.")], lang="es")

guide("gta-6-pc", "GTA 6 para PC o computadora: cuándo sale (lo que se sabe)",
 "GTA 6 salió solo en PS5 y Xbox Series X|S. Lo oficial sobre PC, el reporte de principios de 2027 y cómo jugarlo hoy en tu PC o computadora desde tu consola.",
 "2026-11-18", f"""<h1>GTA 6 en PC o computadora: <span>¿cuándo?</span></h1>
<p class="meta">Actualizado el 30 de diciembre de 2026 · Vice Replay</p>
<p class="lede"><b>Respuesta corta: no.</b> GTA 6 salió el 19 de noviembre de 2026 <b>solo en PS5 y Xbox Series X|S</b>. Todavía no hay fecha oficial para PC (revisado el 30 de diciembre: la página de Rockstar solo muestra PlayStation 5 y Xbox Series X|S), y cualquier "versión de PC" que veas no es oficial. Lo que sí puedes hacer hoy: jugarlo en tu PC o computadora con Uso a distancia (Remote Play) desde tu propia consola.</p>
<h2>Lo oficial</h2><p>La página de GTA VI de Rockstar solo muestra PlayStation 5 y Xbox Series X|S, y PlayStation México dice que "solo se puede jugar en consolas PlayStation 5". La única mención oficial de PC está en avisos legales. En diciembre, Take-Two pidió retirar proyectos no oficiales para PC y escribió que buscaban crear una versión de PC no autorizada "antes del lanzamiento comercial de Take-Two" (traducido; citado por GamesRadar y PC Gamer). En su aviso del 22 de diciembre la frase cambió: dice "antes de cualquier lanzamiento comercial oficial y autorizado para la plataforma" (traducido). No es un anuncio: no hay fecha, tienda ni precio. En mayo de 2026, el CEO de Take-Two, Strauss Zelnick, dijo que Rockstar "siempre empieza en consola" (Bloomberg, citado por PC Gamer).</p>
<p class="sources">Leímos los avisos de Take-Two directamente; los citamos a través de GamesRadar y PC Gamer.</p>
<h2>Lo reportado: principios de 2027</h2><p>En octubre de 2026, GamesBeat reportó, con cuatro fuentes anónimas de la industria, que Rockstar buscaba lanzar GTA 6 en PC <b>antes de que termine marzo de 2027</b>. Rockstar nunca se comprometió con esa fecha (VICE, 20 de diciembre). PC Gamer estimó en noviembre, por el historial de Rockstar, que no llegará antes de noviembre de 2027: es una estimación, no un reporte. GTA V tardó 19 meses en llegar a PC y Red Dead Redemption 2, 12 meses (VICE). Los rumores de diciembre no son pruebas: las "apps de prueba" de Rockstar en SteamDB apuntan a GTA 5 (Dexerto), y el rumor de una campaña del DualSense para PC no menciona GTA 6 (VICE).</p>
<h2>Requisitos, Steam y precio: no hay nada oficial</h2><p>Rockstar no ha compartido página de Steam ni requisitos para PC (VICE, 10 de diciembre). Cualquier tabla de "requisitos de GTA 6 para PC" es una estimación. Sin versión de PC tampoco hay precio de PC; en consola sí: <a href="/es/guias/precio-gta-6/">cuánto cuesta GTA 6 en cada país</a>.</p>
<h2>Cómo jugar GTA 6 en tu PC hoy (con tu consola)</h2><ul class="list"><li><b>Con PS5:</b> ve a Configuración &gt; Sistema &gt; Uso a distancia y activa "Activar el Uso a distancia". Instala la app PS Remote Play en una PC o computadora con Windows 10/11 o en una Mac, y conecta un control DualSense o DUALSHOCK 4 con cable USB. PlayStation México dice que GTA 6 es "compatible con el Uso a distancia".</li><li><b>Con Xbox Series X|S:</b> Xbox Wire explica (en inglés) que en la consola se activa en Settings &gt; Devices &amp; connections &gt; Remote features, y que en la PC se abre la app de Xbox y luego tu perfil &gt; Accessories &amp; remote play &gt; Remote play. Según Xbox Wire, necesitas una copia de GTA 6 de la tienda de Xbox.</li><li><b>¿La nube?</b> La tienda de Xbox México la muestra solo en Smart TV compatibles y consolas Xbox, no en PC. La página de GTA 6 de PlayStation México no muestra juego en la nube.</li></ul><p>Todas las plataformas, consola por consola: <a href="/es/guias/donde-se-puede-jugar-gta-6/">¿Dónde se puede jugar GTA 6?</a></p>
<h2>Cuidado con las "versiones de PC" no oficiales</h2><p>No existe versión oficial de PC: cualquier descarga, clave, "beta" o "port" de GTA 6 para PC no es oficial. Según los avisos legales de Take-Two, esos proyectos usan archivos filtrados de consola; lo demás son estafas. No pongas tu cuenta de PlayStation o Xbox en ningún sitio que te lo ofrezca.</p>
{sources([("Rockstar Games: Grand Theft Auto VI (plataformas, revisada el 30 dic.)","https://www.rockstargames.com/VI"),("PlayStation México: Grand Theft Auto VI (solo PS5, Uso a distancia)","https://www.playstation.com/es-mx/games/grand-theft-auto-vi/"),("Tienda de Xbox México: Grand Theft Auto VI (nube en Smart TV y consolas Xbox)","https://www.xbox.com/es-MX/games/store/grand-theft-auto-vi/9P3H4968GRSM/0017"),("Xbox Wire (23 nov., en inglés): GTA VI en la nube y con Remote Play","https://news.xbox.com/en-us/2026/11/23/grand-theft-auto-vi-xbox-cloud-and-remote-play/"),("PlayStation México Soporte: Uso a distancia en PC y Mac","https://www.playstation.com/es-mx/support/games/playstation-remote-play-on-pc-and-mac/"),("GamesRadar (2 dic.): los avisos de Take-Two mencionan un lanzamiento comercial en PC","https://www.gamesradar.com/games/grand-theft-auto/gta-6-pc-commercial-release-mentioned-by-take-two-as-it-justifies-taking-down-over-7-000-unofficial-projects-trying-to-beat-rockstar-to-the-punch/"),("PC Gamer (3 dic.): los avisos de Take-Two y el lanzamiento comercial en PC","https://www.pcgamer.com/games/grand-theft-auto/while-issuing-takedowns-against-thousands-of-unofficial-gta-6-port-projects-online-take-two-casually-confirmed-its-own-commercial-release-of-gta-6-on-pc/"),("VICE (20 dic.): los rumores de la fecha de GTA 6 en PC","https://www.vice.com/en/article/gta-6-pc-release-date-ps5-controller-rumor/"),("VICE (10 dic.): sin página de Steam ni requisitos","https://www.vice.com/en/article/gta-6-online-release-date-rumors/"),("PC Gamer, citando a Bloomberg (4 may.): Zelnick y la consola primero","https://www.pcgamer.com/gaming-industry/pc-players-arent-grand-theft-auto-6s-core-audience-take-two-ceo-says-and-thats-why-we-have-to-wait-for-it/"),("PC Gamer: fecha de GTA 6 en PC (estimación)","https://www.pcgamer.com/games/grand-theft-auto/gta-6-pc-release-date/"),("Dexerto (9 dic.): las apps de SteamDB apuntan a GTA 5","https://www.dexerto.com/gta/gta-6-pc-speculation-picks-up-after-rockstar-test-apps-appear-on-steam-3435338/")])}""",
 faq=[("¿GTA 6 sale en PC?", "Todavía no. No hay fecha oficial; un reporte de octubre habla de antes de que termine marzo de 2027, sin confirmar."),
      ("¿Son reales las versiones de GTA 6 para PC que hay en internet?", "No. Rockstar solo vende GTA 6 para PS5 y Xbox Series X|S. Cualquier versión o 'port' de PC no es oficial: según Take-Two, usa archivos filtrados de consola, o es una estafa."),
      ("¿Cómo jugar GTA 6 en PC?", "Con Uso a distancia (Remote Play) desde tu propia consola: con la app PS Remote Play desde una PS5, o con la app de Xbox para PC desde una Xbox Series X|S. Necesitas la consola y el juego."),
      ("¿Cuáles son los requisitos de GTA 6 para PC?", "No hay requisitos oficiales: Rockstar no ha anunciado versión de PC ni ha compartido requisitos (VICE, 10 de diciembre). Cualquier lista es una estimación."),
      ("¿GTA 6 está en Steam?", "Rockstar no lo ha anunciado: solo muestra PS5 y Xbox Series X|S y no ha compartido una página de Steam (VICE, 10 de diciembre)."),
      ("¿Cuánto cuesta GTA 6 para PC?", "No hay versión de PC, así que no hay precio de PC.")], lang="es", modified="2026-12-30")

guide("gta-6-lanzamiento-en-vivo", "GTA 6 en vivo: parches, récords y noticias tras el lanzamiento",
 "Noticias de GTA 6, de la más nueva a la más vieja: notas del parche, récords de ventas y de streaming, The Game Awards y PC. Todo revisado en 2+ fuentes.",
 "2026-11-18", f"""<h1>Noticias de GTA 6: <span>en vivo</span></h1>
<p class="meta">Revisado el {nice_date(LIVE_REVIEWED, "es")} · Última noticia: {UPDATES_ES[0][0]} · Vice Replay</p>
<p class="lede">GTA 6 salió el <b>19 de noviembre de 2026</b> en PS5 y Xbox Series X|S. Aquí está cada novedad confirmada desde entonces.</p>
<div class="box"><h3>Lo que viene (hora del Este de EE. UU.)</h3><ul class="list" style="margin:0">
<li data-ends="2026-12-10"><b>Jue 10 dic, 7:30 PM:</b> The Game Awards. GTA 6 tiene 8 nominaciones. <a href="/es/guias/gta-6-premios-game-awards/">Nuestra previa</a></li>
<li><b>Próximo parche:</b> sin fecha anunciada. El último es el 1.003.001 (8 dic). <a href="/es/guias/gta-6-notas-del-parche/">Notas del parche</a></li>
<li><b>PC:</b> sin fecha oficial; un reporte habla de principios de 2027, sin confirmar. <a href="/es/guias/gta-6-pc/">Lo que se sabe</a></li></ul></div>
<h2>Últimas noticias</h2>
{"".join(f'<div class="note"><b>{t}</b><br>{x}</div>' for t, x in UPDATES_ES)}
<h2>Guías populares</h2>
<ul class="list"><li><a href="/es/guias/espacio-gta-6/">¿Sin espacio? Primero lo gratis</a></li><li><a href="/es/guias/cuanto-dura-gta-6/">Cuánto dura GTA 6</a></li><li><a href="/es/guias/trucos-gta-6/">Trucos de GTA 6</a></li><li><a href="/es/guias/gta-6-pc/">GTA 6 en PC</a></li></ul>
{gearbox(GAME + STORAGE, "Enlaces directos (Amazon EE. UU.):")}""",
 faq=[("¿Cuándo salió GTA 6?", "El 19 de noviembre de 2026 en PS5 y Xbox Series X|S."),
      ("¿GTA 6 está en PC?", "Todavía no. No hay fecha oficial; un reporte habla de principios de 2027, sin confirmar.")], lang="es", modified=LIVE_MODIFIED_ES)

# Guides written as data by the daily run: site/guides/<slug>.json
# {"slug","lang":"en|es","title","desc","date","video":"YouTube id or null","card":[line1,line2,"screenshot.jpg"],
#  "lede","sections":[[heading, html]],"note","faq":[[q,a]],"gear":["game","storage"],"sources":[[name,url]]}
import glob as _glob


def pin_meta(p):
    """The facts about a pin that the map AND the progress dashboard share, so they can never disagree (Nov 29):
    permanent id, how it's known, region, old ids, chapter."""
    m = {"id": p.get("id") or _re.sub(r"[^a-z0-9]+", "-", p["en"]["t"].lower().replace("'", "")).strip("-")}  # permanent id
    # Nov 29 (owner: "Clearly label locations"): how each spot is known; nothing says "verified in our gameplay"
    # until a pin carries a first-hand test record ("first_hand": true is set only from studio.sources test records)
    m["vs"] = pin_class(p)
    m["r"] = p.get("at", "")  # region / place name: searchable
    if p.get("old_ids"):
        m["old"] = p["old_ids"]
    chs = [int(c) for c in _re.findall(r"[Cc]hapter (\d)", p["en"]["d"] + " " + p["en"]["t"])]
    if chs:  # chapter requirement (number only, no story detail) for the "My chapter" filter
        m["ch"] = min(chs)
    return m


MAP_V2_CSS = (  # Dec 7 (VR_MAP_V2 only): status labels, dashed ring for approximate pins, 24 px+ targets, full screen
    '.vrpin.vrapprox b{border-style:dashed;opacity:.92}.vrpin.vrapprox::after{content:"";position:absolute;left:50%;top:50%;'
    'width:46px;height:46px;margin:-23px 0 0 -23px;border:2px dashed rgba(255,255,255,.9);border-radius:50%;'
    'background:rgba(255,197,49,.14);pointer-events:none}.vrsmall .vrpin b{width:24px;height:24px;margin:3px;font-size:11px}'
    '.vrsmall .vrpin.vrapprox::after{width:36px;height:36px;margin:-18px 0 0 -18px}'
    '.vrst{font-weight:700}.leaflet-popup .vrst-ok{color:#0a7a45}.leaflet-popup .vrst-approx{color:#8a5a00}'
    '.leaflet-popup .vrst-conflict{color:#b00040}.leaflet-popup .vrst-reported{color:#5b4b70}.leaflet-popup .vrprec{color:#5b4b70}'
    '.vrlist .vrst-ok{color:#2fd38a}.vrlist .vrst-approx{color:#ffc531}.vrlist .vrst-conflict{color:#ff7a9c}'
    '.vrlist .vrst-reported{color:#cfc3e4}.vrlist .vrprec{color:var(--muted)}'
    '.leaflet-popup-content .vrbtn,.leaflet-popup-content .vrlink,.leaflet-popup-content .vrfav{min-height:32px;padding:4px 8px}'
    '.vrcopybox{display:block;width:100%;box-sizing:border-box;margin-top:6px;padding:6px;font:14px var(--body);'
    'border:1px solid #b7a9cf;border-radius:6px;color:#0d0717;background:#fff}'
    '.leaflet-left .vrfs{clear:none;float:left}.vrfs{display:block;width:44px;height:44px;padding:0;border-radius:8px;'
    'border:2px solid rgba(0,0,0,.25);background:#fff;color:#0d0717;font:700 22px/1 var(--body);cursor:pointer}'
    '.vrfs:focus-visible{outline:3px solid #00e5d2}'
    '#vrmap.vrfull{height:100vh!important;height:100dvh!important}#vrmap:fullscreen{width:100vw;height:100vh!important;'
    'border-radius:0;margin:0}#vrmap.vrfull .leaflet-top{top:env(safe-area-inset-top,0px)}'
    '#vrmap.vrfull .leaflet-bottom{bottom:env(safe-area-inset-bottom,0px)}#vrmap.vrfull .leaflet-left{left:env(safe-area-inset-left,0px)}'
    '#vrmap.vrfull .leaflet-right{right:env(safe-area-inset-right,0px)}.vrcats a{font-weight:700}'
    '.vrtoggle,.vrlegend .vrlink{min-height:28px}'
    # Dec 7 growth phase (G1, docs/proposals/map-touch-targets-RECEIPT.md): phones and tablets only (primary pointer is a
    # finger), the controls people tap again and again get 44 px targets. The popup x keeps its place and look: only
    # its tap area grows, partly past the popup's corner, where a tap on the map closes the popup anyway.
    '@media (pointer:coarse){#vrmap.leaflet-touch .leaflet-bar a{width:44px;height:44px;line-height:44px}'
    '#vrmap a.leaflet-popup-close-button{width:44px;height:44px;top:-6px;right:-10px;font:18px/44px Tahoma,Verdana,sans-serif}'
    '#vrmap .vrtoggle{min-height:44px}#vrmap.vrcompact .vrlegend:not(.open){padding-top:0;padding-bottom:0}'
    '.leaflet-popup-content .vrbtn,.leaflet-popup-content .vrlink,.leaflet-popup-content .vrfav,'
    '.vrlegend .vrtoday,.vrlegend .vrsearch,.vrprog .vrbtn{min-height:44px}'
    # the layer and filter rows (Places, Easter eggs ... Hide found, Favourites) were 20 px tall with 13 px boxes. Each
    # row is its label, so 44 px rows make whole-row targets; the six layer rows sit two to a line so the panel grows
    # ~12 px, not ~150, and "Next unfound" stays where it was (one column of 44 px rows pushed it out of view)
    '#vrmap .vrlegend label{min-height:44px}#vrmap .vrlegend input[type=checkbox]{flex:none;width:20px;height:20px;margin:0}'
    '#vrmap .vrbody>label{display:inline-flex;width:50%;box-sizing:border-box;vertical-align:top;padding-right:4px;line-height:1.25}}'
    # the popup's action row stays in view at the bottom of a popup that scrolls (before: 28 of 52 popups on an iPhone 13
    # hid Mark as found / Copy link / Save below the fold); a soft edge shows there is more text above it
    '.leaflet-popup-scrolled .vract{position:sticky;bottom:0;background:#fff;box-shadow:0 -10px 8px -8px rgba(13,7,23,.28)}'
    # Dec 23 (docs/proposals/map-overlap-INVESTIGATION.md option C): the "pins here" chooser for pins that still touch
    # from zoom 4. Every row is a whole 44 px button on every device; the number badge matches the pin's colour
    '.vrpickh{margin:0 0 4px;font-weight:700;color:#5b4b70}.vrpickrow{display:flex;align-items:center;gap:8px;width:100%;'
    'min-height:44px;margin:0;padding:4px 6px;border:0;border-top:1px solid #e6def2;border-radius:0;background:none;'
    'color:#0d0717;font:600 14px/1.25 var(--body);text-align:left;cursor:pointer}.vrpickh+.vrpickrow{border-top:0}'
    '.vrpickrow:hover{background:#f3edfb}.vrpickrow:focus-visible{outline:3px solid #d6006f;outline-offset:-3px}'
    '.vrpickn{flex:none;display:flex;align-items:center;justify-content:center;width:26px;height:26px;border-radius:50%;'
    'border:2px solid #fff;box-shadow:0 0 0 2px rgba(13,7,23,.45);color:#0d0717;font:700 12px/1 var(--body)}'
    '.vrpickrow small{display:block;margin-top:2px;color:#5b4b70;font-weight:500;font-size:12px}')


_MAP_V2_QUAL = None


def _map_v2_categories():
    """Dec 7 (VR_MAP_V2 only): map categories with 5+ reliable published pins, from the location registry."""
    global _MAP_V2_QUAL
    if _MAP_V2_QUAL is None:
        src = json.load(open(os.path.join(STUDIO, "site", "map-pins.json")))
        _MAP_V2_QUAL = _mapv2.qualifying(_mapv2.category_summary(src["pins"], src["cats"], _REG))
    return _MAP_V2_QUAL


def map_category_pages():
    """Dec 7 (VR_MAP_V2 only): /map/<category>/ + /es/mapa/<categoria>/ for categories with 5+ reliable pins: our own
    text, every pin with its registry label, a link to the map filtered to that layer (?layer=), our public videos only
    (site/pin-videos.json), hreflang pairs. No affiliate links (licensing hold) and no new map or screenshot images."""
    try:
        pv = json.load(open(os.path.join(STUDIO, "site", "pin-videos.json"))).get("pins", {})
    except (OSError, ValueError):
        pv = {}
    made = []
    for s in _map_v2_categories():
        en, es_ = _mapv2.category_path(s["cat"], "en"), _mapv2.category_path(s["cat"], "es")
        ALT[en], ALT[es_] = es_, en
        for lang, path in (("en", en), ("es", es_)):
            c = _mapv2.CATEGORY_TEXT[s["cat"]][lang]
            page(path, c["title"] + " · Vice Replay", c["desc"], _mapv2.category_body(s, lang, pv, video_ok, _REG.get("built", "")),
                 jsonld=[_mapv2.breadcrumbs(lang, c["title"], path, DOMAIN)], lang=lang)
            made.append(path)
    return made


def interactive_map(lang="en", only=None):
    """Nov 24 (owner: "research those maps pictures more"): Rockstar's official Leonida map, zoomable to full HD
    (tiles from tools/map_tiles.py), with our pins from site/map-pins.json and category filters. A guide JSON section
    that contains <!--MAP--> gets it, followed by a numbered list of the pins (tap one to fly to it)."""
    import shutil
    import sys
    sys.path.insert(0, STUDIO)
    from studio import mapoverlap
    src = json.load(open(os.path.join(STUDIO, "site", "map-pins.json")))
    os.makedirs(os.path.join(SITE, "js"), exist_ok=True)
    shutil.copy(os.path.join(STUDIO, "site", "assets", "vr-map.js"), os.path.join(SITE, "js", "vr-map.js"))
    cats = [{"id": c["id"], "color": c["color"], "name": c[lang]} for c in src["cats"]]
    try:  # Nov 29: our PUBLIC video about each spot (studio.related writes it after a live YouTube status check)
        vids = json.load(open(os.path.join(STUDIO, "site", "pin-videos.json"))).get("pins", {})
    except (OSError, ValueError):
        vids = {}
    pins = []
    for n, p in enumerate(src["pins"], 1):
        # Dec 23: one shared position rule (studio/mapoverlap.py), so the overlap test checks exactly what the map shows
        x, y = mapoverlap.display_xy(p)  # just above a printed place name unless the pin has its own dx/dy
        t = p[lang]
        meta = pin_meta(p)
        slug = meta["id"]
        pins.append({"n": n, "id": slug, "cat": p["cat"], "x": x, "y": y,
                     "t": t["t"], "d": t["d"], "when": t.get("when", ""),
                     "k": (p["en"]["t"] + " " + _pin_words(p["en"]["d"]) + " " + " ".join(p.get("aliases", []))) if lang == "es" else " ".join(p.get("aliases", []))})
        if p.get("src"):  # Nov 29: the evidence behind each spot, in the popup ("Sources: Game8, PC Gamer")
            pins[-1]["s"] = ", ".join(p["src"][:4])
        pins[-1]["vs"] = meta["vs"]
        pins[-1]["r"] = meta["r"]
        if "old" in meta:
            pins[-1]["old"] = meta["old"]
        if "ch" in meta:
            pins[-1]["ch"] = meta["ch"]
        # Nov 29 (owner: location-specific guide links): only where a guide page really answers that spot
        g = PIN_GUIDES.get(slug) or PIN_GUIDES.get("cat:" + p["cat"])
        if g and os.path.exists(os.path.join(SITE, g[lang].strip("/"), "index.html")):
            pins[-1]["g"] = g[lang]
        v = (vids.get(slug) or {}).get(lang)
        if v:
            pins[-1]["v"], pins[-1]["vl"] = v["id"], 1 if v.get("long") else 0
        if MAP_V2:  # Dec 7: the registry's status (st), precision note (pr), dashed ring (ap) + its EN/ES names to search
            loc = _mapv2.pin_records(_REG).get(slug)
            pins[-1].update(_mapv2.pin_fields(loc, lang))
            more = [x for x in _mapv2.search_names(loc) if x.lower() not in (t["t"] + " " + pins[-1]["k"]).lower()]
            pins[-1]["k"] = " ".join([pins[-1]["k"], *more]).strip()
    data = {"lang": lang, "w": 5775, "h": 7900, "cats": cats, "pins": pins}
    if only:  # a category page (<!--MAP:mods-->): opens on that layer, lists only its pins; the rest stay one tap away
        data["only"] = list(only)
    if MAP_V2:
        data.update(_mapv2.map_data_extras(lang))
        for f in ("vr-fold.js", "vr-map-v2.js"):
            with open(os.path.join(STUDIO, "site", "assets", f), encoding="utf-8") as src, open(os.path.join(SITE, "js", f), "w", encoding="utf-8") as out:
                out.write(_mapv2.without_notes(src.read()))
    data = json.dumps(data, ensure_ascii=False).replace("</", "<\\/")
    es = lang == "es"
    hint = ("Pellizca o usa la rueda para acercarte hasta las calles; toca un pin para ver qué hay y dónde. Los pines marcan la zona."
            if es else "Pinch or scroll to zoom down to street names; tap a pin for what's there. Pins mark the area.")
    def watch(p):
        if not p.get("v"):
            return ""
        url = f"https://www.youtube.com/watch?v={p['v']}" if p.get("vl") else f"https://www.youtube.com/shorts/{p['v']}"
        label = ("▶ ver nuestro video" if es else "▶ watch our video") if not p.get("vl") else ("▶ ver la guía en video" if es else "▶ watch the video guide")
        return f' <a class="vrwatch" href="{url}" target="_blank" rel="noopener">{label}</a>'
    def label(p):  # Dec 7 (VR_MAP_V2 only): the registry status in plain words on every list row
        if not MAP_V2 or not p.get("st"):
            return ""
        note = _mapv2.PRECISION_NOTE.get(p.get("pr") or "", {}).get(lang)
        return " " + _mapv2.status_html(p["st"], lang) + (f' <small class="vrprec">{html.escape(note)}</small>' if note else "")
    items = "".join(f'<li id="{p["id"]}-item"><a href="#{p["id"]}" data-pin="{p["n"]}"><b>{p["n"]}. {html.escape(p["t"])}</b></a>: {html.escape(p["d"])}'
                    + (f' <i>({html.escape(p["when"])})</i>' if p["when"] else "") + watch(p) + label(p) + "</li>" for p in pins
                    if not only or p["cat"] in only)
    style = ('<style>#vrmap{height:min(78vh,720px);border-radius:14px;border:1px solid var(--line);margin:12px 0 6px;background:#0d0717}'
             '.vrpin b{display:flex;align-items:center;justify-content:center;width:30px;height:30px;border-radius:50%;color:#0d0717;'
             'font:700 14px/1 var(--body);border:2px solid #fff;box-shadow:0 0 0 3px rgba(13,7,23,.55),0 0 14px rgba(255,31,142,.6)}'
             '.vrsmall .vrpin b{width:18px;height:18px;margin:6px;font-size:10px;border-width:1.5px;box-shadow:0 0 0 2px rgba(13,7,23,.5)}'
             '.vrlegend{background:rgba(13,7,23,.88);color:#f4eefc;padding:8px 10px;border-radius:10px;font:600 13px/1.5 var(--body);max-height:calc(min(78vh,720px) - 24px);overflow-y:auto;overscroll-behavior:contain}#vrmap.vrfull .vrlegend{max-height:calc(100vh - 24px)}'
             '.vrlegend label{display:flex;align-items:center;gap:6px;cursor:pointer}.vrlegend i{width:12px;height:12px;border-radius:50%;display:inline-block}'
             '.leaflet-container img.leaflet-tile{mix-blend-mode:normal;width:256.6px!important;height:256.6px!important}.leaflet-popup-content{font:14px/1.45 var(--body)}.vrdone b{opacity:.45;filter:grayscale(.6)}.vrok{color:#0a7a45;font-weight:700}.leaflet-popup .vrlink{color:#5b4b70}.vrbtn{margin-top:8px;padding:6px 10px;border-radius:8px;border:0;background:#d6006f;color:#fff;font:600 13px var(--body);cursor:pointer}.vrprog{margin-top:6px;padding-top:6px;border-top:1px solid rgba(255,255,255,.2)}.vrcount{display:block;color:#00e5d2}.vrlink{background:none;border:0;color:#b7a9cf;text-decoration:underline;font:12px var(--body);padding:0;cursor:pointer}.vrdone-item{opacity:.55;text-decoration:line-through}.vrsearch{width:100%;margin:0 0 6px;padding:6px 8px;border-radius:7px;border:1px solid rgba(255,255,255,.25);background:rgba(255,255,255,.08);color:#f4eefc;font:16px var(--body)}.vrlegend small{color:#cfc3e4;margin-left:2px;font-size:12px}.vrnext{display:block;margin:6px 0 4px;padding:5px 9px}.vrlist li{margin-bottom:8px}.vrwatch{white-space:nowrap;font-weight:600}.vrvs{font-weight:700;color:#5b4b70}.vrvs-first,.vrvs-official{color:#0a7a45}.vrvs-unconfirmed{color:#a04000}.vrfav{background:none;border:0;color:#8a5a00;font:600 13px var(--body);cursor:pointer;padding:0 0 0 6px}.vrtoday{display:block;width:100%;text-align:left;margin:0 0 6px;padding:6px 8px;border-radius:8px;border:1px solid #00e5d2;background:rgba(0,229,210,.12);color:#f4eefc;font:600 13px/1.35 var(--body);cursor:pointer}.vrtoday small{display:block;color:#b7a9cf;font-weight:400;margin:0}.vrlist{list-style:none;padding-left:0}.vrtoggle{display:none;background:none;border:0;color:#f4eefc;font:700 14px var(--body);padding:2px 0;cursor:pointer}.vrfullbtn{display:block;margin-bottom:6px}.vrhint{position:absolute;left:50%;bottom:14px;transform:translateX(-50%);z-index:800;background:rgba(13,7,23,.85);color:#fff;font:600 13px var(--body);padding:6px 12px;border-radius:20px;pointer-events:none}#vrmap.vrfull{position:fixed;inset:0;height:100vh!important;width:100vw;z-index:9999;border-radius:0;margin:0}body.vrnoscroll{overflow:hidden}#vrmap.vrcompact .vrtoggle{display:block}#vrmap.vrcompact .vrlegend:not(.open) .vrbody,#vrmap.vrcompact .vrlegend:not(.open) .vrfullbtn{display:none}@media(max-width:640px){#vrmap{height:64vh}.vrtoggle{display:block}.vrlegend:not(.open) .vrbody,.vrlegend:not(.open) .vrfullbtn{display:none}.vrlegend{max-width:78vw;max-height:calc(64vh - 24px)}.vrprog .vrlink{font-size:13px}}</style>')
    script, cats_line = '<script src="/js/vr-map.js"></script>', ""
    if MAP_V2:  # Dec 7: labels, dashed ring for approximate pins, 24 px pins zoomed out, full screen + safe areas
        style = style.replace("</style>", MAP_V2_CSS + "</style>")
        script = '<script src="/js/vr-fold.js"></script><script src="/js/vr-map-v2.js"></script>'
        cats_line = "" if only else _mapv2.category_links(_map_v2_categories(), lang)
    return (f'<link rel="stylesheet" href="/js/leaflet.css">{style}<div id="vrmap" role="application" '
            f'aria-label="{"Mapa interactivo de Leonida" if es else "Interactive map of Leonida"}"></div>'
            f'<p class="meta">{hint}</p>' + cats_line
            + (f'<p class="meta"><a href="{"/es/progreso/" if es else "/progress/"}">{"✅ Tu progreso: encontrados, guardados y copia de seguridad →" if es else "✅ Your progress: found, saved and a backup →"}</a></p>' if not only else "")
            + f'<ul class="list vrlist">{items}</ul>'
            f'<script type="application/json" id="vrpins">{data}</script>'
            '<script src="/js/leaflet.js"></script>' + script)


def vehicle_table(lang="en"):
    """Nov 29 (owner: "a small verified vehicle database"): site/vehicles.json as one list of cards inside an existing
    guide (cards, not a table: readable on a phone). Every card says where its facts come from and when they were
    checked; 'not reported' is never filled in by guessing."""
    try:
        d = json.load(open(os.path.join(STUDIO, "site", "vehicles.json")))
    except (OSError, ValueError):
        return ""
    es = lang == "es"
    L = "es" if es else "en"
    try:
        vids = json.load(open(os.path.join(STUDIO, "site", "pin-videos.json"))).get("pins", {})
    except (OSError, ValueError):
        vids = {}
    lab = (("Cómo conseguirlo", "Capítulo", "Registro", "Rastreador", "Fuentes", "según las guías", "mapa") if es else
           ("How to get it", "Chapter", "Registration", "Tracker", "Sources", "guide-reported", "map"))
    cards = []
    for v in d.get("vehicles", []):
        links = []
        if v.get("pin"):
            links.append(f'<a href="{"/es/guias/mapa-gta-6/" if es else "/guides/gta-6-map-leonida-places/"}#{v["pin"]}">📍 {lab[6]}</a>')
        pv = (vids.get(v.get("pin") or "") or {}).get(L)
        if pv and not pv.get("long"):
            links.append(f'<a href="https://www.youtube.com/shorts/{pv["id"]}" target="_blank" rel="noopener">▶ video</a>')
        srcs = ", ".join(f'<a href="{html.escape(u)}" target="_blank" rel="noopener">{html.escape(n)}</a>' if u else html.escape(n)
                         for n, u in v.get("sources", []))
        note = f'<br><i>{html.escape(v["note"])}</i>' if v.get("note") and not es else ""
        cards.append(f'<li><b>{html.escape(v["name"])}</b> · {html.escape(v["category"][L])}'
                     + (f' · {" · ".join(links)}' if links else "")
                     + f'<br>{lab[0]}: {html.escape(v["acquisition"][L])}{note}'
                     + f'<br>{lab[1]}: {v["chapter"] or "—"} · {lab[2]}: {html.escape(v["registration"][L])} · {lab[3]}: {html.escape(v["tracker"][L])}'
                     + f'<br><small>{lab[4]}: {srcs} ({lab[5]}, {d.get("checked", "")})</small></li>')
    intro = ("<p>Datos de guías publicadas (no probados por nosotros todavía); \"sin datos\" = ninguna fuente lo dice aún.</p>" if es else
             "<p>From published guides (not tested by us yet); \"not reported\" = no source says it yet.</p>")
    track = (f'<p><a href="{"/es/progreso/#vrme-tracker" if es else "/progress/#vrme-tracker"}">'
             f'{"✅ Marca los que ya tienes en tu registro de progreso →" if es else "✅ Mark the ones you own in your completion tracker →"}</a></p>')
    return intro + f'<ul class="list">{"".join(cards)}</ul>' + track


_MAPTAG = _re.compile(r"<!--MAP(?::([a-z,]+))?-->")  # <!--MAP--> = every pin; <!--MAP:mods--> = a category page
_JSON = [json.load(open(_f)) for _f in sorted(_glob.glob(os.path.join(STUDIO, "site/guides/*.json")))]
for _g in _JSON:  # "pair": slug of the same guide in the other language (EN guides/<slug>/ <-> ES es/guias/<slug>/)
    if _g.get("pair") and _g.get("lang", "en") == "en":
        ALT[f"guides/{_g['slug']}/"] = f"es/guias/{_g['pair']}/"
        ALT[f"es/guias/{_g['pair']}/"] = f"guides/{_g['slug']}/"
# Nov 30 (owner "CONTENT DISTRIBUTION AND GROWTH PHASE" #2 + #4): the shopping & customization guides link to each other,
# to the shop pins on the map and to the tracker, near the top. Only features that exist: the map's "shops" layer
# (count from the pin data) and the browser-only tracker. Spanish has its own set (Spanish demand: ropa + zapatos).
SHOP_EN = ["gta-6-shopping-guide", "gta-6-clothing-stores", "gta-6-shoe-stores", "gta-6-masks", "gta-6-tattoo-shops",
           "gta-6-jewelry", "gta-6-character-customization"]
SHOP_ES = ["tiendas-de-ropa-gta-6", "tienda-de-zapatos-gta-6"]


def shop_box(slug, lang):
    n = sum(1 for p in json.load(open(os.path.join(STUDIO, "site", "map-pins.json")))["pins"] if p.get("cat") == "shops")
    if lang == "es":
        items = [("tiendas-de-ropa-gta-6", "/es/guias/tiendas-de-ropa-gta-6/", "Ropa, máscaras y ropa exclusiva: dónde comprar"),
                 ("tienda-de-zapatos-gta-6", "/es/guias/tienda-de-zapatos-gta-6/", "Zapatos y tenis: la primera zapatería")]
        lis = "".join(f'<li><a href="{u}">{t}</a></li>' for s, u, t in items if s != slug)
        lis += (f'<li><a href="/es/guias/mapa-gta-6/?layer=shops">Las tiendas en el mapa</a> ({n} marcadas por ahora)</li>'
                '<li><a href="/es/progreso/">Guarda los lugares que ya encontraste</a> (sin cuenta, en tu navegador)</li>')
        return f'<div class="box"><h3>Estilo en GTA 6</h3><ul class="list" style="margin:0">{lis}</ul></div>'
    items = [("gta-6-shopping-guide", "See every store type and where to go"), ("gta-6-clothing-stores", "Clothing stores"),
             ("gta-6-shoe-stores", "Shoe stores"), ("gta-6-masks", "Masks"), ("gta-6-tattoo-shops", "Tattoo shops"),
             ("gta-6-jewelry", "Jewelry"), ("gta-6-character-customization", "Everything you can customize")]
    first = "".join(f'<li><a href="/guides/{s}/">{t}</a></li>' for s, t in items[:1] if s != slug)
    rest = " · ".join(f'<a href="/guides/{s}/">{t}</a>' for s, t in items[1:] if s != slug)
    return (f'<div class="box"><h3>Shopping in GTA 6</h3><ul class="list" style="margin:0">{first}<li>{rest}</li>'
            f'<li><a href="/guides/gta-6-map-leonida-places/?layer=shops">The shops on the map</a> ({n} pinned so far)</li>'
            '<li><a href="/progress/">Save the spots you\'ve found</a> (no account, kept in your browser)</li></ul></div>')


for g in _JSON:
    if g.get("card"): CARDS[g["slug"]] = tuple(g["card"])
    items = (GAME if "game" in g.get("gear", []) else []) + (STORAGE if "storage" in g.get("gear", []) else []) + (GEAR if "gear" in g.get("gear", []) else [])
    es = g.get("lang") == "es"
    h1 = g.get("h1") or g["title"]
    _pins = json.load(open(os.path.join(STUDIO, "site", "map-pins.json")))["pins"]
    pins_n = len(_pins)
    spots_n = sum(1 for p in _pins if p.get("cat") != "places")   # Nov 29: "places" are names printed on Rockstar's map
    g = json.loads(json.dumps(g).replace("{PINS}", str(pins_n)).replace("{SPOTS}", str(spots_n))
                   .replace("{PLACES}", str(pins_n - spots_n)))  # counts from the pin data (Nov 24: page said 30, map had 31)
    body = f'<h1>{h1}</h1><p class="meta">{"Actualizado el" if es else "Updated"} {nice_date(g.get("modified") or g["date"], "es" if es else "en")} · Vice Replay</p><p class="lede">{g.get("lede", "")}</p>'
    body += shop_box(g["slug"], g.get("lang", "en")) if g["slug"] in SHOP_EN + SHOP_ES else ""
    body += verdict_box(g)
    body += video(g["video"], g["title"]) if g.get("video") else ""
    body += "".join(_MAPTAG.sub(lambda m: interactive_map(g.get("lang", "en"), (m.group(1) or "").split(",") if m.group(1) else None),
                                f"<h2>{html.escape(h)}</h2>{b}").replace("<!--VEHICLES-->", vehicle_table(g.get("lang", "en")))
                    .replace("<!--CHEATS-->", _cheats.table(g.get("lang", "en")) if "<!--CHEATS-->" in b else "")
                    .replace(_challenges.TAG, _challenges.table(g.get("lang", "en")) if _challenges.TAG in b else "")
                     for h, b in g.get("sections", []))
    body += f'<div class="note">{g["note"]}</div>' if g.get("note") else ""
    body += gearbox(items, "Enlaces (Amazon EE. UU.):" if es else "Getting GTA 6 or making room for it? Links go to current listings:") if items else ""
    body += prime_box("es" if es else "en") if g.get("prime_only") else ""
    body += watchmore(g["video"], "es" if es else "en") if g.get("video") else ""
    body += sources([tuple(x) for x in g.get("sources", [])]) if g.get("sources") else ""
    guide(g["slug"], g["title"], g["desc"], g["date"], body, faq=[tuple(x) for x in g.get("faq", [])] or None, lang=g.get("lang", "en"),
          modified=g.get("modified"), lead=not g.get("map_first"))  # Nov 26: "modified" = refreshed page (dateModified)

# Search box on the guide lists (Nov 24): filters the cards as you type, no server needed
SEARCH_JS = ('<script>(function(){var q=document.getElementById("q");if(!q)return;var cs=[].slice.call(document.querySelectorAll(".cards .card"));'
             'var n=document.getElementById("qn"),e=document.getElementById("qe"),hs=[].slice.call(document.querySelectorAll("h2.cat"));'
             'q.addEventListener("input",function(){var t=q.value.toLowerCase().trim(),k=0;cs.forEach(function(c){var m=!t||c.textContent.toLowerCase().indexOf(t)>-1;'
             'c.style.display=m?"":"none";if(m)k++;});n.textContent=t?(k+" / "+cs.length):"";if(e)e.hidden=!(t&&k===0);'
             'hs.forEach(function(h){var g=h.nextElementSibling;var any=g&&[].some.call(g.children,function(c){return c.style.display!=="none";});h.style.display=any?"":"none";});});})();</script>')
# Nov 30 (owner: universal search, before any desktop redesign): one search over guides, map spots/places and vehicles,
# per language, free and client-side. The index (/js/search-<lang>.json, write_search_index) loads only when someone
# types. Accent-insensitive, partial words, one typo, Spanish/English synonyms folded; nothing is logged or counted.
VS_CSS = ('<style id="vs-css">.vs{margin:0 0 16px}.vs input{width:100%;box-sizing:border-box;min-height:48px;padding:10px 14px;'
          'border-radius:12px;border:1px solid var(--line,#3a2a55);background:var(--panel,#160d24);color:#f4eefc;font:16px var(--body,sans-serif)}'
          '.vs input:focus{outline:2px solid #00e5d2;outline-offset:1px}.vs-k{display:flex;flex-wrap:wrap;gap:6px;margin:8px 0 0}'
          '.vs-k button{min-height:36px;padding:4px 12px;border-radius:999px;border:1px solid var(--line,#3a2a55);background:none;color:#cfc3e4;'
          'font:600 13px var(--body,sans-serif);cursor:pointer}.vs-k button[aria-pressed="true"]{background:#d6006f;border-color:#d6006f;color:#fff}'
          '.vs-out{list-style:none;margin:8px 0 0;padding:0;display:grid;gap:6px}.vs-out a{display:block;padding:9px 12px;border-radius:10px;'
          'background:var(--panel-2,#1d1230);border:1px solid var(--line,#3a2a55);color:#f4eefc;text-decoration:none}.vs-out a:focus,.vs-out a:hover{border-color:#00e5d2}'
          '.vs-out b{display:block;font-weight:700}.vs-a{display:block;margin:3px 0;color:#e9def7;font-size:14px;line-height:1.45}.vs-out small{color:#b7a9cf}.vs-none{color:#b7a9cf;padding:6px 2px}'
          '.sr-only{position:absolute;width:1px;height:1px;padding:0;margin:-1px;overflow:hidden;clip:rect(0,0,0,0);white-space:nowrap;border:0}</style>')
VS_T = {"en": {"ph": "Ask or search: how much space, crab, garage, cheats...", "lbl": "Search Vice Replay",
               "all": "All", "guide": "Guides", "map": "Map", "vehicle": "Vehicles", "answer": "Answers", "upd": "updated",
               "none": "Nothing found. Try fewer words, or open the map search.", "err": "Search is unavailable right now."},
        "es": {"ph": "Pregunta o busca: cuánto pesa, cangrejo, cochera, trucos...", "lbl": "Buscar en Vice Replay",
               "all": "Todo", "guide": "Guías", "map": "Mapa", "vehicle": "Vehículos", "answer": "Respuestas", "upd": "actualizado",
               "none": "Sin resultados. Prueba con menos palabras o usa la búsqueda del mapa.", "err": "La búsqueda no está disponible ahora."}}
# own(): the word as typed beats a synonym, so "cheats" finds the Cheats guide before Safe Codes (Dec 27 review)
# Dec 28: everything between the /*find*/ marks (loading the list, matching, ranking, how an answer is cut) is also what
# Quick jump runs: studio/quickjump.py copies those lines into /js/vr-jump.js at build time, so the two can't disagree.
# They use L (language), K (kinds to keep), D and P (the loaded list) from the script around them, nothing else.
VS_JS = r"""<script>(function(){var b=document.querySelector("[data-vs]");if(!b)return;var L=b.getAttribute("data-vs"),K=(b.getAttribute("data-kinds")||"guide,spot,place,vehicle").split(","),
T=JSON.parse(b.getAttribute("data-t")),o=document.getElementById("vs-out"),kind="all",D=null,P=null,tm=0;
/*find*/
var SYN={coche:"carro",coches:"carro",auto:"carro",autos:"carro",carros:"carro",vehiculo:"carro",vehiculos:"carro",car:"carro",cars:"carro",vehicle:"carro",vehicles:"carro",
garaje:"cochera",garajes:"cochera",cocheras:"cochera",garage:"cochera",garages:"cochera",truco:"cheat",trucos:"cheat",cheats:"cheat",codes:"cheat",dinero:"money",plata:"money",
transferir:"pasar",transferencia:"pasar",transfiere:"pasar",migrar:"pasar"};
var STOP={gta:1,"6":1,vi:1,the:1,a:1,de:1,la:1,el:1,en:1,los:1,las:1,in:1,of:1,to:1,how:1,where:1,donde:1,como:1,is:1,y:1,and:1,un:1,una:1};
function n(s){return(s||"").toLowerCase().normalize("NFD").replace(/[̀-ͯ]/g,"").replace(/[^a-z0-9$]+/g," ")}
function W(s){return n(s).split(" ").filter(Boolean).map(function(w){return SYN[w]||w})}
function IW(s){var o=[];n(s).split(" ").filter(Boolean).forEach(function(w){o.push(w);if(SYN[w])o.push(SYN[w])});return o}
var KW={answer:"answer answers respuesta respuestas faq",guide:"guide guides guia guias",spot:"map mapa spot spots lugar lugares",place:"map mapa place places zona zonas",vehicle:"vehicle vehiculo"};
function e1(a,c){if(Math.abs(a.length-c.length)>1)return false;var i=0,j=0,d=0;while(i<a.length&&j<c.length){if(a[i]===c[j]){i++;j++;continue}if(++d>1)return false;
if(a.length===c.length&&a[i]===c[j+1]&&a[i+1]===c[j]){i+=2;j+=2;continue}if(a.length>c.length)i++;else if(c.length>a.length)j++;else{i++;j++}}return d+(a.length-i)+(c.length-j)<=1}
function load(){if(D)return Promise.resolve(D);if(!P)P=fetch("/js/search-"+L+".json").then(function(r){if(!r.ok)throw 0;return r.json()}).then(function(j){var G={};j.items.forEach(function(x){if(x[0]==="guide")G[x[3]]=x[2]});D=j.items.filter(function(x){return K.indexOf(x[0])>-1}).map(function(x){var c=x[1]||G[x[3].split("#")[0]]||"";return{k:x[0],c:c,t:x[2],u:x[3],a:x[0]==="answer"?x[4]:"",d:x[5]||"",tw:IW(x[2]),w:IW(c+" "+x[4]+" "+(KW[x[0]]||""))}});return D});return P}
function sc(it,q){var s=0;for(var i=0;i<q.length;i++){var t=q[i],m=0,a,w;for(a=0;a<it.tw.length;a++){w=it.tw[a];if(w===t)m=Math.max(m,5);else if(w.indexOf(t)===0)m=Math.max(m,4);else if(t.length>3&&e1(w,t))m=Math.max(m,3)}
if(m<3)for(a=0;a<it.w.length;a++){w=it.w[a];if(w===t||w.indexOf(t)===0)m=Math.max(m,2);else if(t.length>3&&e1(w,t))m=Math.max(m,1)}if(!m)return 0;s+=m}return s}
function own(it,v){var t=" "+n(it.t),s=0;n(v).split(" ").forEach(function(w){if(w&&!STOP[w]&&t.indexOf(" "+w)>=0)s+=.5});return s}
function ok(k,f){return f==="all"||(f==="map"?(k==="spot"||k==="place"):k===f)}
function ask(v){return W(v).filter(function(w){return !STOP[w]})}
function find(d,v,f){var q=ask(v),na=0;return d.map(function(it){return{it:it,s:sc(it,q)}}).filter(function(x){return x.s>0&&ok(x.it.k,f)}).sort(function(x,y){return y.s+own(y.it,v)-x.s-own(x.it,v)})
.filter(function(x){return x.it.k!=="answer"||f==="answer"||++na<=4}).slice(0,12)}
function cut(a){var c=a.lastIndexOf(" ",170);return a.length>180?a.slice(0,c>0?c:170)+"…":a}
/*/find*/
function run(){var v=b.value;if(!ask(v).length){o.innerHTML="";o.hidden=true;return}
load().then(function(d){var r=find(d,v,kind);o.hidden=false;
var qe=document.getElementById("qe");if(qe&&r.length)qe.hidden=true;if(qe&&!r.length){o.hidden=true;return}
o.textContent="";if(!r.length){none(T.none);return}r.forEach(function(x){var li=document.createElement("li"),a=document.createElement("a"),t=document.createElement("b"),m=document.createElement("small");
a.setAttribute("href",x.it.u);t.textContent=x.it.t;m.textContent=T[x.it.k==="place"||x.it.k==="spot"?"map":x.it.k]+(x.it.c?" · "+x.it.c:"")+(x.it.d?" · "+T.upd+" "+x.it.d:"");a.appendChild(t);
if(x.it.a){var s=document.createElement("span");s.className="vs-a";s.textContent=cut(x.it.a);a.appendChild(s);
a.addEventListener("click",function(){try{sessionStorage.setItem("vr-ans","1")}catch(e){}})}a.appendChild(m);li.appendChild(a);o.appendChild(li)})})
["catch"](function(){o.hidden=false;o.textContent="";none(T.err)})}
function none(msg){var li=document.createElement("li");li.className="vs-none";li.textContent=msg;o.appendChild(li)}
b.addEventListener("input",function(){clearTimeout(tm);tm=setTimeout(run,120)});b.addEventListener("focus",function(){load()["catch"](function(){})},{once:true});
[].forEach.call(document.querySelectorAll("[data-vsk]"),function(c){c.addEventListener("click",function(){kind=c.getAttribute("data-vsk");
[].forEach.call(document.querySelectorAll("[data-vsk]"),function(x){x.setAttribute("aria-pressed",x===c?"true":"false")});run()})});})();</script>"""
if MAP_V2:  # Dec 7: one shared matcher (site/assets/vr-fold.js): accents folded, one typo for 5+ letter words
    SEARCH_JS, VS_JS = _mapv2.search_js_v2(SEARCH_JS), _mapv2.vs_js_v2(VS_JS)

def vs_t(lang):
    t = VS_T[lang]
    return html.escape(json.dumps({k: t[k] for k in ("guide", "map", "vehicle", "answer", "upd", "none", "err")}, ensure_ascii=False), quote=True)

def vs_box(lang, kinds="guide,spot,place,vehicle,answer", input_id="vs", chips=True):
    """The search box + results list. On the guide hubs it reuses the existing card filter's input (id q) and adds
    map spots/places + vehicles below it (the cards already filter the guides)."""
    t = VS_T[lang]
    tj = html.escape(json.dumps({k: t[k] for k in ("guide", "map", "vehicle", "answer", "upd", "none", "err")}, ensure_ascii=False), quote=True)
    ch = ""
    if chips:
        ch = '<div class="vs-k" role="group" aria-label="' + t["lbl"] + '">' + "".join(
            f'<button type="button" data-vsk="{k}" aria-pressed="{"true" if k == "all" else "false"}">{t[k]}</button>'
            for k in ("all", "guide", "map", "answer", "vehicle")) + "</div>"
    return (f'<div class="vs" role="search"><label class="sr-only" for="{input_id}">{t["lbl"]}</label>'
            f'<input type="search" id="{input_id}" data-vs="{lang}" data-kinds="{kinds}" data-t="{tj}" placeholder="{t["ph"]}" '
            f'autocomplete="off" enterkeyhint="search">{ch}<ul id="vs-out" class="vs-out" aria-live="polite" hidden></ul></div>')

GUIDES_ES.sort(key=lambda g: g[3], reverse=True)
# Nov 30 (owner "CONTENT DISTRIBUTION AND GROWTH PHASE" #5: Spanish guides hub + breadcrumbs): /es/guias/ is the full
# Spanish hub (all guides by topic, pairs with /guides/); /es/ is the Spanish home: search, map, tracker and the guides
# Spanish searchers ask for most (es-demand-and-guides.md), linking to the hub. No duplicate full listing on both.
page("es/guias/", "Todas las guías de GTA 6 en español · Vice Replay", "Todas las guías de GTA 6 en español por tema: mapa y lugares, consejos, trucos, dinero, carros, ropa, consolas y noticias. Con fuentes y sin spoilers.",
     art_banner('Todas las guías de GTA&nbsp;6 <span>en español</span>', 'skyline-tools', 'Ilustración: avenida costera de neón al atardecer con rascacielos, palmeras y un auto deportivo', 'es') + '<p class="lede">Guías rápidas y con fuentes. Sin spoilers. <a href="' + YT_ES + '?sub_confirmation=1">Suscríbete a Vice Replay en Español</a>: Shorts de GTA 6 en español cada día. <a href="/es/progreso/">✅ Tu progreso del mapa</a>: encontrados, guardados y copia de seguridad. <a href="/es/respuestas/">Respuestas rápidas</a>: lo que mostraron nuestros Shorts, por escrito y con fuentes. ' + _help.hub_line("es") + '</p><div class="search"><input type="search" id="q" data-vs="es" data-kinds="spot,place,vehicle,answer" data-t="' + vs_t("es") + '" placeholder="Busca guías, lugares del mapa y vehículos: cangrejo, cochera, trucos..." aria-label="Buscar guías, lugares del mapa y vehículos" autocomplete="off"><span id="qn"></span></div><ul id="vs-out" class="vs-out" aria-live="polite" hidden></ul>'
     + '<p id="qe" class="meta" hidden>No hay resultados. ¿Buscas un lugar? <a href="/es/guias/mapa-gta-6/">Busca en el mapa de GTA 6</a>.</p>' + (_mapv2.category_links(_map_v2_categories(), "es") if MAP_V2 else "") + grouped_cards(GUIDES_ES, "es/guias", "es") + SEARCH_JS + VS_CSS + VS_JS, lang="es")
ES_POPULAR = ["donde-se-puede-jugar-gta-6", "trucos-gta-6", "tiendas-de-ropa-gta-6", "como-ganar-dinero-gta-6", "carros-robados-gta-6",
              "comprar-casas-gta-6", "mapa-gta-6", "tienda-de-zapatos-gta-6",   # order = Spanish demand ranking, Nov 30
              "ps5-pro-gta-6-vale-la-pena", "gta-6-notas-del-parche", "regalos-gta-6"]  # Dec 8 search audit: high-value pages /es/ did not link
ALT.update({"": "es/", "es/": ""})  # Dec 8 search audit: / and /es/ had no hreflang pair ("" = the hand-written English home)
_es_by = {g[0]: g for g in GUIDES_ES}
_es_pop = "".join(f'<a class="card pic" href="/es/guias/{s}/"><img src="/og/t/{s}.webp" width="480" height="252" alt="{html.escape(_es_by[s][1])}" '
                  f'loading="lazy"><span><b>{html.escape(_es_by[s][1])}</b><small>{html.escape(_es_by[s][2])}</small></span></a>' for s in ES_POPULAR
                  if s in _es_by and s not in UNPROMOTED)  # Dec 23 (CAL-3): "Navidad 2026" leaves after Jan 3
page("es/", "Vice Replay en español: mapa y guías de GTA 6", "GTA 6 en español: el mapa de Leonida con los lugares marcados, tu progreso, trucos, ropa, dinero, carros y en qué consolas se juega. Con fuentes y sin spoilers.",
     art_banner('GTA&nbsp;6 <span>en español</span>', 'skyline-tools', 'Ilustración: avenida costera de neón al atardecer con rascacielos, palmeras y un auto deportivo', 'es')
     + '<p class="lede">Respuestas rápidas y con fuentes para jugar GTA 6. Sin spoilers. <a href="' + YT_ES + '?sub_confirmation=1">Suscríbete a Vice Replay en Español</a>: Shorts de GTA 6 en español cada día.</p>'
     + vs_box("es")
     + '<div class="box"><h3>Empieza aquí</h3><ul class="list" style="margin:0"><li><a href="/es/guias/mapa-gta-6/">Mapa de GTA 6</a>: los lugares marcados en el mapa oficial de Rockstar, con filtros y búsqueda.</li>'
       '<li><a href="/es/progreso/">Tu progreso</a>: marca lo que ya encontraste; se guarda en tu navegador, sin cuenta, con copia de seguridad.</li>'
       '<li><a href="/es/guias/mapa-gta-6/?layer=shops">Tiendas en el mapa</a>: ropa, zapatos, máscaras, tatuajes y salón.</li>'
       + ('<li><a href="/es/guias/trucos-gta-6/">Trucos de GTA 6</a>: toca un código para verlo en toda la pantalla y leerlo desde el sillón.</li>' if _cheats.enabled() else "") +
       '<li><a href="/es/respuestas/">Respuestas rápidas</a>: dónde está, cómo se hace y qué consola, con fuentes.</li></ul></div>'
     + f'<h2 class="cat">Lo más buscado</h2><div class="cards">{_es_pop}</div>'
     + f'<p><a href="/es/guias/">Ver todas las guías en español ({len(GUIDES_ES)}) →</a></p>' + VS_CSS + VS_JS, lang="es")

# Spanish gear page (Nov 22, 2026): the Amazon link for Vice Replay en Español (channel links, descriptions, comments)
ALT.update({"es/equipo/": "gear/"})
# Dec 1 (gear-content-draft.md, monetization research): what's worth buying / not needed + compatibility FAQ, facts only,
# each from the console/product maker; no prices; Razer stays in the gated advisor only (never hand-pasted here)
_ES_FAQ = [("¿Qué necesito para jugar GTA 6 y cuánto espacio?", "Una PS5 (cualquier modelo, también la PS5 Pro) o una Xbox Series X|S. No se puede jugar en PS4 (PlayStation); en Xbox One solo se puede jugar en la nube con Xbox Cloud Gaming si compraste el juego (Xbox Wire). Todavía no hay versión para PC. PlayStation pide liberar al menos 212 GB en una PS5; en Xbox Series X|S, los datos de la tienda de Xbox indican unos 210 GB (ambos revisados el 6 de diciembre de 2026). Revisa el tamaño que muestra la tienda de tu consola antes de comprar espacio."),
           ("¿Puedo jugar GTA 6 desde un disco USB externo?", "No. En PS5, el almacenamiento USB puede guardar juegos de PS5, pero hay que copiarlos de vuelta para jugar; en Xbox Series X|S, los juegos de Series X|S solo se juegan desde el SSD interno o una tarjeta de expansión (PlayStation, Xbox Wire)."),
           ("¿Qué SSD M.2 sirve para PS5 o PS5 Pro?", "Las reglas de Sony: M.2 NVMe PCIe Gen4 x4, de 250 GB a 8 TB, tamaños 2230 a 22110, 5,500 MB/s o más recomendado, y disipador o lámina térmica de máximo 25 mm de ancho y 11.25 mm de grosor. La PS5 Pro (CFI-7000) sigue los mismos pasos que la PS5 Slim. Sony dice que no puede garantizar que funcione cada unidad que cumpla las especificaciones."),
           ("¿Hay un control oficial de GTA 6? ¿Lo necesito, o un DualSense Edge?", "Sony vende el DualSense Grand Theft Auto VI Limited Edition (negro o blanco) en playstation.com. No hace falta, ni el Edge, para las funciones del control en GTA 6: la página de GTA VI de Sony indica vibración y efectos de gatillo con el DualSense normal."),
           ("¿Qué audífonos funcionan con GTA 6 en PS5 o Xbox?", "Unos hechos para tu consola: los PlayStation PULSE inalámbricos son para PS5, PC y Mac (Sony); los Xbox Wireless Headset para Xbox Series X|S, Xbox One y PC con Windows (Xbox). Cualquier audífono con cable de 3.5 mm funciona conectado al control."),
           ("¿Necesito una PS5 Pro o una TV de 120 Hz para GTA 6?", "No. GTA 6 apunta a 30 FPS en todas las consolas, también en la PS5 Pro (Rockstar, según TechRadar y TweakTown). Sony la lista como PS5 Pro Enhanced: imagen más nítida, no más cuadros por segundo.")]
ES_WORTH_FAQ = ('<div class="box" id="vale-la-pena"><h3>Qué vale la pena para GTA 6 (y qué no)</h3>'
    '<p class="sources" style="margin:0 0 8px">No hemos probado estos productos: los datos vienen de los fabricantes de la consola y del producto.</p>'
    '<p><b>Vale la pena si te resuelve un problema:</b></p><ul class="list">'
    '<li><b>Espacio, si tu consola está llena.</b> En PS5 o PS5 Pro, el espacio extra que sirve para jugar es un SSD M.2 NVMe (PCIe Gen4) con disipador, de 250 GB a 8 TB (PlayStation). En Xbox Series X|S solo una tarjeta de expansión juega juegos de Series X|S (Xbox Wire).</li>'
    '<li><b>Audífonos, si juegas de noche o compartes el cuarto.</b> En PS5, GTA 6 es compatible con el audio 3D Tempest (página de GTA VI de Sony). Elige unos hechos para tu consola.</li>'
    '<li><b>Un segundo control, si juegan dos o uno siempre se está cargando.</b> El control de Xbox usa pilas AA (Xbox); el DualSense se carga por USB-C mientras juegas (Sony).</li></ul>'
    '<p><b>No hace falta para GTA 6:</b></p><ul class="list">'
    '<li><b>Una PS5 Pro si ya tienes PS5:</b> GTA 6 apunta a 30 FPS en todas las consolas (Rockstar, según TechRadar y TweakTown). <a href="/es/guias/ps5-pro-gta-6-vale-la-pena/">PS5 Pro para GTA 6</a>.</li>'
    '<li><b>Una TV de 120 Hz solo para GTA 6:</b> el objetivo en consola es 30 FPS.</li>'
    '<li><b>Un DualSense Edge o un control "de GTA 6" para tener los efectos del control:</b> el DualSense normal ya los tiene (Sony).</li>'
    '<li><b>Un disco USB como solución:</b> guarda el juego, pero no lo juega.</li>'
    '<li><b>Lector de discos:</b> GTA 6 en caja trae un código de descarga, sin disco (Rockstar).</li></ul></div>'
    '<div class="box" id="preguntas-equipo"><h3>Equipo para GTA 6: preguntas de compatibilidad</h3>'
    + "".join(f"<p><b>{html.escape(q)}</b><br>{html.escape(a)}</p>" for q, a in _ES_FAQ)
    + '<p class="sources">Fuentes: páginas de soporte de PlayStation (SSD M.2 y almacenamiento USB) y página de Grand Theft Auto VI de PlayStation (leídas el 1 de diciembre de 2026); Xbox Wire; páginas de xbox.com del control y los audífonos; página de Samsung del 990 PRO con disipador; cuadros por segundo: Rockstar, según TechRadar y TweakTown.</p></div>')
ES_GEAR_ITEMS = [("Más espacio para PS5, 1 TB: Samsung 990 PRO con disipador (compatible con PS5 según Samsung)", "https://www.amazon.com/dp/B0BHJGV9WR"),
           ("Tarjeta de expansión para Xbox Series X|S: SanDisk Optimus GX C50 de 2 TB (licencia oficial)", "https://www.amazon.com/dp/B0H8YDQQKW"),
           ("Control DualSense de PS5 (Midnight Black)", "https://www.amazon.com/dp/B0FY6Y9WZT"),
           ("Control de Xbox: Xbox Wireless Controller + cable USB-C", "https://www.amazon.com/dp/B0F1J1JTKP"),
           ("Audífonos para PS5: PlayStation PULSE inalámbricos", "https://www.amazon.com/dp/B0HNMCHPBB"),
           ("Audífonos para Xbox: Xbox Wireless Headset", "https://www.amazon.com/dp/B0DH689JGY"),
           ("GTA 6 para PS5", GAME[0][1]), ("GTA 6 para Xbox Series X|S", GAME[1][1]),
           # Dec 1: capture-card search removed (no model verified on a maker page; mostly unbranded results)
           ("Prueba de Amazon Prime: mira las condiciones de hoy en Amazon", "https://www.amazon.com/tryprimefree")]
_es_items = "".join(f'<a class="item" href="{amz(q)}" target="_blank" rel="sponsored noopener">{html.escape(label)}<span aria-hidden="true">→</span></a>' for label, q in ES_GEAR_ITEMS)
page("es/equipo/", "Equipo para GTA 6 (Amazon) · Vice Replay", "Equipo para GTA 6: espacio para PS5 y Xbox, control, audífonos y el juego. Enlaces de Amazon.",
     banner('Equipo para <span>GTA&nbsp;6</span>', 'deals-gear')
     + '<p class="lede">Lo que más nos preguntan: espacio para instalar GTA 6, control, audífonos y el juego. Los botones llevan a productos exactos en Amazon.com. El vendedor y el precio pueden cambiar: Amazon muestra los de hoy.</p>'
     + f'<div class="box"><h3>Equipo para GTA 6 (enlaces de afiliado)</h3><div class="btns">{_es_items}</div>'
     + '<p class="sources" style="margin:10px 0 0">Enlaces de afiliado: como afiliado de Amazon, gano una comisión por las compras que cumplen los requisitos (As an Amazon Associate I earn from qualifying purchases), sin costo extra para ti. '
       'No hemos probado estos productos: revisa reseñas y compatibilidad antes de comprar. Los enlaces llevan a Amazon.com (Estados Unidos); '
       'desde México u otros países revisa el envío y el precio final.</p></div>'
     + '<p>¿Sin espacio para GTA 6? Antes de comprar, prueba lo gratis: <a href="/es/guias/espacio-gta-6/">nuestra guía de espacio</a>.</p>'
     + ES_WORTH_FAQ, lang="es")

# guides index
GUIDES.sort(key=lambda g: (g[0] != "gta-6-launch-live", g[3]), reverse=False)
GUIDES[1:] = sorted(GUIDES[1:], key=lambda g: g[3], reverse=True)
card("default", "GTA'S WILDEST MOMENTS.", "ON REPLAY.", None, bg="coastal-map-dusk", note="Illustration")  # Nov 30: owner's illustration (owner-ai-art-2026-11-30)
card("default-es", "GTA 6 EN ESPAÑOL.", "MAPA Y GUÍAS.", None, bg="coastal-map-dusk", note="Ilustración")  # Nov 30: Spanish pages get Spanish text


cards = "".join(f'<a class="card pic" href="/guides/{s}/"><img src="/og/t/{s}.webp" width="480" height="252" alt="{html.escape(t)}" loading="lazy"><span><b>{html.escape(t)}</b><small>{html.escape(d)}</small></span></a>' for s, t, d, _ in GUIDES)
page("guides/", "GTA 6 Guides · Vice Replay", "GTA 6 guides from Vice Replay: the interactive Leonida map, tips and systems, money, settings and storage, and the latest news. No spoilers.",
     art_banner('GTA&nbsp;6 <span>guides</span>', 'boulevard-panorama', 'Illustration: a rain-soaked neon boulevard at sunset with palm trees, a skyline and a sports car', 'en') + f'<p class="lede">Quick, sourced GTA 6 guides that go with our videos. No story spoilers. <a href="/answers/">Quick answers</a>: what our Shorts showed, written out with sources. {_help.hub_line("en")} <a href="/es/">En español</a></p><div class="search"><input type="search" id="q" data-vs="en" data-kinds="spot,place,vehicle,answer" data-t="{vs_t('en')}" placeholder="Search guides, map spots and vehicles: crab, garage, cheats..." aria-label="Search guides, map spots and vehicles" autocomplete="off"><span id="qn"></span></div><ul id="vs-out" class="vs-out" aria-live="polite" hidden></ul><p id="qe" class="meta" hidden>Nothing here. Looking for a place? <a href="/guides/gta-6-map-leonida-places/">Search the GTA 6 map</a>.</p>{_mapv2.category_links(_map_v2_categories(), "en") if MAP_V2 else ""}{grouped_cards(GUIDES, "guides", "en")}' + SEARCH_JS + VS_CSS + VS_JS)

# links page
latest = GUIDES[0]
_PINS = json.load(open(os.path.join(STUDIO, "site", "map-pins.json")))["pins"]
SPOTS_N = sum(1 for p in _PINS if p.get("cat") != "places")     # trackable spots; "places" = map labels (not tracked)
PLACES_N = len(_PINS) - SPOTS_N
# Nov 30 (owner: "Generate public location counts directly from the existing structured database. Preserve
# distinctions between verified, cross-checked, provisional and other evidence classifications"): 52 pins = SPOTS_N
# spots to find + PLACES_N official place names; every public number comes from site/map-pins.json via pin_class().
PIN_CLASS_N = {k: sum(1 for p in _PINS if pin_class(p) == k) for k in ("first", "official", "reported", "unconfirmed")}

def spots_line(lang="en"):
    """'40 spots listed by 2+ guides' (+ tested / unconfirmed parts only when they exist). Never says 'verified'."""
    n = PIN_CLASS_N
    if lang == "es":
        parts = [f"{n['reported']} lugares que aparecen en 2+ guías"]
        if n["first"]:
            parts.append(f"{n['first']} probados por nosotros")
        if n["unconfirmed"]:
            parts.append(f"{n['unconfirmed']} sin confirmar")
        return ", ".join(parts)
    parts = [f"{n['reported']} spots listed by 2+ guides"]
    if n["first"]:
        parts.append(f"{n['first']} tested by us")
    if n["unconfirmed"]:
        parts.append(f"{n['unconfirmed']} unconfirmed")
    return ", ".join(parts)
page("links/", "Vice Replay Links", "Every Vice Replay link: the free GTA 6 map and progress tracker, guides in English and Spanish, gear, YouTube, TikTok and Instagram.", f"""<h1>Vice Replay <span>links</span></h1>
<p class="lede">The free GTA 6 map and progress tracker, plus quick guides. No account, no spoilers. <a href="/es/" hreflang="es" lang="es">En español</a></p>
<div class="btns">
<a class="item" href="/progress/">✅ Free GTA 6 progress tracker<small>Mark spots you found, hide later-chapter spoilers, track your vehicles. No account.</small><span aria-hidden="true">→</span></a>
<a class="item" href="/es/progreso/" hreflang="es" lang="es">✅ Controla tu progreso en GTA 6 (español)<small>Gratis y sin registrarte</small><span aria-hidden="true">→</span></a>
<a class="item" href="/guides/gta-6-map-leonida-places/">🗺️ Interactive GTA 6 map<small>{spots_line()}, plus {PLACES_N} official place names</small><span aria-hidden="true">→</span></a>
<a class="item" href="/es/guias/mapa-gta-6/" hreflang="es" lang="es">🗺️ Mapa interactivo de GTA 6 (español)<small>{spots_line('es')}, sin spoilers</small><span aria-hidden="true">→</span></a>
</div>
<h2>Latest</h2>
<div class="cards">{"".join(f'<a class="card pic" href="/guides/{s_}/"><img src="/og/t/{s_}.webp" width="480" height="252" alt="{html.escape(t_)}" loading="lazy"><span><b>{html.escape(t_)}</b><small>{html.escape(d_)}</small></span></a>' for s_, t_, d_, _x in GUIDES[:4])}</div>
<div class="btns" style="margin-top:12px"><a class="item" href="{YT}?sub_confirmation=1" target="_blank" rel="noopener">▶️ Watch on YouTube<small>Daily GTA 6 Shorts and news</small><span aria-hidden="true">→</span></a></div>
<div class="btns" style="margin-top:12px">
{'<a class="item" href="/guides/gta-6-gift-guide/">🎁 GTA 6 gift guide<small>What to get a GTA 6 fan (PS5 and Xbox)</small><span aria-hidden="true">→</span></a>' if SEASON_ON else ''}
<a class="item" href="/guides/gta-6-ps5-pro-worth-it/">🎯 Is PS5 Pro worth it for GTA 6?<small>30 FPS everywhere: what the Pro actually changes</small><span aria-hidden="true">→</span></a>
</div>
{deals_html()}
<div class="btns">
<a class="item" href="/guides/gta-6-deals/">🏷️ GTA 6 deals and discount codes<small>What's real this week, and the "free code" scams</small><span aria-hidden="true">→</span></a>
<a class="item" href="/guides/gta-6-storage/">💾 GTA 6 says "not enough space"?<small>Free fixes + the PS5 SSD that fits (212 GB)</small><span aria-hidden="true">→</span></a>
<a class="item" href="/guides/gta-6-best-ssd/">🛒 Best SSD for GTA 6 (PS5)<small>What to buy, what to skip, how to install</small><span aria-hidden="true">→</span></a>
<a class="item" href="/gear/">🎮 GTA 6 gear picks<small>Controllers, headsets, storage (affiliate)</small><span aria-hidden="true">→</span></a>
<a class="item" href="{YT}?sub_confirmation=1" target="_blank" rel="noopener">YouTube<small>Daily GTA 6 news and Shorts</small><span aria-hidden="true">→</span></a>
<a class="item" href="https://www.tiktok.com/@vicereplay00" target="_blank" rel="noopener">TikTok<small>@vicereplay00</small><span aria-hidden="true">→</span></a>
<a class="item" href="https://www.instagram.com/vice.replaytv/" target="_blank" rel="noopener">Instagram<small>@vice.replaytv</small><span aria-hidden="true">→</span></a>
<a class="item" href="/guides/gta-6-cheats/">GTA 6 cheat codes<small>{_cheats.LINKS_NOTE[_cheats.enabled()]}</small><span aria-hidden="true">→</span></a>
<a class="item" href="/guides/">GTA 6 guides<small>Unlock times, storage, the map</small><span aria-hidden="true">→</span></a>
{_help.link_item("en")}
{_help.link_item("es")}
<a class="item" href="/contact/">Contact us<small>contact@vicereplay.com</small><span aria-hidden="true">→</span></a>
</div>""")

# Dec 23 (owner: "APPROVE ANY CHANGE THAT WILL HELP THE CHANNEL"; licensing-hold in config/decisions.json): no sponsored
# placements are offered while the Take-Two licensing request is unanswered, and campaign clips are no longer posted on
# Vice Replay (they go to another channel). The page describes what the channel is now: map spots and how-to answers on
# the English and Spanish channels, Instagram and TikTok. Spanish pair /es/contacto/.
ALT["contact/"] = "es/contacto/"; ALT["es/contacto/"] = "contact/"
page("contact/", "Contact Vice Replay", "Press, corrections, map tips and business questions for Vice Replay: GTA 6 map spots and how-to answers on YouTube (English and Spanish), Instagram and TikTok.", f"""<h1>Contact <span>Vice Replay</span></h1>
<p class="lede">Vice Replay answers GTA 6 questions: where things are on the map and how to do things in the game, in short videos on our English and Spanish YouTube channels, on Instagram and on TikTok, plus a free map, progress tracker and guides on this site. <a href="/es/contacto/" hreflang="es" lang="es">En español</a></p>
<div class="box"><h3>Get in touch</h3><div class="btns"><a class="item" href="mailto:contact@vicereplay.com?subject=Vice%20Replay%20enquiry">contact@vicereplay.com<small>Press, corrections, map tips, business</small><span aria-hidden="true">→</span></a></div></div>
<h2>Write to us about</h2>
<ul class="list"><li><b>Corrections and map tips:</b> a wrong spot, a missing place or an out-of-date fact. We check every report in 2+ sources before we change a page.</li><li><b>Press</b> questions about the channel or this site.</li><li><b>Business</b> questions: please read the note below first.</li></ul>
<h2>Paused for now</h2>
<ul class="list"><li><b>Sponsored placements are paused</b> until our licensing request is answered: no paid or sponsored segments in our videos, Shorts or on this site for now.</li><li><b>We no longer post campaign clips on Vice Replay.</b> We don't take new clipping campaigns on this channel.</li></ul>
<h2>What we don't do</h2>
<ul class="list"><li>Fake reviews or claims that we used a product we haven't.</li><li>Gambling, account selling, "money generators" or anything that breaks Rockstar's or YouTube's rules.</li><li>Hidden ads: affiliate links are labeled on every page that has them.</li></ul>
<p>Tell us who you are, what you have in mind and your timing. We usually reply within 2 days.</p>
<h2>Find us</h2>
<div class="btns"><a class="item" href="{YT}" target="_blank" rel="noopener">YouTube<small>English</small><span aria-hidden="true">→</span></a><a class="item" href="{YT_ES}" target="_blank" rel="noopener">YouTube en español<span aria-hidden="true">→</span></a><a class="item" href="https://www.instagram.com/vice.replaytv/" target="_blank" rel="noopener">Instagram<small>@vice.replaytv</small><span aria-hidden="true">→</span></a><a class="item" href="https://www.tiktok.com/@vicereplay00" target="_blank" rel="noopener">TikTok<small>@vicereplay00</small><span aria-hidden="true">→</span></a></div>""")
page("es/contacto/", "Contacto: Vice Replay", "Prensa, correcciones, datos del mapa y consultas de negocios para Vice Replay: lugares del mapa de GTA 6 y respuestas de cómo hacer cosas, en YouTube (español e inglés), Instagram y TikTok.", f"""<h1>Contacto <span>Vice Replay</span></h1>
<p class="lede">Vice Replay responde preguntas de GTA 6: dónde está cada cosa en el mapa y cómo hacer cosas en el juego, en videos cortos en nuestros canales de YouTube en español y en inglés, en Instagram y en TikTok, además del mapa, tu progreso y guías gratis en este sitio. <a href="/contact/" hreflang="en" lang="en">In English</a></p>
<div class="box"><h3>Escríbenos</h3><div class="btns"><a class="item" href="mailto:contact@vicereplay.com?subject=Consulta%20Vice%20Replay">contact@vicereplay.com<small>Prensa, correcciones, datos del mapa, negocios</small><span aria-hidden="true">→</span></a></div></div>
<h2>Escríbenos sobre</h2>
<ul class="list"><li><b>Correcciones y datos del mapa:</b> un lugar equivocado, uno que falta o un dato desactualizado. Revisamos cada aviso en 2+ fuentes antes de cambiar una página.</li><li><b>Prensa:</b> preguntas sobre el canal o este sitio.</li><li><b>Negocios:</b> lee primero la nota de abajo.</li></ul>
<h2>En pausa por ahora</h2>
<ul class="list"><li><b>Los espacios patrocinados están en pausa</b> hasta que respondan nuestra solicitud de licencia: por ahora no hay segmentos pagados ni patrocinados en nuestros videos, Shorts ni en este sitio.</li><li><b>Ya no publicamos clips de campañas en Vice Replay.</b> Este canal no acepta campañas de clips nuevas.</li></ul>
<h2>Lo que no hacemos</h2>
<ul class="list"><li>Reseñas falsas o decir que usamos un producto que no usamos.</li><li>Apuestas, venta de cuentas, "generadores de dinero" o cualquier cosa que rompa las reglas de Rockstar o de YouTube.</li><li>Publicidad oculta: los enlaces de afiliado se indican en cada página que los tiene.</li></ul>
<p>Cuéntanos quién eres, qué tienes en mente y para cuándo. Solemos responder en 2 días.</p>
<h2>Encuéntranos</h2>
<div class="btns"><a class="item" href="{YT_ES}" target="_blank" rel="noopener">YouTube en español<span aria-hidden="true">→</span></a><a class="item" href="{YT}" target="_blank" rel="noopener">YouTube<small>en inglés</small><span aria-hidden="true">→</span></a><a class="item" href="https://www.instagram.com/vice.replaytv/" target="_blank" rel="noopener">Instagram<small>@vice.replaytv</small><span aria-hidden="true">→</span></a><a class="item" href="https://www.tiktok.com/@vicereplay00" target="_blank" rel="noopener">TikTok<small>@vicereplay00</small><span aria-hidden="true">→</span></a></div>""", lang="es")

# Privacy policy + terms (Nov 22, 2026): Google needs both links on its Branding page before the YouTube upload app
# ("Creator HQ", shared by Vice Replay, What If Arena and ClipCircuit) can be published, and YouTube API Services require the privacy wording below.
from studio import passport as _passport  # Dec 28: Leonida Passport (docs/PASSPORT-DESIGN.md); its privacy line goes with its switch
ALT["privacy/"] = "es/privacidad/"; ALT["es/privacidad/"] = "privacy/"   # Nov 30: Spanish privacy page
page("privacy/", "Privacy Policy · Vice Replay", "How vicereplay.com and the Creator HQ YouTube tool (Vice Replay, What If Arena, ClipCircuit) handle data.", f"""<h1>Privacy <span>policy</span></h1>
<p class="lede">Last updated December 28, 2026. Vice Replay is a fan channel and website about GTA 6. We collect as little as possible. <a href="/es/privacidad/" hreflang="es" lang="es">En español</a></p>
<h2>This website</h2>
<ul class="list"><li><b>No accounts, no sign-ups.</b> We don't ask for your name, email or anything else to read the site.</li>
<li><b>Hosting:</b> the site is hosted on GitHub Pages. As with any website, your browser's requests include your IP address and browser type; GitHub's privacy statement says it logs visitors' IP addresses for security. We have no access to those logs.</li>
<li><b>Analytics:</b> we use Cloudflare Web Analytics, which counts page views without cookies, without storing anything on your device and without tracking you across sites. It reports to us only totals (pages, referring sites, countries, device types, page speed). Cloudflare receives your IP address with the request and says it does not store it for Web Analytics. We never see IP addresses or any ID.</li>
<li><b>Feature counts (map, progress tracker, searches, gift and cheat finders, affiliate links, app):</b> to learn which tools are useful, the site counts <i>that</i> you used a feature: a spot marked or unmarked, a filter or search, a vehicle marked, a progress reset, a guide opened from the map, the next spot opened from a guide, a backup exported or imported, a route shown, the answers search, the gift finder or the cheat finder used, the challenge list used (never which challenge), an answer opened from the site search, the site installed as an app or opened from the home screen (these three at most once per visit; never what you searched for), the night clock started (never the time you set or the secret you looked at), and, on pages with affiliate links, <i>that</i> an Amazon or Razer link was clicked (once per page view per store; never which product, and the count does not change the link). Each kind is counted at most once per page view, by loading a blank counted page. Nothing about you or your progress is included: not which spot, not your totals, not whether you're new, no ID. The request for that blank page does show which of our pages it came from. For the three once-per-visit counts your browser keeps a short note until you close the tab; it is never sent. Your progress itself stays in your browser and is never sent to us.</li>
{_passport.privacy('en')}<li><b>Site search</b> runs in your browser: what you type is never sent to us, stored or counted.</li>
<li><b>Offline copies:</b> so the site works as an app and opens without a connection, your browser keeps copies of pages you visited (at most 40) and of the site's own files, in its own storage on your device. They are never sent to us. Clearing this site's data in your browser settings removes them. If you tap Later on the notice about a new version, a short note keeps it quiet until you close the tab.</li>
<li><b>Cheat finder:</b> the cheats you save and your best practice times are saved only in this browser, on your device. They are never sent to us, and neither is which cheat you looked at. Clearing this site's data in your browser settings removes them.</li>
<li><b>Challenge list:</b> the challenges you tick are saved only in this browser, on your device, and never sent to us. Clearing this site's data in your browser settings removes them.</li>
<li><b>Choices on the gear page:</b> the console you pick there is saved only in this browser.</li>
<li><b>Night clock:</b> the time you set, the secrets you mark as found and the steps you tick on the night guides are saved only in this browser and never sent to us.</li>
<li><b>Affiliate links:</b> some links are Amazon affiliate links (tag vicereplay-20). If you click one, Amazon may use cookies under
<a href="https://www.amazon.com/gp/help/customer/display.html?nodeId=GX7NJQ4ZB8MHFRNJ">Amazon's privacy notice</a>, and we may earn a commission. Razer links, when shown, open through the Impact affiliate network before Razer's store; Impact and Razer may use cookies under their own privacy policies, and we may earn a commission.</li>
<li><b>Embedded YouTube videos</b> are served by YouTube under Google's privacy policy.</li></ul>
<h2 id="dont-count">Don't count my visits</h2>
<p>You can switch off all counting (page counts and feature counts) for this browser. It's saved only in this browser: do it once on each phone or browser you use. / <span lang="es">Puedes desactivar todo conteo en este navegador.</span></p>
<p><button type="button" id="vr-nocount" style="min-height:44px;padding:8px 16px;border-radius:10px;font:600 16px var(--body)">Don't count my visits on this browser</button> <span id="vr-nocount-state" role="status"></span></p>
<script>(function(){{var b=document.getElementById("vr-nocount"),st=document.getElementById("vr-nocount-state");
function show(){{var off=false;try{{off=!!localStorage.getItem("vr-no-count")}}catch(e){{}}
b.textContent=off?"Count my visits again":"Don't count my visits on this browser";st.textContent=off?"Counting is off on this browser.":"Counting is on (cookieless).";}}
b.addEventListener("click",function(){{try{{if(localStorage.getItem("vr-no-count"))localStorage.removeItem("vr-no-count");else localStorage.setItem("vr-no-count","1")}}catch(e){{st.textContent="This browser blocks site storage, so the switch can't be saved."}}show()}});show();}})();</script>
<h2 id="creator-hq">Creator HQ (our YouTube tool)</h2>
<p>Creator HQ is a private tool that uploads and manages videos on <b>the owner's own</b> YouTube channels (Vice Replay, Vice Replay en Español, What If Arena and ClipCircuit) through the <b>YouTube API Services</b>.
It is used only by the channel owner. When the owner signs in with Google, the tool receives access to those channels to upload and schedule videos, add them to playlists, post and reply to comments on the owner's own videos, and read those channels' statistics.</p>
<ul class="list"><li>To plan videos, the tool also reads <b>public</b> YouTube information about popular gaming videos (titles, channel names, view counts) through the YouTube API Services. It is used only inside the tool, never published or shared, and deleted or refreshed within 30 days.</li>
<li>We do not sell or share any YouTube data, and we do not collect personal data from other YouTube users.</li>
<li>The access key is stored privately in our own production environment and used only for our channels.</li>
<li>By using features built on YouTube, you are also subject to the <a href="https://www.youtube.com/t/terms">YouTube Terms of Service</a> and the <a href="https://policies.google.com/privacy">Google Privacy Policy</a>.</li>
<li>Access can be revoked at any time on the <a href="https://security.google.com/settings/security/permissions">Google security settings page</a>. To have data deleted, write to the contact address below; we answer within 30 days.</li></ul>
<h2>Children</h2><p>This site and our channels are not directed to children under 13.</p>
<h2>Contact</h2><p>Questions about privacy: <a href="mailto:contact@vicereplay.com">contact@vicereplay.com</a>.</p>""")

page("es/privacidad/", "Privacidad · Vice Replay", "Qué datos usa vicereplay.com: sin cuentas, conteo sin cookies, tu progreso se queda en tu navegador.", f"""<h1>Política de <span>privacidad</span></h1>
<p class="lede">Actualizado el 28 de diciembre de 2026. Vice Replay es un canal y sitio de fans sobre GTA 6. Recopilamos lo mínimo posible. <a href="/privacy/" hreflang="en" lang="en">English</a></p>
<h2>Este sitio</h2>
<ul class="list"><li><b>Sin cuentas ni registros.</b> No pedimos tu nombre, correo ni nada más para leer el sitio.</li>
<li><b>Alojamiento:</b> el sitio está en GitHub Pages. Como en cualquier sitio web, las solicitudes de tu navegador incluyen tu dirección IP y el tipo de navegador; la declaración de privacidad de GitHub dice que registra las IP de los visitantes por seguridad. Nosotros no tenemos acceso a esos registros.</li>
<li><b>Estadísticas:</b> usamos Cloudflare Web Analytics, que cuenta visitas sin cookies, sin guardar nada en tu dispositivo y sin seguirte entre sitios. Solo nos muestra totales (páginas, sitios de origen, países, tipo de dispositivo, velocidad). Cloudflare recibe tu IP con la solicitud y dice que no la guarda para Web Analytics. Nunca vemos direcciones IP ni identificadores.</li>
<li><b>Conteo de funciones (mapa, progreso, búsquedas, buscadores de regalos y de trucos, enlaces de afiliado, app):</b> para saber qué herramientas sirven, el sitio cuenta <i>que</i> usaste una función: marcar o desmarcar un lugar, un filtro o búsqueda, marcar un vehículo, reiniciar el progreso, abrir una guía desde el mapa, abrir el siguiente lugar desde una guía, exportar o importar una copia, ver una ruta, usar la búsqueda de respuestas, el buscador de regalos o el de trucos, usar la lista de desafíos (nunca cuál), abrir una respuesta desde la búsqueda del sitio, instalar el sitio como app o abrirlo desde la pantalla de inicio (estos tres como máximo una vez por visita; nunca lo que buscaste), iniciar el reloj nocturno (nunca la hora que pusiste ni el secreto que miraste) y, en páginas con enlaces de afiliado, <i>que</i> se hizo clic en un enlace de Amazon o Razer (una vez por página vista y tienda; nunca qué producto, y el conteo no cambia el enlace). Cada tipo se cuenta como máximo una vez por página vista, cargando una página en blanco. No incluye nada sobre ti ni sobre tu progreso: ni qué lugar, ni tus totales, ni si eres nuevo, ni ningún identificador. La solicitud de esa página en blanco sí muestra desde qué página nuestra vino. Para los tres conteos de una vez por visita, tu navegador guarda una nota corta hasta que cierras la pestaña; nunca se envía. Tu progreso se queda en tu navegador y nunca se nos envía.</li>
{_passport.privacy('es')}<li><b>La búsqueda del sitio</b> funciona en tu navegador: lo que escribes nunca se nos envía, ni se guarda ni se cuenta.</li>
<li><b>Copias sin conexión:</b> para que el sitio funcione como app y abra sin conexión, tu navegador guarda copias de las páginas que visitaste (como máximo 40) y de los archivos del sitio, en su propio almacenamiento en tu dispositivo. Nunca se nos envían. Al borrar los datos de este sitio en la configuración del navegador se eliminan. Si tocas Después en el aviso de versión nueva, una nota corta evita que vuelva a salir hasta que cierres la pestaña.</li>
<li><b>Buscador de trucos:</b> los trucos que guardas y tus mejores tiempos de práctica se guardan solo en este navegador, en tu dispositivo. Nunca se nos envían, ni tampoco qué truco viste. Al borrar los datos de este sitio en la configuración del navegador se eliminan.</li>
<li><b>Lista de desafíos:</b> los desafíos que marcas se guardan solo en este navegador, en tu dispositivo, y nunca se nos envían. Al borrar los datos de este sitio en la configuración del navegador se eliminan.</li>
<li><b>Lo que eliges en la página de equipo:</b> la consola que marcas ahí se guarda solo en este navegador.</li>
<li><b>Reloj nocturno:</b> la hora que pones, los secretos que marcas como encontrados y los pasos que marcas en las guías nocturnas se guardan solo en este navegador y nunca se nos envían.</li>
<li><b>Enlaces de afiliado:</b> algunos enlaces son de afiliado de Amazon. Si haces clic, Amazon puede usar cookies según su <a href="https://www.amazon.com/gp/help/customer/display.html?nodeId=GX7NJQ4ZB8MHFRNJ">aviso de privacidad</a>, y podemos ganar una comisión. Los enlaces de Razer, cuando aparecen, pasan por la red de afiliados Impact antes de abrir la tienda de Razer; Impact y Razer pueden usar cookies según sus propias políticas de privacidad, y podemos ganar una comisión.</li>
<li><b>Videos de YouTube incrustados:</b> los sirve YouTube según la política de privacidad de Google.</li></ul>
<h2 id="no-contar">No contar mis visitas</h2>
<p>Puedes desactivar todo conteo (visitas y funciones) en este navegador. Solo se guarda en este navegador: hazlo en cada teléfono o navegador que uses.</p>
<p><button type="button" id="vr-nocount" style="min-height:44px;padding:8px 16px;border-radius:10px;font:600 16px var(--body)">No contar mis visitas en este navegador</button> <span id="vr-nocount-state" role="status"></span></p>
<script>(function(){{var b=document.getElementById("vr-nocount"),st=document.getElementById("vr-nocount-state");
function show(){{var off=false;try{{off=!!localStorage.getItem("vr-no-count")}}catch(e){{}}
b.textContent=off?"Volver a contar mis visitas":"No contar mis visitas en este navegador";st.textContent=off?"El conteo está desactivado en este navegador.":"El conteo está activado (sin cookies).";}}
b.addEventListener("click",function(){{try{{if(localStorage.getItem("vr-no-count"))localStorage.removeItem("vr-no-count");else localStorage.setItem("vr-no-count","1")}}catch(e){{st.textContent="Este navegador bloquea el almacenamiento del sitio; no se puede guardar."}}show()}});show();}})();</script>
<h2>Creator HQ (nuestra herramienta de YouTube)</h2>
<p>Creator HQ es una herramienta privada que solo usa el dueño de los canales para subir y gestionar videos en sus propios canales mediante los servicios de la API de YouTube. Los detalles completos están en la <a href="/privacy/#creator-hq" hreflang="en">versión en inglés</a>.</p>
<h2>Menores</h2><p>Este sitio y nuestros canales no están dirigidos a menores de 13 años.</p>
<h2>Contacto</h2><p>Preguntas sobre privacidad: <a href="mailto:contact@vicereplay.com">contact@vicereplay.com</a>.</p>""", lang="es")

page("terms/", "Terms of Use · Vice Replay", "Terms of use for vicereplay.com and Vice Replay.", f"""<h1>Terms <span>of use</span></h1>
<p class="lede">Last updated December 27, 2026.</p>
<h2>Fan site</h2><p>Vice Replay is a fan channel and website. It is <b>not affiliated with Rockstar Games or Take-Two Interactive</b>. Grand Theft Auto, GTA and related names and images belong to their owners and are used here for news, commentary and guides.</p>
<h2>Content</h2><p>Guides and news are for information and entertainment. We check facts against sources and date our pages, but games and prices change: always check the official source before you buy or rely on something.</p>
<h2>Affiliate links</h2><p>Some links are affiliate links (Amazon Associates, tag vicereplay-20, and, when shown, Razer through the Impact network). We may earn a commission at no extra cost to you, and we disclose it where it applies.</p>
<h2>YouTube</h2><p>Our videos are on YouTube and follow the <a href="https://www.youtube.com/t/terms">YouTube Terms of Service</a>.</p>
<h2>No warranty</h2><p>The site is provided as is. We aren't responsible for third-party sites we link to.</p>
<h2>Contact</h2><p><a href="mailto:contact@vicereplay.com">contact@vicereplay.com</a></p>""")

INDEXNOW_KEY = "42ea7b879d668a2c990cad4a77c32361"  # public by design: proves to Bing/IndexNow that we own the site
open(os.path.join(SITE, f"{INDEXNOW_KEY}.txt"), "w").write(INDEXNOW_KEY)
open(os.path.join(SITE, "robots.txt"), "w").write(f"User-agent: *\nAllow: /\nDisallow: /e/\nSitemap: {DOMAIN}/sitemap.xml\nSitemap: {DOMAIN}/sitemap-es.xml\n")
try:  # Phase 5: measurable video -> site short links (/v/<slug>/, noindex), studio/sitelinks.py
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    from studio import sitelinks as _sl
    _sl.build(SITE)
except Exception as _e:  # noqa: BLE001 - never break the guide build over the short links
    print(f"short links skipped: {_e}")
_newest = max([d for *_, d in GUIDES] + ["2026-11-18"]); _newest_es = max([d for *_, d in GUIDES_ES] + ["2026-11-18"])  # hubs change whenever a guide is added
# About pages (Nov 24 upgrade): who we are and how we check facts. Google's quality guidance weighs trust; a fan site
# earns it by showing its rules. No owner name or location here (owner info stays private).
ALT["about/"] = "es/acerca/"; ALT["es/acerca/"] = "about/"
_ORG = {"@context": "https://schema.org", "@type": "Organization", "name": "Vice Replay", "url": DOMAIN + "/",
        "logo": DOMAIN + "/favicon.png", "email": "contact@vicereplay.com",
        "sameAs": [YT, YT_ES, "https://www.tiktok.com/@vicereplay00", "https://www.instagram.com/vice.replaytv/"]}
page("about/", "About Vice Replay: How We Check GTA 6 News", "Who makes Vice Replay, how we check every GTA 6 fact in 2+ sources, how we fix mistakes, and how the site makes money.", f"""<h1>About <span>Vice Replay</span></h1>
<p class="lede">Vice Replay is an independent GTA 6 fan channel and website: daily news, streamer stories, guides and Shorts, in English and Spanish. GTA's wildest moments. On replay.</p>
<h2 id="how-we-check">How we check facts</h2>
<ul class="list"><li>Every number, date and quote is checked in <b>at least two reputable sources</b> before we publish, and again right before a video goes out.</li>
<li>Sources are listed at the bottom of every guide, with links.</li>
<li>Reports and rumors are labeled ("reportedly", "not confirmed by Rockstar").</li>
<li>No story spoilers in titles or thumbnails, and we never use leaked material.</li></ul>
{art_figure("community-map", "Illustration: friends gathered around a screen with a map, checklists and a video", "Illustration, not real people or a real Vice Replay screen. Your corrections help: every report is checked in 2+ sources before we change a page.")}
<h2>When something changes</h2>
<p>GTA 6 news moves fast. When a fact changes we update the page and its date; when an older page is out of date we add a dated note at the top instead of quietly rewriting history. Spotted a mistake? <a href="mailto:contact@vicereplay.com">contact@vicereplay.com</a>.</p>
<h2>How the site makes money</h2>
<p>Some links are Amazon affiliate links: as an Amazon Associate we earn from qualifying purchases, at no extra cost to you. Sponsored placements are paused until our licensing request is answered. We never sell codes, accounts or "money generators".</p>
<h2>Not official</h2>
<p>Vice Replay is a fan project, not affiliated with Rockstar Games or Take-Two Interactive. Grand Theft Auto and GTA are trademarks of Take-Two Interactive.</p>
<h2>Find us</h2>
<div class="btns"><a class="item" href="{YT}" target="_blank" rel="noopener">YouTube<small>English</small><span aria-hidden="true">→</span></a><a class="item" href="{YT_ES}" target="_blank" rel="noopener">YouTube en español<span aria-hidden="true">→</span></a><a class="item" href="https://www.instagram.com/vice.replaytv/" target="_blank" rel="noopener">Instagram<small>@vice.replaytv</small><span aria-hidden="true">→</span></a><a class="item" href="https://www.tiktok.com/@vicereplay00" target="_blank" rel="noopener">TikTok<small>@vicereplay00</small><span aria-hidden="true">→</span></a></div>""",
     jsonld=[_ORG, {"@context": "https://schema.org", "@type": "AboutPage", "name": "About Vice Replay", "url": DOMAIN + "/about/"}])
page("es/acerca/", "Quiénes somos: así revisa Vice Replay las noticias de GTA 6", "Quién hace Vice Replay, cómo revisamos cada dato de GTA 6 en 2+ fuentes, cómo corregimos errores y cómo se financia el sitio.", f"""<h1>Quiénes <span>somos</span></h1>
<p class="lede">Vice Replay es un canal y sitio de fans de GTA 6, independiente: noticias diarias, streamers, guías y Shorts, en inglés y en español.</p>
<h2 id="como-revisamos">Cómo revisamos los datos</h2>
<ul class="list"><li>Cada cifra, fecha y cita se revisa en <b>al menos dos fuentes confiables</b> antes de publicar.</li><li>Las fuentes están al final de cada guía, con enlaces.</li><li>Los rumores se marcan como tales ("según reportes", "sin confirmar").</li><li>Sin spoilers de la historia en títulos ni miniaturas, y nunca usamos material filtrado.</li></ul>
{art_figure("community-map", "Ilustración: amigos frente a una pantalla con un mapa, listas y un video", "Ilustración: no son personas reales ni una pantalla real de Vice Replay. Tus correcciones ayudan: revisamos cada aviso en 2+ fuentes antes de cambiar una página.", "es")}
<h2>Cuando algo cambia</h2>
<p>Actualizamos la página y su fecha; si una página vieja quedó desactualizada, ponemos una nota fechada arriba. ¿Viste un error? <a href="mailto:contact@vicereplay.com">contact@vicereplay.com</a>.</p>
<h2>Cómo se financia</h2>
<p>Algunos enlaces son de afiliado de Amazon: como afiliado de Amazon, gano una comisión por las compras que cumplen los requisitos (As an Amazon Associate I earn from qualifying purchases), sin costo extra para ti. Los espacios patrocinados están en pausa hasta que respondan nuestra solicitud de licencia.</p>
<h2>No oficial</h2>
<p>Vice Replay es un proyecto de fans, no afiliado con Rockstar Games ni con Take-Two Interactive.</p>""",
     jsonld=[_ORG, {"@context": "https://schema.org", "@type": "AboutPage", "name": "Quiénes somos", "url": DOMAIN + "/es/acerca/"}], lang="es")

# Nov 29 (owner master plan, first product "My Vice"): one dashboard over the map's own browser progress.
# Working name only in the code: no public "My Vice" branding until the owner checks the name.
PROGRESS = {"en": ("progress/", "/guides/gta-6-map-leonida-places/"), "es": ("es/progreso/", "/es/guias/mapa-gta-6/")}
ALT.update({"progress/": "es/progreso/", "es/progreso/": "progress/"})


def tracker_html(lang, n_spots, n_veh):
    """Completion tracker (owner Nov 29: high-priority gap). Only sections with verified data are tracked; the rest
    are listed as not tracked yet. Website-tracked progress, never presented as the game's official 100%."""
    es = lang == "es"
    vurl = "/es/guias/carros-robados-gta-6/" if es else "/guides/gta-6-stolen-cars-guide/"
    if es:
        rows = (("Historia", "vrme-tr-chap", "tu capítulo (lo eliges tú arriba; no leemos tu partida)"),
                ("Lugares del mapa", "vrme-tr-loc", f"{n_spots} lugares que aparecen en 2+ guías, por categoría abajo"),
                ("Vehículos", "vrme-tr-veh", f"{n_veh} vehículos con fuentes, de <a href=\"{vurl}\">nuestra guía de carros</a>"))
        head, total, note, nt = ("Registro de progreso", "Total en este sitio",
            "Esto cuenta los lugares de nuestro mapa y los vehículos de nuestra guía, no el 100% oficial del juego. En el mapa, cada lugar dice "
            "qué tan comprobado está. Rockstar no ha publicado la lista completa "
            "y no la inventamos.",
            "Todavía no se registra (sin una lista cotejada): coleccionables, actividades secundarias, misiones, trofeos. "
            "Los añadimos cuando 2+ fuentes coincidan.")
    else:
        rows = (("Story", "vrme-tr-chap", "your chapter (you set it above; we can't read your save)"),
                ("Map spots", "vrme-tr-loc", f"{n_spots} spots listed by 2+ guides, by category below"),
                ("Vehicles", "vrme-tr-veh", f"{n_veh} sourced vehicles from <a href=\"{vurl}\">our vehicles guide</a>"))
        head, total, note, nt = ("Completion tracker", "Tracked on this site",
            "This counts the spots on our map and the vehicles in our guide, not the game's official 100%. On the map, each spot says how "
            "well it's checked. Rockstar hasn't published the full list and "
            "we don't make one up.",
            "Not tracked yet (no cross-checked list): collectibles, side activities, missions, trophies. We add them when 2+ "
            "sources agree.")
    trs = "".join(f'<tr><th scope="row">{a}</th><td><b id="{i}">–</b></td><td><small>{d}</small></td></tr>' for a, i, d in rows)
    return (f'<h2 id="vrme-tracker">{head}</h2><p class="fine">{note}</p>'
            f'<table class="vrme-table"><tbody>{trs}<tr><th scope="row">{total}</th><td colspan="2"><b id="vrme-tr-all">–</b></td></tr></tbody></table>'
            f'<h3>{"Tus vehículos" if es else "Your vehicles"}</h3><ul id="vrme-veh" class="list vrme-list"></ul>'
            f'<p class="fine">{nt}</p>')


# Dec 7 growth phase (G1, docs/proposals/progress-cls-RECEIPT.md): the dashboard is hidden until vr-progress.js has
# drawn it, so on a desktop screen the text under it (and the footer) showed first and then jumped down (CLS 0.194 EN,
# 0.178 ES). With JavaScript on, this inline line reserves one screen for the dashboard (CSS: #vr-me.vrme-pre), so what
# follows starts below the screen and nothing visible moves. If the dashboard script never runs (blocked, offline
# without a cache), the space is given back when the page has loaded. Nothing is stored or sent.
PROGRESS_HOLD = ('<script>(function(r){r.classList.add("vrme-pre");addEventListener("load",function(){'
                 'if(!r.classList.contains("vrme-on"))r.classList.remove("vrme-pre")})})(document.getElementById("vr-me"))</script>')


def progress_page(lang="en"):
    import shutil
    es = lang == "es"
    path, mapurl = PROGRESS[lang]
    src = json.load(open(os.path.join(STUDIO, "site", "map-pins.json")))
    pins = []
    for n, p in enumerate(src["pins"], 1):  # same order and numbers as the map (n = the map's pin number)
        m = pin_meta(p)
        rec = {"n": n, "id": m["id"], "cat": p["cat"], "t": p[lang]["t"]}
        for k in ("ch", "old"):
            if k in m:
                rec[k] = m[k]
        pins.append(rec)
    vdata = json.load(open(os.path.join(STUDIO, "site", "vehicles.json")))
    vehicles = [{"id": v["id"], "name": v["name"], "cat": v["category"][lang], "acq": v["acquisition"][lang],
                 **({"ch": v["chapter"]} if v.get("chapter") else {})} for v in vdata["vehicles"]]
    t = ({"chapter": "capítulo", "found": "Encontrado", "mark": "Marcar encontrado", "foundOf": "encontrados ({pct}%)",
          "left": "Lo que falta", "keepOn": "🔆 Mantener la pantalla encendida mientras juegas", "keepOff": "🔆 Pantalla encendida: toca para apagarla",
          "keepNo": "Este navegador no puede mantener la pantalla encendida.",
          "owned": "Lo tengo", "markOwned": "Marcar que lo tengo", "later": "más adelante", "noChapter": "sin elegir",
          "shareText": "Mi progreso en GTA 6: {got}/{total} lugares del mapa y {own}/{veh} vehículos. Lleva el tuyo gratis, sin cuenta:",
          "shared": "¡Compartido!", "copied": "Texto copiado: pégalo donde quieras.",
          "locked": "{n} lugares necesitan un capítulo después del {ch}: ocultos aquí.", "allDone": "¡Encontraste todos los lugares disponibles!",
          "noneOpen": "No queda nada abierto para tu capítulo.", "more": "Ver los {n}", "less": "Ver menos",
          "exported": "Copia descargada: {n} encontrados, {s} guardados, desafíos: {c}.", "imported": "Copia importada: {n} lugares nuevos, desafíos nuevos: {c} ({x} desconocidos ignorados).",
          "badFile": "Ese archivo no es una copia de progreso de Vice Replay.",
          "noStorage": "Tu navegador no está guardando el progreso (¿modo privado?). Descarga una copia antes de cerrar."}
         if es else
         {"chapter": "chapter", "found": "Found", "mark": "Mark found", "foundOf": "found ({pct}%)",
          "left": "What's left", "keepOn": "🔆 Keep the screen on while you play", "keepOff": "🔆 Screen stays on: tap to stop",
          "keepNo": "This browser can't keep the screen on.",
          "owned": "Owned", "markOwned": "Mark owned", "later": "later", "noChapter": "not set",
          "shareText": "My GTA 6 progress: {got}/{total} map spots and {own}/{veh} vehicles. Track yours free, no account:",
          "shared": "Shared!", "copied": "Copied: paste it anywhere.",
          "locked": "{n} spots need a chapter after {ch}: hidden here.", "allDone": "You've found every spot open to you!",
          "noneOpen": "Nothing left open for your chapter.", "more": "Show all {n}", "less": "Show fewer",
          "exported": "Backup downloaded: {n} found, {s} saved, challenges: {c}.", "imported": "Backup imported: {n} new spots, new challenges: {c} ({x} unknown ignored).",
          "badFile": "That file isn't a Vice Replay progress backup.",
          "noStorage": "Your browser isn't saving progress (private window?). Download a backup before you close it."})
    data = json.dumps({"lang": lang, "map": mapurl, "notrack": ["places"],
                       "cats": {c["id"]: c[lang] for c in src["cats"]}, "pins": pins, "t": t, "vehicles": vehicles},
                      ensure_ascii=False).replace("</", "<\\/")
    os.makedirs(os.path.join(SITE, "js"), exist_ok=True)
    shutil.copy(os.path.join(STUDIO, "site", "assets", "vr-progress.js"), os.path.join(SITE, "js", "vr-progress.js"))
    L = (("Tu progreso en GTA&nbsp;6", "Tus lugares encontrados, tus guardados y tu capítulo del mapa interactivo, en un solo sitio. "
          "Tu progreso se guarda solo en este navegador: sin cuenta, y nunca nos llega.", "Tu capítulo de la historia",
          "Todo (sin filtro)", "Solo el número del capítulo, sin detalles de la historia: oculta los lugares que se abren más tarde.",
          "🎯 Lugar del día", "Siguientes para tu capítulo", "Por categoría", "Tus lugares guardados",
          "Todavía no guardaste lugares. En el mapa, toca un pin y luego ☆ Guardar.", "Copia de seguridad",
          "Descargar copia (.json)", "Importar una copia", "El archivo también lleva tus marcas de la lista de desafíos. Al importar, lo de la copia se suma a lo que ya tienes; no se borra nada.",
          "Cómo se guarda tu progreso",
          "Se guarda en este navegador y en este dispositivo, no en una cuenta: otro teléfono u otro navegador no lo ven. "
          "Si borras los datos del sitio, usas una ventana privada o el navegador limpia datos de sitios que no visitas "
          "(Safari puede hacerlo tras unos 7 días sin visitas), se pierde: descarga una copia de vez en cuando. "
          "No leemos tu partida: tú marcas lo que encontraste. Los lugares vienen de guías publicadas y del mapa oficial; "
          "cada pin del mapa dice cómo se sabe.", "Abrir el mapa", "Activa JavaScript para ver tu progreso.", "Encontrados")
         if es else
         ("Your GTA&nbsp;6 progress", "Your found spots, saved spots and chapter from our interactive map, in one place. "
          "Your progress is saved in this browser only: no account, and it's never sent to us.", "Your story chapter",
          "Everything (no filter)", "The chapter number only, no story details: hides spots that open later.",
          "🎯 Today's spot", "Next for your chapter", "By category", "Your saved spots",
          "No saved spots yet. On the map, tap a pin, then ☆ Save.", "Backup",
          "Download backup (.json)", "Import a backup", "The file also carries your ticks from the challenge list. Importing adds what's in the backup to what you have; nothing is deleted.",
          "How your progress is saved",
          "It's stored in this browser on this device, not in an account: another phone or browser won't see it. "
          "Clearing site data, a private window, or a browser that clears sites you haven't visited for a while "
          "(Safari can after about 7 days without a visit) loses it, so download a backup now and then. "
          "We can't read your game save: you mark what you've found. Spots come from published guides and the official "
          "map; every pin on the map says how it's known.", "Open the map", "Turn on JavaScript to see your progress.", "Found"))
    opts = f'<option value="0">{L[3]}</option>' + "".join(f'<option value="{i}">{i}</option>' for i in range(1, 6))  # Dec 27: five chapters (content/research/2026-12-27/checked-answers.json)
    style = ('<style>#vr-me select,#vr-me button,#vr-me .vrme-file{min-height:44px;font:600 16px var(--body);border-radius:10px}'
             '#vr-me select{padding:8px;border:1px solid var(--line);background:var(--panel);color:var(--fg);max-width:100%}'
             '#vr-me button{padding:8px 14px;border:1px solid var(--line);background:var(--panel-2);color:var(--fg);cursor:pointer}'
             '#vr-me .vrme-primary{background:#d6006f;border-color:#d6006f;color:#fff}'
             '#vrme-awake{min-height:44px;padding:8px 14px;font:600 16px var(--body);border-radius:10px;border:1px solid #00e5d2;background:var(--panel-2);color:var(--fg);cursor:pointer}'
             '#vr-me .vrme-score{border:1px solid var(--line);border-radius:14px;padding:14px;background:var(--panel);margin:12px 0}'
             '#vrme-count{font:400 44px/1 var(--display);color:#fff}#vr-me progress{width:100%;height:14px;accent-color:#ff1f8e}'
             '.vrme-list{list-style:none;padding-left:0}.vrme-item{display:flex;flex-wrap:wrap;align-items:center;gap:6px 10px;'
             'padding:8px 0;border-bottom:1px solid var(--line)}.vrme-item a{font-weight:700}.vrme-item small{color:var(--muted)}'
             '.vrme-item .vrme-mark{margin-left:auto;min-height:40px;padding:6px 12px;font-size:14px}'
             '.vrme-mark[aria-pressed=true]{background:#0a7a45;border-color:#0a7a45;color:#fff}.vrme-done a{opacity:.7}'
             '.vrme-ok{color:#2fd38a;font-weight:700}#vrme-msg{font-weight:700;color:var(--cyan)}'
             '.vrme-file input{position:absolute;opacity:0;width:1px;height:1px}.vrme-file{display:inline-flex;align-items:center;'
             'padding:8px 14px;border:1px solid var(--line);background:var(--panel-2);cursor:pointer}'
             '.vrme-file:focus-within{outline:2px solid #00e5d2}#vr-me:not(.vrme-on) .vrme-js{display:none}'
             '.vrme-table{width:100%;border-collapse:collapse;margin:8px 0}.vrme-table th,.vrme-table td{text-align:left;'
             'padding:8px 6px;border-bottom:1px solid var(--line);vertical-align:top}.vrme-table b{font-size:18px}'
             '.vrme-item .vrme-own{margin-left:auto;min-height:40px;padding:6px 12px;font-size:14px}'
             '.vrme-own[aria-pressed=true]{background:#0a7a45;border-color:#0a7a45;color:#fff}'
             '#vr-me.vrme-pre:not(.vrme-on)::before{content:"";display:block;height:100vh}</style>')
    # Nov 29 (owner: tracker adoption): a visitor from a promo lands on 0 found. Say in three steps how to start and
    # how to come back, before anything else. No new data is collected: it's the same browser-only storage.
    how = (('Cómo funciona', ('Abre el mapa y toca un lugar, o elige uno de la lista de abajo.',
                              'Toca <b>Marcar como encontrado</b> (o ☆ Guardar para después).',
                              'Vuelve a esta página: aquí se suma todo.'),
            'Para volver: guarda esta página en favoritos. Tu progreso se queda en este navegador.', 'Empezar en el mapa →')
           if es else
           ('How it works', ('Open the map and tap a spot, or pick one from the list below.',
                             'Tap <b>Mark as found</b> (or ☆ Save for later).',
                             'Come back to this page: everything adds up here.'),
            'To come back: bookmark this page. Your progress stays in this browser.', 'Start on the map →'))
    howto = (f'<div class="vrme-how"><h2>{how[0]}</h2><ol>' + "".join(f"<li>{x}</li>" for x in how[1])
             + f'</ol><p><a class="vrme-start" href="{mapurl}">{how[3]}</a></p><p class="fine">{how[2]}</p></div>')
    style = style.replace("</style>", ".vrme-how{border:1px solid var(--line);border-radius:14px;padding:4px 16px 8px;"
                          "background:var(--panel);margin:12px 0}.vrme-how h2{margin:10px 0 6px;font-size:22px}"
                          ".vrme-how ol{margin:0 0 8px;padding-left:22px}.vrme-how li{margin:4px 0}"
                          ".vrme-start{display:inline-flex;align-items:center;min-height:44px;padding:8px 16px;border-radius:10px;"
                          "background:#d6006f;color:#fff;font-weight:700;text-decoration:none}</style>")
    body = (style + f'<h1>{L[0]}</h1><p class="lede">{L[1]}</p>' + howto
            + '<p class="vrme-js"><button type="button" id="vrme-awake" hidden></button> <span id="vrme-awake-msg" class="fine"></span></p>'
            + f'<noscript><p class="note">{L[17]}</p></noscript>'
            + f'<section id="vr-me">{PROGRESS_HOLD}<div class="vrme-js">'
            + f'<label for="vrme-chap"><b>{L[2]}</b></label><br><select id="vrme-chap">{opts}</select><p class="fine">{L[4]}</p>'
            + f'<div class="vrme-score"><p style="margin:0 0 8px"><span id="vrme-count">–</span> <span id="vrme-of"></span></p>'
            + f'<progress id="vrme-bar" max="100" value="0" aria-label="{L[18]}"></progress><p id="vrme-locked" class="fine"></p></div>'
            + tracker_html(lang, len([p for p in src["pins"] if p["cat"] != "places"]), len(vehicles))
            + f'<p><button type="button" id="vrme-share">{"📤 Compartir mi progreso (solo los números)" if es else "📤 Share my progress (numbers only)"}</button></p>'
            + f'<h2>{L[5]}</h2><div id="vrme-today"></div>'
            + f'<h2>{L[6]}</h2><ul id="vrme-next" class="list vrme-list"></ul><button type="button" id="vrme-more" hidden></button>'
            + f'<h2>{L[7]}</h2><ul id="vrme-cats" class="list"></ul>'
            + f'<h2>{L[8]}</h2><ul id="vrme-saved" class="list vrme-list"></ul><p id="vrme-saved-empty" class="fine">{L[9]}</p>'
            + f'<h2>{L[10]}</h2><p><button type="button" id="vrme-export" class="vrme-primary">{L[11]}</button> '
            + f'<label class="vrme-file">{L[12]}<input type="file" id="vrme-import" accept="application/json,.json"></label></p>'
            + f'<p class="fine">{L[13]}</p><p id="vrme-msg" aria-live="polite"></p></div>'
            + f'<h2>{L[14]}</h2><p>{L[15]}</p><p><a class="item" href="{mapurl}">{L[16]} →</a></p></section>'
            + f'<script type="application/json" id="vr-me-data">{data}</script><script src="/js/vr-progress.js" defer></script>')
    title = ("Progreso en GTA 6: tus lugares encontrados y guardados" if es else "GTA 6 Progress Tracker: Found and Saved Spots")
    desc = ("Lleva tu progreso del mapa de GTA 6: lugares encontrados, guardados, tu capítulo y el lugar del día. Gratis, sin cuenta, "
            "guardado en tu navegador y con copia de seguridad." if es else
            "Track your GTA 6 map progress: found spots, saved spots, your chapter and today's spot. Free, no account, saved in "
            "your browser, with a backup file.")
    page(path, title, desc, body, lang=lang)


progress_page("en")
progress_page("es")

# Dec 21 (owner: "build new apps, systems or anything that could help"; companion-app-dec6 priority 6): quick answers
# built only from our own verified, PUBLIC Shorts (studio/answers.py decides what qualifies and the tests check it).
# Every answer is in the HTML (works without JavaScript); /js/answers.js only filters what is already on the page.
ASK_PAGES = {"en": "answers/", "es": "es/respuestas/"}
ALT.update({"answers/": "es/respuestas/", "es/respuestas/": "answers/"})
ANSWERS_T = {
    "en": {"title": "GTA 6 Answers: Quick, Source-Checked Answers",
           "desc": "Quick answers to common GTA 6 questions: where to find things, how to do them and console setup. Each one "
                   "comes from our Shorts and was checked against its sources, with the date.",
           "h1": "GTA 6 answers",
           "intro": "Quick answers to the GTA 6 questions people ask most. Each one comes from one of our Shorts, and every fact "
                    "in it was checked against 2+ independent sources (or an official one) before it went out.",
           "note": "Guides can be wrong and patches change things, so each answer shows when we last checked its sources. "
                   "Missing a question? Ask it in the comments of any of our Shorts.",
           "label": "Search the answers", "ph": "e.g. sell cars, snap gun, SSD", "found": "{n} answers", "one": "1 answer",
           "none": "No answer for that yet. Try fewer words, or search the map.", "src": "Sources", "checked": "checked",
           "watch": "Watch the Short", "map": "On the map", "all": "{n} answers, newest first in each topic."},
    "es": {"title": "Respuestas de GTA 6: rápidas y con fuentes",
           "desc": "Respuestas rápidas a lo que más se pregunta de GTA 6: dónde encontrar cosas, cómo hacerlas y ajustes de "
                   "consola. Cada una sale de nuestros Shorts y la revisamos con sus fuentes, con fecha.",
           "h1": "Respuestas de GTA 6",
           "intro": "Respuestas rápidas a lo que más se pregunta de GTA 6. Cada una sale de uno de nuestros Shorts, y cada dato "
                    "se revisó con 2 o más fuentes independientes (o una oficial) antes de publicarlo.",
           "note": "Las guías pueden equivocarse y los parches cambian cosas: cada respuesta dice cuándo revisamos sus fuentes "
                   "por última vez. ¿Te falta una pregunta? Déjala en los comentarios de cualquiera de nuestros Shorts.",
           "label": "Busca en las respuestas", "ph": "ej.: vender carros, Snap Gun, SSD", "found": "{n} respuestas",
           "one": "1 respuesta", "none": "Todavía no hay respuesta para eso. Prueba con menos palabras o busca en el mapa.",
           "src": "Fuentes", "checked": "revisado el", "watch": "Ver el Short", "map": "En el mapa",
           "all": "{n} respuestas; las más nuevas primero en cada tema."}}
_MES = ["ene", "feb", "mar", "abr", "may", "jun", "jul", "ago", "sep", "oct", "nov", "dic"]


def _answer_date(d, lang):
    y, m, day = (int(x) for x in d[:10].split("-"))
    return f"{day} {_MES[m - 1]} {y}" if lang == "es" else f"{['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'][m - 1]} {day}, {y}"


# Dec 24 (visitor check): Shorts end on a half sentence so they loop ("Then run, because"); written out on the answers
# pages it read as cut-off text (16 of 70 answers). The dangling connector goes; a line that only asks for a comment or
# points to this website / our profile goes with it. The facts are untouched, and an answer never drops below 2 lines.
_LOOP_END = _re.compile(r"\s*[,;:]?\s+(?:because|porque)[.…\s]*$", _re.I)
_ASK_SKIP = _re.compile(r"\bd[ií]melo\b|\bvicereplay (?:punto com|dot com)\b|\b(?:our|nuestro) (?:profile|perfil|bio)\b", _re.I)


def written_answer(lines):
    kept = [x for x in lines if not _ASK_SKIP.search(x)]
    kept = [_LOOP_END.sub(".", x) for x in (kept if len(kept) >= 2 else lines)]
    return kept


def answers_html(entries, lang):
    from studio import answers as A
    T, es = ANSWERS_T[lang], lang == "es"
    mine = [e for e in entries if e["lang"] == lang]
    secs = []
    for tid, en_l, es_l, _ in A.TOPICS:
        cards = []
        for e in [x for x in mine if x["topic"] == tid]:
            srcs = ", ".join(f'<a href="{html.escape(s["url"])}" target="_blank" rel="noopener nofollow">{html.escape(s["name"])}</a>'
                             for s in e["sources"])
            links = (f'<a href="https://www.youtube.com/shorts/{e["video"]}" target="_blank" rel="noopener">{T["watch"]}</a>'
                     + (f' · <a href="{e["map"]}">{T["map"]}</a>' if e["map"] else ""))
            cards.append(f'<article class="vra" id="{e["slug"]}" data-a="{e["slug"]}"><h3>{html.escape(e["q"])}</h3>'
                         f'<p>{html.escape(" ".join(e["lines"]))}</p>'
                         f'<p class="vrameta">{T["src"]}: {srcs} · {T["checked"]} {_answer_date(e["checked"], lang)}<br>{links}</p></article>')
        if cards:
            secs.append(f'<section data-topic="{tid}"><h2>{es_l if es else en_l}</h2>{"".join(cards)}</section>')
    tjson = html.escape(json.dumps({"found": T["found"], "one": T["one"], "none": T["none"]}, ensure_ascii=False))
    style = ('<style>#vr-ask .vra{border:1px solid var(--line);border-radius:12px;padding:12px 14px;margin:10px 0;'
             'background:var(--panel)}#vr-ask .vra h3{margin:0 0 6px}#vr-ask .vra p{margin:0 0 6px}'
             '#vr-ask .vrameta{font-size:14px;opacity:.85}#vr-ask .vrameta a{display:inline-block;min-height:24px}'
             '#vr-ask-q{width:100%;min-height:48px;font-size:16px;padding:10px 12px;border-radius:12px;'
             'border:1px solid var(--line);background:var(--panel);color:inherit;box-sizing:border-box}'
             '#vr-ask [hidden]{display:none!important}#vr-ask:not(.js) #vr-ask-form{display:none}</style>')
    return (style + f'<div id="vr-ask" data-t="{tjson}"><h1>{T["h1"]}</h1><p class="lede">{T["intro"]}</p>'
            + f'<form id="vr-ask-form" role="search"><label for="vr-ask-q"><b>{T["label"]}</b></label>'
            + f'<input id="vr-ask-q" type="search" placeholder="{html.escape(T["ph"])}" autocomplete="off" enterkeyhint="search"></form>'
            + f'<p id="vr-ask-count" role="status" aria-live="polite">{T["all"].replace("{n}", str(len(mine)))}</p>'
            + "".join(secs) + f'<p class="fine">{T["note"]}</p></div><script src="/js/answers.js" defer></script>')


# Dec 29: the structured data repeated every answer (7.5 of the page's 33 KB, growing with each Short), and Google stopped
# showing FAQ boxes for ordinary sites in 2023. The newest ones stay; every answer is still in the page itself.
ASK_FAQ_MAX = 10


def answers_pages():
    """Both answer pages; returns the newest check date (sitemap lastmod) or None when nothing qualifies."""
    import shutil
    from studio import answers as A
    global ASK_ENTRIES
    entries, _ = A.build()
    entries = [{**e, "lines": written_answer(e["lines"])} for e in entries]
    ASK_ENTRIES = entries
    probs = A.problems(entries)
    if probs:
        raise SystemExit("answers page problems: " + "; ".join(probs))
    if not entries:
        return None
    os.makedirs(os.path.join(SITE, "js"), exist_ok=True)
    shutil.copy(os.path.join(STUDIO, "site", "assets", "answers.js"), os.path.join(SITE, "js", "answers.js"))
    for lang, path in ASK_PAGES.items():
        T, mine = ANSWERS_T[lang], [e for e in entries if e["lang"] == lang]
        faq = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
            {"@type": "Question", "name": e["q"], "acceptedAnswer": {"@type": "Answer", "text": " ".join(e["lines"])}}
            for e in sorted(mine, key=lambda e: e["checked"], reverse=True)[:ASK_FAQ_MAX]]}
        page(path, T["title"], T["desc"], answers_html(entries, lang), jsonld=[faq], lang=lang)
    return max(e["checked"] for e in entries)


ASK_ENTRIES = []
ANSWERS_LASTMOD = answers_pages()
MAP_CAT_PAGES = map_category_pages() if MAP_V2 else []  # Dec 7 release only (VR_MAP_V2=1)
HELP_PAGES = _help.build(SITE, page, STUDIO)  # Dec 24: console and PC help (studio/sitehelp.py), [(path, updated)]
NIGHT_PAGES = _night.build(SITE, page, STUDIO)  # Dec 27: the night clock (studio/nightclock.py), [(path, updated)]

# Dec 6 audit #6: fallback dates = each page's last real content change in the site history (git log of its text); a
# build in the site checkout replaces them with the date its words change again (fix_lastmod at the end of the build)
urls = [("", _newest), ("guides/", _newest), ("es/guias/", _newest), ("gear/", "2026-12-02"), ("links/", "2026-12-02"), ("contact/", "2026-11-18"), ("es/contacto/", "2026-12-23"), ("privacy/", "2026-11-30"), ("es/privacidad/", "2026-11-30"), ("terms/", "2026-11-22"), ("es/equipo/", "2026-12-02"), ("about/", "2026-11-30"), ("es/acerca/", "2026-11-30"), ("progress/", "2026-11-30"), ("es/progreso/", "2026-11-30")] + [(f"guides/{s}/", MODIFIED.get(s, d)) for s, _, _, d in GUIDES if s not in CANONICAL] + [("es/", _newest_es)] + [(f"es/guias/{s}/", MODIFIED.get(s, d)) for s, _, _, d in GUIDES_ES if s not in CANONICAL]
if MAP_V2:  # Dec 7: the category pages are in the sitemaps only in a VR_MAP_V2=1 build
    urls += [(p, _REG.get("built") or _newest) for p in MAP_CAT_PAGES]
if ANSWERS_LASTMOD:  # Dec 21: the answer pages, dated by their newest source check
    urls += [("answers/", ANSWERS_LASTMOD), ("es/respuestas/", ANSWERS_LASTMOD)]
urls += HELP_PAGES
urls += NIGHT_PAGES
open(os.path.join(SITE, "sitemap.xml"), "w").write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' +
    "".join(f"  <url><loc>{DOMAIN}/{u}</loc><lastmod>{d}</lastmod></url>\n" for u, d in urls) + "</urlset>\n")
# Spanish pages again in their own sitemap (owner Nov 28: diagnose Spanish indexing). Same URLs as in sitemap.xml;
# submitted separately in Search Console it shows how many Spanish pages Google has indexed.
open(os.path.join(SITE, "sitemap-es.xml"), "w").write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' +
    "".join(f"  <url><loc>{DOMAIN}/{u}</loc><lastmod>{d}</lastmod></url>\n" for u, d in urls if u.startswith("es/")) + "</urlset>\n")
def verification_tags():
    """Owner Dec 1: site-ownership verification tags (site/site-verification.json) live in the homepage <head> as plain
    HTML (no JavaScript). Every build re-adds any that are missing, right after <meta charset>, and never removes one."""
    try:
        tags = [t["tag"] for t in json.load(open(os.path.join(STUDIO, "site", "site-verification.json")))["homepage_meta"]]
    except (OSError, ValueError, KeyError):
        return 0
    path = os.path.join(SITE, "index.html")
    doc = open(path).read()
    missing = [t for t in tags if t not in doc]
    if not missing:
        return 0
    head_end = doc.find("</head>")
    anchor = doc.find('<meta charset="utf-8">')
    if head_end < 0:
        raise SystemExit("homepage has no </head>: can't place the verification tags")
    at = anchor + len('<meta charset="utf-8">') if 0 <= anchor < head_end else doc.find(">", doc.find("<head")) + 1
    doc = doc[:at] + "".join("\n" + t for t in missing) + doc[at:]
    open(path, "w").write(doc)
    return len(missing)


HOME_GUIDE_LINKS = (  # Impl 002.2 (owner Dec 6: "Add the relevant homepage link to the PS5 Pro guide"): internal text
    # links in the homepage's guide list, each placed right after the guide it belongs next to. Internal only, never an
    # affiliate link (the guide carries its own disclosure).
    ("/guides/gta-6-ps5-pro-worth-it/", "Is the PS5 Pro worth it for GTA 6?", "/guides/gta-6-storage/"),
    ("/answers/", "Quick GTA 6 answers from our Shorts, with sources", "/guides/gta-6-characters/"),)  # Dec 21


def home_guide_links(doc):
    """Adds each HOME_GUIDE_LINKS entry to the homepage's 'GTA 6 guides' list once (after its anchor guide, else before
    'All guides'). Idempotent: a link already in that list is left alone."""
    for href, label, after in HOME_GUIDE_LINKS:
        gm = _re.search(r'<section class="group"><h2>GTA 6 guides</h2>.*?</section>', doc, flags=_re.S)
        if not gm or f'href="{href}"' in gm.group(0):
            continue
        sec = gm.group(0)
        li = f'<li><a class="item" href="{href}">{html.escape(label)}<span aria-hidden="true">→</span></a></li>'
        i = sec.find(f'<li><a class="item" href="{after}">')
        if i >= 0:
            j = sec.find("</li>", i) + 5
        else:
            j = sec.find('<li><a class="item" href="/guides/">')
            if j < 0:
                continue
        new = sec[:j] + ("\n    " + li if i >= 0 else li + "\n    ") + sec[j:]
        doc = doc[:gm.start()] + new + doc[gm.end():]
    return doc


def refresh_home():
    """Homepage (hand-written index.html): rebuild its deals list and 'Latest GTA 6 news' on every build (Nov 24), so it
    can't keep showing launch-night links or old prices. Latest news = picture cards right under the intro, so a phone
    sees fresh news on the first screen. Also makes sure the head has the org/website data, icon, manifest and RSS."""
    path = os.path.join(SITE, "index.html")
    doc = open(path).read()
    deals = "".join(f'\n    <li><a class="item big" href="{amz(q)}" target="_blank" rel="sponsored noopener">{html.escape(t)}<span aria-hidden="true">→</span></a></li>'
                    for t, sub, q in DEALS)
    deals_sec = (f'<section class="group" id="deals"><h2>🎮 GTA 6 gear on Amazon</h2><p>Reviewed {DEALS_CHECKED} · no prices quoted, Amazon shows the current price · '
                 f'<a href="/guides/gta-6-deals/" style="color:#00e5d2">every real GTA 6 deal</a></p>'
                 '<p style="font-size:13px;opacity:.75">Affiliate links: As an Amazon Associate I earn from qualifying purchases, at no extra cost to you.</p>'
                 f'<ul class="links">{deals}\n  </ul></section>')  # Nov 29: disclosure before the links, Amazon's exact wording
    newest = [g for g in GUIDES if g[0] not in ("gta-6-launch-live", "gta-6-map-leonida-places")][:5]
    def short(title):  # "GTA 6 Streaming Records: Most-Watched..." -> "GTA 6 Streaming Records"
        head = title.split(":")[0].strip()
        if len(title) <= 58: return title
        if 14 <= len(head) <= 58: return head
        return title[:58].rsplit(" ", 1)[0] + "…"
    def pic(slug, title, sub, hot=False):
        return (f'\n    <a class="card pic{" hot" if hot else ""}" href="/guides/{slug}/"><img src="/og/t/{slug}.webp" width="480" height="252" '
                f'alt="{html.escape(title)}" loading="lazy"><span><b>{html.escape(title)}</b><small>{html.escape(sub)}</small></span></a>')
    cards = pic("gta-6-launch-live", "🔴 GTA 6 news: live updates", "Every confirmed update since launch, newest first", True)
    cards += pic("gta-6-map-leonida-places", "🗺️ Interactive GTA 6 map (official HD)",
                 "Zoom to street names: easter eggs, the UFO, Bigfoot, bonus cars and mod shops pinned", True)
    cards += "".join(pic(s_, short(ti), de) for s_, ti, de, dt_ in newest)
    latest_sec = f'<section class="group" id="latest"><h2>Latest GTA 6 news</h2><div class="cards">{cards}\n  </div></section>'
    doc2 = _re.sub(r'<section class="group" id="deals">.*?</section>', lambda m: deals_sec, doc, count=1, flags=_re.S)
    doc2 = _re.sub(r'\s*<section class="group"(?: id="latest")?><h2>Latest GTA 6 news</h2>.*?</section>', "", doc2, count=1, flags=_re.S)
    k = doc2.find('<p class="lede">')
    k = doc2.find("</p>", k) + 4
    doc2 = doc2[:k] + "\n  " + latest_sec + doc2[k:]
    # Nov 24 review: no menu on the homepage, the YouTube link sat ~2,960 px down, and the deals came before the guides.
    doc2 = _re.sub(r'<p class="lede">.*?</p>', '<p class="lede">Free tools for GTA 6 players: Rockstar\'s official Leonida map with spots from '
                   'the guides pinned and labelled by how well they\'re checked, a progress tracker that remembers what you found, and quick sourced guides. No account needed.</p>',
                   doc2, count=1, flags=_re.S)
    doc2 = _re.sub(r'\s*<div class="hrow">.*?</nav></div>', "", doc2, count=1, flags=_re.S)
    # Nov 29 (owner: traffic + conversion): the first phone screen shows the three things a player comes for. The
    # YouTube button moved to a secondary link: the site is a companion, not a channel landing page.
    hrow = ('<div class="hrow"><nav class="hact" aria-label="Start here">'
            f'<a class="hbtn hbtn-1" href="/guides/gta-6-map-leonida-places/">🗺️ Explore the map<small>{spots_line()} + {PLACES_N} official place names</small></a>'
            '<a class="hbtn" href="/progress/">✅ Track your progress<small>Found, saved, completion: kept on this device</small></a>'
            '<a class="hbtn" href="/guides/">📚 Find a guide<small>Quick answers with sources</small></a></nav>'
            '<nav class="hmenu" aria-label="Menu"><a href="/guides/gta-6-launch-live/">News</a><a href="/gear/">Gear</a>'
            f'<a href="/es/" hreflang="es">Español</a><a href="{YT}?sub_confirmation=1" target="_blank" rel="noopener">▶ YouTube</a></nav></div>')
    doc2 = _re.sub(r"<h1>GTA's wildest moments\. <span>On replay\.</span></h1>|<h1>Your GTA 6 companion\..*?</h1>",
                   "<h1>Your GTA&nbsp;6 companion. <span>Find it. Track it.</span></h1>", doc2, count=1, flags=_re.S)
    doc2 = _re.sub(r"<title>[^<]*</title>", "<title>Vice Replay: GTA 6 Map, Progress Tracker &amp; Guides</title>", doc2, count=1)
    doc2 = _re.sub(r'<meta name="description" content="[^"]*"',
                   f'<meta name="description" content="Free GTA 6 companion: the official Leonida map with {spots_line()}, a progress tracker saved on your device and sourced guides. No spoilers."',
                   doc2, count=1)
    doc2 = _re.sub(r'\s*<style id="vr-home-actions">.*?</style>', "", doc2, flags=_re.S)
    head, sep, rest = doc2.partition("</head>")  # Nov 29: earlier builds left blank lines in the head; keep it tidy
    doc2 = _re.sub(r"\n\s*\n+", "\n", head) + sep + rest
    doc2 = doc2.replace("</head>", '<style id="vr-home-actions">.hact{display:grid;gap:10px;margin:14px 0 8px}'
                        '.hbtn{display:block;padding:14px 16px;border-radius:14px;border:1px solid var(--line);background:var(--panel-2);'
                        'color:var(--fg);text-decoration:none;font:800 19px/1.25 var(--body)}.hbtn small{display:block;margin-top:3px;'
                        'font:500 14px/1.35 var(--body);color:var(--muted)}.hbtn-1{background:#d6006f;border-color:#d6006f;color:#fff}'
                        '.hbtn-1 small{color:#fff}.hbtn:hover{border-color:#ff1f8e}@media(min-width:640px){.hact{grid-template-columns:repeat(3,1fr)}}'
                        '</style></head>', 1)
    k = doc2.find("</h1>", doc2.find("<main")) + 5  # Nov 29: the three actions right under the headline (first phone screen)
    doc2 = doc2[:k] + "\n  " + hrow + doc2[k:]
    dm = _re.search(r'\s*<section class="group" id="deals">.*?</section>', doc2, flags=_re.S)
    gm = _re.search(r'<section class="group"><h2>GTA 6 guides</h2>.*?</section>', doc2, flags=_re.S)
    if dm and gm and dm.start() < gm.start():  # deals after the guides
        sec = dm.group(0)
        doc2 = doc2[:dm.start()] + doc2[dm.end():]
        gm = _re.search(r'<section class="group"><h2>GTA 6 guides</h2>.*?</section>', doc2, flags=_re.S)
        doc2 = doc2[:gm.end()] + sec + doc2[gm.end():]
    doc2 = home_guide_links(doc2)
    style = ('<style id="vr-cards">h1 span{background:linear-gradient(var(--pink),var(--pink)) 0 .155em/100% 1.21em no-repeat}.cards{display:grid;gap:10px}.card{display:block;background:var(--panel-2);border:1px solid var(--line);'
             'border-radius:14px;color:var(--fg);text-decoration:none}.card:hover{border-color:#ff1f8e}.card.pic{display:grid;'
             'grid-template-columns:120px 1fr;gap:12px;align-items:center;padding:10px}.card.pic img{display:block;width:100%;height:auto;'
             'aspect-ratio:40/21;border-radius:8px}.card.pic b{font-size:16px;line-height:1.3;display:block}.card.pic small{color:var(--muted);'
             'font-size:13px;display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden}.card.hot{outline:2px solid #ff1f8e}'
             '@media(min-width:640px){.card.pic{grid-template-columns:200px 1fr}}@media(max-width:639px){.card.pic{grid-template-columns:1fr}.card.pic b{font-size:18px}.hero{aspect-ratio:2.2/1}.hero .brand{font-size:clamp(36px,11vw,56px)}main>h1,.wrap>h1{font-size:clamp(30px,9vw,42px);margin-top:16px}}.hrow{display:flex;flex-wrap:wrap;align-items:center;gap:10px 16px;margin:4px 0 18px}.subbtn{display:inline-block;background:#d6006f;color:#fff;font-weight:800;text-decoration:none;padding:11px 18px;border-radius:999px;box-shadow:0 0 18px rgba(255,31,142,.45)}.subbtn:hover{filter:brightness(1.1)}.hmenu{display:flex;flex-wrap:wrap;gap:2px 14px;font-weight:700;font-size:15px}.hmenu a{color:#00e5d2;text-decoration:none;display:inline-flex;align-items:center;min-height:32px}</style>')
    doc2 = _re.sub(r'\s*<style id="vr-cards">.*?</style>', "", doc2, flags=_re.S)
    org = json.dumps([{"@context": "https://schema.org", "@type": "WebSite", "name": "Vice Replay", "url": DOMAIN + "/", "inLanguage": ["en", "es"]},
                      {"@context": "https://schema.org", "@type": "Organization", "name": "Vice Replay", "url": DOMAIN + "/", "logo": DOMAIN + "/favicon.png",
                       "sameAs": [YT, YT_ES, "https://www.tiktok.com/@vicereplay00", "https://www.instagram.com/vice.replaytv/"]}], ensure_ascii=False)
    doc2 = _re.sub(r'<script type="application/ld\+json" id="vr-org">.*?</script>', "", doc2, flags=_re.S)
    doc2 = _re.sub(r"\s+</head>", "\n</head>", doc2, count=1)  # Nov 24 audit: every build left one more blank line here
    doc2 = _re.sub(r'<link rel="alternate" hreflang="[^"]*" href="[^"]*">', "", doc2)  # Dec 8 search audit: / <-> /es/ hreflang
    head_extra = style + f'<script type="application/ld+json" id="vr-org">{org}</script>'
    head_extra += (f'<link rel="alternate" hreflang="en" href="{DOMAIN}/"><link rel="alternate" hreflang="es" href="{DOMAIN}/es/">'
                   f'<link rel="alternate" hreflang="x-default" href="{DOMAIN}/">')
    if 'rel="manifest"' not in doc2:
        head_extra += ('<link rel="apple-touch-icon" href="/favicon.png"><link rel="manifest" href="/site.webmanifest">'
                       '<link rel="alternate" type="application/rss+xml" title="Vice Replay: GTA 6 news and guides" href="/feed.xml">')
    doc2 = doc2.replace("</head>", head_extra + "\n</head>", 1)
    if 'href="/about/"' not in doc2:
        doc2 = doc2.replace('>Contact</a></p>', '>Contact</a> · <a href="/about/" style="color:#00e5d2">About us</a></p>', 1)  # Dec 23: the link reads "Contact" (was "Work with us")
    if 'href="/privacy/"' not in doc2:  # Nov 24 audit: the hand-written homepage footer had no Privacy/Terms links
        doc2 = doc2.replace('>About us</a></p>', '>About us</a> · <a href="/guides/gta-6-map-leonida-places/" style="color:#00e5d2">'
                            'GTA 6 map</a> · <a href="/privacy/" style="color:#00e5d2">Privacy</a> · <a href="/terms/" '
                            'style="color:#00e5d2">Terms</a></p>', 1)
    # Nov 30 (owner: "VISUAL ASSETS AND WEBSITE DESIGN IMPROVEMENTS"): the hero is the owner's skyline illustration
    # (AVIF/WebP, sized, high priority, labelled) instead of the intro clip, which cost ~690 KB on desktop
    hero = ('<div class="hero">' + art_picture("coastal-aerial", "Illustration: an aerial view of a neon coastal city at sunset "
            "with a bay, beach, highway and glowing map pins", "(min-width: 600px) 560px, calc((100vw - 32px) * .67)", eager=True)
            + '<span class="ill">Illustration</span><div class="brand">VICE <b>REPLAY</b></div></div>')
    doc2 = _re.sub(r'<div class="hero">.*?<div class="brand">VICE <b>REPLAY</b></div></div>', lambda m: hero, doc2, count=1, flags=_re.S)
    doc2 = _re.sub(r"<script>\(function\(\)\{var v=document\.querySelector\('\.hero video'\).*?</script>\s*", "", doc2, count=1, flags=_re.S)
    doc2 = doc2.replace('<link rel="preload" as="image" href="/img/hero-poster.webp">', "")
    doc2 = _re.sub(r"background:#0d0717 url\(/img/hero-poster\.webp\)[^;]*;", "background:#0d0717;", doc2, count=1)
    doc2 = _re.sub(r'\s*<style id="vr-hero-art">.*?</style>', "", doc2, flags=_re.S)
    doc2 = doc2.replace("</head>", '<style id="vr-hero-art">.hero picture,.hero img{position:absolute;inset:0;width:100%;height:100%;'
                        'object-fit:cover;object-position:right center}.hero::after{content:"";position:absolute;inset:0;'
                        'background:linear-gradient(90deg,rgba(13,7,23,.55),rgba(13,7,23,0) 60%)}.hero{place-items:center start}'
                        '.hero .brand{z-index:1;margin-left:7%}'
                        '.ill{position:absolute;right:8px;bottom:6px;z-index:2;font:600 11px/1.4 var(--body);color:#e9def7;'
                        'background:rgba(13,7,23,.62);padding:2px 8px;border-radius:999px;letter-spacing:.02em}</style>\n</head>', 1)
    # Nov 30: universal search right under the headline (before the three actions), loaded only when used
    doc2 = _re.sub(r'\s*<div class="vs" role="search">.*?</ul></div>', "", doc2, count=1, flags=_re.S)
    doc2 = _re.sub(r'\s*<style id="vs-css">.*?</style>', "", doc2, flags=_re.S)
    doc2 = _re.sub(r"<!--vs-js-->.*?<!--/vs-js-->", "", doc2, flags=_re.S)
    k = doc2.find("</h1>", doc2.find("<main")) + 5
    doc2 = doc2[:k] + "\n  " + vs_box("en") + doc2[k:]
    doc2 = doc2.replace("</head>", VS_CSS + "\n</head>", 1)
    doc2 = doc2.replace("</main>", "</main><!--vs-js-->" + VS_JS + "<!--/vs-js-->", 1)
    if doc2 != doc:
        open(path, "w").write(doc2)



def add_related():
    """Nov 24 upgrade: a 'Related guides' box with 4 picture cards at the end of every guide (EN + ES), picked by shared
    words in title + description (newest first on ties). Internal links help readers stay and help search engines find
    and rank every page. Rebuilt on each run (old box removed first)."""
    stop = set("gta 6 vi the a an and or of to in on for is it its what how why when where with you your our are be".split()
               + "de el la los las y o en un una que para por con del al es su sus lo".split())
    def words(t):
        return {w for w in _re.findall(r"[a-záéíóúñ0-9]+", t.lower()) if w not in stop and len(w) > 2}
    for items, base, heading in ((GUIDES, "guides", "Related guides"), (GUIDES_ES, "es/guias", "Guías relacionadas")):
        # Dec 23 (upgrade scan round 2 SEO-1): the quick-answers page and the /map/<category>/ pages had no link from any
        # guide (only the hubs and their own language pair). A text row: every guide links the answers page, map-topic
        # guides the category pages (the two map guides already list them). Only pages this build makes.
        lang = "es" if base.startswith("es") else "en"
        ask = ""
        if ANSWERS_LASTMOD:
            ask = (f'<p class="arch"><a href="/{ASK_PAGES[lang]}">Respuestas rápidas</a>: dónde está, cómo se hace y qué '
                   'consola, con fuentes.</p>' if lang == "es" else
                   f'<p class="arch"><a href="/{ASK_PAGES[lang]}">Quick answers</a>: what our Shorts showed, written out '
                   'with sources.</p>')
        cats = _mapv2.category_links(_map_v2_categories(), lang) if MAP_V2 else ""
        info = {s_: (t_, d_, dt_, words(t_ + " " + d_)) for s_, t_, d_, dt_ in items}
        for slug, (title, desc, date, w) in info.items():
            f = os.path.join(SITE, base, slug, "index.html")
            if not os.path.exists(f):
                continue
            # Nov 24 review: shared words paired shoe stores with Game Awards; same topic first, never launch-week archive
            pool = [o for o in info if o != slug and o not in ARCHIVE and o not in CANONICAL and o not in UNPROMOTED]
            # Nov 29: guides of the same content cluster (content/learn/clusters.json) come first, then same topic,
            # then shared words, newest first
            mine = CLUSTERS.get(slug, set())
            ranked = sorted(pool, key=lambda o: (bool(mine & CLUSTERS.get(o, set())), topic(o) == topic(slug),
                                                 len(w & info[o][3]), info[o][2]), reverse=True)[:4]
            cards = "".join(f'<a class="card pic" href="/{base}/{o}/"><img src="/og/t/{o}.webp" width="480" height="252" alt="{html.escape(info[o][0])}" loading="lazy"><span><b>{html.escape(info[o][0])}</b><small>{html.escape(info[o][1])}</small></span></a>' for o in ranked)
            arch = ""
            if slug in ARCHIVE:  # Nov 29 (owner: weakly linked launch-week pages): archive pages link each other too
                sib = [o for o in info if o != slug and o in ARCHIVE and o not in CANONICAL]
                if sib:
                    label = "Más de la semana de lanzamiento" if base.startswith("es") else "More from launch week"
                    arch = (f'<p class="arch"><b>{label}:</b> ' + " · ".join(
                        f'<a href="/{base}/{o}/">{html.escape(info[o][0])}</a>' for o in sib) + "</p>")
            # the archive row sits BEFORE the cards so the box still ends with "</div></div>" (the strip regex relies on it)
            rows = ask + (cats if topic(slug) == "map" and slug not in ("gta-6-map-leonida-places", "mapa-gta-6") else "")
            box = f'<div class="related"><h2>{heading}</h2>{arch}{rows}<div class="cards">{cards}</div></div>'
            doc = open(f).read()
            doc = _re.sub(r'<div class="related">.*?</div></div>', "", doc, flags=_re.S)
            doc = doc.replace("</main>", box + "\n</main>", 1)
            open(f, "w").write(doc)


# Dec 23 (upgrade scan WEB-404-4): GitHub Pages serves ONE /404.html for every missing path, so Spanish visitors (an
# old /es/ link, a not-yet-published /v/<slug>-es/ counted link) got an English dead end. A path under /es/ or ending in
# -es/ shows the Spanish copy and Spanish links instead. Same page and status (404, noindex): no redirect, so missing
# pages stay visible to the monitor and studio.desclinks. Inline like the site's other scripts (no CSP on the site).
NOTFOUND_ES = [("/es/guias/mapa-gta-6/", "🗺️ Mapa de GTA 6: los lugares marcados"),
               ("/es/progreso/", "✅ Tu progreso del mapa"),
               ("/es/guias/gta-6-lanzamiento-en-vivo/", "🔴 Noticias de GTA 6: en vivo"),
               ("/es/guias/", "Todas las guías en español")]
NOTFOUND_JS = ('<script>(function(){var d=document,p=location.pathname;if(!/^\\/es(\\/|$)|-es\\/?$/.test(p))return;'
               'd.documentElement.lang="es";d.title="Página no encontrada · Vice Replay";'
               'd.getElementById("nf-en").hidden=true;d.getElementById("nf-es").hidden=false;'
               'var b=d.querySelector("nav .brand");if(b)b.href="/es/"})()</script>')


def notfound_body(latest, menu="", foot=""):
    """The 404 page body: English (default) + Spanish (shown by NOTFOUND_JS on Spanish paths). `latest` = GUIDES rows.
    Dec 24 (visitor check): the Spanish copy sat under the English menu and above the English footer. `menu` + `foot` =
    the Spanish ones, inside the Spanish block; once the script sets lang="es", CSS alone hides the English pair."""
    item = lambda href, text: f'<a class="item" href="{href}">{html.escape(text)}<span aria-hidden="true">→</span></a>'
    en = "".join(item(f"/guides/{s}/", t) for s, t, _, _ in latest)
    es = "".join(item(h, t) for h, t in NOTFOUND_ES)
    es_nav = f'<nav class="nf-nav" aria-label="Menú"><div class="menu">{menu}</div></nav>' if menu else ""
    es_foot = f'<footer class="nf-foot">{foot}</footer>' if foot else ""
    css = ('<style>html[lang=es] .wrap>nav .menu,html[lang=es] .wrap>footer{display:none}html[lang=es] .wrap>nav{margin-bottom:6px}'
           '</style>' if menu and foot else "")
    return (f"""{css}<div id="nf-en"><h1>This page went <span>off the map</span></h1>
<p class="lede">The link is old or mistyped. Here's what's new on Vice Replay instead.</p>
<div class="btns">{item("/guides/gta-6-launch-live/", "🔴 GTA 6 news: live updates")}{en}{item("/guides/", "All guides")}</div></div>
<div id="nf-es" lang="es" hidden>{es_nav}<h1>Esta página se salió <span>del mapa</span></h1>
<p class="lede">El enlace es viejo o tiene un error. Esto es lo que hay en Vice Replay en español.</p>
<div class="btns">{es}</div>{es_foot}</div>
""" + NOTFOUND_JS)


def write_feeds_404_manifest():
    """Nov 24 upgrades: RSS feeds (EN /feed.xml, ES /es/feed.xml) so readers and aggregators can follow new guides,
    a branded 404 page (GitHub Pages serves /404.html) and a web app manifest (save-to-home-screen icon)."""
    import datetime as _dt
    from email.utils import format_datetime
    def feed(items, path, title, link, lang):
        rows = []
        for slug, ti, desc, date in items[:30]:
            url = f"{DOMAIN}/{'es/guias' if lang == 'es' else 'guides'}/{slug}/"
            when = format_datetime(_dt.datetime.fromisoformat(date + "T12:00:00+00:00"))
            rows.append(f"<item><title>{html.escape(ti)}</title><link>{url}</link><guid>{url}</guid>"
                        f"<pubDate>{when}</pubDate><description>{html.escape(desc)}</description></item>")
        xml = (f'<?xml version="1.0" encoding="UTF-8"?>\n<rss version="2.0"><channel><title>{html.escape(title)}</title>'
               f'<link>{link}</link><description>{html.escape(title)}</description><language>{lang}</language>'
               + "".join(rows) + "</channel></rss>\n")
        os.makedirs(os.path.dirname(os.path.join(SITE, path)) or SITE, exist_ok=True)
        open(os.path.join(SITE, path), "w").write(xml)
    feed(sorted(GUIDES, key=lambda g: g[3], reverse=True), "feed.xml", FEEDS["en"][1], DOMAIN + "/", "en")  # Dec 23 (upgrade scan round 2 SEO-2): same titles as the <link>
    feed(sorted(GUIDES_ES, key=lambda g: g[3], reverse=True), "es/feed.xml", FEEDS["es"][1], DOMAIN + "/es/", "es")
    page("404/", "Page not found · Vice Replay", "This page went off the map.",
         notfound_body(sorted(GUIDES, key=lambda g: g[3], reverse=True)[:6], menu_es("404/"), FOOT_ES))
    d404 = os.path.join(SITE, "404")
    doc = open(os.path.join(d404, "index.html")).read()
    doc = doc.replace('content="index,follow,max-image-preview:large"', 'content="noindex"')
    doc = _re.sub(r'<link rel="canonical"[^>]*>', "", doc)
    open(os.path.join(SITE, "404.html"), "w").write(doc)
    import shutil
    shutil.rmtree(d404, ignore_errors=True)
    # the web app manifests (EN + ES) are written by studio/siteapp.py at the end of the build (Dec 6 companion app)


def one_answer_per_question(items):
    """Dec 24: the same question answered on several pages filled the results with near-copies ("Where is the UFO?" three
    times) and pushed the index past its size budget. The page whose address names the question's topic best answers."""
    import unicodedata
    fold = lambda s: _re.findall(r"[a-z0-9]+", unicodedata.normalize("NFD", s.lower()).encode("ascii", "ignore").decode())
    best = {}
    for i, it in enumerate(items):
        if it[0] == "answer":
            q = fold(it[2])
            fit = len(set(q) & set(fold(it[3].split("#")[0])))
            if fit > best.get(tuple(q), (-1, 0))[0]:
                best[tuple(q)] = (fit, i)
    keep = {i for _, i in best.values()}
    return [it for i, it in enumerate(items) if it[0] != "answer" or i in keep]


def shown_answer(a):
    """Dec 27: the results list shows an answer's first ~170 characters (VS_JS: longer than 180 = cut at the last space, then
    "…"), so the index carries exactly that text and the full answer stays on its page. Six new FAQ pages had pushed the
    file past its 40 KB budget with text nobody was shown."""
    if len(a) <= 180:
        return a
    c = a.rfind(" ", 0, 171)
    return a[:c if c > 0 else 170] + "…"


def new_words(title, words):
    """Jan 1: a place's search words without the ones its title or an earlier word already has ("Vice City" + "Vice City
    Vice City"). The matcher reads word by word and ignores capitals and accents, so every search finds the same."""
    fold = lambda x: _re.findall(r"[a-z0-9$]+", "".join(c for c in _ud.normalize("NFD", x.lower()) if not _ud.combining(c)))
    seen, out = set(fold(title)), []
    for w in words.split():
        if not set(fold(w)) <= seen:
            seen |= set(fold(w))
            out.append(w)
    return " ".join(out)


def write_search_index():
    """Nov 30 (owner: universal search over existing structured data, language-specific, spoiler-safe, free, client-side):
    /js/search-<lang>.json = every indexable guide + map pin + vehicle IN THAT LANGUAGE, as [kind, category, title, url,
    keywords]. Built from GUIDES/GUIDES_ES, site/map-pins.json and site/vehicles.json; nothing is invented. Pins and
    vehicles carry only what the map and tracker already show (names, aliases, region, category: no story text)."""
    src = json.load(open(os.path.join(STUDIO, "site", "map-pins.json")))
    cats = {c["id"]: c for c in src["cats"]}
    vdata = json.load(open(os.path.join(STUDIO, "site", "vehicles.json")))
    strip = lambda x: _re.sub(r"^[^\w¿¡]+", "", x).strip()  # "🗺️ Map & locations" -> "Map & locations"
    cut = [c["phrase"].lower() for c in json.load(open(os.path.join(STUDIO, "content", "learn", "cut-claims.json")))["claims"]
           if c.get("phrase")]
    for lang in ("en", "es"):
        items = []
        for slug, title, desc, _d in (GUIDES if lang == "en" else GUIDES_ES):
            if slug in CANONICAL:
                continue
            items.append(["guide", strip(TOPIC_NAMES[lang][topic(slug)]), title,
                          f"/guides/{slug}/" if lang == "en" else f"/es/guias/{slug}/", desc])
        for slug, path, title, upd, faq in ANSWERS[lang]:  # Dec 6 (owner, companion #6: answers grounded only in
            if slug in CANONICAL or slug in NOTICES:       # verified Vice Replay content, free search-based first);
                continue                                   # pre-launch pages with an update note keep their answers off
            for q, a in faq:
                if not any(c in (q + " " + a).lower() for c in cut):
                    items.append(["answer", title, q, f"/{path}#faq", a, nice_date(upd, lang)])
        for e in ASK_ENTRIES:  # Dec 21: quick answers from our verified public Shorts (studio/answers.py)
            if e["lang"] == lang:
                items.append(["answer", "Respuestas rápidas" if lang == "es" else "Quick answers", e["q"],
                              f"/{ASK_PAGES[lang]}#{e['slug']}", " ".join(e["lines"]), nice_date(e["checked"], lang)])
        map_url = "/guides/gta-6-map-leonida-places/" if lang == "en" else "/es/guias/mapa-gta-6/"
        for p in src["pins"]:
            al = p.get("aliases") or []
            al = al.get(lang, []) if isinstance(al, dict) else al
            if MAP_V2:  # Dec 7: EN + ES names from the location registry, so either language finds the spot
                al = [*al, *_mapv2.search_names(_mapv2.pin_records(_REG).get(p["id"]))]
            items.append(["place" if p["cat"] == "places" else "spot", cats[p["cat"]][lang], p[lang]["t"],
                          f"{map_url}#{p['id']}", new_words(p[lang]["t"], " ".join([p.get("at", ""), *al]))])
        for path in (MAP_CAT_PAGES if MAP_V2 else []):  # Dec 7: the map category pages are findable too
            if path.startswith("es/") == (lang == "es"):
                c = _mapv2.CATEGORY_TEXT[next(k for k in _mapv2.CATEGORY_SLUGS if _mapv2.category_path(k, lang) == path)][lang]
                items.append(["guide", strip(TOPIC_NAMES[lang]["map"]), c["title"], "/" + path, c["desc"]])
        items += _help.search_items(lang)  # Dec 24: console and PC help, each page + its quick answers
        items += _night.search_items(lang)  # Dec 27: the night clock
        prog = "/progress/" if lang == "en" else "/es/progreso/"
        for v in vdata.get("vehicles", []):
            items.append(["vehicle", (v.get("category") or {}).get(lang, ""), v["name"], prog + "#vrme-veh", ""])
        # Dec 30: the guide's title stood in each of its answers again (2 KB of 40 as sent): left empty, load() takes it
        # from the guide's own row
        titles = {it[3]: it[2] for it in items if it[0] == "guide"}
        short = lambda it: "" if titles.get(it[3].split("#")[0]) == it[1] else it[1]
        out = {"v": 1, "lang": lang, "kinds": {"guide": ("Guides" if lang == "en" else "Guías"),
                                                "spot": ("Map spots" if lang == "en" else "Lugares del mapa"),
                                                "place": ("Map places" if lang == "en" else "Zonas del mapa"),
                                                "vehicle": ("Vehicles" if lang == "en" else "Vehículos"),
                                                "answer": ("Answers" if lang == "en" else "Respuestas")},
               "items": [["answer", short(it), it[2], it[3], shown_answer(it[4]), *it[5:]] if it[0] == "answer" else it for it in one_answer_per_question(items)]}
        os.makedirs(os.path.join(SITE, "js"), exist_ok=True)
        with open(os.path.join(SITE, "js", f"search-{lang}.json"), "w") as f:
            json.dump(out, f, ensure_ascii=False, separators=(",", ":"))


add_related()
write_feeds_404_manifest()
write_search_index()

refresh_home()
verification_tags()
try:
    import sys as _sys
    _sys.path.insert(0, STUDIO)
    from studio.site_stale import scan as _stale_scan, freshness as _fresh, dated_claims as _dated, expiring_soon as _soon
    for _pg, _ctx in _stale_scan(SITE):
        print(f"STALE {_pg}: ...{_ctx}...")
    for _w in _fresh(STUDIO):
        print("OLD", _w)
    # Dec 23 (upgrade scan round 2 TB-2 + DH-7): dated window claims ("early 2027") past or near their end, deal guides
    # that expire within a week (report-only, like the lines above)
    for _lvl, _w in _dated(SITE):
        print(_lvl, _w)
    for _w in _soon(STUDIO):
        print("SOON", _w)
except Exception as _e:  # the check must never break a build
    print("stale check skipped:", _e)

GFONTS = '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Anton&family=Montserrat:wght@500;700;800&display=swap">'
SELF_FONTS = ('<link rel="preload" href="/fonts/montserrat-latin.woff2" as="font" type="font/woff2" crossorigin>'
              '<link rel="preload" href="/fonts/anton-latin.woff2" as="font" type="font/woff2" crossorigin>'
              '<link rel="stylesheet" href="/fonts/fonts.css">')


def self_host_fonts():
    """Nov 29 site audit: Google Fonts was the only render-blocking third-party request (mobile LCP 2.7-2.9 s) and sent
    every visitor's IP to Google. Anton + Montserrat (SIL OFL 1.1, licence files shipped next to them) are served from
    /fonts/ instead; same families, weights and unicode ranges (latin + latin-ext), so pages render the same."""
    import shutil
    src = os.path.join(STUDIO, "site", "assets", "fonts")
    dst = os.path.join(SITE, "fonts")
    os.makedirs(dst, exist_ok=True)
    for f in os.listdir(src):
        shutil.copy(os.path.join(src, f), os.path.join(dst, f))
    # Dec 28: the app layer keeps /fonts/ files for good (they never change under one name), so pages load fonts.css under a
    # name made from its content. Older names stay: saved pages still ask for them.
    import hashlib
    css = open(os.path.join(src, "fonts.css"), "rb").read()
    now = f"/fonts/fonts-{hashlib.sha256(css).hexdigest()[:8]}.css"
    open(SITE + now, "wb").write(css)
    n = 0
    for root, _dirs, files in os.walk(SITE):
        if ".git" in root:
            continue
        for f in files:
            if f.endswith(".html"):
                fp = os.path.join(root, f)
                doc = open(fp, encoding="utf-8").read()
                new = _re.sub(r'(<link rel="stylesheet" href=")/fonts/fonts(?:-[0-9a-f]{8})?\.css"', lambda m: m.group(1) + now + '"',
                              doc.replace(GFONTS, SELF_FONTS))
                # Dec 28: the width-matched stand-ins come second, on the hand-made pages too
                new = new.replace('"Anton","Impact"', '"Anton","Anton Fallback","Impact"').replace('"Montserrat",system-ui', '"Montserrat","Montserrat Fallback",system-ui')
                if new != doc:
                    open(fp, "w", encoding="utf-8").write(new)
                    n += 1
    return n


def merchants():
    try:
        return json.load(open(os.environ.get("AFFILIATES_FILE") or os.path.join(STUDIO, "site", "affiliates.json"))).get("merchants", {})
    except (OSError, ValueError):
        return {}


def merchant_link(m, lang, cat):
    """One merchant option for an advisor category, or "" when that merchant is off (Razer until its agreement is
    verified). Razer uses exactly the tracking URL Impact generated; Amazon goes through studio.affiliate (tag)."""
    ms = merchants()
    info = ms.get(m["merchant"]) or {}
    if not info.get("enabled"):
        return ""
    es = lang == "es"
    if m["merchant"] == "amazon":
        exact = m["query"].startswith("http")
        href = amz(m["query"])
        label = m.get("label_es" if es else "label_en") or (("Ver en Amazon" if es else "See it on Amazon") if exact else ("Buscar en Amazon" if es else "Search on Amazon"))
    else:
        if m["merchant"] == "razer":  # owner Nov 30: on only while every activation check passes (auto-off otherwise)
            from studio import affiliate
            if not affiliate.razer_gate(info)[0]:
                return ""
            key = m.get("link_key")
            href = info["links"][key]["url"] if key and affiliate.razer_link_ok(key, info) else info.get("tracking_url")
        elif m["merchant"] == "gamestop":  # prepared Nov 30; only approved, network-made product links (never generic)
            from studio import affiliate
            key = m.get("link_key")
            if not (affiliate.gamestop_gate(info)[0] and key and affiliate.gamestop_link_ok(key, info)):
                return ""
            href = info["links"][key]["url"]
        else:
            href = info.get("tracking_url")
        label = m.get("label_es" if es else "label_en") or info.get("name", m["merchant"])
        if not href:
            return ""
    return (f'<a class="item" href="{html.escape(href)}" target="_blank" rel="sponsored noopener noreferrer" '
            f'data-merchant="{m["merchant"]}" data-cat="{cat}">{html.escape(label)}<span aria-hidden="true">→</span></a>')


def advisor_html(lang="en"):
    """Nov 29 (owner: "free gaming-storage and accessories finder"): console picker, storage rules from the console
    makers' support pages, a storage calculator and merchant-neutral accessory categories. Static HTML first (works and
    is indexable without JavaScript); /js/gear-advisor.js adds the picker and the calculator. No Rockstar imagery."""
    d = json.load(open(os.path.join(STUDIO, "site", "gear-advisor.json")))
    es = lang == "es"
    L = "es" if es else "en"
    ms = merchants()
    on = [m for m in ms.values() if m.get("enabled")]
    lead = ("Divulgación de afiliados: " if es else "Affiliate disclosure: ")
    generic = ("Vice Replay puede ganar una comisión por compras que cumplan los requisitos hechas con nuestros enlaces. No sube tu precio. "
               if es else "Vice Replay may earn a commission from qualifying purchases through our links. This does not increase your purchase price. ")
    # each merchant's own required wording once (Amazon's exact sentence; Razer's matches the general one, so it isn't repeated)
    disc = " ".join(dict.fromkeys(t for t in (m.get("disclosure_es" if es else "disclosure_en", "").strip() for m in on)
                                  if t and t not in generic))
    src = d["sources"]
    btns = "".join(f'<button type="button" class="vrpick" data-pick="{p["id"]}" aria-pressed="false">{html.escape(p[L])}</button>'
                   for p in d["platforms"])
    panels = ""
    for p in d["platforms"]:
        pts = "".join(f"<li>{x}</li>" for x in p[f"{L}_points"])
        links = ", ".join(f'<a href="{src[k][1]}" target="_blank" rel="noopener">{html.escape(src[k][0])}</a>' for k in p["src"])
        panels += (f'<div class="vrpanel" data-panel="{p["id"]}"><h3>{html.escape(p[L])}</h3><ul class="list">{pts}</ul>'
                   + (f'<p class="sources">{"Fuente" if es else "Source"}: {links} ({"revisado" if es else "checked"} {d["checked"]})</p>' if links else "")
                   + "</div>")
    opts = "".join(f'<option value="{p["id"]}">{html.escape(p[L])}</option>' for p in d["platforms"])
    lab = (("Consola o plataforma", "Espacio libre ahora (GB)", "Lo que quieres descargar ahora (GB, míralo en la tienda)",
            "Otros juegos que todavía tienes que descargar", "Tamaño medio de cada descarga (GB)", "Espacio extra que quieres dejar libre (GB)") if es else
           ("Console or platform", "Free space now (GB)", "What you want to download now (GB, as shown on the store page)",
            "Additional games you still need to download", "Average size of each download (GB)", "Extra free space you want to keep (GB)"))
    ids = ("vr-calc-platform", "vr-free", "vr-game", "vr-n", "vr-avg", "vr-keep")
    fields = f'<label for="{ids[0]}">{lab[0]}</label><select id="{ids[0]}"><option value="">—</option>{opts}</select>'
    fields += "".join(f'<label for="{i}">{t}</label><input id="{i}" type="number" inputmode="decimal" min="0" max="100000" step="1">'
                      for i, t in zip(ids[1:], lab[1:]))
    # Jan 1 2027: "other games you want to keep" counted installed games twice (free space already leaves them out) and sent
    # people with enough room to a 1 TB drive. Only downloads still to come count now.
    hint = ("No incluyas los juegos ya instalados: tu espacio libre ya los descuenta. ¿Es una actualización? Escribe lo que falta por descargar, no todo el juego."
            if es else "Leave out installed games: your free space already accounts for them. Is it an update? Type the download that's left, not the whole game.")
    fields = f'<p class="fine" id="vr-calc-hint">{hint}</p>' + fields.replace('id="vr-n" ', 'id="vr-n" aria-describedby="vr-calc-hint" ')
    fields += (f'<div id="vr-freeable-row" hidden><label for="vr-freeable">{"¿Cuánto puedes liberar borrando o moviendo juegos? (GB)" if es else "How much can you free by deleting or moving games? (GB)"}</label>'
               '<input id="vr-freeable" type="number" inputmode="decimal" min="0" max="100000" step="1"></div>')
    assume = ("Cómo calcula: lo que descargas ahora + (otras descargas × su tamaño medio) + espacio extra, menos tu espacio libre. Instalar puede pedir algo más de espacio que el tamaño final. Para ir a lo seguro "
              "contamos 1 TB como 931 GB (los fabricantes cuentan 1 TB = 1.000 GB y algunos sistemas muestran menos). Solo "
              "sugerimos un tamaño de disco donde el fabricante de la consola publica un máximo (PS5: 8 TB). Los juegos crecen con "
              "las actualizaciones, así que deja margen. El tamaño de GTA 6 depende de la consola: PlayStation pide liberar al menos "
              "212 GB en una PS5 (también PS5 Pro) y los datos de la tienda de Xbox indican unos 210 GB en Xbox Series X|S "
              "(revisado el 6 de diciembre de 2026). Escribe el que muestre la tienda de tu consola. Nada de lo que escribes sale "
              "de tu navegador." if es else
              "How it works: this download + (other downloads × their average size) + extra space, minus your free space. Installing can need a bit more room than the final size. To be safe we count "
              "1 TB as 931 GB (drive makers count 1 TB = 1,000 GB and some systems show less). We only suggest a drive size where "
              "the console maker publishes a maximum (PS5: 8 TB). Games grow with updates, so leave headroom. GTA 6's size depends "
              "on the console: PlayStation says to clear at least 212 GB on a PS5 (PS5 Pro too), and the Xbox Store's listing "
              "data shows about 210 GB on Xbox Series X|S (read December 6, 2026). Type the size your console's store shows. "
              "Nothing you type leaves your browser.")
    cards = ""
    for c in d["categories"]:
        t = c[L]
        mlinks = "".join(merchant_link(m, lang, c["id"]) for m in c["merchants"])
        cards += (f'<div class="vrcat" id="vr-cat-{c["id"]}" data-platforms="{" ".join(c["platforms"])}"><h3>{html.escape(t["name"])}</h3><p>{html.escape(t["why"])}</p>'
                  f'<ul class="list"><li><b>{"A favor" if es else "Pros"}:</b> {html.escape(t["pros"])}</li>'
                  f'<li><b>{"En contra" if es else "Cons"}:</b> {html.escape(t["cons"])}</li>'
                  f'<li><b>{"Para quién" if es else "Who it suits"}:</b> {html.escape(t["who"])}</li>'
                  f'<li><b>{"¿Probado por nosotros?" if es else "Tested by us?"}</b> {"No: información del fabricante y de la tienda" if es else "No: maker and store information"}</li></ul>'
                  + (f'<div class="btns">{mlinks}</div>' if mlinks else "") + "</div>")
    t = {"fill": ("Escribe tu espacio libre y el tamaño de la descarga." if es else "Enter your free space and the download size."),
         "bad": ("Revisa los números: usa 0 o más, y juegos enteros." if es else "Check the numbers: use 0 or more, and whole games."),
         "pair": ("Para las otras descargas hacen falta los dos datos: cuántas son y cuánto pesa cada una." if es else
                  "Other downloads need both numbers: how many, and the size of each."),
         "enough": ("Te alcanza: te sobrarían unos {left} GB. No necesitas comprar nada." if es else
                    "It fits: about {left} GB to spare. You don't need to buy anything."),
         "exactkept": ("Cabe justo, y te quedan los {keep} GB que quieres dejar libres." if es else "It fits, and leaves exactly the {keep} GB you want to keep free."),
         "exact": ("Cabe justo, sin margen. Libera un poco antes de instalar." if es else "It fits exactly, with nothing to spare. Free a little before you install."),
         "kept": ("Aparte quedan los {keep} GB que quieres dejar libres." if es else "That's on top of the {keep} GB you keep free."),
         "free": ("Te faltan unos {need} GB. Primero lo gratis: borra o mueve juegos que no uses y escribe abajo cuánto liberas." if es else
                  "You're about {need} GB short. Try free first: delete or move games you don't play, then type below how much that frees."),
         "freeok": ("Te faltan unos {need} GB y con lo que liberas alcanza. No necesitas comprar nada." if es else
                    "You're about {need} GB short, and what you can free covers it. You don't need to buy anything."),
         "fix": "/es/guias/espacio-gta-6/#1-mira-qué-ocupa-espacio" if es else "/guides/gta-6-storage/#free-fix-1-check-what-s-using-space",
         "fixlabel": ("Ver los arreglos gratis, paso a paso" if es else "See the free fixes, step by step"),
         "buy": ("Te faltan unos {need} GB y aun liberando eso quedan unos {still} GB por cubrir." if es else
                 "You're about {need} GB short, and about {still} GB is still missing after what you can free."),
         "pick": ("Elige tu consola para ver qué almacenamiento le sirve." if es else "Pick your console to see which storage works with it."),
         "compare": ("Comparar el almacenamiento que le sirve" if es else "Compare storage that works with it"),
         "size": ("Con tus números, un disco de {tb} TB lo cubre." if es else "By your numbers, a {tb} TB drive covers it."),
         "nomax": ("Revisa en la web del fabricante qué tamaños funcionan con tu equipo." if es else
                   "Check the maker's site for which drive sizes work with your system."),
         "toobig": ("Es más de lo que cabe en una sola unidad compatible: borra algo o usa varias." if es else
                    "That's more than one supported drive holds: free up space or plan for more than one."),
         "note": {"ps5": ("Para JUGAR juegos de PS5 desde ahí, tiene que ser un SSD M.2; el USB solo los guarda." if es else
                          "To PLAY PS5 games from it, it has to be an M.2 SSD; USB only stores them."),
                  "ps5pro": ("Para JUGAR juegos de PS5 desde ahí, tiene que ser un SSD M.2; el USB solo los guarda." if es else
                             "To PLAY PS5 games from it, it has to be an M.2 SSD; USB only stores them."),
                  "xsx": ("Para juegos optimizados para Series X|S: tarjeta de expansión, no USB." if es else
                          "For games optimized for Series X|S: a Storage Expansion Card, not USB."),
                  "xss": ("Para juegos optimizados para Series X|S: tarjeta de expansión, no USB." if es else
                          "For games optimized for Series X|S: a Storage Expansion Card, not USB."),
                  "pc": ("Mira qué conexiones libres tiene tu PC." if es else "Check which drive connections your PC has free.")}}
    data = json.dumps({"lang": L, "t": t, "platforms": [{"id": p["id"], "max_tb": p["max_tb"], "cat": next(
        (c["id"] for c in d["categories"] if c["id"].startswith("storage") and p["id"] in c["platforms"]), None)} for p in d["platforms"]]},
                      ensure_ascii=False).replace("</", "<\\/")
    # Dec 7 live audit: /gear/ keeps a hand-made inline-styled menu (links 23 px tall on phones); this rule, shipped with
    # the advisor block the builder already owns, lifts them to 32 px without editing the hand-made page.
    style = ('<style>nav[aria-label=Menu]>a{display:inline-flex;align-items:center;min-height:32px}'
             '#vr-advisor .vrplat{display:flex;flex-wrap:wrap;gap:8px;margin:10px 0}#vr-advisor .vrpick{min-height:44px;padding:8px 14px;'
             'border-radius:999px;border:1px solid var(--line);background:var(--panel-2);color:var(--fg);font:700 15px var(--body);cursor:pointer}'
             '#vr-advisor .vrpick[aria-pressed=true]{background:#d6006f;border-color:#d6006f}#vr-advisor .vrlinkbtn{background:none;border:0;color:var(--cyan);'
             'font:600 14px var(--body);text-decoration:underline;cursor:pointer;min-height:44px}#vr-calc{display:grid;gap:6px;max-width:460px;margin:8px 0}'
             '#vr-calc input,#vr-calc select{min-height:44px;font:16px var(--body);padding:8px;border-radius:8px;border:1px solid var(--line);'
             'background:var(--panel);color:var(--fg)}#vr-calc-out{font-weight:700;color:var(--cyan);margin:8px 0 4px}'
             '#vr-advisor .vrcat,#vr-advisor .vrpanel{border:1px solid var(--line);border-radius:12px;padding:12px 14px;margin:10px 0;background:var(--panel)}'
             '#vr-advisor h3{margin:0 0 6px}</style>')
    h = (("Asesor de almacenamiento y accesorios", "Elige tu consola", "Ver todo", "Calculadora de espacio", "Accesorios que encajan con tu consola")
         if es else ("Storage & accessory advisor", "Pick your console", "Show all", "Storage calculator", "Accessories that fit your console"))
    return ("<!--ADVISOR-->" + style + f'<section class="group" id="vr-advisor"><h2>{h[0]}</h2>'
            + f'<p class="fine">{lead}{generic}{html.escape(disc)}</p>'
            + f'<p><b>{h[1]}:</b></p><div class="vrplat" role="group" aria-label="{h[1]}">{btns}'
            + f'<button type="button" class="vrlinkbtn" data-showall>{h[2]}</button></div>' + panels
            + f'<h3>{h[3]}</h3><form id="vr-calc">{fields}</form><p id="vr-calc-out" aria-live="polite"></p><p id="vr-calc-next"></p>'
            + f'<noscript><p class="fine">{"La calculadora necesita JavaScript; puedes hacer la misma cuenta a mano:" if es else "The calculator needs JavaScript; you can do the same sum by hand:"}</p></noscript>'
            + f'<p class="fine">{assume}</p><h3>{h[4]}</h3>{cards}</section>'
            + f'<script type="application/json" id="vr-advisor-data">{data}</script><script src="/js/gear-advisor.js" defer></script>'
            + "<!--/ADVISOR-->")


def install_advisor():
    """Put the advisor into the two existing gear pages (both already carry affiliate links: no new affiliate page)."""
    import shutil
    os.makedirs(os.path.join(SITE, "js"), exist_ok=True)
    shutil.copy(os.path.join(STUDIO, "site", "assets", "gear-advisor.js"), os.path.join(SITE, "js", "gear-advisor.js"))
    done = []
    for rel, lang, anchor in (("gear/index.html", "en", 'id="disclosure-top">'), ("es/equipo/index.html", "es", '<p class="lede">')):
        fp = os.path.join(SITE, rel)
        if not os.path.exists(fp):
            continue
        doc = open(fp, encoding="utf-8").read()
        block = advisor_html(lang)
        if "<!--ADVISOR-->" in doc:
            doc = _re.sub(r"<!--ADVISOR-->.*?<!--/ADVISOR-->", lambda m: block, doc, count=1, flags=_re.S)
        else:
            i = doc.find(anchor)
            if i < 0:
                continue
            j = doc.find("</p>", i) + 4
            doc = doc[:j] + block + doc[j:]
        open(fp, "w", encoding="utf-8").write(doc)
        done.append(rel)
    return done


GIFT_T = {
    "en": {"h": "Gift finder: what fits their console", "intro": "Answer a few questions; only gifts that work on that console show up.",
           "platform": "Their console", "budget": "Budget (maker's list price)", "owns": "Do they already have GTA 6?",
           "category": "Kind of gift", "form": "Physical or digital", "show": "Show gifts",
           "dims": {"platform": {"ps5": "PS5", "ps5pro": "PS5 Pro", "xsx": "Xbox Series X", "xss": "Xbox Series S", "unknown": "Not sure"},
                    "budget": {"any": "Any", "under50": "Under $50", "under100": "Under $100", "over100": "$100 and up"},
                    "owns": {"no": "No / not sure", "yes": "Yes"},
                    "category": {"any": "Anything", "game": "The game", "controller": "Controller", "headset": "Headset", "storage": "Storage",
                                 "remote": "Play on another screen", "charging": "Charging", "giftcard": "Gift card", "merch": "Official merch"},
                    "form": {"any": "Either", "physical": "Physical (to wrap)", "digital": "Digital"}},
           "works": "Works with", "found": "{n} gift(s) fit these answers.", "none": "Nothing fits all of these answers: try Any for budget or kind.",
           "unknown": "<b>Not sure which console?</b> PS5 and Xbox gifts don't work on each other. Check the console's name on its front, "
                      "or ask someone in the house. Until then, only gifts that work anywhere are shown.",
           "budget_note": "Budget uses the maker's own list price where we could read it on the maker's page (dated); gifts without one "
                          "show only under Any. It's a size class, not an offer: store prices change, so check the current price on the store's page.",
           "plat": {"ps5": "PS5", "ps5pro": "PS5 Pro", "xsx": "Series X", "xss": "Series S", "any": "any console"},
           "disc": "Amazon and Razer links here are affiliate links: as an Amazon Associate I earn from qualifying purchases. Gift-card and merch links are official pages, not affiliate links. Nothing here was tested by us."},
    "es": {"h": "Buscador de regalos: lo que sirve en su consola", "intro": "Responde unas preguntas y solo verás regalos que funcionan en esa consola.",
           "platform": "Su consola", "budget": "Presupuesto (precio de lista del fabricante)", "owns": "¿Ya tiene GTA 6?",
           "category": "Tipo de regalo", "form": "Físico o digital", "show": "Ver regalos",
           "dims": {"platform": {"ps5": "PS5", "ps5pro": "PS5 Pro", "xsx": "Xbox Series X", "xss": "Xbox Series S", "unknown": "No sé"},
                    "budget": {"any": "Cualquiera", "under50": "Menos de 50 dólares", "under100": "Menos de 100 dólares", "over100": "100 dólares o más"},
                    "owns": {"no": "No / no sé", "yes": "Sí"},
                    "category": {"any": "Lo que sea", "game": "El juego", "controller": "Control o mando", "headset": "Audífonos", "storage": "Almacenamiento",
                                 "remote": "Jugar en otra pantalla", "charging": "Carga", "giftcard": "Tarjeta de regalo", "merch": "Productos oficiales"},
                    "form": {"any": "Cualquiera", "physical": "Físico (para envolver)", "digital": "Digital"}},
           "works": "Funciona con", "found": "{n} regalo(s) encajan con tus respuestas.", "none": "Nada encaja con todas tus respuestas: prueba «Cualquiera» en presupuesto o tipo.",
           "unknown": "<b>¿No sabes qué consola tiene?</b> Los regalos de PS5 y de Xbox no sirven en la otra. Mira el nombre en el frente de la "
                      "consola o pregúntale a alguien de la casa. Mientras tanto, solo verás regalos que sirven con cualquier consola.",
           "budget_note": "El presupuesto usa el precio de lista del fabricante cuando pudimos leerlo en su propia página (con fecha); los regalos sin "
                          "ese dato solo salen en «Cualquiera». Es una referencia, no una oferta: los precios de las tiendas cambian, revisa el precio actual en la tienda.",
           "plat": {"ps5": "PS5", "ps5pro": "PS5 Pro", "xsx": "Series X", "xss": "Series S", "any": "cualquier consola"},
           "disc": "Los enlaces de Amazon y Razer son de afiliado: como afiliado de Amazon, gano una comisión por las compras que cumplen los requisitos. Los enlaces de tarjetas de regalo y de productos oficiales son páginas oficiales, no de afiliado. No probamos estos productos nosotros."}}


def giftfinder_html(lang="en", razer=False):
    """Owner Dec 2 (Christmas campaign #3): bilingual gift finder. Every card is in the HTML (works without JavaScript);
    /js/gift-finder.js shows only the precomputed matches (studio/giftfinder.py, tested). No prices, no images."""
    import itertools
    from studio import giftfinder as gf
    T, es = GIFT_T[lang], lang == "es"
    data = gf.load()
    items = sorted(data["items"], key=lambda it: (it.get("rank", 50), it["id"]))
    order = ["platform", "budget", "owns", "category", "form"]
    dims = {"platform": list(gf.PLATFORMS), "budget": list(gf.BUDGETS), "owns": list(gf.OWNS),
            "category": list(gf.CATEGORIES), "form": list(gf.FORMS)}
    ids = [it["id"] for it in items]
    pos = {i: n for n, i in enumerate(ids)}
    table = [",".join(str(pos[i]) for i in [it["id"] for it in gf.recommend(items, *combo)])
             for combo in itertools.product(*(dims[d] for d in order))]
    fields = []
    for d in ("platform", "budget", "owns", "form"):
        opts = "".join(f'<label class="vrgopt"><input type="radio" name="{d}" value="{v}"{" checked" if n == 0 else ""}> '
                       f'{html.escape(T["dims"][d][v])}</label>' for n, v in enumerate(dims[d]))
        fields.append(f'<fieldset class="vrgf"><legend>{T[d]}</legend>{opts}</fieldset>')
    cat_opts = "".join(f'<option value="{v}">{html.escape(T["dims"]["category"][v])}</option>' for v in dims["category"])
    fields.insert(3, f'<p class="vrgf"><label for="vr-gift-cat"><b>{T["category"]}</b></label><br>'
                     f'<select id="vr-gift-cat" name="category">{cat_opts}</select></p>')
    cards = []
    # Dec 22 (audit WEB-4): the pointer to the gear page's Razer link only while that link can show there (gate open);
    # a closed gate takes the link off /gear/, and the pointer would lead to nothing
    from studio import affiliate as _aff
    razer_live = bool(merchants().get("razer", {}).get("enabled")) and _aff.razer_gate(merchants().get("razer", {}))[0]
    for it in items:
        t = it[lang]
        plats = ", ".join(T["plat"][p] for p in it["platforms"])
        links = "".join((merchant_link({"merchant": l["merchant"], "query": l["url"], "label_en": l.get("label_en"), "label_es": l.get("label_es")}, lang, it["category"])
                         if razer or l["merchant"] != "razer" else  # Razer links only on /gear/ + /es/equipo/ (owner Nov 30)
                         f'<a class="item" href="{"/es/equipo/" if es else "/gear/"}#vr-advisor">{"Enlace de Razer en nuestra página de equipo" if es else "Razer link on our gear page"}<span aria-hidden="true">→</span></a>'
                         if razer_live else "")
                        if l["merchant"] != "official" else
                        f'<a class="item" href="{html.escape(l["url"])}" target="_blank" rel="noopener">{html.escape(l["label_es" if es else "label_en"])}<span aria-hidden="true">→</span></a>'
                        for l in it.get("links") or [])
        note = f'<br><small>{html.escape(t["note"])}</small>' if t.get("note") else ""
        cards.append(f'<li class="vrgcard" data-gift="{it["id"]}"><h3>{html.escape(t["name"])}</h3>'
                     f'<p>{html.escape(t["why"])}{note}</p><p class="meta">{T["works"]}: {plats}</p>'
                     f'<div class="btns">{links}</div></li>')
    payload = json.dumps({"order": order, "dims": dims, "ids": ids, "table": table,
                          "t": {"found": T["found"], "none": T["none"]}}, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    style = ('<style>#vr-gifts .vrgf{border:1px solid var(--line);border-radius:12px;padding:10px 12px;margin:8px 0}'
             '#vr-gifts legend{font-weight:700;padding:0 4px}#vr-gifts .vrgopt{display:inline-flex;align-items:center;gap:6px;'
             'min-height:44px;margin:2px 12px 2px 0}#vr-gifts select{min-height:44px;font-size:16px;max-width:100%}'
             '#vr-gifts .vrgcards{list-style:none;padding:0;margin:10px 0}#vr-gifts .vrgcard{border:1px solid var(--line);'
             'border-radius:12px;padding:12px 14px;margin:10px 0;background:var(--panel)}#vr-gifts .vrgcard h3{margin:0 0 4px}'
             '#vr-gifts #vr-gift-form button{display:none}#vr-gifts:not(.js) #vr-gift-form{display:none}'
             '#vr-gifts .vrgnote{border-left:3px solid #2e8b57;padding:6px 10px}</style>')
    return ("<!--GIFTS-->" + style
            + f'<section id="vr-gifts" aria-labelledby="vr-gifts-h"><h2 id="vr-gifts-h">{T["h"]}</h2>'
            + f'<p class="fine">{T["disc"]}</p><p>{T["intro"]}</p>'
            + f'<form id="vr-gift-form">{"".join(fields)}<button type="submit">{T["show"]}</button></form>'
            + f'<p class="vrgnote" id="vr-gift-unknown" hidden>{T["unknown"]}</p>'
            + f'<p id="vr-gift-count" role="status" aria-live="polite"></p>'
            + f'<ul class="vrgcards" id="vr-gift-results">{"".join(cards)}</ul>'
            + f'<p class="fine">{T["budget_note"]}</p></section>'
            + f'<script type="application/json" id="vr-gifts-data">{payload}</script><script src="/js/gift-finder.js" defer></script>'
            + "<!--/GIFTS-->")


def install_giftfinder():
    """Owner Dec 2 Christmas campaign: the gift finder goes on two pages that ALREADY carry affiliate links (licensing
    baseline in rights/licensing-requests.json): the English gift guide and /es/equipo/. No new affiliate page."""
    import shutil
    from studio import giftfinder as gf
    probs = gf.problems(gf.load())
    if probs:
        raise SystemExit("gift finder data problems: " + "; ".join(probs))
    os.makedirs(os.path.join(SITE, "js"), exist_ok=True)
    shutil.copy(os.path.join(STUDIO, "site", "assets", "gift-finder.js"), os.path.join(SITE, "js", "gift-finder.js"))
    done = []
    for rel, lang, anchor in (("guides/gta-6-gift-guide/index.html", "en", '<p class="lede">'),
                              ("es/equipo/index.html", "es", '<!--/ADVISOR-->')):
        fp = os.path.join(SITE, rel)
        if not os.path.exists(fp):
            continue
        doc = open(fp, encoding="utf-8").read()
        block = giftfinder_html(lang, razer=rel.startswith(("gear/", "es/equipo/")))
        if "<!--GIFTS-->" in doc:
            doc = _re.sub(r"<!--GIFTS-->.*?<!--/GIFTS-->", lambda m: block, doc, count=1, flags=_re.S)
        else:
            i = doc.find(anchor)
            if i < 0:
                continue
            j = (doc.find("</p>", i) + 4) if anchor.startswith("<p") else i + len(anchor)
            doc = doc[:j] + block + doc[j:]
        open(fp, "w", encoding="utf-8").write(doc)
        done.append(rel)
    return done


HOLIDAY_LINK_PAGES = {  # Christmas 2026 (owner Dec 2, phase 2 #1): internal links from the closest buying guides
    "en": ("gear/index.html", "guides/gta-6-ps5-pro-worth-it/index.html", "guides/gta-6-storage/index.html",
           "guides/gta-6-best-ssd/index.html", "guides/gta-6-xbox-storage-size/index.html", "index.html"),
    "es": ("es/guias/ps5-pro-gta-6-vale-la-pena/index.html", "es/guias/espacio-gta-6/index.html",
           "es/guias/mejor-ssd-gta-6/index.html", "es/guias/gta-6-xbox-almacenamiento/index.html", "es/index.html")}


def install_holiday_links():
    """One seasonal line under the opening paragraph that points to the gift finder (removed with the season:
    SEASON_NAV empty after Jan 3 means no line). Internal links only; no new affiliate links."""
    done = []
    for lang, pages in HOLIDAY_LINK_PAGES.items():
        if lang == "es":
            line = ('<p class="box" style="margin:12px 0"><b>🎮 ¿Consola nueva, dinero de regalo o un regalo por comprar?</b> '
                    '<a href="/es/guias/regalos-gta-6/">Qué configurar primero</a> y <a href="/es/equipo/#vr-gifts">buscador de regalos</a>: '
                    'solo lo que sirve en cada consola.</p>')
        else:
            line = ('<p class="box" style="margin:12px 0"><b>🎮 New console, gift money or a gift to buy?</b> '
                    '<a href="/guides/gta-6-gift-guide/">What to set up first</a>, and a <a href="/guides/gta-6-gift-guide/#vr-gifts">gift finder</a> '
                    'that shows only what fits each console.</p>')
        block = ("<!--XMAS-->" + line + "<!--/XMAS-->") if SEASON_NAV[lang] else ""
        for rel in pages:
            fp = os.path.join(SITE, rel)
            if not os.path.exists(fp):
                continue
            doc = open(fp, encoding="utf-8").read()
            if "<!--XMAS-->" in doc:
                new = _re.sub(r"<!--XMAS-->.*?<!--/XMAS-->", lambda m: block, doc, count=1, flags=_re.S)
            else:
                anchor = next((a for a in ('<p class="lede">', 'id="disclosure-top">', "</h1>") if a in doc), None)
                if not anchor or not block:
                    continue
                i = doc.find(anchor)
                j = (doc.find("</p>", i) + 4) if anchor.startswith("<p") or "disclosure" in anchor else i + len(anchor)
                new = doc[:j] + block + doc[j:]
            if new != doc:
                open(fp, "w", encoding="utf-8").write(new)
                done.append(rel)
    return done


def plain_thumbs_on_shop_pages():
    """Nov 29 (owner: replace unclear commercial-use assets): on pages with affiliate links, a related-guide thumbnail
    built on a Rockstar screenshot is swapped for the same card on our own illustration (og/t/o-<slug>.webp). The
    guide's own card and its other appearances are unchanged."""
    shop = _shop_pages()
    shop_slugs = {p.rstrip("/").split("/")[-1] for p in shop}
    titles = {s_: t_ for s_, t_, *_ in list(GUIDES) + list(GUIDES_ES)}
    made, swapped = set(), 0
    for rel in shop:
        f = os.path.join(SITE, rel.strip("/"), "index.html") if rel != "/" else os.path.join(SITE, "index.html")
        if not os.path.exists(f):
            continue
        doc = open(f, encoding="utf-8").read()
        def repl(m):
            nonlocal swapped
            slug = m.group(1)
            if slug in shop_slugs or slug.startswith("o-") or slug not in titles:
                return m.group(0)
            if slug not in made:
                l1, l2, _shot = CARDS.get(slug, (titles[slug].split(":")[0][:28], "", None))
                card("o-" + slug, l1, l2 or "On replay", None, bg=shop_bg(slug))
                made.add(slug)
            swapped += 1
            return f'/og/t/o-{slug}.webp'
        new = _re.sub(r"/og/t/([a-z0-9-]+)\.webp", repl, doc)
        if new != doc:
            open(f, "w", encoding="utf-8").write(new)
    return swapped, len(made)


# Dec 8 (owner, "AMAZON ASSOCIATES — MONETIZATION RECOVERY"): the live audit found the first affiliate link 2.8-9.8 phone
# screens down on every buying guide (0 above the fold). Each storage/gear page now answers its purchase question right
# under the opening paragraph: the requirement in one line (summarized from the page's own sourced sections), the one
# listing the page already recommends, the disclosure FIRST, and the free route where the page has one. Rules: only
# pages on the licensing baseline (rights/licensing-requests.json), only products already linked on that page (the build
# stops otherwise), direct amazon.com links, no prices, no new imagery (these pages use our own graphics).
QP_DISC = {"en": "Affiliate link: as an Amazon Associate I earn from qualifying purchases, at no extra cost to you. We haven't tested these products; check compatibility with your console before you buy.",
           "es": "Enlace de afiliado: como afiliado de Amazon, gano una comisión por las compras que cumplen los requisitos, sin costo extra para ti. No hemos probado estos productos; revisa la compatibilidad con tu consola antes de comprar."}
# Dec 28 (owner "I need sells", checked plan): the first SSD button carried no seller warning (it sat ~7 phone screens lower).
# Last read of that listing is still Dec 6; Dec 24 Amazon answered with its bot check, so today's offer is unknown.
QP_SELLER = {"en": "Check who sells it: when we last looked (December 6), another seller had this offer at a much higher price.",
             "es": "Revisa quién lo vende: la última vez que lo vimos (6 de diciembre), otro vendedor lo vendía a un precio mucho más alto."}
QP_SSD = "B0BHJGV9WR"; QP_XBOX = "B0H8YDQQKW"; QP_DS = "B0FY6Y9WZT"; QP_XCTL = "B0F1J1JTKP"; QP_PULSE = "B0HNMCHPBB"; QP_XHS = "B0DH689JGY"
QUICK_PICKS = {
    "guides/gta-6-best-ssd/": ("en", "lede", "Quick answer",
        "Any PS5 (original, Slim or Pro) takes an <b>M.2 NVMe SSD, PCIe Gen4, with a heatsink</b> (Sony allows 250 GB to 8 TB). 1 TB fits GTA 6 plus a few big games; 2 TB fits a full library.",
        [(QP_SSD, "Samsung 990 PRO with Heatsink 1 TB (Samsung lists it as PS5-compatible)", QP_SELLER["en"])],
        'Xbox Series X|S? Only an official Storage Expansion Card runs games: <a href="/guides/gta-6-xbox-storage-size/">Xbox storage guide</a>. Not sure? <a href="/gear/#ps5">Storage advisor</a>.'),
    "guides/gta-6-storage/": ("en", "lede", "Quick answer",
        "Try the free fixes below first (check what's using space, delete games you can download again, clear captures). Still full? <b>PS5:</b> an M.2 NVMe SSD (PCIe Gen4) with a heatsink. <b>Xbox Series X|S:</b> an official Storage Expansion Card (a USB drive stores games but can't play them).",
        [(QP_SSD, "PS5: Samsung 990 PRO with Heatsink 1 TB (Samsung lists it as PS5-compatible)", QP_SELLER["en"]),
         (QP_XBOX, "Xbox Series X|S: SanDisk Optimus GX C50 2 TB expansion card (officially licensed)")],
        'Not sure which fits your console? <a href="/gear/#vr-advisor">Storage advisor</a>.'),
    "guides/gta-6-xbox-storage-size/": ("en", "lede", "Quick answer",
        "On Xbox Series X|S, the only add-on that runs GTA 6 like the internal drive is an <b>official Storage Expansion Card</b> (\"officially licensed\" or the Designed for Xbox badge). Skip M.2-to-CFexpress adapters. Free space first: see below.",
        [(QP_XBOX, "SanDisk Optimus GX C50 2 TB (officially licensed for Xbox Series X|S)")],
        'On PS5? <a href="/guides/gta-6-best-ssd/">Best SSD for GTA 6</a>.'),
    "guides/gta-6-ps5-pro-worth-it/": ("en", "verdict", "Keeping your PS5? The upgrade that fixes a real problem",
        "GTA 6 targets 30 FPS on every console. If your console is full, <b>that's</b> the problem worth fixing: free fixes first, then an M.2 NVMe SSD (PCIe Gen4) with a heatsink, Sony's rule for every PS5.",
        [(QP_SSD, "Samsung 990 PRO with Heatsink 1 TB (Samsung lists it as PS5-compatible)", QP_SELLER["en"])],
        '<a href="#keeping-your-ps5-what-s-worth-buying-and-what-isn-t">What else is (and isn\'t) worth buying ↓</a>'),  # Dec 23 (upgrade scan round 2 SEO-3): the h2's new id (was ...what-x27-s...isn-x27-t)
    "gear/": ("en", "disclosure", "Most asked: the short list",
        "What people ask us about most. Each pick is explained further down the page.",
        [(QP_DS, "PS5 controller: DualSense (Midnight Black)"), (QP_XCTL, "Xbox controller: Xbox Wireless Controller + USB-C cable"),
         (QP_PULSE, "PS5 headset: PlayStation PULSE wireless"), (QP_XHS, "Xbox headset: Xbox Wireless Headset"),
         (QP_XBOX, "Xbox full: SanDisk Optimus GX C50 2 TB expansion card"), (QP_SSD, "PS5 full: Samsung 990 PRO with Heatsink 1 TB SSD", QP_SELLER["en"])],
        'Not sure what fits? <a href="#vr-advisor">Storage advisor ↓</a>'),
    # Dec 8 (Amazon zero-clicks audit): the most-visited buying page had its first link ~287 words / 2.8 phone screens down
    "guides/gta-6-gift-guide/": ("en", "lede", "Quick answer: match their console",
        "<b>PS5:</b> a DualSense controller or Sony's PULSE wireless headset. <b>Xbox Series X|S:</b> an Xbox Wireless Controller or the Xbox Wireless Headset. Each is the console maker's own, made for that console.",
        [(QP_DS, "PS5 controller: DualSense (Midnight Black)"), (QP_PULSE, "PS5 headset: PlayStation PULSE wireless"),
         (QP_XCTL, "Xbox controller: Xbox Wireless Controller + USB-C cable"), (QP_XHS, "Xbox headset: Xbox Wireless Headset")],
        'Other budgets and digital gifts: <a href="#vr-gifts">Gift finder ↓</a>'),
    "es/guias/mejor-ssd-gta-6/": ("es", "lede", "Respuesta rápida",
        "Cualquier PS5 (original, Slim o Pro) usa un <b>SSD M.2 NVMe, PCIe Gen4, con disipador</b> (Sony permite de 250 GB a 8 TB). 1 TB alcanza para GTA 6 y algunos juegos grandes; 2 TB, para toda tu biblioteca.",
        [(QP_SSD, "Samsung 990 PRO con disipador de 1 TB (compatible con PS5 según Samsung)", QP_SELLER["es"])],
        '¿Xbox Series X|S? Solo una tarjeta de expansión oficial corre los juegos: <a href="/es/guias/gta-6-xbox-almacenamiento/">guía de Xbox</a>. ¿Dudas? <a href="/es/equipo/#ps5">Asistente de almacenamiento</a>.'),
    "es/guias/espacio-gta-6/": ("es", "lede", "Respuesta rápida",
        "Prueba primero los trucos gratis de abajo (mira qué ocupa espacio, borra juegos que puedes volver a descargar, limpia capturas). ¿Sigue lleno? <b>PS5:</b> un SSD M.2 NVMe (PCIe Gen4) con disipador. <b>Xbox Series X|S:</b> una tarjeta de expansión oficial (un disco USB guarda juegos pero no los corre).",
        [(QP_SSD, "PS5: Samsung 990 PRO con disipador de 1 TB (compatible con PS5 según Samsung)", QP_SELLER["es"]),
         (QP_XBOX, "Xbox Series X|S: tarjeta SanDisk Optimus GX C50 de 2 TB (licencia oficial)")],
        '¿No sabes cuál sirve? <a href="/es/equipo/#vr-advisor">Asistente de almacenamiento</a>.'),
    "es/guias/gta-6-xbox-almacenamiento/": ("es", "lede", "Respuesta rápida",
        "En Xbox Series X|S, lo único que corre GTA 6 como el disco interno es una <b>tarjeta de expansión oficial</b> (\"con licencia oficial\" o con el sello Designed for Xbox). Evita los adaptadores de M.2 a CFexpress. Primero libera espacio gratis: mira abajo.",
        [(QP_XBOX, "SanDisk Optimus GX C50 de 2 TB (licencia oficial para Xbox Series X|S)")],
        '¿Juegas en PS5? <a href="/es/guias/mejor-ssd-gta-6/">Mejor SSD para GTA 6</a>.'),
    "es/guias/ps5-pro-gta-6-vale-la-pena/": ("es", "verdict", "¿Te quedas con tu PS5? La mejora que resuelve un problema real",
        "GTA 6 apunta a 30 FPS en todas las consolas. Si tu consola está llena, <b>ese</b> es el problema que vale la pena resolver: primero lo gratis, luego un SSD M.2 NVMe (PCIe Gen4) con disipador, la regla de Sony para toda PS5.",
        [(QP_SSD, "Samsung 990 PRO con disipador de 1 TB (compatible con PS5 según Samsung)", QP_SELLER["es"])],
        '<a href="#te-quedas-con-tu-ps5-qué-vale-la-pena-comprar-y-qué-no">Qué más vale la pena (y qué no) ↓</a>'),
    "es/equipo/": ("es", "lede", "Lo más pedido: la lista corta",
        "Lo que más nos preguntan. Cada opción se explica más abajo en la página.",
        [(QP_DS, "Control de PS5: DualSense (Midnight Black)"), (QP_XCTL, "Control de Xbox: Xbox Wireless Controller + cable USB-C"),
         (QP_PULSE, "Audífonos para PS5: PlayStation PULSE inalámbricos"), (QP_XHS, "Audífonos para Xbox: Xbox Wireless Headset"),
         (QP_XBOX, "Xbox lleno: tarjeta SanDisk Optimus GX C50 de 2 TB"), (QP_SSD, "PS5 lleno: SSD Samsung 990 PRO con disipador de 1 TB", QP_SELLER["es"])],
        '¿No sabes qué sirve? <a href="#vr-advisor">Asistente de almacenamiento ↓</a>'),
    # Dec 28: the deals pages (the buying guide real visitors open most) had their first store link > 4 phone screens down.
    # The four picks moved up from the bottom of the same page (MOVED_UP); regular listings, never called deals.
    "guides/gta-6-deals/": ("en", "first-section", "Need an accessory? Match your console",
        "<b>PS5:</b> a DualSense controller or Sony's PULSE wireless headset. <b>Xbox Series X|S:</b> an Xbox Wireless Controller or the Xbox Wireless Headset. These are regular listings, not deals: Amazon shows today's price and who sells it.",
        [(QP_DS, "PS5 controller: DualSense (Midnight Black)"), (QP_XCTL, "Xbox controller: Xbox Wireless Controller + USB-C cable"),
         (QP_PULSE, "PS5 headset: PlayStation PULSE wireless"), (QP_XHS, "Xbox headset: Xbox Wireless Headset")],
        'Console full? <a href="/guides/gta-6-storage/">Free fixes first</a>. More picks: <a href="/gear/">gear page</a>.'),
    "es/guias/ofertas-gta-6/": ("es", "first-section", "¿Necesitas un accesorio? El que va con tu consola",
        "<b>PS5:</b> un control DualSense o los audífonos inalámbricos PULSE de Sony. <b>Xbox Series X|S:</b> un Xbox Wireless Controller o los Xbox Wireless Headset. Son productos del catálogo normal, no ofertas: Amazon muestra el precio de hoy y quién lo vende.",
        [(QP_DS, "Control de PS5: DualSense (Midnight Black)"), (QP_XCTL, "Control de Xbox: Xbox Wireless Controller + cable USB-C"),
         (QP_PULSE, "Audífonos para PS5: PlayStation PULSE inalámbricos"), (QP_XHS, "Audífonos para Xbox: Xbox Wireless Headset")],
        '¿Consola llena? <a href="/es/guias/espacio-gta-6/">Primero lo gratis</a>. Más opciones: <a href="/es/equipo/">página de equipo</a>.'),
}
MOVED_UP = {"guides/gta-6-deals/": GEAR, "es/guias/ofertas-gta-6/": GEAR}   # page -> its former bottom list: the only picks its box may carry


def quick_pick_box(lang, title, answer, picks, foot):
    tail = " en Amazon EE. UU." if lang == "es" else " on Amazon"
    lis = "".join(f'<a class="item" href="https://www.amazon.com/dp/{a}?tag=vicereplay-20" target="_blank" rel="sponsored noopener">'
                  f'{html.escape(label)}{tail}' + (f'<small>{html.escape(note[0])}</small>' if note else "") + '<span aria-hidden="true">→</span></a>'
                  for a, label, *note in picks)
    return (f'<!--QUICKPICK--><div class="box quickpick" id="quick-answer"><h3>{html.escape(title)}</h3>'
            f'<p class="sources" style="margin:0 0 8px">{QP_DISC[lang]}</p><p>{answer}</p><div class="btns">{lis}</div>'
            f'<p class="sources" style="margin:10px 0 0">{foot}</p></div><!--/QUICKPICK-->')


# Jan 1 2027 (owner's January plan): people open the deals pages to buy the GAME, and the page linked only accessories. The
# same two listings other approved pages already carry (read Nov 30: code in a box, no disc, non-returnable, the PS5 one
# for US or Canada accounts), the official stores first, and one opt-in question for people who already own it.
GAME_ASIN = {k: u.rsplit("/", 1)[1] for k, u in zip(("ps5", "xbox"), (u for _l, u in GAME))}
DEALS_PAGES = {"guides/gta-6-deals/": "en", "es/guias/ofertas-gta-6/": "es"}


def deals_game_box(lang):
    es = lang == "es"
    a = lambda k, label: (f'<a class="item" href="https://www.amazon.com/dp/{GAME_ASIN[k]}?tag=vicereplay-20" target="_blank" rel="sponsored noopener">'
                          f'{label}<span aria-hidden="true">→</span></a>')
    o = lambda u, label: f'<a class="item" href="{u}" target="_blank" rel="noopener">{label}<span aria-hidden="true">→</span></a>'
    ps = "https://www.playstation.com/en-us/games/grand-theft-auto-vi/"
    xb = "https://www.xbox.com/en-US/games/store/grand-theft-auto-vi/9P3H4968GRSM/0017"
    gear = "/es/equipo/" if es else "/gear/"
    picks = " · ".join(f'<a href="{gear}#{i}" style="display:inline-block;padding:10px 4px">{n}</a>' for i, n in
                       (("ps5", "PS5"), ("ps5pro", "PS5 Pro"), ("xsx", "Xbox Series X"), ("xss", "Xbox Series S")))
    if es:
        return ('<!--GAMEBOX--><div class="box" id="comprar-el-juego"><h3>Dónde comprar GTA 6</h3><ul class="list">'
                '<li><b>Digital, tienda oficial:</b> descarga para tu consola y tu país. En EE. UU., las dos tiendas lo tienen a precio completo (revisado el 1 de enero de 2027).</li>'
                '<li><b>En caja:</b> trae un código de descarga, no un disco. El de PS5 en Amazon EE. UU. es para cuentas de PlayStation de <b>EE. UU. o Canadá</b>: si tu cuenta es de otro país, no te sirve. Amazon indicaba que ninguna de las dos versiones en caja se puede devolver (leído el 30 de noviembre de 2026).</li></ul>'
                f'<div class="btns">{o(ps, "PlayStation Store (EE. UU.): página oficial")}{o(xb, "Tienda de Xbox (EE. UU.): página oficial")}</div>'
                f'<p class="sources" style="margin:10px 0 8px">{QP_DISC[lang]}</p>'
                f'<div class="btns">{a("ps5", "GTA 6 para PS5 (código en caja, sin disco) en Amazon EE. UU.")}{a("xbox", "GTA 6 para Xbox Series X|S (código en caja, sin disco) en Amazon EE. UU.")}</div>'
                '<p class="sources" style="margin:10px 0 0">No es una oferta. Revisa el precio, el vendedor y la región en Amazon antes de pagar.</p></div>'
                '<details class="box" id="sin-espacio"><summary style="min-height:44px"><b>¿Ya tienes el juego pero te falta espacio?</b> Revisa qué te sirve antes de comprar.</summary>'
                '<p>Empieza por <a href="/es/guias/espacio-gta-6/">los arreglos gratis</a>. ¿Sigue sin caber? Elige tu consola y la calculadora te dice cuánto falta:</p>'
                f'<p>{picks}</p><p class="sources">Esa página tiene enlaces de afiliado.</p></details><!--/GAMEBOX-->')
    return ('<!--GAMEBOX--><div class="box" id="buy-the-game"><h3>Where to buy GTA 6</h3><ul class="list">'
            '<li><b>Digital, official store:</b> downloads to your console, for your account\'s country. Both US stores have it at full price (checked January 1, 2027).</li>'
            '<li><b>Boxed copy:</b> a download code in a box, not a disc. Amazon\'s PS5 listing is for <b>US or Canada</b> PlayStation accounts. Amazon listed both boxed versions as non-returnable (read November 30, 2026).</li></ul>'
            f'<div class="btns">{o(ps, "PlayStation Store (US): official page")}{o(xb, "Xbox Store (US): official page")}</div>'
            f'<p class="sources" style="margin:10px 0 8px">{QP_DISC[lang]}</p>'
            f'<div class="btns">{a("ps5", "GTA 6 for PS5 (code in a box, no disc) on Amazon")}{a("xbox", "GTA 6 for Xbox Series X|S (code in a box, no disc) on Amazon")}</div>'
            '<p class="sources" style="margin:10px 0 0">Not a deal. Check the price, seller and region on Amazon before you pay.</p></div>'
            '<details class="box" id="out-of-space"><summary style="min-height:44px"><b>Already own it but out of space?</b> Find out what fits before you buy.</summary>'
            '<p>Start with <a href="/guides/gta-6-storage/">the free fixes</a>. Still doesn\'t fit? Pick your console and the calculator shows how much is missing:</p>'
            f'<p>{picks}</p><p class="sources">That page has affiliate links.</p></details><!--/GAMEBOX-->')


def install_deals_game():
    base = set(json.load(open(os.path.join(STUDIO, "rights", "licensing-requests.json")))["commercial_baseline"]["affiliate_pages"])
    for path, lang in DEALS_PAGES.items():
        if "/" + path not in base:
            raise SystemExit(f"game links on {path}: not on the licensing baseline (no new commercial pages)")
        f = os.path.join(SITE, path, "index.html")
        doc = _re.sub(r"(?s)<!--GAMEBOX-->.*?<!--/GAMEBOX-->", "", open(f, encoding="utf-8").read())
        m = _re.search(r'(?s)<p class="lede">.*?</p>', doc)
        if not m:
            raise SystemExit(f"game links on {path}: no opening paragraph found")
        open(f, "w", encoding="utf-8").write(doc[:m.end()] + deals_game_box(lang) + doc[m.end():])
    return len(DEALS_PAGES)


def install_quick_picks():
    base = set(json.load(open(os.path.join(STUDIO, "rights", "licensing-requests.json")))["commercial_baseline"]["affiliate_pages"])
    n = 0
    for path, (lang, where, title, answer, picks, foot) in QUICK_PICKS.items():
        if "/" + path not in base:
            raise SystemExit(f"quick pick on {path}: not on the licensing baseline (no new commercial pages)")
        f = os.path.join(SITE, path, "index.html")
        doc = open(f, encoding="utf-8").read()
        doc = _re.sub(r"(?s)<!--QUICKPICK-->.*?<!--/QUICKPICK-->", "", doc)
        for a, *_ in picks:
            if f"/dp/{a}" not in doc and not any(u.endswith(f"/dp/{a}") for _l, u in MOVED_UP.get(path, [])):
                raise SystemExit(f"quick pick on {path}: {a} isn't already recommended on the page (pick only what the page vets)")
        box = quick_pick_box(lang, title, answer, picks, foot)
        if where == "verdict":
            m = _re.search(r'(?s)<div class="box verdict">.*?</ul></div>', doc)
        elif where == "first-section":   # Jan 1 2027: the deals pages answer the game question first
            m = _re.search(r'(?s)<section[^>]*>.*?</section>|<h2 id=.*?(?=<h2 id=)', doc)
        elif where == "disclosure":
            m = _re.search(r'<p class="fine" id="disclosure-top">.*?</p>', doc)
        else:
            m = _re.search(r'(?s)<p class="lede">.*?</p>', doc)
        if not m:
            raise SystemExit(f"quick pick on {path}: insertion point ({where}) not found")
        doc = doc[:m.end()] + box + doc[m.end():]
        open(f, "w", encoding="utf-8").write(doc)
        n += 1
    return n


print("original thumbnails on shop pages (swapped, cards made):", plain_thumbs_on_shop_pages())
print("advisor on", install_advisor())
print("gift finder on", install_giftfinder())
print("holiday links on", install_holiday_links())
print("quick answer + pick on", install_quick_picks(), "buying pages")
print("game box on", install_deals_game(), "deals pages")
print("night clock on", _night.install(SITE), "pages")  # Dec 27: links in + play-along bar, after the guides' fingerprints and before fix_lastmod
print("fonts self-hosted on", self_host_fonts(), "pages")


def counter_loader_everywhere():
    """Nov 29: every page loads Cloudflare's counter through the loader with the "don't count me" switch (pages made
    by hand, like the home page, still had the plain tag)."""
    n = 0
    for f in _glob.glob(os.path.join(SITE, "**", "*.html"), recursive=True):
        if os.sep + "r" + os.sep in f:
            continue
        t = open(f, encoding="utf-8").read()
        t2 = _re.sub(OLD_BEACON_RE, lambda m: CF_LOADER, t)
        if t2 != t:
            open(f, "w", encoding="utf-8").write(t2)
            n += 1
    return n


print("counter loader added to", counter_loader_everywhere(), "hand-made pages")


def aff_count_everywhere():
    """Dec 8 (owner, Amazon monetization recovery): every page that carries an affiliate link (rel="sponsored") gets
    the affiliate click count (studio.sitelinks.AFF_COUNT_JS: once per page view per merchant, blank counted page
    /e/aff/ or /e/affrz/, link untouched). Pages without affiliate links get nothing."""
    from studio.sitelinks import add_aff_count
    n = 0
    for f in _glob.glob(os.path.join(SITE, "**", "*.html"), recursive=True):
        if os.sep + "r" + os.sep in f or os.sep + "e" + os.sep in f:
            continue
        t = open(f, encoding="utf-8").read()
        t2 = add_aff_count(t)
        if t2 != t:
            open(f, "w", encoding="utf-8").write(t2)
            n += 1
    return n


print("affiliate click count on", aff_count_everywhere(), "pages")


def page_words(doc):
    """What a visitor reads on a page: the <main> (or <body>) text without scripts, styles and markup. Two blocks added after
    the dates are set are left out, because the published page has them and the page being built doesn't yet: the Passport,
    and the menu's search button (studio/quickjump.py), which sits inside <main> on the hand-written /gear/."""
    doc = _passport.BLOCK.sub("", doc)
    doc = _re.sub(r"(?s)<!--JUMP-->.*?<!--/JUMP-->", "", doc)
    m = _re.search(r"(?s)<main>(.*)</main>", doc) or _re.search(r"(?s)<body[^>]*>(.*)</body>", doc)
    t = _re.sub(r"(?s)<script.*?</script>|<style.*?</style>", " ", m.group(1) if m else doc)
    return " ".join(html.unescape(_re.sub(r"<[^>]+>", " ", t)).split())


def fix_lastmod():
    """Dec 6 audit #6 (owner: "sitemap lastmod values using actual substantive page revisions"). Guides keep their
    editorial date (= the visible "Updated" date = JSON-LD dateModified), except (Dec 22, audit WEB-2) when their
    words changed since the published page and that date didn't move: then all three become today (carry_guide_date).
    Every other page (home, hubs, gear, links, about, privacy, progress, map category pages) gets the ET date its words
    last changed: the built page is compared with the last published one (the site checkout's HEAD); unchanged pages
    keep their published lastmod. Runs last, after every step that edits pages. A build outside the site checkout
    (tests) keeps the fallback dates."""
    import subprocess
    from zoneinfo import ZoneInfo
    def git(*a):
        try:
            r = subprocess.run(["git", "-C", SITE, *a], capture_output=True, text=True, timeout=60)
            return r.stdout if r.returncode == 0 else None
        except (OSError, subprocess.SubprocessError):
            return None
    if git("rev-parse", "--is-inside-work-tree") is None:
        return 0
    today = _dt.datetime.now(ZoneInfo("America/New_York")).date().isoformat()
    guides = {f"guides/{s}/" for s, *_ in GUIDES} | {f"es/guias/{s}/" for s, *_ in GUIDES_ES}
    published = dict(_re.findall(r"<loc>" + _re.escape(DOMAIN) + r"/(.*?)</loc><lastmod>(.*?)</lastmod>", git("show", "HEAD:sitemap.xml") or ""))
    changed, moved, carried = 0, [], {}
    for name in ("sitemap.xml", "sitemap-es.xml"):
        f = os.path.join(SITE, name)
        doc = open(f).read()
        def one(m):
            nonlocal changed
            u, d = m.group(2), m.group(4)
            rel = u + "index.html"
            if u in guides:  # Dec 22 (audit WEB-2): the editorial date, unless the words changed without it moving
                if u not in carried:  # once per page: Spanish guides are in both sitemaps
                    try:
                        doc_ = open(os.path.join(SITE, rel)).read()
                    except OSError:
                        return m.group(0)
                    doc_, carried[u] = carry_guide_date(doc_, git("show", f"HEAD:{rel}"), today)
                    if carried[u]:
                        open(os.path.join(SITE, rel), "w").write(doc_)
                        moved.append(f"{u} {d} -> {carried[u]}")
                new = carried[u]
                if not new:
                    return m.group(0)
                changed += new != d
                return f"{m.group(1)}{u}{m.group(3)}{new}{m.group(5)}"
            try:
                now = open(os.path.join(SITE, rel)).read()
            except OSError:
                return m.group(0)
            before = git("show", f"HEAD:{rel}")
            if before is None or not _skin.same_words(before, now, page_words):
                new = today
            else:
                new = max(d, published.get(u, d))
            changed += new != d
            return f"{m.group(1)}{u}{m.group(3)}{new}{m.group(5)}"
        doc = _re.sub(r"(<loc>" + _re.escape(DOMAIN) + r"/)(.*?)(</loc><lastmod>)(.*?)(</lastmod>)", one, doc)
        open(f, "w").write(doc)
    if moved:
        print("guide dates moved by a content change (set 'modified' in the guide to make it explicit):",
              "; ".join(moved))
    return changed


import sys as _sys  # Dec 6 (owner: "COMPANION APP EXPANSION" #1): installable app, offline copy, update prompt, app bar
_sys.path.insert(0, STUDIO)
from studio import siteapp as _siteapp
print("app layer added to", _siteapp.apply(SITE, STUDIO), "pages")
from studio import mapoverlap as _mapoverlap  # Dec 23 (map-overlap-INVESTIGATION.md): pins no zoom separates, every build
print(_mapoverlap.summary())
print("sitemap lastmod from page revisions:", fix_lastmod(), "updated")
def security_txt(today=None):
    """/.well-known/security.txt (RFC 9116): who to tell about a problem. Expires moves only when under 60 days remain,
    so a build without other changes stays identical."""
    import datetime as dt
    today = today or dt.date.today()
    f = os.path.join(SITE, ".well-known", "security.txt")
    try:
        until = dt.date.fromisoformat(_re.search(r"Expires: (\d{4}-\d\d-\d\d)", open(f).read()).group(1))
    except (OSError, AttributeError, ValueError):
        until = today
    if (until - today).days < 60:
        until = today + dt.timedelta(days=180)
    os.makedirs(os.path.dirname(f), exist_ok=True)
    open(f, "w").write(f"Contact: mailto:contact@vicereplay.com\nExpires: {until}T00:00:00Z\nPreferred-Languages: en, es\n"
                       f"Canonical: {DOMAIN}/.well-known/security.txt\n")


from studio import guidenext as _next  # Dec 27 (owner: interactive features): "Found it? Next one", after dates and fingerprints
print("found it bar on", _next.install(SITE, pin_meta), "guides")
print("cheat finder on", _cheats.install(SITE), "pages")
print("challenge boxes on:", _challenges.install(SITE))
print("passport on", _passport.install(SITE, pin_meta), "pages")
from studio import quickjump as _jump  # Dec 28: search from any page, in the shared menu; it runs the home search's own matcher
print("quick jump on", _jump.install(SITE, VS_JS), "pages")
from studio import look as _look  # Dec 28: press and focus look (and a cross-fade between pages, switched off)
print("press and focus look on", _look.install(SITE), "pages")
print("new look on", _skin.install(SITE, page_words), "pages")  # Dec 28 (docs/SKIN.md): after every date and fingerprint
security_txt()
from studio import csp as _csp  # Dec 27 security review: last, it hashes each page's final inline scripts
print("security policy written on", _csp.apply(SITE), "pages")
print("ok", len(GUIDES))


def ping_indexnow(urls):
    """Tell Bing (and other IndexNow search engines) about new/changed pages. Free, no login. Run after the push is live."""
    import urllib.request
    body = json.dumps({"host": "vicereplay.com", "key": INDEXNOW_KEY, "keyLocation": f"{DOMAIN}/{INDEXNOW_KEY}.txt",
                       "urlList": urls}).encode()
    r = urllib.request.Request("https://api.indexnow.org/indexnow", body, {"Content-Type": "application/json; charset=utf-8"})
    return urllib.request.urlopen(r, timeout=30).status

if __name__ == "__main__" and "--ping" in __import__("sys").argv:
    # Dec 8: only pages whose sitemap lastmod changed since the last accepted submission, answer recorded
    # (content/learn/indexnow.json); the old ping sent every page each time and kept no record
    from studio import indexnow as _inow
    print("IndexNow:", _inow.submit())
