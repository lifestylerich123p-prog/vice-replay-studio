# Owner checklist: one list, highest impact first (updated 2026-11-30, 4:30 PM ET)

Only things the system can't do (owner login, no API, or a decision). Each item says why it matters with today's
numbers. Tell the main chat "done: <number>" and it is checked and ticked; nothing is marked done until verified.
Per-video Studio actions (pins, Related video) also live in `content/learn/owner-actions.json`
(`python -m studio.owner_actions`). The 1 PM report shows only what changed; the full list is here.

## Do first (time-limited first, then traffic and revenue)

### 1. Impact (Razer) + Rakuten: read-only account checks (15 min), first step of making the existing accounts pay
**Impact, Razer first.** Razer links stay off until the contract is read. It isn't in your email (we searched the
connected Gmail read-only: only the invitation, codes and digests), so it's inside Impact:
1. In the login Razer invited you to: Manage → My Brands → My Brands → Razer tile → [More] → **View And Manage Contract**;
   save a PDF via [More] → Contract History → [More] → Download PDF into your private Drive. Not accepted yet? Manage →
   Invitations → Received → **View Terms** (read only: Accept and Counter sit on the same menu).
2. Manage → More → Resources: any Razer brand guide (promotional methods, disclosure, countries live there or in
   Razer's brand profile, not in the standard contract fields).
3. Settings → Media Properties: is vicereplay.com listed, Connected or Pending?
4. Finance: Tax Documents status, bank account, 2FA, phone verified, currency USD (it can't be changed later).
5. The Nov 29 click (1 click, 0 sales, $0 across Impact): Reports → Individual Click Action Listing shows which program
   and page it came from. We don't attribute it to Razer until that report says so.
6. Gmail shows **two Impact logins** (the declined Nov 18 application and the Nov 29 Razer one). In the older one, check
   its To Do list ("Publisher Applied") and that its balance is $0. Keeping, linking or closing it is your call (an
   Impact account that can't be paid for 6 months starts a monthly fee).
Then tell the main chat what the contract says (website allowed? disclosure wording? countries?). We turn links on only
after that.

**Rakuten (profile 3/4; tax form not confirmed).** Rakuten is moving publishers to impact.com. Watch for the email
"Action Required: Connect or Create Your impact.com Account" (inbox + spam). Decide which Impact login it goes to
**before** you use it: a link can only be undone by Impact support, and if nothing is linked before a brand migrates,
Impact creates a separate account whose payouts stay there permanently. Linked accounts keep their contracts, and old
links redirect for at least a year. Last onboarding step (partner with one advertiser) stays your decision: search
Find Advertisers for "GameStop": **confirmed on Rakuten** (your screenshot, Nov 30: GameStop, Inc., US network, located
in US, 1 return day = 1-day referral window, not partnered). Next: open **View offer** and read the commission per
category, exclusions, allowed promotion methods and any state limits; close any Apply pop-up.
If nothing suitable is listed, staying at 3/4 is fine (no deadline found). Microsoft's US network is conflicting
(Impact or Rakuten): your two dashboards settle it. Details: content/research/2026-11-30/impact-consolidation.md.

### 2. Related video on the 5 highest-opportunity Shorts (1 minute each)
Links under a Short aren't clickable; "Related video" is the only tap from a Short (79 of 137 link hits so far were
scanners, 0 likely human). Open each link → Details → **Related video** → search the title → Save.

| # | Short (views) | Open | Select this Related video | Why |
|---|---|---|---|---|
| 1 | Shoe store (1,258) | https://studio.youtube.com/video/CGAd-LB82d4/edit | "GTA 6 mask location: your first one is here" (YlVyesTxTZg) | same shopping question cluster, our best Short's audience gets the next answer |
| 2 | Backrooms (1,046) | https://studio.youtube.com/video/yBc7KGUJWsc/edit | "GTA 6 Map: Every Secret and Exactly Where..." (long, nbxIU7S67c4) | long video: its description link to the map guide IS clickable |
| 3 | Not enough space (981) | https://studio.youtube.com/video/Wl6K3f5FtVU/edit | "GTA 6 vs GTA 5 on PS5: 30 FPS vs 60" (sEg8EWL2XPA) | same hardware question cluster |
| 4 | Don't grind money in Chapter 1 (580) | https://studio.youtube.com/video/vkvg5KPqb70/edit | "GTA 6 ATM Robbery Guide..." (long, n78uk6y2gKE) | long video with a clickable link to the ATM guide |
| 5 | Easiest early money is underwater (403) | https://studio.youtube.com/video/Ocu-HYE9Ygw/edit | "GTA 6 ATM Robbery Guide..." (long, n78uk6y2gKE) | same money cluster, clickable long video |
The rest (content/learn/related-videos.md, incl. the two tracker promos) can wait.

### 3. Channel links on both YouTube channels (3 min)
Clickable route for people who tap the channel name. English: https://studio.youtube.com/channel/UCzk9Wts3WFynOHZQJRWOQIw/editing/details
→ Links → "Guides + interactive map" = https://vicereplay.com/v/channel-map/ → Publish. Spanish:
https://studio.youtube.com/channel/UCWPnqYqYu9_CLsJ8Bk1MPgQ/editing/details → Enlaces → "Guías y mapa" = https://vicereplay.com/es/ → Publicar.

### 4. Search Console: Spanish sitemap + indexing requests (10 min)
0 Spanish pages had search impressions in 28 days (not proof they aren't indexed). https://search.google.com/search-console
→ vicereplay.com → Indexing → Sitemaps → add `sitemap-es.xml`; then URL inspection → "Request indexing" for
https://vicereplay.com/es/guias/ , https://vicereplay.com/es/guias/donde-se-puede-jugar-gta-6/ ,
https://vicereplay.com/guides/gta-6-shopping-guide/ , https://vicereplay.com/es/ (a few per day). **Amazon first:** also https://vicereplay.com/guides/gta-6-ps5-pro-worth-it/ and https://vicereplay.com/guides/gta-6-gift-guide/ (our two buying pages just off Google's first page, position ~11; both updated Nov 30). Steps: docs/SEARCH-CONSOLE-STEPS.md.

### 5. Allow the research sites (one change, 2 min)
Cloud environment menu in this session's title bar → **vice-replay-studio** → Edit → Network access → Allowed domains
(keep "Allow package managers" ticked). Docs: https://code.claude.com/docs/en/cloud-environments#network-access.
Each one is read-only, to check a claim at its original source (several summaries are not independent evidence):

| Domain | Publisher | Used to verify |
|---|---|---|
| `content.support.xboxlive.com` | Microsoft | the text of Xbox Support articles (support.xbox.com loads its articles from here): USB vs expansion-card rules, gifting, cloud regions |
| `www.gamespot.com` | Fandom | cheat lists + unlock steps, garages, shops |
| `www.ign.com` | Ziff Davis | cheats, wiki-style walkthrough facts (counts with Eurogamer as one publisher group) |
| `www.eurogamer.net` | Ziff Davis (IGN Entertainment) | cheats vs saves/trophies testing, original reporting |
| `www.pcgamer.com` | Future | cheats, mask location, store guides (counts with Windows Central as one group) |
| `www.windowscentral.com` | Future | Xbox cloud and Game Pass details |
| `www.videogameschronicle.com` | VGC (independent) | property/garages, wardrobe, outfit changes |
| `www.shacknews.com` | Shacknews (independent) | cheat activation steps, controls |
| `kotaku.com` | Kotaku | outfits, police memory of clothes, weight system |
| `gamerant.com` | Valnet | outfit storage in the trunk, grillz, tattoos, fences |
| `insider-gaming.com` | Insider Gaming | cheats, Remote Play/cloud reporting |
| `game8.co` | Game8 (guide site) | store menus, mask list, prices shown in game |
| `www.powerpyx.com` | PowerPyx (guide site) | store counts and locations, luxury watches |

### 6. Amazon Associates: sign-up date + report export (5 min), our top revenue priority
**Tell the main chat your sign-up date** (Associates Central; the deadline is that date + 180 days, and we don't know it):
just the date and the qualifying-sales count, no IDs. We searched the connected Gmail read-only on Nov 30: it has **no
Amazon Associates email at all**, so the account was probably opened with another email address. The fastest route is the
"Welcome to Amazon Associates" email in that other inbox (its date = sign-up date). Revenue stays "unavailable" until Amazon's own export is imported;
Amazon reviews the account after 3 shipped sales within 180 days of sign-up (Nov 29 snapshot: 40 clicks, 1 ordered,
0 shipped). Plan: content/research/2026-11-30/amazon-qualifying-sales-plan.md. Steps (and what is tracked: clicks, ordered, shipped, returns, commissions, separately):
docs/AMAZON-REPORT-IMPORT.md. Never commit the CSV (public repos).

## Then (quality and reach)

| # | Task | Why it matters | Exact steps | Time |
|---|---|---|---|---|
| 7 | **Verify the Spanish channel by phone** | Custom thumbnails are blocked on Vice Replay en Español (the Spanish tutorial has none) | Sign in as the Spanish channel → https://www.youtube.com/verify → phone number → code. The system re-tries the blocked thumbnails by itself | 3 min |
| 8 | **Pin our 4 comments** | The pinned comment carries the one-tap prompt; the API can post it but not pin it | https://studio.youtube.com/video/cz0qm5w73AE/comments , https://studio.youtube.com/video/i8oDacRQUK8/comments , https://studio.youtube.com/video/2W1-Kq9EaXc/comments , https://studio.youtube.com/video/dsulSfhR5TY/comments → our comment → ⋮ → Pin | 2 min |
| 9 | **TikTok website link (only if the field exists)** | The Instagram bio link is already set (/v/ig/ since Nov 29, done); TikTok has no clickable route to the site yet | TikTok → Edit profile → look for a "Website" field → https://vicereplay.com/v/tt/ . If the field isn't there, leave it (switching to a Business account limits sounds) | 1 min |
| 10 | **One gameplay test session (the one list, Nov 30)** | Turns the 24 claims that still rest on search summaries (garage capacity, outfit storage, property, shop mechanics, cheats) into "gameplay-verified" or corrected ones, and gives us original footage for Shorts, guides and map pins | Drive → Vice Replay Gameplay → "✅ Gameplay TEST session (the one list, Nov 30)": https://docs.google.com/document/d/1M83whhpxtq01yqcOVDrJAh4TlTIva5PiRLbvd4Ml35A/edit (same as rights/gameplay-test-session.md). Part A first (garages, property, outfits, shops); cheats only in a separate save after the story | 60-90 min |
| 11 | **Post the long map walkthrough (EN + ES), ready since Nov 29** | A long video's description links ARE clickable (Shorts' aren't); it's the natural "Related video" target for our map/location Shorts | Upload output/gta6-map-walkthrough/gta6-map-walkthrough-en.mp4 to the English channel and -es.mp4 to the Spanish one as normal (long) videos, title/description from the matching .txt; tell the main chat the time so the link placement is recorded | 10 min |
| 12 | **Instagram → Facebook sharing: check one setting** | Facebook sent 12 visits last week, most likely from Instagram posts shared there (Facebook captions are clickable) | Instagram → Settings → Accounts Center → Sharing across profiles: note whether posts are shared to Facebook; tell the main chat (don't change anything unless you want to) | 1 min |
| 13 | **Instagram insights permission (only if a report says it's missing)** | Reel views/reach show as "unavailable" without it | Reconnect the Instagram app with insights access only when the 1 PM report names the missing permission | 2 min |

## Decisions (reply with one line)

| # | Decision | Context |
|---|---|---|
| 14 | "retitle trivia" | The long video kSufP4pt08I is titled "...Leaks & Spoilers..."; that breaks our no-spoilers/no-leaks rule. Suggested: "GTA 6 Trivia: 50 Questions (Quiz)". Only the title changes |
| 15 | "actualiza el canal" | Spanish channel page update (trailer + description), proposal in docs/CHANNEL-PAGE-PROPOSAL.md; English was done Nov 29 |
| 16 | Razer terms | Links stay off until you send the Razer contract/terms (website allowed? disclosure wording? countries?); where to find it: item 1 steps 1-3 |
| 17 | Repository history cleanup | The Nov 29 confidentiality incident: approve the tested history rewrite + force-push, or leave it (details only in your private Drive record) |
| 18 | Where the two tracker demo videos go + the map-directory submission | From the Nov 29 acquisition plan (docs/ACQUISITION-PLAN-2026-11-29.md section 3): decide whether the EN/ES tracker demo clips go on Instagram/TikTok, and whether to file the map-directory listing (draft in your private Drive record). Nothing is posted or submitted for you |

## Optional

- GitHub → https://github.com/settings/emails → "Keep my email addresses private".
- Cloudflare proxy in front of vicereplay.com for security headers (HSTS, CSP): a free DNS change, only if you want it (HTTPS is already enforced).
- Bing Webmaster Tools (docs/BING-WEBMASTER-STEPS.md); Test & Compare on the English tutorial thumbnail; Miami landmark filming (docs/COMPETITOR-AUDIT.md section 5).

## Waiting, nothing to do

Take-Two licensing reply (sent Nov 29; a follow-up draft around Dec 17, never sent for you) · Newegg eligibility (on hold) ·
SteelSeries (applications closed) · Windsor free trial (data shows "unavailable" if it stops) · HTTPS (verified on Nov 30).

Not owner tasks (automatic): publishing through the gate, comments, Instagram queue, TikTok files, site updates, fact
re-checks, research, playlists.
