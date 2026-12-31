/* Vice Replay progress dashboard (Nov 29, owner: "My Vice", first product). It reads and writes the SAME browser
   storage as the interactive map (vr-map-found, vr-map-saved, vr-map-chapter), so there is one progress, not two.
   Progress is never sent anywhere: no account, no server. The backup is a file the player downloads and keeps. The only
   outbound thing is an anonymous "a feature was used" count (vrEvent below), never what was marked. */
(function () {
  var root = document.getElementById("vr-me"), dataEl = document.getElementById("vr-me-data");
  if (!root || !dataEl) return;
  var D = JSON.parse(dataEl.textContent), T = D.t;
  var KEY = "vr-map-found", FAV = "vr-map-saved", CHAP = "vr-map-chapter", VEH = "vr-track-vehicles", CHAL = "vr-challenges";
  var $ = function (id) { return document.getElementById(id); };
  // Dec 27: the map's own reader (vr-map-v2.js): a list of ids is read as ids, any other wrong shape is ignored and
  // kept once under <key>-unreadable. Before, marks on this page didn't stick on such data and broken text was lost.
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
  // Nov 29 (owner: measure real feature use, privacy-preserving): count THAT a feature was used, never what, where
  // or by whom: at most once per page view for each kind, by loading a blank counted page /e/<kind>/ (fixed names
  // only: no spot, no progress, no id travels; nothing extra is stored on the device). Off when this browser chose
  // "don't count me" on /privacy/. Cloudflare's cookieless counter does the counting.
  // Nov 30 privacy gate: "first" and "catdone" were RETIRED because they were derived from the progress saved in
  // the browser (no tracker progress may leave the device without consent). Only the action itself is counted.
  var EVENTS = {mark: 1, uncompleted: 1, filter: 1, reset: 1, vehicle: 1, guide: 1, export: 1, import: 1, route: 1}, SENT = {};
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

  // Dec 27: when this browser refuses to save, this page keeps working from memory until it is closed (a mark used to
  // disappear at once), so "download a backup before you close it" is true; the note also shows at the top.
  var mem = false;
  var held = {};   // what this browser refused to save: for a list {id: 1 or 0} (marked or unmarked), else the value
  function save(k, v) {
    try { localStorage.setItem(k, JSON.stringify(v)); delete held[k]; return true; } catch (e) {
      hold(k, v); if (!mem) { mem = true; topNote(); } return false;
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
  function topNote() {
    var p = document.createElement("p");
    p.id = "vrme-nosave"; p.className = "note"; p.setAttribute("role", "alert"); p.textContent = T.noStorage;
    root.insertBefore(p, root.firstChild);
  }
  function esc(s) { return String(s).replace(/[&<>"]/g, function (c) { return {"&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;"}[c]; }); }

  var byId = Object.create(null), alias = Object.create(null), NOTRACK = {};   // no inherited names: ids come from files
  (D.notrack || []).forEach(function (c) { NOTRACK[c] = 1; });
  D.pins.forEach(function (p) { byId[p.id] = p; (p.old || []).forEach(function (o) { alias[o] = p.id; }); });
  var tracked = D.pins.filter(function (p) { return !NOTRACK[p.cat]; });
  var found, fav, chap, owned, showAll = false;
  var vehIds = Object.create(null);
  var LAST = 5;   // the story's chapters, as on the map (vr-map-v2.js): a saved 6 or 7 counts as the last one
  (D.vehicles || []).forEach(function (v) { vehIds[v.id] = 1; });

  // Spots marked under an old id (before a title change) count under the current id; unknown ids are kept, not deleted.
  function migrate(obj, key) {
    var changed = false;
    Object.keys(obj).forEach(function (k) { if (alias[k] && !obj[alias[k]]) { obj[alias[k]] = 1; changed = true; } });
    if (changed) save(key, obj);
    return obj;
  }
  function read() {
    found = migrate(now(KEY, {}), KEY);
    fav = migrate(now(FAV, {}), FAV);
    chap = Math.min(+now(CHAP, 0) || 0, LAST);
    owned = now(VEH, {});
  }
  function open(p) { return !(chap && p.ch && p.ch > chap); }
  function todaySpot() {  // the same pick as the map's "Today's spot"
    var day = Math.floor((Date.now() - new Date().getTimezoneOffset() * 60000) / 86400000);
    var start = (day * 101) % tracked.length;  // a prime above the number of spots, so every spot gets its day (7 with 63 spots showed only 9)
    for (var i = 0; i < tracked.length; i++) {
      var p = tracked[(start + i) % tracked.length];
      if (!found[p.id] && open(p)) return {p: p, done: false};
    }
    return {p: tracked[start], done: true};
  }
  function item(p, withToggle) {
    var f = !!found[p.id];
    return '<li class="vrme-item' + (f ? " vrme-done" : "") + '"><a href="' + D.map + "#" + encodeURIComponent(p.id) + '">' +
      p.n + ". " + esc(p.t) + "</a> <small>" + esc(D.cats[p.cat] || "") + (p.ch ? " · " + T.chapter + " " + p.ch : "") + "</small>" +
      (withToggle ? ' <button type="button" class="vrme-mark" data-id="' + esc(p.id) + '" aria-pressed="' + f + '">' +
        (f ? "✓ " + T.found : T.mark) + "</button>" : (f ? ' <span class="vrme-ok">✓ ' + T.found + "</span>" : "")) + "</li>";
  }

  function render(imported) {
    read();
    $("vrme-chap").value = String(chap);
    var got = tracked.filter(function (p) { return found[p.id]; }).length, total = tracked.length;
    var pct = total ? Math.round(got * 100 / total) : 0;
    $("vrme-count").textContent = got + " / " + total;
    $("vrme-of").textContent = T.foundOf.replace("{pct}", pct);
    var bar = $("vrme-bar"); bar.value = pct; bar.textContent = pct + "%";
    var locked = tracked.filter(function (p) { return !open(p); }).length;
    $("vrme-locked").textContent = chap && locked ? T.locked.replace("{n}", locked).replace("{ch}", chap) : "";

    var t = todaySpot();
    $("vrme-today").innerHTML = t.done ? "<p>" + T.allDone + "</p>" :
      '<ul class="list vrme-list">' + item(t.p, true) + "</ul>";

    var todo = tracked.filter(function (p) { return !found[p.id] && open(p) && p.id !== (t.done ? "" : t.p.id); });
    var shown = showAll ? todo : todo.slice(0, 6);
    $("vrme-next").innerHTML = shown.length ? shown.map(function (p) { return item(p, true); }).join("") :
      "<li>" + (got === total ? T.allDone : T.noneOpen) + "</li>";
    var more = $("vrme-more");
    more.hidden = todo.length <= 6;
    more.textContent = showAll ? T.less : T.more.replace("{n}", todo.length);
    more.setAttribute("aria-expanded", String(showAll));

    // Completion tracker (Nov 29): only what we have verified data for; website-tracked, not the game's 100%
    var vehs = D.vehicles || [], own = vehs.filter(function (v) { return owned[v.id]; }).length;
    $("vrme-tr-chap").textContent = chap ? T.chapter + " " + chap : T.noChapter;
    $("vrme-tr-loc").textContent = got + " / " + total;
    $("vrme-tr-veh").textContent = own + " / " + vehs.length;
    var all = total + vehs.length, done = got + own;
    $("vrme-tr-all").textContent = done + " / " + all + " (" + (all ? Math.round(done * 100 / all) : 0) + "%)";
    $("vrme-veh").innerHTML = vehs.map(function (v) {
      var o = !!owned[v.id];
      return '<li class="vrme-item' + (o ? " vrme-done" : "") + '"><span><b>' + esc(v.name) + "</b> <small>" + esc(v.cat) +
        (v.ch ? " · " + T.chapter + " " + v.ch + (chap && v.ch > chap ? " (" + T.later + ")" : "") : "") + "</small><br><small>" +
        esc(v.acq) + '</small></span> <button type="button" class="vrme-own" data-veh="' + esc(v.id) + '" aria-pressed="' + o + '">' +
        (o ? "✓ " + T.owned : T.markOwned) + "</button></li>";
    }).join("");

    var catIds = Object.keys(D.cats).filter(function (c) { return !NOTRACK[c]; });
    $("vrme-cats").innerHTML = catIds.map(function (c) {
      var all = tracked.filter(function (p) { return p.cat === c; });
      if (!all.length) return "";
      var g = all.filter(function (p) { return found[p.id]; }).length;
      var left = all.filter(function (p) { return !found[p.id]; });
      return '<li><a href="' + D.map + "?layer=" + c + '">' + esc(D.cats[c]) + "</a>: " + g + " / " + all.length +
        " (" + Math.round(g * 100 / all.length) + "%)" + (left.length ? '<details><summary>' + esc(T.left) + " (" + left.length + ")</summary><ul>" +
        left.map(function (p) { return '<li><a href="' + D.map + "#" + esc(p.id) + '">' + esc(p.t) + "</a>" +
          (p.ch && chap && p.ch > chap ? " <small>🔒 " + esc(T.chapter) + " " + p.ch + "</small>" : "") + "</li>"; }).join("") +
        "</ul></details>" : "") + "</li>";
    }).join("");

    var saved = Object.keys(fav).map(function (k) { return byId[k] || byId[alias[k]]; })
      .filter(function (p, i, a) { return p && a.indexOf(p) === i; }).sort(function (a, b) { return a.n - b.n; });
    $("vrme-saved").innerHTML = saved.map(function (p) { return item(p, false); }).join("");
    $("vrme-saved-empty").hidden = saved.length > 0;
    // Dec 28: the browser tells other tabs only; the Passport on this page (vr-passport.js) hears it here
    var mine = {}; mine[KEY] = found; mine[VEH] = owned; mine[CHAP] = chap;
    window.dispatchEvent(new CustomEvent("vr-tracker", {detail: {held: mem ? mine : null, imported: imported === true}}));
  }

  root.addEventListener("click", function (e) {
    var vb = e.target.closest && e.target.closest(".vrme-own");
    if (vb) {
      read();
      var vid = vb.getAttribute("data-veh");   // do what the button says, also when another tab changed it meanwhile
      if (vb.getAttribute("aria-pressed") === "true") delete owned[vid]; else owned[vid] = 1;
      if (!save(VEH, owned)) $("vrme-msg").textContent = T.noStorage;
      if (owned[vid]) vrEvent("vehicle");
      render();
      var vb2 = root.querySelector('.vrme-own[data-veh="' + vid + '"]');
      if (vb2) vb2.focus();
      return;
    }
    var b = e.target.closest && e.target.closest(".vrme-mark");
    if (b) {
      read();
      var id = b.getAttribute("data-id");
      if (b.getAttribute("aria-pressed") === "true") delete found[id]; else found[id] = 1;
      if (!save(KEY, found)) $("vrme-msg").textContent = T.noStorage;
      if (!found[id]) vrEvent("uncompleted");
      if (found[id]) {
        vrEvent("mark");
      }
      render();
      var again = root.querySelector('.vrme-mark[data-id="' + id + '"]');
      if (again) again.focus();
    }
  });
  $("vrme-chap").addEventListener("change", function (e) {
    chap = +e.target.value || 0;
    save(CHAP, chap);
    vrEvent("filter");
    render();
  });
  $("vrme-more").addEventListener("click", function () { showAll = !showAll; render(); });

  // Share (Nov 29, owner: shareable features): counts only, never the lists, notes or chapter details.
  var shareBtn = $("vrme-share");
  if (shareBtn) shareBtn.addEventListener("click", function () {
    read();
    var got = tracked.filter(function (p) { return found[p.id]; }).length;
    var own = (D.vehicles || []).filter(function (v) { return owned[v.id]; }).length;
    var text = T.shareText.replace("{got}", got).replace("{total}", tracked.length)
      .replace("{own}", own).replace("{veh}", (D.vehicles || []).length);
    var url = location.origin + location.pathname;
    function done(msg) { $("vrme-msg").textContent = msg; }
    if (navigator.share) {
      navigator.share({title: document.title, text: text, url: url}).then(function () { done(T.shared); }, function () {});
    } else if (navigator.clipboard) {
      navigator.clipboard.writeText(text + " " + url).then(function () { done(T.copied); }, function () { done(text + " " + url); });
    } else { done(text + " " + url); }
  });

  // Backup: a JSON file the player keeps; nothing leaves the device.
  $("vrme-export").addEventListener("click", function () {
    vrEvent("export");
    read();
    var out = {app: "vicereplay-progress", v: 2, exported: new Date().toISOString(),
               found: Object.keys(found), saved: Object.keys(fav), chapter: chap, vehicles: Object.keys(owned),
               challenges: Object.keys(now(CHAL, {}))};   // Dec 28: the ticks from the challenge list (vr-challenges.js)
    var blob = new Blob([JSON.stringify(out, null, 1)], {type: "application/json"});
    var a = document.createElement("a");
    a.href = URL.createObjectURL(blob);
    a.download = "vicereplay-progress-" + new Date().toISOString().slice(0, 10) + ".json";
    document.body.appendChild(a); a.click(); a.remove();
    setTimeout(function () { URL.revokeObjectURL(a.href); }, 1000);
    $("vrme-msg").textContent = T.exported.replace("{n}", out.found.length).replace("{s}", out.saved.length).replace("{c}", out.challenges.length);
  });
  $("vrme-import").addEventListener("change", function (e) {
    var f = e.target.files && e.target.files[0];
    if (!f) return;
    if (f.size > 200000) { $("vrme-msg").textContent = T.badFile; e.target.value = ""; return; }
    var r = new FileReader();
    r.onload = function () {
      var d;
      try { d = JSON.parse(r.result); } catch (x) { d = null; }
      if (!d || d.app !== "vicereplay-progress" || !Array.isArray(d.found) || !Array.isArray(d.saved || [])) {
        $("vrme-msg").textContent = T.badFile; e.target.value = ""; return;
      }
      read();
      vrEvent("import");
      var added = 0, skipped = 0;
      function take(list, obj) {
        list.forEach(function (k) {
          var id = typeof k === "string" ? (byId[k] ? k : alias[k]) : null;
          if (!id) { skipped++; return; }
          if (!obj[id]) { obj[id] = 1; if (obj === found) added++; }
        });
      }
      take(d.found, found); take(d.saved || [], fav);
      (Array.isArray(d.vehicles) ? d.vehicles : []).forEach(function (k) {  // v2 backups; v1 files have none
        if (typeof k === "string" && vehIds[k]) owned[k] = 1; else skipped++;
      });
      var ticks = now(CHAL, {}), had = Object.keys(ticks).length;
      (Array.isArray(d.challenges) ? d.challenges : []).slice(0, 200).forEach(function (k) {
        if (typeof k === "string" && /^[a-z0-9-]{1,60}$/.test(k)) ticks[k] = 1; else skipped++;
      });
      var todo = [save(KEY, found), save(FAV, fav), save(VEH, owned)];   // all of them, also when one is refused
      var fresh = Object.keys(ticks).length - had;
      if (fresh) todo.push(save(CHAL, ticks));
      var ok = todo.indexOf(false) < 0;
      var c = +d.chapter;
      if (!chap && c >= 1 && c <= 7) { chap = Math.min(c, LAST); save(CHAP, chap); }   // older backups can say 6 or 7
      e.target.value = "";
      render(true);
      $("vrme-msg").textContent = ok ? T.imported.replace("{n}", added).replace("{c}", fresh).replace("{x}", skipped) : T.noStorage;
    };
    r.readAsText(f);
  });

  // Dec 28: the challenge list links straight to the backup button; its section starts closed
  function toBackup() {
    var b = $("vrme-export"), d = b.closest("details");
    if (location.hash !== "#vrme-export") return;
    if (d) d.open = true;
    b.style.scrollMarginTop = "120px";
    b.scrollIntoView();
  }
  window.addEventListener("hashchange", toBackup);

  // Nov 29 (owner: mobile companion mode): keep the phone's screen on while playing (Screen Wake Lock). Nothing is
  // stored or sent; the browser drops the lock when the tab is hidden, so it's asked again when the page comes back.
  var awake = $("vrme-awake"), lock = null, want = false;
  function setAwake() { awake.textContent = lock ? T.keepOff : T.keepOn; }
  function grab() {
    navigator.wakeLock.request("screen").then(function (l) {
      lock = l; setAwake();
      l.addEventListener("release", function () { lock = null; setAwake(); });
    }).catch(function () { want = false; $("vrme-awake-msg").textContent = T.keepNo; });
  }
  if (awake && "wakeLock" in navigator) {
    awake.hidden = false; setAwake();
    awake.addEventListener("click", function () {
      if (lock) { want = false; lock.release(); } else { want = true; grab(); }
    });
    document.addEventListener("visibilitychange", function () { if (want && !lock && document.visibilityState === "visible") grab(); });
  }
  window.addEventListener("storage", function (e) { if (e.key === null || [KEY, FAV, CHAP, VEH].indexOf(e.key) >= 0) render(); });  // map open in another tab
  window.addEventListener("pageshow", function (e) { if (e.persisted) render(); });   // Back from the map: show its new marks
  if (!save("vr-me-test", 1)) $("vrme-msg").textContent = T.noStorage;
  try { localStorage.removeItem("vr-me-test"); } catch (x) { /* private mode */ }
  root.classList.add("vrme-on");
  render();
  toBackup();   // last: the page has its full height now
})();
