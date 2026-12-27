/* Vice Replay play-along bar (Dec 27, 2026) on the three night guides, EN + ES: the reader sets the game's time once and the
   checklist shows where the night is. It shares the clock of /night/ (vr-night-clock) and keeps the ticks on the device
   (vr-night-steps, under the English page name in both languages). The page is complete without this script. */
(function () {
  "use strict";
  var dataEl = document.getElementById("nb-data"), N = window.VRNight; if (!dataEl || !N) return;
  var D = JSON.parse(dataEl.textContent), T = D.t, list = dataEl.previousElementSibling;
  while (list && list.tagName !== "UL") list = list.previousElementSibling;
  var items = list ? [].slice.call(list.children) : [], ticks = list ? [].slice.call(list.querySelectorAll("input[type=checkbox]")) : [];
  if (items.length !== D.steps.length || ticks.length !== items.length) return;   // the page changed: leave it alone
  var CLOCK = "vr-night-clock", STEPS = "vr-night-steps", stores = true;
  function load(k) { try { return JSON.parse(localStorage.getItem(k)); } catch (e) { return null; } }
  function save(k, v) { try { localStorage.setItem(k, JSON.stringify(v)); stores = true; } catch (e) { stores = false; /* storage is off: it works for this visit */ } }
  function obj(v) { return v && typeof v === "object" && !Array.isArray(v) ? v : {}; }
  function make(tag, cls, text) { var e = document.createElement(tag); if (cls) e.className = cls; if (text) e.textContent = text; if (tag === "button") e.type = "button"; return e; }
  function put(e, s) { if (e.textContent !== s) e.textContent = s; }
  function link(text) { var a = make("a", "", text); a.href = T.url; return a; }

  var sent = false;
  function count() {   // that a clock was started, once per page view, nothing else
    if (sent) return; sent = true; try { if (localStorage.getItem("vr-no-count")) return; } catch (e) { return; }
    var f = make("iframe"); f.src = "/e/clock/"; f.hidden = true; f.tabIndex = -1; f.setAttribute("aria-hidden", "true"); document.body.appendChild(f); setTimeout(function () { f.remove(); }, 8000);
  }

  /* ---- set the time ---- */
  var box = make("div"), input = make("input"), old = make("p", "nc-warn", T.old), row = make("div", "nb-in"), go = make("button", "nb-go", T.start), lab = make("label", "", T.q);
  box.id = "nb"; input.type = "time"; input.id = "nb-time"; lab.htmlFor = "nb-time";
  function show24(m) { m = Math.floor(N.mod(m)); return String(Math.floor(m / 60)).padStart(2, "0") + ":" + String(m % 60).padStart(2, "0"); }
  input.value = show24(D.steps[0]); box.appendChild(make("h3", "", T.h)); box.appendChild(old); box.appendChild(lab); row.appendChild(input); row.appendChild(go); box.appendChild(row); box.appendChild(make("p", "nc-fine", T.help));
  /* ---- the bar itself: 60 px, sticks to the top while the checklist is read ---- */
  var bar = make("div", "nb-bar"), time = make("button", "nb-time"), play = make("button"), less = make("button", "", "\u22121"), more = make("button", "", "+1");
  bar.setAttribute("role", "group"); bar.setAttribute("aria-label", T.h); less.setAttribute("aria-label", T.less.replace("1", "\u22121")); more.setAttribute("aria-label", T.more.replace("1", "+1")); [time, play, less, more, link(T.all)].forEach(function (x) { bar.appendChild(x); });
  /* ---- under the list: the way out and "start over" ---- */
  var end = make("div", "nb-end"), bye = make("p"), over = make("button", "", T.over);
  bye.appendChild(document.createTextNode(T.end + " ")); bye.appendChild(link(T.endlink)); end.appendChild(bye); end.appendChild(over);
  list.parentNode.insertBefore(box, list); list.parentNode.insertBefore(bar, list); list.parentNode.insertBefore(end, list.nextSibling);
  var notes = items.map(function (li, i) { var s = make("span", "nb-note"), host = li.querySelector("label > span") || li; s.hidden = true; host.insertBefore(s, host.firstChild); return s; });

  var clock = null, setting = false;
  function read() { clock = N.clean(load(CLOCK)); old.hidden = true; if (clock && N.stale(clock, Date.now())) { clock = null; old.hidden = false; } }
  function keep(g, p) { clock = {v: 1, g: N.mod(g), r: Date.now(), p: p ? 1 : 0}; old.hidden = true; save(CLOCK, clock); }
  function render() {
    var on = !!clock; box.hidden = on && !setting; bar.hidden = !on; bar.style.display = on ? "" : "none"; document.documentElement.classList.toggle("nb-live", on);
    var m = on ? N.now(clock, Date.now()) : 0, st = on ? N.step(D.steps, m, D.until) : {cur: -1, next: -1};
    if (on) { put(time, N.fmt(m)); time.setAttribute("aria-label", N.fmt(m) + ". " + T.set); put(play, clock.p ? T.resume : T.pause); }
    items.forEach(function (li, i) {
      var c = i === st.cur, n = i === st.next, s = c ? T.now : n ? N.words(T.in, st.wait) : "";
      li.classList.toggle("nb-on", c); if (c) li.setAttribute("aria-current", "step"); else li.removeAttribute("aria-current"); put(notes[i], s); notes[i].hidden = !s;
    });
    bye.hidden = !ticks[ticks.length - 1].checked && !(on && st.cur >= 0 && st.next < 0);
  }
  go.addEventListener("click", function () { var v = /^(\d\d):(\d\d)/.exec(input.value); if (!v) { input.focus(); return; } keep(+v[1] * 60 + +v[2], 0); setting = false; count(); render(); play.focus({preventScroll: true}); });
  time.addEventListener("click", function () { setting = !setting; input.value = show24(N.now(clock, Date.now())); render(); if (setting) { input.focus(); box.scrollIntoView({block: "center"}); } });
  play.addEventListener("click", function () { keep(N.now(clock, Date.now()), !clock.p); render(); });
  less.addEventListener("click", function () { keep(N.now(clock, Date.now()) - 1, clock.p); render(); });
  more.addEventListener("click", function () { keep(N.now(clock, Date.now()) + 1, clock.p); render(); });
  function mine() { return obj(obj(load(STEPS))[D.slug]); }
  function shown() { var me = mine(); ticks.forEach(function (t, i) { t.checked = !!me[i]; }); }
  function again() { if (stores) { read(); shown(); } render(); }   // other tab, back button, phone unlocked; without storage this visit's clock and ticks stay
  if (load(STEPS)) shown(); ticks.forEach(function (t, i) {
    t.addEventListener("change", function () { var all = obj(load(STEPS)), me = obj(all[D.slug]); if (t.checked) me[i] = 1; else delete me[i]; all[D.slug] = me; save(STEPS, all); render(); });
  });
  over.addEventListener("click", function () { var all = obj(load(STEPS)); delete all[D.slug]; save(STEPS, all); ticks.forEach(function (t) { t.checked = false; }); render(); });
  read(); render();
  setInterval(function () { if (clock && !clock.p && !document.hidden) { if (N.stale(clock, Date.now())) { clock = null; setting = false; old.hidden = false; } render(); } }, 1000);
  document.addEventListener("visibilitychange", function () { if (!document.hidden) again(); });
  addEventListener("pageshow", function (e) { if (e.persisted) again(); });
  addEventListener("storage", function (e) { if (e.key === null || e.key === CLOCK || e.key === STEPS) again(); });
})();
