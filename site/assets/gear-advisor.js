/* Vice Replay storage + accessory advisor (Nov 29). Progressive enhancement: without JavaScript every platform's facts
   and every product category stay visible; with it, picking a console shows only what fits it and the calculator
   works. The chosen console is remembered in this browser only (localStorage); nothing is sent anywhere. */
(function () {
  var root = document.getElementById("vr-advisor"), dataEl = document.getElementById("vr-advisor-data");
  if (!root || !dataEl) return;
  var D = JSON.parse(dataEl.textContent), T = D.t, KEY = "vr-gear-platform";
  var panels = [].slice.call(root.querySelectorAll("[data-panel]")), cats = [].slice.call(root.querySelectorAll("[data-platforms]"));
  var buttons = [].slice.call(root.querySelectorAll("[data-pick]")), sel = root.querySelector("#vr-calc-platform");
  function load() { try { return localStorage.getItem(KEY); } catch (e) { return null; } }
  function save(v) { try { localStorage.setItem(KEY, v); } catch (e) { /* private mode */ } }
  function pick(id, remember) {
    var ok = D.platforms.some(function (p) { return p.id === id; });
    buttons.forEach(function (b) { b.setAttribute("aria-pressed", String(ok && b.getAttribute("data-pick") === id)); });
    panels.forEach(function (p) { p.hidden = ok && p.getAttribute("data-panel") !== id; });
    cats.forEach(function (c) { c.hidden = ok && c.getAttribute("data-platforms").split(" ").indexOf(id) < 0; });
    if (ok && sel) sel.value = id;
    if (ok && remember) save(id);
    calc();
  }
  buttons.forEach(function (b) { b.addEventListener("click", function () { pick(b.getAttribute("data-pick"), true); }); });
  root.querySelector("[data-showall]").addEventListener("click", function () {
    buttons.forEach(function (b) { b.setAttribute("aria-pressed", "false"); });
    panels.concat(cats).forEach(function (x) { x.hidden = false; });
    save("");
  });

  function num(id) {
    var v = parseFloat((root.querySelector("#" + id) || {}).value);
    return isFinite(v) && v >= 0 ? Math.min(v, 100000) : null;
  }
  var out = root.querySelector("#vr-calc-out"), form = root.querySelector("#vr-calc");
  if (form) form.addEventListener("submit", function (e) { e.preventDefault(); });
  function fmt(n) { return Math.round(n).toLocaleString(D.lang === "es" ? "es" : "en"); }
  function calc() {
    if (!out) return;
    var free = num("vr-free"), game = num("vr-game"), n = num("vr-n") || 0, avg = num("vr-avg") || 0, keep = num("vr-keep") || 0;
    if (free === null || game === null) { out.textContent = T.fill; return; }
    var plat = sel ? sel.value : "", p = D.platforms.filter(function (x) { return x.id === plat; })[0];
    var need = game + n * avg + keep, short = need - free, msg;
    if (short <= 0) {
      msg = T.enough.replace("{left}", fmt(-short));
    } else {
      // Only consoles whose maker publishes a maximum (PS5: 8 TB) get a drive size; elsewhere we state the space only.
      var sizes = [1, 2, 4, 8], max = p && p.max_tb ? p.max_tb : null, pickTb = null;
      for (var i = 0; max && i < sizes.length; i++) { if (sizes[i] <= max && sizes[i] * 931 >= short) { pickTb = sizes[i]; break; } }
      msg = T.short.replace("{need}", fmt(short)) + " " + (!max ? T.nomax : pickTb ? T.size.replace("{tb}", pickTb) : T.toobig);
    }
    var note = p ? (T.note[p.id] || "") : "";
    out.textContent = msg + (note ? " " + note : "");
  }
  [].slice.call(root.querySelectorAll("#vr-calc input, #vr-calc select")).forEach(function (el) {
    el.addEventListener("input", calc); el.addEventListener("change", calc);
  });
  var hash = (location.hash || "").slice(1), start = hash || load();
  if (start) pick(start, false); else calc();
  // A link from a storage guide (/gear/#ps5, #xsx, #vr-advisor) lands on the advisor, not the top of the page.
  if (hash && (hash === "vr-advisor" || D.platforms.some(function (p) { return p.id === hash; }))) {
    try { root.scrollIntoView(); } catch (e) { /* old browsers */ }
  }
})();
