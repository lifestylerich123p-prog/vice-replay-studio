/* Vice Replay answers (owner Dec 21; decision companion-app-dec6 #6: an assistant grounded only in our verified content,
   search-based, no AI calls). Progressive enhancement: without JavaScript every answer is on the page. With it, the box
   filters the answers already on the page; ?q= opens with a search filled in. Nothing is stored and no words are sent:
   the first search in a page view loads one blank counted page /e/ask/, and not even that when this browser chose
   "don't count me" on /privacy/. */
(function () {
  var root = document.getElementById("vr-ask");
  if (!root) return;
  root.className += " js";
  var input = document.getElementById("vr-ask-q"), count = document.getElementById("vr-ask-count");
  var T = JSON.parse(root.getAttribute("data-t")), all = count.textContent, sent = false;
  var es = (document.documentElement.lang || "").indexOf("es") === 0;
  if (input.form) input.form.addEventListener("submit", function (e) { e.preventDefault(); });  // Enter must not reload the page
  var STOP = es ? ["el", "la", "los", "las", "de", "del", "en", "un", "una", "como", "donde", "que", "se", "gta", "y", "para",
                   "por", "mi", "tu", "es", "hay", "al", "lo", "puedo", "puede"]
                : ["the", "an", "in", "to", "of", "how", "do", "is", "where", "gta", "can", "you", "what", "find", "get",
                   "on", "for", "my", "and", "does", "are", "it", "at"];
  var cards = [].slice.call(root.querySelectorAll("[data-a]"));
  var secs = [].slice.call(root.querySelectorAll("section[data-topic]"));
  function norm(s) {
    return (s || "").toLowerCase().normalize("NFD").replace(/[\u0300-\u036f]/g, "").replace(/[^a-z0-9 ]+/g, " ");
  }
  function stem(w) { return w.length > 3 ? w.replace(es ? /(es|s)$/ : /(ing|es|s)$/, "") : w; }
  cards.forEach(function (c) { c._t = norm(c.textContent); });
  function countOnce() {
    if (sent) return;
    sent = true;
    try { if (localStorage.getItem("vr-no-count")) return; } catch (e) { return; }
    var f = document.createElement("iframe");
    f.src = "/e/ask/"; f.hidden = true; f.tabIndex = -1; f.title = ""; f.setAttribute("aria-hidden", "true");
    document.body.appendChild(f);
  }
  function run() {
    var words = norm(input.value).split(/\s+/).filter(function (w) { return w && w.length > 1 && STOP.indexOf(w) < 0; })
      .map(stem);
    var n = 0;
    cards.forEach(function (c) {
      var ok = words.every(function (w) { return c._t.indexOf(w) >= 0; });
      c.hidden = !ok;
      if (ok) n++;
    });
    secs.forEach(function (s) { s.hidden = !s.querySelector("[data-a]:not([hidden])"); });
    count.textContent = !words.length ? all : n === 1 ? T.one : n ? T.found.replace("{n}", n) : T.none;
    if (words.length && input.value.length >= 3) countOnce();
  }
  input.addEventListener("input", run);
  try {
    var q = new URLSearchParams(location.search).get("q");
    if (q) { input.value = q.slice(0, 80); run(); }
  } catch (e) {}
})();
