"""Video -> website links that can be measured (owner Nov 26, Phase 5 #10: "Track referral sources using appropriate
campaign parameters and privacy-compliant analytics... Use real data rather than estimating conversions").

The site's Cloudflare Web Analytics is cookieless and reports pages by PATH (query strings are dropped), so each Short
gets its own short path: https://vicereplay.com/v/<slug>/ (Spanish: /v/<slug>-es/). That page counts the visit,
then forwards to the guide or map spot with utm_source/medium/campaign kept on the target (for any future analytics).
It is noindex and canonical to the target, so it never competes in search.

    python -m studio.sitelinks build      # writes ../vicereplay-site/v/<slug>/index.html for every linked episode
    python -m studio.sitelinks channels   # the channel/profile links (CHANNEL_LINKS) and where each one points
    python -m studio.sitelinks campaigns  # promotion campaign paths, owner-test paths and typed short paths

Which episodes get one: location / map_tutorial / secrets Shorts (studio.mix categories) or any with "site_target".
Channel and profile links (owner Nov 29, "channel-specific landing experiences with campaign parameters", no duplicate
landing pages): one counted path per place a link lives (CHANNEL_LINKS), each forwarding to an EXISTING page.
"""
import html
import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DOMAIN = "https://vicereplay.com"
SITE = Path(os.environ.get("VICEREPLAY_SITE") or ROOT.parent / "vicereplay-site")
DEFAULT = {"en": "/guides/gta-6-map-leonida-places/", "es": "/es/guias/mapa-gta-6/"}
CF_TOKEN = "4c4c637dcde8478da5fd7073dcde1b11"   # Cloudflare Web Analytics site token (public by design: it's in every page)
# Nov 29 (owner: "separate owner testing where practical"): the cookieless counter loads through this snippet, which
# skips it in a browser that chose "Don't count my visits" on /privacy/ (localStorage vr-no-count; nothing is sent).
BEACON = ('<!-- Cloudflare Web Analytics (cookieless; off in browsers that chose "don\'t count me" on /privacy/) -->'
          '<script>(function(){try{if(localStorage.getItem("vr-no-count"))return}catch(e){}'
          'var s=document.createElement("script");s.defer=true;'
          's.src="https://static.cloudflareinsights.com/beacon.min.js";'
          's.setAttribute("data-cf-beacon",\'{"token": "' + CF_TOKEN + '"}\');'
          '(document.head||document.documentElement).appendChild(s)})()</script><!-- End Cloudflare Web Analytics -->')
OLD_BEACON_RE = r"(?:<!-- Cloudflare Web Analytics -->)?<script type='module' src='https://static\.cloudflareinsights\.com/beacon\.min\.js' data-cf-beacon='\{\"token\": \"[0-9a-f]+\"\}'></script>(?:<!-- End Cloudflare Web Analytics -->)?"
# Nov 29 (owner: measure feature use, privacy-preserving): blank counted pages the map and tracker load in a hidden
# frame (site/assets/vr-map.js / vr-progress.js vrEvent). Fixed names only; the page carries nothing else.
EVENTS = ("mark", "uncompleted", "filter", "reset", "vehicle", "guide", "export", "import", "route", "gift",  # gift: finder used (Dec 2)
          "install", "standalone", "answer", "ask",  # Dec 6 companion app: app installed (browser's appinstalled) / opened as the installed app / a search answer opened (each once a session); ask (Dec 21): the answers page search was used (once a page view)
          "next",  # Dec 27: the next spot was opened from a guide's "Found it?" block (studio/guidenext.py), once per page view
          "cheats",  # Dec 27: the cheat finder was used on a cheats page (studio/cheatfinder.py), once per page view, never which cheat
          "challenges",  # Dec 28: the challenge list was used (studio/challenges.py), once per page view, never which challenge
          "aff", "affrz", "clock")  # clock (Dec 27): the night clock was started, once a page view, never the time or the secret; Dec 8 (owner, Amazon monetization recovery): an Amazon (aff) / Razer (affrz) affiliate link was clicked on our page, once per page view; the link itself stays a direct merchant link (AFF_COUNT_JS)
# Dec 8 (owner, "AMAZON ASSOCIATES — MONETIZATION RECOVERY": measure the funnel up to the affiliate click): pages that
# carry affiliate links count THAT an affiliate link was clicked, by merchant, at most once per page view per merchant,
# with the same blank counted page as every feature count. The link is untouched (direct amazon.com / Razer link, no
# redirect, no cloaking, no extra parameter); the click opens in a new tab, so this page stays and loads the count.
# Nothing about the product travels: the counted page's referrer is the guide's own path, which is how webstats knows
# which guide sent the click. Off with "don't count my visits". Our count is NOT Amazon's click count (Amazon also
# counts clicks from browsers that turned counting off, and drops some) and never revenue.
AFF_COUNT_MARK = "vr-aff-count"
AFF_COUNT_SINCE = "2026-12-09"   # first COMPLETE ET day with the count live (site release Dec 8 afternoon); earlier days: not measured, never 0
AFF_EVENTS = {"/e/aff/": "amazon", "/e/affrz/": "razer"}
# Dec 28: the stores' own dashboards showed clicks on days this count recorded none, cause not confirmed: our
# count may be cut off when the store opens over our page, visitors may block counters, or robots may follow the links
# without running our page (the stores count those requests too). Every report says so.
AFF_COUNT_NOTE = "may miss clicks: 0 here is not proof of 0 clicks, the store dashboards decide"
AFF_COUNT_JS = ('<script id="' + AFF_COUNT_MARK + '">(function(){var S={};function k(a){var h=(a.hostname||"").toLowerCase();'
                'if(/(^|\\.)amazon\\.com$/.test(h))return"aff";if(a.getAttribute("data-merchant")==="razer"||/razer|a9yw\\.net$/.test(h))return"affrz";return""}'
                'function c(e){var t=e.target,a=t&&t.closest?t.closest(\'a[rel~="sponsored"]\'):null;if(!a)return;var n=k(a);if(!n||S[n])return;S[n]=1;'
                'try{if(localStorage.getItem("vr-no-count"))return}catch(x){return}'
                'var f=document.createElement("iframe");f.src="/e/"+n+"/";f.hidden=true;f.tabIndex=-1;f.title="";f.setAttribute("aria-hidden","true");'
                'document.body.appendChild(f);setTimeout(function(){if(f.parentNode)f.parentNode.removeChild(f)},8000)}'
                'document.addEventListener("click",c,true);document.addEventListener("auxclick",function(e){if(e.button===1)c(e)},true)})()</script>')


def add_aff_count(doc):
    """The page with the affiliate click count added before </body> (once), only when it carries a sponsored link."""
    if AFF_COUNT_MARK in doc or 'rel="sponsored' not in doc or "</body>" not in doc:
        return doc
    i = doc.rfind("</body>")
    return doc[:i] + AFF_COUNT_JS + doc[i:]


# Nov 30 privacy inventory (docs/PRIVACY-FEATURE-COUNTS.md): "first" (no saved progress before this action) and
# "catdone" (a category just became complete) were derived from the progress saved in the browser, so they failed the
# rule "no tracker progress leaves the device without consent". Their pages stay (an old cached script may still load
# them) but carry NO counter, so nothing is recorded.
RETIRED_EVENTS = ("first", "catdone")


def event_page(name):
    if name in RETIRED_EVENTS:
        return (f'<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
                f'<meta name="robots" content="noindex,nofollow">'
                f'<link rel="canonical" href="{DOMAIN}/privacy/"><title>{name}</title></head><body></body></html>')
    return (f'<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
            f'<meta name="robots" content="noindex,nofollow"><link rel="canonical" href="{DOMAIN}/privacy/">'
            f'<title>{name}</title>{BEACON}</head><body></body></html>')


# path under /v/ -> (language, existing target page, utm_source, utm_medium, where the link lives). Never a new page:
# each one forwards to the map, the progress tracker or the home page, so search sees no duplicate content.
CHANNEL_LINKS = {
    "canal-es-progreso": ("es", "/es/progreso/", "youtube", "channel", "Spanish channel description: free tracker"),
    "canal-es-mapa": ("es", "/es/guias/mapa-gta-6/", "youtube", "channel", "Spanish channel description: map"),
    "canal-es-guias": ("es", "/es/", "youtube", "channel", "Spanish channel description: all Spanish guides"),
    "channel-progress": ("en", "/progress/", "youtube", "channel", "English channel links/description: tracker"),
    "channel-map": ("en", "/guides/gta-6-map-leonida-places/", "youtube", "channel", "English channel: map"),
    "channel-cars": ("en", "/guides/gta-6-stolen-cars-guide/", "youtube", "channel", "English channel description: cars guide"),
    "channel-guides": ("en", "/links/", "youtube", "channel", "English channel description: all guides"),
    "ig": ("en", "/links/", "instagram", "bio", "Instagram bio: the owner points the website field here (now /links)"),
    "tt": ("en", "/links/", "tiktok", "bio", "TikTok bio, once the account can show a website link"),
}


# Promotion campaigns (owner Nov 29, "Website traffic, audience conversion and revenue" #3): one counted path per
# topic x platform (x language), always forwarding to an EXISTING page. Cloudflare counts paths, not query strings, so
# the PATH is the campaign id; utm_* is still added on the target for any future analytics, never relied on.
#   /v/<topic>-<platform>/        e.g. /v/tracker-ig/, /v/map-yt-es/, /v/hardware-fb-es/
#   /v/test-<topic>[-es]/         owner testing: same destination, counted apart so checks don't pollute a campaign
#   /<typed>/                     short paths for SPOKEN or ON-SCREEN mentions (vicereplay.com/map), counted on their own
CAMPAIGN_TOPICS = {
    "map": {"en": "/guides/gta-6-map-leonida-places/", "es": "/es/guias/mapa-gta-6/"},
    "tracker": {"en": "/progress/", "es": "/es/progreso/"},
    "vehicles": {"en": "/guides/gta-6-stolen-cars-guide/", "es": "/es/guias/carros-robados-gta-6/"},
    "hardware": {"en": "/gear/", "es": "/es/equipo/"},
    "gifts": {"en": "/guides/gta-6-gift-guide/", "es": "/es/guias/regalos-gta-6/"},   # Christmas 2026 (owner Dec 2)
}
CAMPAIGN_PLATFORMS = {   # id -> (label, utm_source, languages)
    "yt-en": ("English YouTube", "youtube", ("en",)),
    "yt-es": ("Spanish YouTube", "youtube", ("es",)),
    "ig": ("Instagram", "instagram", ("en", "es")),
    "igs": ("Instagram Story link sticker", "instagram", ("en", "es")),   # owner adds the sticker in the app (the API can't)
    "tt": ("TikTok", "tiktok", ("en", "es")),
    "fb": ("Facebook", "facebook", ("en", "es")),
}
TYPED = {   # typed path -> (language, topic): what a narrator says / a card shows ("vicereplay.com/map")
    "/map/": ("en", "map"), "/mapa/": ("es", "map"), "/track/": ("en", "tracker"), "/progreso/": ("es", "tracker"),
    "/gifts/": ("en", "gifts"), "/regalos/": ("es", "gifts"),
}


def campaign_links():
    """Every promotion campaign path -> {lang, topic, platform, label, target, kind}."""
    out = {}
    for topic, tg in CAMPAIGN_TOPICS.items():
        for plat, (label, _src, langs) in CAMPAIGN_PLATFORMS.items():
            for lang in langs:
                key = f"{topic}-{plat}" + ("-es" if lang == "es" and len(langs) > 1 else "")
                out[f"/v/{key}/"] = {"id": key, "lang": lang, "topic": topic, "platform": plat, "label": label,
                                     "target": tg[lang], "kind": "link"}
        for lang in ("en", "es"):
            key = f"test-{topic}" + ("-es" if lang == "es" else "")
            out[f"/v/{key}/"] = {"id": key, "lang": lang, "topic": topic, "platform": "owner-test",
                                 "label": "Owner testing", "target": tg[lang], "kind": "owner-test"}
    for path, (lang, topic) in TYPED.items():
        out[path] = {"id": "typed" + path.rstrip("/").replace("/", "-"), "lang": lang, "topic": topic, "platform": "typed",
                     "label": "Typed (spoken / on-screen mention)", "target": CAMPAIGN_TOPICS[topic][lang], "kind": "typed"}
    for key, (lang, tgt, src, _med, where) in CHANNEL_LINKS.items():
        plat = {"youtube": "yt-es" if lang == "es" else "yt-en", "instagram": "ig", "tiktok": "tt"}.get(src, src)
        topic = ("tracker" if "progre" in tgt else "map" if "map" in tgt else "vehicles" if "cars" in tgt or "carros" in tgt
                 else "site")
        out[f"/v/{key}/"] = {"id": key, "lang": lang, "topic": topic, "platform": plat, "label": where, "target": tgt,
                             "kind": "profile"}
    return out


def typed_paths():
    return list(TYPED)


def campaign_url(key):
    return DOMAIN + f"/v/{key}/"


def channel_url(key):
    return DOMAIN + f"/v/{key}/"


def wants_link(ep):
    from . import mix
    # Nov 30: a Spanish-only Short with only site_target_es also gets its counted /v/<slug>-es/ link
    return bool(ep.get("site_target") or ep.get("site_target_es")) or mix.category(ep) in ("location", "map_tutorial", "secrets")


def pin_for(slug, lang, pins=None):
    """Dec 7 live audit (growth): the one map pin whose "videos" list names this Short (site/map-pins.json, the same
    record the map's "Watch the Short" links use), or None. A Short listed on several pins (mod shops, Ultimate cars,
    the secrets guide) has no single spot and keeps the plain map page."""
    if pins is None:
        try:
            pins = json.loads((ROOT / "site" / "map-pins.json").read_text()).get("pins", [])
        except (OSError, ValueError):
            return None
    ids = [p["id"] for p in pins if slug in (p.get("videos") or []) and p.get(lang)]
    return ids[0] if len(ids) == 1 else None


def target(ep, lang, pins=None):
    t = ep.get("site_target_es" if lang == "es" else "site_target")
    if isinstance(t, str) and t and t != DEFAULT[lang]:
        return t
    # a single-spot Short opens the map ON its pin (only 6 of 194 counted links did on Dec 7: viewers who came from
    # "where is X" landed on a 52-pin map and had to search again)
    pin = pin_for(ep.get("slug", ""), lang, pins)
    return DEFAULT[lang] + (f"#{pin}" if pin else "")


def short_path(slug, lang):
    return f"/v/{slug}{'-es' if lang == 'es' else ''}/"


def link(ep, lang):
    """The URL to print in a Short's description, or None."""
    return DOMAIN + short_path(ep["slug"], lang) if wants_link(ep) else None


LINE_WORDS = {   # what the link really opens -> (English, Spanish)
    "guide": ("Full guide", "Guía completa"),
    "pin": ("This spot on our interactive map", "Este lugar en nuestro mapa interactivo"),
    "map": ("Interactive GTA 6 map", "Mapa interactivo de GTA 6"),
}


def line(ep, lang, pins=None):
    """The description line with the Short's counted link, or None. Dec 24: it promises only what the link opens. It
    always said "Full guide + interactive map", also for Shorts whose link is the general map with nothing on them."""
    url = link(ep, lang)
    if not url:
        return None
    base, _, pin = target(ep, lang, pins).partition("#")
    kind = "guide" if base != DEFAULT[lang] else "pin" if pin else "map"
    return f"📍 {LINE_WORDS[kind][1 if lang == 'es' else 0]}: {url}"


def _redirect(lang, tgt, campaign, source, medium, title):
    """The counted /v/ page: noindex, canonical to the target, forwards with utm_* kept (Cloudflare counts the path)."""
    sep = "&" if "?" in tgt else "?"
    base, frag = (tgt.split("#", 1) + [""])[:2]
    dest = f"{base}{sep}utm_source={source}&utm_medium={medium}&utm_campaign={campaign}"
    dest += f"#{frag}" if frag else ""
    msg = "Abriendo la guía…" if lang == "es" else "Opening the guide…"
    d = html.escape(dest, quote=True)
    return (f"<!doctype html><html lang=\"{lang}\"><head><meta charset=\"utf-8\">"
            f"<meta name=\"viewport\" content=\"width=device-width,initial-scale=1\"><meta name=\"robots\" content=\"noindex\">"
            f"<link rel=\"canonical\" href=\"{DOMAIN}{html.escape(base)}\"><title>{html.escape(title)}</title>"
            f"<meta http-equiv=\"refresh\" content=\"2;url={d}\">{BEACON}</head>"
            f"<body style=\"background:#0d0717;color:#f4eefc;font-family:sans-serif;padding:40px\">"
            f"<p>{msg} <a style=\"color:#00e5d2\" href=\"{d}\">{html.escape(DOMAIN + base)}</a></p>"
            f"<script>setTimeout(function(){{location.replace({json.dumps(dest)})}},600)</script></body></html>")


def channel_page(key):
    lang, tgt, source, medium, _where = CHANNEL_LINKS[key]
    return _redirect(lang, tgt, key, source, medium, "Vice Replay")


def long_guide(ep):
    """Dec 20 (YouTube -> site investigation, docs/YOUTUBE-TO-SITE-2026-12-20.md): a long-form guide with a site_target
    gets its own counted /v/<slug>/ link, so its description and pinned comment are measured apart from every other
    placement (Shorts can't carry clickable links; long-form descriptions can)."""
    return not ep.get("short") and ep.get("format") == "guide" and bool(ep.get("site_target"))


def page(ep, lang):
    tgt = target(ep, lang)
    title = (ep.get("short_es") or {}).get("title") if lang == "es" else (ep.get("short_title") or ep.get("title"))
    medium = "long" if long_guide(ep) else "short"
    return _redirect(lang, tgt, ep["slug"] + ("-es" if lang == "es" else ""), "youtube", medium, title or "")


def build(site=SITE):
    n = 0
    for p in sorted((ROOT / "episodes").glob("*.json")):
        try:
            ep = json.loads(p.read_text())
        except ValueError:
            continue
        if not long_guide(ep) and (not ep.get("short") or not wants_link(ep)):
            continue
        for lang in ("en", "es"):
            if lang == "es" and not (ep.get("short_es") or {}).get("title"):
                continue
            if lang == "en" and ep.get("es_only"):  # Spanish-channel-only Shorts never post in English
                continue
            out = Path(site) / short_path(ep["slug"], lang).strip("/") / "index.html"
            out.parent.mkdir(parents=True, exist_ok=True)
            out.write_text(page(ep, lang))
            n += 1
    for key in CHANNEL_LINKS:
        out = Path(site) / "v" / key / "index.html"
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(channel_page(key))
        n += 1
    for name in EVENTS + RETIRED_EVENTS + ("test",):              # /e/test/: our own end-to-end checks, never reported as use
        out = Path(site) / "e" / name / "index.html"
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(event_page(name))
        n += 1
    for path, c in campaign_links().items():
        if c["kind"] == "profile":
            continue
        out = Path(site) / path.strip("/") / "index.html"
        if c["kind"] == "typed" and out.exists() and "noindex" not in out.read_text()[:2000]:
            raise SystemExit(f"typed path {path} would overwrite a real page")
        out.parent.mkdir(parents=True, exist_ok=True)
        src = CAMPAIGN_PLATFORMS.get(c["platform"], (None, c["platform"]))[1]
        out.write_text(_redirect(c["lang"], c["target"], c["id"], src, c["kind"], "Vice Replay"))
        n += 1
    from . import csp   # Dec 27: this command also runs alone, after the page build
    csp.apply(site)
    return n


if __name__ == "__main__":
    if sys.argv[1:2] == ["build"]:
        print(f"{build()} short-link pages -> {SITE}/v/")
    elif sys.argv[1:2] == ["campaigns"]:
        for path, c in campaign_links().items():
            print(f"{DOMAIN + path:52} -> {c['target']:36} {c['kind']:10} {c['label']}")
    elif sys.argv[1:2] == ["channels"]:
        for k, (lang, tgt, src, med, where) in CHANNEL_LINKS.items():
            print(f"{channel_url(k):45} -> {tgt:38} {src}/{med}  ({where})")
