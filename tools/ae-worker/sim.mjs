// Local simulation of worker.mjs: node tools/ae-worker/sim.mjs  -> JSON report (used by tests/test_ae_worker.py).
// A fake Analytics Engine binding records data points in memory; nothing leaves this machine.
import worker, { _resetLimiter, FROM_COUNTER, WINDOW_MAX } from "./worker.mjs";

const points = [];
const env = { VR_EVENTS: { writeDataPoint: p => points.push(p) } };
const post = (body, origin = "https://vicereplay.com", method = "POST") =>
  new Request("https://events.example/collect", { method, headers: origin ? { Origin: origin, "Content-Type": "text/plain" } : {},
                                                  body: method === "POST" ? (typeof body === "string" ? body : JSON.stringify(body)) : undefined });
const cases = {};
const run = async (name, req, now) => { _resetLimiter(); const r = await worker.fetch(req, env, {}, now); cases[name] = r.status; };

await run("valid", post({ e: "location_completed", l: "en", p: "map" }), 1000);
await run("valid_es", post({ e: "route_requested", l: "es", p: "map" }), 1000);
await run("unknown_event", post({ e: "spot_viewed", l: "en", p: "map" }), 1000);
await run("extra_key_rejected", post({ e: "location_completed", l: "en", p: "map", id: "abc123" }), 1000);
await run("spot_id_rejected", post({ e: "location_completed", l: "en", p: "egg-tower" }), 1000);
await run("wrong_origin", post({ e: "location_completed", l: "en", p: "map" }, "https://evil.example"), 1000);
await run("no_origin", post({ e: "location_completed", l: "en", p: "map" }, null), 1000);
await run("get_refused", post(null, "https://vicereplay.com", "GET"), 1000);
await run("oversized", post("{\"e\":\"" + "x".repeat(200) + "\"}"), 1000);
await run("not_json", post("e=location_completed"), 1000);
const before = points.length;

// Flood: 100 events inside one 10-second window -> only WINDOW_MAX written; a later window opens again.
_resetLimiter();
const flood = [];
for (let i = 0; i < 100; i++) flood.push((await worker.fetch(post({ e: "filter_selected", l: "en", p: "map" }), env, {}, 5000 + i)).status);
const after = (await worker.fetch(post({ e: "filter_selected", l: "en", p: "map" }), env, {}, 5000 + 20_000)).status;

// Day replay: the counter's names map one-to-one onto the Worker's events, so a day of /e/ counts replays into the
// same totals (the dual-run comparison the evaluation proposes).
const day = { mark: 3, filter: 5, first: 2, route: 1, guide: 1, catdone: 1, vehicle: 1 };
_resetLimiter();
const replayPoints = points.length;
for (const [name, n] of Object.entries(day)) {
  const e = FROM_COUNTER[name];
  if (!e) continue;
  for (let i = 0; i < n; i++) await worker.fetch(post({ e, l: "en", p: "map" }), env, {}, 100_000 + i * 1000);
}
const totals = {};
for (const p of points.slice(replayPoints)) totals[p.blobs[0]] = (totals[p.blobs[0]] || 0) + p.doubles[0];

console.log(JSON.stringify({
  cases, written_by_cases: before,
  flood: { sent: 100, written: flood.filter(s => s === 204).length, refused: flood.filter(s => s === 429).length, next_window: after, cap: WINDOW_MAX },
  replay: { counter: day, worker: totals, not_mapped: Object.keys(day).filter(k => !FROM_COUNTER[k]) },
  point_shape: points[0], max_fields_in_any_point: Math.max(...points.map(p => p.blobs.length + p.doubles.length + p.indexes.length)),
}, null, 1));
