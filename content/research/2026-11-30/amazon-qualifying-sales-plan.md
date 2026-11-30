# Amazon Associates: plan for legitimate qualifying sales (Nov 30, 2026)

Owner, Nov 30: "Amazon Associates remains our highest monetization priority. Focus on generating legitimate qualifying
sales before the account deadline." No new website features (freeze until Dec 7), $0, no incentives.

## Where we stand
- **Amazon's own numbers** (owner dashboard snapshot, Nov 29, month to date): 40 clicks → 1 ordered → 0 shipped →
  $0.00 earnings. An ordered item is not a sale until it ships, and it isn't earnings.
- **Rule:** Amazon reviews the account after 3 qualifying sales within 180 days of applying. Personal orders don't count,
  and a rejected account can't be reinstated (Amazon help pages, read through search summaries: docs/MONETIZATION-2026-11-30.md S27).
- **Deadline: unknown to us.** It's the sign-up date + 180 days, shown only in Associates Central (owner checklist item 6).
- **Where buyers come from:** Google search. In the last 28 days, two buying pages got real impressions, and both
  sit just off page one: /guides/gta-6-ps5-pro-worth-it/ (194 impressions, average position 11.5, 1 click) and
  /guides/gta-6-gift-guide/ (117 impressions, position 11.2, 1 click) (Search Console, Nov 30 pull, data to Nov 28).
  YouTube search sends shoe-store questions (no buying intent), and links under Shorts can't be clicked.
- **Website side:** 17 buying-guide page views in the last complete week (studio.funnel). Links: 12 verified active,
  0 broken (content/learn/affiliate-link-status.json).

## What we do (content only; no new features)
| # | Action | Who | Status |
|---|---|---|---|
| 1 | Keep the PS5 Pro, gift guide and storage pages accurate and current: answer the search question in the first lines, products matched to the console, neutral price wording ("check the live price"), official sources | us | done Nov 30; re-checked with the 3-day deal cycle |
| 2 | Internal links to the buying pages from the shopping hub and the shoe/clothing guides (/gear/ from 57 pages, PS5 Pro from 10, gift guide from 11) | us | done; no more pages made just to add links |
| 3 | Ask Google to re-crawl the two near-page-one buying pages (updated Nov 30) | owner | added to checklist item 4 |
| 4 | Read the sign-up date and qualifying sales in Associates Central and tell the main chat the date only (no IDs) | owner | checklist item 6 |
| 5 | Holiday window: the gift guide stays the main buying page through Dec 25; no shipping cut-off dates unless read on Amazon's own page | us | ongoing |
| 6 | Optional, later: list YouTube EN/ES and Instagram as properties in Associates Central. Limits: Amazon expects established social accounts, and the licensing hold rules out affiliate links on videos built on official Rockstar images. The first usable place would be a long video from the owner's own gameplay or a site demo | owner | not urgent until such a video exists |

## What we never do
Buy through our own links, or have anyone buy for us through them. Offer anything in return for clicks or purchases.
Put Amazon links under Shorts (not clickable) or next to the official Leonida map. Type prices or "on sale" claims we
haven't verified with a date. Cloak or shorten Amazon links. Send links by email or DM to anyone who didn't opt in.

## How we measure
Only from Amazon's own export (docs/AMAZON-REPORT-IMPORT.md → `python -m studio.revenue import|report`): clicks,
ordered, shipped, returns and commissions, each reported on its own. We never estimate revenue from clicks or visits.
