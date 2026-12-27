/* Vice Replay night clock (Dec 27, 2026): the rules only, no page access; tests/test_night_clock.py runs them in node. One game minute is about six real seconds (PowerPyx, GTABase). */
(function (root) {
  "use strict";
  var DAY = 1440, MS = 6000, STALE = 3 * 3600 * 1000;
  function mod(n) { return ((n % DAY) + DAY) % DAY; }
  function between(m, a, b) { var len = mod(b - a), p = mod(m - a); return p < len; }
  // saved clock {v:1, g: game minute, r: Date.now() when it was set, p: 1 = paused}; anything else = no clock
  function clean(s) { return s && typeof s === "object" && s.v === 1 && isFinite(s.g) && isFinite(s.r) && s.g >= 0 && s.g < DAY ? {v: 1, g: +s.g, r: +s.r, p: s.p ? 1 : 0} : null; }
  function now(s, t) { return mod(s.g + (s.p ? 0 : Math.max(0, t - s.r) / MS)); }
  function stale(s, t) { return t - s.r > STALE || t < s.r - 60000; }
  // state: "good" | "maybe" | "later"; left = game minutes until it closes (null = no closing hour), wait = until it opens
  function state(s, m, until) {
    var fEnd = s.fit && (s.fit[1] === null ? until : s.fit[1]), wEnd = s.wide[1] === null ? until : s.wide[1];
    var mo = s.moment, toMoment = mo ? mod(mo.at - m) : null;
    if (toMoment !== null && toMoment > 720) toMoment = 0;   // the moment has just passed: it's happening, not 24 hours away
    if (mo && between(m, mo.from, mo.to)) return {k: "good", left: s.wide[1] === null ? null : mod(s.wide[1] - m), wait: 0, toMoment: toMoment};
    if (s.fit && between(m, s.fit[0], fEnd)) return {k: "good", left: s.fit[1] === null ? null : mod(fEnd - m), wait: 0, toMoment: null};
    if (between(m, s.wide[0], wEnd)) {
      var next = mo ? mod(mo.from - m) : s.fit ? mod(s.fit[0] - m) : null;         // best hours still to come tonight?
      if (next !== null && !between(mod(m + next), s.wide[0], wEnd)) next = null;
      if (next !== null && next > mod(wEnd - m)) next = null;
      return {k: "maybe", left: s.wide[1] === null ? null : mod(wEnd - m), wait: 0, best: next, toMoment: next === null ? null : toMoment};
    }
    return {k: "later", left: null, wait: mod(s.wide[0] - m), toMoment: null};
  }
  // which checklist step now: the last timed step already reached tonight, and the next timed one. until = when the night
  // ends for it; after that there is no current step, only the wait for the next night (a missed step is never "late")
  function step(times, m, until) {
    var first = times.filter(function (x) { return x !== null; })[0], p = mod(m - first), cur = -1, nxt = -1;
    if (p >= (until === undefined ? 720 : mod(until - first))) return {cur: -1, next: 0, wait: mod(first - m)};
    times.forEach(function (x, i) { if (x === null) return; if (mod(x - first) <= p) cur = i; else if (nxt < 0) nxt = i; });
    return {cur: cur, next: nxt, wait: nxt < 0 ? null : mod(times[nxt] - m)};
  }
  function fmt(m) { m = Math.floor(mod(m)); var h = Math.floor(m / 60); return (h % 12 || 12) + ":" + String(m % 60).padStart(2, "0") + (h < 12 ? " AM" : " PM"); }
  // game minutes in words: t = {many: "About {n} real min left", one: ..., less: ...}; ten game minutes are about one real one
  function words(t, g) { var n = Math.round(g / 10); return g < 10 ? t.less : n === 1 ? t.one : t.many.replace("{n}", n); }
  root.VRNight = {DAY: DAY, MS: MS, mod: mod, between: between, clean: clean, now: now, stale: stale, state: state, step: step, fmt: fmt, words: words};
})(typeof window === "undefined" ? globalThis : window);
