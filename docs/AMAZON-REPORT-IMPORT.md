# Amazon Associates report import (owner Nov 30)

Revenue numbers come only from Amazon's own exports. Clicks are never revenue; ordered items are never earnings.

## Owner (5 minutes, Associates Central)
1. Sign in at https://affiliate-program.amazon.com/home/reports (the Vice Replay Associates account).
2. Reports -> **Download Reports**: choose **Earnings Report** and **Orders Report** (CSV). Date range: **Nov 1, 2026
   to the last complete day** (or since sign-up if later); daily rows let us report any period. Optional: Tracking ID
   Summary.
   **Same periods every time** (owner Dec 7): we report Amazon numbers per calendar month (Nov 2026 complete, Dec to
   date) and per Monday-Sunday week, the same weeks as the website report (first: Nov 30-Dec 6). Dates are Amazon's
   own report dates, not converted. Clicks, ordered, shipped, returned and commissions stay separate; clicks are never
   revenue.
   Operating expenses live apart from revenue in `content/monetization/operating-costs.json` (owner Dec 7): direct
   project costs vs shared subscriptions (Claude, Everygen plan), amounts only from a bill, otherwise UNVERIFIED (never 0);
   `python -m studio.revenue report` shows both, and no net profit until every amount in the period is verified.
3. Put the CSV files in the private Drive folder "Creator HQ" (or attach them in the main chat). **Never** put them in
   either GitHub repository: they are financial records and both repos are public.
4. Note the account's sign-up date (the 180-day review counts 3 qualifying shipped sales from it).

## Main chat (automatic once a file arrives)
    python -m studio.revenue import <file.csv>   # validates dates + tracking ID, refuses duplicate files/rows
    python -m studio.revenue summary              # verified totals, or "unavailable"
    python -m studio.revenue report               # per merchant
The raw file is read from a private location (outside the repos) and deleted afterwards; only daily aggregates per
tracking ID (and product ASIN/category) are kept in content/revenue/ledger.json.

## What is tracked, separately
| Measure | Source | Meaning |
|---|---|---|
| Clicks | Orders/Tracking report | clicks on our tagged links (includes bots and our own checks) |
| Ordered items | Orders report | items ordered; can still be cancelled or returned |
| Shipped items | Earnings report | items shipped (these count for the 180-day review) |
| Returns | Earnings report | returned items, subtracted |
| Confirmed commissions | Earnings report "Ad Fees" on shipped items minus returns | the only number reported as earnings |
Our site clicks on Amazon buttons (Cloudflare) are a different dataset and are never combined with these into a
"verified" funnel.
