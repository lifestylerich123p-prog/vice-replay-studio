/* The look of the progress page (studio/skin/progress.py). It reads no saved entry itself: vr-progress.js works everything
   out, writes it into the page and says "vr-tracker"; this only repeats it in the skyline, the bars and the full list. */
(function () {
  "use strict";
  var $ = function (id) { return document.getElementById(id); }, all = function (s, r) { return [].slice.call((r || document).querySelectorAll(s)); };
  var root = $("vr-me"), dataEl = $("vr-me-data"), city = document.querySelector(".city"), cats = $("vrme-cats"), list = $("all-spots");
  if (!root || !dataEl || !city || !cats || !list) return;
  var D = JSON.parse(dataEl.textContent), T = D.t, pin = Object.create(null), order = {};
  D.pins.forEach(function (p) { pin[p.id] = p; (order[p.cat] = order[p.cat] || []).push(p.id); });
  function add(tag, cls, text) { var e = document.createElement(tag); e.className = cls; if (text) e.textContent = text; return e; }
  function label(b, text) {   // "Marcar encontrado": on phones only "Marcar" is seen, the name stays whole (progress.css)
    var i = document.documentElement.lang === "es" && (text === T.mark || text === T.markOwned) ? text.indexOf(" ") : -1;
    b.textContent = i < 0 ? text : text.slice(0, i);
    if (i > 0) b.appendChild(add("span", "nx", text.slice(i)));
  }
  function idOf(a) { var i = a.getAttribute("href").indexOf("#"); return i < 0 ? "" : decodeURIComponent(a.getAttribute("href").slice(i + 1)); }

  function row(li) {   // "16. Giant crab": the number goes on a round pin in the colour of its category
    var a = li.querySelector("a"), p = a && pin[idOf(a)], b = li.querySelector(".vrme-mark");
    if (!p || li.querySelector(".pin")) return;
    var dot = add("span", "pin", String(p.n));
    dot.setAttribute("aria-hidden", "true"); dot.setAttribute("data-c", p.cat);
    a.textContent = ""; a.appendChild(add("span", "em", p.n + ". ")); a.appendChild(document.createTextNode(p.t));
    li.insertBefore(dot, a);
    if (b) { b.setAttribute("aria-label", b.textContent + ": " + p.t); label(b, b.textContent); }
  }

  function draw() {
    var open = Object.create(null), got = 0;   // the tracker lists what is still open under each category
    all("details a", cats).forEach(function (a) { open[idOf(a)] = 1; });
    all(".bg", city).forEach(function (g) {
      var ids = order[g.getAttribute("data-c")] || [];
      all(".wn rect", g).forEach(function (w, i) { var on = !open[ids[i]]; got += on; w.setAttribute("class", on ? "lit" : ""); });
    });
    city.setAttribute("aria-label", $("vrme-count").textContent + " " + $("vrme-of").textContent);
    city.setAttribute("class", "city" + (got === all(".wn rect", city).length ? " whole" : ""));
    all(".vrme-mark", list).forEach(function (b) {
      var id = b.getAttribute("data-id"), on = !open[id], text = on ? "\u2713 " + T.found : T.mark;
      b.setAttribute("aria-pressed", String(on)); label(b, text); b.setAttribute("aria-label", text + ": " + pin[id].t);
      b.parentNode.className = on ? "on" : "";
    });
    all("#vrme-today li,#vrme-next li,#vrme-saved li").forEach(row);
    all("#vrme-veh .vrme-own").forEach(function (b) { label(b, b.textContent); });
    all("li", cats).filter(function (li) { return li.parentNode === cats && !li.querySelector(".bar"); }).forEach(function (li) {
      var a = li.querySelector("a"), t = a.nextSibling, c = (/layer=([\w-]+)/.exec(a.getAttribute("href")) || [])[1], bar = add("span", "bar"), fill = add("i", "");
      li.setAttribute("data-c", c);
      fill.style.width = (/\((\d+)%\)/.exec(t.nodeValue) || [0, 0])[1] + "%"; bar.appendChild(fill);
      li.replaceChild(add("span", "num", t.nodeValue.replace(/^: /, "")), t);
      li.insertBefore(bar, li.children[2] || null);
    });
    var n = all("#vrme-saved li").length, note = $("vrme-nosave");
    $("vr-saved-n").textContent = n ? String(n) : "";
    if (note && note.parentNode === root) document.querySelector(".pt").insertBefore(note, document.querySelector(".pt").firstChild);   // "can't save": at the very top
  }

  /* A mark in the full list: vr-progress.js looks for the first button of that spot, which may stand further up; stay here. */
  var mine = null, y = 0;
  root.addEventListener("click", function (e) { var b = e.target.closest(".vrme-mark"); mine = b && list.contains(b) ? b : null; if (mine) y = mine.getBoundingClientRect().top; }, true);
  root.addEventListener("click", function () { if (mine) { mine.focus({preventScroll: true}); window.scrollBy(0, mine.getBoundingClientRect().top - y); mine = null; } });

  /* The answer to a backup, an import or a share stands at the top of the window, clear of the app's bar and notices at the
     bottom, and leaves after 12 s. A share text to copy by hand (it carries the page's address) stays until it is closed. */
  var msg = $("vrme-msg"), say = msg.parentNode, from = null, timer;
  function hush() { msg.textContent = ""; }
  if ($("vrme-nosave")) hush();   // "can't save" when the page opens: the note at the top says it already
  new MutationObserver(function () { clearTimeout(timer); if (msg.textContent.indexOf(location.host) < 0) timer = setTimeout(hush, 12000); }).observe(msg, {childList: true});
  say.addEventListener("focusin", function (e) { from = e.relatedTarget; });
  say.querySelector("button").addEventListener("click", function () { hush(); if (from) from.focus({preventScroll: true}); });
  document.addEventListener("keydown", function (e) { if (e.key === "Escape") hush(); });

  window.addEventListener("vr-tracker", draw);
  if (root.classList.contains("vrme-on")) draw();
})();
