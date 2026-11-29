// NOT DEPLOYED. Evaluation only (owner Nov 29, "Research-backed expansion" #6: "local simulation only, no paid billing,
// aggregate-only events"). Deploying needs a Workers deploy permission our read-only key doesn't have, and the owner's
// go-ahead. See docs/ANALYTICS-ENGINE-EVALUATION.md.
//
// What a data point holds: the event name, the page language and the page group. Nothing else: no IP, no user agent,
// no spot id, no referrer, no time beyond Analytics Engine's own write time, no id of any kind. The request body may
// contain exactly these three keys from fixed lists; anything else is refused, so nothing personal can be smuggled in.
// The browser sends it with navigator.sendBeacon (text/plain): a "simple" request, so no CORS preflight.
export const EVENTS = ["tracker_open", "location_completed", "location_uncompleted", "filter_selected", "guide_opened",
                       "progress_exported", "progress_imported", "route_requested"];
// The same moments the live page-count counter already measures (/e/<name>/), so the two can be compared day by day.
// tracker_open has no counter twin: compare it with Cloudflare page views of /progress/ + /es/progreso/. The counter's
// "first" (first-ever use in that browser) and "catdone"/"vehicle"/"reset" have no Worker event in the owner's list.
export const FROM_COUNTER = { mark: "location_completed", uncompleted: "location_uncompleted",
                              filter: "filter_selected", guide: "guide_opened", export: "progress_exported",
                              import: "progress_imported", route: "route_requested" };
export const LANGS = ["en", "es"];
export const PAGES = ["map", "progress", "guide"];
export const ORIGINS = ["https://vicereplay.com"];
export const MAX_BODY = 120;                 // bytes: {"e":"location_uncompleted","l":"es","p":"progress"} is 54
export const WINDOW_MS = 10_000, WINDOW_MAX = 60;   // per isolate, all visitors together: no per-person key exists

let winStart = 0, used = 0;
export function _resetLimiter() { winStart = 0; used = 0; }

export function validate(body) {
  if (!body || typeof body !== "object" || Array.isArray(body)) return null;
  const keys = Object.keys(body).sort().join(",");
  if (keys !== "e,l,p") return null;                                   // exactly these keys, nothing extra
  if (!EVENTS.includes(body.e) || !LANGS.includes(body.l) || !PAGES.includes(body.p)) return null;
  return { event: body.e, lang: body.l, page: body.p };
}

const empty = (status, origin) => new Response(null, { status, headers: origin ? { "Access-Control-Allow-Origin": origin } : {} });

export default {
  async fetch(req, env, _ctx, now = Date.now()) {
    if (req.method !== "POST") return empty(405);
    const origin = req.headers.get("Origin") || "";
    if (!ORIGINS.includes(origin)) return empty(403);                   // only our own pages
    const text = await req.text();
    if (new TextEncoder().encode(text).length > MAX_BODY) return empty(413, origin);
    let body;
    try { body = JSON.parse(text); } catch { return empty(400, origin); }
    const ev = validate(body);
    if (!ev) return empty(400, origin);
    if (now - winStart > WINDOW_MS) { winStart = now; used = 0; }
    if (++used > WINDOW_MAX) return empty(429, origin);                 // flood guard: drops, never queues
    env.VR_EVENTS.writeDataPoint({ blobs: [ev.event, ev.lang, ev.page], doubles: [1], indexes: [ev.event] });
    return empty(204, origin);
  },
};
