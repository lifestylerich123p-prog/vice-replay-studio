/* Vice Replay night clock (Dec 27, 2026): the page logic of /night/ and /es/noche/. The visitor sets the time their game
   shows; the page runs in step (one game minute = about six real seconds) and sorts the secrets into good now /
   possible / later. Everything stays on the device: vr-night-clock, vr-night-seen and, for secrets with a map pin, the
   map's own vr-map-found. The only thing that leaves is the blank "clock" count below: never the time or the secret. */
(function () {
  "use strict";
  var root = document.getElementById("nc"), dataEl = document.getElementById("nc-data"), N = window.VRNight;
  if (!root || !dataEl || !N) return;
  var D = JSON.parse(dataEl.textContent), T = D.t, S = D.secrets, UNTIL = D.until;
  var CLOCK = "vr-night-clock", SEEN = "vr-night-seen", FOUND = "vr-map-found", CHAP = "vr-map-chapter";
  var $ = function (id) { return document.getElementById(id); };
  function load(k) { try { return JSON.parse(localStorage.getItem(k)); } catch (e) { return null; } }
  function save(k, v) { try { localStorage.setItem(k, JSON.stringify(v)); return true; } catch (e) { return false; } }
  function obj(v) { return v && typeof v === "object" && !Array.isArray(v) ? v : {}; }
  function put(el, s) { if (el.textContent !== s) el.textContent = s; }
  function make(tag, cls, text) { var e = document.createElement(tag); if (cls) e.className = cls; if (text) e.textContent = text; return e; }

  var stores = save("vr-night-test", 1), clock = null, look = 60, peek = null, chapter = Number(load(CHAP)) || 0, memory = {};
  try { localStorage.removeItem("vr-night-test"); } catch (e) { /* storage is off */ }
  $("nc-nostore").hidden = stores;

  function read() {   // the saved clock, if it can be trusted
    var c = N.clean(load(CLOCK)); $("nc-old").hidden = true;
    if (c && N.stale(c, Date.now())) { $("nc-old").hidden = false; c = null; }
    return c;
  }
  // the clock may have changed elsewhere (other tab, a guide's bar before the back button, a phone asleep for hours): read
  // it again. Without a clock a leftover peek would hold the dial, so its hour becomes the free look.
  function again() {
    var had = clock; if (stores) clock = read(); else if (clock && N.stale(clock, Date.now())) { clock = null; $("nc-old").hidden = false; }
    if (!clock) { if (peek !== null) look = peek; else if (had) look = N.now(had, Date.now()); peek = null; }
    chapter = Number(load(CHAP)) || 0; render(true);
  }
  function keep(g, p) { clock = {v: 1, g: N.mod(g), r: Date.now(), p: p ? 1 : 0}; peek = null; $("nc-old").hidden = true; stores = save(CLOCK, clock); $("nc-nostore").hidden = stores; }
  function game() { return N.now(clock, Date.now()); }
  function minute() { return peek !== null ? peek : clock ? game() : look; }
  // Saved marks as a plain object. A list of ids counts as marks, and text we can't read is kept as a copy before
  // anything is written: the same rules as the map and the progress page.
  function marks(k) {
    var raw = null, v;
    try { raw = localStorage.getItem(k); } catch (e) {}
    if (!raw) return {};
    try { v = JSON.parse(raw); } catch (e) {}
    if (Array.isArray(v)) { var o = {}; v.forEach(function (x) { if (typeof x === "string") o[x] = 1; }); return o; }
    if (v && typeof v === "object") return v;
    try { if (v !== null && !localStorage.getItem(k + "-unreadable")) localStorage.setItem(k + "-unreadable", JSON.stringify(raw)); } catch (e) {}
    return {};
  }
  function found(s) { return !!(s.pin ? marks(FOUND)[s.pin] : marks(SEEN)[s.id]) || !!memory[s.id]; }

  /* ---- counted once per page view: that a clock was started, nothing else ("don't count me" on /privacy/ wins) ---- */
  var sent = false;
  function count() {
    if (sent) return; sent = true;
    try { if (localStorage.getItem("vr-no-count")) return; } catch (e) { return; }
    var f = document.createElement("iframe"); f.src = "/e/clock/"; f.hidden = true; f.tabIndex = -1; f.title = ""; f.setAttribute("aria-hidden", "true");
    document.body.appendChild(f); setTimeout(function () { if (f.parentNode) f.parentNode.removeChild(f); }, 8000);
  }

  /* ---- one polite line for screen readers, at most one message every five seconds ---- */
  var said = 0, waiting = "", sayTimer = 0;
  function say(s) {
    waiting = s; if (sayTimer) return;
    sayTimer = setTimeout(function () { sayTimer = 0; said = Date.now(); $("nc-say").textContent = waiting; }, Math.max(60, said + 5000 - Date.now()));
  }

  /* ---- the cards: built once, then moved and updated in place ---- */
  var row = {}, groups = {good: $("nc-good"), maybe: $("nc-maybe"), later: $("nc-later")}, later = $("nc-later-box"), touched = false;
  S.forEach(function (s) {
    var li = make("li", "nc-card"), h = make("h3"), name = make("button", "nc-name", s.t), acts = make("div", "nc-acts"), mark = make("button", "nc-mark");
    li.id = "nc-" + s.id; name.type = mark.type = "button"; name.appendChild(make("span", "nc-sr", " " + T.show)); h.appendChild(name);
    var state = make("p", "nc-state");
    li.appendChild(h); li.appendChild(state); li.appendChild(make("p", "nc-hours", s.hours)); li.appendChild(make("p", "nc-at", s.at)); li.appendChild(make("p", "", s.d));
    [[s.guide, T.guide], [s.map, T.map]].forEach(function (x) { if (!x[0]) return; var a = make("a", "", x[1]); a.href = x[0]; a.setAttribute("aria-label", x[1] + ": " + s.t); acts.appendChild(a); });
    acts.appendChild(mark); li.appendChild(acts);
    name.addEventListener("click", function () { go(s); });
    mark.addEventListener("click", function () {
      var k = s.pin ? FOUND : SEEN, id = s.pin || s.id, all = marks(k), on = !found(s);   // read fresh, change one key, keep the rest
      if (on) all[id] = 1; else delete all[id];
      memory[s.id] = !save(k, all) && on; render(true);
    });
    row[s.id] = {li: li, state: state, mark: mark};
  });
  function where(s, m) { var x = s.scene; return x.late && m >= x.late[0] && m < 240 ? x.late[1] : x.x; }
  function go(s) { if (scene) scene.look(where(s, minute())); glowing(s.id); }
  function glowing(id) { S.forEach(function (s) { row[s.id].li.classList.toggle("nc-on", s.id === id); }); }

  function line(s, st) {   // the state in words
    if (s.ch && chapter === 1) return T.chapter;
    if (st.k === "later") return N.words(T.opens, st.wait);
    if (st.k === "good") return st.toMoment === 0 ? T.now : st.toMoment !== null ? N.words(T.moment, st.toMoment) : st.left === null ? T.noend : N.words(T.left, st.left);
    return st.best !== null && st.best !== undefined ? N.words(T.best, st.best) : st.left === null ? T.noend : T.still;
  }
  function rank(st) { return st.k === "good" ? (st.toMoment === 0 ? -1 : st.left === null ? 5000 : st.left) : st.k === "maybe" ? (st.best === null || st.best === undefined ? 5000 : st.best) : st.wait; }
  function fill(ul, list) {   // the card that holds the focus never moves inside its list; the others go around it
    var held = list.filter(function (s) { return row[s.id].li.parentNode === ul && row[s.id].li.contains(document.activeElement); })[0];
    if ([].map.call(ul.children, function (c) { return c.id; }).join() === list.map(function (s) { return "nc-" + s.id; }).join()) return;
    var after = false;
    list.forEach(function (s) { var li = row[s.id].li, f = li.contains(document.activeElement) ? document.activeElement : null; if (s === held) { after = true; return; } if (held && !after) ul.insertBefore(li, row[held.id].li); else ul.appendChild(li); if (f) f.focus({preventScroll: true}); });
  }

  var goodBefore = null, scene = null, shownMinute = -1;
  function render(force) {
    var m = minute(), mm = Math.floor(m), lists = {good: [], maybe: [], later: []}, on = {}, st = {}, next = null;
    if (scene) scene.set(m);
    modes(m);
    if (mm === shownMinute && !force) return;
    shownMinute = mm; $("nc-time").textContent = N.fmt(mm);
    if (document.activeElement !== dial || peek === null && clock) dial.value = N.mod(mm + 720);
    dial.setAttribute("aria-valuetext", N.fmt(mm));
    S.forEach(function (s) {
      var x = st[s.id] = N.state(s, mm, UNTIL), k = s.ch && chapter === 1 ? "later" : x.k, f = found(s), r = row[s.id];
      lists[k].push(s); on[s.id] = k === "good" ? 1 : k === "maybe" ? .45 : 0; x.f = f;
      put(r.state, line(s, x)); r.li.classList.toggle("nc-found", f); r.mark.setAttribute("aria-pressed", String(f)); put(r.mark, f ? T.found : T.find); r.mark.setAttribute("aria-label", (f ? T.found : T.find) + ": " + s.t);
      r.li.setAttribute("data-k", k); if (x.k === "later" && (!next || x.wait < st[next.id].wait)) next = s;
    });
    ["good", "maybe", "later"].forEach(function (k) { lists[k].sort(function (a, b) { return st[a.id].f - st[b.id].f || rank(st[a.id]) - rank(st[b.id]) || S.indexOf(a) - S.indexOf(b); }); fill(groups[k], lists[k]); });
    $("nc-maybe-box").hidden = !lists.maybe.length; later.hidden = !lists.later.length; put($("nc-later-n"), String(lists.later.length));
    if (!touched) later.open = !lists.good.length && !lists.maybe.length;
    var none = $("nc-none"); none.hidden = !!lists.good.length; if (!lists.good.length && next) put(none, T.none.replace("{name}", next.t).replace("{in}", N.words(T.in, st[next.id].wait)));
    var ids = lists.good.map(function (s) { return s.id; });
    if (goodBefore) { var fresh = lists.good.filter(function (s) { return goodBefore.indexOf(s.id) < 0; }); if (fresh.length) say(T.out.replace("{names}", fresh.map(function (s) { return s.t; }).join(", "))); }
    goodBefore = ids; if (scene) scene.on(on);
    S.forEach(function (s) { var h = s.scene.hide; s.dot = on[s.id] > 0 && !(h && mm >= h[0] && mm < h[1]); }); place();
  }
  later.querySelector("summary").addEventListener("click", function () { touched = true; });

  /* ---- three ways of looking: free (no clock), in step, or a peek at another hour while the clock keeps going ---- */
  var dial = $("nc-dial"), main = $("nc-go"), mode = "";
  function modes(m) {
    var run = clock && !clock.p, k = peek !== null && clock ? "peek" : run ? "run" : clock ? "hold" : "free";
    if (k !== mode) { mode = k; root.setAttribute("data-mode", k); put(main, k === "run" ? T.pause : k === "hold" ? T.resume : T.go); $("nc-peek").hidden = k !== "peek"; put($("nc-status"), k === "run" ? T.step : k === "hold" ? T.held : T.help); }
    if (k === "peek") put($("nc-peek-t"), N.fmt(m).indexOf("1:") === 0 && T.look1 ? T.look1.replace("{time}", N.fmt(m)) : T.look.replace("{time}", N.fmt(m)));
    $("nc-check").hidden = !(run && Date.now() - clock.r > 1800000);
  }
  function set(m, p) { keep(m, p); if (!p) count(); var s = null; render(true); s = S.filter(function (x) { return groups.good.firstChild === row[x.id].li; })[0]; if (s && !p) go(s); say(T.set.replace("{time}", N.fmt(m))); }
  dial.addEventListener("input", function () { var m = N.mod(+dial.value + 720); if (clock) peek = m; else look = m; render(); });
  dial.addEventListener("keydown", function (e) { var d = {PageUp: 30, PageDown: -30}[e.key]; if (!d) return; e.preventDefault(); dial.value = Math.max(0, Math.min(1439, +dial.value + d)); dial.dispatchEvent(new Event("input")); });
  main.addEventListener("click", function () { if (mode === "run") keep(game(), 1), render(true); else set(minute(), 0); });
  root.addEventListener("click", function (e) {
    var b = e.target.closest ? e.target.closest("button") : null; if (!b) return;
    if (b.hasAttribute("data-add")) { var d = +b.getAttribute("data-add"); if (peek !== null) peek = N.mod(peek + d); else if (clock) keep(game() + d, clock.p); else look = N.mod(look + d); render(true); }
    if (b.hasAttribute("data-slept")) set(+b.getAttribute("data-slept"), 0);
    if (b.hasAttribute("data-look") && scene) scene.step(+b.getAttribute("data-look"));
  });
  $("nc-back").addEventListener("click", function () { peek = null; render(true); main.focus({preventScroll: true}); });
  var last = -1;
  $("nc-next").addEventListener("click", function () {   // the next time tonight when something is at its best
    var m = Math.floor(minute()), best = null;
    S.forEach(function (s, i) { if (s.ch && chapter === 1) return; var at = s.moment ? s.moment.at : s.fit[0], w = N.mod(at - m); if (w === 0 && i <= last) w = N.DAY; if (!best || w < best.w) best = {w: w, s: s, i: i, at: at}; });
    last = best.i; if (clock) peek = best.at; else look = best.at; render(true); go(best.s); say(T.set.replace("{time}", N.fmt(best.at)) + " " + best.s.t);
  });

  /* ---- the picture: loaded last; if it can't run, the poster stays and the clock and cards work the same ---- */
  var dots = $("nc-dots"), cv = $("nc-canvas"), seenCam = null;
  S.forEach(function (s) { var b = make("button", "nc-dot"); b.type = "button"; b.tabIndex = -1; b.hidden = true; b.appendChild(make("span", "", s.t)); b.addEventListener("click", function () { go(s); row[s.id].li.scrollIntoView({block: "nearest", behavior: matchMedia("(prefers-reduced-motion: reduce)").matches ? "auto" : "smooth"}); }); dots.appendChild(b); s.el = b; });
  function place() { if (!seenCam) return; var c = seenCam; S.forEach(function (s) { var p = s.scene.dot, x = (p[0] - c[0]) * c[1], on = s.dot && x > 24 && x < c[2] - 24; if (s.el.hidden === on) s.el.hidden = !on; if (on) s.el.classList.toggle("nc-flip", x > c[2] - 190); if (on) s.el.style.transform = "translate(" + Math.round(x - 22) + "px," + Math.round(p[1] * c[1] - 22) + "px)"; }); }
  function picture() {
    var net = navigator.connection; if (net && net.saveData || !cv.getContext) return;
    var j = document.createElement("script"); j.src = "/js/vr-night-scene.js"; j.async = true;
    j.onload = function () {
      var V = window.VRNightScene; if (!V) return; var first = S.filter(function (s) { return groups.good.firstChild === row[s.id].li; })[0], w = wanted || (clock ? first : null);
      try {
        V.start(cv, {minute: minute(), at: w ? where(w, minute()) : 1700, view: function (c, k, vw) { if (!seenCam || seenCam[0] !== c || seenCam[1] !== k || seenCam[2] !== vw) { seenCam = [c, k, vw]; place(); } }}).then(function () { scene = V; root.classList.add("nc-drawn"); render(true); }).catch(function () {});
      } catch (e) { /* the poster stays */ }
    };
    document.head.appendChild(j);
  }

  /* ---- keep the screen on (same code as the progress page) and save the picture; nothing is sent ---- */
  var awake = $("nc-awake"), lock = null, want = false;
  function setAwake() { put(awake, lock ? T.awakeOff : T.awake); awake.setAttribute("aria-pressed", String(!!lock)); }
  function grab() { navigator.wakeLock.request("screen").then(function (l) { lock = l; setAwake(); l.addEventListener("release", function () { lock = null; setAwake(); }); }).catch(function () { want = false; put($("nc-tool-msg"), T.awakeNo); }); }
  if ("wakeLock" in navigator) { awake.hidden = false; setAwake(); awake.addEventListener("click", function () { if (lock) { want = false; lock.release(); } else { want = true; grab(); } }); }
  $("nc-save").addEventListener("click", function () {
    if (!scene) { put($("nc-tool-msg"), T.saveNo); return; }
    scene.save(N.fmt(minute()), T.credit).then(function (b) {
      var f = new File([b], "leonida-" + N.fmt(minute()).toLowerCase().replace(/[: ]/g, "-") + ".png", {type: "image/png"});
      if (navigator.canShare && navigator.canShare({files: [f]})) return navigator.share({files: [f]}).catch(function () {});
      var a = document.createElement("a"); a.href = URL.createObjectURL(b); a.download = f.name; document.body.appendChild(a); a.click(); a.remove(); setTimeout(function () { URL.revokeObjectURL(a.href); }, 4000);
    }).catch(function () { put($("nc-tool-msg"), T.saveNo); });
  });

  /* ---- start: a link can open an hour (#t=0130&s=ghost-lady) but never replaces a saved clock ---- */
  var wanted = null;
  function hash() {
    var t = /[#&]t=(\d\d)(\d\d)(?=&|$)/.exec(location.hash), s = /[#&]s=([a-z-]+)(?=&|$)/.exec(location.hash); if (!t || +t[1] > 23 || +t[2] > 59) return;
    var m = +t[1] * 60 + +t[2]; if (clock) peek = m; else look = m; wanted = s ? S.filter(function (x) { return x.id === s[1]; })[0] || null : null;
  }
  clock = read(); hash(); render(true); if (wanted) glowing(wanted.id);
  document.documentElement.classList.add("nc-js");
  setInterval(function () { if (clock && !clock.p && !document.hidden) { if (N.stale(clock, Date.now())) again(); else render(); } }, 1000);
  document.addEventListener("visibilitychange", function () { if (document.hidden) return; if (want && !lock) grab(); again(); });
  addEventListener("pageshow", function (e) { if (e.persisted) again(); });
  addEventListener("hashchange", function () { hash(); render(true); if (wanted) go(wanted); });
  addEventListener("storage", function (e) { if (e.key === null || [CLOCK, SEEN, FOUND, CHAP].indexOf(e.key) >= 0) again(); });
  function idle(f) { if (window.requestIdleCallback) requestIdleCallback(f, {timeout: 1500}); else setTimeout(f, 300); }
  function later2() {
    idle(picture);
    if (!("serviceWorker" in navigator) || !window.caches) return;   // first visit: the worker isn't in charge yet, so keep this page's files for offline use
    navigator.serviceWorker.ready.then(function () { [["vr-pages-v1", [location.pathname]], ["vr-files-v1", D.files]].forEach(function (x) { caches.open(x[0]).then(function (c) { x[1].forEach(function (u) { c.match(u).then(function (hit) { if (!hit) return c.add(u); }).catch(function () {}); }); }).catch(function () {}); }); }).catch(function () {});
  }
  if (document.readyState === "complete") later2(); else addEventListener("load", later2);
})();
