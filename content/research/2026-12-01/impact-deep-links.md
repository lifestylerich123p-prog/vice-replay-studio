# Product-specific Razer links: authorized methods (Dec 1, 2026)

Owner, Nov 30: "Research authorized methods for generating product-specific Impact tracking links without requiring
unnecessary manual intervention." Read directly on help.impact.com ("Create Tracking Links"; "impact.com Deep Linking
Chrome Extension Explained"), Dec 1.

## What Impact offers partners
| Method | How | Who can do it | Notes |
|---|---|---|---|
| **Create a link** widget (partner dashboard) | paste a landing-page URL → Impact returns a deep link to that page | owner (needs the Impact login) | ~1 minute per product; also makes vanity slugs and Sub IDs. "Some brands disable the link generator or don't allow deep linking for their program" |
| Chrome extension | open the product page on razer.com → extension → Create Link | owner (logged-in browser) | same result as the widget |
| My Brands → Copy Link | brand's default landing page only | owner | what we use today (the generic store link) |
| Impact Partner API | create links and pull reports by API | owner creates API credentials once; then automatic | credentials would be a network secret, never in the repos; also allows automatic click/action/commission reports instead of CSV exports. API reference pages (integrations.impact.com) aren't readable from this environment, so the exact endpoint wasn't verified here |

## What we don't do
Append a `u=` parameter or edit any tracking URL by hand: that's building a tracking link ourselves (project rule: links
only as Impact generates them), and the generic link is a vanity short link whose deep-link behaviour isn't documented.

## Recommendation
Today: three product links are enough (PS5 Quick Charging Stand, Wolverine V3 Pro, BlackShark V3 Pro). The owner makes
them once with **Create a link** (about 3 minutes, optional; owner checklist) and pastes them in the chat; we store them
with `made_in_impact: true` after checking each SKU against the ineligible list, and the activation gate switches each
product link on. Until then the labels say the link opens the Razer store home page.
Later, only if we add many Razer products or want automatic reports: an Impact API credential (read-only for reports)
saved as a network secret. Not needed for three links.
