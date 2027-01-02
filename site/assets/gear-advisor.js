/* Vice Replay storage + accessory advisor (Nov 29). Progressive enhancement: without JavaScript every platform's facts
   and every product category stay visible; with it, picking a console shows only what fits it and the calculator
   works. The chosen console is remembered in this browser only (localStorage); nothing is sent anywhere. */
/* One answer from the typed numbers. Free space already leaves out installed games, so only downloads still to come
   count against it. States: fill, bad, pair (half of "other downloads" missing), enough, free (fix it without buying),
   buy (still short after what the visitor says they can free). */
function vrStorage(v) {
  function num(x) { return x === "" || x == null ? null : Number(x); }
  var f = num(v.free), g = num(v.game), n = num(v.n), a = num(v.avg), k = num(v.keep), c = num(v.freeable);
  if ([f, g, n, a, k, c].some(function (x) { return x !== null && !(x >= 0 && x <= 100000); }) || (n !== null && n % 1)) return { state: "bad" };
  if (f === null || !g) return { state: "fill" };
  if ((n && !a) || (a && n === null)) return { state: "pair" };
  // Store pages show decimals (61.2 GB): rounded, or 61.2 - 45.6 - 15.6 would leave "about 1 GB" missing.
  function gb(x) { return Math.round(x * 100) / 100; }
  var short = gb(g + (n || 0) * (a || 0) + (k || 0) - f);
  if (short <= 0) return { state: "enough", left: Math.floor(-short), keep: k || 0 };
  if (c === null || c >= short) return { state: "free", need: Math.ceil(short), covered: c !== null };
  return { state: "buy", need: Math.ceil(short), still: Math.ceil(gb(short - c)) };
}
if (typeof module !== "undefined") module.exports = vrStorage;
(function () {
  if (typeof document === "undefined") return;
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
  // The visitor's own choice replaces a console named in the address (/gear/#ps5), so a reload keeps the choice.
  function choose(id) {
    if (known((location.hash || "").slice(1))) {
      try { history.replaceState(history.state, "", location.pathname + location.search + (id ? "#" + id : "")); } catch (e) { /* file: pages */ }
    }
    if (id) pick(id, true); else showAll(true);
  }
  buttons.forEach(function (b) { b.addEventListener("click", function () { choose(b.getAttribute("data-pick")); }); });
  function showAll(remember) {
    buttons.forEach(function (b) { b.setAttribute("aria-pressed", "false"); });
    panels.concat(cats).forEach(function (x) { x.hidden = false; });
    if (sel) sel.value = "";
    if (remember) save("");
    calc();
  }
  root.querySelector("[data-showall]").addEventListener("click", function () { choose(""); });

  var out = root.querySelector("#vr-calc-out"), next = root.querySelector("#vr-calc-next"), form = root.querySelector("#vr-calc");
  var more = root.querySelector("#vr-freeable-row");
  if (form) form.addEventListener("submit", function (e) { e.preventDefault(); });
  function fmt(n) { return n.toLocaleString(D.lang === "es" ? "es" : "en"); }
  function val(id) { var e = root.querySelector("#" + id); return !e ? "" : e.validity && e.validity.badInput ? "x" : e.value; }
  function link(href, text) {
    // Leaving a number field runs calc() in the middle of a tap on this link: the same link must stay in place.
    var a = next.firstElementChild;
    if (a && a.getAttribute("href") === href && a.textContent === text) return;
    next.textContent = "";
    if (!href) return;
    a = document.createElement("a"); a.href = href; a.textContent = text;
    a.style.display = "inline-block"; a.style.padding = "12px 0";   // one full-size tap area, also when the text wraps
    next.appendChild(a);
  }
  // "Compare storage" moves to the card without a new address, so Back and reload keep the chosen console.
  next.addEventListener("click", function (e) {
    var a = e.target.closest && e.target.closest("a"), h = a && a.getAttribute("href"), card = h && h[0] === "#" && document.getElementById(h.slice(1));
    if (!card) return;
    e.preventDefault(); card.tabIndex = -1; card.focus({ preventScroll: true }); card.scrollIntoView();
  });
  function calc() {
    if (!out) return;
    var r = vrStorage({ free: val("vr-free"), game: val("vr-game"), n: val("vr-n"), avg: val("vr-avg"), keep: val("vr-keep"), freeable: val("vr-freeable") });
    var id = sel ? sel.value : "", p = D.platforms.filter(function (x) { return x.id === id; })[0], msg = T[r.state] || "", href = "", text = "";
    if (r.state === "fill" || r.state === "bad" || r.state === "pair") { out.textContent = msg; link(); if (r.state !== "bad") more.hidden = true; return; }
    more.hidden = r.state === "enough";
    if (r.state === "enough") {
      msg = !r.left && r.keep ? T.exactkept.replace("{keep}", fmt(r.keep))
        : (r.left ? T.enough : T.exact).replace("{left}", fmt(r.left)) + (r.keep ? " " + T.kept.replace("{keep}", fmt(r.keep)) : "");
    } else if (r.state === "free") {
      msg = (r.covered ? T.freeok : T.free).replace("{need}", fmt(r.need)); href = T.fix; text = T.fixlabel;
    } else {
      msg = T.buy.replace("{need}", fmt(r.need)).replace("{still}", fmt(r.still)) + " ";
      if (!p) msg += T.pick;
      else {
        // Only consoles whose maker publishes a maximum (PS5: 8 TB) get a drive size; elsewhere we state the space only.
        var tb = p.max_tb ? [1, 2, 4, 8].filter(function (x) { return x <= p.max_tb && x * 931 >= r.still; })[0] : null;
        msg += (!p.max_tb ? T.nomax : tb ? T.size.replace("{tb}", tb) : T.toobig) + " " + (T.note[p.id] || "");
        if (p.cat) { href = "#vr-cat-" + p.cat; text = T.compare; }
      }
    }
    out.textContent = msg.trim();
    link(href, text);
  }
  [].slice.call(root.querySelectorAll("#vr-calc input")).forEach(function (el) {
    el.addEventListener("input", calc); el.addEventListener("change", calc);
  });
  // The calculator's console and the cards below it are one choice: changing either changes both.
  if (sel) sel.addEventListener("change", function () { choose(sel.value); });
  function known(id) { return D.platforms.some(function (p) { return p.id === id; }); }
  function fromHash(first) {
    var h = (location.hash || "").slice(1), saved = load();
    if (known(h)) pick(h, true);
    else if (first) { if (known(saved)) pick(saved, false); else showAll(); }
    // A link from a guide (/gear/#ps5, #xsx, #vr-advisor) lands on the advisor, not the top of the page.
    if (known(h) || (first && h === "vr-advisor")) { try { root.scrollIntoView(); } catch (e) { /* old browsers */ } }
  }
  addEventListener("hashchange", function () { fromHash(false); });
  // Back from a guide: the browser puts the typed numbers and console back after this script ran, so answer them again.
  addEventListener("pageshow", function () { if (sel && known(sel.value)) pick(sel.value, false); else calc(); });
  fromHash(true);
})();
