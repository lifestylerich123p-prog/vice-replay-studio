/* Vice Replay interactive map: Rockstar's official Leonida map (HD tiles) + our pins. Leaflet 1.9.4, self-hosted.
   Nov 24: "mark as found" progress (saved in this browser only), a found counter and "hide found", like the big
   GTA 6 map sites (MapGenie, GTABase). Nov 29: each spot links our PUBLIC video about it, "Save" favourites (this
   browser only) and one daily "Today's spot" (the returning-visitor test: a new unfound spot every day, no account).
   MAP V2 (Dec 7 release; served only by a VR_MAP_V2=1 build, docs/DEC7-RELEASE.md): a fork of vr-map.js. Changes:
   registry status label in every popup (the words come from the page data, built from the location registry),
   dashed ring on approximate pins, accent-insensitive + one-typo search (vr-fold.js), "Copy link" with a fallback,
   Fullscreen API with a CSS fallback, 24 px+ pins when zoomed out. Storage keys, pin ids and #pin-id links unchanged. */
(function () {
  var el = document.getElementById("vrmap"), data = document.getElementById("vrpins");
  if (!el || !data || !window.L) return;
  var F = window.VRF || {fold: function (s) { return String(s || "").toLowerCase(); },  // vr-fold.js missing: v1 matching
    words: function (q) { return String(q || "").trim() ? [q] : []; },
    match: function (h, q) { return h.indexOf(String(q || "").toLowerCase().trim()) >= 0; }};
  var D = JSON.parse(data.textContent), es = D.lang === "es", W = D.w, H = D.h, Z = 5;
  var phone = window.matchMedia && window.matchMedia("(max-width: 640px)").matches;
  // Dec 7 live audit (desktop): the always-open Layers panel covered 36-46% of the 688 px page-column map on laptops and
  // blocked 26-42 of the 52 pins at first view. A map narrower than 760 px starts with the panel closed behind the same
  // "Layers & search" button as phones (CSS #vrmap.vrcompact); a wide map (full screen on a big screen) keeps it open.
  var compact = phone || el.clientWidth < 760;
  if (compact) el.classList.add("vrcompact");
  var T = es ? {found: "Encontrado", mark: "Marcar como encontrado", unmark: "Desmarcar", count: "Encontrados",
                hide: "Ocultar encontrados", reset: "Borrar progreso", sure: "¿Borrar tu progreso?",
                search: "Buscar en el mapa…", next: "Siguiente sin encontrar →", none: "¡Todo encontrado!",
                layers: "Capas y búsqueda", copy: "Copiar enlace", copied: "¡Enlace copiado!", full: "Pantalla completa",
                tap: "Toca el mapa para moverlo", watch: "Ver nuestro video", guide: "Ver la guía en video",
                fav: "Guardar", faved: "Guardado", favs: "Solo guardados", today: "🎯 Lugar del día",
                tomorrow: "Mañana hay otro", todayDone: "¡Ya lo encontraste! Mañana hay otro",
                chap: "Mi capítulo", chapAll: "Todos", needs: "Desde el capítulo", src: "Fuentes (guías)",
                nearest: "📍 El más cercano sin encontrar", route: "🧭 Ruta: 5 cercanos", readGuide: "📖 Leer la guía",
                routeNote: "Orden en línea recta entre pines, no por carreteras del juego.",
                fullExit: "Salir de pantalla completa", copyManual: "Copia este enlace:", approx: "zona aproximada",
                noSave: "Este navegador no está guardando tu progreso: tus marcas duran solo hasta que cierres esta página. Para " +
                  "conservarlas, sal de la ventana privada, permite los datos del sitio o libera espacio.",
                gotIt: "¡Encontrado!", seeAll: "Ver mi progreso →", progUrl: "/es/progreso/",
                here: "pines aquí: elige uno", pickAll: "pines en este lugar"}
             : {found: "Found", mark: "Mark as found", unmark: "Unmark", count: "Found", hide: "Hide found",
                reset: "Reset progress", sure: "Reset your progress?", search: "Search the map…",
                next: "Next unfound →", none: "All found!", layers: "Layers & search", copy: "Copy link",
                copied: "Link copied!", full: "Full screen", tap: "Tap the map to move it", watch: "Watch our video",
                guide: "Watch the video guide", fav: "Save", faved: "Saved", favs: "Only saved", today: "🎯 Today's spot",
                tomorrow: "A new one tomorrow", todayDone: "You found it! A new one tomorrow",
                chap: "My chapter", chapAll: "All", needs: "From Chapter", src: "Sources (guides)",
                nearest: "📍 Nearest unfound", route: "🧭 Route: 5 nearby", readGuide: "📖 Read the guide",
                routeNote: "Straight-line order between pins, not in-game roads.",
                fullExit: "Exit full screen", copyManual: "Copy this link:", approx: "approximate area",
                noSave: "This browser isn't saving your progress: your marks last only until you close this page. To keep them, " +
                  "leave the private window, allow site data or free up storage.",
                gotIt: "Found!", seeAll: "See my progress →", progUrl: "/progress/",
                here: "pins here: choose one", pickAll: "pins at this spot"};
  var ST = D.st || {}, PR = D.pr || {};  // status label HTML + precision notes, built from the location registry
  var KEY = "vr-map-found", HIDE = "vr-map-hide-found", FAV = "vr-map-saved", CHAP = "vr-map-chapter";
  // Dec 7 live audit: a saved value of the wrong shape ("null", broken text) stopped the whole map (no pins). The
  // wrong shape is ignored, a list of ids is read as ids, and unreadable text is kept once under <key>-unreadable
  // instead of being overwritten by the next save.
  function load(k, d) {
    var raw, v;
    try { raw = localStorage.getItem(k); } catch (e) { return d; }
    if (!raw) return d;
    try { v = JSON.parse(raw); } catch (e) { v = undefined; }
    if (typeof d === "object") {
      if (Array.isArray(v)) { var o = {}; v.forEach(function (x) { if (typeof x === "string") o[x] = 1; }); v = o; }
      if (v && typeof v === "object") return v;
    } else if (typeof v === typeof d) return v;
    if (v !== null && k.indexOf("-unreadable") < 0 && !load(k + "-unreadable", "")) save(k + "-unreadable", raw);
    return d;
  }
  // Dec 7 live audit: in a private window or with full storage, "Mark as found" looked saved but wasn't. Progress
  // still works for this visit (kept in memory); the first failed save says so once. Dec 27: without the old link to a
  // backup: the Progress page can't see marks this browser refuses to save, so that backup was empty.
  var warned = false;
  var held = {};   // what this browser refused to save: for a list {id: 1 or 0} (marked or unmarked), else the value
  function save(k, v) {
    try { localStorage.setItem(k, JSON.stringify(v)); delete held[k]; return true; } catch (e) {
      hold(k, v); if (!warned) { warned = true; noSave(); } return false;
    }
  }
  function hold(k, v) {   // keep only the difference: it is put back on top of what is saved, never instead of it
    held[k] = v;
    if (!v || typeof v !== "object") return;
    var old = load(k, {}), h = held[k] = {}, i;
    for (i in v) if (!old[i]) h[i] = 1;
    for (i in old) if (!v[i]) h[i] = 0;
  }
  function now(k, d) {
    var v = load(k, d), h = held[k], i;
    if (h === undefined) return v;
    if (typeof d !== "object") return h;
    for (i in h) if (h[i]) v[i] = 1; else delete v[i];
    return v;
  }
  function noSave() {
    var w = L.DomUtil.create("div", "vrwarn", el);
    w.setAttribute("role", "alert");
    w.style.cssText = "position:absolute;left:8px;right:8px;bottom:26px;z-index:850;background:#2a0a1c;color:#fff;" +
      "border:2px solid #ff1f8e;border-radius:10px;padding:8px 10px;font:600 13px/1.4 var(--body,sans-serif)";
    w.textContent = T.noSave;
    L.DomEvent.disableClickPropagation(w);
  }
  // Jan 1 (outside viewer): the popup closed after "Mark as found" and nothing said it worked. A small note says so
  // with the count and a link to the Progress page, then goes away.
  var said, saidT;
  function sayFound(n, all) {
    if (!said) {
      said = L.DomUtil.create("div", "vrsaid", el);
      said.setAttribute("role", "status");
      said.style.cssText = "position:absolute;left:8px;right:8px;z-index:1001;max-width:340px;margin:0 auto;pointer-events:none;" +
        "background:#10261f;color:#fff;border:2px solid #00e5d2;border-radius:10px;padding:2px 10px;text-align:center;" +
        "font:600 14px/1.4 var(--body,sans-serif)";
      L.DomEvent.disableClickPropagation(said);
    }
    // under the top buttons, never over the spot just marked (it lands in the lower third); taps go through to the pins
    said.style.top = topBand() + 8 + "px";
    said.hidden = false;
    said.innerHTML = "✓ " + T.gotIt + " " + n + "/" + all + ' · <a href="' + T.progUrl +
      '" style="color:#7ff5ea;display:inline-block;padding:12px 2px;pointer-events:auto">' + T.seeAll + "</a>";
    clearTimeout(saidT);
    saidT = setTimeout(function () { said.hidden = true; }, 7000);
  }
  var found = load(KEY, {}), hideFound = load(HIDE, false), fav = load(FAV, {}), onlyFav = false, myChap = load(CHAP, 0);
  // Dec 27: the story has five chapters (content/research/2026-12-27/checked-answers.json); the menu offered seven. A
  // saved 6 or 7 counts as the last one: nothing is hidden, and the saved value stays until the player picks another.
  var LAST = 5;
  myChap = Math.min(myChap, LAST);
  // Nov 29 (owner: measure real feature use, privacy-preserving): count THAT a feature was used, never what, where
  // or by whom: at most once per page view for each kind, by loading a blank counted page /e/<kind>/ (fixed names
  // only: no spot, no progress, no id travels; nothing extra is stored on the device). Off when this browser chose
  // "don't count me" on /privacy/. Cloudflare's cookieless counter does the counting.
  // Nov 30 privacy gate: "first" and "catdone" were RETIRED because they were derived from the progress saved in
  // the browser (no tracker progress may leave the device without consent). Only the action itself is counted.
  var EVENTS = {mark: 1, uncompleted: 1, filter: 1, reset: 1, vehicle: 1, guide: 1, export: 1, import: 1, route: 1}, SENT = window.vrSent = window.vrSent || {};   // shared with the "Found it?" block when both are on one page
  function vrEvent(name) {
    if (!EVENTS[name] || SENT[name]) return;
    SENT[name] = 1;
    try { if (localStorage.getItem("vr-no-count")) return; } catch (e) { return; }
    var f = document.createElement("iframe");
    f.src = "/e/" + name + "/";
    f.hidden = true; f.tabIndex = -1; f.title = ""; f.setAttribute("aria-hidden", "true");
    document.body.appendChild(f);
    setTimeout(function () { if (f.parentNode) f.parentNode.removeChild(f); }, 8000);
  }


  // Dec 27: a visitor who asked their device for less motion gets no camera flights, smooth scrolling or zoom animation
  var calm = !!(window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches);
  var map = L.map(el, {zoomAnimation: !calm, fadeAnimation: !calm, inertia: !calm, crs: L.CRS.Simple, minZoom: 0, maxZoom: 6, zoomSnap: 0.25, zoomDelta: 0.5,
                       wheelPxPerZoomLevel: 90, attributionControl: true});
  var bounds = L.latLngBounds(map.unproject([0, H], Z), map.unproject([W, 0], Z));
  L.tileLayer("/img/map/{z}/{x}/{y}.webp", {bounds: bounds, noWrap: true, maxNativeZoom: Z, maxZoom: 6, tileSize: 256,
    attribution: es ? "Mapa: Rockstar Games (oficial) · pines: Vice Replay" : "Map: Rockstar Games (official) · pins: Vice Replay"}).addTo(map);
  map.fitBounds(bounds);
  var small = function () { el.classList.toggle("vrsmall", map.getZoom() < 1.75); };
  map.on("zoomend", small);
  small();
  map.setMaxBounds(bounds.pad(0.15));
  // Dec 7 live audit (phones): a popup near the top of the map sat under the zoom / full-screen / "Layers" buttons
  // (place name cut, × unreachable) because the edge limit pulled the map back after Leaflet panned to fit it. While a
  // popup is open the limit is relaxed, the popup keeps clear of those buttons and is never taller than the map.
  var popOpen = null;
  var asked = 0;   // how often the visitor opened the "Layers & search" panel
  function topBand(only) {   // how far down the map's top buttons reach (only: just those matching that selector)
    var top = el.getBoundingClientRect().top, b = 0;
    [].forEach.call(el.querySelectorAll(".leaflet-top .leaflet-control"), function (c) {
      var r = c.getBoundingClientRect();
      if (r.height && r.height < el.clientHeight / 2 && (!only || c.matches(only))) b = Math.max(b, r.bottom - top);
    });
    return b;
  }
  var KEEP = ".vrlegend:not(.open)";   // phones: the closed "Layers & search" button never steps aside (search again)
  // Any button or panel a popup still overlaps (desktop: the open "Layers" panel covered the × and "Copy link") steps
  // aside while that popup is open; the attribution line stays.
  function uncover() {
    var pop = popOpen && popOpen.getElement(), r = pop && pop.getBoundingClientRect();
    [].forEach.call(el.querySelectorAll(".leaflet-control:not(.leaflet-control-attribution), .vrhint"), function (c) {
      c.style.visibility = "";
      if (compact && c.matches(KEEP)) return;
      var q = c.getBoundingClientRect();
      c.style.visibility = r && q.width && q.left < r.right && q.right > r.left && q.top < r.bottom && q.bottom > r.top ? "hidden" : "";
    });
  }
  map.on("popupopen", function (e) {
    popOpen = e.popup;
    if (said) said.hidden = true;
    if (compact) {
      // Always below the "Layers" button (scrolling inside only when very tall); below every button when it fits there,
      // otherwise the zoom / full-screen buttons it overlaps step aside until it closes (uncover). Leaflet keeps 20 px
      // under a popup for its tip and 5 px from the map's edge.
      var o = e.popup.options, all = topBand() + 8, keep = topBand(KEEP) + 8;
      o.maxWidth = Math.max(160, Math.min(260, el.clientWidth - 64));
      o.maxHeight = Math.max(120, el.clientHeight - keep - 70);
      map.setMaxBounds(bounds.pad(1));
      e.popup.update();
      o.autoPanPaddingTopLeft = L.point(10, e.popup.getElement().offsetHeight + 28 + all <= el.clientHeight ? all : keep);
      e.popup.update();
    }
    uncover();
  });
  map.on("moveend zoomend", function () { if (popOpen) uncover(); });
  map.on("popupclose", function (e) {
    if (popOpen === e.popup) popOpen = null;
    uncover();
    if (compact) setTimeout(function () { if (!popOpen) map.setMaxBounds(bounds.pad(0.15)); }, 0);
  });
  if (L.Browser.touch && phone) {  // Nov 24 review: a swipe over the map moved the map, not the page
    map.dragging.disable();
    var hint = L.DomUtil.create("div", "vrhint", el);
    hint.textContent = T.tap;
    map.once("click", function () { map.dragging.enable(); hint.parentNode && hint.parentNode.removeChild(hint); });
  }
  map.attributionControl.setPrefix(false);

  var layers = {}, markers = {}, catOn = {}, query = "";
  var NOTRACK = {places: 1};  // Nov 24 review: cities/regions aren't things to "find"; keep them out of progress
  var tracked = D.pins.filter(function (p) { return !NOTRACK[p.cat]; });
  var want = (function () {  // ?layer=mods or a page that opens on one layer (data "only")
    try { var q = new URLSearchParams(location.search).get("layer"); if (q) return q.split(","); } catch (e) {}
    return D.only || null;
  })();
  D.cats.forEach(function (c) {
    layers[c.id] = L.layerGroup().addTo(map);
    catOn[c.id] = !want || want.indexOf(c.id) >= 0;
  });
  function guideHtml(p) {
    return p.g ? '<br><a class="vrwatch" data-guide href="' + p.g + '">' + T.readGuide + "</a>" : "";
  }
  function watchHtml(p) {
    if (!p.v) return guideHtml(p);
    var url = p.vl ? "https://www.youtube.com/watch?v=" + p.v : "https://www.youtube.com/shorts/" + p.v;
    return '<br><a class="vrwatch" href="' + url + '" target="_blank" rel="noopener">▶ ' + (p.vl ? T.guide : T.watch) + "</a>" + guideHtml(p);
  }
  // one spot a day, the same for everyone that day: a tracked spot picked by the date, skipping ones you found
  function todaySpot() {
    var day = Math.floor((Date.now() - new Date().getTimezoneOffset() * 60000) / 86400000);
    var start = (day * 101) % tracked.length;  // a prime above the number of spots, so every spot gets its day (7 with 63 spots showed only 9)
    for (var i = 0; i < tracked.length; i++) {
      var p = tracked[(start + i) % tracked.length];
      if (!found[p.id] && !(myChap && p.ch && p.ch > myChap)) return {p: p, done: false};
    }
    return {p: tracked[start], done: true};
  }
  function popupHtml(p) {
    var f = !!found[p.id], t = todaySpot();
    return (t.p.id === p.id ? '<span class="vrcount">' + T.today + "</span>" : "") +
      "<b>" + p.n + ". " + esc(p.t) + "</b>" + (f ? ' <span class="vrok">✓ ' + T.found + "</span>" : "") + "<br>" + esc(p.d) +
      (p.when ? "<br><i>" + esc(p.when) + "</i>" : "") + (p.ch ? '<br><span class="vrok">🔒 ' + T.needs + " " + p.ch + "</span>" : "") + watchHtml(p) +
      (p.st && ST[p.st] ? "<br>" + ST[p.st] : "") + (p.pr && PR[p.pr] ? '<br><small class="vrprec">' + PR[p.pr] + "</small>" : "") +
      (p.s ? '<br><small style="color:#6b5d80">' + T.src + ": " + esc(p.s) + "</small>" : "") +
      // Dec 7 growth phase (G1): the actions are one row; when a long popup scrolls on a phone, that row stays in view
      // at its bottom (map CSS: .leaflet-popup-scrolled .vract), so Mark as found / Copy link / Save never need a scroll.
      '<div class="vract">' + (NOTRACK[p.cat] ? "" : '<button type="button" class="vrbtn" data-found="' + p.id + '">' + (f ? T.unmark : "✓ " + T.mark) + "</button> ") +
      '<button type="button" class="vrlink" data-copy="' + p.id + '">🔗 ' + T.copy + "</button>" +
      '<button type="button" class="vrfav" data-fav="' + p.id + '">' + (fav[p.id] ? "★ " + T.faved : "☆ " + T.fav) + "</button></div>";
  }
  D.pins.forEach(function (p) {
    var c = D.cats.filter(function (x) { return x.id === p.cat; })[0];
    p._h = F.fold(p.t + " " + p.d + " " + (p.k || "") + " " + (p.r || ""));  // folded once: accents, case, punctuation
    var icon = L.divIcon({className: "vrpin" + (p.ap ? " vrapprox" : ""), html: '<b style="background:' + c.color + '">' + p.n + "</b>", iconSize: [30, 30], iconAnchor: [15, 15]});
    var label = p.ap ? p.t + " (" + T.approx + ")" : p.t;  // an approximate pin never reads as an exact spot
    var m = L.marker(map.unproject([p.x * W, p.y * H], Z), {icon: icon, title: label, alt: label})
      .bindPopup(function () { return popupHtml(p); }, {maxWidth: 260, autoPanPaddingTopLeft: L.point(10, compact ? 60 : 20)});
    m._vr = p;
    markers[p.n] = m;
    // v2: zoomed out, a tap on pins that sit on top of each other zooms in on them first, so each becomes its own
    // 24 px+ target; a pin on its own opens its popup as before (crowdTap below). Leaflet 1.9.4 is self-hosted (pinned).
    if (m._openPopup) {
      m.off("click", m._openPopup, m);
      m.on("click", function (e) { if (!crowdTap(m, e)) m._openPopup(e); });
    }
  });
  // Dec 23 (owner approval; docs/proposals/map-overlap-INVESTIGATION.md options B + C). No pin ever moves.
  // B: zoomed out, the tap zooms in as far as it takes to give the tapped pin room (up to zoom 6; it stopped at 4, so
  //    the Belville pins stayed stacked), never less than before (+2, up to 4).
  // C: from zoom 4, a pin still closer than CROWD px to others (or on the very same spot: no zoom separates those,
  //    studio/mapoverlap.py KNOWN) opens a small "pins here" chooser; its 44 px rows open the chosen pin's normal popup,
  //    so #anchor links, found / saved state and progress work exactly as before.
  var CROWD = 24, CHOOSE_FROM = 4;
  function wake() {   // the first tap on a phone map also lets it be dragged (the "Tap the map to move it" hint goes)
    if (!map.dragging.enabled()) map.dragging.enable();
    var hn = el.querySelector(".vrhint");
    if (hn) hn.parentNode.removeChild(hn);
  }
  function crowd(m) {   // visible pins closer than CROWD px to m (m first) + the distance to m's nearest visible pin
    var z = map.getZoom(), at = map.project(m.getLatLng(), z), near = [m], nearest = Infinity;
    D.pins.forEach(function (q) {
      var o = markers[q.n];
      if (o === m || !map.hasLayer(o)) return;
      var d = map.project(o.getLatLng(), z).distanceTo(at);
      if (d < CROWD) near.push(o);
      if (d < nearest) nearest = d;
    });
    return {near: near, nearest: nearest};
  }
  function crowdTap(m, e) {
    var c = crowd(m), z = map.getZoom(), top = map.getMaxZoom();
    if (c.near.length < 2) return false;
    wake();
    if (z >= CHOOSE_FROM) { chooser(m, c.near, e); return true; }
    // distances grow 2x per zoom level: the zoom where the nearest pin is CROWD px away, in whole zoomSnap (0.25) steps
    var room = c.nearest > 0 ? z + Math.log(CROWD / c.nearest) / Math.LN2 : Infinity;
    var to = room <= top ? Math.ceil(room * 4 + 0.01) / 4 : CHOOSE_FROM;  // never separate: stop where the chooser opens
    map.setView(m.getLatLng(), Math.min(top, Math.max(Math.min(z + 2, CHOOSE_FROM), to)));
    return true;
  }
  function esc(s) {
    return String(s == null ? "" : s).replace(/[&<>"]/g, function (ch) { return {"&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;"}[ch]; });
  }
  function chooser(m, near, e) {
    var cat = {};
    D.cats.forEach(function (c) { cat[c.id] = c; });
    var rows = near.map(function (o) { return o._vr; }).sort(function (a, b) { return a.n - b.n; }).map(function (p) {
      var f = !NOTRACK[p.cat] && !!found[p.id];
      return '<button type="button" class="vrpickrow" data-pick="' + p.n + '"><span class="vrpickn" style="background:' +
        cat[p.cat].color + '">' + p.n + "</span><span>" + esc(p.t) + "<small>" + esc(cat[p.cat].name) +
        (p.ap ? " · " + T.approx : "") + (f ? ' · <span class="vrok">✓ ' + T.found + "</span>" : "") +
        (fav[p.id] ? " · ★" : "") + "</small></span></button>";
    });
    var pop = L.popup({maxWidth: 260, className: "vrpickpop", autoPanPaddingTopLeft: L.point(10, compact ? 60 : 20)})
      .setLatLng(m.getLatLng())
      .setContent('<div class="vrpick" role="group" aria-label="' + near.length + " " + T.pickAll + '"><p class="vrpickh">' +
                  near.length + " " + T.here + "</p>" + rows.join("") + "</div>")
      .openOn(map);
    // opened from the keyboard (Enter on a pin): focus the first row so the list can be used without a pointer
    if (e && e.originalEvent && /^key/.test(e.originalEvent.type || "")) {
      var first = pop.getElement() && pop.getElement().querySelector("[data-pick]");
      if (first) first.focus();
    }
  }

  var counter, toggle, forced = 0;   // forced: the pin a link or "Next" opened; it shows even when a filter hides it
  // Dec 27 (saved progress was lost): this page read the saved lists once, at load, and wrote the whole list back on the
  // next tap. Marks or an imported backup added meanwhile on the Progress page (then Back) or in a second tab were
  // erased. Now every tap starts from what is saved at that moment, and the map redraws when that changed.
  function fresh() {
    found = now(KEY, {}); fav = now(FAV, {}); hideFound = now(HIDE, false); myChap = Math.min(now(CHAP, 0), LAST);
  }
  function resync() {
    fresh();
    var hide = el.querySelector("[data-hide]"), chap = el.querySelector("[data-chap]"), src = popOpen && popOpen._source;
    if (hide) hide.checked = !!hideFound;
    if (chap) chap.value = String(myChap);
    if (src && src._vr) popOpen.update();   // its "Mark as found" may have to say "Unmark" now
    refresh();
  }
  window.addEventListener("storage", function (e) { if (e.key === null || [KEY, HIDE, FAV, CHAP].indexOf(e.key) >= 0) resync(); });
  window.addEventListener("pageshow", function (e) { if (e.persisted) resync(); });   // Back: the browser kept the old page
  // Dec 7 audit follow-up: the "Layers" button counts the pins on the map now (search, layers, "hide found", favourites
  // and chapter filters included): "(52)" when every pin shows, "(3/52)" while a filter hides some.
  function layersLabel(shown) {
    return "☰ " + T.layers + " (" + (shown === D.pins.length ? shown : shown + "/" + D.pins.length) + ")";
  }
  function refresh() {
    var n = 0, shown = 0;
    D.pins.forEach(function (p) {
      var m = markers[p.n], f = !!found[p.id];
      if (f && !NOTRACK[p.cat]) n++;
      var show = p.n === forced || (catOn[p.cat] && !(hideFound && f) && (!onlyFav || fav[p.id]) &&
        !(myChap && p.ch && p.ch > myChap) && (!query || F.match(p._h, query)));
      if (show) shown++;
      if (show && !layers[p.cat].hasLayer(m)) m.addTo(layers[p.cat]);
      if (!show && layers[p.cat].hasLayer(m)) layers[p.cat].removeLayer(m);
      var ic = m.getElement && m.getElement();
      if (ic) ic.classList.toggle("vrdone", f);
    });
    if (counter) counter.textContent = T.count + ": " + n + "/" + tracked.length;
    if (toggle) toggle.textContent = layersLabel(shown);
    var nf = Object.keys(fav).length, fc = document.querySelector(".vrlegend [data-favcnt]");
    if (fc) fc.textContent = " " + nf;
    var tb = document.querySelector(".vrlegend [data-today]");
    if (tb && tracked.length) {
      var t = todaySpot();
      tb.setAttribute("data-today", t.p.n);
      tb.innerHTML = T.today + ": " + t.p.n + ". " + esc(t.p.t) + "<small>" + (t.done || found[t.p.id] ? T.todayDone : T.tomorrow) + "</small>";
    }
    D.cats.forEach(function (c) {
      if (NOTRACK[c.id]) return;
      var all = D.pins.filter(function (p) { return p.cat === c.id; });
      var got = all.filter(function (p) { return found[p.id]; }).length;
      var s = document.querySelector('.vrlegend [data-cnt="' + c.id + '"]');
      if (s) s.textContent = " " + got + "/" + all.length;
    });
    [].slice.call(document.querySelectorAll("[data-pin]")).forEach(function (a) {
      var p = D.pins[a.getAttribute("data-pin") - 1];
      if (p) a.parentNode.classList.toggle("vrdone-item", !!found[p.id]);
    });
  }
  // v2: the clipboard API answers later (and refuses on http:// or without permission): say "copied" only when it
  // worked; otherwise show the link in a selected text box inside the popup (and try the older copy command). The box
  // is added to the open popup's DOM (popup.update() would rebuild the content and drop it; the popup grows upwards).
  function copyLink(url, btn) {
    function ok() { btn.textContent = "✓ " + T.copied; }
    function manual() {
      var box = btn.parentNode && btn.parentNode.querySelector(".vrcopybox");
      if (!box) {
        box = document.createElement("input");
        box.type = "text"; box.readOnly = true; box.className = "vrcopybox";
        box.setAttribute("aria-label", T.copyManual);
        btn.parentNode.appendChild(box);
      }
      box.value = url;
      box.focus(); box.select();
      var done = false;
      try { done = !!(document.execCommand && document.execCommand("copy")); } catch (e) { done = false; }
      btn.textContent = done ? "✓ " + T.copied : T.copyManual;
    }
    if (navigator.clipboard && navigator.clipboard.writeText && window.isSecureContext !== false) {
      try { navigator.clipboard.writeText(url).then(ok, manual); } catch (e) { manual(); }
    } else {
      manual();
    }
  }
  // Nov 29 fix: one click handler for the popup buttons, on the map in the capture phase (Leaflet stops clicks from
  // bubbling out of popups). Per-popup listeners were lost when Leaflet rebuilt an open popup's content, e.g. while
  // typing more letters of a search that already matched one spot ("shoe store", "zapatos"): the buttons went dead.
  el.addEventListener("click", function (ev) {
    var gl = ev.target && ev.target.closest ? ev.target.closest("[data-guide]") : null;
    if (gl) { vrEvent("guide"); return; }
    // Dec 23: a "pins here" row opens that pin's own popup (the chooser closes; nothing else changes)
    var pick = ev.target && ev.target.closest ? ev.target.closest("[data-pick]") : null;
    if (pick && pick.closest(".leaflet-popup")) {
      var pm = markers[pick.getAttribute("data-pick")];
      if (pm) pm.openPopup();
      return;
    }
    var t = ev.target && ev.target.closest ? ev.target.closest("[data-copy],[data-fav],[data-found]") : null;
    if (!t || !t.closest(".leaflet-popup")) return;
    if (t.hasAttribute("data-copy")) {
      var url = location.origin + location.pathname + "#" + t.getAttribute("data-copy");
      if (history.replaceState) history.replaceState(null, "", "#" + t.getAttribute("data-copy"));
      copyLink(url, t);
    } else if (t.hasAttribute("data-fav")) {
      var fid = t.getAttribute("data-fav"), keep = !fav[fid];   // what the button says, before reading what is saved
      fresh();
      if (keep) fav[fid] = 1; else delete fav[fid];
      save(FAV, fav);
      t.textContent = fav[fid] ? "★ " + T.faved : "☆ " + T.fav;
      refresh();
    } else {
      var id = t.getAttribute("data-found"), got = !found[id];
      fresh();
      if (got) found[id] = 1; else delete found[id];
      save(KEY, found);
      if (!found[id]) vrEvent("uncompleted");
      if (found[id]) {
        vrEvent("mark");
        if (!warned) sayFound(tracked.filter(function (p) { return found[p.id]; }).length, tracked.length);
      } else if (said) said.hidden = true;
      forced = 0;           // "Hide found" may hide the spot just marked
      map.closePopup();     // its text is built again each time it opens
      refresh();
      window.dispatchEvent(new StorageEvent("storage", {key: KEY}));   // a "Found it?" block on this page hears it here
    }
  }, true);

  // v2 full screen: the CSS class does the layout in every case (instant, and the fallback where the Fullscreen API is
  // missing, e.g. iPhone Safari, or refused); the API, where it exists, also hides the browser bars.
  function fsElement() { return document.fullscreenElement || document.webkitFullscreenElement || null; }
  function setFull(on) {
    el.classList.toggle("vrfull", on);
    document.body.classList.toggle("vrnoscroll", on);
    [].forEach.call(el.querySelectorAll("[data-full]"), function (b) {
      b.setAttribute("aria-pressed", on ? "true" : "false");
      if (b.classList.contains("vrfs")) { b.textContent = on ? "✕" : "⛶"; b.title = on ? T.fullExit : T.full; b.setAttribute("aria-label", b.title); }
      else b.textContent = (on ? "✕ " + T.fullExit : "⛶ " + T.full);
    });
    setTimeout(function () { map.invalidateSize(); }, 60);
  }
  function toggleFull() {
    if (el.classList.contains("vrfull")) {
      var ex = document.exitFullscreen || document.webkitExitFullscreen;
      if (fsElement() === el && ex) { try { var r0 = ex.call(document); if (r0 && r0["catch"]) r0["catch"](function () { setFull(false); }); } catch (e) { setFull(false); } }
      else setFull(false);
      return;
    }
    setFull(true);
    var rq = el.requestFullscreen || el.webkitRequestFullscreen;
    if (rq) { try { var r = rq.call(el); if (r && r["catch"]) r["catch"](function () { /* CSS full screen stays */ }); } catch (e) { /* CSS */ } }
  }
  function fsChange() { if (fsElement() !== el && el.classList.contains("vrfull")) setFull(false); }  // Esc / back gesture
  document.addEventListener("fullscreenchange", fsChange);
  document.addEventListener("webkitfullscreenchange", fsChange);
  document.addEventListener("keydown", function (e) {
    if ((e.key === "Escape" || e.key === "Esc") && el.classList.contains("vrfull") && !fsElement()) setFull(false);
  });
  // beside the zoom buttons (CSS .vrfs clear:none), inside the top band popups are kept out of on phones
  var fsCtl = L.control({position: "topleft"});
  fsCtl.onAdd = function () {
    var b = L.DomUtil.create("button", "vrfs");
    b.type = "button"; b.textContent = "⛶"; b.title = T.full;
    b.setAttribute("data-full", ""); b.setAttribute("aria-label", T.full); b.setAttribute("aria-pressed", "false");
    L.DomEvent.disableClickPropagation(b);
    b.addEventListener("click", toggleFull);
    return b;
  };
  fsCtl.addTo(map);

  var ctl = L.control({position: "topright"});
  ctl.onAdd = function () {
    var box = L.DomUtil.create("div", "vrlegend" + (compact ? "" : " open"));
    box.innerHTML = '<button type="button" class="vrtoggle" aria-expanded="' + !compact + '">' + layersLabel(D.pins.length) + "</button>" +
      '<button type="button" class="vrlink vrfullbtn" data-full>⛶ ' + T.full + "</button>" +
      '<div class="vrbody">' + (tracked.length ? '<button type="button" class="vrtoday" data-today="0"></button>' : "") +
      '<input type="search" class="vrsearch" placeholder="' + T.search + '" aria-label="' + T.search + '">' +
      D.cats.map(function (c) {
        return '<label><input type="checkbox"' + (catOn[c.id] ? " checked" : "") + ' data-cat="' + c.id + '"><i style="background:' +
          c.color + '"></i>' + c.name + '<small data-cnt="' + c.id + '"></small></label>';
      }).join("") + '<div class="vrprog"><b class="vrcount"></b><button type="button" class="vrbtn vrnext" data-next>' + T.next +
      '</button><button type="button" class="vrbtn" data-nearest>' + T.nearest + '</button><button type="button" class="vrlink" data-route>' +
      T.route + '</button><ol class="vrroute" hidden></ol><small class="vrroute-note" hidden>' + T.routeNote + '</small><label><input type="checkbox" data-hide>' + T.hide + '</label><label><input type="checkbox" data-onlyfav>★ ' +
      T.favs + '<small data-favcnt></small></label>' + (D.pins.some(function (p) { return p.ch; }) ?
      '<label>' + T.chap + ' <select data-chap aria-label="' + T.chap + '"><option value="0">' + T.chapAll + "</option>" +
      [1, 2, 3, 4, 5].map(function (n) { return '<option value="' + n + '"' + (myChap === n ? " selected" : "") + ">" + n + "</option>"; }).join("") +
      "</select></label>" : "") + '<button type="button" class="vrlink" data-reset>' +
      T.reset + "</button></div></div>";
    L.DomEvent.disableClickPropagation(box);
    L.DomEvent.disableScrollPropagation(box);
    box.querySelector(".vrtoggle").addEventListener("click", function (e) {
      var open = !box.classList.contains("open");
      // Jan 1: on a small map a popup (open, or a search result's still on its way) hid the panel the visitor had just opened
      if (open) { asked++; if (compact) map.closePopup(); }
      box.classList.toggle("open", open);
      e.target.setAttribute("aria-expanded", open);
    });
    box.querySelector("[data-full]").addEventListener("click", toggleFull);
    counter = box.querySelector(".vrcount");
    toggle = box.querySelector(".vrtoggle");
    box.querySelector("[data-hide]").checked = !!hideFound;
    box.addEventListener("change", function (e) {
      if (e.target.hasAttribute("data-hide")) { hideFound = e.target.checked; save(HIDE, hideFound); }
      else if (e.target.hasAttribute("data-onlyfav")) { onlyFav = e.target.checked; }
      else if (e.target.hasAttribute("data-chap")) { myChap = +e.target.value; save(CHAP, myChap); }
      else { catOn[e.target.getAttribute("data-cat")] = e.target.checked; }
      vrEvent("filter");
      forced = 0;
      refresh();
    });
    box.querySelector(".vrsearch").addEventListener("input", function (e) {
      query = F.words(e.target.value).length ? e.target.value : "";  // only filler words ("gta 6") = no filter
      var hits = D.pins.filter(function (p) { return query && F.match(p._h, query) && catOn[p.cat]; });
      forced = hits.length === 1 ? hits[0].n : 0;   // the only match opens even if the chapter or "Hide found" hides it
      refresh();
      if (hits.length === 1) go(hits[0].n, true);
    });
    var last = 0;
    box.querySelector("[data-next]").addEventListener("click", function () {
      var todo = D.pins.filter(function (p) { return !found[p.id] && catOn[p.cat] && !NOTRACK[p.cat] && !(myChap && p.ch && p.ch > myChap); });
      if (!todo.length) { window.alert(T.none); return; }
      var nxt = todo.filter(function (p) { return p.n > last; })[0] || todo[0];
      last = nxt.n;
      go(nxt.n, true);
    });
    // Nov 29 (owner: "find the next nearby unfinished location", "route suggestions"): straight-line distances in
    // map units from the map's centre, among spots you can see (layers, chapter) and haven't found. Not road directions.
    function todoNear(from, exclude) {
      return D.pins.filter(function (p) {
        return !found[p.id] && catOn[p.cat] && !NOTRACK[p.cat] && !(myChap && p.ch && p.ch > myChap) && !(exclude && exclude[p.id]);
      }).map(function (p) { var dx = p.x * W - from[0], dy = p.y * H - from[1]; return {p: p, d: dx * dx + dy * dy}; })
        .sort(function (a, b) { return a.d - b.d; });
    }
    function centre() { var c = map.project(map.getCenter(), Z); return [c.x, c.y]; }
    box.querySelector("[data-nearest]").addEventListener("click", function () {
      var t = todoNear(centre())[0];
      if (!t) { window.alert(T.none); return; }
      vrEvent("route");
      go(t.p.n, true);
    });
    box.querySelector("[data-route]").addEventListener("click", function () {
      var at = centre(), used = {}, out = [];
      for (var i = 0; i < 5; i++) {
        var t = todoNear(at, used)[0];
        if (!t) break;
        used[t.p.id] = 1; out.push(t.p); at = [t.p.x * W, t.p.y * H];
      }
      var ol = box.querySelector(".vrroute");
      ol.innerHTML = out.map(function (p) { return '<li><a href="#' + p.id + '" data-go="' + p.n + '">' + p.n + ". " + esc(p.t) + "</a></li>"; }).join("");
      ol.hidden = !out.length; box.querySelector(".vrroute-note").hidden = !out.length;
      if (!out.length) window.alert(T.none); else vrEvent("route");
    });
    box.querySelector(".vrroute").addEventListener("click", function (e) {
      var a = e.target.closest && e.target.closest("[data-go]");
      if (a) { e.preventDefault(); go(+a.getAttribute("data-go"), true); }
    });
    var tb = box.querySelector("[data-today]");
    if (tb) tb.addEventListener("click", function () { go(+tb.getAttribute("data-today"), true); });
    box.querySelector("[data-reset]").addEventListener("click", function () {
      if (window.confirm(T.sure)) { found = {}; save(KEY, found); vrEvent("reset"); refresh(); window.dispatchEvent(new StorageEvent("storage", {key: KEY})); }
    });
    return box;
  };
  ctl.addTo(map);
  map.on("zoomend moveend", refresh);
  refresh();

  var bySlug = {};
  D.pins.forEach(function (p) { bySlug[p.id] = p.n; (p.old || []).forEach(function (o) { bySlug[o] = p.n; }); });  // old links keep working
  function go(n, smooth) {
    var m = markers[n];
    if (!m) return false;
    if (calm) smooth = false;
    forced = +n;
    if (!layers[m._vr.cat].hasLayer(m)) m.addTo(layers[m._vr.cat]);  // a hidden/found pin still opens from a link
    el.scrollIntoView({behavior: smooth ? "smooth" : "auto", block: "center"});
    var lg = el.querySelector(".vrlegend");
    if (compact && lg) lg.classList.remove("open");
    // Nov 24 review: a centred pin opened its popup under the legend; land it in the lower third so the popup fits
    var pt = map.project(m.getLatLng(), 4).subtract([0, map.getSize().y * 0.2]);
    if (!compact && lg && lg.classList.contains("open")) pt = pt.add([lg.offsetWidth / 2 + 10, 0]);  // clear of the legend
    map.flyTo(map.unproject(pt, 4), 4, {duration: smooth ? 0.8 : 0.01});
    if (!map.dragging.enabled()) map.dragging.enable();
    var hn = el.querySelector(".vrhint");
    if (hn) hn.parentNode.removeChild(hn);
    var was = asked;
    setTimeout(function () { if (was === asked) m.openPopup(); }, smooth ? 850 : 60);
    return true;
  }
  [].slice.call(document.querySelectorAll("[data-pin]")).forEach(function (a) {
    a.addEventListener("click", function (e) {
      var n = a.getAttribute("data-pin");
      if (!markers[n]) return;
      e.preventDefault();
      var p = D.pins[n - 1];
      if (p && history.replaceState) history.replaceState(null, "", "#" + p.id);  // shareable link to this spot
      go(n, true);
    });
  });
  function fromLink() {  // /guides/gta-6-map-leonida-places/#ufo-abduction; a broken address (#%E0%A4%A) opens nothing
    try { var h = decodeURIComponent((location.hash || "").slice(1)); } catch (e) { return; }
    if (h && bySlug[h]) go(bySlug[h], false);
  }
  fromLink();
  window.addEventListener("hashchange", fromLink);   // Dec 27: a spot's link opened in the tab that already shows the map
})();
