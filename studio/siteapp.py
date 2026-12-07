"""Installable app layer for vicereplay.com (owner Dec 6, "COMPANION APP EXPANSION", priority 1: installation, mobile
navigation, safe offline caching, update management). Decision companion-app-dec6.

Called once by tools/site_guides.py at the end of the build: `apply(site, studio)` writes

- /site.webmanifest (English, start /) and /es/site.webmanifest (Spanish, start /es/): two installable apps
- /icons/*.png from the channel's own profile picture (assets/brand/profile-picture-800.png)
- /sw.js: the service worker (see SW_JS for the rules); /js/vr-app.js: registration, update prompt, install button,
  offline notice and the bottom bar shown only inside the installed app
- /offline/: the bilingual page shown when a page was never opened before and there is no connection (noindex)

and adds the language's manifest + /js/vr-app.js to every built page except redirects (/v/), counter pages (/e/) and
pages that forward with a meta refresh.

Safety: same-origin GET only; /e/ and /v/ are never touched, so feature counts and campaign redirects reach the server
exactly as before; pages, scripts and data are network-first (the service worker never serves an old copy while the
network answers); nothing personal is stored by it. Rollback = APP_ENABLED = False and rebuild: /sw.js becomes a worker
that deletes its caches and unregisters itself on every browser that has it, and the pages stop loading vr-app.js."""
from __future__ import annotations

import hashlib
import json
import os
import re

APP_ENABLED = True
COLOR = "#0d0717"
ICON_SRC = os.path.join("assets", "brand", "profile-picture-800.png")
ICONS = (("icon-192.png", 192), ("icon-512.png", 512), ("apple-touch-icon.png", 180))
SKIP = re.compile(r"^(?:e|v)/")  # counter pages + campaign redirects: never get the app script

MANIFEST = {
    "en": {"id": "/", "start_url": "/", "lang": "en",
           "name": "Vice Replay: GTA 6 map, tracker and guides", "short_name": "Vice Replay",
           "description": "Free GTA 6 companion: map spots, a progress tracker saved on your device and quick sourced "
                          "guides. Fan-made, not affiliated with Rockstar Games.",
           "shortcuts": [("GTA 6 map", "/guides/gta-6-map-leonida-places/"), ("My progress", "/progress/"),
                         ("All guides", "/guides/")]},
    "es": {"id": "/es/", "start_url": "/es/", "lang": "es",
           "name": "Vice Replay: mapa, progreso y guías de GTA 6", "short_name": "Vice Replay",
           "description": "Compañero gratis para GTA 6: lugares del mapa, tu progreso guardado en tu dispositivo y guías "
                          "con fuentes. Hecho por fans, sin relación con Rockstar Games.",
           "shortcuts": [("Mapa de GTA 6", "/es/guias/mapa-gta-6/"), ("Mi progreso", "/es/progreso/"),
                         ("Todas las guías", "/es/")]},
}

OFFLINE_HTML = """<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<meta name="robots" content="noindex,nofollow"><meta name="theme-color" content="#0d0717">
<link rel="canonical" href="https://vicereplay.com/offline/">
<title>Offline · Sin conexión · Vice Replay</title>
<meta name="description" content="You're offline. Sin conexión.">
<link rel="icon" href="/favicon.png">
<style>body{margin:0;background:#0d0717;color:#f4ecff;font:16px/1.5 system-ui,-apple-system,Segoe UI,Roboto,sans-serif}
main{max-width:560px;margin:0 auto;padding:32px 16px}h1{font-size:28px;line-height:1.2;margin:0 0 8px;color:#ff1f8e}
p{margin:0 0 14px}a,button{color:#00e5d2}section{border-top:1px solid #3a2a55;padding-top:18px;margin-top:22px}
button{min-height:44px;padding:10px 18px;border-radius:999px;border:2px solid #00e5d2;background:transparent;font:inherit;
font-weight:700;cursor:pointer}ul{padding-left:20px}li{margin:6px 0}</style></head>
<body><main>
<section lang="en" style="border:0;margin:0;padding:0"><h1>You're offline</h1>
<p>This page isn't saved on this device yet. Pages you opened before still work, and your progress is saved on this
device, so nothing is lost.</p><p><button type="button" data-retry>Try again</button></p>
<ul data-saved="en"></ul></section>
<section lang="es"><h1>Sin conexión</h1>
<p>Esta página todavía no está guardada en este dispositivo. Las páginas que ya abriste siguen funcionando y tu progreso
está guardado en este dispositivo: no se pierde nada.</p><p><button type="button" data-retry>Reintentar</button></p>
<ul data-saved="es"></ul></section>
</main>
<script>(function(){[].forEach.call(document.querySelectorAll("[data-retry]"),function(b){b.addEventListener("click",function(){location.reload()})});
if(!window.caches)return;caches.open("vr-pages-v1").then(function(c){return c.keys()}).then(function(ks){var n={en:0,es:0};
ks.forEach(function(r){var u=new URL(r.url),es=u.pathname.indexOf("/es/")===0,k=es?"es":"en";if(n[k]>=12)return;var ul=document.querySelector('[data-saved="'+k+'"]');
if(!ul)return;var li=document.createElement("li"),a=document.createElement("a");a.href=u.pathname;a.textContent=decodeURIComponent(u.pathname);li.appendChild(a);ul.appendChild(li);n[k]++})})["catch"](function(){})})();</script>
</body></html>
"""

# The service worker. Rules (each one is tested in tests/test_siteapp.py):
# - only GET requests to our own origin; everything else (affiliate links, analytics, YouTube) is never touched
# - /e/ (feature counters), /v/ (campaign redirects), /sw.js and range requests (video) pass straight to the network
# - pages, scripts, styles and data are NETWORK-FIRST: online visitors always get the live page; a copy is kept only
#   for when the network fails (offline), then /offline/ if the page was never opened
# - fonts and icons are cache-first (they never change under the same name)
# - bounded caches (pages 40, files 150), only complete same-origin 200 responses, never redirected ones
# - a new version waits until the visitor taps "Update" (no surprise reloads), old shell caches are deleted
SW_JS = """/* Vice Replay service worker __V__ (studio/siteapp.py) */
var V="__V__",SHELL="vr-shell-"+V,PAGES="vr-pages-v1",FILES="vr-files-v1",MAXP=40,MAXF=150;
var PRE=["/offline/","/icons/icon-192.png","/favicon.png"];
self.addEventListener("install",function(e){e.waitUntil(caches.open(SHELL).then(function(c){return c.addAll(PRE)}))});
self.addEventListener("message",function(e){if(e.data==="vr-update")self.skipWaiting()});
self.addEventListener("activate",function(e){e.waitUntil(caches.keys().then(function(ks){return Promise.all(ks.filter(function(k){
return k.indexOf("vr-shell-")===0&&k!==SHELL}).map(function(k){return caches["delete"](k)}))}).then(function(){return self.clients.claim()}))});
function key(u){return u.origin+u.pathname}
function trim(name,max){return caches.open(name).then(function(c){return c.keys().then(function(ks){var x=ks.length-max;
return Promise.all(ks.slice(0,x>0?x:0).map(function(k){return c["delete"](k)}))})})}
function keep(name,max,k,res){if(!res||!res.ok||res.type!=="basic"||res.redirected||res.status!==200)return;
var cc=res.headers.get("Cache-Control")||"";if(/no-store/.test(cc))return;var copy=res.clone();
caches.open(name).then(function(c){return c.put(k,copy)}).then(function(){return trim(name,max)})["catch"](function(){})}
function page(req,u){return fetch(req).then(function(res){keep(PAGES,MAXP,key(u),res);return res})["catch"](function(){
return caches.match(key(u),{cacheName:PAGES}).then(function(hit){return hit||caches.match("/offline/")}).then(function(hit){
return hit||new Response("Offline",{status:503,headers:{"Content-Type":"text/plain"}})})})}
function netFirst(req,u){return fetch(req).then(function(res){keep(FILES,MAXF,key(u),res);return res})["catch"](function(err){
return caches.match(key(u),{cacheName:FILES}).then(function(hit){if(hit)return hit;throw err})})}
function cacheFirst(req,u){return caches.match(key(u),{cacheName:FILES}).then(function(hit){return hit||fetch(req).then(function(res){
keep(FILES,MAXF,key(u),res);return res})})}
self.addEventListener("fetch",function(e){var r=e.request;if(r.method!=="GET")return;var u=new URL(r.url);
if(u.origin!==self.location.origin)return;if(/^\\/(?:e|v)\\//.test(u.pathname)||u.pathname==="/sw.js")return;
if(r.headers.get("range")||/\\.(?:mp4|webm|mov|m4v|mp3)$/i.test(u.pathname))return;
if(r.mode==="navigate"){e.respondWith(page(r,u));return}
if(/^\\/(?:fonts|icons)\\//.test(u.pathname)){e.respondWith(cacheFirst(r,u));return}
if(/\\.(?:js|css|json|png|jpe?g|webp|avif|svg|ico|woff2?)$/i.test(u.pathname))e.respondWith(netFirst(r,u))});
"""

# Kill switch (APP_ENABLED = False): every browser that has the worker deletes our caches and unregisters it.
SW_OFF = """/* Vice Replay service worker: switched off (studio/siteapp.py APP_ENABLED = False) */
self.addEventListener("install",function(){self.skipWaiting()});
self.addEventListener("activate",function(e){e.waitUntil(caches.keys().then(function(ks){return Promise.all(ks.filter(function(k){
return k.indexOf("vr-")===0}).map(function(k){return caches["delete"](k)}))}).then(function(){return self.registration.unregister()}))});
"""

# Kill switch for pages still holding the old script in a browser cache: unregister instead of registering.
APP_OFF = """/* Vice Replay app layer: switched off (studio/siteapp.py APP_ENABLED = False) */
if("serviceWorker" in navigator)navigator.serviceWorker.getRegistrations().then(function(rs){rs.forEach(function(r){r.unregister()})})["catch"](function(){});
"""

APP_JS = """/* Vice Replay app layer (studio/siteapp.py): service worker, update prompt, install, offline notice, app bar. */
(function(){var d=document,es=(d.documentElement.lang||"").indexOf("es")===0,N=navigator,W=window;
var T=es?{upd:"Hay una versión nueva de Vice Replay.",go:"Actualizar",later:"Después",off:"Sin conexión: estás viendo una copia guardada.",
inst:"Instalar la app",instd:"Abre Vice Replay como una app: el mapa y tu progreso a un toque.",ios:"En iPhone: toca Compartir y luego «Agregar a pantalla de inicio».",
nav:"Navegación de la app",back:"Atrás",home:"Inicio",map:"Mapa",prog:"Progreso",H:"/es/",M:"/es/guias/mapa-gta-6/",P:"/es/progreso/"}
:{upd:"A new version of Vice Replay is ready.",go:"Update",later:"Later",off:"You're offline: this is a saved copy.",
inst:"Install the app",instd:"Open Vice Replay like an app: the map and your progress one tap away.",ios:"On iPhone: tap Share, then “Add to Home Screen”.",
nav:"App navigation",back:"Back",home:"Home",map:"Map",prog:"Progress",H:"/",M:"/guides/gta-6-map-leonida-places/",P:"/progress/"};
var css=".vr-bar{position:fixed;left:0;right:0;bottom:0;z-index:50;display:flex;flex-wrap:nowrap;gap:0;margin:0;justify-content:space-around;background:#0d0717;border-top:1px solid #3a2a55;padding:4px 4px calc(4px + env(safe-area-inset-bottom))}"
+".vr-bar a,.vr-bar button{flex:1;min-height:48px;display:flex;align-items:center;justify-content:center;color:#f4ecff;background:none;border:0;font-family:inherit;font-weight:700;font-size:14px;line-height:1.2;text-decoration:none;cursor:pointer}"
+".vr-bar [aria-current]{color:#00e5d2}body.vr-app{padding-bottom:calc(64px + env(safe-area-inset-bottom))}"
+".vr-toast{position:fixed;left:12px;right:12px;bottom:calc(16px + env(safe-area-inset-bottom));z-index:60;max-width:520px;margin:0 auto;background:#1c1030;color:#f4ecff;border:2px solid #ff1f8e;border-radius:14px;padding:12px 14px;display:flex;flex-wrap:wrap;gap:10px;align-items:center;box-shadow:0 6px 24px rgba(0,0,0,.5)}"
+"body.vr-app .vr-toast{bottom:calc(76px + env(safe-area-inset-bottom))}.vr-toast span{flex:1 1 200px}.vr-toast button,.vr-inst button{min-height:44px;padding:8px 16px;border-radius:999px;border:2px solid #00e5d2;background:transparent;color:#00e5d2;font-family:inherit;font-weight:700;font-size:15px;line-height:1;cursor:pointer}"
+".vr-toast button.go{background:#d6006f;border-color:#d6006f;color:#fff}.vr-inst{display:flex;flex-wrap:wrap;gap:8px 12px;align-items:center;margin:0 0 16px}.vr-inst small{color:#c9b8e6}";
function style(){if(d.getElementById("vr-app-css"))return;var s=d.createElement("style");s.id="vr-app-css";s.textContent=css;d.head.appendChild(s)}
function ev(n){try{if(localStorage.getItem("vr-no-count")||sessionStorage.getItem("vr-ev-"+n))return;sessionStorage.setItem("vr-ev-"+n,"1")}catch(e){return}
var f=d.createElement("iframe");f.src="/e/"+n+"/";f.hidden=true;f.tabIndex=-1;f.title="";f.setAttribute("aria-hidden","true");d.body.appendChild(f);
setTimeout(function(){if(f.parentNode)f.parentNode.removeChild(f)},8000)}
function toast(msg,go,fn){style();var old=d.querySelector(".vr-toast");if(old)old.remove();var t=d.createElement("div");t.className="vr-toast";t.setAttribute("role","status");
var s=d.createElement("span");s.textContent=msg;t.appendChild(s);if(go){var b=d.createElement("button");b.type="button";b.className="go";b.textContent=go;b.onclick=function(){t.remove();fn()};t.appendChild(b);
var l=d.createElement("button");l.type="button";l.textContent=T.later;l.onclick=function(){t.remove()};t.appendChild(l)}d.body.appendChild(t)}
var app=(W.matchMedia&&W.matchMedia("(display-mode: standalone)").matches)||N.standalone===true;
function bar(){style();d.body.classList.add("vr-app");var n=d.createElement("nav");n.className="vr-bar";n.setAttribute("aria-label",T.nav);
var b=d.createElement("button");b.type="button";b.textContent="← "+T.back;b.onclick=function(){if(history.length>1)history.back();else location.href=T.H};n.appendChild(b);
[[T.home,T.H],[T.map,T.M],[T.prog,T.P]].forEach(function(x){var a=d.createElement("a");a.href=x[1];a.textContent=x[0];if(location.pathname===x[1])a.setAttribute("aria-current","page");n.appendChild(a)});d.body.appendChild(n)}
var here=[T.H,T.P].indexOf(location.pathname)>-1,prompt=null;
function spot(){var m=d.querySelector("main .lede")||d.querySelector(".hrow")||d.querySelector("main h1");return m}
function offer(node){if(app||!here||d.querySelector(".vr-inst"))return;var at=spot();if(!at)return;style();var w=d.createElement("div");w.className="vr-inst";w.appendChild(node);
var s=d.createElement("small");s.textContent=T.instd;w.appendChild(s);at.parentNode.insertBefore(w,at.nextSibling)}
W.addEventListener("beforeinstallprompt",function(e){if(!here)return;e.preventDefault();prompt=e;var b=d.createElement("button");b.type="button";b.textContent="📲 "+T.inst;
b.onclick=function(){if(!prompt)return;prompt.prompt();prompt.userChoice.then(function(){prompt=null;var w=d.querySelector(".vr-inst");if(w)w.remove()})};offer(b)});
W.addEventListener("appinstalled",function(){ev("install");var w=d.querySelector(".vr-inst");if(w)w.remove()});
function start(){try{if(sessionStorage.getItem("vr-ans")){sessionStorage.removeItem("vr-ans");ev("answer")}}catch(e){}
if(app){bar();ev("standalone")}else if(here&&/iphone|ipad|ipod/i.test(N.userAgent)&&!W.MSStream&&!("onbeforeinstallprompt" in W)){var s=d.createElement("span");s.textContent="📲 "+T.ios;offer(s)}
if(N.onLine===false)toast(T.off);W.addEventListener("offline",function(){toast(T.off)});
if(!("serviceWorker" in N))return;var asked=false;
N.serviceWorker.register("/sw.js").then(function(reg){function ask(w){toast(T.upd,T.go,function(){asked=true;w.postMessage("vr-update")})}
if(reg.waiting&&N.serviceWorker.controller)ask(reg.waiting);reg.addEventListener("updatefound",function(){var w=reg.installing;if(w)w.addEventListener("statechange",function(){
if(w.state==="installed"&&N.serviceWorker.controller)ask(w)})})})["catch"](function(){});
N.serviceWorker.addEventListener("controllerchange",function(){if(asked){asked=false;location.reload()}})}
if(d.readyState==="loading")d.addEventListener("DOMContentLoaded",start);else start()})();
"""


def manifest(lang):
    m = MANIFEST[lang]
    return {"id": m["id"], "name": m["name"], "short_name": m["short_name"], "description": m["description"],
            "lang": m["lang"], "dir": "ltr", "start_url": m["start_url"], "scope": "/", "display": "standalone",
            "background_color": COLOR, "theme_color": COLOR, "categories": ["games", "entertainment"],
            "icons": [{"src": "/icons/icon-192.png", "sizes": "192x192", "type": "image/png", "purpose": "any"},
                      {"src": "/icons/icon-512.png", "sizes": "512x512", "type": "image/png", "purpose": "any"},
                      {"src": "/icons/icon-512.png", "sizes": "512x512", "type": "image/png", "purpose": "maskable"}],
            "shortcuts": [{"name": n, "url": u} for n, u in m["shortcuts"]]}


def manifest_path(lang):
    return "/es/site.webmanifest" if lang == "es" else "/site.webmanifest"


def version():
    """Changes only when the app shell changes (worker, app script, offline page), so visitors aren't asked to
    update after every content build."""
    return hashlib.sha256((SW_JS + APP_JS + OFFLINE_HTML).encode()).hexdigest()[:10]


def sw_js(enabled=None):
    return SW_JS.replace("__V__", version()) if (APP_ENABLED if enabled is None else enabled) else SW_OFF


def inject(doc, lang, enabled=None):
    """Adds/updates the app tags in one page's <head>; idempotent. Returns the page unchanged for redirects."""
    if 'http-equiv="refresh"' in doc or "</head>" not in doc:
        return doc
    on = APP_ENABLED if enabled is None else enabled
    mref = f'<link rel="manifest" href="{manifest_path(lang)}">'
    doc = re.sub(r'<link rel="manifest" href="[^"]*">', mref, doc)
    doc = re.sub(r'<link rel="apple-touch-icon" href="[^"]*">', '<link rel="apple-touch-icon" href="/icons/apple-touch-icon.png">', doc)
    doc = re.sub(r'<script src="/js/vr-app\.js" defer></script>\n?', "", doc)
    add = ""
    if mref not in doc:
        add += mref
    if 'rel="apple-touch-icon"' not in doc:
        add += '<link rel="apple-touch-icon" href="/icons/apple-touch-icon.png">'
    if 'name="theme-color"' not in doc:
        add += f'<meta name="theme-color" content="{COLOR}">'
    if on:
        add += '<script src="/js/vr-app.js" defer></script>'
    return doc.replace("</head>", add + "\n</head>", 1) if add else doc


def _write(path, data):
    """Write only when the bytes differ (keeps the site checkout clean between identical builds)."""
    os.makedirs(os.path.dirname(path), exist_ok=True)
    raw = data.encode("utf-8") if isinstance(data, str) else data
    try:
        if open(path, "rb").read() == raw:
            return False
    except OSError:
        pass
    open(path, "wb").write(raw)
    return True


def icons(site, studio):
    from io import BytesIO
    from PIL import Image
    src = Image.open(os.path.join(studio, ICON_SRC)).convert("RGB")
    for name, size in ICONS:
        buf = BytesIO()
        src.resize((size, size), Image.LANCZOS).save(buf, "PNG", optimize=True)
        _write(os.path.join(site, "icons", name), buf.getvalue())


def apply(site, studio, enabled=None):
    """The whole app layer for one build. Returns the number of pages whose head changed."""
    on = APP_ENABLED if enabled is None else enabled
    for lang in ("en", "es"):
        _write(os.path.join(site, manifest_path(lang).lstrip("/")),
               json.dumps(manifest(lang), ensure_ascii=False, separators=(",", ":")))
    icons(site, studio)
    _write(os.path.join(site, "sw.js"), sw_js(on))
    _write(os.path.join(site, "js", "vr-app.js"), APP_JS if on else APP_OFF)
    _write(os.path.join(site, "offline", "index.html"), OFFLINE_HTML)
    n = 0
    for root, dirs, files in os.walk(site):
        dirs[:] = [x for x in dirs if x != ".git"]
        for f in files:
            if not f.endswith(".html"):
                continue
            fp = os.path.join(root, f)
            rel = os.path.relpath(fp, site).replace(os.sep, "/")
            if SKIP.match(rel) or rel.startswith("offline/"):
                continue
            doc = open(fp, encoding="utf-8").read()
            lang = "es" if re.search(r'<html lang="es', doc) else "en"
            new = inject(doc, lang, on)
            if new != doc:
                open(fp, "w", encoding="utf-8").write(new)
                n += 1
    return n
