/* Dec 28: Quick jump, the search in the menu of every page (studio/quickjump.py fills the @...@ places and serves this as
   /js/vr-jump-en.js and -es.js). The matching is not written here: "@FIND@" becomes the home search's own lines (VS_JS in
   tools/site_guides.py) at every build. The search list loads when the box opens, never before. Nothing is stored, and
   what is typed never leaves the device. */
(function () {
  "use strict";
  var d = document;
  if (!window.HTMLDialogElement || !d.body) return;   // an old browser: the button stays a link to the home search
  var L = "@LANG@", K = ["guide", "spot", "place", "vehicle", "answer"], D = null, P = null;
  var T = "@WORDS@", TOOLS = "@TOOLS@";
  "@FIND@";
  var btn = d.querySelector(".vrj"), dlg, input, say, list, from, timer, turn = 0, away = false;

  function el(tag, cls, text) {
    var e = d.createElement(tag);
    if (cls) e.className = cls;
    if (text) e.textContent = text;
    return e;
  }
  function tell(text) { if (say.textContent !== text) say.textContent = text; }
  function rows(items, cls) {   // items: {u: address, t: title, a: answer text, m: small line, ans: count it as an opened answer}
    var ul = el("ul", cls);
    items.forEach(function (x) {
      var li = el("li"), a = el("a");
      a.href = x.u;
      a.appendChild(el("b", "", x.t));
      if (x.a) a.appendChild(el("span", "", x.a));
      if (x.m) a.appendChild(el("small", "", x.m));
      if (x.ans) a.setAttribute("data-ans", "");
      li.appendChild(a);
      ul.appendChild(li);
    });
    list.appendChild(ul);
  }
  function tools() { list.textContent = ""; list.scrollTop = 0; rows(TOOLS, "vrj-go"); }
  function show(found) {   // the best match first, then grouped by kind in the order the kinds first appear
    var order = [], by = {};
    found.forEach(function (x) {
      var it = x.it, k = it.k === "place" || it.k === "spot" ? "map" : it.k;
      if (!by[k]) { by[k] = []; order.push(k); }
      by[k].push({u: it.u, t: it.t, a: it.a && cut(it.a), m: [it.c !== T[k] && it.c, it.d && T.upd + " " + it.d].filter(Boolean).join(", "), ans: !!it.a});
    });
    list.textContent = "";
    list.scrollTop = 0;
    order.forEach(function (k) { list.appendChild(el("h2", "", T[k])); rows(by[k]); });
    list.querySelector("a").className = "vrj-1";   // what Enter opens
  }
  function look() {   // resolves to the number of results
    var v = input.value, my = ++turn;
    timer = clearTimeout(timer);
    if (!ask(v).length) {
      tools();
      tell("");
      return load().then(function () { return 0; }, failed);
    }
    if (!D) tell(T.wait);
    return load().then(function (all) {
      if (my !== turn) return 0;
      var r = find(all, v, "all");
      if (r.length) { show(r); tell(r.length === 1 ? T.one : (r.length < 12 ? T.many : T.top).replace("{n}", r.length)); }
      else { list.textContent = ""; rows(T.else); tell(T.none.replace("{q}", v.trim())); }
      return r.length;
    }, failed);
    function failed() {
      P = null;   // the next letter tries again
      if (my === turn) { tools(); tell(navigator.onLine === false ? T.off : T.err); }
      return 0;
    }
  }
  function leave(a) {   // the page we go to takes the place of the open box in the history: Back returns to this page
    var url = a.href, here = url === location.href && a.hash;
    if (a.hasAttribute("data-ans")) try { sessionStorage.setItem("vr-ans", "1"); } catch (e) { /* private window */ }
    away = true;
    dlg.close();
    history.replaceState(null, "");   // the page we are on already: it loads again, without the box
    location.replace(url);
    if (here) dispatchEvent(new Event("hashchange"));   // the same map spot again: the map opens it again
  }
  function links() { return [].slice.call(list.querySelectorAll("a")); }
  function keys(e) {
    var on = d.activeElement, all = links(), i = all.indexOf(on), mod = e.ctrlKey || e.metaKey;
    if (e.isComposing) return;
    if (mod && e.key.toLowerCase() === "k") { e.preventDefault(); input.select(); input.focus(); return; }
    if (mod || e.altKey) return;
    if (e.key === "ArrowDown" && timer && on === input) {   // right after typing: the new list first, or its redraw takes your place away
      e.preventDefault();
      look().then(function () { var a = links()[0]; if (a && dlg.open) a.focus(); });
      return;
    }
    if (e.key === "ArrowDown" || e.key === "ArrowUp") {
      i += e.key === "ArrowDown" ? 1 : -1;
      if (i < -1 || !all.length) return;
      e.preventDefault();
      if (i < 0) input.focus(); else if (all[i]) all[i].focus();
    } else if (e.key === "Enter" && on === input) {
      e.preventDefault();
      look().then(function (n) { if (n && dlg.open) leave(links()[0]); });
    } else if (i >= 0 && (e.key === "Backspace" || (e.key.length === 1 && e.key !== " "))) input.focus();   // keep typing
  }
  function fit() { dlg.style.setProperty("--vrj-h", window.visualViewport.height + "px"); }   // above the phone's keyboard
  function build() {
    var css = el("style", "", "@CSS@"), top = el("form", "vrj-top"), x = el("button", "", T.close), tip = el("p", "vrj-tip"), down = false;
    d.head.appendChild(css);
    dlg = el("dialog", "vrj-d");
    dlg.setAttribute("aria-label", T.name);
    top.setAttribute("role", "search");
    input = el("input");
    input.type = "text";   // not "search": there Escape empties the box first instead of closing it
    input.placeholder = T.ph;
    input.setAttribute("aria-label", T.name);
    ["autocomplete", "autocorrect", "autocapitalize"].forEach(function (k) { input.setAttribute(k, "off"); });
    input.spellcheck = false;
    input.setAttribute("enterkeyhint", "go");
    x.type = "button";
    say = el("p", "vrj-say");
    say.setAttribute("role", "status");
    list = el("div", "vrj-list");
    T.tip.forEach(function (w, i) { tip.appendChild(i % 2 ? el("kbd", "", w) : d.createTextNode(w)); });
    top.appendChild(input);
    top.appendChild(x);
    [top, say, list, tip].forEach(function (e) { dlg.appendChild(e); });
    d.body.appendChild(dlg);
    top.addEventListener("submit", function (e) { e.preventDefault(); });
    x.addEventListener("click", function () { dlg.close(); });
    input.addEventListener("input", function () { clearTimeout(timer); timer = setTimeout(look, 120); });
    dlg.addEventListener("keydown", keys);
    dlg.addEventListener("pointerdown", function (e) { down = e.target === dlg; });
    dlg.addEventListener("click", function (e) {
      var a = e.target.closest("a");
      if (a) { if (!e.button && !e.ctrlKey && !e.metaKey && !e.shiftKey && !e.altKey) { e.preventDefault(); leave(a); } }
      else if (down && e.target === dlg) dlg.close();   // a tap beside the box
    });
    dlg.addEventListener("close", function () {   // Close, Escape, Back or a tap beside it
      clearTimeout(timer);
      turn++;
      if (away) return;
      if (from) from.focus({preventScroll: true});
      if (history.state && history.state.vrj) history.back();
    });
    if (window.visualViewport) { window.visualViewport.addEventListener("resize", fit); fit(); }
  }
  function open(kept) {   // kept: the history already has the box's entry (Forward, or the phone reloaded the tab)
    if (!dlg) build();
    if (dlg.open) return;
    from = d.activeElement && d.activeElement !== d.body ? d.activeElement : btn;
    away = false;
    if (kept !== true) history.pushState({vrj: 1}, "");   // so Back closes the box instead of leaving the page
    input.value = "";
    dlg.showModal();
    input.focus();
    look();
  }
  function busy(t) {   // typing, or somewhere that has its own use for the keyboard: the key is not ours
    return d.querySelector("dialog[open],.vrfull") || d.fullscreenElement || (t && t.closest && t.closest(
      "input:not([type=checkbox]):not([type=radio]),textarea,select,[contenteditable],[role=slider],#vrmap,.ct"));
  }
  addEventListener("popstate", function (e) {
    var on = e.state && e.state.vrj;
    if (dlg && dlg.open) { if (!on) dlg.close(); } else if (on) open(true);
  });
  d.addEventListener("keydown", function (e) {
    var mod = e.ctrlKey || e.metaKey, k = e.key;
    if (e.defaultPrevented || e.repeat || e.isComposing || e.altKey || !k) return;
    if (!(mod ? k.toLowerCase() === "k" && !e.shiftKey : k === "/") || busy(e.target)) return;
    e.preventDefault();
    open();
  });
  if (btn) {
    btn.setAttribute("role", "button");
    btn.setAttribute("aria-haspopup", "dialog");
    if (matchMedia("(hover:hover) and (pointer:fine)").matches) {   // only where there is a keyboard to press them on
      btn.setAttribute("aria-keyshortcuts", "/ Control+K Meta+K");
      btn.title = T.keys;
    }
    btn.addEventListener("click", function (e) {
      if (e.ctrlKey || e.metaKey || e.shiftKey || e.altKey) return;
      e.preventDefault();
      btn.focus({preventScroll: true});   // Safari doesn't focus what is tapped
      open();
    });
    btn.addEventListener("keydown", function (e) { if (e.key === " ") { e.preventDefault(); open(); } });
  }
  if (history.state && history.state.vrj) open(true);
})();
