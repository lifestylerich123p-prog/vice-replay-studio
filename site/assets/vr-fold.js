/* Vice Replay search matching (map v2, built only with VR_MAP_V2=1; docs/DEC7-RELEASE.md). One pure matcher shared
   by the map's search box, the guide-list filter and the universal search, so they can't disagree.
   - accent- and case-insensitive: NFD, combining marks dropped ("peluqueria" finds "Peluquería", "Cocherá" = "cochera")
   - partial words: a query word matches anywhere in the text ("tatt" finds "Tattoo")
   - one typo for query words of 5+ letters: insert, delete, substitute or swap two neighbours ("peluqeria", "tatoo")
   - every query word must match; a few filler words (gta, 6, the, de, la...) are ignored
   Python mirror: studio/mapv2.py (fold, e1, word_match, match); tests/test_map_v2_unit.py runs BOTH on the same cases.
   No dependencies, nothing stored or sent. */
(function (root) {
  var MIN_TYPO = 5;
  var STOP = {gta: 1, "6": 1, vi: 1, the: 1, a: 1, an: 1, of: 1, "in": 1, to: 1, is: 1, and: 1, where: 1, how: 1,
              de: 1, del: 1, la: 1, el: 1, los: 1, las: 1, en: 1, y: 1, donde: 1, como: 1, un: 1, una: 1};
  function fold(s) {
    return String(s == null ? "" : s).toLowerCase().normalize("NFD").replace(/[̀-ͯ]/g, "")
      .replace(/[^a-z0-9]+/g, " ").trim();
  }
  // true when a and b are at most one edit apart (insert, delete, substitute, or swap of two neighbours)
  function e1(a, b) {
    if (a === b) return true;
    var la = a.length, lb = b.length;
    if (la - lb > 1 || lb - la > 1) return false;
    var i = 0;
    while (i < la && i < lb && a.charAt(i) === b.charAt(i)) i++;
    if (la === lb) {
      if (a.slice(i + 1) === b.slice(i + 1)) return true;
      return a.charAt(i) === b.charAt(i + 1) && a.charAt(i + 1) === b.charAt(i) && a.slice(i + 2) === b.slice(i + 2);
    }
    return la > lb ? a.slice(i + 1) === b.slice(i) : a.slice(i) === b.slice(i + 1);
  }
  function words(q) {
    return fold(q).split(" ").filter(function (w) { return w && !STOP[w]; });
  }
  // one folded query word against folded text (and its words)
  function wordMatch(hay, hayWords, w) {
    if (hay.indexOf(w) >= 0) return true;
    if (w.length < MIN_TYPO) return false;
    for (var i = 0; i < hayWords.length; i++) {
      var h = hayWords[i];
      if (e1(h, w)) return true;
      for (var n = w.length - 1; n <= w.length + 1; n++) {  // a word still being typed: typo against its start
        if (n < h.length && e1(h.slice(0, n), w)) return true;
      }
    }
    return false;
  }
  // hay must already be folded (fold() it once per item); query is what the visitor typed
  function match(hay, query) {
    var q = words(query);
    if (!q.length) return true;
    var hw = hay.split(" ");
    for (var i = 0; i < q.length; i++) if (!wordMatch(hay, hw, q[i])) return false;
    return true;
  }
  var api = {MIN_TYPO: MIN_TYPO, STOP: STOP, fold: fold, e1: e1, words: words, wordMatch: wordMatch, match: match};
  if (typeof module === "object" && module.exports) module.exports = api; else root.VRF = api;
})(this);
