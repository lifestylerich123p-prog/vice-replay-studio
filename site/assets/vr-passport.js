/* Dec 28: the Leonida Passport on the progress page (studio/passport.py, docs/PASSPORT-DESIGN.md). Stamps are worked out
   here on every visit from what the site already saves on this device. Those keys are only READ: vr-map-found,
   vr-map-chapter, vr-track-vehicles, vr-cheat-fav, vr-cheat-best, vr-night-clock, vr-night-seen, vr-night-steps. Text we
   can't read is copied once to <key>-unreadable (as vr-night.js does) and never overwritten. The one key of our own is
   vr-passport = {off, seen}. No streak, nothing sent, nothing counted. */
(function () {
  "use strict";
  var FOUND = "vr-map-found", CHAP = "vr-map-chapter", VEH = "vr-track-vehicles", FAV = "vr-cheat-fav", BEST = "vr-cheat-best",
      CLOCK = "vr-night-clock", SEEN = "vr-night-seen", STEPS = "vr-night-steps", OWN = "vr-passport";
  var WATCH = [FOUND, CHAP, VEH, FAV, BEST, CLOCK, SEEN, STEPS, OWN];

  /* ---- reading: {v: value, bad: true when the saved text can't be used} ---- */
  function raw(k) { try { return localStorage.getItem(k); } catch (e) { return null; } }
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
    keepBad(OWN, r);
    return {off: false, seen: null, bad: true};
  }
  function saveOwn(o) {   // read fresh, change only our two fields, keep anything else in the key
    var cur = own();
    if (cur.bad) return false;
    var r = raw(OWN), all = {};
    try { all = r ? JSON.parse(r) : {}; } catch (e) { return false; }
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
  var alias = {};
  D.spots.forEach(function (s) { (s[3] || []).forEach(function (o) { alias[o] = s[0]; }); });
  var offNow = false, offVisit = null;   // offVisit: the switch when it couldn't be saved (holds for this visit)

  /* ---- what each stamp has, from the saved lists ---- */
  function tally() {
    var f = marks(FOUND), veh = marks(VEH), fav = marks(FAV), best = marks(BEST), seen = marks(SEEN), steps = marks(STEPS), clk = marks(CLOCK);
    var found = {};
    Object.keys(f.v).forEach(function (k) { if (f.v[k]) found[alias[k] || k] = 1; });
    var chap = chapter(), have = {spots: {"": 0}}, open = {"": 0};
    D.spots.forEach(function (s) {
      var c = s[1];
      have.spots[c] = have.spots[c] || 0; open[c] = open[c] || 0;
      if (found[s[0]]) { have.spots[c]++; have.spots[""]++; }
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
          case "spots": return have.spots[s.cat] || 0;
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

  function render(celebrate) {
    var me = own(), t = tally(), earned = [], anyBad = false, best = null;
    offNow = offVisit !== null ? offVisit : me.off;
    q(".vpp-body").hidden = offNow; q(".vpp-hid").hidden = !offNow;
    var b = q(".vpp-off"); b.textContent = offNow ? T.show : T.hide; b.setAttribute("aria-pressed", offNow ? "true" : "false");
    if (offNow) return;
    D.stamps.forEach(function (s) {
      var li = cards[s.id], bad = t.bad[s.set], have = bad ? 0 : Math.min(t.n(s), s.need), on = !bad && have >= s.need;
      anyBad = anyBad || bad;
      li.classList.toggle("vpp-on", on); li.classList.toggle("vpp-pause", !!bad);
      li.querySelector(".vpp-num").textContent = bad ? "–" : on ? T.got : fill(T.left, {have: have, need: s.need});
      if (on) { earned.push(s.id); return; }
      if (bad) return;
      var left = s.need - have;
      if (s.set === "spots" && left > (t.open[s.cat] || 0)) return;   // can't be finished in the chosen chapter
      if (!best || left < best.left) best = {s: s, left: left};
    });
    q(".vpp-unread").hidden = !anyBad;
    var total = D.stamps.length, pct = Math.round(earned.length / total * 100), lv = D.levels[0][1];
    D.levels.forEach(function (l) { if (pct >= l[0]) lv = l[1]; });
    q(".vpp-lvname").textContent = T.level + ": " + lv;
    q(".vpp-count").textContent = "· " + fill(T.of, {n: earned.length, total: total});
    q(".vpp-bar").value = pct;
    var nx = q(".vpp-next"); nx.textContent = "";
    if (!earned.length) nx.textContent = T.empty;
    if (best) {
      var a = document.createElement("a"); a.href = best.s.link;
      a.textContent = fill(T.next, {stamp: best.s.name, n: best.left}) + " →";
      if (earned.length) nx.appendChild(a); else { nx.appendChild(document.createTextNode(" ")); nx.appendChild(a); }
    } else if (earned.length === total) nx.textContent = T.done;

    /* "stamp earned": once per stamp, and only when we can remember that it was shown */
    if (me.bad) return;
    if (me.seen === null) { saveOwn({off: me.off, seen: earned}); return; }   // first visit: no fanfare for progress made before
    var fresh = earned.filter(function (id) { return me.seen.indexOf(id) < 0; });
    if (!fresh.length || !celebrate) return;
    if (!saveOwn({off: me.off, seen: me.seen.concat(fresh)})) return;
    fresh.forEach(function (id) { cards[id].classList.add("vpp-new"); });
    var first = D.stamps.filter(function (s) { return s.id === fresh[0]; })[0];
    say(fill(T.earned, {stamp: first.name}) + (fresh.length > 1 ? " +" + (fresh.length - 1) : ""));
  }

  q(".vpp-off").addEventListener("click", function () {
    var me = own(), want = !offNow;
    offVisit = (!me.bad && saveOwn({off: want, seen: me.seen || []})) ? null : want;   // not saved: holds for this visit only
    render(false);
    q(".vpp-off").focus();
  });
  addEventListener("storage", function (e) { if (e.key === null || WATCH.indexOf(e.key) >= 0) render(true); });
  root.hidden = false;
  render(true);
})();
