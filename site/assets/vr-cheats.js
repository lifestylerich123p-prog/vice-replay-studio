/* Dec 27: the cheat finder and the Big view (studio/cheatfinder.py). It works on the list that is already in the page:
   rows that don't match are hidden, nothing is drawn again, so focus stays where it is. Saved on this device only:
   vr-cheat-fav = {cheat id: 1}, vr-cheat-best = {cheat id: seconds}. Every change reads the saved value fresh, touches
   one id and writes it back; text we can't read is never overwritten. Which cheat is never sent. */
(function () {
  "use strict";
  var FAV = "vr-cheat-fav", BEST = "vr-cheat-best", KEYS = {ArrowUp: "↑", ArrowDown: "↓", ArrowLeft: "←", ArrowRight: "→"}, LONGEST = 10;
  function plain(s) {   // no accents, no signs: "Munición" -> " municion "
    return " " + String(s).toLowerCase().normalize("NFD").replace(/[\u0300-\u036f]/g, "").replace(/[^a-z0-9]+/g, " ").trim() + " ";
  }
  function finds(text, asked) {   // every word asked for starts a word of the cheat
    return plain(asked).trim().split(" ").every(function (w) { return text.indexOf(" " + w) >= 0; });
  }
  if (typeof module === "object" && module.exports) { module.exports = {plain: plain, finds: finds}; return; }

  var root = document.getElementById("cheat-finder"), data = root && root.querySelector(".ct-data");
  if (!data) return;
  var D = JSON.parse(data.textContent), T = D.t, dlg = root.querySelector(".ctb");
  var q = function (s) { return root.querySelector(s); }, all = function (s, el) { return [].slice.call((el || root).querySelectorAll(s)); };
  function fill(s, o) { return s.replace(/\{(\w+)\}/g, function (m, k) { return o[k]; }); }
  function make(tag, cls, text) { var el = document.createElement(tag); if (cls) el.className = cls; if (text) el.textContent = text; return el; }
  function tell(el, text, bad) {   // a line that is read aloud; the same words twice are still a new message
    el.classList.toggle("ct-bad", !!bad);
    el.textContent = text && text === el.textContent ? text + "\u00a0" : text;
  }

  // ---------- saved on this device ----------
  function read(key) {   // {v: the saved object, why: "" | "noSave" (blocked) | "noRead" (there is something we can't read)}
    var raw, v;
    try { raw = localStorage.getItem(key); } catch (e) { return {v: {}, why: "noSave"}; }
    if (raw === null || raw === "") return {v: {}, why: ""};
    try { v = JSON.parse(raw); } catch (e) { return {v: {}, why: "noRead"}; }
    return v && typeof v === "object" && !Array.isArray(v) ? {v: v, why: ""} : {v: {}, why: "noRead"};
  }
  function change(key, edit) {   // "" when it is saved, otherwise why not
    var s = read(key);
    if (s.why) return s.why;
    edit(s.v);
    try { localStorage.setItem(key, JSON.stringify(s.v)); } catch (e) { return "noSave"; }
    return "";
  }
  function best(id) { var s = read(BEST).v[id]; return typeof s === "number" && s > 0 && isFinite(s) ? s : 0; }

  // counts only THAT the finder was used, once per page view (docs/PRIVACY-FEATURE-COUNTS.md)
  var EVENTS = {cheats: 1}, SENT = {};
  function count(name) {
    if (!EVENTS[name] || SENT[name]) return;
    SENT[name] = 1;
    try { if (localStorage.getItem("vr-no-count")) return; } catch (e) { return; }
    var f = document.createElement("iframe");
    f.src = "/e/" + name + "/";
    f.hidden = true; f.tabIndex = -1; f.title = ""; f.setAttribute("aria-hidden", "true");
    document.body.appendChild(f);
    setTimeout(function () { if (f.parentNode) f.parentNode.removeChild(f); }, 8000);
  }

  // ---------- the rows ----------
  var byId = {}, canBig = typeof dlg.showModal === "function";
  var rows = all(".cheats[data-g] > .cheat", document).map(function (el) {
    var a = el.querySelector(".cheat-c"), id = el.id.replace("cheat-", ""), name = el.querySelector("b").textContent, star = make("button", "ct-star");
    star.type = "button";
    el.querySelector(".cheat-n").appendChild(star);
    var r = {el: el, a: a, id: id, name: name, code: a.textContent, group: el.parentNode.getAttribute("data-g"), star: star, shown: 0,
      text: plain(el.querySelector(".cheat-n").textContent + " " + (D.more[id] || ""))};
    r.say = r.code.split("").map(function (x) { return D.say[x]; }).join(", ");
    star.addEventListener("click", function () { keep(r, r.star, function (text, bad) { note(r, text, bad); }); });
    if (canBig) {
      a.setAttribute("role", "button");
      a.setAttribute("aria-haspopup", "dialog");
      a.setAttribute("aria-label", name + ": " + r.say + ". " + T.big);
      a.addEventListener("click", function (e) {
        if (e.button || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return;   // a new tab still opens the link
        e.preventDefault(); open(r);
      });
      a.addEventListener("keydown", function (e) { if (e.key === " ") { e.preventDefault(); open(r); } });
    }
    return byId[id] = r;
  });
  var groups = all(".cheats[data-g]", document).map(function (box) { return {box: box, head: box.previousElementSibling, key: box.getAttribute("data-g")}; });
  var say = q(".ct-say"), input = q("#ct-q"), chips = all(".ct-chips button"), typed = q(".ct-typed"), seq = "", show = "all", keyboard = false, wait = 0;

  function word(b, on, name) {
    b.setAttribute("aria-pressed", String(on));
    b.textContent = T[on ? "saved" : "save"];
    b.setAttribute("aria-label", b.textContent + ": " + name);
  }
  function stars() {
    var fav = read(FAV).v;
    rows.forEach(function (r) { word(r.star, !!fav[r.id], r.name); });
    if (cur) word(q(".ctb-save"), !!fav[cur.id], cur.name);
  }
  function keep(r, b, answer) {
    var on = false, why = change(FAV, function (v) { on = !v[r.id]; if (on) v[r.id] = 1; else delete v[r.id]; });
    count("cheats");
    stars();
    answer(why ? T[why] : on ? T.kept : T.gone, !!why);
  }
  function note(r, text, bad) {   // the finder's line may be far away, so trouble is also written under the cheat
    var old = r.el.querySelector(".ct-trouble");
    if (old) old.parentNode.removeChild(old);
    if (bad) { old = make("p", "ct-trouble", text); r.el.insertBefore(old, r.a); }
    tell(say, text, bad);
  }

  // ---------- finding ----------
  function line(n, hit, asked) {
    if (show === "fav" && !n && !seq && !asked) { var why = read(FAV).why; return why ? T[why] : T.noFav; }
    if (!n) return seq && !asked && show === "all" ? T.noArrows : asked && !seq && show === "all" ? T.noWord : T.noAll;
    if (hit) return fill(T.exact, {name: hit.name});
    return seq ? (n === 1 ? T.start1 : fill(T.start, {n: n})) : n === 1 ? T.one : fill(T.many, {n: n});
  }
  function look(slowly) {   // which rows are shown, and one short line about it
    var asked = input.value.trim(), fav = show === "fav" ? read(FAV).v : null, n = 0, hit = null, seen = {};
    rows.forEach(function (r) {
      var on = (show === "all" || (fav ? !!fav[r.id] : r.group === show)) && (!seq || r.code.indexOf(seq) === 0) && (!asked || finds(r.text, asked));
      if (r.el.hidden === on) r.el.hidden = !on;
      if (on) { n++; seen[r.group] = 1; if (r.code === seq) hit = r; }
      var lit = on ? seq.length : 0;
      if (lit !== r.lit) {   // the arrows already entered change colour
        r.lit = lit;
        r.a.textContent = r.code.slice(lit);
        if (lit) r.a.insertBefore(make("span", "ct-lit", r.code.slice(0, lit)), r.a.firstChild);
      }
    });
    groups.forEach(function (g) { g.box.hidden = g.head.hidden = !seen[g.key]; });
    root.classList.toggle("ct-word", !!asked && !seq);   // looking for a word: the pad steps aside, so the cheats found are right under the box
    typed.classList.toggle("ct-off", !seq);
    q(".ct-know").classList.toggle("ct-off", !!seq);
    typed.textContent = seq;
    typed.setAttribute("aria-label", seq.split("").map(function (x) { return D.say[x]; }).join(", "));
    q(".ct-reset").hidden = !asked && !seq && show === "all";
    clearTimeout(wait);
    var text = line(n, hit, asked);
    if (slowly) wait = setTimeout(function () { tell(say, text); }, 350); else tell(say, text);   // not one message per letter
  }
  function chip(k) { show = k; chips.forEach(function (b) { b.setAttribute("aria-pressed", String(b.getAttribute("data-show") === k)); }); }
  function reset() { seq = ""; input.value = ""; chip("all"); look(); }
  function flash(pad, a) {
    var b = pad.querySelector('[data-k="' + a + '"]');
    b.classList.add("ct-hit");
    setTimeout(function () { b.classList.remove("ct-hit"); }, 140);
  }
  function press(a) { flash(q(".ct-find"), a); if (seq.length < LONGEST) seq += a; count("cheats"); look(); }
  function undo() { seq = seq.slice(0, -1); look(); }
  function arrow(e) { return e.ctrlKey || e.metaKey || e.altKey || e.shiftKey ? "" : KEYS[e.key] || ""; }

  all(".ct-find [data-k]").forEach(function (b) { b.addEventListener("click", function () { press(b.getAttribute("data-k")); }); });
  q(".ct-undo").addEventListener("click", undo);
  q(".ct-clear").addEventListener("click", function () { seq = ""; look(); });
  q(".ct-reset").addEventListener("click", function () { reset(); input.focus({preventScroll: true}); });
  input.addEventListener("input", function () { count("cheats"); look(true); });
  input.addEventListener("keydown", function (e) {   // Enter: on to the first cheat found (and the phone's keyboard closes)
    if (e.key !== "Enter" || e.isComposing) return;
    var r = rows.filter(function (x) { return !x.el.hidden; })[0];
    if (input.value.trim() && r) { e.preventDefault(); r.a.focus({preventScroll: true}); r.el.scrollIntoView({block: "center"}); }
  });
  chips.forEach(function (b) { b.addEventListener("click", function () { count("cheats"); chip(b.getAttribute("data-show")); look(); }); });
  // the arrow keys belong to the page: the finder takes them only on its own pad, or after "Use my keyboard's arrows"
  q(".ct-find .ct-pad").addEventListener("keydown", function (e) {
    var a = arrow(e);
    if (a) { e.preventDefault(); e.stopPropagation(); press(a); } else if (e.key === "Backspace") { e.preventDefault(); undo(); }
  });
  function useKeys(on) { keyboard = on; q(".ct-kb").setAttribute("aria-pressed", String(on)); tell(say, T[on ? "kbOn" : "kbOff"]); }
  q(".ct-kb").addEventListener("click", function () { useKeys(!keyboard); });
  document.addEventListener("keydown", function (e) {
    if (!keyboard || dlg.open || e.defaultPrevented) return;
    if (e.key === "Escape") { useKeys(false); return; }
    if (e.target.closest && e.target.closest("input,textarea,select,[contenteditable]")) return;
    var a = arrow(e);
    if (a) { e.preventDefault(); press(a); } else if (e.key === "Backspace") { e.preventDefault(); undo(); }
  });
  // a link to a cheat (or a group) that the finder is hiding: show everything first
  function target(hash) {
    var el = null;
    try { el = hash.length > 1 && document.getElementById(decodeURIComponent(hash.slice(1))); } catch (e) { /* a broken link */ }
    return el && el.closest("[hidden]") && (el.closest(".cheats") || groups.some(function (g) { return g.head === el; })) ? el : null;
  }
  document.addEventListener("click", function (e) {
    var a = e.target.closest && e.target.closest('a[href^="#"]');
    if (a && !e.defaultPrevented && target(a.getAttribute("href"))) reset();
  });
  addEventListener("hashchange", function () { var el = target(location.hash); if (el) { reset(); el.scrollIntoView(); } });

  // ---------- the Big view ----------
  var cur = null, from = null, code = q(".ctb-code"), talk = q(".ctb-say"), leaving = false, then = null, lock = null, turn = 0, run = null;
  function drawing(a) {   // our own block arrow. Its direction is in the drawing, never in the stylesheet: a late or missing .css must not show a wrong code
    var ns = "http://www.w3.org/2000/svg", s = document.createElementNS(ns, "svg"), p = document.createElementNS(ns, "path");
    s.setAttribute("viewBox", "0 0 24 24");
    s.setAttribute("class", "ctb-" + {"↑": "u", "↓": "d", "←": "l", "→": "r"}[a]);
    p.setAttribute("d", "M12 1.5 22 12.5H16.2V22.5H7.8V12.5H2Z");
    p.setAttribute("transform", "rotate(" + {"↑": 0, "→": 90, "↓": 180, "←": 270}[a] + " 12 12)");
    s.appendChild(p);
    return s;
  }
  function fit() {   // the number of columns that gives the largest arrows on this screen, held either way
    var w = code.clientWidth, h = code.clientHeight, n = code.children.length, c, size, big = 0, cols = 3;
    for (c = 3; c <= n; c++) { size = Math.min(w / c, h / Math.ceil(n / c), 260); if (size > big + 1) { big = size; cols = c; } }
    code.style.setProperty("--c", cols);
    code.style.setProperty("--cell", Math.floor(big) + "px");
  }
  if ("ResizeObserver" in window) new ResizeObserver(function () { if (dlg.open) fit(); }).observe(code);
  else addEventListener("resize", function () { if (dlg.open) fit(); });
  function open(r, again) {
    if (cur) shut();
    if (leaving) { then = r; return; }
    cur = r;
    from = again ? null : r.a;
    count("cheats");
    q("#ctb-n").textContent = r.name;
    code.textContent = "";
    code.setAttribute("aria-label", r.say);
    r.code.split("").forEach(function (a) { code.appendChild(drawing(a)); });
    practise(false);
    tell(talk, "");
    stars();
    if (!again) {
      var s = {}, k;
      for (k in history.state || {}) s[k] = history.state[k];
      s.cheat = r.id;
      history.pushState(s, "");   // so Back closes the Big view instead of leaving the page
    }
    dlg.hidden = false;
    dlg.showModal();
    fit();
    q(".ctb-close").focus({preventScroll: true});
    stayAwake();
  }
  function stayAwake() {
    var me = ++turn, text = q(".ctb-awake");
    if (!text.textContent) text.textContent = T.dark;
    if (!navigator.wakeLock) return;
    navigator.wakeLock.request("screen").then(function (l) {
      if (me !== turn || !dlg.open) { l.release(); return; }
      lock = l;
      text.textContent = T.awake;
      l.addEventListener("release", function () { if (lock === l) { lock = null; text.textContent = T.dark; } });
    }).catch(function () { if (me === turn) text.textContent = T.dark; });   // low battery, for example
  }
  document.addEventListener("visibilitychange", function () { if (!document.hidden && dlg.open && !lock) stayAwake(); });
  function shut() {   // once per opening, at once: the browser's own "close" event comes later
    if (!cur) return;
    var l = lock;
    turn++; lock = run = cur = null;
    if (l) l.release();
    if (dlg.open) dlg.close();
    dlg.hidden = true;
    if (from) from.focus({preventScroll: true});
    if (history.state && history.state.cheat) { leaving = true; history.back(); }
  }
  dlg.addEventListener("close", function () { if (!dlg.open) shut(); });   // Escape, or Back on Android
  addEventListener("popstate", function (e) {
    var id = e.state && e.state.cheat, next = then;
    leaving = false; then = null;
    if (cur) { if (!id) shut(); }
    else if (next) open(next);
    else if (id && byId[id]) open(byId[id], true);   // Forward
  });
  q(".ctb-close").addEventListener("click", shut);
  q(".ctb-save").addEventListener("click", function () { keep(cur, this, function (text, bad) { tell(talk, text, bad); }); });
  q(".ctb-copy").addEventListener("click", function () {
    var r = cur, no = function () { if (cur === r) tell(talk, fill(T.noCopy, {code: r.code}), true); };
    if (!navigator.clipboard || !navigator.clipboard.writeText) { no(); return; }
    navigator.clipboard.writeText(r.name + ": " + r.code + " (" + r.say + ")").then(function () { if (cur === r) tell(talk, T.copied); }, no);
  });

  // practice: enter the code on the pad against the clock
  function practise(on) {
    run = on ? {i: 0, t: 0} : null;
    q(".ctb-pad").hidden = !on;
    q(".ctb-how").hidden = q(".ctb-save").hidden = q(".ctb-copy").hidden = on;
    q(".ctb-go").textContent = T[on ? "stop" : "practice"];
    dlg.classList.toggle("ctb-on", on);
    marks();
  }
  function marks() { [].forEach.call(code.children, function (s, i) { s.classList.toggle("ctb-past", !!run && i < run.i); s.classList.toggle("ctb-now", !!run && i === run.i); }); }
  function step(a) {
    flash(q(".ctb-pad"), a);
    if (!run.t) run.t = performance.now();
    if (cur.code.charAt(run.i) !== a) {
      run = {i: 0, t: 0};
      tell(talk, T.bad, true);
      code.classList.remove("ctb-no"); void code.offsetWidth; code.classList.add("ctb-no");
    } else if (++run.i === cur.code.length) finish();
    else if (talk.textContent) tell(talk, "");
    marks();
  }
  function finish() {
    var id = cur.id, s = Math.max(0.1, Math.round((performance.now() - run.t) / 100) / 10), old = best(id), why = "";
    if (!old || s < old) why = change(BEST, function (v) { v[id] = s; });
    tell(talk, fill(T.done, {s: s.toFixed(1)}) + " " + (why ? T[why] : !old || s < old ? T.first : fill(T.best, {s: old.toFixed(1)})), !!why);
    run = {i: 0, t: 0};
  }
  q(".ctb-go").addEventListener("click", function () {
    practise(!run);
    var s = run && best(cur.id);
    tell(talk, run ? T.ready + (s ? " " + fill(T.best, {s: s.toFixed(1)}) : "") : "");
  });
  all(".ctb-pad [data-k]").forEach(function (b) { b.addEventListener("click", function () { step(b.getAttribute("data-k")); }); });
  dlg.addEventListener("keydown", function (e) { var a = run && arrow(e); if (a) { e.preventDefault(); step(a); } });

  addEventListener("storage", function (e) { if (!e.key || e.key === FAV) stars(); });
  addEventListener("pageshow", function (e) { if (e.persisted) stars(); });
  stars();
  root.classList.add("ct-live");
  if (canBig && history.state && byId[history.state.cheat]) open(byId[history.state.cheat], true);   // the phone reloaded the tab
})();
