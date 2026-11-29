# Privacy assessment: feature counts and the "don't count me" switch (Nov 29, 2026)

Owner directive (Nov 29, "Promotional performance and continuous learning" #7): measure actual feature use, not only
page loads; aggregate, no unnecessary personal information, no paid analytics. Earlier rule kept: never collect
individual tracker progress without explicit consent and an updated privacy assessment. This is that assessment.

## What is counted
| Count | When (at most once per page view) | Page loaded |
|---|---|---|
| first | the first spot marked/saved or vehicle owned in a browser with no saved progress yet | /e/first/ |
| mark | a spot marked found (map or tracker) | /e/mark/ |
| filter | a layer, "hide found", "only saved", chapter or search change | /e/filter/ |
| catdone | a category just became fully found | /e/catdone/ |
| reset | progress reset on the map | /e/reset/ |
| vehicle | a vehicle marked owned | /e/vehicle/ |
| map <-> tracker moves | already visible as page views with our own page as referrer | (no extra request) |

## What is NOT collected
- Which spot, category, chapter or vehicle; totals; the progress itself; any identifier, cookie or fingerprint.
- Nothing extra is stored on the device for counting: the once-per-page-view limit lives in memory; "first" is
  read from the progress the player already keeps for themselves.
- No query strings, no free text; tests (tests/test_progress.py FeatureCounts) fail if a non-literal name or any
  other URL is used.

## How
A hidden frame loads a blank page /e/<name>/ (noindex, disallowed in robots.txt) that carries only Cloudflare Web
Analytics, the same cookieless counter every page already uses. Cloudflare records a page view of that path with
the referring page (/progress/ or a map page), country and device class, as for any page view. Results:
`python -m studio.webstats` (events rows), reported as feature counts, never as people.

## Switch ("Don't count my visits")
On /privacy/ (#dont-count) a visitor can switch off ALL counting for that browser (page views and feature counts).
The choice is the only thing saved (localStorage `vr-no-count`), at the visitor's request. The owner uses it on each
phone/browser they test with (including Instagram's in-app browser) so testing stops inflating the numbers.

## Risks and limits
- Counts are page-view based: one person can produce several "mark" counts across page views; they are feature-use
  counts, not users.
- A blocker that stops Cloudflare's script stops these counts too (under-count, never over-count).
- Legal basis: no personal data is processed by us; the counting uses Cloudflare's cookieless analytics (documented
  on /privacy/); no device storage is added for analytics. Re-assess before adding any new event or any field.
