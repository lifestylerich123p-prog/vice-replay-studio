/* Vice Replay progress dashboard (Nov 29, owner: "My Vice", first product). It reads and writes the SAME browser
   storage as the interactive map (vr-map-found, vr-map-saved, vr-map-chapter), so there is one progress, not two.
   Progress is never sent anywhere: no account, no server. The backup is a file the player downloads and keeps. The only
   outbound thing is an anonymous "a feature was used" count (vrEvent below), never what was marked. */
(function () {
  var root = document.getElementById("vr-me"), dataEl = document.getElementById("vr-me-data");
  if (!root || !dataEl) return;
  var D = JSON.parse(dataEl.textContent), T = D.t;
  var KEY = "vr-map-found", FAV = "vr-map-saved", CHAP = "vr-map-chapter", VEH = "vr-track-vehicles";
  var $ = function (id) { return document.getElementById(id); };
  function load(k, d) { try { var v = localStorage.getItem(k); return v ? JSON.parse(v) : d; } catch (e) { return d; } }
  // Nov 29 (owner: measure real feature use, privacy-preserving): count THAT a feature was used, never what, where
  // or by whom: at most once per page view for each kind, by loading a blank counted page /e/<kind>/ (fixed names
  // only: no spot, no progress, no id travels; nothing extra is stored on the device). Off when this browser chose
  // "don't count me" on /privacy/. Cloudflare's cookieless counter does the counting. "first" = the first thing
  // marked or saved in a browser with no progress yet (read from the progress the player already keeps).
  var EVENTS = {first: 1, mark: 1, uncompleted: 1, filter: 1, catdone: 1, reset: 1, vehicle: 1, guide: 1, export: 1, import: 1, route: 1}, SENT = {};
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

  function save(k, v) { try { localStorage.setItem(k, JSON.stringify(v)); return true; } catch (e) { return false; } }
  function esc(s) { return String(s).replace(/[&<>"]/g, function (c) { return {"&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;"}[c]; }); }

  var byId = {}, alias = {}, NOTRACK = {};
  (D.notrack || []).forEach(function (c) { NOTRACK[c] = 1; });
  D.pins.forEach(function (p) { byId[p.id] = p; (p.old || []).forEach(function (o) { alias[o] = p.id; }); });
  var tracked = D.pins.filter(function (p) { return !NOTRACK[p.cat]; });
  var found, fav, chap, owned, showAll = false;
  var vehIds = {};
  (D.vehicles || []).forEach(function (v) { vehIds[v.id] = 1; });

  // Spots marked under an old id (before a title change) count under the current id; unknown ids are kept, not deleted.
  function migrate(obj, key) {
    var changed = false;
    Object.keys(obj).forEach(function (k) { if (alias[k] && !obj[alias[k]]) { obj[alias[k]] = 1; changed = true; } });
    if (changed) save(key, obj);
    return obj;
  }
  function read() {
    found = migrate(load(KEY, {}) || {}, KEY);
    fav = migrate(load(FAV, {}) || {}, FAV);
    chap = +load(CHAP, 0) || 0;
    owned = load(VEH, {}) || {};
  }
  function open(p) { return !(chap && p.ch && p.ch > chap); }
  function todaySpot() {  // the same pick as the map's "Today's spot"
    var day = Math.floor((Date.now() - new Date().getTimezoneOffset() * 60000) / 86400000);
    var start = (day * 7) % tracked.length;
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

  function render() {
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
  }

  root.addEventListener("click", function (e) {
    var vb = e.target.closest && e.target.closest(".vrme-own");
    if (vb) {
      read();
      var vid = vb.getAttribute("data-veh");
      if (!Object.keys(found).length && !Object.keys(owned).length) vrEvent("first");
      if (owned[vid]) delete owned[vid]; else owned[vid] = 1;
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
      if (!Object.keys(found).length && !Object.keys(owned).length) vrEvent("first");
      if (found[id]) delete found[id]; else found[id] = 1;
      if (!save(KEY, found)) $("vrme-msg").textContent = T.noStorage;
      if (!found[id]) vrEvent("uncompleted");
      if (found[id]) {
        vrEvent("mark");
        var pin = D.pins.filter(function (x) { return x.id === id; })[0];
        if (pin && D.pins.every(function (x) { return x.cat !== pin.cat || found[x.id]; })) vrEvent("catdone");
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
               found: Object.keys(found), saved: Object.keys(fav), chapter: chap, vehicles: Object.keys(owned)};
    var blob = new Blob([JSON.stringify(out, null, 1)], {type: "application/json"});
    var a = document.createElement("a");
    a.href = URL.createObjectURL(blob);
    a.download = "vicereplay-progress-" + new Date().toISOString().slice(0, 10) + ".json";
    document.body.appendChild(a); a.click(); a.remove();
    setTimeout(function () { URL.revokeObjectURL(a.href); }, 1000);
    $("vrme-msg").textContent = T.exported.replace("{n}", out.found.length).replace("{s}", out.saved.length);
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
      var ok = save(KEY, found) && save(FAV, fav) && save(VEH, owned);
      var c = +d.chapter;
      if (!chap && c >= 1 && c <= 7) save(CHAP, c);
      e.target.value = "";
      render();
      $("vrme-msg").textContent = ok ? T.imported.replace("{n}", added).replace("{x}", skipped) : T.noStorage;
    };
    r.readAsText(f);
  });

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
  window.addEventListener("storage", function (e) { if ([KEY, FAV, CHAP, VEH].indexOf(e.key) >= 0) render(); });  // map open in another tab
  if (!save("vr-me-test", 1)) $("vrme-msg").textContent = T.noStorage;
  try { localStorage.removeItem("vr-me-test"); } catch (x) { /* private mode */ }
  root.classList.add("vrme-on");
  render();
})();
