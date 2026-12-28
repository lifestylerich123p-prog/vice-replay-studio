/* Dec 28: the Leonida Passport on the progress page (studio/passport.py, docs/PASSPORT-DESIGN.md). Stamps are worked out
   here on every visit from what the site already saves on this device. Those keys are only READ: vr-map-found,
   vr-map-chapter, vr-track-vehicles, vr-cheat-fav, vr-cheat-best, vr-night-clock, vr-night-seen, vr-night-steps. Text we
   can't read is copied once to <key>-unreadable (as vr-night.js does) and never overwritten. The one key of our own is
   vr-passport = {off, seen}. No streak, nothing sent, nothing counted. The tracker on the same page (vr-progress.js)
   says "vr-tracker" after each change, with what it holds in memory when the browser refuses to save. */
(function () {
  "use strict";
  var FOUND = "vr-map-found", CHAP = "vr-map-chapter", VEH = "vr-track-vehicles", FAV = "vr-cheat-fav", BEST = "vr-cheat-best",
      CLOCK = "vr-night-clock", SEEN = "vr-night-seen", STEPS = "vr-night-steps", OWN = "vr-passport";
  var WATCH = [FOUND, CHAP, VEH, FAV, BEST, CLOCK, SEEN, STEPS, OWN];

  /* ---- reading: {v: value, bad: true when the saved text can't be used} ---- */
  var held = null;   // {key: value} the tracker on this page couldn't save: what the visitor sees there counts here too
  function raw(k) { if (held && k in held) return JSON.stringify(held[k]); try { return localStorage.getItem(k); } catch (e) { return null; } }
  function keepBad(k, r) { try { if (!localStorage.getItem(k + "-unreadable")) localStorage.setItem(k + "-unreadable", JSON.stringify(r)); } catch (e) {} }
  function marks(k) {   // an object of ids, or an old list of ids (same rule as marks() in vr-night.js)
    var r = raw(k), v;
    if (!r) return {v: {}};
    try { v = JSON.parse(r); } catch (e) { v = undefined; }
    if (Array.isArray(v)) { var o = {}; v.forEach(function (x) { if (typeof x === "string") o[x] = 1; }); return {v: o}; }
    if (v && typeof v === "object") return {v: v};
    if (v !== null) keepBad(k, r);
    return {v: {}, bad: v !== null};
  }
  function chapter() { var n = parseInt(raw(CHAP), 10); return n > 0 ? n : 0; }
  function own() {
    var r = raw(OWN), v;
    if (r === null) return {off: false, seen: null, fresh: true};
    try { v = JSON.parse(r); } catch (e) {}
    if (v && typeof v === "object" && !Array.isArray(v)) return {off: !!v.off, seen: Array.isArray(v.seen) ? v.seen : []};
    keepBad(OWN, r);   // our own note: once its copy is kept, a new one may replace it, or "Hide stamps" would never stick again
    return {off: false, seen: null, bad: raw(OWN + "-unreadable") === null};
  }
  function saveOwn(o) {   // read fresh, change only our two fields, keep anything else in the key
    var cur = own();
    if (cur.bad) return false;
    var r = raw(OWN), all;
    try { all = JSON.parse(r); } catch (e) {}
    if (!all || typeof all !== "object" || Array.isArray(all)) all = {};
    all.off = !!o.off; all.seen = o.seen || [];
    try { localStorage.setItem(OWN, JSON.stringify(all)); return true; } catch (e) { return false; }
  }

  if (typeof module === "object" && module.exports) { module.exports = {marks: marks, own: own}; return; }

  var root = document.getElementById("passport"), dataEl = root && root.querySelector(".vpp-data");
  if (!dataEl) return;
  var D = JSON.parse(dataEl.textContent), T = D.t;
  var q = function (s) { return root.querySelector(s); };
  function fill(s, o) { return s.replace(/\{(\w+)\}/g, function (m, k) { return o[k]; }); }
  var cards = {};
  [].slice.call(root.querySelectorAll(".vpp-st")).forEach(function (li) { cards[li.getAttribute("data-id")] = li; });
  var alias = Object.create(null);   // no inherited names: ids come from saved text
  D.spots.forEach(function (s) { (s[3] || []).forEach(function (o) { alias[o] = s[0]; }); });
  var SPOT = {};
  D.stamps.forEach(function (s) { if (s.set === "spots") SPOT[s.id] = 1; });
  var offNow = false, every = false, FEW = 3, offVisit = null;   // offVisit: the switch when it couldn't be saved (holds for this visit)

  /* ---- what each stamp has, from the saved lists ---- */
  function tally() {
    var f = marks(FOUND), veh = marks(VEH), fav = marks(FAV), best = marks(BEST), seen = marks(SEEN), steps = marks(STEPS), clk = marks(CLOCK);
    var found = Object.create(null);
    Object.keys(f.v).forEach(function (k) { if (f.v[k]) found[alias[k] || k] = 1; });
    var chap = chapter(), have = {"": 0}, open = {"": 0};
    D.spots.forEach(function (s) {
      var c = s[1];
      have[c] = have[c] || 0; open[c] = open[c] || 0;
      if (found[s[0]]) { have[c]++; have[""]++; }
      else if (!(chap && s[2] && s[2] > chap)) { open[c]++; open[""]++; }   // later-chapter spots are never suggested
    });
    var groups = {};
    Object.keys(fav.v).forEach(function (k) { if (fav.v[k] && D.cheats[k]) groups[D.cheats[k]] = 1; });
    var secrets = D.secrets.filter(function (s) { return (s[1] && found[s[1]]) || seen.v[s[0]]; }).length;
    var done = Object.keys(D.steps).filter(function (slug) {
      var m = steps.v[slug]; return m && typeof m === "object" && Object.keys(m).filter(function (i) { return m[i]; }).length >= D.steps[slug];
    }).length;
    var clockOn = clk.v && typeof clk.v.g === "number" ? 1 : 0;
    return {
      bad: {spots: f.bad, veh: veh.bad, cheat: fav.bad, cheatgroups: fav.bad, practice: best.bad, clock: clk.bad, secrets: f.bad || seen.bad, steps: steps.bad},
      open: open,
      n: function (s) {
        switch (s.set) {
          case "spots": return have[s.cat] || 0;
          case "veh": return D.vehicles.filter(function (id) { return veh.v[id]; }).length;
          case "cheat": return Object.keys(fav.v).filter(function (k) { return fav.v[k] && D.cheats[k]; }).length;
          case "cheatgroups": return Object.keys(groups).length;
          case "practice": return Object.keys(best.v).some(function (k) { return typeof best.v[k] === "number"; }) ? 1 : 0;
          case "clock": return clockOn;
          case "secrets": return secrets;
          case "steps": return done;
        }
        return 0;
      }
    };
  }

  /* ---- one polite line for screen readers ---- */
  function say(s) { var el = q(".vpp-say"); el.textContent = ""; setTimeout(function () { el.textContent = s; }, 60); }

  /* The stamp drop plays when the visitor can see it, not while the section is still below the screen. */
  function drop(ids) {
    var go = function () { ids.forEach(function (id) { cards[id].classList.add("vpp-new"); }); };
    if (!window.IntersectionObserver) return go();
    var io = new IntersectionObserver(function (es) { if (es.some(function (e) { return e.isIntersecting; })) { io.disconnect(); go(); } }, {rootMargin: "0px 0px -60px"});
    io.observe(q(".vpp-grid"));
  }

  /* celebrate: false = show only, and remember what was shown (a backup came in, or the stamps were switched on again).
     opening: true on the first draw of a visit. */
  function render(celebrate, opening) {
    var me = own(), t = tally(), earned = [], todo = [], anyBad = false;
    offNow = offVisit !== null ? offVisit : me.off;
    q(".vpp-body").hidden = q(".vpp-all").hidden = offNow; q(".vpp-hid").hidden = !offNow;
    q(".vpp-off").textContent = offNow ? T.show : T.hide;
    if (offNow) return;
    if (opening && me.seen && !t.bad.spots && !t.n({set: "spots", cat: ""}) && me.seen.some(function (id) { return SPOT[id]; })) {
      me.seen = me.seen.filter(function (id) { return !SPOT[id]; });   // the map was reset: its stamps can be earned again
      saveOwn(me);
    }
    D.stamps.forEach(function (s, i) {
      var li = cards[s.id], bad = t.bad[s.set], have = bad ? 0 : Math.min(t.n(s), s.need), on = !bad && have >= s.need;
      if (s.set === "steps" && !bad && me.seen && me.seen.indexOf(s.id) >= 0) on = true;   // "Start over" on a guide is a second round, not a loss
      anyBad = anyBad || bad;
      li.classList.toggle("vpp-on", on); li.classList.toggle("vpp-pause", !!bad);
      li.querySelector(".vpp-num").textContent = bad ? T.paused : on ? T.got : fill(T.left, {have: have, need: s.need});
      if (on) { earned.push(s.id); return; }
      if (bad) return;
      var left = s.need - have;
      if (s.set === "spots" && left > (t.open[s.cat] || 0)) return;   // can't be finished in the chosen chapter
      todo.push({s: s, left: left, i: i});
    });
    todo.sort(function (a, b) { return a.left - b.left || a.i - b.i; });
    var total = D.stamps.length, pct = Math.round(earned.length / total * 100), lv = D.levels[0][1], best = todo[0];
    q(".vpp-unread").hidden = !anyBad;
    D.levels.forEach(function (l) { if (pct >= l[0]) lv = l[1]; });
    q(".vpp-lvname").textContent = lv;
    q(".vpp-count").textContent = fill(T.of, {n: earned.length, total: total});
    var bar = q(".vpp-bar"); bar.value = pct; bar.textContent = pct + "%";
    var nx = q(".vpp-next"); nx.textContent = "";
    if (best) {
      var a = document.createElement("a"); a.href = best.s.link;
      a.textContent = (!earned.length && best.s.set === "spots" ? T.empty : fill(best.left === 1 ? T.next1 : T.next, {stamp: best.s.name, n: best.left})) + "\u00a0→";
      nx.appendChild(a);
    } else if (earned.length === total) nx.textContent = T.done;

    /* the newest stamps and the closest ones; the button opens the whole passport */
    var order = (me.seen || []).filter(function (id) { return earned.indexOf(id) >= 0; });
    earned.forEach(function (id) { if (order.indexOf(id) < 0) order.push(id); });
    var newest = order.slice(-FEW), pick = newest.concat(todo.slice(0, 2 * FEW - newest.length).map(function (x) { return x.s.id; }));
    if (pick.length < 2 * FEW) pick = pick.concat(order.slice(0, -FEW).slice(pick.length - 2 * FEW));   // little left to do: more of the earned ones
    D.stamps.forEach(function (s) { cards[s.id].hidden = !every && pick.indexOf(s.id) < 0; });
    var all = q(".vpp-all"); all.textContent = every ? T.few : fill(T.all, {total: total}); all.setAttribute("aria-expanded", String(every));

    /* "stamp earned": once per stamp, and only when we can remember that it was shown */
    if (me.bad) return;
    if (me.seen === null) { saveOwn({off: me.off, seen: earned}); return; }   // first visit: no fanfare for progress made before
    var fresh = earned.filter(function (id) { return me.seen.indexOf(id) < 0; });
    if (!fresh.length || !saveOwn({off: me.off, seen: me.seen.concat(fresh)}) || !celebrate) return;
    drop(fresh);
    var last = D.stamps.filter(function (s) { return s.id === fresh[fresh.length - 1]; })[0];   // always among the cards shown
    say(fill(fresh.length > 1 ? T.earnedn : T.earned, {stamp: last.name, n: fresh.length, m: fresh.length - 1}));
  }

  q(".vpp-off").addEventListener("click", function () {
    var me = own(), want = !offNow;
    offVisit = (!me.bad && saveOwn({off: want, seen: me.seen || []})) ? null : want;   // not saved: holds for this visit only
    q(".vpp-say").textContent = "";
    render(false);
  });
  q(".vpp-all").addEventListener("click", function () { every = !every; render(true); });
  addEventListener("storage", function (e) { if (e.key === null || WATCH.indexOf(e.key) >= 0) render(true); });
  addEventListener("vr-tracker", function (e) { var d = e.detail || {}; held = d.held || null; render(!d.imported); });
  addEventListener("pageshow", function (e) { if (e.persisted) render(true); });   // Back from the map: its new marks count
  root.hidden = false;
  render(true, true);
})();
