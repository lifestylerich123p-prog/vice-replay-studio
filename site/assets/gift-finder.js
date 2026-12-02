/* Vice Replay gift finder (owner Dec 2, Christmas campaign). Progressive enhancement: without JavaScript every gift card
   stays visible with the consoles it works on. With it, the answers pick a precomputed list (studio/giftfinder.py builds
   it and the tests check the rules), so this script has no matching logic of its own: it only looks the answer up.
   Nothing is stored or sent, except one blank counted page /e/gift/ the first time the finder is used in a page view
   (no answer travels with it), and not even that when this browser chose "don't count me" on /privacy/. */
(function () {
  var root = document.getElementById("vr-gifts"), dataEl = document.getElementById("vr-gifts-data");
  if (!root || !dataEl) return;
  var D = JSON.parse(dataEl.textContent), dims = D.dims, ids = D.ids, sent = false;
  var cards = {}, list = root.querySelector("#vr-gift-results"), count = root.querySelector("#vr-gift-count");
  [].slice.call(list.querySelectorAll("[data-gift]")).forEach(function (li) { cards[li.getAttribute("data-gift")] = li; });

  function value(name) {
    var el = root.querySelector('[name="' + name + '"]:checked') || root.querySelector('select[name="' + name + '"]');
    return el ? el.value : dims[name][0];
  }
  function count_event() {
    if (sent) return;
    sent = true;
    try { if (localStorage.getItem("vr-no-count")) return; } catch (e) { return; }
    var f = document.createElement("iframe");
    f.src = "/e/gift/"; f.hidden = true; f.tabIndex = -1; f.title = ""; f.setAttribute("aria-hidden", "true");
    document.body.appendChild(f);
    setTimeout(function () { if (f.parentNode) f.parentNode.removeChild(f); }, 8000);
  }
  function update(user) {
    var idx = 0;
    D.order.forEach(function (name) { idx = idx * dims[name].length + Math.max(0, dims[name].indexOf(value(name))); });
    var pick = (D.table[idx] || "").split(",").filter(Boolean).map(function (i) { return ids[+i]; });
    Object.keys(cards).forEach(function (k) { cards[k].hidden = true; });
    pick.forEach(function (k) { if (cards[k]) { cards[k].hidden = false; list.appendChild(cards[k]); } });
    var unknown = value("platform") === "unknown";
    root.querySelector("#vr-gift-unknown").hidden = !unknown;
    count.textContent = pick.length ? D.t.found.replace("{n}", pick.length) : D.t.none;
    if (user) count_event();
  }
  root.querySelector("#vr-gift-form").addEventListener("change", function () { update(true); });
  root.querySelector("#vr-gift-form").addEventListener("submit", function (e) { e.preventDefault(); update(true); });
  root.classList.add("js");
  update(false);
})();
