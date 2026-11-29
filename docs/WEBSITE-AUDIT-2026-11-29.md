# vicereplay.com audit — Nov 29, 2026 (live crawl + repository)

Method (all free): live crawl of every URL in both sitemaps + every internal link (Python, through this environment's
proxy); `curl` for redirects/headers; Lighthouse 12 (mobile, simulated) on 5 key pages; Playwright on iPhone 13, Pixel 7
and a 1366-px desktop (12 pages, runtime errors, overflow, fonts, embeds, map interaction); axe-core (WCAG 2 A/AA);
YouTube Data API for every embedded video; Search Console via Windsor (read-only). Evidence (screenshots, Lighthouse
JSON) stays in the session scratchpad; the numbers are below and in content/learn/site-audit-2026-11-29.json.

## 1. Confirmed findings (reproduced here)
| Severity | Finding | URLs | Fix |
|---|---|---|---|
| High | A **private** YouTube Short embedded ("Video unavailable") | /guides/gta-6-darts/ (JYYfpuj-jwQ, set private Nov 26 by the flop rule) | embed removed; the build now skips any video YouTube doesn't report public (site/video-status.json, refreshed daily by `studio.related`) |
| Medium | Render-blocking third-party font CSS (Google Fonts) on 83 pages; mobile LCP 2.7-2.9 s on home + map pages; visitors' IPs sent to Google | all content pages | fonts self-hosted (/fonts/, SIL OFL licences included), preloaded |
| Medium | Text contrast 3.6:1 (white on #FF1F8E) and 1.6-3.5:1 on map pin numbers; popup "Copy link" 2.2:1, chapter label 3.5:1 (WCAG AA needs 4.5:1) | home subscribe button, every "watch" box, both map pages | pin numbers dark (≥5.5:1 on every category colour), pink buttons #D6006F (5.1:1), popup text darkened |
| Medium | Map share links depended on each spot's English title (a title edit would break shared `#links`) | both map pages | permanent `id` per pin, `old_ids` still resolve; tests/test_map_pins.py guards every published id |
| Low | No VideoObject structured data on 7 pages with embedded videos | e.g. /guides/gta-6-best-settings/, /guides/gta-6-map-size/ | VideoObject from YouTube's own metadata (title, upload date, duration), public videos only |
| Low | 5 Spanish titles 74-98 characters (Google cuts ~60); those pages had 0 impressions, so no ranking risk | /es/guias/como-hacer-gta-6/ and 4 more (content/learn/site-changes.jsonl) | shortened to ≤ 65 |
| Low | Map popups didn't say how a spot is known | map pages | label: "Official map label" / "Reported by 2+ guides (not tested by us)" / "Unconfirmed"; "Verified in our gameplay" only with a first-hand test record (none yet) |
| Info | Map search didn't match the region a spot is in | map pages | region / place name now searchable |

## 1b. Before / after (Lighthouse mobile, lab, one run each; same pages, Nov 29)
| Page | Performance | Accessibility | FCP | LCP | CLS |
|---|---|---|---|---|---|
| / | 92 → 99 | 95 → 100 | 2.72 → 1.59 s | 2.72 → 1.86 s | 0 → 0 |
| /guides/gta-6-map-leonida-places/ | 90 → 100 | 93 → 96 | 2.88 → 0.96 s | 2.88 → 1.40 s | 0 → 0 |
| /es/guias/mapa-gta-6/ | 91 → 98 | 93 → 96 | 2.79 → 1.76 s | 2.79 → 2.03 s | 0 → 0 |
| /guides/gta-6-ps5-pro-worth-it/ | 99 → 100 | 95 → 100 | 1.56 → 0.77 s | 1.81 → 1.51 s | 0 → 0 |
| /guides/gta-6-stolen-cars-guide/ | 99 → 100 | 100 → 100 | 1.53 → 0.79 s | 1.96 → 1.68 s | 0.022 → 0 |

All five pages are now under the 2.5 s LCP target in the lab. Map pages stay at 96 accessibility because overlapping
pins at the zoomed-out view are smaller than the 24 px touch-target guideline (zooming in separates them) and one map
tile is upscaled; neither is worth a visual redesign. axe-core (WCAG 2 A/AA): 0 violations after the fixes on all 12
audited pages and in an open map popup.

## 2. Checked and fine
82 internally reachable pages (81 in the sitemaps + 1 duplicate canonicalised to /guides/gta-6-game-awards/), all HTTP
200; https://www.vicereplay.com/ → 301 → https://vicereplay.com/; trailing-slash 301s; real 404 for unknown paths;
robots.txt allows all and lists both sitemaps; every sitemap URL resolves; self-referencing canonicals; reciprocal
hreflang (EN↔ES + x-default on paired pages); `<html lang>` matches every page's section (now enforced by
`studio.sitecheck`); 148 images all load, all with alt text and width/height; no horizontal scroll on iPhone, Pixel or
desktop; no runtime JavaScript errors; video embeds use youtube-nocookie and lazy loading; 52 map pins keyboard-reachable;
the phone popup covers ~25% of the screen; Amazon disclosure before the first affiliate link on every page (enforced).

## 3. Not verified from here (hypotheses only)
- `http://` → `https://` redirect: port 80 is blocked in this environment, so not testable here (GitHub Pages usually
  enforces HTTPS when the setting is on: owner can confirm in the repo's Pages settings).
- Security headers: the site is served by GitHub Pages, which can't set HSTS / CSP / X-Frame-Options headers. Adding them
  needs a proxy in front (e.g. Cloudflare's free proxy = a DNS change): owner decision, not done.
- The only browser console error (static.cloudflareinsights.com) is this sandbox blocking the analytics beacon, not a
  site bug.
- Google's indexing and chosen canonicals: Search Console's Pages report / URL inspection are owner-only (no Search
  Console scope on our Google token). Zero Spanish impressions doesn't prove the Spanish pages aren't indexed.
- Core Web Vitals in the field (CrUX): not available at this traffic level; the numbers here are Lighthouse lab values.

## 4. Search Console (Windsor, read-only, last 28 days to Nov 29)
608 impressions, 26 clicks, 17 pages with impressions, 0 Spanish. Top pages: /guides/gta-6-ps5-pro-worth-it/ 194
impressions, 1 click, position 11.5 (its title, sections and FAQ already answer every query variant: the gap is
position, not wording); /guides/gta-6-gift-guide/ 111 / 1 / 11.3 (Monday refresh scheduled); / 112 / 18;
/guides/gta-6-unlock-time/ 82 / 0 (launch-day topic, now stale); /guides/gta-6-characters/ 53 / 0 / 7.9.

## 5. Competitors named in the brief
gta6maps.io, gtavi-vice.com, vicetrace.com, gtamapping.com: not found in search results and not reachable from this
environment, so **not inspected**. What search results do show (GTABase, State of Leonida, Leonida Guide): very large
marker counts (958 / ~1,600), progress tracking (browser or account), custom markers, favourites, notes, community
submissions, "unconfirmed" tags. Vice Replay already has browser progress, hide-found, favourites, share links, chapter
filter, daily spot, video links and now per-spot verification labels; we don't chase marker counts or import their data.

## 6. Owner-only
Submit sitemap-es.xml + URL inspection (docs/SEARCH-CONSOLE-STEPS.md); confirm "Enforce HTTPS" in the GitHub Pages
settings; optional: Cloudflare proxy for security headers (free tier, DNS change).
