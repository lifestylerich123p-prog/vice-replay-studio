/* Dec 27: "Found it? Next one" on the guides (studio/guidenext.py). It shares the map's and the tracker's saved
   progress (vr-map-found = {pinId: 1}): every tap reads it fresh, changes one id and writes it back, unknown ids stay,
   and text we can't read is never overwritten. Saved spots and the chapter are only read. Nothing about a spot is sent. */
(function () {
  "use strict";
  var KEY = "vr-map-found", CHAP = "vr-map-chapter", MAX = 5;
  // a spot: [0 number, 1 id, 2 name, 3 area, 4 x, 5 y, 6 chapter or 0, 7 old ids, 8 may be suggested, 9 guide]
  function has(found, id, old) { return [id].concat(old || []).some(function (k) { return !!found[k]; }); }
  function choose(list, found, here, chap, from) {   // up to 5 next spots, best first, plus the nearest one's id
    var at = list.spots.filter(function (s) { return s[1] === from; })[0];
    function far(s) { return at ? Math.hypot((s[4] - at[4]) * list.w, (s[5] - at[5]) * list.h) : 0; }
    var c = list.spots.filter(function (s) {
      return s[8] && here.indexOf(s[1]) < 0 && !has(found, s[1], s[7]) && !(chap && s[6] > chap);
    }).sort(function (a, b) { return far(a) - far(b) || a[0] - b[0]; });
    var near = c.length ? c[0][1] : "";
    for (var i = 0; i < 3 && i < c.length; i++) if (c[i][9]) { c.unshift(c.splice(i, 1)[0]); break; }
    return {near: near, spots: c.slice(0, MAX)};
  }
  if (typeof module === "object" && module.exports) { module.exports = {choose: choose, has: has}; return; }

  var root = document.querySelector(".vrn"), data = root && root.querySelector(".vrn-data");
  if (!data) return;
  var D = JSON.parse(data.textContent), T = D.t, q = function (s) { return root.querySelector(s); };
  var btns = [].slice.call(root.querySelectorAll(".vrn-b")), say = q(".vrn-say"), then = q(".vrn-then"), card = q(".vrn-card");
  var here = btns.map(function (b) { return b.getAttribute("data-spot"); });
  var list = null, wait = null, failed = false, last = "", turn = 0, tap = 0, first = false, now = [], leaving = false, locked = false;
  function old(b) { return (b.getAttribute("data-old") || "").split(" ").filter(Boolean); }
  function fill(s, o) { return s.replace(/\{(\w+)\}/g, function (m, k) { return o[k]; }); }

  function read() {   // the saved spots; null = there is something we can't read, so hands off
    var raw, v;
    try { raw = localStorage.getItem(KEY); locked = false; } catch (e) { locked = true; return {}; }
    if (!raw) return {};
    try { v = JSON.parse(raw); } catch (e) { return null; }
    return v && typeof v === "object" && !Array.isArray(v) ? v : null;
  }
  function chapter() { try { return +JSON.parse(localStorage.getItem(CHAP)) || 0; } catch (e) { return 0; } }
  function tell(text, bad) {   // the one status line: read aloud, and visible when something went wrong
    say.classList.toggle("vrn-bad", !!bad);
    say.textContent = text && text === say.textContent ? text + "\u00a0" : text;
  }
  // counts only THAT something was used, once per page view (docs/PRIVACY-FEATURE-COUNTS.md); true = a count is loading
  var EVENTS = {mark: 1, uncompleted: 1, next: 1}, SENT = window.vrSent = window.vrSent || {};   // shared with the map when both are on one page
  function count(name, done) {
    if (!EVENTS[name] || SENT[name]) return false;
    SENT[name] = 1;
    try { if (localStorage.getItem("vr-no-count")) return false; } catch (e) { return false; }
    var f = document.createElement("iframe");
    f.src = "/e/" + name + "/";
    f.hidden = true; f.tabIndex = -1; f.title = ""; f.setAttribute("aria-hidden", "true");
    if (done) f.onload = done;
    document.body.appendChild(f);
    setTimeout(function () { if (f.parentNode) f.parentNode.removeChild(f); }, 8000);
    return true;
  }
  function load() {   // the spot list, once; a tap waits for it 3 seconds at most, and the next tap tries again
    if (list) return Promise.resolve();
    wait = wait || fetch(D.list).then(function (r) { if (!r.ok) throw 0; return r.json(); })
      .then(function (j) { list = j; failed = false; }, function () { wait = null; failed = true; }).then(draw);
    return Promise.race([wait, new Promise(function (go) { setTimeout(go, 3000); })]);
  }

  function draw() {
    var found = read(), bad = !found, any = false;
    found = found || {};
    btns.forEach(function (b) {
      var on = has(found, b.getAttribute("data-spot"), old(b)), pin = b.closest("li,.vrn-one").querySelector(".vrn-pin");
      any = any || on;
      b.setAttribute("aria-pressed", String(on));
      b.setAttribute("aria-disabled", String(bad));
      b.querySelector(".vrn-w").textContent = T[on ? "found" : "mark"];
      pin.classList.toggle("vrn-on", on);
    });
    if (bad) tell(T.noRead, true);
    else if (say.textContent.indexOf(T.noRead) === 0) tell("");
    then.hidden = !bad && !any;
    q(".vrn-first").hidden = bad || !first;
    now = [];
    if (then.hidden) return;
    if (bad) {   // only the way to the tracker, which the message asks for
      card.hidden = q(".vrn-end").hidden = q(".vrn-pick").hidden = true;
      q(".vrn-count span").textContent = "";
      then.classList.add("vrn-stop");
      return;
    }
    var pick = list && choose(list, found, here, chapter(), last || here[here.length - 1]);
    q(".vrn-count span").textContent = list ? fill(T.count, {n: total(found), total: D.total}) : "";
    now = pick ? pick.spots : [];
    card.hidden = pick ? !now.length : failed;
    q(".vrn-end").hidden = !pick || !!now.length;
    q(".vrn-end").textContent = T.done;
    q(".vrn-pick").hidden = !!pick || !failed;
    card.classList.toggle("vrn-wait", !now.length);
    then.classList.toggle("vrn-stop", card.hidden);
    if (!now.length) return;
    var s = now[turn % now.length], lines = [s[3], T[s[1] === pick.near ? "near" : "nearby"]], a = q(".vrn-go");
    if (s[6] && !chapter()) lines.push(fill(T.chapter, {n: s[6]}));
    card.querySelector(".vrn-pin").textContent = s[0];
    card.querySelector(".vrn-name").textContent = fill(T.next, {spot: s[2]});
    var dim = card.querySelector(".vrn-dim");
    dim.textContent = "";
    lines.forEach(function (l) { var i = document.createElement("span"); i.textContent = l; dim.appendChild(i); dim.appendChild(document.createTextNode(" ")); });
    a.href = s[9] || D.map + "#" + s[1];
    a.setAttribute("aria-label", T.go + ": " + s[2]);
    q(".vrn-more").hidden = now.length < 2;
  }
  function total(found) { return list.spots.filter(function (s) { return has(found, s[1], s[7]); }).length; }
  function nextLine() { var s = now[turn % now.length]; return s ? fill(T.next, {spot: s[2]}) + (s[3] ? ", " + s[3] : "") + "." : ""; }

  btns.forEach(function (b) {
    b.addEventListener("click", function () {
      var id = b.getAttribute("data-spot"), found = read(), on, was, me = ++tap;
      if (!found) { draw(); return; }
      if (locked) { draw(); tell(T.noSave, true); return; }   // what we couldn't look at, we never write over
      on = b.getAttribute("aria-pressed") !== "true";   // do what the button says, never the opposite of a newer save
      was = Object.keys(found).length;
      if (on) found[id] = 1; else [id].concat(old(b)).forEach(function (k) { delete found[k]; });
      try { localStorage.setItem(KEY, JSON.stringify(found)); } catch (e) { draw(); tell(T.noSave, true); return; }
      first = on && !was;
      last = on ? id : last === id ? "" : last;
      turn = 0;
      count(on ? "mark" : "uncompleted");
      dispatchEvent(new StorageEvent("storage", {key: KEY}));   // the browser tells other tabs only: a map on this page hears it here
      draw();
      tell("");
      if (!on) { tell(T.unmarked); return; }
      load().then(function () {   // one announcement per tap, once we know what comes next
        if (me !== tap) return;
        var f = read() || {};
        tell([T.marked, list ? fill(T.of, {n: total(f), total: D.total}) : "", nextLine() || (list ? T.done : "")].filter(Boolean).join(" "));
      });
    });
  });
  q(".vrn-more").addEventListener("click", function () { turn = (turn + 1) % now.length; draw(); tell(nextLine()); });
  q(".vrn-go").addEventListener("click", function (e) {
    var a = this, plain = !(e.button || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey);
    function leave() { if (leaving) { leaving = false; location.href = a.href; } }
    if (leaving) { e.preventDefault(); return; }
    if (count("next", plain ? leave : null) && plain) {   // the count needs a moment before this page goes away
      e.preventDefault(); leaving = true; setTimeout(leave, 500);
    }
  });
  addEventListener("storage", function (e) { if (!e.key || e.key === KEY || e.key === CHAP) { turn = 0; draw(); } });
  addEventListener("pageshow", function (e) { if (e.persisted) { leaving = false; draw(); } });
  root.classList.add("vrn-live");
  draw();
  if ("IntersectionObserver" in window) {
    new IntersectionObserver(function (seen, me) {
      if (seen.some(function (x) { return x.isIntersecting; })) { me.disconnect(); load(); }
    }, {rootMargin: "600px"}).observe(root);
  }
})();
