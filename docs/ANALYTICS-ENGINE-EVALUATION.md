# Workers Analytics Engine: evaluation (Nov 29, 2026; nothing deployed, nothing billed)

Owner directive "Research-backed expansion" #6: investigate eligibility, free allowances and billing; local simulation
only; aggregate-only events; rate limits, schemas, abuse prevention. **Decision: not deployed. The free page-count
counter that's already live (/e/<name>/ pages counted by Cloudflare Web Analytics) stays the measurement. Analytics
Engine is a ready, tested draft for when the owner wants it.**

## What Cloudflare says (read Nov 29 through web search: this environment can't open developers.cloudflare.com)
| Question | Finding |
|---|---|
| Eligibility | Available on Workers Free; needs a Worker with an Analytics Engine dataset binding |
| Free allowance | 100,000 data points written / day, 10,000 read queries / day (Workers Free) |
| Billing | Cloudflare **does not bill** for Analytics Engine today; paid-tier prices are published in advance and no billing start date was found. Re-check the pricing page before any deploy |
| Per request | max 250 data points per Worker invocation |
| Per data point | max 20 blobs, 20 doubles, 1 index (index <= 96 bytes); blobs total <= 16 KB |
| Reading | SQL API with an account token that has Account Analytics Read (our existing read-only key qualifies) |

Sources: [Analytics Engine pricing](https://developers.cloudflare.com/analytics/analytics-engine/pricing/),
[Analytics Engine limits](https://developers.cloudflare.com/analytics/analytics-engine/limits/),
[Workers pricing](https://developers.cloudflare.com/workers/platform/pricing/),
[GA announcement](https://blog.cloudflare.com/making-full-stack-easier-d1-ga-hyperdrive-queues).

## Our situation
- vicereplay.com is served by GitHub Pages (`server: GitHub.com`), not proxied through Cloudflare, so a Worker would
  live on its own workers.dev address and the pages would send events there (cross-origin `sendBeacon`, text/plain,
  no preflight).
- Deploying needs a token that can edit Workers. Ours is read-only on purpose; asking for more is a permission
  expansion the directive doesn't authorize. Nothing was requested.
- Expected volume: the counter saw single-digit events a day so far; 100,000 writes/day is ~10,000x headroom.

## The draft (tools/ae-worker/worker.mjs) and its simulation (tools/ae-worker/sim.mjs, tests/test_ae_worker.py)
| Guard | How |
|---|---|
| Schema | body must be exactly `{e, l, p}`: event from a fixed list of 8, language en/es, page map/progress/guide. Any extra key (an id, a spot) = refused |
| Aggregate only | a data point is `[event, language, page]` + count 1; no IP, user agent, referrer, spot, time or id of any kind |
| Origin | only `https://vicereplay.com`; no Origin = refused |
| Size | body > 120 bytes = refused (the largest real body is 54) |
| Flood | 60 events per 10 s per isolate, all visitors together (there is no per-person key to limit on); excess is dropped, never queued |
| Opt-out | the page code would check the same `vr-no-count` switch as today's counter before sending |

Simulation results (local, fake binding): 2 valid events written; unknown event, extra key, spot id, non-JSON = 400;
wrong / missing origin = 403; GET = 405; oversized = 413; flood of 100 in one window = 60 written, 40 refused, next
window open again. A replayed day of counter events gives identical totals for the 4 events both systems share in
the replay (mark, filter, route, guide); export/import/uncompleted map one-to-one too.

Event mapping (owner's names -> what we measure today):
| Analytics Engine event | Today |
|---|---|
| tracker_open | page views of /progress/ + /es/progreso/ (Web Analytics), not a counter event |
| location_completed / location_uncompleted | /e/mark/, /e/uncompleted/ |
| filter_selected, guide_opened, route_requested | /e/filter/, /e/guide/, /e/route/ |
| progress_exported / progress_imported | /e/export/, /e/import/ |
| (no AE event) | /e/first/, /e/catdone/, /e/vehicle/, /e/reset/ |

## What it would add over today's counter, and what it wouldn't
- Adds: language and page split per event, no iframe page loads, exact counts without Web Analytics' page-view
  sampling on long windows.
- Doesn't add: anything about people. Both stay cookieless and anonymous.
- Same limit: both count once per page view per event, not per person.

## If the owner wants it later (steps, none taken)
1. Owner creates a separate Workers-edit token (never stored in git) or deploys from their own computer.
2. Re-check the pricing page: still free / allowance unchanged.
3. Deploy `worker.mjs` with a dataset binding `VR_EVENTS`; update docs/PRIVACY-FEATURE-COUNTS.md first.
4. Run both counters for 14 days; report daily totals side by side (differences > 10% investigated) before switching.
