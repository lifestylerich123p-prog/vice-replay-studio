/* Dec 28: boxes for the 80 challenges (studio/challenges.py). It works on the list that is already in the page: each row
   gets a box, rows are hidden or shown, nothing is drawn again. Saved on this device only: vr-challenges = {id: 1}.
   Every change reads the saved value fresh, touches one id and writes it back; ids this page doesn't know are kept, and
   text we can't read is never overwritten. Which challenge is never sent. */
(function () {
  "use strict";
  var KEY = "vr-challenges";
  function goal(n, goals) {   // the next milestone: {m: how many more, at: the number} or null when all are done
    var at = Object.keys(goals).map(Number).sort(function (a, b) { return a - b; }).filter(function (g) { return g > n; })[0];
    return at ? {m: at - n, at: at} : null;
  }
  if (typeof module === "object" && module.exports) { module.exports = {goal: goal}; return; }

  var root = document.getElementById("challenge-list"), words = root && root.querySelector(".ch-data");
  if (!words) return;
  var T = JSON.parse(words.textContent), q = function (s) { return root.querySelector(s); };
  var all = function (s, el) { return [].slice.call((el || document).querySelectorAll(s)); };
  function fill(s, o) { return s.replace(/\{(\w+)\}/g, function (m, k) { return o[k]; }); }

  function read() {   // {v: the saved object, why: "" | "noSave" (blocked) | "noRead" (something we can't read)}
    var raw, v;
    try { raw = localStorage.getItem(KEY); } catch (e) { return {v: {}, why: "noSave"}; }
    if (!raw) return {v: {}, why: ""};
    try { v = JSON.parse(raw); } catch (e) { return {v: {}, why: "noRead"}; }
    return v && typeof v === "object" && !Array.isArray(v) ? {v: v, why: ""} : {v: {}, why: "noRead"};
  }
  var held = {};   // changes this browser refused to save, {id: 1 or 0}: tried again with every later change
  function put() {   // "" when everything is saved, otherwise why not
    var s = read(), ids = Object.keys(held);
    if (s.why || !ids.length) return s.why;
    ids.forEach(function (id) { if (held[id]) s.v[id] = 1; else delete s.v[id]; });
    try { localStorage.setItem(KEY, JSON.stringify(s.v)); } catch (e) { return "noSave"; }
    held = {};
    return "";
  }

  // counts only THAT the list was used, once per page view (docs/PRIVACY-FEATURE-COUNTS.md)
  var sent = false;
  function count() {
    if (sent) return;
    sent = true;
    try { if (localStorage.getItem("vr-no-count")) return; } catch (e) { return; }
    var f = document.createElement("iframe");
    f.src = "/e/challenges/";
    f.hidden = true; f.tabIndex = -1; f.title = ""; f.setAttribute("aria-hidden", "true");
    document.body.appendChild(f);
    setTimeout(function () { if (f.parentNode) f.parentNode.removeChild(f); }, 8000);
  }

  var show = "all", rows = all(".ch-list > li").map(function (li) {
    var id = li.id.replace("challenge-", ""), box = document.createElement("input"), name = li.querySelector("b"), rule = li.querySelector("span"), note = li.querySelector("small");
    var label = document.createElement("label");
    box.type = "checkbox"; box.id = "ch-box-" + id;
    box.autocomplete = "off";   // or the browser puts its own old ticks back after Back, over the saved ones
    rule.id = "ch-rule-" + id;
    if (note) note.id = "ch-note-" + id;
    box.setAttribute("aria-describedby", rule.id + (note ? " " + note.id : ""));
    li.insertBefore(label, name);
    label.appendChild(box); label.appendChild(name);
    return {li: li, id: id, box: box};
  });
  var lists = all(".ch-list").map(function (ul) {
    var h = document.getElementById("ch-" + ul.getAttribute("data-cat")), n = document.createElement("span"), p = document.createElement("p");
    n.className = "ch-of"; h.appendChild(document.createTextNode(" ")); h.appendChild(n);
    p.className = "ch-none"; p.hidden = true; ul.parentNode.insertBefore(p, ul.nextSibling);
    return {ul: ul, n: n, p: p, rows: rows.filter(function (r) { return r.li.parentNode === ul; })};
  });

  function draw() {
    var done = rows.filter(function (r) { return r.box.checked; }).length, g = goal(done, T.goals);
    q(".ch-n").textContent = fill(T.of, {n: done, total: rows.length});
    q(".ch-bar").value = done;
    q(".ch-next").textContent = g ? fill(T.next, {m: g.m, what: T.goals[g.at]}) : fill(T.every, {total: rows.length});
    lists.forEach(function (l) {
      var k = l.rows.filter(function (r) { return r.box.checked; }).length;
      l.n.textContent = k + " / " + l.rows.length;
    });
  }
  function filter() {   // only when a view is chosen: a row you just ticked stays where your finger is
    rows.forEach(function (r) { r.li.hidden = show !== "all" && r.box.checked !== (show === "done"); });
    lists.forEach(function (l) {
      var none = l.rows.every(function (r) { return r.li.hidden; });
      l.p.hidden = !none; l.p.textContent = none ? (show === "done" ? T.nonedone : T.noneleft) : "";
    });
    all("[data-show]", root).forEach(function (b) { b.setAttribute("aria-pressed", String(b.getAttribute("data-show") === show)); });
  }
  function load() {
    var why = put(), s = read();
    if (!s.why) rows.forEach(function (r) { r.box.checked = r.id in held ? !!held[r.id] : !!s.v[r.id]; });
    q(".ch-msg").textContent = why ? T[why] : "";
    draw(); filter();
  }

  rows.forEach(function (r) {
    r.box.addEventListener("change", function () {
      held[r.id] = r.box.checked ? 1 : 0;
      var why = put();
      q(".ch-msg").textContent = why ? T[why] : "";
      draw(); count();
    });
  });
  root.addEventListener("click", function (e) {
    var b = e.target.closest && e.target.closest("[data-show]");
    if (b) { show = b.getAttribute("data-show"); filter(); count(); }
  });
  window.addEventListener("storage", function (e) { if (e.key === null || e.key === KEY) load(); });   // ticked in another tab
  window.addEventListener("pageshow", function (e) { if (e.persisted) load(); });
  window.addEventListener("hashchange", function () {   // a link to a row that the chosen view hides
    rows.forEach(function (r) { if (r.li.hidden && "#" + r.li.id === location.hash) { show = "all"; filter(); r.li.scrollIntoView(); } });
  });
  root.classList.add("ch-live");
  document.documentElement.classList.add("ch-on");
  load();
})();
