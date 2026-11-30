> **Owner, Nov 30: Best Buy and Best Buy Mobile Solutions are removed from active research (not working for the owner). Ko-fi and website advertising are ON HOLD pending licensing clarification.**

# Additional zero-cost monetization options (research, Nov 30, 2026)

Research only. Nothing was applied for, signed up for, accepted, bought or created, and nobody was contacted.
Cost: $0. There are no revenue estimates here: earnings come only from official exports, and are "not available"
where none exist.

This builds on docs/MONETIZATION-2026-11-30.md (written earlier today; its sources S1-S45 aren't repeated),
docs/MONETIZATION-REGISTER.md, content/monetization/register.json, site/affiliates.json, studio/affiliate.py and
content/legal.md. This file adds:
- a fresh check of the candidates on the requested list;
- the candidates that file didn't cover (Humble, Green Man Gaming refresh, Ko-fi vs Buy Me a Coffee, TikTok
  Subscription, Instagram/Facebook bonuses, Target, newsletter tools);
- a ranking.

## How this was checked

- **Official pages could not be read directly.** I tried `curl -sL --max-time 30` on each program's own page. The
  session's proxy refused every program host with "CONNECT tunnel failed, response 403". I did not try to get around
  it. Refused hosts:
  - support.google.com, adsense.google.com, youtube.com, blog.youtube
  - affiliate-program.amazon.com, afiliados.amazon.com.mx, afiliados.amazon.es (also amazon.es and amazon.com.mx)
  - tiktok.com, support.tiktok.com, newsroom.tiktok.com
  - help.instagram.com, creators.instagram.com, about.instagram.com
  - humblebundle.com, greenmangaming.com, ko-fi.com, help.ko-fi.com, buymeacoffee.com
  - partners.target.com, bestbuy.com, microsoftaffiliates.com, impact.com
  - ezoic.com, raptive.com, mediavine.com, beehiiv.com, kit.com, ftc.gov
- **Reachable hosts:**
  - microsoft.com and xbox.com: no affiliate-program page exists there. Eight guessed URLs returned 404, and the
    store home page has no "affiliate" link.
  - amazon.com: returned 503 to a script.
- To unblock, the owner can allow the research sites (docs/OWNER-TODO.md section 5).
- **Labels:**
  - **official (summary)**: a search engine's summary of the program's own page at that URL, seen on 2026-11-30.
    I didn't read the page itself.
  - **press** / **third-party**: news coverage or blogs. Third-party sources are never treated as verified.
  - **repo**: numbers read from this repository today.

## Where we stand (repo, Nov 30)

| Item | Number | File |
|---|---|---|
| English YouTube | 15 subscribers; 45,070 lifetime views; 79 public videos; 7,740 views in 7 days (about 1,100 a day); 74% of views from the Shorts feed | content/learn/growth-audit.json (Nov 30, 18:07 UTC) |
| English long-form watch hours | about 2.5 h in 12 months (proxy) | docs/MONETIZATION-REGISTER.md (Nov 29) |
| Spanish YouTube | 0 subscribers; 115 lifetime views; 21 public videos | growth-audit.json |
| Instagram @vice.replaytv | 29 followers, 50 posts | content/learn/health.md (Nov 29 doctor run) |
| TikTok | total followers **unknown** (owner must check). Best post: 17,445 views, 7 followers from it. Nov 26 pull: 24 videos, 12,584 views, 0 of them 60 s or longer | content/learn/growth-plan.md; register.json |
| vicereplay.com | Nov 21-28: 159 page views and 132 visits (about 600 page views a 30-day month at that rate; arithmetic, not a forecast). Nov 21-29 daily top-5 country lists: 169 visits: US 81, Brazil 18, then single digits. **Mexico, Spain, Argentina and Colombia: 0.** `/es/` pages: 11 of 171 visits in the recorded page lists | content/learn/web-daily.json |
| Amazon Associates (vicereplay-20) | owner screenshot Nov 29: 40 clicks, 1 ordered, 0 shipped, $0.00. No CSV report imported. Sign-up date (and so the 180-day deadline) unknown | `python -m studio.revenue report` |
| Affiliate properties | vicereplay.com links ON. YouTube EN/ES and Instagram OFF (not verified as listed). TikTok not used | `python -m studio.affiliate status` |
| Other merchants | Razer ON in Impact, site links OFF until terms are verified. Newegg on hold. Rakuten account has no advertisers. SteelSeries applications closed | site/affiliates.json |

**Licensing hold (content/legal.md, CLAUDE.md).** Until Take-Two answers in writing, these are blocked:
- any new commercial use of official screenshots, artwork or the Leonida map;
- a YPP application;
- paid or sponsored posts;
- new affiliate pages, and affiliate links next to the map.

A new merchant may appear only on the 24 baseline affiliate pages (rights/licensing-requests.json). Below,
"**blocked (my reading)**" means the hold doesn't name the option, but it would earn money from videos or pages built
on official assets, so the same reasoning applies. The owner confirms.

## Candidates

### 1. YouTube Partner Program, fan-funding tier (Super Chat, Super Stickers, Super Thanks, memberships)
- **What:** viewer payments on YouTube. The creator gets 70% of net (help-page snippet, earlier doc S10).
- **Eligibility:** 500 subscribers and 3 public uploads in 90 days, plus either 3,000 public long-form watch hours in
  365 days or 3M public Shorts views in 90 days. Also: 18+, an available country, and AdSense for YouTube. Each
  feature has its own country and age rules. The Feb 1, 2027 change doesn't affect this tier.
  - Sources: https://support.google.com/youtube/answer/13429240 and https://support.google.com/youtube/answer/72857,
    official (summary).
- **Us:**
  - English: 485 subscribers short. The Shorts route needs about 33,000 engaged views a day for 90 days; the channel
    gets about 1,100 views a day, all views counted. Long-form: about 2.5 h of 3,000.
  - Spanish: 500 subscribers short; 0 h.
- **Cost:** $0. **Effort:** nothing to track beyond the register.
- **Hold:** **blocked** (a YPP application is named explicitly).
- **Spanish fit:** separate channel with separate thresholds. Feature availability per country isn't verified.
- **Time to first revenue:** not in sight. It needs both eligibility and the written answer.
- **Owner decision:** none now. Optional and no application: turn on "notify me when eligible" in Studio > Earn on
  each channel.

### 2. TikTok Creator Rewards Program
- **Eligibility:**
  - 18+, a personal account in good standing (business accounts are excluded);
  - **10,000 followers and 100,000 video views in the last 30 days**;
  - paid videos must be **over 1 minute** and original. Duets, Stitches and sponsored posts don't count.
  - Country lists conflict (Mexico is in some and not others); the US is in all of them.
  - Sources: tiktok.com/creator-academy, official (summary, register Nov 26); 2026 guides, third-party (Nov 30
    search: https://ttcalculator.net/learn/creator-rewards-program/, https://buffer.com/resources/tiktok-creativity-program/).
- **Us:** followers unknown. The 30-day pull was far below 100,000 views, and none of our videos are 60 s or longer.
- **Cost:** $0. **Effort:** high, because it needs 60 s+ videos, a format change from our Shorts.
- **Hold:** blocked (my reading).
- **Spanish fit:** one US account. Spanish-language posts should count on it (unverified).
- **Owner decision:** none now. A one-time look at the follower count in TikTok Studio, and keep the account personal.

### 3. TikTok Subscription (formerly LIVE Subscription)
- **Eligibility:** 18+, good standing, 10K followers and 100K video views in the past calendar month, or meeting
  TikTok's LIVE criteria.
  - Source: https://newsroom.tiktok.com/empowering-creators-and-fostering-communities-with-the-expanded-subscription-feature
    (Sept 23, 2024), official (summary). An older 1,000-follower rule (2022) is out of date.
- **Us:** not eligible (same as above). A paid tier over content built on official assets is also **blocked (my
  reading)**.
- **Owner decision:** none.

### 4. Instagram Gifts
- **What:** fans send stars on Reels. Meta pays $0.01 per star, monthly.
- **Eligibility:** professional account, 18+, an eligible country (the US is listed), Gifts terms and a payout account.
  The follower minimum **conflicts**:
  - 500 (help-center figure in the register, Nov 26; guides repeat it);
  - 5,000 (Meta's Feb 2023 post);
  - the Nov 30 snippet of the help page showed no number.
  - Source: https://help.instagram.com/738469380549477, official (summary).
- **Us:** 29 followers.
- **Cost:** $0. **Effort:** low once eligible.
- **Hold:** blocked (my reading): payments on Reels made from official screenshots.
- **Spanish fit:** same account. Fine.
- **Owner decision:** none now. Eligibility shows in the Professional Dashboard.

### 5. Instagram / Facebook bonuses
- **What:** Instagram bonuses are "limited time and invite-only".
  - Source: https://creators.instagram.com/earn-money/bonuses, official (summary).
- Facebook's 2026 creator payouts (Tubefilter, March 2026: a reported bonus for posting at least 15 Reels on Facebook
  every 30 days) target creators with established followings, press. https://www.tubefilter.com/2026/03/18/meta-creator-fast-track-payouts/
- **Us:** no invite known, and no Facebook page in the repo.
- **Hold:** blocked (my reading).
- **Owner decision:** none. If an invite appears, the owner forwards it; nobody accepts it under the hold.

### 6. Amazon Influencer Program (compared with Associates)
- **What:** an Amazon storefront plus shoppable videos hosted on Amazon.
- **Eligibility:**
  - for YouTube, Instagram, TikTok or Facebook accounts; no published follower minimum, but engagement is reviewed;
  - unlocked by a trial of about 3 shoppable videos (third-party);
  - sources: https://www.aboutamazon.com/news/retail/how-amazon-influencer-program-works, official (summary);
    https://ainfluencer.com/amazon-influencer-program-requirements/, third-party.
- **New since April 14, 2026:** registered Associates also get a Storefront and a Unique Creator Link.
  - Source: https://affiliate-program.amazon.com/help/operating/compare, official (summary).
  - Third-party coverage adds that purchases coming through paid or boosted ads are disqualified. That doesn't affect
    us, since we buy no ads.
- **Us:** 15 and 29 followers. Shoppable videos need real footage of the product. We don't own or test products, so
  doing this would mean buying products (spending) or faking it (forbidden). Our social profiles also aren't listed
  Associates properties.
- **Fit:** poor. **Hold:** the videos would be new commercial content. Tolerable only if they contained no Rockstar
  assets.
- **Owner decision:** none. Don't apply.

### 7. Amazon Associates expansions: OneLink (amazon.es and others) and Amazon Afiliados México
- **OneLink** covers Canada, the UK, Spain, Germany, France, Italy and several more, but **not Mexico** (earlier doc
  S30). Payment and tax setup is per country.
- **Mexico** is a separate program (afiliados.amazon.com.mx).
  - Its help center has articles on which Mexican tax regimes ("regímenes fiscales") are eligible, and on invoicing.
    That suggests Mexican tax registration matters. Whether a US resident can join is **unverified**.
  - Source: https://afiliados.amazon.com.mx/help/node/topic/G2GLS43JW9RDLHLG, official (summary: title only).
  - A videogame rate "around 5%" is third-party and unreliable.
- **Us:** 0 visits from Mexico, Spain, Argentina or Colombia in Nov 21-29. Spanish pages had 11 of 171 visits.
- **Cost:** $0. **Effort:** medium (separate tax and payment setup per country).
- **Hold:** links would go only on baseline pages.
- **Spanish fit:** this is the Spanish-market option, but there's no Spanish-market traffic yet.
- **Owner decision:** none now. Revisit when Mexico or Spain shows up in web-daily.json.

### 8. Microsoft Store / Xbox affiliate (Impact)
- **What:** Microsoft's own store: consoles, games, accessories, Game Pass. It reportedly runs on Impact since 2018,
  and its portal is reportedly microsoftaffiliates.com (refused by the proxy here). There's no program page on
  microsoft.com.
- **Terms (third-party, conflicting):** 0.8-5.6% or "up to 10%"; 14-day cookie; gift cards reportedly excluded; a
  privacy policy is required on the site. Sources: https://www.authorityhacker.com/microsoft-affiliate-program-review/,
  https://geniuslink.com/blog/microsoft-affiliate-program/, https://getlasso.co/affiliate/microsoft-affiliates/.
  Minecraft's affiliate program is separate (5%, 18+, official https://www.minecraft.net/en-us/affiliates) and off-topic.
- **Us:**
  - Impact partner account active since Nov 29 (the Razer invitation). An earlier Impact application was declined on
    Nov 18 (register).
  - Microsoft would review vicereplay.com at about 20 page views a day. Approval is not likely to be quick, and not
    guaranteed.
- **Fit:** high for the Xbox section of /gear/. These are first-party Xbox products, and xbox.com can be reached from
  this environment, so compatibility claims can be checked at the source.
- **Cost:** $0. **Effort:** low for us. Add a merchant in site/affiliates.json, and the sitecheck host list keeps the
  links honest.
- **Hold:** allowed only on the 24 baseline pages, never next to the map.
- **Spanish fit:** the store is per country. Under the owner's geography rule, label links as the US store; whether
  Mexico is covered is unverified.
- **Time to first revenue:** application review (unknown), then Impact's payout cycle.
- **Owner decision:** **whether to apply to Microsoft from the existing Impact account.** Before linking anything,
  read the contract: rate, cookie, gift-card and Game Pass terms, territories, and content clauses (a "violence"
  clause would rule out a GTA site).

### 9. Best Buy (Impact)
- Reported 0% across categories (Marketing Brew, April 2025, press) and a 1-day cookie (third-party). See earlier doc
  S33. Impact declined the owner's earlier application on Nov 18.
- **Fit:** high relevance, but the value is near zero. **Owner decision:** none. Not worth reapplying.

### 10. Target Partners (Impact)
- Target's FAQ says the program is for anyone who "runs a family-friendly website" with mainly US viewers. Free.
  Rates of 1-8% and a 7-day cookie are third-party.
  - Source: https://partners.target.com/faqs, official (summary); https://tapfiliate.com/blog/target-affiliate-program/,
    third-party.
- A fan site for a game about crime and violence is unlikely to pass "family-friendly" (my reading).
- **Owner decision:** none. Don't apply.

### 11. Humble Bundle Partner
- **What:** a referral share of Humble bundles, store sales and Humble Choice.
  - The partner share in the bundle split defaults to 15%, store sales pay 5%, and Choice pays a per-subscriber
    referral. All third-party and possibly outdated.
  - Sources: https://fairlyoddstreamers.pages.dev/resources/sponsorships/humble-bundle/;
    https://gamedeveloper.com/business/humble-experiments-with-giving-streamers-a-cut-of-game-bundles-they-promote (2016).
- Humble Games' separate Creator Program reportedly needs 100 YouTube subscribers (third-party).
- No official requirements page was seen.
- **Fit:** low. Humble sells PC games, and GTA 6 has no PC edition. A bundle link is unrelated to our GTA 6 pages and
  videos, which breaks the relevance rule. It would also need new pages, which the hold blocks.
- **Owner decision:** none.

### 12. Green Man Gaming (authorised PC key retailer)
- **Terms:** two tracks, Business Affiliate for websites and Ambassador for creators: "up to 5%" per sale and 10% on
  bundles. Third-party sources put rates at 2-10% with a 30-day cookie and a $50 payout threshold. There is a Spanish
  page.
  - Sources: https://www.greenmangaming.com/affiliates/ and /es/affiliates/, official (summary);
    https://www.revshare.so/programs/advertiser/green-man-gaming, third-party.
- **Fit today: none.** Rockstar has announced no GTA 6 PC edition.
  - A July 2026 report quotes Rockstar as prioritising consoles for launch, press.
  - GamesBeat reportedly cites unnamed sources for a Q1 2027 PC target. Unconfirmed; press via search summary.
  - https://www.pcgamer.com/no-gta-6-pc-release-announced, https://www.windowscentral.com/gaming/pc-gaming/is-gta-6-coming-to-pc
- **Trigger:** GMG starts selling an official GTA 6 PC edition as an authorised retailer. The Spanish page makes it a
  good Spanish fit at that point. A page for it would still need the hold lifted.
- **Owner decision:** none now.

### 13. PlayStation / Xbox gift-card affiliates
- Amazon's US commission page lists gift cards among items that appear to earn nothing. Microsoft reportedly excludes
  gift cards (third-party), and so does Walmart (earlier doc S28, S34).
- I found no first-party gift-card program that pays. The sites that do pay on gift cards are grey-market
  marketplaces (excluded below).
- PSN and Xbox balance cards are region-locked (general knowledge, not checked today). A US-store card is a likely
  wrong purchase for a viewer in Mexico or Spain.
- **Owner decision:** none. Don't build gift-card content.

### 14. Ko-fi / Buy Me a Coffee (tips)
- **Ko-fi:**
  - free plan: **0% on one-time tips**, 5% on memberships and shop sales;
  - Gold ($12/month in Ko-fi's help center; some reviews say $6-8) removes the 5%;
  - PayPal or Stripe fees apply on top.
  - Sources: https://help.ko-fi.com/hc/en-us/articles/360002506494, https://help.ko-fi.com/hc/en-us/articles/360005506873,
    official (summary).
- **Buy Me a Coffee:**
  - 5% on every transaction, plus Stripe's processing fees;
  - payouts through Stripe from $10; PayPal support conflicts between sources.
  - Sources: https://help.buymeacoffee.com/en/articles/4539170-frequently-asked-questions,
    https://help.buymeacoffee.com/en/articles/8105744-how-to-calculate-charges-on-your-payment, official (summary).
  - Ko-fi takes less on tips, so it's the better of the two for a tip jar.
- **Us:** nothing set up. An account needs the owner's identity and payout details.
- **Effort:** low: one link on /about/ or in the footer, and in the YouTube channel links. Links in Shorts
  descriptions aren't clickable.
- **Hold:** a tip jar beside pages and videos built on official screenshots and the map earns money from that
  material. Rockstar's policy defines non-commercial use as not doing that. Earlier research treats it as blocked; so
  do I.
- **Rules:** say plainly what tips fund. No perks that put anything Rockstar made behind payment. Tips are taxable
  income.
- **Spanish fit:** works internationally (PayPal and Stripe); needs Spanish wording.
- **Time to first revenue:** entirely up to a viewer choosing to tip. Nothing at our audience size should be expected
  (no estimate).
- **Owner decision:** **whether to open a Ko-fi account, and whether a tip link counts as commercial use under the
  hold** (recommendation: wait for the written answer).

### 15. Website ads: AdSense, Ezoic, Raptive, Mediavine Journey
| Network | Entry bar | Us |
|---|---|---|
| AdSense | no traffic minimum; 18+; original content; payment at $100 | eligible on paper |
| Ezoic | 250,000 monthly users for sites added after Feb 19, 2026; a rejection from the Incubator is permanent | no |
| Raptive | 25,000 page views a month | no |
| Mediavine Journey | 5,000 sessions a month from 7 countries | no |

All four bars are from earlier doc S16-S24. Our traffic is about 600 page views a month.
- **Risks:**
  - New, low-traffic sites are commonly rejected for "low-value content" (third-party, not checked today).
  - AdSense's copyright rules cover images we don't own.
  - GitHub Pages' "primarily commercial" clause.
- **Effort:** medium:
  - a certified consent message for EEA, UK and Switzerland;
  - a privacy-page rewrite (ads set cookies);
  - an ads.txt file.
- **Hold:** **blocked**. Ads would be a new commercial use of a site built on the official map and screenshots.
- **Spanish fit:** AdSense supports Spanish pages. Latin American ad rates are generally lower (no figure).
- **Owner decision:** ads or no ads, decided after Take-Two answers. No application now, and never the Ezoic
  Incubator early.

### 16. Newsletter (sponsorships later)
- **Free tools:**
  - beehiiv's free plan holds up to 2,500 subscribers. Its ad network and paid recommendations need a paid plan.
    Sources: https://www.beehiiv.com/blog/beehiiv-pricing-2026, official (summary), plus reviews.
  - Kit's free plan reportedly holds 10,000 subscribers (older pages say 1,000). Source:
    https://intercom.help/convertkit/en/articles/16627071-the-kit-free-plan, official (summary).
- **Legal:**
  - **CAN-SPAM:** every commercial email must show a valid physical postal address: a street address, a USPS PO box,
    or a registered private mailbox. Fines are up to $53,088 per email.
    https://www.ftc.gov/business-guidance/resources/can-spam-act-compliance-guide-business, official (summary).
  - At $0 that means the owner's street address in every email. A PO box costs money. That's a privacy and cost
    decision.
  - Amazon forbids its links in emails. Opt-in subscribers only.
- **Hold:** sponsorships are blocked.
- **Value now:** none. We have no list, and a list makes money only through sponsors later.
- **Spanish fit:** a separate list per language.
- **Owner decision:** whether to start a list at all, and which postal address goes in the emails.

### 17. Sponsorships / BrandConnect (later)
- See earlier doc section 4: BrandConnect needs YPP, and Lurkit needs 250 subscribers. **Blocked** by the hold.
- The contact page still offers sponsored segments. That's an owner decision already listed there.

## Excluded: grey-market key resellers (Eneba, G2A, Kinguin, CDKeys and similar)

Their commission terms weren't checked, and they don't matter here: commission is never a reason to recommend a store.
Reasons for excluding them:
1. **We can't verify where their keys come from.** Most run marketplaces where third-party sellers list keys or
   codes. In one documented case, G2A's own audit attributed 198 illegitimately obtained Factorio keys to its
   marketplace and paid the developer $39,600. The mechanism: stolen cards buy keys, the developer absorbs the
   chargebacks, and the keys are later revoked, so the people who bought them on the resale site lose the game.
   https://www.pcgamer.com/factorio-devs-take-g2a-up-on-its-chargeback-offer/,
   https://www.pcgamer.com/uk/g2a-has-paid-factorio-studio-nearly-dollar40000-over-sale-of-illegitimate-keys (press).
   We make no claim about any other named seller.
2. **GTA 6 is console-only** (no PC edition announced). A "cheap GTA 6 key" can only be a resold console code (and
   console codes are region-locked) or a scam. It's a bad buy for viewers, especially Spanish speakers outside the US.
3. **Licensing:** we have a licensing request open with Take-Two. Sending buyers to unauthorised resellers of
   Rockstar's game at the same time would undercut it.
4. **Trust:** the register already rejects them (rejected-trust-risk), and so do the agent's rules.

## Ranking (new options only)

Two existing lines still outrank everything below:
- **Amazon Associates keep-alive**: 1 ordered, 0 shipped. 3 qualifying sales are due within 180 days of sign-up, and
  the deadline is unknown.
- **Razer terms**: docs/OWNER-TODO.md table row 16.

Neither is new, so neither is ranked.

How the score works:
- EV = expected value at today's audience: 0 = not eligible or no product; 1 = tiny, depends on a few buyer-intent
  visitors; 2 = meaningful.
- Fit includes the hold and our rules: 0 to 2.
- Effort: 1 = low to 3 = high.
- Score = EV x fit / effort. These are ordinal judgements, not money.

| Rank | Option | EV | Fit | Effort | Score | Needs from the owner |
|---|---|---|---|---|---|---|
| 1 | Microsoft Store / Xbox (Impact), on the /gear/ Xbox section of baseline pages only | 1 | 2 | 1 | 2 | **Owner application** in the existing Impact account, then a read of the contract |
| 2 | Ko-fi tip link (0% on tips) | 1 | 1 (hold conflict) | 1 | 1 | **Owner account**, plus a decision on the hold (recommend waiting for Take-Two) |
| 3 | AdSense groundwork: consent message, privacy text and an ads.txt plan written, not deployed | 1 | 0.5 (blocked now) | 2 | 0.25 | Nothing for the groundwork. **Owner decision + application** only after a written Take-Two answer |
| 4 | Platform fan-funding watch: YPP fan tier, Instagram Gifts, TikTok Rewards and Subscription thresholds tracked in the register | 0 | 1 | ~0 | 0 (best tie-break: costs nothing) | **Nothing**. Optional: Studio > Earn notification; a one-time look at TikTok followers |
| 5 | Green Man Gaming, triggered by an official GTA 6 PC edition on sale | 0 | 2 once triggered | ~0 now | 0 | **Nothing** now. Owner application only after the trigger and the hold |

Next: newsletter (no value until there's a list, and needs the postal-address decision), then amazon.es and Mexico
(no Spanish-market traffic). Not worth pursuing:
- Best Buy (reported 0%);
- Target (family-friendly rule);
- Humble (off-topic);
- the Amazon Influencer Program (needs products we don't own);
- gift cards (0%);
- grey-market resellers (excluded).

**Nothing needed from the owner:** #3 groundwork (written in a doc only, nothing deployed), #4 and #5.
**Owner application or approval needed:** #1 (Microsoft application in Impact), #2 (Ko-fi account and hold decision),
and #3 for any actual application.

## Couldn't verify
- **Every official program page.** The proxy refused all of them (see "How this was checked"), so every program term
  above is a search summary or third-party. Each needs re-checking in the program's own dashboard before anyone relies
  on it.
- **Microsoft's program:** no official page found. microsoft.com has none, and microsoftaffiliates.com was refused.
  Rate, cookie, gift-card and Game Pass terms are third-party and conflicting.
- **Instagram Gifts:** the follower minimum conflicts (500 vs 5,000).
- **TikTok:** the Creator Rewards country list conflicts (Mexico). Our total TikTok followers are unknown.
- **Amazon:**
  - Mexico's program eligibility for US residents;
  - whether the April 2026 Associates Storefront and Unique Creator Link change anything about listed-property rules;
  - our Associates sign-up date.
- **Other terms:**
  - Humble: terms and requirements (no official page seen);
  - Green Man Gaming: current rates;
  - Ko-fi: Gold price ($12 official vs $6-8 third-party);
  - Buy Me a Coffee: whether PayPal is supported;
  - Kit: free-plan feature details.
- **GTA 6 PC timing:** GamesBeat's Q1 2027 report is unconfirmed by Rockstar.
- **Region locks:** PSN/Xbox gift-card region locking is general knowledge, not checked today.
- **Instagram followers:** 29 is the Nov 29 doctor run, not today.
